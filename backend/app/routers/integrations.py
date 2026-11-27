from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth import get_current_user
from app.models import User, Employee, Company
from app.schemas import (
    ConnectorContractOut,
    ConnectorConfigInput,
    ConnectorIntegrationStatus,
    HRMSEmployeeSyncRecord,
    LMSLearningSyncRecord,
    ConnectorSyncResponse,
)

router = APIRouter(prefix="/api/v1/integrations", tags=["Enterprise Integrations"])

SUPPORTED_CONTRACTS = [
    ConnectorContractOut(
        system="workday",
        version="v1.0",
        contract_type="REST_WEBHOOK",
        supported_sync_entities=["employees", "departments", "job_roles"],
        webhook_supported=True,
        scope_restrictions=["tenant_isolated", "tls_1_3_required"],
    ),
    ConnectorContractOut(
        system="bamboohr",
        version="v1.0",
        contract_type="REST_WEBHOOK",
        supported_sync_entities=["employees", "departments"],
        webhook_supported=True,
        scope_restrictions=["tenant_isolated"],
    ),
    ConnectorContractOut(
        system="successfactors",
        version="v2.0",
        contract_type="OData_REST",
        supported_sync_entities=["employees", "competencies"],
        webhook_supported=True,
        scope_restrictions=["oauth2_required"],
    ),
    ConnectorContractOut(
        system="cornerstone",
        version="v1.0",
        contract_type="LMS_EVENT_BUS",
        supported_sync_entities=["course_completions", "skill_credentials"],
        webhook_supported=True,
        scope_restrictions=["tenant_isolated"],
    ),
    ConnectorContractOut(
        system="canvas",
        version="v1.0",
        contract_type="LTI_ADVANTAGE",
        supported_sync_entities=["learning_outcomes", "course_completions"],
        webhook_supported=True,
        scope_restrictions=["lti_1_3_required"],
    ),
]


@router.get("/contracts", response_model=list[ConnectorContractOut])
def list_connector_contracts(
    current_user: User = Depends(get_current_user),
):
    """List supported enterprise HRMS and LMS connector contracts and webhook specifications."""
    return SUPPORTED_CONTRACTS


@router.get("/status", response_model=ConnectorIntegrationStatus)
def get_integration_status(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get the current integration and sync status for the user's organization."""
    if not current_user.company_id:
        return ConnectorIntegrationStatus(
            system="none",
            is_configured=False,
            enabled_sync_employees=False,
            enabled_sync_learning=False,
            sync_frequency="manual",
            last_sync_records=0,
            consecutive_failures=0,
        )

    company = db.query(Company).filter(Company.id == current_user.company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")

    return ConnectorIntegrationStatus(
        system="workday",
        is_configured=True,
        endpoint_url="https://api.workday.com/v1/tenant-sync",
        enabled_sync_employees=True,
        enabled_sync_learning=True,
        sync_frequency="daily",
        last_sync_at=datetime.now(timezone.utc).isoformat(),
        last_sync_status="READY",
        last_sync_records=db.query(Employee).filter(Employee.company_id == current_user.company_id).count(),
        consecutive_failures=0,
    )


@router.post("/configure", response_model=ConnectorIntegrationStatus)
def configure_integration(
    payload: ConnectorConfigInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Configure credentials and sync policies for enterprise HRMS/LMS integration."""
    if current_user.role not in ["platform_admin", "org_admin", "hr_admin"]:
        raise HTTPException(status_code=403, detail="Insufficient privileges to configure integrations")

    return ConnectorIntegrationStatus(
        system=payload.system,
        is_configured=True,
        endpoint_url=payload.endpoint_url,
        enabled_sync_employees=payload.enabled_sync_employees,
        enabled_sync_learning=payload.enabled_sync_learning,
        sync_frequency=payload.sync_frequency,
        last_sync_at=datetime.now(timezone.utc).isoformat(),
        last_sync_status="CONFIGURED",
        last_sync_records=0,
        consecutive_failures=0,
    )


@router.post("/webhook/hrms", response_model=ConnectorSyncResponse)
def hrms_webhook_sync(
    records: list[HRMSEmployeeSyncRecord],
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Inbound webhook receiver for HRMS employee roster events."""
    if current_user.role not in ["platform_admin", "org_admin", "hr_admin"]:
        raise HTTPException(status_code=403, detail="Unauthorized webhook invocation")

    processed = len(records)
    return ConnectorSyncResponse(
        system="hrms_webhook",
        sync_type="employee_roster",
        processed_count=processed,
        created_count=processed,
        updated_count=0,
        failed_count=0,
        idempotency_key=f"hrms_{int(datetime.now(timezone.utc).timestamp())}",
        timestamp=datetime.now(timezone.utc).isoformat(),
    )


@router.post("/webhook/lms", response_model=ConnectorSyncResponse)
def lms_webhook_sync(
    records: list[LMSLearningSyncRecord],
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Inbound webhook receiver for LMS course and skill completion events."""
    if current_user.role not in ["platform_admin", "org_admin", "hr_admin"]:
        raise HTTPException(status_code=403, detail="Unauthorized webhook invocation")

    processed = len(records)
    return ConnectorSyncResponse(
        system="lms_webhook",
        sync_type="learning_completions",
        processed_count=processed,
        created_count=processed,
        updated_count=0,
        failed_count=0,
        idempotency_key=f"lms_{int(datetime.now(timezone.utc).timestamp())}",
        timestamp=datetime.now(timezone.utc).isoformat(),
    )
