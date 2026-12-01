import type { components } from "./api-types";

export type HealthResponse = components["schemas"]["HealthResponse"];
export type SignupRequest = components["schemas"]["SignupRequest"] & {company_name?:string; industry?:string; industry_domain?:string};
export type LoginRequest = components["schemas"]["LoginRequest"];
export type TokenResponse = components["schemas"]["TokenResponse"];
export type UserOut = components["schemas"]["UserOut"];
export interface ClarificationCandidate {
  canonical_role_id: string;
  canonical_title: string;
  display_title: string;
  domain: string;
  industry: string;
  seniority: string;
  pathway_type?: string;
  disambiguation_hint?: string | null;
}

export interface ClarificationData {
  type?: string;
  query?: string | null;
  question: string;
  candidates?: ClarificationCandidate[];
  suggested_contexts?: Array<{ domain: string; industry: string }>;
}

export type RoleSuggestionOut = components["schemas"]["RoleSuggestionOut"];
export type RoleSearchItemOut = components["schemas"]["RoleSearchItemOut"] & {
  match_type?: string;
  evidence?: Record<string, unknown>;
  badge?: string | null;
  source: "knowledge_base" | "ai_catalog" | "specialization_engine" | "canonical_taxonomy" | "market_records";
  canonical_role_id?: string | null;
  display_title?: string | null;
};
export type RoleSearchResponse = Omit<components["schemas"]["RoleSearchResponse"], "results" | "clarification"> & {
  results: RoleSearchItemOut[];
  clarification?: ClarificationData | null;
  resolution?: {
    status: string;
    canonical_role_id?: string;
    canonical_title?: string;
    display_title?: string;
    abbreviation?: string;
    domain?: string;
    industry?: string;
    seniority?: string;
    pathway_type?: string;
    disambiguation_hint?: string | null;
    requires_confirmation?: boolean;
    is_ambiguous?: boolean;
    is_plausible?: boolean;
    can_generate?: boolean;
    message?: string;
    query?: string;
  } | null;
  specializations?: {
    umbrella_title: string;
    description: string;
    specializations: Array<{
      role_name: string;
      stack_name: string;
      domain: string;
      industry: string;
      key_technologies: string[];
      badge?: string;
    }>;
  } | null;
};
export type FilterOptionsOut = components["schemas"]["FilterOptionsOut"];
export type GenerateFrameworkRequest = components["schemas"]["GenerateFrameworkRequest"] & {
  canonical_role_id?: string | null;
  original_query?: string | null;
  tech_stacks?: string[];
};
export type RoleSummaryOut = components["schemas"]["RoleSummaryOut"] & {
  canonical_role_id?: string | null;
  original_query?: string | null;
  display_title?: string | null;
  abbreviation?: string | null;
};
export type GeneratedFrameworkResponse = components["schemas"]["GeneratedFrameworkResponse"];
export type FrameworkRowOut = components["schemas"]["FrameworkRowOut"] & {
  canonical_role_id?: string | null;
  tech_stack?: string | null;
  requirement_type?: string | null;
  skill_group?: string | null;
};

export interface TaxonomyStackOut {
  id: number;
  name: string;
  slug: string;
  skill_count: number;
  skills: Array<{
    skill_name: string;
    skill_category: string;
    skill_group: string;
    requirement_type: string;
    base_proficiency: number;
    definition?: string;
  }>;
  is_custom: boolean;
}

export interface TaxonomyRoleOut {
  id: number;
  name: string;
  slug: string;
  default_industry: string;
  is_custom: boolean;
  stacks: TaxonomyStackOut[];
}

export interface TaxonomyDomainOut {
  id: number;
  name: string;
  slug: string;
  description?: string | null;
  is_custom: boolean;
  roles: TaxonomyRoleOut[];
}
export type ClarificationOut = components["schemas"]["ClarificationOut"];
export type MarketDatasetSummaryOut = components["schemas"]["MarketDatasetSummaryOut"] & {
  source_details?: Array<{
    id: number;
    name: string;
    source_type: string;
    license_note?: string | null;
    posting_count: number;
  }>;
};
export type MarketCsvUploadRequest = components["schemas"]["MarketCsvUploadRequest"];
export type MarketDatasetIngestResponse = components["schemas"]["MarketDatasetIngestResponse"] & {
  failed?: number;
  errors?: string[];
};

export type OrgCompanyOut = components["schemas"]["OrgCompanyOut"];
export type OrgRoleSummaryOut = components["schemas"]["OrgRoleSummaryOut"];
export type OrgRoleDetailOut = components["schemas"]["OrgRoleDetailOut"] & { responsibilities?: string[] };
export type OrgRoleArchivedSkillsOut = components["schemas"]["OrgRoleArchivedSkillsOut"];
export type OrgEmployeeSummaryOut = components["schemas"]["OrgEmployeeSummaryOut"];

export interface EmployeeCreateInput {
  full_name: string;
  email: string;
  department_id: string;
  role_id: string;
  manager_id?: string | null;
  create_account?: boolean;
  initial_password?: string | null;
  role?: "hr_admin" | "manager" | "employee";
}

export interface EmployeeUpdateInput {
  full_name?: string;
  email?: string;
  department_id?: string;
  role_id?: string;
  manager_id?: string | null;
  reason: string;
}

export interface EmployeeDetailOut {
  employee_id: string;
  full_name: string;
  email: string;
  company_id: string;
  department_id: string;
  department_name?: string | null;
  role_id: string;
  role_title?: string | null;
  manager_id?: string | null;
  manager_name?: string | null;
  is_active: boolean;
  created_at?: string;
}
export type EmployeeRoleGapsOut = components["schemas"]["EmployeeRoleGapsOut"];
export type AssessmentHistoryPageOut = components["schemas"]["AssessmentHistoryPageOut"];
export type CreateAssessmentRequest = components["schemas"]["CreateAssessmentRequest"];
export type AssessmentCreatedOut = components["schemas"]["AssessmentCreatedOut"];
export interface AIKnowledgeRegistrySummaryOut {
  usage_by_feature: Record<string, { input_tokens: number; output_tokens: number; total_tokens: number }>;
  total_records: number;
  all_sources_count: number;
  imported_count: number;
  manual_count: number;
  ollama_count: number;
  openrouter_count: number;
  persistence_status: string;
  relational_counts: Record<string, number>;
  sanitized_history: Array<{
    id: number;
    entity_id: string;
    change_type: string;
    provider: string;
    model: string;
    canonical_role: string;
    skills_count: number;
    fallback_used: boolean;
    fallback_reason?: string | null;
    timestamp: string | null;
    reason: string;
    pii_sanitized: boolean;
  }>;
}

export type AdminFrameworkSummaryOut = components["schemas"]["AdminFrameworkSummaryOut"] & {
  provider?: string | null;
  model?: string | null;
  generation_timestamp?: string | null;
  persistence_status?: string | null;
  fallback_used?: boolean;
  fallback_reason?: string | null;
  organization_scope?: string | null;
  canonical_role_id?: string | null;
  execution_history?: {
    provider?: string;
    model?: string | null;
    timestamp?: string | null;
    fallback_used?: boolean;
    fallback_reason?: string | null;
    token_usage?: Record<string, unknown>;
    latency_ms?: number | null;
    estimated_cost_usd?: number | null;
    pii_sanitized?: boolean;
  } | null;
};
export type AdminApprovalRequest = components["schemas"]["AdminApprovalRequest"];
export type AdminApprovalOut = components["schemas"]["AdminApprovalOut"];
export type ReconciliationResponse = components["schemas"]["ReconciliationResponse"];

export interface PlatformAdminOverviewOut {
  status: string;
  organization_statistics: {
    total_tenants: number;
    total_departments: number;
    total_employees: number;
    companies: Array<{
      id: string;
      name: string;
      industry: string;
      departments_count: number;
      employees_count: number;
      created_at?: string | null;
    }>;
    industry_growth: Array<{
      industry: string;
      count: number;
    }>;
  };
  global_skill_library: {
    total_skills: number;
    total_universal_skills: number;
    total_mappings: number;
    canonical_skills_count: number;
    categories_distribution: Array<{
      category: string;
      count: number;
      percentage: number;
    }>;
  };
  skill_trends: {
    current_count: number;
    emerging_count: number;
    declining_count: number;
    archived_count: number;
    emerging_sample: Array<{
      pixel_id: string;
      skill_name: string;
      category: string;
      role_title: string;
      required_level: number;
      trend: string;
    }>;
    declining_sample: Array<{
      pixel_id: string;
      skill_name: string;
      category: string;
      role_title: string;
      required_level: number;
      trend: string;
    }>;
  };
  pending_governance: {
    pending_framework_approvals: number;
    pending_mapping_proposals: number;
    pending_taxonomy_reviews: number;
    total_pending: number;
    maker_checker_compliance_rate: number;
    governance_feed: Array<{
      id: string;
      type: string;
      pixel_id: string;
      status: string;
      note: string;
      timestamp?: string | null;
    }>;
  };
  pixel_monitoring: {
    total_pixel_ids: number;
    crosswalk_count: number;
    duplicate_pixel_ids: number;
    archived_leaks: number;
    status: string;
  };
  data_quality_and_imports: {
    total_import_runs: number;
    latest_import_filename: string;
    latest_import_timestamp?: string | null;
    validation_pass_rate: number;
    data_integrity_score: number;
    reconciliation_passed: boolean;
  };
  platform_audit_activity: Array<{
    id: number;
    entity_table: string;
    entity_id: string;
    change_type: string;
    actor_email: string;
    actor_role: string;
    reason?: string | null;
    timestamp?: string | null;
  }>;
  filters: {
    domains: string[];
    categories: string[];
    companies: Array<{ id: string; name: string }>;
    trends: string[];
  };
}

export interface ModuleCoverageOut {
  module: string;
  status: string;
  coverage_pct: number;
  rbac: string;
}

export interface DatabaseHealthOut {
  type: string;
  status: string;
  latency_ms: number;
}

export interface MigrationHealthOut {
  current_revision?: string | null;
  head_revision?: string | null;
  is_up_to_date: boolean;
}

export interface GovernanceHealthOut {
  pending_mapping_proposals: number;
  pending_framework_approvals: number;
  total_pending: number;
}

export interface OperationsHealthOut {
  failed_operations_count: number;
  audit_logging_active: boolean;
}

export interface AiProviderHealthOut {
  status: string;
  provider: string;
  mode: string;
}

export interface AdminSystemHealthOut {
  status: string;
  api_status: string;
  database: DatabaseHealthOut;
  migrations: MigrationHealthOut;
  governance: GovernanceHealthOut;
  operations: OperationsHealthOut;
  ai_provider: AiProviderHealthOut;
  module_coverage: ModuleCoverageOut[];
  overall_crud_coverage_pct: number;
}

export interface CareerReadinessSkillItem {
  skill_id: string;
  skill_name: string;
  importance: string;
  required_level: number;
  required_proficiency_name: string;
  actual_level?: number | null;
  actual_proficiency_name?: string | null;
  gap_levels?: number | null;
  status: string;
  provenance?: string | null;
  evidence?: string | null;
  recommended_courses?: PixelCourseMappingOut[];
}

export interface CareerReadinessOut {
  employee_id: string;
  employee_name: string;
  role_id: string;
  role_title: string;
  company_id: string;
  company_name: string;
  mandatory_skills_count: number;
  mandatory_met_count: number;
  mandatory_coverage_percent: number;
  overall_coverage_percent: number;
  assessment_coverage_percent: number;
  unassessed_skills_count: number;
  readiness_level: string;
  unassessed_warning?: string | null;
  recommended_action: string;
  critical_gaps: CareerReadinessSkillItem[];
  unassessed_skills: CareerReadinessSkillItem[];
  strengths: CareerReadinessSkillItem[];
}

export interface AdaptiveGapItemOut {
  pixel_id: string;
  skill_id: string;
  skill_name: string;
  category: string;
  requirement_type: string;
  importance: string;
  required_level: number;
  required_proficiency_name: string;
  status: "meets_requirement" | "below_requirement" | "not_assessed" | "exceeds_requirement";
  status_label?: string | null;
  actual_level?: number | null;
  actual_proficiency_name?: string | null;
  gap_levels?: number | null;
  recommended_levels?: number[];
  progression_label?: string | null;
  next_recommended_level?: number | null;
  skip_levels?: number[];
  skip_message?: string | null;
  placement_assessment_offered?: boolean;
  placement_message?: string | null;
  official_provenance?: string | null;
  official_assessed_on?: string | null;
  official_assessor_name?: string | null;
  official_evidence?: string | null;
  unverified_level?: number | null;
  unverified_proficiency_name?: string | null;
  unverified_provenance?: string | null;
  unverified_assessed_on?: string | null;
  self_assessed_status?: string | null;
  self_assessed_label?: string | null;
  is_verified?: boolean;
  rule_code?: string | null;
}

export interface SkillCompetencyOut {
  id: number;
  skill_id: string;
  skill_name: string;
  level: number;
  learning_outcomes: string[];
  concepts_and_subskills: string[];
  practical_exercises: Array<{ title: string; description: string; task_type: string }>;
  expected_performance: string;
  assessment_criteria: string[];
  evidence_of_proficiency: string;
  estimated_learning_hours: number;
}

export interface EmployeePreviewOut {
  preview_mode: boolean;
  read_only: boolean;
  authorized_viewer: {email: string; role: string};
  employee: {id: string; full_name: string; email: string; company_id: string; company_name: string; department_name: string; role_title: string; manager_id: string | null; is_synthetic_demo: boolean};
  gaps: EmployeeRoleGapsOut;
  career_readiness: CareerReadinessOut;
  learning_plan: (Pick<LearningPlanDetailsOut, "title" | "target_role_title" | "plan_type" | "daily_commitment_minutes" | "progress_percent" | "items_count"> & {completed_items_count:number; tasks:(LearningTaskOut & {completed_at?:string|null})[]}) | null;
  streaks: StreakSummaryOut;
  recent_assessments: {id:number; skill_id:string; retired_for_current_role?:boolean; assessed_level:number; provenance:string; assessor_name:string|null; assessed_on:string}[];
}

export interface GapLearningPath {
  employee_id: string;
  company_id: string;
  current_role_id: string | null;
  target_role_id: string;
  target_role_title: string;
  plan_id: number | null;
  role_progress: { verified: number; required: number };
  items: {
    skill_id: string;
    pixel_id: string;
    skill_name: string;
    current_level: number;
    required_level: number;
    stage: number;
    importance: string;
    item_id: number | null;
    alternative_group: string | null;
    alternative_recommended: boolean;
    learning_complete: boolean;
    assessment: { attempt_uid: string; status: string } | null;
    milestones: { level: number; learning_outcomes: string[] }[];
    resources: { title: string; url: string | null }[];
    reel?: PixelEducationalReelOut | null;
    prerequisites: string[];
  }[];
}

export interface LearningPlanStageItem {
  id: number;
  skill_id: string;
  skill_name: string;
  stage: string;
  priority_order: number;
  current_level: number | null;
  target_level: number;
  gap: number | null;
  estimated_hours: number;
  completed_hours: number;
  status: string;
  is_hidden?: boolean;
  skip_justification?: string | null;
  resource?: { id?: number; title?: string; url?: string } | null;
}

export interface LearningPlanDetailsOut {
  id: number;
  plan_uid: string;
  employee_id: string;
  company_id: string;
  title: string;
  plan_type: string;
  target_role_id?: string | null;
  target_role_title: string;
  is_active_primary: boolean;
  status: string;
  total_estimated_hours: number;
  daily_commitment_minutes: number;
  progress_percent: number;
  generation_source: string;
  target_completion_date?: string | null;
  stages: Record<string, LearningPlanStageItem[]>;
  items_count: number;
  tasks_summary: { total: number; pending: number; completed: number; skipped: number };
}

export interface LearningTaskOut {
  id: number;
  task_uid: string;
  plan_id: number;
  plan_item_id: number;
  skill_id: string;
  title: string;
  description?: string | null;
  task_type: string;
  estimated_minutes: number;
  actual_minutes_spent: number;
  scheduled_date: string;
  due_date: string;
  status: string;
}

export interface StreakSummaryOut {
  employee_id: string;
  current_streak: number;
  longest_streak: number;
  last_activity_date?: string | null;
  streak_freeze_available: number;
  total_active_days: number;
  total_minutes_learned: number;
  total_hours_learned: number;
  is_active_today: boolean;
  weekly_progress: { days_active: number; target_days: number; goal_met: boolean };
  next_milestone?: { name: string; required_streak: number; days_remaining: number } | null;
  badges: Array<{ id: string; name: string; required_streak: number; earned: boolean; description: string }>;
}

export interface HeatmapEntryOut {
  date: string;
  minutes: number;
  activities_count: number;
  intensity: number;
}

export interface AssessmentSkillOut {
  id: number;
  skill_id: string;
  skill_name: string;
  target_level: number;
  weight: number;
}

export interface AssessmentQuestionOption {
  id: string;
  text: string;
}

export interface AssessmentQuestionStudentOut {
  id: number;
  sequence_order: number;
  question_text: string;
  question_type: string;
  points: number;
  options?: AssessmentQuestionOption[] | null;
  skill_id?: string | null;
}

export interface AssessmentOut {
  id: number;
  assessment_uid: string;
  company_id: string;
  title: string;
  description?: string | null;
  assessment_type: string;
  target_role_id?: string | null;
  target_role_title?: string | null;
  target_proficiency_level?: number | null;
  time_limit_minutes: number;
  passing_score_percent: number;
  max_attempts: number;
  is_auto_graded: boolean;
  requires_manager_review: boolean;
  question_count: number;
  total_points: number;
  is_active: boolean;
  created_at: string;
  skills: AssessmentSkillOut[];
}

export interface AssessmentScheduleOut {
  id: number;
  schedule_uid: string;
  company_id: string;
  assessment_id: number;
  assessment_title?: string | null;
  title: string;
  start_time: string;
  end_time: string;
  timezone: string;
  is_proctored: boolean;
  instructions?: string | null;
  assigned_count: number;
  created_at: string;
}

export interface AssessmentAssignmentOut {
  id: number;
  assignment_uid: string;
  company_id: string;
  assessment_id: number;
  assessment_title: string;
  assessment_type: string;
  time_limit_minutes: number;
  passing_score_percent: number;
  schedule_id?: number | null;
  employee_id: string;
  assigned_by_user_id?: number | null;
  due_date?: string | null;
  is_mandatory: boolean;
  status: string;
  attempts_used: number;
  attempt_count?: number;
  max_attempts: number;
  highest_score?: number | null;
  best_score?: number | null;
  assigned_at: string;
}

export interface AssessmentAttemptOut {
  id: number;
  attempt_uid: string;
  company_id: string;
  assessment_id: number;
  assessment_title: string;
  employee_id: string;
  employee_name: string;
  attempt_number: number;
  status: "NOT_STARTED" | "IN_PROGRESS" | "SUBMITTED" | "EXPIRED" | "UNDER_REVIEW" | "PASSED" | "FAILED";
  score_percent?: number | null;
  passed?: boolean | null;
  started_at: string;
  submitted_at?: string | null;
  expires_at?: string | null;
  evaluator_feedback?: string | null;
  verified_assessment_id?: number | null;
}

export interface AssessmentAttemptDetailOut extends AssessmentAttemptOut {
  learning_path?: { role_id: string; skill_id: string } | null;
  questions: AssessmentQuestionStudentOut[];
  answers?: Record<string, string | number | string[] | boolean>;
  question_scores?: Record<string, number>;
}

export interface AssessmentAuditLogOut {
  id: number;
  company_id: string;
  assessment_id?: number | null;
  attempt_id?: number | null;
  actor_user_id?: number | null;
  actor_email?: string | null;
  action: string;
  details?: Record<string, unknown> | null;
  ip_address?: string | null;
  timestamp: string;
}

export interface CollectionOverviewOut {
  total_registered_websites: number;
  approved_sources: number;
  manual_review_sources?: number;
  rejected_sources?: number;
  disabled_sources?: number;
  active_sources: number;
  restricted_sources: number;
  failed_sources: number;
  sources_requiring_review: number;
  total_pages_collected: number;
  total_records_extracted: number;
  duplicate_records: number;
  data_validation_rate: number;
  extraction_completeness: number;
  avg_evidence_confidence: number;
  last_successful_crawl: string | null;
  next_scheduled_crawl: string | null;
}

export interface CollectionLookupsOut {
  countries: Array<{ code: string; name: string; region: string }>;
  languages: Array<{ code: string; name: string }>;
  categories: Array<{ slug: string; name: string; description: string | null }>;
  permission_statuses: string[];
  collection_methods: string[];
  data_types: string[];
}

export interface DataSourceSummaryOut {
  id: number;
  source_uid: string;
  name: string;
  domain: string;
  base_url: string;
  country_code: string;
  language_code: string;
  category_slug: string;
  website_type: string;
  status: string;
  permission_status: string;
  is_active: boolean;
  collection_method: string;
  data_type: string;
  priority: number;
  crawl_frequency: string;
  custom_interval_hours: number | null;
  next_scheduled_crawl: string | null;
  last_successful_crawl: string | null;
  health_status: string;
  avg_completeness: number;
  validation_rate: number;
  updated_at: string;
}

export interface DataSourceListOut {
  total: number;
  limit: number;
  offset: number;
  items: DataSourceSummaryOut[];
}

export interface CrawlJobOut {
  id: number;
  job_uid: string;
  source_id: number;
  source_name?: string | null;
  source_url?: string | null;
  source_status?: string | null;
  source_is_active?: boolean;
  domain?: string;
  trigger_type: string;
  crawler_used: string;
  status: string;
  priority: number;
  scheduled_for: string;
  started_at: string | null;
  finished_at: string | null;
  pages_discovered: number;
  pages_fetched: number;
  records_extracted: number;
  records_validated: number;
  duplicates_found: number;
  retry_count: number;
  max_retries: number;
  error_summary: string | null;
  is_retry_eligible?: boolean;
  retry_ineligible_reason?: string | null;
  policy_checks?: {
    robots_txt_status: string;
    robots_allowed: boolean;
    crawl_delay_seconds: number;
    requires_login: boolean;
    has_paywall: boolean;
    has_captcha: boolean;
    has_anti_bot: boolean;
    public_access_available: boolean;
  } | null;
  approval_notes?: string | null;
  evaluated_at?: string | null;
}

export interface ReviewQueueItemOut {
  id: number;
  review_uid: string;
  source_id: number;
  domain: string;
  review_type: string;
  status: string;
  title: string;
  reason: string;
  changed_elements: Array<Record<string, unknown>>;
  suggested_rule: Record<string, unknown> | null;
  sample_test_result: Record<string, unknown> | null;
  created_at: string;
  resolution_note: string | null;
}

export interface CollectionRecordOut {
  id: number;
  record_uid: string;
  source_id: number;
  source_url: string;
  canonical_url: string;
  extraction_method: string;
  is_duplicate: boolean;
  is_potentially_outdated: boolean;
  missing_fields: string[];
  entity_count: number;
  collected_at: string;
  normalized: {
    canonical_role: string | null;
    raw_title: string | null;
    normalized_title: string | null;
    raw_company: string | null;
    normalized_company: string | null;
    normalized_country: string | null;
    posted_date: string | null;
    normalized_skills: string[];
    validation_status: string;
  } | null;
  quality: {
    completeness_score: number;
    validity_score: number;
    reliability_score: number;
    freshness_score: number;
    verification_score: number;
    confidence_score: number;
    is_factual_accuracy_claim: boolean;
    confidence_explanation: string;
    provenance: Record<string, unknown>;
  } | null;
}

export interface CrawlLogOut {
  id: number;
  source_id: number | null;
  domain: string | null;
  crawl_job_id: number | null;
  level: string;
  category: string;
  message: string;
  suggested_action: string | null;
  context: Record<string, unknown>;
  created_at: string;
}

export interface DataSourceDetailOut {
  source: DataSourceSummaryOut;
  notes: string | null;
  retention_days: number;
  pii_minimization_enabled: boolean;
  permission: {
    permission_status: string;
    robots_txt_url: string | null;
    robots_txt_status: string;
    robots_allowed: boolean;
    crawl_delay_seconds: number;
    requests_per_minute: number;
    tos_summary: string | null;
    privacy_requirements: string | null;
    data_licensing: string | null;
    requires_login: boolean;
    has_paywall: boolean;
    has_captcha: boolean;
    has_anti_bot: boolean;
    public_access_available: boolean;
    domain_allowlist: string[];
    notes: string | null;
    evaluated_at: string;
  } | null;
  crawler_config: {
    crawler_engine: string;
    user_agent: string;
    respect_robots_txt: boolean;
    max_pages_per_run: number;
    max_depth: number;
    timeout_seconds: number;
    request_delay_seconds: number;
    pagination_selector: string | null;
    sitemap_url: string | null;
    use_sitemap: boolean;
    stay_within_domain: boolean;
    has_encrypted_credentials: boolean;
    credential_hint: string | null;
    is_enabled: boolean;
  } | null;
  health: {
    health_status: string;
    consecutive_failures: number;
    last_http_status: number | null;
    last_dom_hash: string | null;
    avg_completeness: number;
    validation_rate: number;
    error_rate: number;
    last_checked_at: string | null;
    last_success_at: string | null;
    last_failure_reason: string | null;
    corrective_action: string | null;
  } | null;
  extraction_rules: Array<{
    id: number;
    version: number;
    rule_name: string;
    target_type: string;
    item_selector: string;
    field_selectors_json: Record<string, string>;
    is_active: boolean;
    success_count: number;
    failure_count: number;
  }>;
  recent_jobs: CrawlJobOut[];
  recent_pages: Array<{
    id: number;
    url: string;
    http_status: number;
    language_detected: string | null;
    title: string | null;
    dom_hash: string;
    fetched_at: string;
  }>;
  recent_logs: CrawlLogOut[];
  change_history: Array<{
    id: number;
    entity_table: string;
    change_type: string;
    reason: string | null;
    changed_at: string;
  }>;
}

export interface EmploymentRecordIn {
  company_name: string;
  job_title: string;
  start_date: string;
  end_date?: string | null;
  is_current?: boolean;
  duration_months?: number | null;
  technologies_used?: string[];
  responsibilities?: string | null;
}

export interface SkillClaimIn {
  skill_id: string;
  claimed_level: number;
  raw_term?: string | null;
  notes?: string | null;
}

export interface EvidenceSubmissionCreate {
  current_role_id?: string;
  target_role_id?: string;
  certifications?: string[];
  project_evidence?: string[];
  processing_consent_granted?: boolean;
  submission_type?: "cv" | "portfolio" | "github" | "employment_history" | "combined";
  cv_raw_text?: string | null;
  cv_filename?: string | null;
  portfolio_url?: string | null;
  github_url?: string | null;
  employment_history?: EmploymentRecordIn[];
  declared_skills?: SkillClaimIn[];
  ai_consent_granted?: boolean;
}

export interface EmploymentRecordVerifyRequest {
  status: "verified" | "unverified" | "disputed";
  notes?: string | null;
}

export interface DiagnosticSkillTarget {
  skill_id: string;
  claimed_level: number;
}

export interface DiagnosticCreateRequest {
  target_role_id?: string | null;
  skills: DiagnosticSkillTarget[];
  passing_threshold_percent?: number;
}

export interface DiagnosticEvaluateRequest {
  attempt_id: number;
}

export interface EvidenceSubmissionOut {
  submission_uid: string;
  employee_id: string;
  company_id: number;
  submission_type: string;
  status: string;
  submitted_at: string;
  cv_filename?: string | null;
  portfolio_url?: string | null;
  github_url?: string | null;
  ai_consent_granted: boolean;
  employment_records: Array<{
    record_uid: string;
    company_name: string;
    job_title: string;
    start_date: string;
    end_date?: string | null;
    is_current: boolean;
    duration_months: number;
    technologies_used: string[];
    hr_verification_status: string;
  }>;
  skill_claims: Array<{
    claim_uid: string;
    skill_id: string;
    claimed_level: number;
    evidence_source: string;
    extraction_confidence: number;
    validation_status: string;
    raw_extracted_term?: string | null;
  }>;
}

export interface SkillClaimOut {
  claim_uid: string;
  skill_id: string;
  claimed_level: number;
  evidence_source: string;
  evidence_summary?: string | null;
  extraction_confidence: number;
  raw_extracted_term?: string | null;
  validation_status: string;
  created_at: string;
}

export interface DiagnosticAssessmentOut {
  diagnostic_uid: string;
  assessment_id: number;
  employee_id: string;
  company_id: number;
  target_role_id?: string | null;
  passing_threshold_percent: number;
  status: string;
  overall_score?: number | null;
  overall_passed?: boolean | null;
  skills: Array<{
    skill_id: string;
    tested_level: number;
    questions_count: number;
    correct_count: number;
    score_percent: number;
    passed: boolean;
    prerequisites_satisfied: string[];
    failed_competency_areas: string[];
    recommended_action: string;
    lower_diagnostic_offered_level?: number | null;
  }>;
}

export interface ExperienceAwareGapsOut {
  employee: {
    id: string;
    full_name: string;
    email: string;
    company_id: string;
  };
  role: {
    id: string;
    job_title: string;
    job_family: string;
    career_level: string;
    total_skills_count: number;
  };
  experience_profile: {
    total_experience_years: number;
    verified_experience_years: number;
    seniority_tier: string;
    employment_records_count: number;
    hr_verified_records_count: number;
    policy_notice: string;
  };
  readiness_indicator: {
    readiness_percent: number;
    demonstrated_skills_count: number;
    skills_needing_validation_count: number;
    missing_foundation_count: number;
    total_required_skills: number;
  };
  skills_already_demonstrated: Array<{
    skill_id: string;
    skill_name: string;
    verified_level: number;
    required_level: number;
    provenance: string;
    assessed_on?: string | null;
  }>;
  skills_needing_validation: Array<{
    skill_id: string;
    skill_name: string;
    claimed_level: number;
    required_level: number;
    evidence_source: string;
    extraction_confidence: number;
    status: string;
  }>;
  missing_foundation_competencies: Array<{
    skill_id: string;
    skill_name: string;
    required_level: number;
    current_level: number;
    gap: number;
    action: string;
  }>;
  all_skill_gaps: Array<Record<string, unknown>>;
}

export interface QualityIssue {
  code: string;
  field?: string;
  message: string;
  severity: "BLOCKER" | "WARNING" | "INFO";
}

export interface QualityValidationResult {
  is_valid: boolean;
  score: number;
  blockers: QualityIssue[];
  warnings: QualityIssue[];
  sanitized_payload?: Record<string, unknown>;
}

export interface FrameworkDiffItemAdded {
  skill_id?: string;
  skill_name: string;
  required_proficiency?: number;
  requirement_type?: string;
  badge: "Added";
}

export interface FrameworkDiffItemRemoved {
  skill_id?: string;
  skill_name: string;
  badge: "Removed";
}

export interface FrameworkDiffItemModified {
  skill_id?: string;
  skill_name: string;
  field: string;
  published_value: unknown;
  draft_value: unknown;
  badge: "Modified";
}

export interface FrameworkDiffOut {
  pixel_id: string;
  resolved_pixel_id?: string;
  role_id?: string;
  published_version: number;
  draft_version: number;
  skills_added: FrameworkDiffItemAdded[];
  skills_removed: FrameworkDiffItemRemoved[];
  skills_modified: FrameworkDiffItemModified[];
  author?: string | null;
  updated_at?: string | null;
  status: "NO_DRAFT" | "DRAFT_PENDING";
}

export interface FrameworkPublishOut {
  status: string;
  pixel_id: string;
  version: number;
  snapshot_uid: string;
  published_mappings_count: number;
  recalculation: Record<string, unknown>;
}

export interface AssessmentSnapshotOut {
  attempt_uid: string;
  snapshot_uid: string;
  assessment_id: number;
  title: string;
  passing_score_percent: number;
  rubric: Record<string, unknown>;
  questions: Array<Record<string, unknown>>;
  score_percent?: number | null;
  passed?: boolean | null;
  created_at: string;
  is_frozen: boolean;
}

export interface UserNotificationOut {
  id: number;
  user_id: number;
  tenant_id?: string | null;
  category: string;
  title: string;
  message: string;
  action_url?: string | null;
  is_read: boolean;
  created_at: string;
}

export interface BackgroundJobOut {
  job_id: string;
  tenant_id?: string | null;
  job_type: string;
  status: string;
  progress_percent: number;
  result_payload?: Record<string, unknown> | null;
  error_details?: string | null;
  created_at: string;
  updated_at: string;
  completed_at?: string | null;
}

export interface ExplainableRecommendationOut {
  role_name: string;
  skill_name: string;
  required_level: number;
  source: string;
  confidence_percent: number;
  confidence_score: number;
  rationale: string;
  market_context: string;
  action_options: string[];
  review_status: string;
}

const DEFAULT_REMOTE_API_BASE = "https://rsf-api.agentsofhr.com";

export const API_BASE = (
  process.env.NEXT_PUBLIC_API_BASE_URL || DEFAULT_REMOTE_API_BASE
).replace(/\/+$/, "");

const TOKEN_KEY = "rsf_access_token";

export class ApiError extends Error {
  status: number;
  code?: string;
  data?: unknown;
  constructor(message: string, status: number, code?: string, data?: unknown) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
    this.data = data;
  }
}

export function isConcurrencyConflict(err: unknown): boolean {
  return err instanceof ApiError && (err.status === 409 || err.code === "CONCURRENCY_CONFLICT");
}

export function getAuthToken(): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem(TOKEN_KEY);
}

function uploadWithProgress<T>(path: string, form: FormData, progress: (percent: number) => void): Promise<T> {
  return new Promise((resolve, reject) => {
    const request = new XMLHttpRequest();
    request.open("POST", `${API_BASE}${path}`);
    request.timeout = 600_000;
    request.responseType = "json";
    request.setRequestHeader("Accept", "application/json");
    const token = getAuthToken();
    if (token) request.setRequestHeader("Authorization", `Bearer ${token}`);
    request.upload.onprogress = (event) => {
      if (event.lengthComputable) progress(Math.round(100 * event.loaded / event.total));
    };
    request.upload.onload = () => progress(100);
    request.onload = () => {
      if (request.status >= 200 && request.status < 300 && request.response) {
        resolve(request.response);
      } else {
        const detail = request.response?.detail;
        reject(new ApiError(typeof detail === "string" ? detail : `Upload failed (${request.status})`, request.status));
      }
    };
    request.onerror = () => reject(new Error("Connection lost during upload. Try again."));
    request.ontimeout = () => reject(new Error("Upload timed out. Check import history before retrying."));
    request.send(form);
  });
}

type ImportPreview = {
  batch_uid: string;
  dataset_type: string;
  filename: string;
  file_format: string;
  overwrite_existing: boolean;
  status: string;
  total_rows: number;
  valid_rows: number;
  duplicate_rows: number;
  error_rows: number;
  preview_rows: Array<Record<string, string>>;
  errors: Array<{ row_number: number; error: string }>;
};

export function setAuthToken(token: string | null): void {
  if (typeof window === "undefined") return;
  if (token) {
    window.localStorage.setItem(TOKEN_KEY, token);
    document.cookie = `rsf_session=${encodeURIComponent(token)}; path=/; max-age=604800; SameSite=Lax`;
  } else {
    window.localStorage.removeItem(TOKEN_KEY);
    document.cookie = "rsf_session=; path=/; max-age=0; SameSite=Lax";
    document.cookie = "rsip_session=; path=/; max-age=0; SameSite=Lax";
    document.cookie = "token=; path=/; max-age=0; SameSite=Lax";
  }
}

export async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const token = getAuthToken();
  const headers = new Headers(init?.headers);
  headers.set("Accept", "application/json");
  if (token && !headers.has("Authorization")) {
    headers.set("Authorization", `Bearer ${token}`);
  }
  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    credentials: "include",
    headers,
  });
  if (!res.ok) {
    let detail = res.statusText ? `${res.statusText} (${res.status})` : `Request failed (${res.status})`;
    let parsedBody: Record<string, unknown> | undefined = undefined;
    try {
      const rawText = await res.text();
      if (rawText) {
        try {
          parsedBody = JSON.parse(rawText) as Record<string, unknown>;
          if (parsedBody?.detail) {
            detail =
              typeof parsedBody.detail === "string"
                ? parsedBody.detail
                : Array.isArray(parsedBody.detail)
                  ? (parsedBody.detail as Array<{ msg?: string }>).map((d) => d.msg ?? JSON.stringify(d)).join("; ")
                  : JSON.stringify(parsedBody.detail);
          } else if (typeof parsedBody?.message === "string") {
            detail = parsedBody.message;
          } else if (typeof parsedBody?.title === "string") {
            detail = `${parsedBody.title} (${res.status})`;
          }
          if (res.status >= 500 && typeof parsedBody?.trace_id === "string") {
            detail = `${detail} [trace: ${parsedBody.trace_id}]`;
          }
        } catch {
          const trimmed = rawText.trim();
          if (trimmed && !trimmed.startsWith("<")) {
            detail = `${trimmed.slice(0, 200)} (${res.status})`;
          }
        }
      }
    } catch {
      // ignore unreadable error body
    }
    const code = (parsedBody?.code as string | undefined) || (res.status === 409 ? "CONCURRENCY_CONFLICT" : undefined);
    throw new ApiError(detail, res.status, code, parsedBody);
  }
  if (res.status === 204) {
    return undefined as T;
  }
  return res.json() as Promise<T>;
}

export const api = {
  getHealth: () => apiFetch<HealthResponse>("/api/v1/health"),
  signup: (payload: SignupRequest) =>
    apiFetch<TokenResponse>("/api/v1/auth/signup", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),
  login: (payload: LoginRequest) =>
    apiFetch<TokenResponse>("/api/v1/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),
  logout: () => apiFetch<{ status: string }>("/api/v1/auth/logout", { method: "POST" }),
  me: Object.assign(
    () => apiFetch<UserOut>("/api/v1/auth/me"),
    {
      getSummary: () => apiFetch<any>("/api/v1/me/skills/summary"),
      getJourney: () => apiFetch<any>("/api/v1/me/skills/journey"),
      getSkillHistory: (skillId: string) => apiFetch<any>(`/api/v1/me/skills/${encodeURIComponent(skillId)}/history`),
      getRemainingSkills: () => apiFetch<any>("/api/v1/me/skills/remaining"),
      getSkillChanges: () => apiFetch<any>("/api/v1/me/skills/changes"),
      getLearningTasks: () => apiFetch<any>("/api/v1/me/learning/tasks"),
      getOverdueTasks: () => apiFetch<any>("/api/v1/me/learning/overdue"),
      startTask: (taskId: number) =>
        apiFetch<any>(`/api/v1/me/learning/tasks/${taskId}/start`, { method: "POST" }),
      submitTask: (taskId: number, payload: { notes: string; actual_minutes_spent?: number }) =>
        apiFetch<any>(`/api/v1/me/learning/tasks/${taskId}/submit`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        }),
      listProficiencyRequests: () => apiFetch<any>("/api/v1/me/proficiency-requests"),
      createProficiencyRequest: (payload: {
        skill_id: string;
        requested_level: number;
        project_name: string;
        project_description: string;
        repository_url?: string;
        supporting_documents?: string;
        explanation: string;
      }) =>
        apiFetch<any>("/api/v1/me/proficiency-requests", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        }),
      getCareerTargets: (departmentId?: string) =>
        apiFetch<any>(`/api/v1/me/career/targets${departmentId ? `?department_id=${encodeURIComponent(departmentId)}` : ""}`),
      compareCareer: (payload: { target_role_id: string }) =>
        apiFetch<any>("/api/v1/me/career/compare", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        }),
      getTransferableSkills: () => apiFetch<any>("/api/v1/me/career/transferable-skills"),
      getCareerProgress: () => apiFetch<any>("/api/v1/me/career/progress"),
      getNotifications: () => apiFetch<any>("/api/v1/me/notifications"),
      markNotificationRead: (notificationId: number) =>
        apiFetch<any>(`/api/v1/me/notifications/${notificationId}/read`, { method: "POST" }),
      updateProgress: (skillId: string, points_to_add: number = 1) =>
        apiFetch<any>(`/api/v1/me/skills/${encodeURIComponent(skillId)}/progress`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ points_to_add }),
        }),
      requestMeeting: (payload: { meeting_with: string; agenda: string; proposed_date?: string; notes?: string }) =>
        apiFetch<any>("/api/v1/me/meeting-requests", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        }),
      getAspirations: () => apiFetch<any>("/api/v1/me/aspirations"),
      updateAspirations: (payload: {
        primary_aspiration: string;
        secondary_aspiration: string;
        shared_with_manager: boolean;
        shared_with_hr: boolean;
      }) =>
        apiFetch<any>("/api/v1/me/aspirations", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        }),
      getIjp: () => apiFetch<any>("/api/v1/me/ijp"),
      applyIjp: (jobId: string, payload?: { notes?: string }) =>
        apiFetch<any>(`/api/v1/me/ijp/${encodeURIComponent(jobId)}/apply`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload || {}),
        }),
    }
  ),
  forgotPassword: (payload: { email: string }) =>
    apiFetch<{
      status: string;
      message: string;
      reset_token: string | null;
      reset_path: string | null;
    }>("/api/v1/auth/forgot-password", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),
  resetPassword: (payload: { token: string; new_password: string }) =>
    apiFetch<{ status: string; message: string; email: string }>("/api/v1/auth/reset-password", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),
  getRoleSuggestions: (q?: string, signal?: AbortSignal) => {
    const suffix = q ? `?q=${encodeURIComponent(q)}` : "";
    return apiFetch<RoleSuggestionOut[]>(`/api/v1/roles/suggestions${suffix}`, { signal });
  },
  searchRolesExpanded: (q: string, signal?: AbortSignal) =>
    apiFetch<RoleSearchResponse>(
      `/api/v1/roles/search?q=${encodeURIComponent(q)}`, { signal }
    ),
  resolveRole: (q: string) =>
    apiFetch<Record<string, unknown>>(`/api/v1/roles/resolve?q=${encodeURIComponent(q)}`),
  getFilterOptions: () => apiFetch<FilterOptionsOut>("/api/v1/filters"),
  getTaxonomy: () => apiFetch<{ domains: TaxonomyDomainOut[] }>("/api/v1/taxonomy"),
  createTaxonomyDomain: (payload: { name: string; description?: string }) =>
    apiFetch<{ id: number; name: string; slug: string }>("/api/v1/taxonomy/domains", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),
  createTaxonomyRole: (payload: {
    domain_id: number;
    name: string;
    default_industry?: string;
  }) =>
    apiFetch<{ id: number; domain_id: number; name: string }>("/api/v1/taxonomy/roles", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),
  createTaxonomyStack: (payload: {
    role_id: number;
    name: string;
    skills: Array<{
      skill_name: string;
      skill_category: string;
      skill_group: string;
      requirement_type: string;
      base_proficiency: number;
    }>;
  }) =>
    apiFetch<{ id: number; role_id: number; name: string }>("/api/v1/taxonomy/stacks", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),
  submitManualFramework: (payload: {
    job_role: string; domain: string; industry: string;
    skills: Array<{skill_name: string; definition: string; required_proficiency: number; evidence_reference: string}>;
  }) => apiFetch<{status: string; framework_pixel_id: string; approval_status: string}>(
    "/api/v1/frameworks/manual-review", {method: "POST", body: JSON.stringify(payload)}
  ),
  generateFramework: (payload: GenerateFrameworkRequest) =>
    apiFetch<GeneratedFrameworkResponse>("/api/v1/frameworks/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),
  getFramework: (pixelId: string) =>
    apiFetch<GeneratedFrameworkResponse>(
      `/api/v1/frameworks/${encodeURIComponent(pixelId)}`
    ),
  getFrameworkDiff: (pixelId: string) =>
    apiFetch<FrameworkDiffOut>(
      `/api/v1/frameworks/${encodeURIComponent(pixelId)}/diff`
    ),
  saveFrameworkDraft: (pixelId: string, payload: Record<string, unknown>) =>
    apiFetch<FrameworkDiffOut>(
      `/api/v1/frameworks/${encodeURIComponent(pixelId)}/draft`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      }
    ),
  publishFramework: (pixelId: string) =>
    apiFetch<FrameworkPublishOut>(
      `/api/v1/frameworks/${encodeURIComponent(pixelId)}/publish`,
      { method: "POST" }
    ),
  getMarketSummary: () => apiFetch<MarketDatasetSummaryOut>("/api/v1/market-datasets/summary"),
  uploadMarketCsv: (payload: MarketCsvUploadRequest) =>
    apiFetch<MarketDatasetIngestResponse>("/api/v1/market-datasets/upload-csv", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),
  uploadMarketCsvFile: (formData: FormData) =>
    apiFetch<MarketDatasetIngestResponse>("/api/v1/market-datasets/upload-csv-file", {
      method: "POST",
      body: formData,
    }),
  deleteMarketSource: (sourceId: number) =>
    apiFetch<void>(`/api/v1/market-datasets/sources/${sourceId}`, {
      method: "DELETE",
    }),
  exportUrl: (pixelId: string, format: "csv" | "json") =>
    `${API_BASE}/api/v1/frameworks/${encodeURIComponent(pixelId)}/export?format=${format}`,

  dataManagement: {
    listDatasets: () =>
      apiFetch<{
        datasets: Array<{
          dataset_type: string;
          label: string;
          required_columns: string[];
          columns: string[];
          record_count: number;
        }>;
      }>("/api/v1/data-management/datasets"),
    previewImport: (formData: FormData) =>
      apiFetch<ImportPreview>("/api/v1/data-management/preview", {
        method: "POST",
        body: formData,
      }),
    previewImportWithProgress: (formData: FormData, progress: (percent: number) => void) =>
      uploadWithProgress<ImportPreview>("/api/v1/data-management/preview", formData, progress),
    confirmImport: (batchUid: string) =>
      apiFetch<{
        batch: {
          batch_uid: string;
          status: string;
          valid_rows: number;
          duplicate_rows: number;
          inserted_count: number;
          updated_count: number;
          review_proposals_created?: number;
        };
        market_summary: MarketDatasetSummaryOut | null;
      }>(`/api/v1/data-management/confirm/${encodeURIComponent(batchUid)}`, {
        method: "POST",
      }),
    rollbackImport: (batchUid: string) =>
      apiFetch<{ batch_uid: string; status: string }>(
        `/api/v1/data-management/rollback/${encodeURIComponent(batchUid)}`,
        { method: "POST" }
      ),
    listHistory: (companyId?: string) =>
      apiFetch<{
        batches: Array<{
          batch_uid: string;
          dataset_type: string;
          company_id: string | null;
          proposal_ids: string[];
          filename: string;
          file_format: string;
          uploaded_by_email: string;
          status: string;
          total_rows: number;
          inserted_count: number;
          updated_count: number;
          error_rows: number;
          created_at: string | null;
        }>;
      }>(`/api/v1/data-management/history${companyId ? `?company_id=${encodeURIComponent(companyId)}` : ""}`),
    getRecords: (datasetType: string, params?: { search?: string; page?: number; page_size?: number }) => {
      const searchParams = new URLSearchParams();
      if (params?.search) searchParams.set("search", params.search);
      if (params?.page) searchParams.set("page", String(params.page));
      if (params?.page_size) searchParams.set("page_size", String(params.page_size));
      const qs = searchParams.toString();
      return apiFetch<{
        dataset_type: string;
        total: number;
        page: number;
        page_size: number;
        total_pages: number;
        columns: string[];
        records: Array<Record<string, unknown>>;
      }>(`/api/v1/data-management/records/${encodeURIComponent(datasetType)}${qs ? `?${qs}` : ""}`);
    },
    downloadFile: async (path: string, fallbackName: string) => {
      const token = getAuthToken();
      const headers = new Headers();
      if (token) headers.set("Authorization", `Bearer ${token}`);
      const res = await fetch(`${API_BASE}${path}`, { headers });
      if (!res.ok) throw new ApiError(`Download failed (${res.status})`, res.status);
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = fallbackName;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
    },
  },

  org: {
    getCompanies: () => apiFetch<OrgCompanyOut[]>("/api/v1/org/companies"),
    createCompany: (payload: {
      name: string;
      industry: string;
      industry_domain: string;
      admin_email?: string;
      admin_full_name?: string;
      admin_password?: string;
    }) =>
      apiFetch<OrgCompanyOut>("/api/v1/org/companies", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      }),
    searchRoles: (params: {
      q?: string;
      company?: string;
      department?: string;
      skill_trend?: string;
    }, signal?: AbortSignal) => {
      const qs = new URLSearchParams();
      if (params.q) qs.set("q", params.q);
      if (params.company) qs.set("company", params.company);
      if (params.department) qs.set("department", params.department);
      if (params.skill_trend) qs.set("skill_trend", params.skill_trend);
      const suffix = qs.toString() ? `?${qs.toString()}` : "";
      return apiFetch<OrgRoleSummaryOut[]>(`/api/v1/org/roles${suffix}`, { signal });
    },
    getRoleDetail: (roleId: string, skillTrend?: string) => {
      const suffix = skillTrend ? `?skill_trend=${encodeURIComponent(skillTrend)}` : "";
      return apiFetch<OrgRoleDetailOut>(
        `/api/v1/org/roles/${encodeURIComponent(roleId)}${suffix}`
      );
    },
    getRoleArchivedSkills: (roleId: string) =>
      apiFetch<OrgRoleArchivedSkillsOut>(
        `/api/v1/org/roles/${encodeURIComponent(roleId)}/archived-skills`
      ),
    listEmployees: () => apiFetch<OrgEmployeeSummaryOut[]>("/api/v1/org/employees"),
    createEmployee: (payload: EmployeeCreateInput) =>
      apiFetch<EmployeeDetailOut>("/api/v1/org/employees", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      }),
    updateEmployee: (employeeId: string, payload: EmployeeUpdateInput) =>
      apiFetch<EmployeeDetailOut>(`/api/v1/org/employees/${encodeURIComponent(employeeId)}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      }),
    deactivateEmployee: (employeeId: string, reason = "Employee offboarding") =>
      apiFetch<{ status: string; message: string }>(
        `/api/v1/org/employees/${encodeURIComponent(employeeId)}/deactivate`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ reason }),
        }
      ),
    getEmployeeGaps: (employeeId: string, roleId: string) =>
      apiFetch<EmployeeRoleGapsOut>(
        `/api/v1/org/employees/${encodeURIComponent(employeeId)}/gaps/${encodeURIComponent(roleId)}`
      ),
    getAssessmentHistory: (employeeId: string, skillId: string, limit = 20, offset = 0) =>
      apiFetch<AssessmentHistoryPageOut>(
        `/api/v1/org/employees/${encodeURIComponent(employeeId)}/skills/${encodeURIComponent(skillId)}/assessments?limit=${limit}&offset=${offset}`
      ),
    createAssessment: (payload: CreateAssessmentRequest) =>
      apiFetch<AssessmentCreatedOut>("/api/v1/org/assessments", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      }),
    getCareerReadiness: (employeeId: string, roleId: string) =>
      apiFetch<CareerReadinessOut>(
        `/api/v1/org/employees/${encodeURIComponent(employeeId)}/career-readiness/${encodeURIComponent(roleId)}`
      ),
    getEmployeePreview: (employeeId: string) =>
      apiFetch<EmployeePreviewOut>(
        `/api/v1/org/employees/${encodeURIComponent(employeeId)}/preview`
      ),
  },

  learning: {
    gapPath: (employeeId: string, roleId: string, create = false) =>
      apiFetch<GapLearningPath>(
        `/api/v1/learning/gap-path/${encodeURIComponent(employeeId)}/${encodeURIComponent(roleId)}`,
        { method: create ? "POST" : "GET" }
      ),
    gapAssessment: (employeeId: string, roleId: string, pixelId: string) =>
      apiFetch<{ attempt_uid: string; status: string }>(
        `/api/v1/learning/gap-path/${encodeURIComponent(employeeId)}/${encodeURIComponent(roleId)}/${encodeURIComponent(pixelId)}/assessment`,
        { method: "POST" }
      ),
    generateRoadmap: (payload: {
      target_role_id: string;
      employee_id?: string;
      daily_commitment_minutes?: number;
      plan_type?: string;
    }) =>
      apiFetch<LearningPlanDetailsOut>("/api/v1/learning/roadmaps/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      }),
    listRoadmaps: (employeeId?: string) => {
      const suffix = employeeId ? `?employee_id=${encodeURIComponent(employeeId)}` : "";
      return apiFetch<
        Array<{
          id: number;
          plan_uid: string;
          title: string;
          target_role_id?: string;
          target_role_title?: string;
          is_active_primary: boolean;
          status: string;
          progress_percent: number;
          total_estimated_hours: number;
          target_completion_date?: string;
        }>
      >(`/api/v1/learning/roadmaps${suffix}`);
    },
    getRoadmap: (planId: number, hideCompleted?: boolean) => {
      const suffix = hideCompleted ? "?hide_completed=true" : "";
      return apiFetch<LearningPlanDetailsOut>(`/api/v1/learning/roadmaps/${planId}${suffix}`);
    },
    toggleHideItem: (planId: number, itemId: number, isHidden?: boolean) =>
      apiFetch<{ item_id: number; is_hidden: boolean; status: string }>(
        `/api/v1/learning/roadmaps/${planId}/items/${itemId}/hide`,
        {
          method: "PATCH",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ is_hidden: isHidden }),
        }
      ),
    activateRoadmap: (planId: number) =>
      apiFetch<LearningPlanDetailsOut>(`/api/v1/learning/roadmaps/${planId}/activate`, {
        method: "POST",
      }),
    updateItemStatus: (
      planId: number,
      itemId: number,
      status: "not_started" | "in_progress" | "completed" | "skipped",
      skip_justification?: string
    ) =>
      apiFetch<{ id: number; status: string; plan_progress_percent: number }>(
        `/api/v1/learning/roadmaps/${planId}/items/${itemId}`,
        {
          method: "PATCH",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ status, skip_justification }),
        }
      ),
    getDailyTasks: (
      employeeId?: string,
      filters?: { start_date?: string; end_date?: string; status_filter?: string }
    ) => {
      const params = new URLSearchParams();
      if (employeeId) params.set("employee_id", employeeId);
      if (filters?.start_date) params.set("start_date", filters.start_date);
      if (filters?.end_date) params.set("end_date", filters.end_date);
      if (filters?.status_filter) params.set("status_filter", filters.status_filter);
      const suffix = params.toString() ? `?${params.toString()}` : "";
      return apiFetch<LearningTaskOut[]>(`/api/v1/learning/tasks/daily${suffix}`);
    },
    completeTask: (taskId: number, payload: { actual_minutes_spent?: number; notes?: string }) =>
      apiFetch<{ task: LearningTaskOut; streak: StreakSummaryOut }>(
        `/api/v1/learning/tasks/${taskId}/complete`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        }
      ),
    skipTask: (taskId: number, reason?: string) =>
      apiFetch<{ id: number; status: string }>(`/api/v1/learning/tasks/${taskId}/skip`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ reason }),
      }),
    rescheduleTasks: (payload?: { employee_id?: string; new_start_date?: string }) =>
      apiFetch<{ rescheduled_count: number; message: string }>("/api/v1/learning/tasks/reschedule", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload || {}),
      }),
    getStreaks: (employeeId?: string) => {
      const suffix = employeeId ? `?employee_id=${encodeURIComponent(employeeId)}` : "";
      return apiFetch<StreakSummaryOut>(`/api/v1/learning/streaks${suffix}`);
    },
    getHeatmap: (employeeId?: string, days = 365) => {
      const params = new URLSearchParams();
      if (employeeId) params.set("employee_id", employeeId);
      params.set("days", String(days));
      return apiFetch<HeatmapEntryOut[]>(`/api/v1/learning/activity-heatmap?${params.toString()}`);
    },
  },

  admin: {
    getOverview: (params?: { domain?: string; category?: string; trend?: string; company_id?: string }) => {
      const qs = new URLSearchParams();
      if (params?.domain) qs.set("domain", params.domain);
      if (params?.category) qs.set("category", params.category);
      if (params?.trend) qs.set("trend", params.trend);
      if (params?.company_id) qs.set("company_id", params.company_id);
      const suffix = qs.toString() ? `?${qs.toString()}` : "";
      return apiFetch<PlatformAdminOverviewOut>(`/api/v1/admin/overview${suffix}`);
    },
    listFrameworks: (provider?: string, approvalStatus?: string) => {
      const params = new URLSearchParams();
      if (provider && provider !== "all") params.set("provider", provider);
      if (approvalStatus && approvalStatus !== "All") params.set("approval_status", approvalStatus);
      const qs = params.toString() ? `?${params.toString()}` : "";
      return apiFetch<AdminFrameworkSummaryOut[]>(`/api/v1/admin/frameworks${qs}`);
    },
    getKnowledgeRegistrySummary: (companyId?: string) => {
      const qs = companyId ? `?company_id=${encodeURIComponent(companyId)}` : "";
      return apiFetch<AIKnowledgeRegistrySummaryOut>(`/api/v1/admin/knowledge-registry/summary${qs}`);
    },
    decideFramework: (pixelId: string, payload: AdminApprovalRequest) =>
      apiFetch<AdminApprovalOut>(
        `/api/v1/admin/frameworks/${encodeURIComponent(pixelId)}/decision`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        }
      ),
    getReconciliation: () => apiFetch<ReconciliationResponse>("/api/v1/admin/reconciliation"),
    getSystemHealth: () => apiFetch<AdminSystemHealthOut>("/api/v1/admin/health"),
    listIssues: (companyId?: string, status?: string) => {
      const params = new URLSearchParams();
      if (companyId) params.set("company_id", companyId);
      if (status) params.set("issue_status", status);
      const suffix = params.toString() ? `?${params.toString()}` : "";
      return apiFetch<any[]>(`/api/v1/org/issues${suffix}`);
    },
    createIssue: (payload: { company_id: string; pixel_id?: string; title: string; description: string; priority: string }) =>
      apiFetch<any>("/api/v1/org/issues", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      }),
    updateIssueStatus: (issueId: number, payload: { status: string; resolution_notes?: string }) =>
      apiFetch<any>(`/api/v1/org/issues/${issueId}/status`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      }),
    listOrganizations: () => apiFetch<any[]>("/api/v1/org/companies"),
    cleanupTestData: () =>
      apiFetch<{ status: string; cleaned_companies: number; message: string }>(
        "/api/v1/admin/test-cleanup",
        {
          method: "POST",
        }
      ),
  },

  collection: {
    getOverview: () => apiFetch<CollectionOverviewOut>("/api/v1/collection/overview"),
    getLookups: () => apiFetch<CollectionLookupsOut>("/api/v1/collection/lookups"),
    listSources: (params: {
      country?: string;
      category?: string;
      status?: string;
      collection_method?: string;
      data_type?: string;
      updated_after?: string;
      q?: string;
      limit?: number;
      offset?: number;
    }) => {
      const qs = new URLSearchParams();
      Object.entries(params).forEach(([k, v]) => {
        if (v !== undefined && v !== null && String(v).trim() !== "") {
          qs.set(k, String(v));
        }
      });
      const suffix = qs.toString() ? `?${qs.toString()}` : "";
      return apiFetch<DataSourceListOut>(`/api/v1/collection/sources${suffix}`);
    },
    getSourceDetail: (sourceId: number) =>
      apiFetch<DataSourceDetailOut>(`/api/v1/collection/sources/${sourceId}`),
    registerSource: (payload: {
      name: string;
      base_url: string;
      country_code: string;
      language_code: string;
      category_slug: string;
      collection_method?: string;
      data_type?: string;
      crawl_frequency?: string;
      priority?: number;
      notes?: string;
      raw_credential?: string;
    }) =>
      apiFetch<{ duplicate_domain_detected: boolean; source: DataSourceSummaryOut }>(
        "/api/v1/collection/sources",
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        }
      ),
    classifySource: (
      sourceId: number,
      payload: {
        fetch_live_robots?: boolean;
        permission_status?: string;
        requires_login?: boolean;
        has_paywall?: boolean;
        has_captcha?: boolean;
        has_anti_bot?: boolean;
        crawl_delay_seconds?: number;
        notes?: string;
      }
    ) =>
      apiFetch<{ source_id: number; status: string; permission_status: string }>(
        `/api/v1/collection/sources/${sourceId}/classify`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        }
      ),
    reviewSource: (
      sourceId: number,
      payload: {
        decision: string;
        notes?: string;
        crawl_delay_seconds?: number;
        domain_allowlist?: string[];
      }
    ) =>
      apiFetch<{
        source_id: number;
        source_name: string;
        status: string;
        permission_status: string;
        is_active: boolean;
        notes: string | null;
        evaluated_at: string;
      }>(`/api/v1/collection/sources/${sourceId}/review`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      }),
    testExtractSource: (sourceId: number) =>
      apiFetch<{ activated: boolean; reason: string; is_active: boolean; job: CrawlJobOut | null }>(
        `/api/v1/collection/sources/${sourceId}/test-extract`,
        { method: "POST" }
      ),
    crawlSource: (sourceId: number) =>
      apiFetch<CrawlJobOut>(`/api/v1/collection/sources/${sourceId}/crawl`, {
        method: "POST",
      }),
    updateConfig: (
      sourceId: number,
      payload: {
        crawler_engine?: string;
        max_pages_per_run?: number;
        request_delay_seconds?: number;
        item_selector?: string;
        is_enabled?: boolean;
      }
    ) =>
      apiFetch<{ status: string; source_id: number }>(
        `/api/v1/collection/sources/${sourceId}/config`,
        {
          method: "PATCH",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        }
      ),
    updateSchedule: (
      sourceId: number,
      payload: { crawl_frequency: string; custom_interval_hours?: number | null; priority?: number }
    ) =>
      apiFetch<DataSourceSummaryOut>(`/api/v1/collection/sources/${sourceId}/schedule`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      }),
    listJobs: (status?: string) => {
      const suffix = status ? `?status=${encodeURIComponent(status)}` : "";
      return apiFetch<CrawlJobOut[]>(`/api/v1/collection/jobs${suffix}`);
    },
    cancelJob: (jobId: number) =>
      apiFetch<CrawlJobOut>(`/api/v1/collection/jobs/${jobId}/cancel`, { method: "POST" }),
    retryJob: (jobId: number) =>
      apiFetch<CrawlJobOut>(`/api/v1/collection/jobs/${jobId}/retry`, { method: "POST" }),
    runDueCrawls: () =>
      apiFetch<{ executed: number; jobs: CrawlJobOut[] }>("/api/v1/collection/scheduler/run-due", {
        method: "POST",
      }),
    listReviewQueue: (status = "PENDING") =>
      apiFetch<ReviewQueueItemOut[]>(
        `/api/v1/collection/review-queue?status=${encodeURIComponent(status)}`
      ),
    decideReview: (reviewUid: string, payload: { approve: boolean; resolution_note?: string }) =>
      apiFetch<{ review_uid: string; status: string }>(
        `/api/v1/collection/review-queue/${encodeURIComponent(reviewUid)}/decision`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        }
      ),
    listRecords: (sourceId?: number) => {
      const suffix = sourceId ? `?source_id=${sourceId}` : "";
      return apiFetch<CollectionRecordOut[]>(`/api/v1/collection/records${suffix}`);
    },
    listLogs: (level?: string) => {
      const suffix = level ? `?level=${encodeURIComponent(level)}` : "";
      return apiFetch<CrawlLogOut[]>(`/api/v1/collection/logs${suffix}`);
    },
  },
  assessments: {
    list: (params?: { target_role_id?: string; is_active?: boolean }) => {
      const q = new URLSearchParams();
      if (params?.target_role_id) q.set("target_role_id", params.target_role_id);
      if (params?.is_active !== undefined) q.set("is_active", String(params.is_active));
      const qs = q.toString() ? `?${q.toString()}` : "";
      return apiFetch<AssessmentOut[]>(`/api/v1/assessments${qs}`);
    },
    get: (idOrUid: string | number) =>
      apiFetch<AssessmentOut & { questions: AssessmentQuestionStudentOut[] }>(
        `/api/v1/assessments/${idOrUid}`
      ),
    create: (payload: Record<string, unknown>) =>
      apiFetch<AssessmentOut>("/api/v1/assessments", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      }),
    myAssignments: (status?: string) => {
      const qs = status ? `?status=${encodeURIComponent(status)}` : "";
      return apiFetch<AssessmentAssignmentOut[]>(`/api/v1/assessments/my-assignments${qs}`);
    },
    schedules: (assessmentId?: number) => {
      const qs = assessmentId ? `?assessment_id=${assessmentId}` : "";
      return apiFetch<AssessmentScheduleOut[]>(`/api/v1/assessments/schedules${qs}`);
    },
    createSchedule: (payload: Record<string, unknown>) =>
      apiFetch<AssessmentScheduleOut>("/api/v1/assessments/schedules", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      }),
    assign: (payload: Record<string, unknown>) =>
      apiFetch<AssessmentAssignmentOut[]>("/api/v1/assessments/assignments", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      }),
    startAttempt: (assessmentId: number, assignmentId?: number) => {
      const qs = assignmentId ? `?assignment_id=${assignmentId}` : "";
      return apiFetch<AssessmentAttemptOut>(`/api/v1/assessments/${assessmentId}/start${qs}`, {
        method: "POST",
      });
    },
    getAttempt: (attemptUid: string) =>
      apiFetch<AssessmentAttemptDetailOut>(`/api/v1/assessments/attempts/${attemptUid}`),
    getAttemptSnapshot: (attemptUid: string) =>
      apiFetch<AssessmentSnapshotOut>(`/api/v1/assessments/attempts/${encodeURIComponent(attemptUid)}/snapshot`),
    submitAttempt: (
      attemptUid: string,
      answers: Array<{ question_id: number; answer: string | number | string[] | boolean }>
    ) =>
      apiFetch<AssessmentAttemptOut>(`/api/v1/assessments/attempts/${attemptUid}/submit`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ answers }),
      }),
    pendingEvaluations: () =>
      apiFetch<AssessmentAttemptOut[]>("/api/v1/assessments/evaluations/pending"),
    evaluateAttempt: (
      attemptUid: string,
      payload: {
        question_scores: Record<string, number>;
        feedback?: string;
        mark_verified?: boolean;
      }
    ) =>
      apiFetch<AssessmentAttemptOut>(`/api/v1/assessments/attempts/${attemptUid}/evaluate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      }),
    auditLogs: (assessmentId?: number) => {
      const qs = assessmentId ? `?assessment_id=${assessmentId}` : "";
      return apiFetch<AssessmentAuditLogOut[]>(`/api/v1/assessments/audit-logs${qs}`);
    },
  },
  requestClaimReview: (uid: string) => apiFetch(`/api/v1/validation/claims/${encodeURIComponent(uid)}/request-review`, {method: "POST"}),
  claimReviewQueue: () => apiFetch<Array<{claim_uid: string; employee_id: string; skill_id: string; claimed_level: number; evidence: string | null}>>("/api/v1/validation/review-requests"),
  validateClaim: (uid: string, level: number, evidence: string) => apiFetch(`/api/v1/validation/claims/${encodeURIComponent(uid)}/validate`, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({assessed_level: level, evidence})}),
  evidenceRoles: () => apiFetch<Array<{id: string; name: string; seniority: string}>>("/api/v1/validation/roles"),
  previewCv: (file: File, consent: boolean) => {
    const body = new FormData(); body.append("file", file); body.append("consent", String(consent));
    return apiFetch<{filename: string; text: string; claims: Array<{skill_id: string; skill_name: string; claimed_level: number}>}>("/api/v1/validation/cv/preview", {method: "POST", body});
  },
  skills: {
    list: () => apiFetch<Array<{ id: string; name: string }>>("/api/v1/validation/skills"),
    getCompetencies: (skillId: string) =>
      apiFetch<SkillCompetencyOut[]>(`/api/v1/skills/${encodeURIComponent(skillId)}/competencies`),
    getLevelCompetency: (skillId: string, level: number) =>
      apiFetch<SkillCompetencyOut>(
        `/api/v1/skills/${encodeURIComponent(skillId)}/competencies/${level}`
      ),
  },
  roles: {
    compareSpecializations: (roleA: string, roleB: string) =>
      apiFetch<{
        role_a: Record<string, unknown>;
        role_b: Record<string, unknown>;
        shared_foundation_skills: string[];
        is_unmixed: boolean;
      }>("/api/v1/roles/compare-specializations", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ role_a: roleA, role_b: roleB }),
      }),
  },
  validation: {
    submitEvidence: (payload: EvidenceSubmissionCreate, employeeId?: string) => {
      const qs = employeeId ? `?employee_id=${encodeURIComponent(employeeId)}` : "";
      return apiFetch<Record<string, unknown>>(`/api/v1/validation/evidence${qs}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
    },
    getSubmission: (submissionUid: string) =>
      apiFetch<EvidenceSubmissionOut>(`/api/v1/validation/evidence/${submissionUid}`),
    getClaims: (employeeId: string) =>
      apiFetch<SkillClaimOut[]>(`/api/v1/validation/employees/${employeeId}/claims`),
    verifyEmployment: (recordId: number, payload: EmploymentRecordVerifyRequest) =>
      apiFetch<Record<string, unknown>>(`/api/v1/validation/employment/${recordId}/verify`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      }),
    generateDiagnostic: (payload: DiagnosticCreateRequest, employeeId?: string) => {
      const qs = employeeId ? `?employee_id=${encodeURIComponent(employeeId)}` : "";
      return apiFetch<Record<string, unknown>>(`/api/v1/validation/diagnostics/generate${qs}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
    },
    getDiagnostic: (diagnosticUid: string) =>
      apiFetch<DiagnosticAssessmentOut>(`/api/v1/validation/diagnostics/${diagnosticUid}`),
    evaluateDiagnostic: (diagnosticUid: string, payload: DiagnosticEvaluateRequest) =>
      apiFetch<Record<string, unknown>>(`/api/v1/validation/diagnostics/${diagnosticUid}/evaluate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      }),
    getExperienceGaps: (employeeId: string, roleId: string) =>
      apiFetch<ExperienceAwareGapsOut>(`/api/v1/validation/gaps/${employeeId}/${roleId}`),
    generateRoadmap: (targetRoleId: string, employeeId?: string, dailyCommitmentMinutes: number = 30) => {
      const params = new URLSearchParams({ target_role_id: targetRoleId, daily_commitment_minutes: String(dailyCommitmentMinutes) });
      if (employeeId) params.append("employee_id", employeeId);
      return apiFetch<Record<string, unknown>>(`/api/v1/validation/roadmaps/generate?${params.toString()}`, {
        method: "POST",
      });
    },
  },
  taxonomy: {
    getDynamicSpecializations: (params?: { q?: string; industry?: string; domain?: string; limit?: number }, signal?: AbortSignal) => {
      const qs = new URLSearchParams();
      if (params?.q) qs.set("q", params.q);
      if (params?.industry) qs.set("industry", params.industry);
      if (params?.domain) qs.set("domain", params.domain);
      if (params?.limit) qs.set("limit", String(params.limit));
      const queryStr = qs.toString() ? `?${qs.toString()}` : "";
      return apiFetch<{
        total: number;
        specializations: Array<{
          id: string;
          name: string;
          role_name: string;
          canonical_role_id?: string;
          domain: string;
          industry: string;
          badge?: string;
          description?: string;
          key_technologies: string[];
          source: string;
        }>;
      }>(`/api/v1/taxonomy/specializations/dynamic${queryStr}`, { signal });
    },
    submitRoleRequest: (payload: {
      requested_role_title: string;
      target_industry?: string;
      target_domain?: string;
      requested_seniority?: string;
      rationale?: string;
    }) =>
      apiFetch<{
        status: string;
        request_id: number;
        message: string;
      }>("/api/v1/taxonomy/role-requests", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      }),
    listRoleRequests: (statusFilter?: string) => {
      const qs = statusFilter ? `?status=${encodeURIComponent(statusFilter)}` : "";
      return apiFetch<{
        requests: Array<{
          id: number;
          requested_role_title: string;
          target_industry?: string;
          target_domain?: string;
          requested_seniority?: string;
          rationale?: string;
          status: string;
          reviewer_notes?: string;
          created_at: string;
        }>;
      }>(`/api/v1/taxonomy/role-requests${qs}`);
    },
    reviewRoleRequest: (
      requestId: number,
      payload: { action: "approve" | "reject"; reviewer_notes?: string; canonical_role_id?: string }
    ) =>
      apiFetch<{
        status: string;
        request_id: number;
        new_status: string;
      }>(`/api/v1/taxonomy/role-requests/${requestId}/review`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      }),
    getProficiencyLevels: () =>
      apiFetch<{
        levels: Array<{
          level: number;
          name: string;
          description: string;
          autonomy_scope: string;
          expected_behaviors: string[];
          verification_criteria: string[];
          typical_experience_range: string;
        }>;
      }>("/api/v1/taxonomy/proficiency-levels"),
    updateProficiencyLevel: (
      level: number,
      payload: {
        name?: string;
        description?: string;
        autonomy_scope?: string;
        expected_behaviors?: string[];
        verification_criteria?: string[];
        typical_experience_range?: string;
      }
    ) =>
      apiFetch<{
        status: string;
        level: number;
        name: string;
      }>(`/api/v1/taxonomy/proficiency-levels/${level}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      }),
  },
  validateQuality: (payload: { entity_type: string; payload: Record<string, unknown> }) =>
    apiFetch<QualityValidationResult>("/api/v1/quality/validate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),
  getNotifications: (unreadOnly?: boolean) =>
    apiFetch<{ notifications: UserNotificationOut[]; unread_count: number }>(
      `/api/v1/notifications${unreadOnly ? "?unread_only=true" : ""}`
    ),
  markNotificationRead: (notificationId: number) =>
    apiFetch<{ id: number; is_read: boolean }>(
      `/api/v1/notifications/${notificationId}/read`,
      { method: "PATCH" }
    ),
  markAllNotificationsRead: () =>
    apiFetch<{ marked_read_count: number }>(
      "/api/v1/notifications/mark-all-read",
      { method: "POST" }
    ),
  explainRecommendation: (roleName: string, skillName: string, level?: number) =>
    apiFetch<ExplainableRecommendationOut>(
      `/api/v1/frameworks/explain?role_name=${encodeURIComponent(roleName)}&skill_name=${encodeURIComponent(skillName)}&level=${level || 3}`
    ),
  triggerBulkImportJob: (skills: Array<Record<string, unknown>>) =>
    apiFetch<{ job_id: string; status: string; message: string }>(
      "/api/v1/jobs/skills/bulk-import",
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ skills }),
      }
    ),
  getJobStatus: (jobId: string) =>
    apiFetch<BackgroundJobOut>(`/api/v1/jobs/${encodeURIComponent(jobId)}`),
  universal: {
    disentangle: (payload: { raw_title: string; context_industry?: string; context_department?: string }) =>
      apiFetch<Record<string, unknown>>("/api/v1/universal/title/disentangle", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      }),
    getSectors: () => apiFetch<{ total_sectors: number; sectors: Array<Record<string, unknown>> }>("/api/v1/universal/sectors"),
    getOccupations: (params?: { sector_code?: string; industry_code?: string; q?: string; limit?: number }) => {
      const qry = new URLSearchParams();
      if (params?.sector_code) qry.set("sector_code", params.sector_code);
      if (params?.industry_code) qry.set("industry_code", params.industry_code);
      if (params?.q) qry.set("q", params.q);
      if (params?.limit) qry.set("limit", String(params.limit));
      return apiFetch<{ total: number; occupations: Array<Record<string, unknown>> }>(`/api/v1/universal/occupations?${qry.toString()}`);
    },
    getProgression: (occupationId: string) =>
      apiFetch<Record<string, unknown>>(`/api/v1/universal/progression/${encodeURIComponent(occupationId)}`),
    listReviewQueue: (status?: string) =>
      apiFetch<{ total: number; items: Array<Record<string, unknown>> }>(`/api/v1/universal/review-queue${status ? `?status_filter=${encodeURIComponent(status)}` : ""}`),
    submitReviewQueue: (payload: { submitted_title: string; tenant_id?: string; context?: Record<string, unknown> }) =>
      apiFetch<Record<string, unknown>>("/api/v1/universal/review-queue", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      }),
    actionReviewQueue: (queueId: string, payload: { action: "approve" | "reject" | "map"; canonical_occupation_id?: string; notes?: string }) =>
      apiFetch<Record<string, unknown>>(`/api/v1/universal/review-queue/${encodeURIComponent(queueId)}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      }),
  },
  managers: {
    getTeamTasks: (statusFilter?: string, employeeId?: string) => {
      const q = new URLSearchParams();
      if (statusFilter) q.set("status_filter", statusFilter);
      if (employeeId) q.set("employee_id", employeeId);
      return apiFetch<any>(`/api/v1/managers/team/tasks?${q.toString()}`);
    },
    assignTask: (payload: {
      employee_id: string;
      skill_id: string;
      title: string;
      description?: string;
      task_type?: string;
      priority?: string;
      due_date: string;
      estimated_minutes?: number;
    }) =>
      apiFetch<any>("/api/v1/managers/team/tasks", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      }),
    updateTask: (taskId: number, payload: {
      due_date?: string;
      reason_for_extension?: string;
      priority?: string;
      review_status?: "approved" | "needs_revision" | "rejected";
      manager_feedback?: string;
    }) =>
      apiFetch<any>(`/api/v1/managers/team/tasks/${taskId}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      }),
    getProficiencyQueue: (statusFilter?: string) =>
      apiFetch<any>(`/api/v1/managers/proficiency-requests${statusFilter ? `?status_filter=${encodeURIComponent(statusFilter)}` : ""}`),
    approveProficiency: (requestUid: string, feedback: string) =>
      apiFetch<any>(`/api/v1/managers/proficiency-requests/${encodeURIComponent(requestUid)}/approve`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ feedback }),
      }),
    rejectProficiency: (requestUid: string, feedback: string) =>
      apiFetch<any>(`/api/v1/managers/proficiency-requests/${encodeURIComponent(requestUid)}/reject`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ feedback }),
      }),
    requestEvidence: (requestUid: string, feedback: string) =>
      apiFetch<any>(`/api/v1/managers/proficiency-requests/${encodeURIComponent(requestUid)}/request-evidence`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ feedback }),
      }),
    getFrameworkImpact: () => apiFetch<any>("/api/v1/framework/managers/team/framework-impact"),
  },
  frameworksGovernance: {
    getVersions: (roleId?: string) =>
      apiFetch<any>(`/api/v1/framework/versions${roleId ? `?role_id=${encodeURIComponent(roleId)}` : ""}`),
    getChanges: () => apiFetch<any>("/api/v1/framework/changes"),
    publishVersion: (pixelId: string) =>
      apiFetch<any>(`/api/v1/framework/versions/${encodeURIComponent(pixelId)}/publish`, { method: "POST" }),
    getImpact: (pixelId: string) =>
      apiFetch<any>(`/api/v1/framework/changes/${encodeURIComponent(pixelId)}/impact`),
  },
  internalJobs: {
    list: (params?: { status_filter?: string; department?: string; q?: string }) => {
      const qs = new URLSearchParams();
      if (params?.status_filter) qs.set("status_filter", params.status_filter);
      if (params?.department) qs.set("department", params.department);
      if (params?.q) qs.set("q", params.q);
      const suffix = qs.toString() ? `?${qs.toString()}` : "";
      return apiFetch<{ postings: any[]; total: number }>(`/api/v1/internal-jobs${suffix}`);
    },
    matchEmployee: (employeeId: string) =>
      apiFetch<EmployeeVacancyMatchOut>(
        `/api/v1/internal-jobs/match/employee/${encodeURIComponent(employeeId)}`
      ),
    explore: (postingId: number, employeeId?: string) =>
      apiFetch<VacancyExploreOut>(
        `/api/v1/internal-jobs/${postingId}/explore${
          employeeId ? `?employee_id=${encodeURIComponent(employeeId)}` : ""
        }`
      ),
    uploadExcel: (file: File, preview: boolean) => {
      const form = new FormData();
      form.append("file", file);
      form.append("preview", preview ? "true" : "false");
      return apiFetch<any>("/api/v1/internal-jobs/upload-excel", {
        method: "POST",
        body: form,
      });
    },
    syncRecruitment: (payload: { system_name: string; api_endpoint?: string; api_key?: string }) =>
      apiFetch<any>("/api/v1/internal-jobs/sync-recruitment", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      }),
    apply: (postingId: number, payload?: { notes?: string }) =>
      apiFetch<any>(`/api/v1/internal-jobs/${postingId}/apply`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload || {}),
      }),
    myApplications: () =>
      apiFetch<{ applications: any[] }>("/api/v1/internal-jobs/my-applications"),
    postingApplications: (postingId: number) =>
      apiFetch<{ applications: InternalJobApplicationReview[] }>(`/api/v1/internal-jobs/${postingId}/applications`),
    decideApplication: (applicationId: number, decision: string, notes: string) =>
      apiFetch<{ status: string; transfer_decision_id: string | null }>(
        `/api/v1/internal-jobs/applications/${applicationId}/decision`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ decision, hr_notes: notes || null }),
        },
      ),
  },

  pixelCourses: {
    getStatus: () => apiFetch<PixelCoursesStatusOut>("/api/v1/pixel-courses/status"),
    getReels: (category?: string, limit: number = 30) => {
      const params = new URLSearchParams();
      if (category && category !== "all") params.set("category", category);
      params.set("limit", limit.toString());
      return apiFetch<PixelEducationalReelOut[]>(`/api/v1/pixel-courses/reels?${params.toString()}`);
    },
    getCoursesBySkill: (skillId: string) =>
      apiFetch<PixelCourseMappingOut[]>(`/api/v1/pixel-courses/courses/by-skill/${encodeURIComponent(skillId)}`),
    syncSkills: () =>
      apiFetch<PixelCoursesSyncHistoryOut>("/api/v1/pixel-courses/skills/sync", {
        method: "POST",
      }),
    syncReels: (categories?: string[]) => {
      const params = new URLSearchParams();
      if (categories && categories.length > 0) {
        categories.forEach((c) => params.append("categories", c));
      }
      const qs = params.toString() ? `?${params.toString()}` : "";
      return apiFetch<PixelCoursesSyncHistoryOut>(`/api/v1/pixel-courses/reels/sync${qs}`, {
        method: "POST",
      });
    },
    importReels: (reels: Array<{ reel_id: string; [key: string]: unknown }>) =>
      apiFetch<PixelCoursesSyncHistoryOut>("/api/v1/pixel-courses/reels/import", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ reels }),
      }),
    getSyncHistory: (limit: number = 50) =>
      apiFetch<PixelCoursesSyncHistoryOut[]>(`/api/v1/pixel-courses/sync-history?limit=${limit}`),
  },
};

export interface PixelEducationalReelOut {
  id: number;
  reel_id: string;
  reel_url: string;
  category: string;
  description?: string | null;
  view_count?: number | null;
  base_language?: string | null;
}

export interface PixelCourseMappingOut {
  id: number;
  skill_id: string;
  skill_name: string;
  external_course_id: string;
  course_title: string;
  course_url: string;
  course_source: string;
  course_description?: string | null;
  difficulty_level?: string | null;
  average_rating?: number | null;
  duration_minutes?: number | null;
  view_count?: number | null;
}

export interface PixelCoursesSyncHistoryOut {
  id: number;
  company_id?: string | null;
  triggered_by_user_id?: number | null;
  sync_type: string;
  total_records: number;
  created_count: number;
  skipped_count: number;
  failed_count: number;
  status: string;
  error_details?: string | null;
  started_at: string;
  completed_at?: string | null;
}

export interface PixelCoursesStatusOut {
  is_configured: boolean;
  base_url: string;
  client_id_masked: string;
  origin: string;
  total_cached_courses: number;
  total_cached_reels: number;
  last_sync_at?: string | null;
  last_sync_status?: string | null;
  supported_reel_categories: string[];
}

export interface InternalJobApplicationReview {
  id: number;
  employee_name: string;
  status: string;
  notes: string | null;
  hr_notes: string | null;
  match_readiness_percent: number | null;
  transfer_decision_id: string | null;
  transfer_status: string | null;
}

export interface ValidatedEmployeeSkillOut {
  skill_id: string;
  skill_name: string;
  category: string;
  assessed_level: number;
  proficiency_name: string;
  provenance: string;
  assessed_on: string | null;
}

export interface VacancySkillBreakdownItem {
  skill_id: string;
  skill_name: string;
  category?: string;
  required_level: number;
  required_proficiency_name?: string;
  employee_level: number | null;
  employee_proficiency_name?: string | null;
  provenance?: string | null;
  assessment_tier?: string;
  gap: number;
  requirement_type: string;
  status: string;
}

export interface MatchedVacancyItem {
  posting_id: number;
  posting_uid: string;
  title: string;
  department: string;
  headcount: number;
  location: string;
  employment_type: string;
  experience_required: string | null;
  role_id: string | null;
  matching_percentage: number;
  required_skills_count: number;
  matched_skills_count: number;
  proficiency_gaps_count: number;
  missing_skills_count: number;
  unassessed_skills_count: number;
  required_skills: VacancySkillBreakdownItem[];
  matched_skills: VacancySkillBreakdownItem[];
  proficiency_gaps: VacancySkillBreakdownItem[];
  missing_skills: VacancySkillBreakdownItem[];
  unassessed_skills: VacancySkillBreakdownItem[];
  has_applied: boolean;
  application_status: string | null;
  is_competency_suitable: boolean;
  employee_availability: string;
  match_status_label: string;
}

export interface EmployeeVacancyMatchOut {
  employee: {
    id: string;
    full_name: string;
    email: string;
    current_role_id: string | null;
    current_role_title: string;
    department_id: string | null;
    department_name: string;
    availability_status: string;
    validated_skills_count: number;
    validated_skills: ValidatedEmployeeSkillOut[];
  };
  total_active_vacancies: number;
  suitable_vacancies_count: number;
  vacancies: MatchedVacancyItem[];
}

export interface VacancyExploreOut {
  posting: {
    id: number;
    posting_uid: string;
    title: string;
    department: string;
    location: string;
    employment_type: string;
    experience_required: string | null;
    headcount: number;
    description: string | null;
    responsibilities: string | null;
    hiring_justification: string | null;
    source_type: string;
    status: string;
    approval_status: string;
    created_at: string | null;
  };
  employee: {
    id: string;
    full_name: string;
    current_role_id: string | null;
    current_role_title: string;
    department_id: string | null;
    department_name: string;
    availability_status: string;
  } | null;
  role_framework: {
    role_id: string | null;
    role_title: string;
    skills: Array<{
      skill_id: string;
      skill_name: string;
      category: string;
      required_level: number;
      required_proficiency_name?: string;
      requirement_type: string;
      importance: string;
    }>;
  };
  employee_match: {
    matching_percentage: number;
    required_skills_count: number;
    matched_skills_count: number;
    skill_gaps_count: number;
    missing_skills_count: number;
    unassessed_skills_count: number;
    skill_comparison: VacancySkillBreakdownItem[];
    matched_skills: VacancySkillBreakdownItem[];
    skill_gaps: VacancySkillBreakdownItem[];
    missing_skills: VacancySkillBreakdownItem[];
    unassessed_skills: VacancySkillBreakdownItem[];
  } | null;
  is_applied: boolean;
  application_status: string | null;
}
