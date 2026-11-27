# Test-by-test results — 19 November 2026

Implementation is verified by the automated suites below. Live Gemini inference remains blocked by insufficient OpenRouter credits; this is not a completed online-provider verification.

## Backend regression

Source: [backend-regression.xml](backend-regression.xml), [console output](backend-regression.txt). 366 PASS, 2 NOT VERIFIED, 0 FAIL. One pytest plugin rewrite warning; no test failures. Every test ran against a newly created isolated test database or its own SQLite fixture. Ordinary generation uses explicit offline defaults; online transports are mocked and tested separately from live checks.

| Result | Test | Evidence |
|---|---|---|
| PASS | tests.test_adaptive_proficiency_mapping::test_adaptive_progression_l1_to_l3 | Full isolated PostgreSQL regression run |
| PASS | tests.test_adaptive_proficiency_mapping::test_adaptive_progression_l2_to_l4 | Full isolated PostgreSQL regression run |
| PASS | tests.test_adaptive_proficiency_mapping::test_adaptive_skipping_l3_to_l3 | Full isolated PostgreSQL regression run |
| PASS | tests.test_adaptive_proficiency_mapping::test_adaptive_exceeded_l4_to_l2 | Full isolated PostgreSQL regression run |
| PASS | tests.test_adaptive_proficiency_mapping::test_missing_assessment_never_assumes_l0 | Full isolated PostgreSQL regression run |
| PASS | tests.test_adaptive_proficiency_mapping::test_self_assessment_without_verification_pending | Full isolated PostgreSQL regression run |
| PASS | tests.test_adaptive_proficiency_mapping::test_different_proficiency_requirements_across_roles | Full isolated PostgreSQL regression run |
| PASS | tests.test_adaptive_proficiency_mapping::test_python_backend_vs_python_aiml_specialization | Full isolated PostgreSQL regression run |
| PASS | tests.test_adaptive_proficiency_mapping::test_roadmap_regeneration_preserves_completed_progress | Full isolated PostgreSQL regression run |
| PASS | tests.test_adaptive_proficiency_mapping::test_org_isolation_and_rbac_adaptive_gaps | Full isolated PostgreSQL regression run |
| PASS | tests.test_ai_provider_config::test_ai_configuration_resolution_and_precedence | Full isolated PostgreSQL regression run |
| PASS | tests.test_ai_provider_config::test_precedence_provider_and_models | Full isolated PostgreSQL regression run |
| PASS | tests.test_ai_provider_config::test_empty_env_var_does_not_override_unexpectedly | Full isolated PostgreSQL regression run |
| PASS | tests.test_ai_provider_config::test_safe_diagnostic_endpoints | Full isolated PostgreSQL regression run |
| PASS | tests.test_ai_provider_config::test_openrouter_provider_instantiation | Full isolated PostgreSQL regression run |
| NOT VERIFIED | tests.test_ai_provider_config::test_actual_provider_auth_and_minimal_response | Live AI checks run explicitly; see live verification report |
| PASS | tests.test_assessments_and_ai::test_record_assessments_and_provenance | Full isolated PostgreSQL regression run |
| PASS | tests.test_assessments_and_ai::test_career_readiness_calculation | Full isolated PostgreSQL regression run |
| PASS | tests.test_assessments_and_ai::test_ai_provider_abstraction_and_graceful_fallback | Full isolated PostgreSQL regression run |
| PASS | tests.test_assessments_and_ai::test_career_readiness_api_endpoint | Full isolated PostgreSQL regression run |
| PASS | tests.test_auth_signup::test_signup_login_me_and_logout | Full isolated PostgreSQL regression run |
| PASS | tests.test_auth_signup::test_forgot_and_reset_password_flow | Full isolated PostgreSQL regression run |
| PASS | tests.test_auth_signup::test_enumeration_protection | Full isolated PostgreSQL regression run |
| PASS | tests.test_auth_signup::test_invalid_token_rejected | Full isolated PostgreSQL regression run |
| PASS | tests.test_auth_signup::test_expired_token_rejected | Full isolated PostgreSQL regression run |
| PASS | tests.test_auth_signup::test_duplicate_reset_request_invalidates_prior_tokens | Full isolated PostgreSQL regression run |
| PASS | tests.test_auth_signup::test_smtp_config_missing_logs_actionable_error | Full isolated PostgreSQL regression run |
| PASS | tests.test_career_mobility_hub::test_path_comparison_worked_examples_and_difficulty_thresholds | Full isolated PostgreSQL regression run |
| PASS | tests.test_career_mobility_hub::test_employee_readiness_worked_examples_and_bands | Full isolated PostgreSQL regression run |
| PASS | tests.test_career_mobility_hub::test_cm01_to_cm04_career_paths_lifecycle_governance | Full isolated PostgreSQL regression run |
| PASS | tests.test_career_mobility_hub::test_cm08_to_cm11_employee_aspirations_and_privacy_isolation | Full isolated PostgreSQL regression run |
| PASS | tests.test_career_mobility_hub::test_cm15_gap_list_to_development_planning | Full isolated PostgreSQL regression run |
| PASS | tests.test_career_mobility_hub::test_cm16_career_move_decisions_and_human_approval_governance | Full isolated PostgreSQL regression run |
| PASS | tests.test_claim_review_workflow::test_claim_request_requires_independent_authorised_validation | Full isolated PostgreSQL regression run |
| PASS | tests.test_collection_engine::test_registry_seeds_520_plus_sources_and_blocks_duplicate_domains | Full isolated PostgreSQL regression run |
| PASS | tests.test_collection_engine::test_permission_classification_and_compliance_enforcement | Full isolated PostgreSQL regression run |
| PASS | tests.test_collection_engine::test_end_to_end_live_http_crawl_quality_score_and_self_healing | Full isolated PostgreSQL regression run |
| PASS | tests.test_collection_engine::test_source_status_scenarios_and_admin_review_workflow | Full isolated PostgreSQL regression run |
| PASS | tests.test_data_quality_engine::test_quality_validate_valid_skill | Full isolated PostgreSQL regression run |
| PASS | tests.test_data_quality_engine::test_quality_validate_untrimmed_whitespace_blocker | Full isolated PostgreSQL regression run |
| PASS | tests.test_data_quality_engine::test_quality_validate_circular_prerequisites | Full isolated PostgreSQL regression run |
| PASS | tests.test_data_quality_engine::test_quality_validate_orphan_mapping | Full isolated PostgreSQL regression run |
| PASS | tests.test_email_and_password_reset::test_positive_registered_user_password_reset | Full isolated PostgreSQL regression run |
| PASS | tests.test_email_and_password_reset::test_negative_unknown_email_address | Full isolated PostgreSQL regression run |
| PASS | tests.test_email_and_password_reset::test_negative_invalid_email | Full isolated PostgreSQL regression run |
| PASS | tests.test_email_and_password_reset::test_negative_missing_smtp_configuration | Full isolated PostgreSQL regression run |
| PASS | tests.test_email_and_password_reset::test_negative_smtp_authentication_failure | Full isolated PostgreSQL regression run |
| PASS | tests.test_email_and_password_reset::test_negative_provider_timeout_and_retries | Full isolated PostgreSQL regression run |
| PASS | tests.test_email_and_password_reset::test_negative_expired_token | Full isolated PostgreSQL regression run |
| PASS | tests.test_email_and_password_reset::test_negative_modified_token | Full isolated PostgreSQL regression run |
| PASS | tests.test_email_and_password_reset::test_negative_duplicate_request_invalidates_prior_token | Full isolated PostgreSQL regression run |
| PASS | tests.test_email_and_password_reset::test_negative_rate_limit_exceeded | Full isolated PostgreSQL regression run |
| PASS | tests.test_email_and_password_reset::test_negative_password_policy_validation | Full isolated PostgreSQL regression run |
| PASS | tests.test_email_and_password_reset::test_session_invalidation_after_password_reset | Full isolated PostgreSQL regression run |
| PASS | tests.test_email_and_password_reset::test_email_verification_and_resend_workflow | Full isolated PostgreSQL regression run |
| PASS | tests.test_email_and_password_reset::test_email_address_change_workflow | Full isolated PostgreSQL regression run |
| PASS | tests.test_email_and_password_reset::test_admin_email_monitoring_and_health | Full isolated PostgreSQL regression run |
| PASS | tests.test_employee_development_workflow::test_persona_logins_and_permissions | Full isolated PostgreSQL regression run |
| PASS | tests.test_employee_development_workflow::test_secure_admin_employee_preview_access_control | Full isolated PostgreSQL regression run |
| PASS | tests.test_employee_development_workflow::test_curated_l1_l5_competencies_complete | Full isolated PostgreSQL regression run |
| PASS | tests.test_employee_development_workflow::test_role_skill_mapping_required_levels | Full isolated PostgreSQL regression run |
| PASS | tests.test_employee_development_workflow::test_career_readiness_includes_exceeds_requirement | Full isolated PostgreSQL regression run |
| PASS | tests.test_employee_development_workflow::test_completed_learning_tasks_never_increase_validated_proficiency | Full isolated PostgreSQL regression run |
| PASS | tests.test_employee_development_workflow::test_data_preservation_and_pixel_ids | Full isolated PostgreSQL regression run |
| PASS | tests.test_enterprise_concurrency::test_role_rename_occ_success_and_conflict | Full isolated PostgreSQL regression run |
| PASS | tests.test_enterprise_concurrency::test_mapping_direct_update_occ | Full isolated PostgreSQL regression run |
| PASS | tests.test_enterprise_concurrency::test_skill_library_edit_occ | Full isolated PostgreSQL regression run |
| PASS | tests.test_enterprise_idempotency::test_idempotent_post_replays_cached_response | Full isolated PostgreSQL regression run |
| PASS | tests.test_enterprise_idempotency::test_idempotent_mismatched_payload_fails | Full isolated PostgreSQL regression run |
| PASS | tests.test_enterprise_performance::test_tc32_tenant_scoped_index_performance | Full isolated PostgreSQL regression run |
| PASS | tests.test_enterprise_resilience::test_tc30_structured_rfc7807_errors_and_tracing | Full isolated PostgreSQL regression run |
| PASS | tests.test_enterprise_resilience::test_tc31_ai_provider_resilience_circuit_breaker_and_fallback | Full isolated PostgreSQL regression run |
| PASS | tests.test_enterprise_security_rbac::test_tc34_multitenant_rbac_boundary_and_security | Full isolated PostgreSQL regression run |
| PASS | tests.test_enterprise_transactions::test_tc21_atomic_multi_record_import_rollback | Full isolated PostgreSQL regression run |
| PASS | tests.test_framework_diff_lifecycle::test_tc23_framework_published_vs_draft_diff | Full isolated PostgreSQL regression run |
| PASS | tests.test_framework_diff_lifecycle::test_tc24_cascading_recalculation_on_publication | Full isolated PostgreSQL regression run |
| PASS | tests.test_framework_diff_lifecycle::test_tc25_historical_assessment_snapshot_freeze | Full isolated PostgreSQL regression run |
| PASS | tests.test_framework_generator::test_unlisted_framework_api_returns_draft_or_provider_unavailable | Full isolated PostgreSQL regression run |
| PASS | tests.test_framework_generator::test_skill_synonym_normalization_and_deduplication | Full isolated PostgreSQL regression run |
| PASS | tests.test_framework_generator::test_kb_retrieval_no_company_required_and_insufficient_data_without_market_dataset | Full isolated PostgreSQL regression run |
| PASS | tests.test_framework_generator::test_ambiguity_clarification_flow | Full isolated PostgreSQL regression run |
| PASS | tests.test_framework_generator::test_llm_fallback_for_non_spreadsheet_roles_and_csv_export | Full isolated PostgreSQL regression run |
| PASS | tests.test_framework_generator::test_market_posting_trend_ratio_and_period_over_period_classification | Full isolated PostgreSQL regression run |
| PASS | tests.test_framework_generator::test_fresher_two_layer_framework_and_experienced_seniority | Full isolated PostgreSQL regression run |
| PASS | tests.test_framework_generator::test_role_validation_blocks_generic_and_cross_domain_noise | Full isolated PostgreSQL regression run |
| PASS | tests.test_framework_generator::test_demo_jds_are_excluded_from_five_role_generation_and_persistence | Full isolated PostgreSQL regression run |
| PASS | tests.test_framework_generator::test_skill_trend_formula_dedup_explicit_jd_no_ai | Full isolated PostgreSQL regression run |
| PASS | tests.test_framework_generator::test_super_admin_only_rbac_for_sources_validation_and_csv | Full isolated PostgreSQL regression run |
| PASS | tests.test_framework_generator::test_csv_file_upload_validation_summary_and_dataset_deletion | Full isolated PostgreSQL regression run |
| PASS | tests.test_framework_generator::test_fresher_preserves_official_role_requirements_without_lsrw_injection | Full isolated PostgreSQL regression run |
| PASS | tests.test_framework_generator::test_taxonomy_18_domains_multi_stack_and_super_admin_extensibility | Full isolated PostgreSQL regression run |
| PASS | tests.test_framework_generator::test_data_management_permissions_templates_excel_preview_confirm_and_rollback | Full isolated PostgreSQL regression run |
| PASS | tests.test_framework_generator::test_p0_2_chro_ca_ee_generation_coverage | Full isolated PostgreSQL regression run |
| PASS | tests.test_health::test_health_endpoints_ok | Full isolated PostgreSQL regression run |
| PASS | tests.test_health::test_health_endpoint_degraded_returns_503 | Full isolated PostgreSQL regression run |
| PASS | tests.test_health::test_stub_llm_provider_interface | Full isolated PostgreSQL regression run |
| PASS | tests.test_importer::test_excel_to_date_conversions | Full isolated PostgreSQL regression run |
| PASS | tests.test_importer::test_compute_pixel_id_and_derive_skill_status | Full isolated PostgreSQL regression run |
| PASS | tests.test_importer::test_import_real_workbook_reconciliation_and_idempotency | Full isolated PostgreSQL regression run |
| PASS | tests.test_importer::test_import_missing_workbook_raises | Full isolated PostgreSQL regression run |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_all_14_specialization_records_persisted | Full isolated PostgreSQL regression run |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_dynamic_specializations_api_endpoint | Full isolated PostgreSQL regression run |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_food_officer_ambiguity_produces_all_5_choices | Full isolated PostgreSQL regression run |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_search_roles_expanded_food_officer | Full isolated PostgreSQL regression run |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_direct_and_abbreviation_resolution[Food Safety Officer-CAN-FOOD-FSO-Food Safety Officer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_direct_and_abbreviation_resolution[FSO-CAN-FOOD-FSO-Food Safety Officer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_direct_and_abbreviation_resolution[Food Quality Control Officer-CAN-FOOD-FQCO-Food Quality Control Officer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_direct_and_abbreviation_resolution[FQCO-CAN-FOOD-FQCO-Food Quality Control Officer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_direct_and_abbreviation_resolution[Food Production Officer-CAN-FOOD-FPO-Food Production Officer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_direct_and_abbreviation_resolution[FPO-CAN-FOOD-FPO-Food Production Officer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_direct_and_abbreviation_resolution[Food Technology Officer-CAN-FOOD-FTO-Food Technology Officer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_direct_and_abbreviation_resolution[FTO-CAN-FOOD-FTO-Food Technology Officer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_direct_and_abbreviation_resolution[Food Procurement Officer-CAN-FOOD-FPRO-Food Procurement Officer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_direct_and_abbreviation_resolution[FPRO-CAN-FOOD-FPRO-Food Procurement Officer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_seniority_prefix_resolution_on_food_officer | Full isolated PostgreSQL regression run |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_food_officer_skills_are_unmixed_and_role_specific | Full isolated PostgreSQL regression run |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_industry_competency_variations_persisted | Full isolated PostgreSQL regression run |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_unknown_role_returns_clarification_with_dynamic_contexts | Full isolated PostgreSQL regression run |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_role_request_submission_and_governance_review | Full isolated PostgreSQL regression run |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_unauthorized_taxonomy_crud_rejected | Full isolated PostgreSQL regression run |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_authorized_proficiency_level_crud_and_audit | Full isolated PostgreSQL regression run |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_duplicate_canonical_role_creation_rejected | Full isolated PostgreSQL regression run |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_existing_validated_roles_preserved[CFO-Chief Financial Officer-banking] | Full isolated PostgreSQL regression run |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_existing_validated_roles_preserved[SDE-Software Development Engineer-technology] | Full isolated PostgreSQL regression run |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_existing_validated_roles_preserved[Chief Technology Officer-Chief Technology Officer-technology] | Full isolated PostgreSQL regression run |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_existing_validated_roles_preserved[Clinical Data Analyst-Clinical Data Analyst-healthcare] | Full isolated PostgreSQL regression run |
| PASS | tests.test_intelligent_workflows::test_tc26_evidence_validation_and_manager_endorsement | Full isolated PostgreSQL regression run |
| PASS | tests.test_intelligent_workflows::test_tc27_explainable_ai_recommendations | Full isolated PostgreSQL regression run |
| PASS | tests.test_intelligent_workflows::test_tc28_background_async_processing_and_job_polling | Full isolated PostgreSQL regression run |
| PASS | tests.test_intelligent_workflows::test_tc29_role_based_notifications_and_deep_linking | Full isolated PostgreSQL regression run |
| PASS | tests.test_learning_and_streaks::test_roadmap_generation_and_staging | Full isolated PostgreSQL regression run |
| PASS | tests.test_learning_and_streaks::test_roadmap_activation_and_item_lifecycle | Full isolated PostgreSQL regression run |
| PASS | tests.test_learning_and_streaks::test_task_completion_and_streak_accumulation | Full isolated PostgreSQL regression run |
| PASS | tests.test_learning_and_streaks::test_streak_engine_calendar_progression | Full isolated PostgreSQL regression run |
| PASS | tests.test_learning_and_streaks::test_adaptive_rescheduling_of_overdue_tasks | Full isolated PostgreSQL regression run |
| PASS | tests.test_learning_and_streaks::test_learning_api_endpoints_and_rbac | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_governance_rbac::test_mapping_change_waits_for_approval_and_preserves_pixel_id | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_governance_rbac::test_independent_organisation_onboarding_department_hierarchy_and_scope | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_governance_rbac::test_preview_denies_unassigned_manager_and_audits_permitted_access | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_governance_rbac::test_career_privacy_tenant_and_owner_checks | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_governance_rbac::test_generated_framework_detail_and_export_are_tenant_protected | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_governance_rbac::test_manager_assessment_is_assigned_team_only | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_governance_rbac::test_assessment_review_queue_rejects_employee_and_unassigned_manager | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_governance_rbac::test_public_search_and_generation_cannot_read_tenant_roles | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_identity_is_exact_or_explicit_alias[CHRO-Chief Human Resources Officer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_identity_is_exact_or_explicit_alias[CFO-Chief Financial Officer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_identity_is_exact_or_explicit_alias[CEO-Chief Executive Officer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_identity_is_exact_or_explicit_alias[CTO-Chief Technology Officer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_identity_is_exact_or_explicit_alias[CA-Chartered Accountant] | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_identity_is_exact_or_explicit_alias[Chartered Accountant-Chartered Accountant] | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_identity_is_exact_or_explicit_alias[Accountant-Accountant] | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_identity_is_exact_or_explicit_alias[HRBP-Human Resources Business Partner] | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_identity_is_exact_or_explicit_alias[SDE-Software Development Engineer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_identity_is_exact_or_explicit_alias[Backend Developer-Backend Developer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_identity_is_exact_or_explicit_alias[Python Developer-Python Developer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_identity_is_exact_or_explicit_alias[Clinical Data Analyst-Clinical Data Analyst] | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_identity_is_exact_or_explicit_alias[Electrical Engineer-Electrical Engineer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_identity_is_exact_or_explicit_alias[Video Editor-Video Editor] | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_unlisted_roles_use_provider_without_context[plumber-Pipe Pressure Testing] | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_unlisted_roles_use_provider_without_context[Elevator Mechanic-Elevator Brake Inspection] | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_unlisted_roles_use_provider_without_context[xqzv739_unknown-None] | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_pm_requires_choice_and_invalid_id_is_rejected | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_official_framework_keeps_levels_ids_and_has_no_injected_lsrw | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_selected_official_id_disambiguates_and_is_preserved | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_unavailable_supported_evidence_does_not_become_related_occupation | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_synthetic_demo_postings_cannot_become_market_evidence | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_concurrent_canonical_seed_is_atomic | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_sprint_role_short_forms[SR Python Dev-Senior Python Developer-Senior] | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_sprint_role_short_forms[Sr. Python Developer-Senior Python Developer-Senior] | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_sprint_role_short_forms[JR Java Dev-Junior Java Developer-Junior] | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_sprint_role_short_forms[SDE I-Software Development Engineer I-Junior] | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_sprint_role_short_forms[SDE II-Software Development Engineer II-Mid-level] | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_sprint_role_short_forms[SWE-Software Engineer-Mid-level] | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_sprint_role_short_forms[Fullstack Dev-Full Stack Developer-Mid-level] | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_ai_ml_title_has_its_own_database_identity | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_role_regressions::test_confirmed_sde_grade_survives_generation | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_skill_import::test_duplicates_include_archived_and_preserve_distinct_versions | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_skill_import::test_conflicting_ids_and_other_tenant_cannot_confirm | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_skill_import::test_excel_preview_cancel_and_atomic_confirmation_revalidation | Full isolated PostgreSQL regression run |
| PASS | tests.test_management_skill_import::test_skill_workbook_headers_and_reimport | Full isolated PostgreSQL regression run |
| PASS | tests.test_multi_org_rbac::test_multi_org_and_role_isolation | Full isolated PostgreSQL regression run |
| NOT VERIFIED | tests.test_offline_provider_and_framework_generation::test_ai_provider_precedence_and_minimal_invocation | Live AI checks run explicitly; see live verification report |
| PASS | tests.test_offline_provider_and_framework_generation::test_generation_order_existing_approved_framework | Full isolated PostgreSQL regression run |
| PASS | tests.test_offline_provider_and_framework_generation::test_generation_order_verified_occupational_template | Full isolated PostgreSQL regression run |
| PASS | tests.test_offline_provider_and_framework_generation::test_software_engineer_alias_resolution | Full isolated PostgreSQL regression run |
| PASS | tests.test_offline_provider_and_framework_generation::test_canonical_role_id_consistency_official | Full isolated PostgreSQL regression run |
| PASS | tests.test_offline_provider_and_framework_generation::test_canonical_role_id_consistency_mapping | Full isolated PostgreSQL regression run |
| PASS | tests.test_offline_provider_and_framework_generation::test_tenant_isolation_and_public_catalog_access | Full isolated PostgreSQL regression run |
| PASS | tests.test_offline_provider_and_framework_generation::test_industry_disambiguation | Full isolated PostgreSQL regression run |
| PASS | tests.test_offline_provider_and_framework_generation::test_insufficient_evidence_never_fabricates_market_stats | Full isolated PostgreSQL regression run |
| PASS | tests.test_offline_provider_and_framework_generation::test_unlisted_role_clear_error_and_review_option | Full isolated PostgreSQL regression run |
| PASS | tests.test_offline_provider_and_framework_generation::test_approval_workflow_lifecycle | Full isolated PostgreSQL regression run |
| PASS | tests.test_offline_provider_and_framework_generation::test_submit_manual_review_queue | Full isolated PostgreSQL regression run |
| PASS | tests.test_org_and_admin_portals::test_pure_gap_provenance_and_never_zero_for_missing | Full isolated PostgreSQL regression run |
| PASS | tests.test_org_and_admin_portals::test_skill_trend_filter_and_org_scoping | Full isolated PostgreSQL regression run |
| PASS | tests.test_org_and_admin_portals::test_org_archived_permissions_lifecycle_and_gaps | Full isolated PostgreSQL regression run |
| PASS | tests.test_org_and_admin_portals::test_admin_portal_framework_approval_and_reconciliation | Full isolated PostgreSQL regression run |
| PASS | tests.test_postgres_integration::test_postgres_end_to_end_signup_generate_and_market_trends | Full isolated PostgreSQL regression run |
| PASS | tests.test_postgres_integration::test_postgres_global_identity_reservation_rejects_company_conflict | Full isolated PostgreSQL regression run |
| PASS | tests.test_provider_generation_safety::test_env_precedence_and_working_directory | Full isolated PostgreSQL regression run |
| PASS | tests.test_provider_generation_safety::test_openrouter_explicit_overrides | Full isolated PostgreSQL regression run |
| PASS | tests.test_provider_generation_safety::test_provider_failures_never_fake_success[401] | Full isolated PostgreSQL regression run |
| PASS | tests.test_provider_generation_safety::test_provider_failures_never_fake_success[402] | Full isolated PostgreSQL regression run |
| PASS | tests.test_provider_generation_safety::test_provider_failures_never_fake_success[403] | Full isolated PostgreSQL regression run |
| PASS | tests.test_provider_generation_safety::test_provider_failures_never_fake_success[404] | Full isolated PostgreSQL regression run |
| PASS | tests.test_provider_generation_safety::test_provider_failures_never_fake_success[429] | Full isolated PostgreSQL regression run |
| PASS | tests.test_provider_generation_safety::test_provider_failures_never_fake_success[500] | Full isolated PostgreSQL regression run |
| PASS | tests.test_provider_generation_safety::test_provider_failures_never_fake_success[503] | Full isolated PostgreSQL regression run |
| PASS | tests.test_provider_generation_safety::test_online_adapter_supplies_evidence_and_parses_response | Full isolated PostgreSQL regression run |
| PASS | tests.test_provider_generation_safety::test_unknown_role_without_evidence_never_invokes_ai | Full isolated PostgreSQL regression run |
| PASS | tests.test_provider_generation_safety::test_unknown_role_offline_clear_error | Full isolated PostgreSQL regression run |
| PASS | tests.test_provider_generation_safety::test_missing_credentials_clear_error | Full isolated PostgreSQL regression run |
| PASS | tests.test_provider_generation_safety::test_catalog_precedes_provider_and_never_fabricates_statistics | Full isolated PostgreSQL regression run |
| PASS | tests.test_provider_generation_safety::test_manual_review_approve_retrieve_reject | Full isolated PostgreSQL regression run |
| PASS | tests.test_provider_generation_safety::test_manual_submission_requires_evidence | Full isolated PostgreSQL regression run |
| PASS | tests.test_provider_generation_safety::test_unapproved_or_wrong_canonical_publication_not_reused | Full isolated PostgreSQL regression run |
| PASS | tests.test_provider_generation_safety::test_evidence_backed_online_generation_and_unsupported_skill_rejection[False] | Full isolated PostgreSQL regression run |
| PASS | tests.test_provider_generation_safety::test_evidence_backed_online_generation_and_unsupported_skill_rejection[True] | Full isolated PostgreSQL regression run |
| PASS | tests.test_provider_generation_safety::test_tenant_owned_publication_does_not_leak | Full isolated PostgreSQL regression run |
| PASS | tests.test_provider_generation_safety::test_publication_context_filters_do_not_reuse_wrong_variant | Full isolated PostgreSQL regression run |
| PASS | tests.test_real_smtp_delivery::test_real_wire_smtp_transmission | Full isolated PostgreSQL regression run |
| PASS | tests.test_role_abbreviation_canonical::test_cfo_canonical_expansion | Full isolated PostgreSQL regression run |
| PASS | tests.test_role_abbreviation_canonical::test_pm_multiple_choice_clarification | Full isolated PostgreSQL regression run |
| PASS | tests.test_role_abbreviation_canonical::test_auditor_specialization_selection | Full isolated PostgreSQL regression run |
| PASS | tests.test_role_abbreviation_canonical::test_case_insensitive_matching | Full isolated PostgreSQL regression run |
| PASS | tests.test_role_abbreviation_canonical::test_typographical_variations | Full isolated PostgreSQL regression run |
| PASS | tests.test_role_abbreviation_canonical::test_correct_domain_and_seniority | Full isolated PostgreSQL regression run |
| PASS | tests.test_role_abbreviation_canonical::test_canonical_title_consistency_in_ui_and_exports | Full isolated PostgreSQL regression run |
| PASS | tests.test_role_abbreviation_canonical::test_no_generic_temporary_framework_before_resolution | Full isolated PostgreSQL regression run |
| PASS | tests.test_role_abbreviation_canonical::test_expanded_search_returns_clarification_and_resolution | Full isolated PostgreSQL regression run |
| PASS | tests.test_role_abbreviation_canonical::test_p0_1_software_developer_resolves_to_can_eng_sde | Full isolated PostgreSQL regression run |
| PASS | tests.test_role_intelligence::test_all_16_target_roles_generate_role_specific_skills | Full isolated PostgreSQL regression run |
| PASS | tests.test_role_intelligence::test_full_stack_specialization_decomposition | Full isolated PostgreSQL regression run |
| PASS | tests.test_role_intelligence::test_animator_specialization_decomposition | Full isolated PostgreSQL regression run |
| PASS | tests.test_role_intelligence::test_unlisted_offline_roles_fail_clearly_without_inventing_competencies | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_import_acceptance::test_alias_columns_missing_fields_preview_idempotency_and_partial_import | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_import_acceptance::test_excel_blank_header_does_not_shift_cells_and_duplicate_headers_fail | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_import_acceptance::test_fatal_confirmation_rolls_back_postings_and_batch_status | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_import_acceptance::test_mapping_import_creates_scoped_review_proposal_without_publishing | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_import_acceptance::test_mapping_import_publishes_only_after_review_and_rollback_is_then_blocked | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[SR Python Dev-Senior Python Developer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[Sr. Python Dev-Senior Python Developer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[Senior Python Developer-Senior Python Developer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[sr python developer-Senior Python Developer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[JR Java Dev-Junior Java Developer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[Jr. Java Developer-Junior Java Developer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[Jr. SDE-Junior Software Development Engineer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[junior sde-Junior Software Development Engineer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[SDE 1-Software Development Engineer I] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[SDE I-Software Development Engineer I] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[SDE II-Software Development Engineer II] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[sde 2-Software Development Engineer II] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[sde1-Software Development Engineer I] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[sde-2-Software Development Engineer II] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[Fullstack Dev-Full Stack Developer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[Full Stack Engineer-Full Stack Developer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[full stack dev-Full Stack Developer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[FULLSTACK DEVELOPER-Full Stack Developer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[SWE-Software Engineer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[software eng-Software Engineer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[QA Automation-QA Automation Engineer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[qa automation eng-QA Automation Engineer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[AI/ML Engineer-AI/ML Engineer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[ai / ml engineer-AI/ML Engineer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[HRBP-Human Resources Business Partner] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[hr business partner-Human Resources Business Partner] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[CFO-Chief Financial Officer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[c.f.o.-Chief Financial Officer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[cf0-Chief Financial Officer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[chief finacial officer-Chief Financial Officer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[CTO-Chief Technology Officer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[c.t.o.-Chief Technology Officer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[CEO-Chief Executive Officer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[c.e.o.-Chief Executive Officer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[CHRO-Chief Human Resources Officer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[CA-Chartered Accountant] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[chartered accountant-Chartered Accountant] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[Python Developer-Python Developer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[python developer-Python Developer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[PYTHON DEVELOPER-Python Developer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[Junior Python Developer-Junior Python Developer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[jr python dev-Junior Python Developer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[Fresher Python Developer-Fresher Python Developer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[fresher java dev-Fresher Java Developer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[Sr. Java Dev-Senior Java Developer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[Senior SWE-Senior Software Engineer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[Electrical Engineer-Electrical Engineer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[video editor-Video Editor] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[Financial Data Analyst-Financial Data Analyst] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[Clinical Data Analyst-Clinical Data Analyst] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_seniority_alone_requests_role_context[SR] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_seniority_alone_requests_role_context[Sr.] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_seniority_alone_requests_role_context[Senior] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_seniority_alone_requests_role_context[JR] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_seniority_alone_requests_role_context[Jr.] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_seniority_alone_requests_role_context[fresher] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_ambiguity_candidates_have_database_records[PM] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_ambiguity_candidates_have_database_records[Auditor] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_ambiguity_candidates_have_database_records[engineer] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_no_records_created_for_unknown_query[xqzv_739_unknown] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_no_records_created_for_unknown_query[SR xqzv_unknown] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_no_records_created_for_unknown_query[CHRO unknown xyz] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_no_records_created_for_unknown_query[Senior imaginary occupation 555] | Full isolated PostgreSQL regression run |
| PASS | tests.test_rsf_taxonomy_acceptance::test_sde_grades_have_distinct_immutable_records | Full isolated PostgreSQL regression run |
| PASS | tests.test_search_synonyms::test_synonym_expansion_and_word_boundaries | Full isolated PostgreSQL regression run |
| PASS | tests.test_search_synonyms::test_role_search_api_expands_abbreviations_across_roles_and_skills | Full isolated PostgreSQL regression run |
| PASS | tests.test_search_synonyms::test_org_portal_search_supports_abbreviations_and_skill_names | Full isolated PostgreSQL regression run |
| PASS | tests.test_search_synonyms::test_non_it_roles_search_suggestions_typos_and_generation | Full isolated PostgreSQL regression run |
| PASS | tests.test_search_synonyms::test_clean_and_correct_role_title_and_typo_resolution | Full isolated PostgreSQL regression run |
| PASS | tests.test_skill_id_resolution::test_resolution_covers_normalized_alias_archived_scope_and_review | Full isolated PostgreSQL regression run |
| PASS | tests.test_skill_id_resolution::test_backend_reservation_blocks_second_equivalent_creation_and_preserves_history | Full isolated PostgreSQL regression run |
| PASS | tests.test_skill_id_resolution::test_form_options_relationships_and_structured_validation_are_server_enforced | Full isolated PostgreSQL regression run |
| PASS | tests.test_skill_intelligence_regressions::test_latest_verified_result_can_lower_previous_level | Full isolated PostgreSQL regression run |
| PASS | tests.test_skill_intelligence_regressions::test_claim_future_and_other_tenant_cannot_replace_validation | Full isolated PostgreSQL regression run |
| PASS | tests.test_skill_intelligence_regressions::test_capital_allocation_l4_requirement_met | Full isolated PostgreSQL regression run |
| PASS | tests.test_skill_intelligence_regressions::test_l1_to_l4_skips_demonstrated_foundation | Full isolated PostgreSQL regression run |
| PASS | tests.test_skill_intelligence_regressions::test_claim_is_not_assessment | Full isolated PostgreSQL regression run |
| PASS | tests.test_skill_intelligence_regressions::test_exact_taxonomy_name_beats_related_technology | Full isolated PostgreSQL regression run |
| PASS | tests.test_skill_intelligence_regressions::test_reviewed_alias_and_ambiguous_name | Full isolated PostgreSQL regression run |
| PASS | tests.test_skill_intelligence_regressions::test_unknown_skill_is_flagged | Full isolated PostgreSQL regression run |
| PASS | tests.test_skill_intelligence_regressions::test_ai_duplicate_cannot_raise_official_requirement | Full isolated PostgreSQL regression run |
| PASS | tests.test_skill_intelligence_regressions::test_market_evidence_does_not_approve_ai_requirement | Full isolated PostgreSQL regression run |
| PASS | tests.test_skill_intelligence_regressions::test_milestones_require_stored_descriptors | Full isolated PostgreSQL regression run |
| PASS | tests.test_skill_intelligence_regressions::test_url_references_are_never_fetched_and_unsafe_urls_rejected | Full isolated PostgreSQL regression run |
| PASS | tests.test_skill_intelligence_regressions::test_docx_cv_limits_and_text_extraction | Full isolated PostgreSQL regression run |
| PASS | tests.test_skill_intelligence_regressions::test_manager_cannot_access_another_team | Full isolated PostgreSQL regression run |
| PASS | tests.test_skill_intelligence_regressions::test_cv_preview_api_requires_consent_and_returns_unverified_claims | Full isolated PostgreSQL regression run |
| PASS | tests.test_skill_intelligence_regressions::test_cv_related_technology_is_not_a_canonical_alias | Full isolated PostgreSQL regression run |
| PASS | tests.test_skill_library::test_library_counts_archive_history_and_scope | Full isolated PostgreSQL regression run |
| PASS | tests.test_skill_library::test_library_permissions_company_edit_and_version_history | Full isolated PostgreSQL regression run |
| PASS | tests.test_skill_library::test_library_archive_restore_preserves_skill_and_history | Full isolated PostgreSQL regression run |
| PASS | tests.test_skill_library_import::test_atomic_csv_excel_import_alias_search_and_company_isolation | Full isolated PostgreSQL regression run |
| PASS | tests.test_universal_occupation_intelligence::test_15_occupational_domains_seeding_and_hierarchy | Full isolated PostgreSQL regression run |
| PASS | tests.test_universal_occupation_intelligence::test_universal_title_disentangler_dimensions | Full isolated PostgreSQL regression run |
| PASS | tests.test_universal_occupation_intelligence::test_seniority_invariance_rules | Full isolated PostgreSQL regression run |
| PASS | tests.test_universal_occupation_intelligence::test_contextual_abbreviation_disambiguation | Full isolated PostgreSQL regression run |
| PASS | tests.test_universal_occupation_intelligence::test_multi_directional_career_progression | Full isolated PostgreSQL regression run |
| PASS | tests.test_universal_occupation_intelligence::test_universal_api_endpoints | Full isolated PostgreSQL regression run |
| PASS | tests.test_universal_occupation_intelligence::test_search_precision_and_recall_across_15_domains | Full isolated PostgreSQL regression run |
| PASS | tests.test_v041_hardening_and_dashboards::test_migration_0008_foreign_keys_and_hardening | Full isolated PostgreSQL regression run |
| PASS | tests.test_v041_hardening_and_dashboards::test_manager_dashboard_team_scoping_and_isolation | Full isolated PostgreSQL regression run |
| PASS | tests.test_v041_hardening_and_dashboards::test_daily_task_queue_execution_and_reschedule | Full isolated PostgreSQL regression run |
| PASS | tests.test_v041_hardening_and_dashboards::test_streak_dashboard_and_365_day_heatmap_data | Full isolated PostgreSQL regression run |
| PASS | tests.test_v050_assessment_management::test_assessment_creation_and_question_mapping | Full isolated PostgreSQL regression run |
| PASS | tests.test_v050_assessment_management::test_scheduling_attempt_limits_and_assignments | Full isolated PostgreSQL regression run |
| PASS | tests.test_v050_assessment_management::test_attempt_lifecycle_auto_grading_and_answer_protection | Full isolated PostgreSQL regression run |
| PASS | tests.test_v050_assessment_management::test_manager_evaluation_for_manual_assessment | Full isolated PostgreSQL regression run |
| PASS | tests.test_v050_assessment_management::test_verified_proficiency_never_downgraded_by_failed_attempt | Full isolated PostgreSQL regression run |
| PASS | tests.test_v050_assessment_management::test_tenant_isolation_and_rbac | Full isolated PostgreSQL regression run |
| PASS | tests.test_v050_assessment_management::test_duplicate_submission_prevention | Full isolated PostgreSQL regression run |
| PASS | tests.test_v050_assessment_management::test_attempt_expiration_and_timeout_enforcement | Full isolated PostgreSQL regression run |
| PASS | tests.test_v050_assessment_management::test_active_attempt_deduplication_and_concurrency | Full isolated PostgreSQL regression run |
| PASS | tests.test_v050_assessment_management::test_p0_4_timezone_aware_duration_calculation_sqlite | Full isolated PostgreSQL regression run |
| PASS | tests.test_v060_competency_validation::test_cv_skill_extraction_and_taxonomy_normalization | Full isolated PostgreSQL regression run |
| PASS | tests.test_v060_competency_validation::test_false_or_unsupported_skill_claims_handling | Full isolated PostgreSQL regression run |
| PASS | tests.test_v060_competency_validation::test_hr_employment_verification_does_not_certify_technical_skills | Full isolated PostgreSQL regression run |
| PASS | tests.test_v060_competency_validation::test_diagnostic_generation_10_questions_and_adaptive_level | Full isolated PostgreSQL regression run |
| PASS | tests.test_v060_competency_validation::test_diagnostic_80_percent_pass_threshold_per_skill | Full isolated PostgreSQL regression run |
| PASS | tests.test_v060_competency_validation::test_prerequisite_competency_coverage_on_pass | Full isolated PostgreSQL regression run |
| PASS | tests.test_v060_competency_validation::test_failure_offers_lower_diagnostic_and_foundation_learning | Full isolated PostgreSQL regression run |
| PASS | tests.test_v060_competency_validation::test_existing_higher_proficiency_protection_anti_degradation | Full isolated PostgreSQL regression run |
| PASS | tests.test_v060_competency_validation::test_experience_aware_role_gaps_and_roadmap_generation | Full isolated PostgreSQL regression run |
| PASS | tests.test_v060_competency_validation::test_tenant_isolation_and_rbac_validation_engine | Full isolated PostgreSQL regression run |
| PASS | tests.test_workforce_intelligence::test_workforce_intelligence_summary_active_only | Full isolated PostgreSQL regression run |
| PASS | tests.test_workforce_intelligence::test_privacy_suppression_under_min_group_size | Full isolated PostgreSQL regression run |
| PASS | tests.test_workforce_intelligence::test_skill_coverage_heatmap_and_risk_bands | Full isolated PostgreSQL regression run |
| PASS | tests.test_workforce_intelligence::test_mobility_pipeline_and_no_pipeline_detection | Full isolated PostgreSQL regression run |
| PASS | tests.test_workforce_intelligence::test_workforce_intelligence_api_endpoints_and_tenant_isolation | Full isolated PostgreSQL regression run |

## Browser regression

Source: [browser-complete.json](browser-complete.json). 6 PASS, 0 FAIL.

| Result | Test | Evidence |
|---|---|---|
| PASS | signup, supported template, approved role framework and authenticated export | Playwright, isolated backend; manual error/submit transport mocked explicitly where specified |
| PASS | organization portal: skill trend filter, archived-on-request, and gap analysis | Playwright, isolated backend; manual error/submit transport mocked explicitly where specified |
| PASS | forgot password flow updates user password and signs in cleanly | Playwright, isolated backend; manual error/submit transport mocked explicitly where specified |
| PASS | interactive tutorial tour guides user through key functionalities with skip option | Playwright, isolated backend; manual error/submit transport mocked explicitly where specified |
| PASS | unavailable generation offers a manual framework with supporting references | Playwright, isolated backend; manual error/submit transport mocked explicitly where specified |
| PASS | CFO expansion, PM ambiguity clarification, and Auditor specialization workflows | Playwright, isolated backend; manual error/submit transport mocked explicitly where specified |

## Live and preservation checks

Source: [live-verification.json](live-verification.json).

| Result | Test | Evidence |
|---|---|---|
| PASS | Selected Gemini model is listed | OpenRouter models API HTTP 200 |
| FAIL | Live minimal Gemini invocation | Upstream HTTP 402 |
| FAIL | Live AI framework generation | Upstream insufficient credits; application HTTP 503 |
| NOT VERIFIED | Successful Gemini inference and generated framework quality | Blocked by upstream credits |
| PASS | Existing PostgreSQL records preserved | Full-table digests and counts before/after real requests |
| PASS | Real framework request: Financial Data Analyst | HTTP 200; canonical ID OFFICIAL-R001; 12 competencies; FW-R001-F448F9 |
| PASS | Real framework request: Chief Financial Officer | HTTP 200; canonical ID CAN-FIN-CFO; 10 competencies; TEMP-FW-D7683F |

## Other checks

| Result | Test | Evidence |
|---|---|---|
| PASS | Frontend TypeScript check | [frontend-typecheck.txt](frontend-typecheck.txt), `tsc --noEmit` exited 0 |
| PASS | Python compile check | `python -m compileall -q backend/app backend/tests/test_provider_generation_safety.py` exited 0 |

Earlier `regression-initial`, `regression-final`, and browser files record intermediate failures. `regression-verified` and `regression-complete` were stopped after being superseded. They are not the final acceptance results. The final full acceptance evidence is `backend-regression.xml` and `browser-complete.json`; targeted reruns are supplemental.
