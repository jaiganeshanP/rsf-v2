from datetime import date, datetime
from typing import Any, Literal

from pydantic import BaseModel, Field
from pydantic import ConfigDict


class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"]
    service: str
    version: str
    database: Literal["connected", "disconnected"]
    timestamp: datetime
    database_latency_ms: float | None = None
    redis_queue: str | None = None
    migration_head: str | None = None
    ai_circuit_breaker: str | None = None
    checks: dict[str, Any] | None = None


class SignupRequest(BaseModel):
    company_name: str | None = Field(default=None, min_length=2, max_length=255)
    industry: str | None = Field(default=None, min_length=2, max_length=255)
    industry_domain: str | None = Field(default=None, min_length=2, max_length=255)
    email: str = Field(..., min_length=5, max_length=255)
    full_name: str = Field(..., min_length=2, max_length=255)
    password: str = Field(..., min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: str
    password: str


class ForgotPasswordRequest(BaseModel):
    email: str = Field(..., min_length=5, max_length=255)


class ForgotPasswordResponse(BaseModel):
    status: str = "ok"
    message: str
    reset_token: str | None = None
    reset_path: str | None = None


class ResetPasswordRequest(BaseModel):
    token: str = Field(..., min_length=10)
    new_password: str = Field(..., min_length=8, max_length=128)


class ResetPasswordResponse(BaseModel):
    status: str = "ok"
    message: str
    email: str


class ResendVerificationRequest(BaseModel):
    email: str = Field(..., min_length=5, max_length=255)


class VerifyEmailRequest(BaseModel):
    token: str = Field(..., min_length=10)


class ChangeEmailRequest(BaseModel):
    current_password: str = Field(..., min_length=8)
    new_email: str = Field(..., min_length=5, max_length=255)


class VerifyEmailChangeRequest(BaseModel):
    token: str = Field(..., min_length=10)


class EmailDeliveryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    recipient_email: str
    recipient_user_id: int | None = None
    email_type: str
    subject: str
    template_name: str
    delivery_status: str
    provider_name: str
    provider_message_id: str | None = None
    attempt_count: int
    created_at: datetime
    attempted_at: datetime | None = None
    completed_at: datetime | None = None
    failure_category: str | None = None
    error_detail: str | None = None
    is_testing_mode: bool


class EmailDeliveriesResponse(BaseModel):
    items: list[EmailDeliveryOut]
    total: int


class EmailHealthResponse(BaseModel):
    smtp_host: str
    smtp_port: int
    smtp_use_tls: bool
    smtp_from_email: str
    is_configured: bool
    is_test_mode: bool
    status: str
    total_accepted: int
    total_failed: int
    total_queued: int
    last_error: str | None = None


class UserOut(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    company_id: str | None = None
    employee_id: str | None = None
    permissions: list[str] = Field(default_factory=list)


class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    user: UserOut


class RoleSuggestionOut(BaseModel):
    role_name: str
    domain: str
    industry: str
    job_family: str


class RoleSearchItemOut(BaseModel):
    match_type: str = "related_role"
    evidence: dict[str, Any] = Field(default_factory=dict)
    role_name: str
    domain: str
    industry: str
    job_family: str
    career_level: str
    source: Literal["knowledge_base", "ai_catalog", "specialization_engine", "canonical_taxonomy", "market_records", "ai_draft"] = "ai_catalog"
    matched_skills: list[str]
    badge: str | None = None
    canonical_role_id: str | None = None
    display_title: str | None = None


class RoleSearchResponse(BaseModel):
    query: str
    expanded_terms: list[str]
    specializations: dict[str, Any] | None = None
    clarification: dict[str, Any] | None = None
    resolution: dict[str, Any] | None = None
    results: list[RoleSearchItemOut]


class GenerateFrameworkRequest(BaseModel):
    job_role: str = Field(..., min_length=1, max_length=255)
    canonical_role_id: str | None = Field(default=None, max_length=64)
    original_query: str | None = Field(default=None, max_length=255)
    domain: str | None = Field(default=None, max_length=255)
    industry: str | None = Field(default=None, max_length=255)
    geography: str | None = Field(default=None, max_length=128)
    experience_level: Literal["Fresher", "Experienced"] | None = None
    seniority: str | None = Field(default=None, max_length=64)
    skill_trend: str | None = Field(default=None, max_length=64)
    tech_stacks: list[str] = Field(default_factory=list)
    start_date: date | None = None
    end_date: date | None = None
    regenerate: bool = Field(default=False, description="Explicitly bypass DB cached framework and regenerate with AI")
    force_refresh: bool = Field(default=False, description="Alias for regenerate")
    include_learning_recommendations: bool = Field(default=True, description="Generate and persist learning recommendations")
    include_assessment_criteria: bool = Field(default=True, description="Generate and persist assessment criteria")


class ObservationWindowOut(BaseModel):
    start: str
    end: str


class RoleSummaryOut(BaseModel):
    role_id: str | None = None
    role_family: str | None = None
    pathway_type: str | None = None
    role_name: str
    canonical_role_id: str | None = None
    original_query: str | None = None
    display_title: str | None = None
    abbreviation: str | None = None
    domain: str
    industry: str
    geography: str
    experience_level: Literal["Fresher", "Experienced"] = "Experienced"
    seniority: str | None = None
    tech_stacks: list[str] = Field(default_factory=list)
    observation_window: ObservationWindowOut


class FrameworkRowOut(BaseModel):
    source_mapping_pixel_id: str | None = None
    source_role_id: str | None = None
    source_company_id: str | None = None
    mapping_version: str | None = None
    source_required_proficiency: int | None = None
    recommended_proficiency: int | None = None
    recommended_importance: str | None = None
    mapping_review_required: bool | None = None
    canonical_skill_id: str | None = None
    identity_match_method: str | None = None
    requirement_status: str = "recommendation_pending_review"
    pixel_id: str
    role_name: str
    canonical_role_id: str | None = None
    domain: str
    industry: str
    approval_id: str | None = None
    skill_id: str
    skill_name: str
    skill_category: str
    skill_type: Literal["Common Foundational", "Role-Specific"] = "Role-Specific"
    tech_stack: str | None = None
    requirement_type: Literal["Mandatory", "Preferred", "Foundational"] | None = None
    skill_group: str | None = None
    definition: str | None = None
    required_level: str
    skill_level: str = ""
    required_proficiency: int
    required_proficiency_description: str | None = None
    importance: str | None = None
    skill_trend: Literal[
        "Emerging", "Growing", "Stable", "Declining", "Insufficient data"
    ]
    trend_ratio: float | None = None
    market_frequency: float | None = None
    confidence_score: float | None = None
    source_type: str = "AI"
    validation_status: str = "Needs Review"
    market_evidence: list[dict[str, str]] = Field(default_factory=list)
    mentions: int = 0
    period_one_share: float | None = None
    period_two_share: float | None = None
    origin: Literal["knowledge_base", "llm_suggested", "curated_catalog"]


class EvidenceMetadataOut(BaseModel):
    unique_postings: int
    total_market_postings: int = 0
    period_one_postings: int
    period_two_postings: int
    sources: list[str]
    geography: str
    role_filter: str
    industry_filter: str
    tech_stacks: list[str] = Field(default_factory=list)
    observation_window: ObservationWindowOut
    calculation_method: str
    limitations: list[str]


class ValidationReportOut(BaseModel):
    codes: list[str] = Field(default_factory=list)
    assumptions: list[str]
    requires_review: list[str]
    warnings: list[str]
    taxonomy_conformance: bool | None = None
    vertical_mapping_applied: bool | None = None


class SuggestedContextOut(BaseModel):
    domain: str
    industry: str


class ClarificationCandidateOut(BaseModel):
    canonical_role_id: str
    canonical_title: str
    display_title: str
    domain: str
    industry: str
    seniority: str
    pathway_type: str = "individual_contributor"
    disambiguation_hint: str | None = None


class ClarificationOut(BaseModel):
    question: str
    suggested_contexts: list[SuggestedContextOut] = Field(default_factory=list)
    type: str = "context_ambiguity"
    query: str | None = None
    candidates: list[ClarificationCandidateOut] = Field(default_factory=list)


class GeneratedFrameworkResponse(BaseModel):
    status: Literal["ok", "clarification_needed"]
    clarification: ClarificationOut | None = None
    framework_pixel_id: str | None = None
    source_mode: Literal["kb_only", "hybrid", "llm_fallback"] | None = None
    role_summary: RoleSummaryOut | None = None
    framework: list[FrameworkRowOut]
    vertical_progression: dict[str, Any] | None = None
    evidence: EvidenceMetadataOut | None = None
    validation: ValidationReportOut | None = None
    provenance: dict[str, Any] | None = None


class MarketPostingItemIn(BaseModel):
    external_posting_id: str = Field(..., min_length=1, max_length=255)
    canonical_role: str = Field(..., min_length=1, max_length=255)
    domain: str | None = None
    industry: str = Field(..., min_length=1, max_length=255)
    geography: str = Field(..., min_length=1, max_length=128)
    posted_date: date
    raw_title: str | None = None
    source_url: str | None = None
    jd_text: str | None = None
    skills: list[str] = Field(default_factory=list)


class MarketDatasetIngestRequest(BaseModel):
    source_name: str = Field(..., min_length=1, max_length=255)
    source_type: str = Field(default="job_board", max_length=64)
    license_note: str | None = None
    postings: list[MarketPostingItemIn] = Field(..., min_length=1)


class MarketDatasetIngestResponse(BaseModel):
    inserted: int
    deduplicated: int
    total_received: int
    failed: int = 0
    errors: list[str] = Field(default_factory=list)


class FilterOptionsOut(BaseModel):
    domains: list[str]
    industries: list[str]
    geographies: list[str]
    skill_trends: list[str]


class MarketCsvUploadRequest(BaseModel):
    source_name: str = Field(..., min_length=1, max_length=255)
    source_type: str = Field(default="job_board", max_length=64)
    license_note: str | None = None
    csv_text: str = Field(..., min_length=1)


class MarketSourceSummaryOut(BaseModel):
    name: str
    source_type: str
    license_note: str | None = None


class MarketSourceDetailOut(BaseModel):
    id: int
    name: str
    source_type: str
    license_note: str | None = None
    posting_count: int = 0


class MarketSegmentOut(BaseModel):
    canonical_role: str
    industry: str
    geography: str
    unique_postings: int
    earliest_date: str | None = None
    latest_date: str | None = None


class MarketDatasetSummaryOut(BaseModel):
    total_unique_postings: int
    sources: list[MarketSourceSummaryOut]
    segments: list[MarketSegmentOut]
    source_details: list[MarketSourceDetailOut] = Field(default_factory=list)


class OrgDepartmentOut(BaseModel):
    id: str
    company_id: str
    name: str


class OrgCompanyOut(BaseModel):
    id: str
    name: str
    industry: str
    industry_domain: str
    department_count: int
    role_count: int
    departments: list[OrgDepartmentOut]


class OrgCompanyCreateInput(BaseModel):
    name: str = Field(..., min_length=2, max_length=255)
    industry: str = Field(..., min_length=2, max_length=255)
    industry_domain: str = Field(..., min_length=2, max_length=255)
    admin_email: str | None = None
    admin_full_name: str | None = None
    admin_password: str | None = None


class OrgRoleSummaryOut(BaseModel):
    role_id: str
    job_title: str
    job_family: str
    career_level: str
    industry: str
    company_id: str
    company_name: str
    department_id: str
    department_name: str
    active_skill_count: int
    archived_count: int


class OrgRoleSkillOut(BaseModel):
    pixel_id: str
    skill_id: str
    skill_name: str
    category: str
    definition: str
    required_level: int
    required_proficiency_name: str
    level_descriptor: str | None = None
    requirement_type: str
    importance: str
    skill_trend: str
    confidence_score: float
    evidence_label: str
    review_flag: bool


class OrgRoleCategoryOut(BaseModel):
    category: str
    skills: list[OrgRoleSkillOut]


class ProvisionalFunctionOut(BaseModel):
    function_id: str
    function_text: str
    task_id: str
    task_text: str
    status: str
    label: str


class DataQualityWarningOut(BaseModel):
    code: str
    severity: str
    message: str


class OrgRoleDetailOut(BaseModel):
    role_id: str
    job_title: str
    job_family: str
    career_level: str
    industry: str
    company_id: str
    company_name: str
    department_id: str
    department_name: str
    active_skill_count: int
    archived_count: int
    available_skill_trends: list[str]
    categories: list[OrgRoleCategoryOut]
    provisional_functions: list[ProvisionalFunctionOut]
    responsibilities: list[str] = Field(default_factory=list)
    data_quality_warnings: list[DataQualityWarningOut]


class OrgArchivedSkillOut(BaseModel):
    pixel_id: str
    skill_id: str
    skill_name: str
    category: str
    last_required_level: int
    last_required_proficiency_name: str
    requirement_type: str
    archived_on: date | None = None
    archive_reason_category: str | None = None
    archive_reason: str | None = None
    confidence_score: float
    evidence_label: str
    read_only: bool


class OrgRoleArchivedSkillsOut(BaseModel):
    role_id: str
    job_title: str
    company_id: str
    company_name: str
    archived_count: int
    archived_skills: list[OrgArchivedSkillOut]


class ArchiveMappingRequest(BaseModel):
    reason_category: Literal[
        "End of life", "Replaced by successor", "Regulation change", "No demand"
    ]
    reason: str = Field(..., min_length=3)
    confirm_last_active: bool = False
    confirm: bool = False


class RestoreMappingRequest(BaseModel):
    reason: str = Field(..., min_length=3)


class OrgEmployeeSummaryOut(BaseModel):
    employee_id: str
    full_name: str
    email: str
    company_id: str
    department_id: str
    department_name: str | None = None
    role_id: str
    role_title: str
    manager_id: str | None = None
    manager_name: str | None = None
    is_synthetic_demo: bool
    is_active: bool = True


class GapEmployeeOut(BaseModel):
    employee_id: str
    full_name: str
    company_id: str
    department_id: str
    current_role_id: str
    is_synthetic_demo: bool


class GapRoleOut(BaseModel):
    role_id: str
    job_title: str
    job_family: str
    career_level: str
    company_id: str
    company_name: str
    department_name: str


class GapSummaryOut(BaseModel):
    total_required_skills: int
    assessed_skills_count: int
    met_skills_count: int
    below_requirement_count: int
    not_assessed_count: int
    exceeded_skills_count: int = 0
    assessment_coverage_percent: float
    assessed_match_rate_percent: float | None = None
    demonstrated_coverage_percent: float
    role_match_status: Literal[
        "all_requirements_met",
        "development_needed",
        "incomplete_assessment",
        "no_requirements",
    ]


class GapItemOut(BaseModel):
    pixel_id: str
    skill_id: str
    skill_name: str
    category: str
    requirement_type: str
    importance: str
    required_level: int
    required_proficiency_name: str
    status: Literal["meets_requirement", "below_requirement", "not_assessed", "exceeds_requirement"]
    status_label: str | None = None
    actual_level: int | None = None
    actual_proficiency_name: str | None = None
    gap_levels: int | None = None
    recommended_levels: list[int] = Field(default_factory=list)
    progression_label: str | None = None
    next_recommended_level: int | None = None
    skip_levels: list[int] = Field(default_factory=list)
    skip_message: str | None = None
    placement_assessment_offered: bool = False
    placement_message: str | None = None
    official_provenance: str | None = None
    official_assessed_on: date | None = None
    official_assessor_name: str | None = None
    official_evidence: str | None = None
    unverified_level: int | None = None
    unverified_proficiency_name: str | None = None
    unverified_provenance: str | None = None
    unverified_assessed_on: date | None = None
    self_assessed_status: str | None = None
    self_assessed_label: str | None = None
    is_verified: bool = False
    rule_code: str | None = None
    recommended_courses: list[dict[str, Any]] = Field(default_factory=list)


class SkillCompetencyOut(BaseModel):
    id: int
    skill_id: str
    skill_name: str
    level: int
    learning_outcomes: list[str] = Field(default_factory=list)
    concepts_and_subskills: list[str] = Field(default_factory=list)
    practical_exercises: list[dict[str, Any]] = Field(default_factory=list)
    expected_performance: str
    assessment_criteria: list[str] = Field(default_factory=list)
    evidence_of_proficiency: str
    estimated_learning_hours: float


class EmployeeRoleGapsOut(BaseModel):
    employee: GapEmployeeOut
    role: GapRoleOut
    archived_excluded_count: int
    summary: GapSummaryOut
    items: list[GapItemOut]


class AssessmentHistoryItemOut(BaseModel):
    id: int
    assessment_uid: str
    assessed_level: int
    proficiency_name: str
    provenance: str
    is_official: bool
    assessed_on: date
    assessor_id: str | None = None
    assessor_name: str | None = None
    evidence: str | None = None
    source_system: str
    is_synthetic_demo: bool
    recorded_at: datetime


class AssessmentHistoryPageOut(BaseModel):
    employee_id: str
    employee_name: str
    skill_id: str
    skill_name: str
    is_archived_in_employee_role: bool
    total: int
    limit: int
    offset: int
    items: list[AssessmentHistoryItemOut]


class CreateAssessmentRequest(BaseModel):
    employee_id: str
    skill_id: str
    assessed_level: int = Field(..., ge=1, le=5)
    provenance: Literal["Validated", "Manager assessed", "Self-assessed", "Unknown"]
    assessed_on: date | None = None
    assessor_name: str | None = None
    evidence: str | None = None
    source_system: str = "manual"
    source_key: str | None = None


class AssessmentCreatedOut(BaseModel):
    id: int
    assessment_uid: str
    company_id: str
    employee_id: str
    skill_id: str
    assessed_level: int
    provenance: str
    assessed_on: date
    assessor_id: str | None = None
    assessor_name: str | None = None
    evidence: str | None = None
    source_system: str
    is_synthetic_demo: bool
    recorded_at: datetime


class AdminFrameworkSummaryOut(BaseModel):
    pixel_id: str
    role_name: str
    domain: str
    industry: str
    geography: str
    source_mode: str
    approval_id: str | None = None
    approval_status: str
    decision_note: str | None = None
    skill_count: int
    created_at: datetime
    provider: str | None = "knowledge_base"
    model: str | None = None
    generation_timestamp: str | None = None
    persistence_status: str | None = "Persisted (PostgreSQL)"
    fallback_used: bool = False
    fallback_reason: str | None = None
    organization_scope: str | None = None
    canonical_role_id: str | None = None
    execution_history: dict[str, Any] | None = None


class AIKnowledgeRegistrySummaryOut(BaseModel):
    total_records: int
    all_sources_count: int
    imported_count: int
    manual_count: int
    ollama_count: int
    openrouter_count: int
    persistence_status: str
    relational_counts: dict[str, int]
    sanitized_history: list[dict[str, Any]] = []
    usage_by_feature: dict[str, dict[str, int]] = Field(default_factory=dict)


class AdminApprovalRequest(BaseModel):
    decision: Literal["Approved", "Rejected", "Changes Requested"]
    decision_note: str | None = None


class AdminApprovalOut(BaseModel):
    pixel_id: str
    approval_id: str | None = None
    approval_status: str
    decision_note: str | None = None
    decided_at: datetime


class ReconciliationResponse(BaseModel):
    source_filename: str
    source_sha256: str
    imported_at: datetime | None = None
    companies: int
    departments: int
    roles: int
    skills_total: int
    skills_active: int
    skills_archived_all_roles: int
    archived_all_roles_skill_ids: list[str]
    mappings_active: int
    mappings_archived: int
    mappings_total: int
    duplicate_pixel_ids: int
    archived_leaking_into_active_view: int
    crosswalk_rows: int
    fcpr_provisional_rows: int
    trend_taxonomy_rows: int
    trend_change_rows: int
    trend_example_rows: int
    trend_breakdown_active: dict[str, int]
    mappings_with_verified_evidence: int
    passed: bool
    failures: list[str]


class ModuleCoverageOut(BaseModel):
    module: str
    status: str
    coverage_pct: float
    rbac: str


class DatabaseHealthOut(BaseModel):
    type: str
    status: str
    latency_ms: float


class MigrationHealthOut(BaseModel):
    current_revision: str | None = None
    head_revision: str | None = None
    is_up_to_date: bool


class GovernanceHealthOut(BaseModel):
    pending_mapping_proposals: int
    pending_framework_approvals: int
    total_pending: int


class OperationsHealthOut(BaseModel):
    failed_operations_count: int
    audit_logging_active: bool


class AiProviderHealthOut(BaseModel):
    status: str
    provider: str
    mode: str
    primary_status: str | None = None
    fallback_status: str | None = None
    inference_tested: bool | None = None


class AiDiagnosticResponse(BaseModel):
    status: str
    provider: str
    base_url_host: str
    model: str
    credentials_present: bool
    has_credentials: bool
    timeout_seconds: float
    max_retries: int
    fallback_provider: str | None = None
    fallback_configured: bool | None = None
    service_reachable: bool | None = None
    inference_verified: bool | None = None


class AdminSystemHealthOut(BaseModel):
    status: str
    api_status: str
    database: DatabaseHealthOut
    migrations: MigrationHealthOut
    governance: GovernanceHealthOut
    operations: OperationsHealthOut
    ai_provider: AiProviderHealthOut
    module_coverage: list[ModuleCoverageOut]
    overall_crud_coverage_pct: float


class AdminTestCleanupOut(BaseModel):
    status: str
    cleaned_companies: int
    message: str


class CareerReadinessSkillItem(BaseModel):
    skill_id: str
    skill_name: str
    importance: str
    required_level: int
    required_proficiency_name: str
    actual_level: int | None = None
    actual_proficiency_name: str | None = None
    gap_levels: int | None = None
    status: str
    provenance: str | None = None
    evidence: str | None = None


class CareerReadinessOut(BaseModel):
    employee_id: str
    employee_name: str
    role_id: str
    role_title: str
    company_id: str
    company_name: str
    mandatory_skills_count: int
    mandatory_met_count: int
    mandatory_coverage_percent: float
    overall_coverage_percent: float
    assessment_coverage_percent: float
    unassessed_skills_count: int
    readiness_level: str
    unassessed_warning: str | None = None
    recommended_action: str
    critical_gaps: list[CareerReadinessSkillItem]
    unassessed_skills: list[CareerReadinessSkillItem]
    strengths: list[CareerReadinessSkillItem]


# ---------------------------------------------------------------------------
# Assessment Management Schemas (v0.5.0)
# ---------------------------------------------------------------------------


class AssessmentSkillIn(BaseModel):
    skill_id: str
    target_level: int = Field(default=3, ge=1, le=5)
    weight: float = Field(default=1.0, ge=0.1, le=10.0)


class AssessmentSkillOut(BaseModel):
    id: int
    skill_id: str
    skill_name: str | None = None
    target_level: int
    weight: float


class AssessmentQuestionOption(BaseModel):
    id: str
    text: str


class AssessmentQuestionIn(BaseModel):
    question_text: str
    question_type: str = "multiple_choice"  # multiple_choice, single_choice, true_false, open_ended, coding
    skill_id: str | None = None
    options: list[AssessmentQuestionOption] | None = None
    correct_answers: list[str] | None = None
    explanation: str | None = None
    rubric: dict[str, Any] | None = None
    points: float = Field(default=10.0, ge=0.0)
    sequence_order: int = 0


class AssessmentQuestionStudentOut(BaseModel):
    id: int
    question_uid: str
    skill_id: str | None = None
    skill_name: str | None = None
    question_text: str
    question_type: str
    options: list[dict[str, Any]] | None = None
    points: float
    sequence_order: int


class AssessmentQuestionAdminOut(BaseModel):
    id: int
    question_uid: str
    skill_id: str | None = None
    skill_name: str | None = None
    question_text: str
    question_type: str
    options: list[dict[str, Any]] | None = None
    correct_answers: list[str] | None = None
    explanation: str | None = None
    rubric: dict[str, Any] | None = None
    points: float
    sequence_order: int


class AssessmentCreate(BaseModel):
    company_id: str | None = None
    title: str = Field(min_length=3, max_length=255)
    description: str | None = None
    assessment_type: str = "quiz"
    target_role_id: str | None = None
    target_proficiency_level: int | None = Field(default=None, ge=1, le=5)
    time_limit_minutes: int = Field(default=30, ge=0, le=360)
    passing_score_percent: float = Field(default=70.0, ge=0.0, le=100.0)
    max_attempts: int = Field(default=3, ge=1, le=20)
    is_auto_graded: bool = True
    requires_manager_review: bool = False
    skills: list[AssessmentSkillIn] = []
    questions: list[AssessmentQuestionIn] = []


class AssessmentOut(BaseModel):
    id: int
    assessment_uid: str
    company_id: str
    title: str
    description: str | None = None
    assessment_type: str
    target_role_id: str | None = None
    target_role_title: str | None = None
    target_proficiency_level: int | None = None
    time_limit_minutes: int
    passing_score_percent: float
    max_attempts: int
    is_auto_graded: bool
    requires_manager_review: bool
    status: str
    skills_count: int = 0
    questions_count: int = 0
    total_points: float = 0.0
    created_at: datetime
    skills: list[AssessmentSkillOut] = []


class AssessmentDetailOut(AssessmentOut):
    questions: list[AssessmentQuestionStudentOut] = []


class AssessmentAdminDetailOut(AssessmentOut):
    questions: list[AssessmentQuestionAdminOut] = []


class AssessmentScheduleCreate(BaseModel):
    assessment_id: int
    title: str = Field(min_length=3, max_length=255)
    start_time: datetime
    end_time: datetime
    timezone: str = "UTC"
    is_proctored: bool = False
    instructions: str | None = None
    employee_ids: list[str] = []


class AssessmentScheduleOut(BaseModel):
    id: int
    schedule_uid: str
    company_id: str
    assessment_id: int
    assessment_title: str | None = None
    title: str
    start_time: datetime
    end_time: datetime
    timezone: str
    is_proctored: bool
    instructions: str | None = None
    assigned_count: int = 0
    created_at: datetime


class AssessmentAssignmentCreate(BaseModel):
    assessment_id: int
    employee_ids: list[str] = Field(min_length=1)
    schedule_id: int | None = None
    due_date: datetime | None = None


class AssessmentAssignmentOut(BaseModel):
    id: int
    assignment_uid: str
    company_id: str
    assessment_id: int
    assessment_title: str
    assessment_uid: str
    assessment_type: str
    time_limit_minutes: int
    passing_score_percent: float
    schedule_id: int | None = None
    schedule_title: str | None = None
    employee_id: str
    employee_name: str | None = None
    due_date: datetime | None = None
    status: str
    attempt_count: int = 0
    attempts_used: int = 0
    max_attempts: int = 3
    best_score: float | None = None
    highest_score: float | None = None
    is_mandatory: bool = False
    latest_attempt_status: str | None = None
    created_at: datetime


class AssessmentAnswerItem(BaseModel):
    question_id: int
    answer: Any  # choice id string, list of choice ids, or open text


class AssessmentAttemptSubmit(BaseModel):
    answers: list[AssessmentAnswerItem]


class AssessmentAttemptOut(BaseModel):
    id: int
    attempt_uid: str
    company_id: str
    assessment_id: int
    assessment_title: str
    assignment_id: int | None = None
    employee_id: str
    employee_name: str | None = None
    attempt_number: int
    status: str
    started_at: datetime | None = None
    expires_at: datetime | None = None
    submitted_at: datetime | None = None
    score_percent: float | None = None
    points_earned: float | None = None
    points_possible: float | None = None
    passed: bool | None = None
    evaluator_feedback: str | None = None
    evaluated_at: datetime | None = None
    verified_assessment_id: int | None = None
    created_at: datetime


class AssessmentAttemptDetailOut(AssessmentAttemptOut):
    questions: list[AssessmentQuestionStudentOut] = []
    answers: dict[str, Any] | None = None
    learning_path: dict[str, str] | None = None


class AssessmentEvaluationRequest(BaseModel):
    question_scores: dict[str, float] = {}  # question_id -> points awarded
    feedback: str | None = None
    mark_verified: bool = True  # writes to EmployeeSkillAssessment if passed


class AssessmentAuditLogOut(BaseModel):
    id: int
    company_id: str
    actor_email: str | None = None
    actor_role: str
    action: str
    resource_type: str
    resource_uid: str
    details: dict[str, Any] | None = None
    timestamp: datetime


# ==============================================================================
# v0.6.0 Prior Skill Recognition & Validation Engine Schemas
# ==============================================================================

class EmploymentRecordIn(BaseModel):
    company_name: str
    job_title: str
    start_date: str
    end_date: str | None = None
    is_current: bool = False
    duration_months: int | None = None
    responsibilities_text: str | None = None
    technologies_used: list[str] = []


class SkillClaimIn(BaseModel):
    skill_id: str
    claimed_level: int = Field(ge=1, le=5)
    raw_term: str | None = None
    notes: str | None = None


class EvidenceSubmissionCreate(BaseModel):
    current_role_id: str | None = None
    target_role_id: str | None = None
    certifications: list[str] = Field(default_factory=list, max_length=50)
    project_evidence: list[str] = Field(default_factory=list, max_length=50)
    processing_consent_granted: bool = False
    submission_type: Literal["cv", "portfolio", "github", "employment_history", "combined"] = "combined"
    cv_raw_text: str | None = None
    cv_filename: str | None = None
    portfolio_url: str | None = None
    github_url: str | None = None
    employment_history: list[EmploymentRecordIn] = []
    declared_skills: list[SkillClaimIn] = []
    ai_consent_granted: bool = False


class EmploymentRecordVerifyRequest(BaseModel):
    status: Literal["verified", "unverified", "disputed"]
    notes: str | None = None


class DiagnosticSkillTarget(BaseModel):
    skill_id: str
    claimed_level: int = Field(ge=1, le=5)


class DiagnosticCreateRequest(BaseModel):
    target_role_id: str | None = None
    skills: list[DiagnosticSkillTarget]
    passing_threshold_percent: float = 80.0


class DiagnosticEvaluateRequest(BaseModel):
    attempt_id: int


# ============================================================================
# Career Mobility Hub Schemas (CM-01 through CM-16)
# ============================================================================


class RoleComparisonSkillItem(BaseModel):
    skill_id: str
    skill_name: str
    category: str
    source_required_level: int
    target_required_level: int
    difference: int
    is_shared: bool
    is_new: bool
    requirement_type: str = "Mandatory"


class RoleComparisonMetricsOut(BaseModel):
    source_role_id: str
    source_role_name: str
    target_role_id: str
    target_role_name: str
    target_skills_count: int
    shared_skills_count: int
    new_skills_count: int
    higher_level_skills_count: int
    level_points_to_close: int
    skill_overlap_percent: float
    difficulty: Literal["Low", "Medium", "High"]
    movement_type: str
    level_change: int
    has_defined_path: bool
    path_id: str | None = None
    path_status: str | None = None
    skills: list[RoleComparisonSkillItem] = []


class CompanyMobilitySettingsOut(BaseModel):
    company_id: str
    version: int
    low_new_skills_max: int
    low_level_points_max: int
    medium_new_skills_max: int
    medium_level_points_max: int
    count_self_assessed: bool
    ready_now_percent: float
    ready_6_12_months_percent: float
    ready_12_24_months_percent: float
    mandatory_skills_only: bool
    created_at: datetime
    updated_at: datetime


class CompanyMobilitySettingsUpdate(BaseModel):
    low_new_skills_max: int | None = None
    low_level_points_max: int | None = None
    medium_new_skills_max: int | None = None
    medium_level_points_max: int | None = None
    count_self_assessed: bool | None = None
    ready_now_percent: float | None = None
    ready_6_12_months_percent: float | None = None
    ready_12_24_months_percent: float | None = None
    mandatory_skills_only: bool | None = None


class CareerPathCreate(BaseModel):
    from_role_id: str
    to_role_id: str
    movement_type: Literal[
        "vertical", "vertical_track_change", "vertical_skip_level", "lateral", "cross_functional", "specialization_change"
    ]
    typical_months_in_role: int | None = None
    extra_requirements: list[str] | list[Any] | None = None
    approval_required: bool = True
    publish_now: bool = False


class CareerPathUpdate(BaseModel):
    movement_type: Literal[
        "vertical", "vertical_track_change", "vertical_skip_level", "lateral", "cross_functional", "specialization_change"
    ] | None = None
    typical_months_in_role: int | None = None
    extra_requirements: list[str] | list[Any] | None = None
    approval_required: bool | None = None
    status: Literal["Draft", "Published", "Archived"] | None = None
    archived_reason: str | None = None


class CareerPathOut(BaseModel):
    id: str
    company_id: str
    from_role_id: str
    from_role_title: str
    to_role_id: str
    to_role_title: str
    movement_type: str
    level_change: int
    typical_months_in_role: int | None = None
    extra_requirements: list[Any] | None = None
    approval_required: bool
    status: str
    version: int
    review_flag: bool = False
    archived_reason: str | None = None
    created_at: datetime
    updated_at: datetime
    metrics: RoleComparisonMetricsOut | None = None


class CareerPathSuggestionOut(BaseModel):
    id: str
    company_id: str
    from_role_id: str
    from_role_title: str
    to_role_id: str
    to_role_title: str
    movement_type: str
    level_change: int
    skill_overlap_percent: float
    level_points_to_close: int
    move_difficulty: str
    status: str


class EmployeeReadinessSkillItem(BaseModel):
    skill_id: str
    skill_name: str
    category: str
    required_level: int
    employee_level: int | None = None
    gap: int | None = None
    is_met: bool
    provenance: str | None = None
    assessment_date: date | None = None
    assessment_tier: str = "unassessed"


class EmployeeReadinessOut(BaseModel):
    employee_id: str
    employee_name: str
    current_role_id: str
    current_role_title: str
    target_role_id: str
    target_role_title: str
    target_skills_count: int
    skills_met_count: int
    share_met_percent: float
    gap_points: int
    readiness_band: Literal["Ready now", "Ready in 6-12 months", "Ready in 12-24 months", "Long-term / stretch"]
    has_defined_path: bool
    path_id: str | None = None
    path_status: str | None = None
    count_self_assessed_used: bool
    skills: list[EmployeeReadinessSkillItem] = []


class EmployeeCareerAspirationCreate(BaseModel):
    target_role_id: str
    aspiration_type: Literal["PRIMARY", "SECONDARY"]
    shared_with_manager: bool = False
    notes: str | None = None


class EmployeeCareerAspirationOut(BaseModel):
    id: str
    employee_id: str
    employee_name: str
    target_role_id: str
    target_role_title: str
    aspiration_type: str
    shared_with_manager: bool
    notes: str | None = None
    created_at: datetime
    updated_at: datetime
    readiness: EmployeeReadinessOut | None = None


class CareerMoveDecisionCreate(BaseModel):
    employee_id: str
    to_role_id: str
    notes: str | None = None
    effective_date: date | None = None


class CareerMoveDecisionAction(BaseModel):
    action: Literal["RECOMMEND", "APPROVE", "REJECT"]
    notes: str | None = None


class CareerMoveDecisionOut(BaseModel):
    id: str
    company_id: str
    employee_id: str
    employee_name: str
    from_role_id: str
    from_role_title: str
    to_role_id: str
    to_role_title: str
    career_path_id: str | None = None
    decision_status: str
    is_skip_level_or_track_change: bool
    readiness_percentage: float | None = None
    readiness_band: str | None = None
    effective_date: date | None = None
    notes: str | None = None
    created_at: datetime
    updated_at: datetime





class DepartmentIntelligenceItem(BaseModel):
    department_id: str
    department_name: str
    total_employees: int
    assessed_employees: int
    assessment_rate_pct: float
    avg_gap_points: float
    critical_gap_roles_count: int
    is_suppressed: bool = False


class CriticalSkillShortageItem(BaseModel):
    skill_id: str
    skill_name: str
    category: str
    trend: str
    roles_requiring_count: int
    employees_with_gap_count: int
    total_gap_points_deficit: int
    avg_required_level: float
    avg_current_level: float


class SkillCoverageHeatmapItem(BaseModel):
    skill_id: str
    skill_name: str
    category: str
    trend: str
    roles_requiring: int
    employees_proficient: int
    employees_evaluated: int
    coverage_pct: float
    shortage_risk: Literal["Low", "Moderate", "High", "Critical"]


class MobilityPipelineRoleSummary(BaseModel):
    role_id: str
    role_title: str
    department_name: str
    ready_now_count: int
    ready_6_12m_count: int
    ready_12_24m_count: int
    long_term_count: int
    has_incoming_paths: bool
    pipeline_health: Literal["Healthy", "Developing", "Vulnerable", "No Pipeline"]


class CompanyIntelligenceSummary(BaseModel):
    company_id: str
    company_name: str
    total_employees: int
    total_roles: int
    total_mapped_skills: int
    roles_with_complete_profiles: int
    employees_assessed: int
    assessment_coverage_pct: float
    emerging_skills_count: int
    potential_mobility_count: int
    roles_without_pipeline_count: int
    gap_distribution: dict[str, int]
    critical_shortages: list[CriticalSkillShortageItem]
    department_breakdown: list[DepartmentIntelligenceItem]
    reporting_period: str
    last_refreshed_at: str
    privacy_threshold: int = 5
    metrics_suppressed: bool = False


# ============================================================================
# Module 17: Workforce Planning Schemas (Sections 21.1 - 21.9)
# ============================================================================

class WorkforcePlanRoleItem(BaseModel):
    id: str
    role_id: str
    job_title: str
    department_name: str | None = None
    career_level: str | None = None
    current_headcount: int
    annual_attrition_rate: float
    planned_headcount: int
    confirmed_exits: int = 0
    expected_exits: float
    net_positions_to_fill: int
    internal_pipeline_ready_now: int
    internal_pipeline_ready_future: int
    filled_from_internal: int
    external_hires_needed: int

    model_config = ConfigDict(from_attributes=True)


class WorkforcePlanSkillItem(BaseModel):
    id: str
    skill_id: str
    skill_name: str
    category: str | None = None
    growth_adjustment: float
    growth_adjustment_source: str
    demand_today: int
    demand_planned: int
    adjusted_planned_demand: int
    supply: int
    shortfall: int
    coverage_pct: float
    risk_rating: str  # 'High', 'Medium', 'Low', 'Not applicable'
    trend: str  # 'Growing', 'Stable', 'Declining'
    validated_assessment_share: float
    confidence: str  # 'High', 'Medium', 'Low', 'No assessment data'

    model_config = ConfigDict(from_attributes=True)


class WorkforcePlanCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=160)
    planning_horizon_months: int = Field(default=12, ge=1, le=60)
    competent_level_threshold: int = Field(default=3, ge=1, le=5)
    readiness_threshold: float = Field(default=90.0, ge=0.0, le=100.0)
    notes: str | None = None


class WorkforcePlanRoleUpdate(BaseModel):
    role_id: str
    annual_attrition_rate: float = Field(..., ge=0.0, le=1.0)
    planned_headcount: int = Field(..., ge=0)


class WorkforcePlanSkillUpdate(BaseModel):
    skill_id: str
    growth_adjustment: float = Field(..., ge=-1.0, le=5.0)
    growth_adjustment_source: str = "Manual"


class WorkforcePlanDetail(BaseModel):
    id: str
    company_id: str
    name: str
    planning_horizon_months: int
    status: str
    owner_id: str | None = None
    version: int
    competent_level_threshold: int
    readiness_threshold: float
    notes: str | None = None
    created_at: str
    updated_at: str
    roles: list[WorkforcePlanRoleItem] = []
    skills: list[WorkforcePlanSkillItem] = []
    total_current_headcount: int = 0
    total_planned_headcount: int = 0
    total_net_positions: int = 0
    total_external_hires: int = 0
    high_risk_skills_count: int = 0
    medium_risk_skills_count: int = 0
    low_risk_skills_count: int = 0
    simplification_notice: str = (
        "Known simplification: internal moves leave a vacancy in the person's previous role; "
        "v1 does not model backfill chains."
    )

    model_config = ConfigDict(from_attributes=True)


class WorkforcePlanSummary(BaseModel):
    id: str
    company_id: str
    name: str
    planning_horizon_months: int
    status: str
    version: int
    created_at: str
    updated_at: str
    total_roles: int
    total_skills: int
    total_current_headcount: int = 0
    total_planned_headcount: int = 0
    total_external_hires: int = 0

    model_config = ConfigDict(from_attributes=True)


class EmployeeResignationCreate(BaseModel):
    employee_id: str
    resignation_date: date | None = None
    last_working_date: date | None = None
    replacement_deadline: date | None = None
    reason: str | None = None


class EmployeeResignationOut(BaseModel):
    id: int
    resignation_uid: str
    company_id: str
    employee_id: str
    employee_name: str
    role_id: str
    role_title: str
    department_id: str
    department_name: str
    resignation_date: str
    last_working_date: str
    replacement_deadline: str
    status: str
    reason: str | None = None
    created_at: str

    model_config = ConfigDict(from_attributes=True)


class SuccessionCandidateOut(BaseModel):
    employee_id: str
    name: str
    current_role_id: str
    current_role_title: str
    department_name: str
    availability_status: str
    readiness_percent: float
    validated_proficiency_share: float
    mandatory_skills_met: int
    mandatory_skills_total: int
    missing_or_unassessed_skills: list[str] = []
    estimated_upskilling_days: int = 0
    donor_department_impact: str
    recommendation_type: str
    business_reason: str

    model_config = ConfigDict(from_attributes=True)


class SuccessionEvaluationRequest(BaseModel):
    role_id: str
    resigning_employee_id: str | None = None
    replacement_deadline_days: int = Field(default=30, ge=1, le=180)
    readiness_threshold: float = Field(default=70.0, ge=10.0, le=100.0)


class SuccessionEvaluationOut(BaseModel):
    role_id: str
    role_title: str
    resigning_employee_id: str | None = None
    resigning_employee_name: str | None = None
    replacement_deadline_days: int
    readiness_threshold: float
    primary_recommendation: str
    recommendation_summary: str
    suitable_candidate: SuccessionCandidateOut | None = None
    all_evaluated_candidates: list[SuccessionCandidateOut] = []

    model_config = ConfigDict(from_attributes=True)


# ---------------------------------------------------------------------------
# M07 Employee Lifecycle Schemas
# ---------------------------------------------------------------------------

class EmployeeCreateInput(BaseModel):
    full_name: str = Field(min_length=2, max_length=255)
    email: str = Field(min_length=5, max_length=255)
    department_id: str = Field(min_length=1, max_length=32)
    role_id: str = Field(min_length=1, max_length=32)
    manager_id: str | None = Field(default=None, max_length=32)
    create_account: bool = False
    initial_password: str | None = Field(default=None, min_length=8, max_length=128)
    role: str = Field(default="employee", pattern="^(hr_admin|manager|employee)$")


class EmployeeUpdateInput(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=255)
    email: str | None = Field(default=None, min_length=5, max_length=255)
    department_id: str | None = Field(default=None, max_length=32)
    role_id: str | None = Field(default=None, max_length=32)
    manager_id: str | None = Field(default=None, max_length=32)
    reason: str = Field(default="Employee profile update", min_length=3, max_length=2000)


class EmployeeDeactivateInput(BaseModel):
    reason: str = Field(default="Employee offboarding", min_length=3, max_length=2000)


class EmployeeDetailOut(BaseModel):
    employee_id: str
    full_name: str
    email: str
    company_id: str
    department_id: str
    department_name: str | None = None
    role_id: str
    role_title: str
    manager_id: str | None = None
    manager_name: str | None = None
    is_synthetic_demo: bool
    is_active: bool
    assessment_count: int = 0
    created_at: str

    model_config = ConfigDict(from_attributes=True)


# ---------------------------------------------------------------------------
# M17 Strategic Workforce Planning - Scenario Comparison
# ---------------------------------------------------------------------------

class WorkforcePlanRoleDeltaItem(BaseModel):
    role_id: str
    job_title: str
    plan_1_planned: int
    plan_2_planned: int
    planned_delta: int
    plan_1_exits: float
    plan_2_exits: float
    plan_1_hires: int
    plan_2_hires: int
    hires_delta: int


class WorkforcePlanSkillDeltaItem(BaseModel):
    skill_id: str
    skill_name: str
    plan_1_demand: int
    plan_2_demand: int
    demand_delta: int
    plan_1_supply: int
    plan_2_supply: int
    plan_1_shortfall: int
    plan_2_shortfall: int
    shortfall_delta: int
    plan_1_risk: str
    plan_2_risk: str


class WorkforceScenarioComparisonOut(BaseModel):
    plan_1: WorkforcePlanSummary
    plan_2: WorkforcePlanSummary
    current_headcount: int
    headcount_delta: int
    external_hires_delta: int
    role_deltas: list[WorkforcePlanRoleDeltaItem]
    skill_deltas: list[WorkforcePlanSkillDeltaItem]


# ---------------------------------------------------------------------------
# M18 Framework Evolution & Evidence Schemas
# ---------------------------------------------------------------------------

class EvolutionEvidenceCreate(BaseModel):
    source_name: str = Field(min_length=2, max_length=255)
    source_type: str = Field(pattern="^(licensed_dataset|public_framework|company_data|expert_input|outlook_report)$")
    license_type: str = Field(min_length=2, max_length=128)
    reference_url: str | None = Field(default=None, max_length=512)
    evidence_summary: str = Field(min_length=10, max_length=3000)
    canonical_role: str = Field(min_length=2, max_length=255)
    skill_name: str = Field(min_length=2, max_length=255)
    suggested_trend: str = Field(pattern="^(Emerging|Current|Declining)$")
    observed_date: date = Field(default_factory=date.today)


class EvolutionEvidenceOut(BaseModel):
    id: str
    source_name: str
    source_type: str
    license_type: str
    reference_url: str | None = None
    evidence_summary: str
    canonical_role: str
    skill_name: str
    suggested_trend: str
    observed_date: str
    is_stale: bool
    upvotes: int = 0
    downvotes: int = 0
    created_at: str

    model_config = ConfigDict(from_attributes=True)


class EvolutionVoteInput(BaseModel):
    vote: str = Field(pattern="^(UPVOTE|DOWNVOTE|NEUTRAL)$")
    expert_comment: str = Field(default="Panel consensus", min_length=3, max_length=1000)


class EvolutionProposalCreate(BaseModel):
    canonical_role: str = Field(min_length=2, max_length=255)
    skill_name: str = Field(min_length=2, max_length=255)
    proposal_type: str = Field(pattern="^(ADD_SKILL|UPDATE_REQUIREMENT|DEPRECATE_SKILL)$")
    proposed_level: int = Field(default=3, ge=1, le=5)
    proposed_requirement: str = Field(default="Preferred", pattern="^(Mandatory|Preferred|Optional|Developmental)$")
    justification: str = Field(min_length=10, max_length=2000)
    evidence_id: str | None = None


class EvolutionProposalOut(BaseModel):
    id: str
    canonical_role: str
    skill_name: str
    proposal_type: str
    proposed_level: int
    proposed_requirement: str
    justification: str
    status: str
    evidence_id: str | None = None
    author_name: str
    created_at: str
    published_at: str | None = None

    model_config = ConfigDict(from_attributes=True)


# ---------------------------------------------------------------------------
# HRMS / LMS Enterprise Connector Schemas
# ---------------------------------------------------------------------------

class ConnectorContractOut(BaseModel):
    system: str
    version: str
    contract_type: str
    supported_sync_entities: list[str]
    webhook_supported: bool
    scope_restrictions: list[str]


class ConnectorConfigInput(BaseModel):
    system: str = Field(pattern="^(workday|bamboohr|successfactors|cornerstone|canvas)$")
    endpoint_url: str = Field(min_length=5, max_length=512)
    api_key: str = Field(min_length=8, max_length=512)
    webhook_secret: str | None = Field(default=None, max_length=255)
    enabled_sync_employees: bool = True
    enabled_sync_learning: bool = True
    sync_frequency: str = Field(default="daily", pattern="^(hourly|daily|weekly|manual)$")


class ConnectorIntegrationStatus(BaseModel):
    system: str
    is_configured: bool
    endpoint_url: str | None = None
    enabled_sync_employees: bool
    enabled_sync_learning: bool
    sync_frequency: str
    last_sync_at: str | None = None
    last_sync_status: str | None = None
    last_sync_records: int = 0
    consecutive_failures: int = 0


class HRMSEmployeeSyncRecord(BaseModel):
    external_id: str
    full_name: str
    email: str
    department_name: str
    role_title: str
    manager_external_id: str | None = None
    employment_status: str = "ACTIVE"


class LMSLearningSyncRecord(BaseModel):
    external_record_id: str
    employee_email: str
    course_name: str
    skill_name: str
    completion_date: str
    score: float | None = None
    status: str = "COMPLETED"


class ConnectorSyncResponse(BaseModel):
    system: str
    sync_type: str
    processed_count: int
    created_count: int
    updated_count: int
    failed_count: int
    idempotency_key: str
    timestamp: str


# ---------------------------------------------------------------------------
# PRD §37 Product-Owner Decision Register Schemas
# ---------------------------------------------------------------------------

class DecisionItemOut(BaseModel):
    decision_key: str
    title: str
    prd_reference: str
    description: str
    available_options: list[str]
    current_value: str
    proposed_default: str
    approval_status: str
    legal_dependency: str | None = None
    impacted_components: list[str]
    last_reviewed_at: str | None = None
    reviewed_by: str | None = None


class DecisionUpdateInput(BaseModel):
    selected_option: str
    approval_status: str = Field(pattern="^(PROPOSED|PO_APPROVED|REJECTED|LEGAL_REVIEW_REQUIRED)$")
    justification: str = Field(min_length=3, max_length=2000)


class DecisionRegisterResponse(BaseModel):
    total_decisions: int
    approved_count: int
    pending_count: int
    decisions: list[DecisionItemOut]


