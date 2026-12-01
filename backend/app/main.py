from contextlib import asynccontextmanager
from datetime import datetime, timezone
from http import HTTPStatus
import time
from typing import Any
import uuid
from pydantic import BaseModel, Field

from fastapi import Body, Depends, FastAPI, File, Form, HTTPException, Query, Request, Response, UploadFile, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from app.auth import (
    authenticate_user,
    create_access_token,
    create_password_reset_token,
    get_current_user,
    get_optional_user,
    get_permissions_for_role,
    get_scoped_company_id,
    require_permission,
    reset_password_with_token,
    signup_user,
)
from app.config import get_settings
from app.database import check_db_connection, get_db, SessionLocal
from app.models import Company, Department, Employee, User
from app.services.idempotency import IdempotencyService
from app.services.data_quality_service import DataQualityValidator, QualityValidationResult
from app.schemas import (
    AdminApprovalOut,
    AdminApprovalRequest,
    AdminFrameworkSummaryOut,
    AIKnowledgeRegistrySummaryOut,
    AdminSystemHealthOut,
    AdminTestCleanupOut,
    AiDiagnosticResponse,
    ArchiveMappingRequest,
    AssessmentCreatedOut,
    AssessmentHistoryPageOut,
    CareerReadinessOut,
    ChangeEmailRequest,
    CreateAssessmentRequest,
    EmailDeliveriesResponse,
    EmailDeliveryOut,
    EmailHealthResponse,
    EmployeeRoleGapsOut,
    FilterOptionsOut,
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    GeneratedFrameworkResponse,
    GenerateFrameworkRequest,
    HealthResponse,
    LoginRequest,
    MarketCsvUploadRequest,
    MarketDatasetIngestRequest,
    MarketDatasetIngestResponse,
    MarketDatasetSummaryOut,
    OrgCompanyCreateInput,
    OrgCompanyOut,
    OrgEmployeeSummaryOut,
    OrgRoleArchivedSkillsOut,
    OrgRoleDetailOut,
    OrgRoleSummaryOut,
    ReconciliationResponse,
    ResendVerificationRequest,
    ResetPasswordRequest,
    ResetPasswordResponse,
    RestoreMappingRequest,
    RoleSearchResponse,
    RoleSuggestionOut,
    SignupRequest,
    SkillCompetencyOut,
    TokenResponse,
    UserOut,
    VerifyEmailChangeRequest,
    VerifyEmailRequest,
)
from app.routers.organisation_management import router as organisation_management_router
from app.routers.skills import router as skills_router
from app.routers.collection import router as collection_router
from app.routers.data_management import router as data_management_router
from app.routers.learning import router as learning_router
from app.routers.universal_career import router as universal_career_router
from app.routers.assessments import router as assessments_router
from app.routers.competency_validation import router as competency_validation_router
from app.routers.career_mobility import router as career_mobility_router
from app.routers.workforce_intelligence import router as workforce_intelligence_router
from app.routers.taxonomy_crud import router as taxonomy_crud_router
from app.routers.workforce_planning import router as workforce_planning_router
from app.routers.framework_evolution import router as framework_evolution_router
from app.routers.me_skills import router as me_skills_router
from app.routers.me_learning import router as me_learning_router
from app.routers.proficiency_requests import router as proficiency_requests_router
from app.routers.framework_governance import router as framework_governance_router
from app.routers.integrations import router as integrations_router
from app.routers.internal_jobs import router as internal_jobs_router
from app.routers.pixel_courses import router as pixel_courses_router
from app.routers.career_studio import router as career_studio_router
import app.models_career_studio  # noqa: F401
from app.services.admin_portal import (
    cleanup_test_data,
    decide_framework_approval,
    get_admin_reconciliation,
    get_admin_system_health,
    get_platform_admin_overview,
    get_ai_knowledge_registry_summary,
    list_generated_frameworks,
)
from app.services.framework_generator import (
    export_framework_csv,
    generate_role_framework,
    get_generated_framework,
)
from app.services.kb_retrieval import (
    get_filter_options,
    list_role_suggestions,
    search_roles_expanded,
)
from app.services.market_analytics import (
    delete_market_source,
    get_market_dataset_summary,
    ingest_market_postings,
    ingest_market_postings_csv,
)
from app.services.taxonomy_catalog import (
    create_taxonomy_domain,
    create_taxonomy_role,
    create_taxonomy_stack,
    get_taxonomy_hierarchy,
)
from app.services.org_portal import (
    archive_mapping,
    get_employee_all_assessments,
    get_employee_career_readiness,
    get_employee_preview_data,
    get_employee_role_gaps,
    get_employee_skill_assessments,
    get_org_role_archived_skills,
    get_org_role_detail,
    list_org_companies,
    list_org_employees,
    record_assessment,
    restore_mapping,
    search_org_roles,
)
from app.services.canonical_role_engine import resolve_role_input
from app.services.competency_breakdown import (
    get_skill_competencies,
    get_skill_level_competency,
)
from app.services.role_specialization import compare_role_specializations

settings = get_settings()

@asynccontextmanager
async def lifespan(app: FastAPI):
    from app.ai.provider import validate_ai_configuration

    validate_ai_configuration()
    yield


app = FastAPI(
    lifespan=lifespan,
    title=settings.app_name,
    version=settings.app_version,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:[0-9]+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def tracing_middleware(request: Request, call_next):
    trace_id = (
        request.headers.get("X-Trace-ID")
        or request.headers.get("X-Request-ID")
        or f"trc_{uuid.uuid4().hex[:16]}"
    )
    request.state.trace_id = trace_id
    response = await call_next(request)
    response.headers["X-Trace-ID"] = trace_id
    response.headers["X-Request-ID"] = trace_id
    return response


from starlette.exceptions import HTTPException as StarletteHTTPException


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    trace_id = getattr(request.state, "trace_id", None) or f"trc_{uuid.uuid4().hex[:16]}"
    status_code = exc.status_code
    try:
        phrase = HTTPStatus(status_code).phrase
    except Exception:
        phrase = "Error"

    code = getattr(exc, "code", None)
    detail_content = exc.detail
    if isinstance(exc.detail, dict):
        code = exc.detail.get("code")

    slug = phrase.lower().replace(" ", "-")
    content = {
        "type": f"urn:problem-type:{code or slug}",
        "title": phrase,
        "status": status_code,
        "detail": detail_content,
        "instance": str(request.url.path),
        "trace_id": trace_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    if code:
        content["code"] = code

    headers = dict(exc.headers or {})
    headers["X-Trace-ID"] = trace_id
    headers["X-Request-ID"] = trace_id
    return JSONResponse(
        status_code=status_code,
        content=content,
        headers=headers,
        media_type="application/problem+json",
    )


def _clean_validation_errors(errors: list[Any]) -> list[Any]:
    cleaned = []
    for err in errors:
        if isinstance(err, dict):
            c = {}
            for k, v in err.items():
                if k == "ctx" and isinstance(v, dict):
                    c[k] = {ck: str(cv) if isinstance(cv, Exception) else (cv.decode(errors="replace") if isinstance(cv, bytes) else cv) for ck, cv in v.items()}
                elif isinstance(v, Exception):
                    c[k] = str(v)
                elif isinstance(v, bytes):
                    c[k] = v.decode(errors="replace")
                else:
                    c[k] = v
            cleaned.append(c)
        else:
            cleaned.append(str(err))
    return cleaned


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    trace_id = getattr(request.state, "trace_id", None) or f"trc_{uuid.uuid4().hex[:16]}"
    errors = _clean_validation_errors(exc.errors())
    content = {
        "type": "urn:problem-type:validation-error",
        "title": "Unprocessable Entity",
        "status": 422,
        "detail": errors,
        "instance": str(request.url.path),
        "trace_id": trace_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    return JSONResponse(
        status_code=422,
        content=content,
        headers={"X-Trace-ID": trace_id, "X-Request-ID": trace_id},
        media_type="application/problem+json",
    )

@app.middleware("http")
async def idempotency_middleware(request: Request, call_next):
    idempotency_key = request.headers.get("Idempotency-Key") or request.headers.get("X-Idempotency-Key")
    if not idempotency_key or request.method not in ("POST", "PUT", "PATCH", "DELETE"):
        return await call_next(request)

    import json
    body_bytes = await request.body()
    request_hash = IdempotencyService.compute_hash(body_bytes)

    with SessionLocal() as db:
        try:
            record = IdempotencyService.check_or_start(
                db=db,
                key=idempotency_key,
                endpoint=str(request.url.path),
                request_hash=request_hash,
            )
        except HTTPException as he:
            return JSONResponse(status_code=he.status_code, content=he.detail)

        if record:
            try:
                cached_json = json.loads(record.response_body) if record.response_body else None
                return JSONResponse(
                    status_code=record.response_status or 200,
                    content=cached_json,
                    headers={"X-Idempotent-Replay": "true"},
                )
            except Exception:
                return Response(
                    content=record.response_body or "",
                    status_code=record.response_status or 200,
                    media_type="text/plain",
                    headers={"X-Idempotent-Replay": "true"},
                )

    try:
        response = await call_next(request)
    except Exception as exc:
        with SessionLocal() as db:
            IdempotencyService.fail(db, idempotency_key)
        raise exc

    if response.status_code < 500:
        response_body_bytes = b"".join([chunk async for chunk in response.body_iterator])
        try:
            body_text = response_body_bytes.decode("utf-8")
        except UnicodeDecodeError:
            body_text = None

        with SessionLocal() as db:
            IdempotencyService.complete(
                db=db,
                key=idempotency_key,
                status_code=response.status_code,
                response_body=body_text,
            )

        return Response(
            content=response_body_bytes,
            status_code=response.status_code,
            headers=dict(response.headers),
            media_type=response.media_type,
        )

    return response


class QualityValidatePayload(BaseModel):
    entity_type: str = Field(..., description="skill, role, or mapping")
    data: dict[str, Any]


@app.post(
    f"{settings.api_v1_prefix}/quality/validate",
    response_model=QualityValidationResult,
    tags=["quality"],
)
def api_quality_validate(
    payload: QualityValidatePayload,
    db: Session = Depends(get_db),
):
    return DataQualityValidator.validate_entity(
        db=db,
        entity_type=payload.entity_type,
        data=payload.data,
    )

from app.routers.role_taxonomy_governance import router as role_taxonomy_governance_router
app.include_router(role_taxonomy_governance_router)
app.include_router(collection_router, prefix=settings.api_v1_prefix)
app.include_router(data_management_router)
app.include_router(skills_router)
app.include_router(organisation_management_router)
app.include_router(learning_router, prefix=settings.api_v1_prefix)
app.include_router(universal_career_router, prefix=settings.api_v1_prefix)
app.include_router(assessments_router)
app.include_router(competency_validation_router)
app.include_router(career_mobility_router, prefix=settings.api_v1_prefix)
app.include_router(workforce_intelligence_router)
app.include_router(taxonomy_crud_router)
app.include_router(workforce_planning_router)
app.include_router(framework_evolution_router)
app.include_router(me_skills_router)
app.include_router(me_learning_router)
app.include_router(proficiency_requests_router)
app.include_router(framework_governance_router)
app.include_router(integrations_router)
app.include_router(internal_jobs_router)
app.include_router(pixel_courses_router)
app.include_router(career_studio_router)


def _user_to_out(user: User) -> UserOut:
    perms = set(get_permissions_for_role(user.role))
    if hasattr(user, "custom_permissions") and user.custom_permissions:
        perms.update(user.custom_permissions)
    return UserOut(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        company_id=user.company_id,
        employee_id=user.employee_id,
        permissions=sorted(perms),
    )


def _build_health_response(db: Session) -> JSONResponse | HealthResponse:
    db_ok = False
    db_latency_ms = None
    t0 = time.perf_counter()
    try:
        db.execute(text("SELECT 1"))
        db_latency_ms = round((time.perf_counter() - t0) * 1000, 2)
        db_ok = True
    except Exception:
        db_ok = False

    redis_status = "unavailable"
    try:
        import redis
        url = (settings.redis_url or "redis://127.0.0.1:6379/0").replace("localhost", "127.0.0.1")
        r = redis.Redis.from_url(url, socket_timeout=1.0)
        if r.ping():
            redis_status = "healthy"
    except Exception as e:
        print("[HEALTH_REDIS_ERROR]", type(e), e)
        redis_status = "unconfigured"

    migration_head = None
    try:
        head_res = db.execute(text("SELECT version_num FROM alembic_version")).scalar()
        migration_head = str(head_res) if head_res else "unknown"
    except Exception:
        migration_head = "error"

    from app.ai.provider import framework_circuit_breaker_state
    cb_state = framework_circuit_breaker_state()

    payload = HealthResponse(
        status="ok" if db_ok else "degraded",
        service=settings.app_name,
        version=settings.app_version,
        database="connected" if db_ok else "disconnected",
        timestamp=datetime.now(timezone.utc),
        database_latency_ms=db_latency_ms,
        redis_queue=redis_status,
        migration_head=migration_head,
        ai_circuit_breaker=cb_state,
        checks={
            "database": "healthy" if db_ok else "unhealthy",
            "redis": redis_status,
            "migration_head": migration_head,
            "ai_circuit_breaker": cb_state,
        },
    )
    if not db_ok:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content=payload.model_dump(mode="json"),
        )
    return payload


@app.get("/", tags=["health"])
def root_info():
    """Root API index pointing to OpenAPI docs and health check."""
    return {
        "service": settings.app_name,
        "version": settings.app_version,
        "docs": "/docs",
        "health": "/health",
        "api_prefix": settings.api_v1_prefix,
    }


@app.get("/health", response_model=HealthResponse, tags=["health"])
def health_root(db: Session = Depends(get_db)):
    """Root health check verifying API and PostgreSQL connectivity."""
    return _build_health_response(db)


@app.get(f"{settings.api_v1_prefix}/health", response_model=HealthResponse, tags=["health"])
def health_v1(db: Session = Depends(get_db)):
    """Versioned v1 health check verifying API and PostgreSQL connectivity."""
    return _build_health_response(db)


@app.get(
    f"{settings.api_v1_prefix}/ai/diagnostic",
    response_model=AiDiagnosticResponse,
    tags=["ai", "diagnostic"],
)
@app.get(
    f"{settings.api_v1_prefix}/admin/ai-diagnostic",
    response_model=AiDiagnosticResponse,
    tags=["admin", "ai"],
)
def api_ai_diagnostic():
    """Safe diagnostic endpoint showing selected provider, base URL host, model,
    and whether credentials are present without exposing sensitive API secrets."""
    from urllib.parse import urlsplit
    from app.ai.provider import has_provider_credentials, resolve_ai_config, resolve_fallback_ai_config

    cfg = resolve_ai_config()
    base_url = cfg["base_url"]
    host = urlsplit(base_url).hostname or urlsplit(base_url).netloc or "unknown"
    is_local = cfg["provider"] in ("local_gguf", "llama_cpp", "ollama", "local", "localai", "vllm", "auto") or "11434" in base_url or "11435" in base_url or host in ("localhost", "127.0.0.1")
    offline = cfg["provider"] in ("stub", "offline", "none")
    has_creds = bool(not offline and (is_local or has_provider_credentials(cfg["api_key"])))

    fb_cfg = resolve_fallback_ai_config()

    return AiDiagnosticResponse(
        status="offline" if offline else ("configured" if has_creds else "missing_credentials"),
        provider=cfg["provider"],
        base_url_host=host,
        model=cfg["model"],
        credentials_present=has_creds,
        has_credentials=has_creds,
        timeout_seconds=cfg["timeout"],
        max_retries=cfg["max_retries"],
        fallback_provider=fb_cfg["provider"] if fb_cfg else None,
        fallback_configured=bool(fb_cfg and has_provider_credentials(fb_cfg["api_key"])),
        service_reachable=None,
        inference_verified=None,
    )


@app.get(
    f"{settings.api_v1_prefix}/ai/health",
    tags=["ai", "health"],
)
def api_ai_health():
    """Active AI provider health check verifying service availability and live inference."""
    from app.ai.provider import get_llm_provider
    provider = get_llm_provider()
    if hasattr(provider, "test_health"):
        return provider.test_health()
    elif hasattr(provider, "test_service_availability"):
        return provider.test_service_availability()
    return {
        "status": "offline",
        "provider": getattr(provider, "provider_name", "stub"),
        "primary": {
            "reachable": None,
            "inference_verified": False,
            "provider": getattr(provider, "provider_name", "stub"),
            "model": getattr(provider, "model", "stub"),
        },
        "fallback": None,
        "active_mode": "none",
    }


@app.post(
    f"{settings.api_v1_prefix}/auth/signup",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["auth"],
)
def auth_signup(payload: SignupRequest, db: Session = Depends(get_db)):
    """Register a new user account and return a JWT bearer token."""
    user = signup_user(
        db,
        email=payload.email,
        full_name=payload.full_name,
        password=payload.password,
        company_name=payload.company_name,
        industry=payload.industry,
        industry_domain=payload.industry_domain,
    )
    token = create_access_token(user)
    return TokenResponse(access_token=token, user=_user_to_out(user))


@app.post(
    f"{settings.api_v1_prefix}/auth/login",
    response_model=TokenResponse,
    tags=["auth"],
)
def auth_login(payload: LoginRequest, response: Response, db: Session = Depends(get_db)):
    """Authenticate user credentials and issue a JWT bearer token and httpOnly session cookie."""
    user = authenticate_user(db, email=payload.email, password=payload.password)
    token = create_access_token(user)
    cookie_secure = getattr(settings, "cookie_secure", False)
    response.set_cookie(
        key="rsip_session",
        value=token,
        max_age=12 * 3600,
        httponly=True,
        samesite="lax",
        secure=cookie_secure,
        path="/",
    )
    return TokenResponse(access_token=token, user=_user_to_out(user))


@app.post(f"{settings.api_v1_prefix}/auth/logout", tags=["auth"])
def auth_logout(response: Response, current_user: User = Depends(get_current_user)):
    """Stateless JWT logout acknowledgement and clears session cookie."""
    response.delete_cookie(key="rsip_session", path="/")
    return {"status": "logged_out", "email": current_user.email}


@app.get(
    f"{settings.api_v1_prefix}/auth/me",
    response_model=UserOut,
    tags=["auth"],
)
def auth_me(current_user: User = Depends(get_current_user)):
    """Return the authenticated user's profile."""
    return _user_to_out(current_user)


@app.get(f"{settings.api_v1_prefix}/auth/demo-accounts", tags=["auth"])
def auth_demo_accounts():
    """Return available demo accounts for fast login and inspection."""
    if not settings.demo_mode:
        return []
    return [
        {"email": "superadmin@platform.demo", "role": "super_admin", "role_label": "Super Admin", "organisation": None},
        {"email": "admin@platform.demo", "role": "platform_admin", "role_label": "Platform admin", "organisation": None},
        # FinEdge (C001)
        {"email": "orgadmin@finedge.demo", "role": "org_admin", "role_label": "Organization Admin", "organisation": "FinEdge"},
        {"email": "hr@finedge.demo", "role": "hr_admin", "role_label": "HR administrator", "organisation": "FinEdge"},
        {"email": "head.dataanalytics@finedge.demo", "role": "dept_head", "role_label": "Department head", "organisation": "FinEdge", "department": "Data & Analytics"},
        {"email": "manager.dataanalytics@finedge.demo", "role": "manager", "role_label": "Manager", "organisation": "FinEdge", "department": "Data & Analytics"},
        {"email": "employee@finedge.demo", "role": "employee", "role_label": "Employee", "organisation": "FinEdge"},
        {"email": "fresher@finedge.demo", "role": "employee", "role_label": "Fresher (New Hire Journey)", "organisation": "FinEdge", "journey": "fresher"},
        {"email": "expert@finedge.demo", "role": "expert", "role_label": "Expert reviewer", "organisation": "FinEdge"},
        {"email": "executive@finedge.demo", "role": "executive", "role_label": "Executive", "organisation": "FinEdge"},
        {"email": "analyst@finedge.demo", "role": "analyst", "role_label": "Workforce Analyst", "organisation": "FinEdge"},
        # MediCore (C002)
        {"email": "hr@medicore.demo", "role": "hr_admin", "role_label": "HR administrator", "organisation": "MediCore"},
        {"email": "head.clinical@medicore.demo", "role": "dept_head", "role_label": "Department head", "organisation": "MediCore", "department": "Clinical Informatics"},
        {"email": "manager.clinical@medicore.demo", "role": "manager", "role_label": "Manager", "organisation": "MediCore", "department": "Clinical Informatics"},
        {"email": "employee@medicore.demo", "role": "employee", "role_label": "Employee", "organisation": "MediCore"},
        {"email": "expert@medicore.demo", "role": "expert", "role_label": "Expert reviewer", "organisation": "MediCore"},
        # CloudNova (C003)
        {"email": "hr@cloudnova.demo", "role": "hr_admin", "role_label": "HR administrator", "organisation": "CloudNova"},
        {"email": "head.engineering@cloudnova.demo", "role": "dept_head", "role_label": "Department head", "organisation": "CloudNova", "department": "Software Engineering"},
        {"email": "manager.engineering@cloudnova.demo", "role": "manager", "role_label": "Manager", "organisation": "CloudNova", "department": "Software Engineering"},
        {"email": "employee@cloudnova.demo", "role": "employee", "role_label": "Employee", "organisation": "CloudNova"},
        {"email": "expert@cloudnova.demo", "role": "expert", "role_label": "Expert reviewer", "organisation": "CloudNova"},
    ]


@app.get(f"{settings.api_v1_prefix}/pixels/legacy/{{old_id}}", tags=["pixels"])
def get_pixel_by_legacy_id(old_id: str, db: Session = Depends(get_db)):
    """Resolve legacy Role Skill ID (RS####) or Framework ID (FWR###) to canonical Pixel ID."""
    from sqlalchemy import or_, func
    from app.models import PixelIdCrosswalk
    target = old_id.strip()
    crosswalk = (
        db.query(PixelIdCrosswalk)
        .filter(
            or_(
                func.lower(PixelIdCrosswalk.old_role_skill_id) == target.lower(),
                func.lower(PixelIdCrosswalk.old_framework_id) == target.lower(),
                func.lower(PixelIdCrosswalk.pixel_id) == target.lower(),
            )
        )
        .first()
    )
    if not crosswalk:
        raise HTTPException(status_code=404, detail=f"Legacy ID '{old_id}' not found in pixel crosswalk")
    return {
        "pixel_id": crosswalk.pixel_id,
        "old_role_skill_id": crosswalk.old_role_skill_id,
        "old_framework_id": crosswalk.old_framework_id,
        "role_id": crosswalk.role_id,
        "skill_id": crosswalk.skill_id,
        "lifecycle_status": crosswalk.lifecycle_status,
        "where_it_appears": crosswalk.where_it_appears,
    }


@app.post(
    f"{settings.api_v1_prefix}/auth/forgot-password",
    response_model=ForgotPasswordResponse,
    tags=["auth"],
)
def auth_forgot_password(
    payload: ForgotPasswordRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    """Generate a short-lived password reset token without leaking email existence and dispatch reset email."""
    from app.services.token_service import request_password_reset
    client_ip = request.client.host if request.client else "127.0.0.1"
    user_agent = request.headers.get("user-agent")

    _, token = request_password_reset(
        db,
        email=payload.email,
        ip_address=client_ip,
        user_agent=user_agent,
    )
    expose = bool(
        (settings.expose_reset_link_in_response or settings.email_testing_mode)
        and token is not None
    )
    return ForgotPasswordResponse(
        status="ok",
        message="If an account exists for this email, you will receive password reset instructions.",
        reset_token=token if expose else None,
        reset_path=f"/forgot-password?token={token}" if expose else None,
    )


@app.post(
    f"{settings.api_v1_prefix}/auth/reset-password",
    response_model=ResetPasswordResponse,
    tags=["auth"],
)
def auth_reset_password(
    payload: ResetPasswordRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    """Verify single-use reset token and set a new account password."""
    client_ip = request.client.host if request.client else "127.0.0.1"
    user_agent = request.headers.get("user-agent")
    from app.services.token_service import execute_password_reset
    user = execute_password_reset(
        db,
        token=payload.token,
        new_password=payload.new_password,
        ip_address=client_ip,
        user_agent=user_agent,
    )
    return ResetPasswordResponse(
        status="ok",
        message="Password updated successfully. You can now sign in with your new password.",
        email=user.email,
    )


@app.post(
    f"{settings.api_v1_prefix}/auth/resend-verification",
    tags=["auth"],
)
def auth_resend_verification(
    payload: ResendVerificationRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    """Resend email verification instructions without leaking account existence."""
    from app.services.email.workflows import resend_account_verification
    client_ip = request.client.host if request.client else "127.0.0.1"
    resend_account_verification(db, email=payload.email, ip_address=client_ip)
    return {
        "status": "ok",
        "message": "If an unverified account exists for this email, verification instructions have been sent.",
    }


@app.post(
    f"{settings.api_v1_prefix}/auth/verify-email",
    tags=["auth"],
)
def auth_verify_email(
    payload: VerifyEmailRequest,
    db: Session = Depends(get_db),
):
    """Verify an account email with a single-use verification token."""
    from app.services.email.workflows import verify_account_email
    user = verify_account_email(db, token=payload.token)
    return {
        "status": "ok",
        "message": "Email address verified successfully.",
        "email": user.email,
    }


@app.post(
    f"{settings.api_v1_prefix}/auth/change-email",
    tags=["auth"],
)
def auth_change_email(
    payload: ChangeEmailRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Initiate an email address change request."""
    from app.auth import verify_password
    from app.services.email.workflows import request_email_change

    if not verify_password(payload.current_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Current password is incorrect")

    client_ip = request.client.host if request.client else "127.0.0.1"
    request_email_change(db, user=current_user, new_email=payload.new_email, ip_address=client_ip)
    return {
        "status": "ok",
        "message": "Verification email sent to your new email address.",
    }


@app.post(
    f"{settings.api_v1_prefix}/auth/verify-email-change",
    tags=["auth"],
)
def auth_verify_email_change(
    payload: VerifyEmailChangeRequest,
    db: Session = Depends(get_db),
):
    """Confirm and apply email address change with verification token."""
    from app.services.email.workflows import confirm_email_change
    user = confirm_email_change(db, token=payload.token)
    return {
        "status": "ok",
        "message": "Email address updated successfully.",
        "email": user.email,
    }


@app.get(
    f"{settings.api_v1_prefix}/admin/email-deliveries",
    response_model=EmailDeliveriesResponse,
    tags=["admin"],
)
def admin_email_deliveries(
    status_filter: str | None = Query(default=None, alias="status"),
    email_type: str | None = Query(default=None),
    recipient: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(require_permission("org:manage")),
    db: Session = Depends(get_db),
):
    """List email delivery history and status for operational monitoring."""
    from sqlalchemy import select, func
    from app.models import EmailNotification
    q = select(EmailNotification)
    if status_filter:
        q = q.where(EmailNotification.delivery_status == status_filter)
    if email_type:
        q = q.where(EmailNotification.email_type == email_type)
    if recipient:
        q = q.where(EmailNotification.recipient_email.ilike(f"%{recipient.strip()}%"))

    total = db.scalar(select(func.count()).select_from(q.subquery())) or 0
    items = db.scalars(q.order_by(EmailNotification.created_at.desc()).offset(offset).limit(limit)).all()
    return EmailDeliveriesResponse(items=items, total=total)


@app.get(
    f"{settings.api_v1_prefix}/admin/email-health",
    response_model=EmailHealthResponse,
    tags=["admin"],
)
def admin_email_health(
    current_user: User = Depends(require_permission("org:manage")),
    db: Session = Depends(get_db),
):
    """Operational health monitoring for transactional email delivery."""
    from sqlalchemy import select, func
    from app.models import EmailNotification
    from app.services.email.provider import SmtpEmailProvider
    smtp_provider = SmtpEmailProvider(settings)
    is_cfg = smtp_provider.is_configured()
    is_test = smtp_provider._is_test_environment()

    total_acc = db.scalar(select(func.count(EmailNotification.id)).where(EmailNotification.delivery_status == "accepted_by_provider")) or 0
    total_failed = db.scalar(select(func.count(EmailNotification.id)).where(EmailNotification.delivery_status == "failed")) or 0
    total_queued = db.scalar(select(func.count(EmailNotification.id)).where(EmailNotification.delivery_status == "queued")) or 0

    last_fail = db.execute(
        select(EmailNotification.error_detail).where(EmailNotification.delivery_status == "failed").order_by(EmailNotification.created_at.desc()).limit(1)
    ).scalar_one_or_none()

    overall_status = "healthy" if is_cfg else "unconfigured"
    if total_failed > 0 and total_acc == 0:
        overall_status = "degraded"

    return EmailHealthResponse(
        smtp_host=settings.smtp_host or "(none)",
        smtp_port=settings.smtp_port,
        smtp_use_tls=settings.smtp_use_tls,
        smtp_from_email=settings.smtp_from_email,
        is_configured=is_cfg,
        is_test_mode=is_test,
        status=overall_status,
        total_accepted=total_acc,
        total_failed=total_failed,
        total_queued=total_queued,
        last_error=last_fail,
    )


@app.get(
    f"{settings.api_v1_prefix}/roles/suggestions",
    response_model=list[RoleSuggestionOut],
    tags=["frameworks"],
)
def api_role_suggestions(
    q: str | None = Query(default=None, description="Optional search text"),
    limit: int = Query(default=40, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
):
    """Return canonical role suggestions from the verified knowledge base and AI catalog."""
    return list_role_suggestions(db, q=q, limit=limit, company_id=("__PUBLIC_CATALOG__" if current_user is None else ((current_user.company_id or "__UNASSIGNED__") if current_user.role not in ("platform_admin", "super_admin") else None)))


@app.get(
    f"{settings.api_v1_prefix}/roles/search",
    response_model=RoleSearchResponse,
    tags=["frameworks"],
)
def api_role_search(
    q: str | None = Query(default=None, description="Search keyword or abbreviation (e.g. JR, SR, DEV, QA, MD, CNC)"),
    limit: int = Query(default=40, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
):
    """Expand search abbreviations/synonyms and search across role name, skill, domain, and industry."""
    res = search_roles_expanded(db, q=q, limit=limit, company_id=("__PUBLIC_CATALOG__" if current_user is None else ((current_user.company_id or "__UNASSIGNED__") if current_user.role not in ("platform_admin", "super_admin") else None)))
    if q and q.strip():
        from app.models import RoleResolutionAudit
        try:
            db.add(
                RoleResolutionAudit(
                    query=q.strip(),
                    company_id=current_user.company_id if current_user else None,
                    actor_user_id=current_user.id if current_user else None,
                    status="searched",
                    canonical_role_id=None,
                    resolution_json={"total_results": len(res.get("results", [])), "query": q.strip()},
                )
            )
            db.commit()
        except Exception:
            db.rollback()
    return res


@app.get(
    f"{settings.api_v1_prefix}/roles/resolve",
    tags=["frameworks"],
)
def api_resolve_role(
    q: str = Query(..., min_length=1, max_length=255, description="Search keyword or abbreviation (e.g. CFO, PM, Auditor)"),
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
):
    """Resolve role abbreviation, ambiguous roles, or canonical titles."""
    result=resolve_role_input(db, query=q, company_id=("__PUBLIC_CATALOG__" if current_user is None else ((current_user.company_id or "__UNASSIGNED__") if current_user.role not in ("platform_admin", "super_admin") else None)))
    from app.models import RoleResolutionAudit, RoleAbbreviationMapping
    cid=result.get("canonical_role_id")
    known=db.query(RoleAbbreviationMapping).filter_by(canonical_role_id=cid).first() if cid else None
    db.add(RoleResolutionAudit(query=q,company_id=current_user.company_id if current_user else None,actor_user_id=current_user.id if current_user else None,status=result["status"],canonical_role_id=cid if known else None,resolution_json=result))
    db.commit()
    return result


@app.get(
    f"{settings.api_v1_prefix}/filters",
    response_model=FilterOptionsOut,
    tags=["frameworks"],
)
def api_filter_options(db: Session = Depends(get_db)):
    """Return known domains, industries, and geographies for search filters."""
    return get_filter_options(db)


@app.get(
    f"{settings.api_v1_prefix}/taxonomy",
    tags=["taxonomy"],
)
def api_get_taxonomy(db: Session = Depends(get_db)):
    """Return configurable Domain -> Role -> Technology Stack hierarchy."""
    return {"domains": get_taxonomy_hierarchy(db)}


@app.post(
    f"{settings.api_v1_prefix}/taxonomy/domains",
    status_code=status.HTTP_201_CREATED,
    tags=["taxonomy"],
)
def api_create_taxonomy_domain(
    payload: dict,
    current_user: User = Depends(require_permission("collection:write")),
    db: Session = Depends(get_db),
):
    """Super Admin: add a new IT domain to master taxonomy."""
    name = str(payload.get("name") or "").strip()
    if not name:
        raise HTTPException(status_code=422, detail="Domain name is required.")
    try:
        return create_taxonomy_domain(
            db, name=name, description=payload.get("description")
        )
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@app.post(
    f"{settings.api_v1_prefix}/taxonomy/roles",
    status_code=status.HTTP_201_CREATED,
    tags=["taxonomy"],
)
def api_create_taxonomy_role(
    payload: dict,
    current_user: User = Depends(require_permission("collection:write")),
    db: Session = Depends(get_db),
):
    """Super Admin: add a new job role under a domain."""
    name = str(payload.get("name") or "").strip()
    domain_id = payload.get("domain_id")
    if not name or not domain_id:
        raise HTTPException(status_code=422, detail="domain_id and role name are required.")
    try:
        return create_taxonomy_role(
            db,
            domain_id=int(domain_id),
            name=name,
            default_industry=str(
                payload.get("default_industry") or "Information Technology Services"
            ),
            description=payload.get("description"),
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post(
    f"{settings.api_v1_prefix}/taxonomy/stacks",
    status_code=status.HTTP_201_CREATED,
    tags=["taxonomy"],
)
def api_create_taxonomy_stack(
    payload: dict,
    current_user: User = Depends(require_permission("collection:write")),
    db: Session = Depends(get_db),
):
    """Super Admin: add a new technology stack under a job role."""
    name = str(payload.get("name") or "").strip()
    role_id = payload.get("role_id")
    skills = payload.get("skills") or []
    if not name or not role_id:
        raise HTTPException(status_code=422, detail="role_id and stack name are required.")
    try:
        return create_taxonomy_stack(
            db,
            role_id=int(role_id),
            name=name,
            skills=skills,
            experience_notes=payload.get("experience_notes"),
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


_REGEN_RATE_LIMIT: dict[str, list[float]] = {}


@app.post(
    f"{settings.api_v1_prefix}/frameworks/generate",
    response_model=GeneratedFrameworkResponse,
    tags=["frameworks"],
)
def api_generate_framework(
    payload: GenerateFrameworkRequest,
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    """Generate an evidence-aware Role Skill Framework (KB first, LLM fallback)."""
    if current_user is not None:
        user_perms = set(get_permissions_for_role(current_user.role))
        if hasattr(current_user, "custom_permissions") and current_user.custom_permissions:
            user_perms.update(current_user.custom_permissions)
        if "support:framework_read" in user_perms or current_user.role == "support" or getattr(current_user, "is_support", False):
            if not (user_perms & {"mapping:propose", "library:review"}):
                raise HTTPException(
                    status_code=403,
                    detail="Support team has limited read access and cannot generate frameworks.",
                )
        if current_user.role == "employee" and current_user.company_id is not None:
            raise HTTPException(
                status_code=403,
                detail="Employees cannot generate role frameworks. View published role requirements in My Skills or Career Navigator.",
            )
        if current_user.role in ("manager", "dept_head"):
            raise HTTPException(
                status_code=403,
                detail="Managers cannot generate role frameworks. Read-only published role requirements are available within Team Skills.",
            )
        if current_user.role == "org_admin":
            raise HTTPException(
                status_code=403,
                detail="Organization Admins cannot generate standalone frameworks. Use Organization Setup to govern roles.",
            )
    if payload.regenerate or payload.force_refresh:
        if current_user is None or current_user.role not in ("hr_admin", "super_admin", "platform_admin", "expert"):
            raise HTTPException(
                status_code=403,
                detail="Regenerating or force-refreshing frameworks requires HR Admin, Expert, or Platform Admin privileges.",
            )
        import time
        now_ts = time.time()
        rl_key = f"regen:{current_user.id}"
        _REGEN_RATE_LIMIT.setdefault(rl_key, [])
        _REGEN_RATE_LIMIT[rl_key] = [t for t in _REGEN_RATE_LIMIT[rl_key] if now_ts - t < 60.0]
        if len(_REGEN_RATE_LIMIT[rl_key]) >= 10:
            raise HTTPException(
                status_code=429,
                detail="Rate limit exceeded for framework regeneration. Please wait before retrying.",
            )
        _REGEN_RATE_LIMIT[rl_key].append(now_ts)
        import logging
        logging.getLogger(__name__).info(
            "AUDIT: Framework regenerate/force_refresh requested by user_id=%s role=%s job_role=%s",
            current_user.id,
            current_user.role,
            payload.job_role,
        )
    try:
        return generate_role_framework(
            db,
            job_role=payload.job_role,
            canonical_role_id=payload.canonical_role_id,
            original_query=payload.original_query,
            domain=payload.domain,
            industry=payload.industry,
            geography=payload.geography,
            experience_level=payload.experience_level,
            seniority=payload.seniority,
            skill_trend=payload.skill_trend,
            tech_stacks=payload.tech_stacks,
            start_date=payload.start_date,
            end_date=payload.end_date,
            created_by_user_id=current_user.id if current_user else None,
            public_only=current_user is None or current_user.company_id is None,
            regenerate=bool(payload.regenerate or payload.force_refresh),
        )
    except HTTPException:
        raise
    except Exception as exc:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Framework generation failed. Retry or contact an administrator.")


@app.get(
    f"{settings.api_v1_prefix}/frameworks/explain",
    tags=["frameworks"],
)
def api_explain_framework_skill(
    role_name: str = Query(..., min_length=1),
    skill_name: str = Query(..., min_length=1),
    level: int = Query(default=3, ge=1, le=5),
):
    """Retrieve explainable AI recommendations with source attribution and rationale (Capability 9)."""
    from app.services.explainable_ai_service import explain_recommendation
    return explain_recommendation(role_name, skill_name, level)


from app.services.manual_framework import ManualFrameworkRequest, submit_manual_framework


@app.post(f"{settings.api_v1_prefix}/frameworks/manual-review", status_code=201, tags=["frameworks"])
def api_submit_manual_framework(
    payload: ManualFrameworkRequest,
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    if current_user is not None and current_user.role not in ("hr_admin", "expert", "super_admin", "platform_admin"):
        raise HTTPException(status_code=403, detail="Submitting manual frameworks requires HR Admin or Framework Validator privileges.")
    return submit_manual_framework(db, payload, current_user)


@app.get(
    f"{settings.api_v1_prefix}/frameworks/{{pixel_id}}",
    response_model=GeneratedFrameworkResponse,
    tags=["frameworks"],
)
def api_get_framework(pixel_id: str, db: Session = Depends(get_db), current_user: User | None = Depends(get_optional_user)):
    """Retrieve a previously generated Role Skill Framework snapshot."""
    return get_generated_framework(db, pixel_id, user=current_user)


@app.get(
    f"{settings.api_v1_prefix}/frameworks/{{pixel_id}}/export",
    tags=["frameworks"],
)
def api_export_framework(
    pixel_id: str,
    format: str = Query(default="csv", pattern="^(csv|json)$"),
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
):
    """Export a generated Role Skill Framework as CSV or JSON."""
    payload = get_generated_framework(db, pixel_id, user=current_user)
    if format == "json":
        return payload
    csv_text = export_framework_csv(payload)
    return Response(
        content=csv_text,
        media_type="text/csv",
        headers={
            "Content-Disposition": f'attachment; filename="{pixel_id}.csv"'
        },
    )


@app.get(
    f"{settings.api_v1_prefix}/frameworks/{{pixel_id}}/diff",
    tags=["frameworks"],
)
def api_get_framework_diff(
    pixel_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve side-by-side comparison between published framework and pending draft changes."""
    from app.services.framework_diff_engine import get_framework_diff
    return get_framework_diff(db, pixel_id, user=current_user)


@app.post(
    f"{settings.api_v1_prefix}/frameworks/{{pixel_id}}/draft",
    tags=["frameworks"],
)
def api_save_framework_draft(
    pixel_id: str,
    draft_payload: dict[str, Any] = Body(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Save or update draft modifications for a framework."""
    if current_user.role not in ("hr_admin", "expert", "org_admin", "platform_admin", "super_admin"):
        raise HTTPException(status_code=403, detail="Draft modifications require HR Admin or Framework Validator privileges.")
    from app.services.framework_diff_engine import save_framework_draft
    return save_framework_draft(db, pixel_id, draft_payload, user=current_user)


@app.post(
    f"{settings.api_v1_prefix}/frameworks/{{pixel_id}}/publish",
    tags=["frameworks"],
)
def api_publish_framework(
    pixel_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Publish draft framework changes, freeze immutable snapshot, and cascade gap recalculations."""
    if current_user is not None:
        user_perms = set(get_permissions_for_role(current_user.role))
        if hasattr(current_user, "custom_permissions") and current_user.custom_permissions:
            user_perms.update(current_user.custom_permissions)
        if "mapping:approve" not in user_perms and current_user.role not in ("hr_admin", "super_admin"):
            raise HTTPException(
                status_code=403,
                detail="Publishing frameworks requires HR Admin or mapping:approve permission. Framework Validators can only propose drafts.",
            )
    from app.services.cascading_recalculation_service import publish_framework
    return publish_framework(db, pixel_id, user=current_user)


@app.get(
    f"{settings.api_v1_prefix}/notifications",
    tags=["notifications"],
)
def api_get_notifications(
    unread_only: bool = Query(default=False),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List in-app notifications for authenticated user (Capability 11)."""
    from app.services.notification_service import list_user_notifications
    return list_user_notifications(db, current_user, unread_only=unread_only)


@app.patch(
    f"{settings.api_v1_prefix}/notifications/{{notification_id}}/read",
    tags=["notifications"],
)
def api_mark_notification_read(
    notification_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Mark a notification as read (Capability 11)."""
    from app.services.notification_service import mark_notification_as_read
    return mark_notification_as_read(db, notification_id, current_user)


@app.post(
    f"{settings.api_v1_prefix}/notifications/mark-all-read",
    tags=["notifications"],
)
def api_mark_all_notifications_read(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Mark all notifications as read (Capability 11)."""
    from app.services.notification_service import mark_all_notifications_as_read
    return mark_all_notifications_as_read(db, current_user)


@app.post(
    f"{settings.api_v1_prefix}/jobs/skills/bulk-import",
    status_code=status.HTTP_202_ACCEPTED,
    tags=["jobs"],
)
def api_bulk_import_skills_job(
    payload: dict[str, Any] = Body(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Trigger background bulk skill import with durable tracking (Capability 10)."""
    from app.services.background_job_service import create_job, execute_bulk_import_task
    skills = payload.get("skills", [])
    job = create_job(db, job_type="IMPORT", tenant_id=current_user.company_id, initial_payload={"count": len(skills)})
    execute_bulk_import_task(job.job_id, skills, tenant_id=current_user.company_id)
    return {"job_id": job.job_id, "status": "QUEUED", "message": "Bulk import job queued"}


@app.get(
    f"{settings.api_v1_prefix}/jobs/{{job_id}}",
    tags=["jobs"],
)
def api_get_job_status(
    job_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Poll status and progress of a background job (Capability 10)."""
    from app.services.background_job_service import get_job
    return get_job(db, job_id, tenant_id=current_user.company_id)


@app.post(
    f"{settings.api_v1_prefix}/market-datasets/postings",
    response_model=MarketDatasetIngestResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["market-data"],
)
def api_ingest_market_postings(
    payload: MarketDatasetIngestRequest,
    current_user: User = Depends(require_permission("collection:write")),
    db: Session = Depends(get_db),
):
    """Ingest real deduplicated job-posting records for market trend calculation."""
    return ingest_market_postings(
        db,
        source_name=payload.source_name,
        source_type=payload.source_type,
        license_note=payload.license_note,
        postings=[p.model_dump() for p in payload.postings],
    )


@app.post(
    f"{settings.api_v1_prefix}/market-datasets/upload-csv",
    response_model=MarketDatasetIngestResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["market-data"],
)
def api_upload_market_postings_csv(
    payload: MarketCsvUploadRequest,
    current_user: User = Depends(require_permission("collection:write")),
    db: Session = Depends(get_db),
):
    """Ingest real deduplicated job-posting records from CSV text."""
    try:
        return ingest_market_postings_csv(
            db,
            source_name=payload.source_name,
            source_type=payload.source_type,
            license_note=payload.license_note,
            csv_text=payload.csv_text,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc


@app.post(
    f"{settings.api_v1_prefix}/market-datasets/upload-csv-file",
    response_model=MarketDatasetIngestResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["market-data"],
)
def api_upload_market_postings_csv_file(
    file: UploadFile = File(...),
    source_name: str = Form(..., min_length=1, max_length=255),
    source_type: str = Form(default="job_board", max_length=64),
    license_note: str | None = Form(default=None),
    current_user: User = Depends(require_permission("collection:write")),
    db: Session = Depends(get_db),
):
    """Ingest real deduplicated job-posting records from an uploaded .csv file."""
    filename = (file.filename or "").lower()
    if not filename.endswith(".csv"):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invalid file format. Please upload a .csv file.",
        )
    raw_bytes = file.file.read()
    try:
        csv_text = raw_bytes.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="CSV file must be UTF-8 encoded.",
        ) from exc
    if not csv_text.strip():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Uploaded CSV file is empty.",
        )
    try:
        return ingest_market_postings_csv(
            db,
            source_name=source_name,
            source_type=source_type,
            license_note=license_note,
            csv_text=csv_text,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc


@app.delete(
    f"{settings.api_v1_prefix}/market-datasets/sources/{{source_id}}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["market-data"],
)
def api_delete_market_source(
    source_id: int,
    current_user: User = Depends(require_permission("collection:write")),
    db: Session = Depends(get_db),
):
    """Delete an imported market dataset source and its postings (Super Admin only)."""
    deleted = delete_market_source(db, source_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Market dataset source not found.",
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.get(
    f"{settings.api_v1_prefix}/market-datasets/summary",
    response_model=MarketDatasetSummaryOut,
    tags=["market-data"],
)
def api_market_dataset_summary(
    limit: int = 500,
    db: Session = Depends(get_db),
):
    """Return collected market dataset sources and posting segment counts."""
    return get_market_dataset_summary(db, limit=limit)


# ---------------------------------------------------------------------------
# Phase 5: Organization Portal (HR, Managers, Employees - strictly org-scoped)
# ---------------------------------------------------------------------------


@app.get(
    f"{settings.api_v1_prefix}/org/companies",
    response_model=list[OrgCompanyOut],
    tags=["org-portal"],
)
def api_org_companies(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    scoped_company_id = get_scoped_company_id(current_user)
    return list_org_companies(db, company_id=scoped_company_id)


@app.post(
    f"{settings.api_v1_prefix}/org/companies",
    response_model=OrgCompanyOut,
    status_code=status.HTTP_201_CREATED,
    tags=["org-portal"],
)
def api_create_company(
    payload: OrgCompanyCreateInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    import re
    # Phase 1: Only Platform-level administrators may provision new tenant organizations
    if current_user.role not in ("platform_admin", "super_admin"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Platform administrator permission required to provision new organizations",
        )

    clean_name = payload.name.strip()
    if len(clean_name) < 2:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Organisation name must be at least 2 characters")

    industry = payload.industry.strip() if payload.industry else ""
    industry_domain = payload.industry_domain.strip() if payload.industry_domain else ""
    if len(industry) < 2:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Industry is required and must be at least 2 characters")
    if len(industry_domain) < 2:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Industry domain is required and must be at least 2 characters")

    # Prevent duplicate organization creation
    existing = db.execute(select(Company).where(func.lower(Company.name) == clean_name.lower())).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"An organisation with the name '{clean_name}' already exists")

    from uuid import uuid4
    cid = f"C{uuid4().hex[:10].upper()}"
    comp = Company(
        id=cid,
        name=clean_name,
        industry=industry,
        industry_domain=industry_domain,
    )
    db.add(comp)
    db.flush()

    # Provision initial standard departments
    default_depts = [
        ("Engineering & Technology", "Core engineering, platform infrastructure, and software delivery"),
        ("Operations & Administration", "Operational workflows, facilities, and administration"),
        ("Product & Strategy", "Product lifecycle, roadmap management, and analytics"),
    ]
    created_depts = []
    for idx, (dname, ddesc) in enumerate(default_depts, 1):
        did = f"{cid}-D{idx:02d}"
        d = Department(id=did, company_id=cid, name=dname)
        db.add(d)
        created_depts.append({"id": did, "company_id": cid, "name": dname})
    db.flush()

    # Provision initial administrator account with strict validation
    if payload.admin_email:
        from app.auth import hash_password
        admin_email = payload.admin_email.strip().lower()
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", admin_email):
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="A valid administrator email address is required")

        # Account uniqueness across entire platform
        if db.execute(select(User).where(User.email == admin_email)).scalar_one_or_none():
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"An account with email '{admin_email}' already exists")

        admin_password = payload.admin_password or "AdminPass123!"
        if len(admin_password) < 8:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Administrator password must be at least 8 characters")

        admin_user = User(
            email=admin_email,
            full_name=(payload.admin_full_name or f"{clean_name} Administrator").strip(),
            hashed_password=hash_password(admin_password),
            role="org_admin",  # Phase 1: Initial organization administrator must be org_admin
            company_id=cid,
            employee_id=None,
            is_active=True,
        )
        db.add(admin_user)
        db.flush()

    db.commit()
    return {
        "id": comp.id,
        "name": comp.name,
        "industry": comp.industry,
        "industry_domain": comp.industry_domain,
        "department_count": len(created_depts),
        "role_count": 0,
        "departments": created_depts,
    }


@app.get(
    f"{settings.api_v1_prefix}/org/roles",
    response_model=list[OrgRoleSummaryOut],
    tags=["org-portal"],
)
def api_org_roles(
    q: str | None = Query(default=None),
    company: str | None = Query(default=None),
    department: str | None = Query(default=None),
    skill_trend: str | None = Query(default=None, description="Filter roles by skill trend: Current, Emerging, or Declining"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    scoped_company_id = get_scoped_company_id(current_user)
    return search_org_roles(
        db,
        q=q,
        company=company,
        department=department,
        skill_trend=skill_trend,
        scoped_company_id=scoped_company_id,
    )


@app.get(
    f"{settings.api_v1_prefix}/org/roles/{{role_id}}",
    response_model=OrgRoleDetailOut,
    tags=["org-portal"],
)
def api_org_role_detail(
    role_id: str,
    skill_trend: str | None = Query(default=None, description="Filter active skills by trend: Current, Emerging, or Declining"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    scoped_company_id = get_scoped_company_id(current_user)
    return get_org_role_detail(
        db, role_id, skill_trend=skill_trend, scoped_company_id=scoped_company_id
    )


@app.get(
    f"{settings.api_v1_prefix}/org/roles/{{role_id}}/archived-skills",
    response_model=OrgRoleArchivedSkillsOut,
    tags=["org-portal"],
)
def api_org_role_archived(
    role_id: str,
    current_user: User = Depends(require_permission("archive:read")),
    db: Session = Depends(get_db),
):
    scoped_company_id = get_scoped_company_id(current_user)
    return get_org_role_archived_skills(db, role_id, scoped_company_id=scoped_company_id)


@app.get(
    f"{settings.api_v1_prefix}/org/role-skill-mappings/{{pixel_id}}/archive-check",
    tags=["org-portal"],
)
def api_org_archive_check(
    pixel_id: str,
    current_user: User = Depends(require_permission("archive:read")),
    db: Session = Depends(get_db),
):
    """Check if archiving this mapping requires approval or confirmation according to policy."""
    from app.models import RoleSkillMapping
    from sqlalchemy import func
    mapping = db.get(RoleSkillMapping, pixel_id)
    if not mapping:
        raise HTTPException(status_code=404, detail=f"Mapping {pixel_id} not found")
    scoped_company_id = get_scoped_company_id(current_user)
    if scoped_company_id and mapping.company_id != scoped_company_id:
        raise HTTPException(status_code=403, detail="Access denied: mapping belongs to another organization")

    active_count = db.query(func.count(RoleSkillMapping.pixel_id)).filter(
        RoleSkillMapping.role_id == mapping.role_id,
        RoleSkillMapping.lifecycle_status == "Active",
    ).scalar() or 0

    if active_count <= 1:
        return {"needs": True, "why": "last_active_mapping"}

    if mapping.requirement_type == "Mandatory":
        return {"needs": True, "why": "mandatory_requirement"}

    return {"needs": False, "why": "standard_archive"}


@app.post(
    f"{settings.api_v1_prefix}/org/role-skill-mappings/{{pixel_id}}/archive",
    tags=["org-portal"],
)
def api_org_archive_mapping(
    pixel_id: str,
    payload: ArchiveMappingRequest,
    current_user: User = Depends(require_permission("archive:write")),
    db: Session = Depends(get_db),
):
    scoped_company_id = get_scoped_company_id(current_user)
    return archive_mapping(
        db,
        pixel_id=pixel_id,
        reason_category=payload.reason_category,
        reason=payload.reason,
        confirm_last_active=payload.confirm_last_active or payload.confirm,
        actor_user_id=current_user.id,
        scoped_company_id=scoped_company_id,
    )


@app.post(
    f"{settings.api_v1_prefix}/org/role-skill-mappings/{{pixel_id}}/restore",
    tags=["org-portal"],
)
def api_org_restore_mapping(
    pixel_id: str,
    payload: RestoreMappingRequest,
    current_user: User = Depends(require_permission("archive:write")),
    db: Session = Depends(get_db),
):
    scoped_company_id = get_scoped_company_id(current_user)
    return restore_mapping(
        db,
        pixel_id=pixel_id,
        reason=payload.reason,
        actor_user_id=current_user.id,
        scoped_company_id=scoped_company_id,
    )


def _org_employee_department(db: Session, user: User, employee_id: str | None = None) -> str | None:
    if user.role == "employee" and not user.employee_id:
        raise HTTPException(403, "An assigned employee record is required")
    if user.role != "dept_head":
        return None
    head = db.get(Employee, user.employee_id) if user.employee_id else None
    if not head or head.company_id != user.company_id:
        raise HTTPException(403, "An assigned department is required")
    if employee_id is not None:
        target = db.get(Employee, employee_id)
        if not target or target.company_id != head.company_id or target.department_id != head.department_id:
            raise HTTPException(404, "Employee not found in the assigned department")
    return head.department_id


@app.get(
    f"{settings.api_v1_prefix}/org/employees",
    response_model=list[OrgEmployeeSummaryOut],
    tags=["org-portal"],
)
def api_org_employees(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    scoped_company_id = get_scoped_company_id(current_user)
    only_emp = current_user.employee_id if current_user.role == "employee" else None
    mgr_emp = current_user.employee_id if current_user.role == "manager" else None
    if current_user.role == "employee" and not only_emp:
        return []
    return list_org_employees(
        db,
        scoped_company_id=scoped_company_id,
        only_employee_id=only_emp,
        manager_employee_id=mgr_emp,
        department_id=_org_employee_department(db, current_user),
    )


@app.get(
    f"{settings.api_v1_prefix}/org/employees/{{employee_id}}/preview",
    tags=["org-portal"],
)
def api_org_employee_preview(
    employee_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Secure read-only employee-view preview for authorized administrators and managers."""
    return get_employee_preview_data(db, employee_id, current_user)


@app.get(
    f"{settings.api_v1_prefix}/org/employees/{{employee_id}}/gaps/{{role_id}}",
    response_model=EmployeeRoleGapsOut,
    tags=["org-portal"],
)
def api_org_employee_gaps(
    employee_id: str,
    role_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    scoped_company_id = get_scoped_company_id(current_user)
    _org_employee_department(db, current_user, employee_id)
    only_emp = current_user.employee_id if current_user.role == "employee" else None
    mgr_emp = current_user.employee_id if current_user.role == "manager" else None
    return get_employee_role_gaps(
        db,
        employee_id,
        role_id,
        scoped_company_id=scoped_company_id,
        only_employee_id=only_emp,
        manager_employee_id=mgr_emp,
    )


@app.get(
    f"{settings.api_v1_prefix}/org/employees/{{employee_id}}/career-readiness/{{role_id}}",
    response_model=CareerReadinessOut,
    tags=["org-portal"],
)
def api_org_employee_career_readiness(
    employee_id: str,
    role_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    scoped_company_id = get_scoped_company_id(current_user)
    _org_employee_department(db, current_user, employee_id)
    only_emp = current_user.employee_id if current_user.role == "employee" else None
    mgr_emp = current_user.employee_id if current_user.role == "manager" else None
    return get_employee_career_readiness(
        db,
        employee_id,
        role_id,
        scoped_company_id=scoped_company_id,
        only_employee_id=only_emp,
        manager_employee_id=mgr_emp,
    )


@app.get(
    f"{settings.api_v1_prefix}/org/employees/{{employee_id}}/assessments",
    tags=["org-portal"],
)
def api_org_employee_all_assessments(
    employee_id: str,
    skill_id: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    scoped_company_id = get_scoped_company_id(current_user)
    _org_employee_department(db, current_user, employee_id)
    only_emp = current_user.employee_id if current_user.role == "employee" else None
    mgr_emp = current_user.employee_id if current_user.role == "manager" else None
    return get_employee_all_assessments(
        db,
        employee_id,
        skill_id=skill_id,
        limit=limit,
        offset=offset,
        scoped_company_id=scoped_company_id,
        only_employee_id=only_emp,
        manager_employee_id=mgr_emp,
    )


@app.get(
    f"{settings.api_v1_prefix}/org/employees/{{employee_id}}/skills/{{skill_id}}/assessments",
    response_model=AssessmentHistoryPageOut,
    tags=["org-portal"],
)
def api_org_employee_assessments(
    employee_id: str,
    skill_id: str,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    scoped_company_id = get_scoped_company_id(current_user)
    _org_employee_department(db, current_user, employee_id)
    only_emp = current_user.employee_id if current_user.role == "employee" else None
    mgr_emp = current_user.employee_id if current_user.role == "manager" else None
    return get_employee_skill_assessments(
        db,
        employee_id,
        skill_id,
        limit=limit,
        offset=offset,
        scoped_company_id=scoped_company_id,
        only_employee_id=only_emp,
        manager_employee_id=mgr_emp,
    )


@app.post(
    f"{settings.api_v1_prefix}/org/assessments",
    response_model=AssessmentCreatedOut,
    status_code=status.HTTP_201_CREATED,
    tags=["org-portal"],
)
def api_org_create_assessment(
    payload: CreateAssessmentRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    scoped_company_id = get_scoped_company_id(current_user)
    rec = record_assessment(
        db,
        employee_id=payload.employee_id,
        skill_id=payload.skill_id,
        assessed_level=payload.assessed_level,
        provenance=payload.provenance,
        assessed_on=payload.assessed_on,
        assessor_name=payload.assessor_name,
        evidence=payload.evidence,
        source_system=payload.source_system,
        source_key=payload.source_key,
        actor_user_id=current_user.id,
        actor_role=current_user.role,
        actor_company_id=scoped_company_id,
        actor_employee_id=current_user.employee_id,
        is_synthetic_demo=False,
    )
    return AssessmentCreatedOut(
        id=rec.id,
        assessment_uid=rec.assessment_uid,
        company_id=rec.company_id,
        employee_id=rec.employee_id,
        skill_id=rec.skill_id,
        assessed_level=rec.assessed_level,
        provenance=rec.provenance,
        assessed_on=rec.assessed_on,
        assessor_id=rec.assessor_id,
        assessor_name=rec.assessor_name,
        evidence=rec.evidence,
        source_system=rec.source_system,
        is_synthetic_demo=rec.is_synthetic_demo,
        recorded_at=rec.recorded_at,
    )


# ---------------------------------------------------------------------------
# Phase 5: Admin Portal (Approvals & KB Reconciliation)
# ---------------------------------------------------------------------------


@app.get(
    f"{settings.api_v1_prefix}/admin/frameworks",
    response_model=list[AdminFrameworkSummaryOut],
    tags=["admin-portal"],
)
def api_admin_list_frameworks(
    provider: str | None = Query(default=None),
    approval_status: str | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    current_user: User = Depends(require_permission("approval:write")),
    db: Session = Depends(get_db),
):
    _ = current_user
    return list_generated_frameworks(db, limit=limit, provider=provider, approval_status=approval_status)


@app.get(
    f"{settings.api_v1_prefix}/admin/knowledge-registry/summary",
    response_model=AIKnowledgeRegistrySummaryOut,
    tags=["admin-portal"],
)
def api_admin_knowledge_registry_summary(
    company_id: str | None = Query(default=None),
    current_user: User = Depends(require_permission("approval:write")),
    db: Session = Depends(get_db),
):
    _ = current_user
    return get_ai_knowledge_registry_summary(db, company_id=company_id)


@app.post(
    f"{settings.api_v1_prefix}/admin/frameworks/{{pixel_id}}/decision",
    response_model=AdminApprovalOut,
    tags=["admin-portal"],
)
def api_admin_decide_framework(
    pixel_id: str,
    payload: AdminApprovalRequest,
    current_user: User = Depends(require_permission("approval:write")),
    db: Session = Depends(get_db),
):
    return decide_framework_approval(
        db,
        pixel_id=pixel_id,
        decision=payload.decision,
        reviewer_user_id=current_user.id,
        decision_note=payload.decision_note,
    )


@app.get(
    f"{settings.api_v1_prefix}/admin/reconciliation",
    response_model=ReconciliationResponse,
    tags=["admin-portal"],
)
def api_admin_reconciliation(
    current_user: User = Depends(require_permission("approval:write")),
    db: Session = Depends(get_db),
):
    _ = current_user
    return get_admin_reconciliation(db)


@app.get(
    f"{settings.api_v1_prefix}/admin/health",
    response_model=AdminSystemHealthOut,
    tags=["admin-portal"],
)
def api_admin_health(
    current_user: User = Depends(require_permission("approval:write")),
    db: Session = Depends(get_db),
):
    _ = current_user
    return get_admin_system_health(db)


@app.get(
    f"{settings.api_v1_prefix}/admin/overview",
    tags=["admin-portal"],
)
def api_admin_overview(
    domain: str | None = Query(default=None),
    category: str | None = Query(default=None),
    trend: str | None = Query(default=None),
    company_id: str | None = Query(default=None),
    current_user: User = Depends(require_permission("approval:write")),
    db: Session = Depends(get_db),
):
    _ = current_user
    return get_platform_admin_overview(
        db,
        domain=domain,
        category=category,
        trend=trend,
        company_id=company_id,
    )


@app.post(
    f"{settings.api_v1_prefix}/admin/test-cleanup",
    response_model=AdminTestCleanupOut,
    tags=["admin-portal"],
)
def api_admin_test_cleanup(
    current_user: User = Depends(require_permission("approval:write")),
    db: Session = Depends(get_db),
):
    _ = current_user
    return cleanup_test_data(db)


# ---------------------------------------------------------------------------
# Adaptive Skill Mapping & Competency Breakdown Endpoints
# ---------------------------------------------------------------------------

def _require_competency_visibility(db, skill_id, user):
    from app.models import SkillLibraryMetadata

    metadata = db.get(SkillLibraryMetadata, skill_id)
    if metadata and metadata.company_id and (
        not user or (user.role not in ("platform_admin", "super_admin") and user.company_id != metadata.company_id)
    ):
        raise HTTPException(404, "Skill not found")


@app.get(
    f"{settings.api_v1_prefix}/skills/{{skill_id}}/competencies",
    response_model=list[SkillCompetencyOut],
    tags=["skills"],
)
def api_get_skill_competencies(
    skill_id: str,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
):
    _require_competency_visibility(db, skill_id, current_user)
    return get_skill_competencies(db, skill_id)


@app.get(
    f"{settings.api_v1_prefix}/skills/{{skill_id}}/competencies/{{level}}",
    response_model=SkillCompetencyOut,
    tags=["skills"],
)
def api_get_skill_level_competency(
    skill_id: str,
    level: int,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
):
    _require_competency_visibility(db, skill_id, current_user)
    comp = get_skill_level_competency(db, skill_id, level)
    if not comp:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Competency breakdown for skill '{skill_id}' level {level} not found",
        )
    return comp


class CompareSpecializationsRequest(BaseModel):
    role_a: str = Field(..., description="First role name (e.g. Python Backend Developer)")
    role_b: str = Field(..., description="Second role name (e.g. Python AI/ML Engineer)")


@app.post(
    f"{settings.api_v1_prefix}/roles/compare-specializations",
    tags=["skills"],
)
def api_compare_specializations(
    req: CompareSpecializationsRequest,
):
    try:
        return compare_role_specializations(req.role_a, req.role_b)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

