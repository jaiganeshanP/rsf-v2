# Test-by-test acceptance results — 19 November 2026

## Backend

390 PASS, 2 NOT VERIFIED (gated live-only pytest checks), 0 FAIL. The equivalent local inference and authentication paths were exercised by real HTTP checks below. No successful inference is inferred from a skipped test. The suite emitted one pytest plugin rewrite warning and no failures or OOM errors.

Evidence: [JUnit](backend-acceptance.xml), [console output](backend-acceptance.txt). All database fixtures use a newly created isolated PostgreSQL database or their own SQLite database. Ordinary tests use offline defaults or explicit mocked online transports.

| Result | Test | Evidence |
|---|---|---|
| PASS | tests.test_adaptive_proficiency_mapping::test_adaptive_progression_l1_to_l3 | Isolated backend regression; 0.001s |
| PASS | tests.test_adaptive_proficiency_mapping::test_adaptive_progression_l2_to_l4 | Isolated backend regression; 0.000s |
| PASS | tests.test_adaptive_proficiency_mapping::test_adaptive_skipping_l3_to_l3 | Isolated backend regression; 0.000s |
| PASS | tests.test_adaptive_proficiency_mapping::test_adaptive_exceeded_l4_to_l2 | Isolated backend regression; 0.000s |
| PASS | tests.test_adaptive_proficiency_mapping::test_missing_assessment_never_assumes_l0 | Isolated backend regression; 0.000s |
| PASS | tests.test_adaptive_proficiency_mapping::test_self_assessment_without_verification_pending | Isolated backend regression; 0.000s |
| PASS | tests.test_adaptive_proficiency_mapping::test_different_proficiency_requirements_across_roles | Isolated backend regression; 0.060s |
| PASS | tests.test_adaptive_proficiency_mapping::test_python_backend_vs_python_aiml_specialization | Isolated backend regression; 0.000s |
| PASS | tests.test_adaptive_proficiency_mapping::test_roadmap_regeneration_preserves_completed_progress | Isolated backend regression; 0.100s |
| PASS | tests.test_adaptive_proficiency_mapping::test_org_isolation_and_rbac_adaptive_gaps | Isolated backend regression; 0.552s |
| PASS | tests.test_ai_provider_config::test_ai_configuration_resolution_and_precedence | Isolated backend regression; 0.002s |
| PASS | tests.test_ai_provider_config::test_precedence_provider_and_models | Isolated backend regression; 0.002s |
| PASS | tests.test_ai_provider_config::test_empty_env_var_does_not_override_unexpectedly | Isolated backend regression; 0.002s |
| PASS | tests.test_ai_provider_config::test_safe_diagnostic_endpoints | Isolated backend regression; 0.011s |
| PASS | tests.test_ai_provider_config::test_openrouter_provider_instantiation | Isolated backend regression; 0.001s |
| NOT VERIFIED | tests.test_ai_provider_config::test_actual_provider_auth_and_minimal_response | Live AI checks run explicitly; see live verification report |
| PASS | tests.test_assessments_and_ai::test_record_assessments_and_provenance | Isolated backend regression; 0.047s |
| PASS | tests.test_assessments_and_ai::test_career_readiness_calculation | Isolated backend regression; 0.015s |
| PASS | tests.test_assessments_and_ai::test_ai_provider_abstraction_and_graceful_fallback | Isolated backend regression; 0.055s |
| PASS | tests.test_assessments_and_ai::test_career_readiness_api_endpoint | Isolated backend regression; 0.038s |
| PASS | tests.test_auth_signup::test_signup_login_me_and_logout | Isolated backend regression; 0.988s |
| PASS | tests.test_auth_signup::test_forgot_and_reset_password_flow | Isolated backend regression; 1.225s |
| PASS | tests.test_auth_signup::test_enumeration_protection | Isolated backend regression; 0.122s |
| PASS | tests.test_auth_signup::test_invalid_token_rejected | Isolated backend regression; 0.118s |
| PASS | tests.test_auth_signup::test_expired_token_rejected | Isolated backend regression; 0.409s |
| PASS | tests.test_auth_signup::test_duplicate_reset_request_invalidates_prior_tokens | Isolated backend regression; 0.693s |
| PASS | tests.test_auth_signup::test_smtp_config_missing_logs_actionable_error | Isolated backend regression; 0.399s |
| PASS | tests.test_career_mobility_hub::test_path_comparison_worked_examples_and_difficulty_thresholds | Isolated backend regression; 1.154s |
| PASS | tests.test_career_mobility_hub::test_employee_readiness_worked_examples_and_bands | Isolated backend regression; 1.130s |
| PASS | tests.test_career_mobility_hub::test_cm01_to_cm04_career_paths_lifecycle_governance | Isolated backend regression; 1.215s |
| PASS | tests.test_career_mobility_hub::test_cm08_to_cm11_employee_aspirations_and_privacy_isolation | Isolated backend regression; 1.182s |
| PASS | tests.test_career_mobility_hub::test_cm15_gap_list_to_development_planning | Isolated backend regression; 1.133s |
| PASS | tests.test_career_mobility_hub::test_cm16_career_move_decisions_and_human_approval_governance | Isolated backend regression; 1.146s |
| PASS | tests.test_claim_review_workflow::test_claim_request_requires_independent_authorised_validation | Isolated backend regression; 1.777s |
| PASS | tests.test_collection_engine::test_registry_seeds_520_plus_sources_and_blocks_duplicate_domains | Isolated backend regression; 2.367s |
| PASS | tests.test_collection_engine::test_permission_classification_and_compliance_enforcement | Isolated backend regression; 1.147s |
| PASS | tests.test_collection_engine::test_end_to_end_live_http_crawl_quality_score_and_self_healing | Isolated backend regression; 12.426s |
| PASS | tests.test_collection_engine::test_source_status_scenarios_and_admin_review_workflow | Isolated backend regression; 1.499s |
| PASS | tests.test_data_quality_engine::test_quality_validate_valid_skill | Isolated backend regression; 3.834s |
| PASS | tests.test_data_quality_engine::test_quality_validate_untrimmed_whitespace_blocker | Isolated backend regression; 4.105s |
| PASS | tests.test_data_quality_engine::test_quality_validate_circular_prerequisites | Isolated backend regression; 3.820s |
| PASS | tests.test_data_quality_engine::test_quality_validate_orphan_mapping | Isolated backend regression; 3.970s |
| PASS | tests.test_email_and_password_reset::test_positive_registered_user_password_reset | Isolated backend regression; 1.224s |
| PASS | tests.test_email_and_password_reset::test_negative_unknown_email_address | Isolated backend regression; 0.130s |
| PASS | tests.test_email_and_password_reset::test_negative_invalid_email | Isolated backend regression; 0.120s |
| PASS | tests.test_email_and_password_reset::test_negative_missing_smtp_configuration | Isolated backend regression; 0.417s |
| PASS | tests.test_email_and_password_reset::test_negative_smtp_authentication_failure | Isolated backend regression; 0.404s |
| PASS | tests.test_email_and_password_reset::test_negative_provider_timeout_and_retries | Isolated backend regression; 1.021s |
| PASS | tests.test_email_and_password_reset::test_negative_expired_token | Isolated backend regression; 0.419s |
| PASS | tests.test_email_and_password_reset::test_negative_modified_token | Isolated backend regression; 0.409s |
| PASS | tests.test_email_and_password_reset::test_negative_duplicate_request_invalidates_prior_token | Isolated backend regression; 0.701s |
| PASS | tests.test_email_and_password_reset::test_negative_rate_limit_exceeded | Isolated backend regression; 0.429s |
| PASS | tests.test_email_and_password_reset::test_negative_password_policy_validation | Isolated backend regression; 0.420s |
| PASS | tests.test_email_and_password_reset::test_session_invalidation_after_password_reset | Isolated backend regression; 0.696s |
| PASS | tests.test_email_and_password_reset::test_email_verification_and_resend_workflow | Isolated backend regression; 0.418s |
| PASS | tests.test_email_and_password_reset::test_email_address_change_workflow | Isolated backend regression; 0.943s |
| PASS | tests.test_email_and_password_reset::test_admin_email_monitoring_and_health | Isolated backend regression; 0.943s |
| PASS | tests.test_employee_development_workflow::test_persona_logins_and_permissions | Isolated backend regression; 1.104s |
| PASS | tests.test_employee_development_workflow::test_secure_admin_employee_preview_access_control | Isolated backend regression; 0.074s |
| PASS | tests.test_employee_development_workflow::test_curated_l1_l5_competencies_complete | Isolated backend regression; 0.054s |
| PASS | tests.test_employee_development_workflow::test_role_skill_mapping_required_levels | Isolated backend regression; 0.013s |
| PASS | tests.test_employee_development_workflow::test_career_readiness_includes_exceeds_requirement | Isolated backend regression; 0.012s |
| PASS | tests.test_employee_development_workflow::test_completed_learning_tasks_never_increase_validated_proficiency | Isolated backend regression; 0.088s |
| PASS | tests.test_employee_development_workflow::test_data_preservation_and_pixel_ids | Isolated backend regression; 0.013s |
| PASS | tests.test_enterprise_concurrency::test_role_rename_occ_success_and_conflict | Isolated backend regression; 4.271s |
| PASS | tests.test_enterprise_concurrency::test_mapping_direct_update_occ | Isolated backend regression; 4.099s |
| PASS | tests.test_enterprise_concurrency::test_skill_library_edit_occ | Isolated backend regression; 4.328s |
| PASS | tests.test_enterprise_idempotency::test_idempotent_post_replays_cached_response | Isolated backend regression; 4.130s |
| PASS | tests.test_enterprise_idempotency::test_idempotent_mismatched_payload_fails | Isolated backend regression; 4.322s |
| PASS | tests.test_enterprise_performance::test_tc32_tenant_scoped_index_performance | Isolated backend regression; 1.592s |
| PASS | tests.test_enterprise_resilience::test_tc30_structured_rfc7807_errors_and_tracing | Isolated backend regression; 0.083s |
| PASS | tests.test_enterprise_resilience::test_tc31_ai_provider_resilience_circuit_breaker_and_fallback | Isolated backend regression; 0.085s |
| PASS | tests.test_enterprise_security_rbac::test_tc34_multitenant_rbac_boundary_and_security | Isolated backend regression; 0.031s |
| PASS | tests.test_enterprise_transactions::test_tc21_atomic_multi_record_import_rollback | Isolated backend regression; 0.147s |
| PASS | tests.test_framework_diff_lifecycle::test_tc23_framework_published_vs_draft_diff | Isolated backend regression; 0.090s |
| PASS | tests.test_framework_diff_lifecycle::test_tc24_cascading_recalculation_on_publication | Isolated backend regression; 0.140s |
| PASS | tests.test_framework_diff_lifecycle::test_tc25_historical_assessment_snapshot_freeze | Isolated backend regression; 0.048s |
| PASS | tests.test_framework_generator::test_unlisted_framework_api_returns_draft_or_provider_unavailable | Isolated backend regression; 1.079s |
| PASS | tests.test_framework_generator::test_skill_synonym_normalization_and_deduplication | Isolated backend regression; 0.000s |
| PASS | tests.test_framework_generator::test_kb_retrieval_no_company_required_and_insufficient_data_without_market_dataset | Isolated backend regression; 1.305s |
| PASS | tests.test_framework_generator::test_ambiguity_clarification_flow | Isolated backend regression; 1.042s |
| PASS | tests.test_framework_generator::test_llm_fallback_for_non_spreadsheet_roles_and_csv_export | Isolated backend regression; 1.049s |
| PASS | tests.test_framework_generator::test_market_posting_trend_ratio_and_period_over_period_classification | Isolated backend regression; 1.380s |
| PASS | tests.test_framework_generator::test_fresher_two_layer_framework_and_experienced_seniority | Isolated backend regression; 1.051s |
| PASS | tests.test_framework_generator::test_role_validation_blocks_generic_and_cross_domain_noise | Isolated backend regression; 0.000s |
| PASS | tests.test_framework_generator::test_demo_jds_are_excluded_from_five_role_generation_and_persistence | Isolated backend regression; 2.840s |
| PASS | tests.test_framework_generator::test_skill_trend_formula_dedup_explicit_jd_no_ai | Isolated backend regression; 1.191s |
| PASS | tests.test_framework_generator::test_super_admin_only_rbac_for_sources_validation_and_csv | Isolated backend regression; 1.901s |
| PASS | tests.test_framework_generator::test_csv_file_upload_validation_summary_and_dataset_deletion | Isolated backend regression; 1.053s |
| PASS | tests.test_framework_generator::test_fresher_preserves_official_role_requirements_without_lsrw_injection | Isolated backend regression; 1.029s |
| PASS | tests.test_framework_generator::test_taxonomy_18_domains_multi_stack_and_super_admin_extensibility | Isolated backend regression; 1.778s |
| PASS | tests.test_framework_generator::test_data_management_permissions_templates_excel_preview_confirm_and_rollback | Isolated backend regression; 1.696s |
| PASS | tests.test_framework_generator::test_p0_2_chro_ca_ee_generation_coverage | Isolated backend regression; 1.060s |
| PASS | tests.test_health::test_health_endpoints_ok | Isolated backend regression; 0.016s |
| PASS | tests.test_health::test_health_endpoint_degraded_returns_503 | Isolated backend regression; 0.007s |
| PASS | tests.test_health::test_stub_llm_provider_interface | Isolated backend regression; 0.000s |
| PASS | tests.test_importer::test_excel_to_date_conversions | Isolated backend regression; 0.000s |
| PASS | tests.test_importer::test_compute_pixel_id_and_derive_skill_status | Isolated backend regression; 0.000s |
| PASS | tests.test_importer::test_import_real_workbook_reconciliation_and_idempotency | Isolated backend regression; 1.575s |
| PASS | tests.test_importer::test_import_missing_workbook_raises | Isolated backend regression; 0.115s |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_all_14_specialization_records_persisted | Isolated backend regression; 0.263s |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_dynamic_specializations_api_endpoint | Isolated backend regression; 0.081s |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_food_officer_ambiguity_produces_all_5_choices | Isolated backend regression; 0.012s |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_search_roles_expanded_food_officer | Isolated backend regression; 0.024s |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_direct_and_abbreviation_resolution[Food Safety Officer-CAN-FOOD-FSO-Food Safety Officer] | Isolated backend regression; 0.007s |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_direct_and_abbreviation_resolution[FSO-CAN-FOOD-FSO-Food Safety Officer] | Isolated backend regression; 0.007s |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_direct_and_abbreviation_resolution[Food Quality Control Officer-CAN-FOOD-FQCO-Food Quality Control Officer] | Isolated backend regression; 0.007s |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_direct_and_abbreviation_resolution[FQCO-CAN-FOOD-FQCO-Food Quality Control Officer] | Isolated backend regression; 0.009s |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_direct_and_abbreviation_resolution[Food Production Officer-CAN-FOOD-FPO-Food Production Officer] | Isolated backend regression; 0.007s |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_direct_and_abbreviation_resolution[FPO-CAN-FOOD-FPO-Food Production Officer] | Isolated backend regression; 0.006s |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_direct_and_abbreviation_resolution[Food Technology Officer-CAN-FOOD-FTO-Food Technology Officer] | Isolated backend regression; 0.006s |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_direct_and_abbreviation_resolution[FTO-CAN-FOOD-FTO-Food Technology Officer] | Isolated backend regression; 0.006s |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_direct_and_abbreviation_resolution[Food Procurement Officer-CAN-FOOD-FPRO-Food Procurement Officer] | Isolated backend regression; 0.006s |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_direct_and_abbreviation_resolution[FPRO-CAN-FOOD-FPRO-Food Procurement Officer] | Isolated backend regression; 0.006s |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_seniority_prefix_resolution_on_food_officer | Isolated backend regression; 0.017s |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_food_officer_skills_are_unmixed_and_role_specific | Isolated backend regression; 0.012s |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_industry_competency_variations_persisted | Isolated backend regression; 0.002s |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_unknown_role_returns_clarification_with_dynamic_contexts | Isolated backend regression; 0.027s |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_role_request_submission_and_governance_review | Isolated backend regression; 0.039s |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_unauthorized_taxonomy_crud_rejected | Isolated backend regression; 0.046s |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_authorized_proficiency_level_crud_and_audit | Isolated backend regression; 0.017s |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_duplicate_canonical_role_creation_rejected | Isolated backend regression; 0.012s |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_existing_validated_roles_preserved[CFO-Chief Financial Officer-banking] | Isolated backend regression; 0.007s |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_existing_validated_roles_preserved[SDE-Software Development Engineer-technology] | Isolated backend regression; 0.006s |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_existing_validated_roles_preserved[Chief Technology Officer-Chief Technology Officer-technology] | Isolated backend regression; 0.007s |
| PASS | tests.test_industry_taxonomy_and_food_officer::test_existing_validated_roles_preserved[Clinical Data Analyst-Clinical Data Analyst-healthcare] | Isolated backend regression; 0.011s |
| PASS | tests.test_intelligent_workflows::test_tc26_evidence_validation_and_manager_endorsement | Isolated backend regression; 0.065s |
| PASS | tests.test_intelligent_workflows::test_tc27_explainable_ai_recommendations | Isolated backend regression; 0.006s |
| PASS | tests.test_intelligent_workflows::test_tc28_background_async_processing_and_job_polling | Isolated backend regression; 0.252s |
| PASS | tests.test_intelligent_workflows::test_tc29_role_based_notifications_and_deep_linking | Isolated backend regression; 0.097s |
| PASS | tests.test_learning_and_streaks::test_roadmap_generation_and_staging | Isolated backend regression; 0.630s |
| PASS | tests.test_learning_and_streaks::test_roadmap_activation_and_item_lifecycle | Isolated backend regression; 0.088s |
| PASS | tests.test_learning_and_streaks::test_task_completion_and_streak_accumulation | Isolated backend regression; 0.027s |
| PASS | tests.test_learning_and_streaks::test_streak_engine_calendar_progression | Isolated backend regression; 0.027s |
| PASS | tests.test_learning_and_streaks::test_adaptive_rescheduling_of_overdue_tasks | Isolated backend regression; 0.017s |
| PASS | tests.test_learning_and_streaks::test_learning_api_endpoints_and_rbac | Isolated backend regression; 0.050s |
| PASS | tests.test_management_governance_rbac::test_mapping_change_waits_for_approval_and_preserves_pixel_id | Isolated backend regression; 1.317s |
| PASS | tests.test_management_governance_rbac::test_independent_organisation_onboarding_department_hierarchy_and_scope | Isolated backend regression; 1.628s |
| PASS | tests.test_management_governance_rbac::test_preview_denies_unassigned_manager_and_audits_permitted_access | Isolated backend regression; 1.044s |
| PASS | tests.test_management_governance_rbac::test_career_privacy_tenant_and_owner_checks | Isolated backend regression; 1.124s |
| PASS | tests.test_management_governance_rbac::test_generated_framework_detail_and_export_are_tenant_protected | Isolated backend regression; 1.400s |
| PASS | tests.test_management_governance_rbac::test_manager_assessment_is_assigned_team_only | Isolated backend regression; 1.025s |
| PASS | tests.test_management_governance_rbac::test_assessment_review_queue_rejects_employee_and_unassigned_manager | Isolated backend regression; 1.017s |
| PASS | tests.test_management_governance_rbac::test_public_search_and_generation_cannot_read_tenant_roles | Isolated backend regression; 1.063s |
| PASS | tests.test_management_role_regressions::test_identity_is_exact_or_explicit_alias[CHRO-Chief Human Resources Officer] | Isolated backend regression; 1.296s |
| PASS | tests.test_management_role_regressions::test_identity_is_exact_or_explicit_alias[CFO-Chief Financial Officer] | Isolated backend regression; 0.009s |
| PASS | tests.test_management_role_regressions::test_identity_is_exact_or_explicit_alias[CEO-Chief Executive Officer] | Isolated backend regression; 0.010s |
| PASS | tests.test_management_role_regressions::test_identity_is_exact_or_explicit_alias[CTO-Chief Technology Officer] | Isolated backend regression; 0.009s |
| PASS | tests.test_management_role_regressions::test_identity_is_exact_or_explicit_alias[CA-Chartered Accountant] | Isolated backend regression; 0.009s |
| PASS | tests.test_management_role_regressions::test_identity_is_exact_or_explicit_alias[Chartered Accountant-Chartered Accountant] | Isolated backend regression; 0.008s |
| PASS | tests.test_management_role_regressions::test_identity_is_exact_or_explicit_alias[Accountant-Accountant] | Isolated backend regression; 0.010s |
| PASS | tests.test_management_role_regressions::test_identity_is_exact_or_explicit_alias[HRBP-Human Resources Business Partner] | Isolated backend regression; 0.007s |
| PASS | tests.test_management_role_regressions::test_identity_is_exact_or_explicit_alias[SDE-Software Development Engineer] | Isolated backend regression; 0.009s |
| PASS | tests.test_management_role_regressions::test_identity_is_exact_or_explicit_alias[Backend Developer-Backend Developer] | Isolated backend regression; 0.004s |
| PASS | tests.test_management_role_regressions::test_identity_is_exact_or_explicit_alias[Python Developer-Python Developer] | Isolated backend regression; 0.009s |
| PASS | tests.test_management_role_regressions::test_identity_is_exact_or_explicit_alias[Clinical Data Analyst-Clinical Data Analyst] | Isolated backend regression; 0.009s |
| PASS | tests.test_management_role_regressions::test_identity_is_exact_or_explicit_alias[Electrical Engineer-Electrical Engineer] | Isolated backend regression; 0.008s |
| PASS | tests.test_management_role_regressions::test_identity_is_exact_or_explicit_alias[Video Editor-Video Editor] | Isolated backend regression; 0.009s |
| PASS | tests.test_management_role_regressions::test_unlisted_roles_use_provider_without_context[plumber-Pipe Pressure Testing] | Isolated backend regression; 0.042s |
| PASS | tests.test_management_role_regressions::test_unlisted_roles_use_provider_without_context[Elevator Mechanic-Elevator Brake Inspection] | Isolated backend regression; 0.023s |
| PASS | tests.test_management_role_regressions::test_unlisted_roles_use_provider_without_context[xqzv739_unknown-None] | Isolated backend regression; 0.018s |
| PASS | tests.test_management_role_regressions::test_pm_requires_choice_and_invalid_id_is_rejected | Isolated backend regression; 0.011s |
| PASS | tests.test_management_role_regressions::test_official_framework_keeps_levels_ids_and_has_no_injected_lsrw | Isolated backend regression; 0.022s |
| PASS | tests.test_management_role_regressions::test_selected_official_id_disambiguates_and_is_preserved | Isolated backend regression; 0.014s |
| PASS | tests.test_management_role_regressions::test_unavailable_supported_evidence_does_not_become_related_occupation | Isolated backend regression; 0.000s |
| PASS | tests.test_management_role_regressions::test_synthetic_demo_postings_cannot_become_market_evidence | Isolated backend regression; 1.101s |
| PASS | tests.test_management_role_regressions::test_concurrent_canonical_seed_is_atomic | Isolated backend regression; 1.213s |
| PASS | tests.test_management_role_regressions::test_sprint_role_short_forms[SR Python Dev-Senior Python Developer-Senior] | Isolated backend regression; 0.010s |
| PASS | tests.test_management_role_regressions::test_sprint_role_short_forms[Sr. Python Developer-Senior Python Developer-Senior] | Isolated backend regression; 0.009s |
| PASS | tests.test_management_role_regressions::test_sprint_role_short_forms[JR Java Dev-Junior Java Developer-Junior] | Isolated backend regression; 0.008s |
| PASS | tests.test_management_role_regressions::test_sprint_role_short_forms[SDE I-Software Development Engineer I-Junior] | Isolated backend regression; 0.010s |
| PASS | tests.test_management_role_regressions::test_sprint_role_short_forms[SDE II-Software Development Engineer II-Mid-level] | Isolated backend regression; 0.010s |
| PASS | tests.test_management_role_regressions::test_sprint_role_short_forms[SWE-Software Engineer-Mid-level] | Isolated backend regression; 0.009s |
| PASS | tests.test_management_role_regressions::test_sprint_role_short_forms[Fullstack Dev-Full Stack Developer-Mid-level] | Isolated backend regression; 0.008s |
| PASS | tests.test_management_role_regressions::test_ai_ml_title_has_its_own_database_identity | Isolated backend regression; 0.006s |
| PASS | tests.test_management_role_regressions::test_confirmed_sde_grade_survives_generation | Isolated backend regression; 0.017s |
| PASS | tests.test_management_skill_import::test_duplicates_include_archived_and_preserve_distinct_versions | Isolated backend regression; 0.172s |
| PASS | tests.test_management_skill_import::test_conflicting_ids_and_other_tenant_cannot_confirm | Isolated backend regression; 0.124s |
| PASS | tests.test_management_skill_import::test_excel_preview_cancel_and_atomic_confirmation_revalidation | Isolated backend regression; 0.155s |
| PASS | tests.test_management_skill_import::test_skill_workbook_headers_and_reimport | Isolated backend regression; 0.166s |
| PASS | tests.test_multi_org_rbac::test_multi_org_and_role_isolation | Isolated backend regression; 1.491s |
| NOT VERIFIED | tests.test_offline_provider_and_framework_generation::test_ai_provider_precedence_and_minimal_invocation | Live AI checks run explicitly; see live verification report |
| PASS | tests.test_offline_provider_and_framework_generation::test_generation_order_existing_approved_framework | Isolated backend regression; 0.075s |
| PASS | tests.test_offline_provider_and_framework_generation::test_generation_order_verified_occupational_template | Isolated backend regression; 0.023s |
| PASS | tests.test_offline_provider_and_framework_generation::test_software_engineer_alias_resolution | Isolated backend regression; 0.021s |
| PASS | tests.test_offline_provider_and_framework_generation::test_canonical_role_id_consistency_official | Isolated backend regression; 0.030s |
| PASS | tests.test_offline_provider_and_framework_generation::test_canonical_role_id_consistency_mapping | Isolated backend regression; 0.023s |
| PASS | tests.test_offline_provider_and_framework_generation::test_tenant_isolation_and_public_catalog_access | Isolated backend regression; 0.041s |
| PASS | tests.test_offline_provider_and_framework_generation::test_industry_disambiguation | Isolated backend regression; 0.029s |
| PASS | tests.test_offline_provider_and_framework_generation::test_insufficient_evidence_never_fabricates_market_stats | Isolated backend regression; 0.021s |
| PASS | tests.test_offline_provider_and_framework_generation::test_unlisted_role_clear_error_and_review_option | Isolated backend regression; 0.055s |
| PASS | tests.test_offline_provider_and_framework_generation::test_approval_workflow_lifecycle | Isolated backend regression; 0.057s |
| PASS | tests.test_offline_provider_and_framework_generation::test_submit_manual_review_queue | Isolated backend regression; 0.016s |
| PASS | tests.test_ollama_remediation::test_dedicated_local_resolution_ignores_stale_cloud_defaults[ollama] | Isolated backend regression; 0.001s |
| PASS | tests.test_ollama_remediation::test_dedicated_local_resolution_ignores_stale_cloud_defaults[local] | Isolated backend regression; 0.001s |
| PASS | tests.test_ollama_remediation::test_dedicated_local_resolution_ignores_stale_cloud_defaults[localai] | Isolated backend regression; 0.001s |
| PASS | tests.test_ollama_remediation::test_foreman_requires_four_choices_before_any_provider_call | Isolated backend regression; 1.012s |
| PASS | tests.test_ollama_remediation::test_foreman_context_or_selected_id_generates_pending_draft[False] | Isolated backend regression; 1.346s |
| PASS | tests.test_ollama_remediation::test_foreman_context_or_selected_id_generates_pending_draft[True] | Isolated backend regression; 1.057s |
| PASS | tests.test_ollama_remediation::test_provider_failures_have_machine_codes_and_never_masquerade_as_offline[connection-ai_unavailable-503] | Isolated backend regression; 1.031s |
| PASS | tests.test_ollama_remediation::test_provider_failures_have_machine_codes_and_never_masquerade_as_offline[timeout-ai_unavailable-503] | Isolated backend regression; 1.017s |
| PASS | tests.test_ollama_remediation::test_provider_failures_have_machine_codes_and_never_masquerade_as_offline[model-model_unavailable-503] | Isolated backend regression; 1.346s |
| PASS | tests.test_ollama_remediation::test_provider_failures_have_machine_codes_and_never_masquerade_as_offline[invalid-invalid_model_output-502] | Isolated backend regression; 1.035s |
| PASS | tests.test_ollama_remediation::test_proficiency_is_validated_without_clamping[0] | Isolated backend regression; 0.001s |
| PASS | tests.test_ollama_remediation::test_proficiency_is_validated_without_clamping[6] | Isolated backend regression; 0.000s |
| PASS | tests.test_ollama_remediation::test_proficiency_is_validated_without_clamping[99] | Isolated backend regression; 0.000s |
| PASS | tests.test_ollama_remediation::test_proficiency_is_validated_without_clamping[True] | Isolated backend regression; 0.000s |
| PASS | tests.test_ollama_remediation::test_proficiency_is_validated_without_clamping[Expert] | Isolated backend regression; 0.000s |
| PASS | tests.test_ollama_remediation::test_proficiency_is_validated_without_clamping[3.5] | Isolated backend regression; 0.000s |
| PASS | tests.test_ollama_remediation::test_schema_requires_skills_and_definition | Isolated backend regression; 0.000s |
| PASS | tests.test_ollama_remediation::test_model_cannot_invent_evidence_claims[Supported by 98% of employers] | Isolated backend regression; 0.001s |
| PASS | tests.test_ollama_remediation::test_model_cannot_invent_evidence_claims[See https://made-up.example/source] | Isolated backend regression; 0.001s |
| PASS | tests.test_ollama_remediation::test_model_cannot_invent_evidence_claims[Approval APR-FABRICATED] | Isolated backend regression; 0.001s |
| PASS | tests.test_ollama_remediation::test_model_cannot_invent_evidence_claims[Supported by 500 job postings] | Isolated backend regression; 0.001s |
| PASS | tests.test_ollama_remediation::test_local_draft_cannot_silently_persist_too_few_competencies[short] | Isolated backend regression; 1.020s |
| PASS | tests.test_ollama_remediation::test_local_draft_cannot_silently_persist_too_few_competencies[duplicates] | Isolated backend regression; 1.023s |
| PASS | tests.test_ollama_remediation::test_local_draft_cannot_silently_persist_too_few_competencies[blank] | Isolated backend regression; 1.339s |
| PASS | tests.test_org_and_admin_portals::test_pure_gap_provenance_and_never_zero_for_missing | Isolated backend regression; 0.000s |
| PASS | tests.test_org_and_admin_portals::test_skill_trend_filter_and_org_scoping | Isolated backend regression; 4.076s |
| PASS | tests.test_org_and_admin_portals::test_org_archived_permissions_lifecycle_and_gaps | Isolated backend regression; 5.007s |
| PASS | tests.test_org_and_admin_portals::test_admin_portal_framework_approval_and_reconciliation | Isolated backend regression; 4.387s |
| PASS | tests.test_postgres_integration::test_postgres_end_to_end_signup_generate_and_market_trends | Isolated backend regression; 0.574s |
| PASS | tests.test_postgres_integration::test_postgres_global_identity_reservation_rejects_company_conflict | Isolated backend regression; 0.067s |
| PASS | tests.test_provider_generation_safety::test_env_precedence_and_working_directory | Isolated backend regression; 0.006s |
| PASS | tests.test_provider_generation_safety::test_openrouter_explicit_overrides | Isolated backend regression; 0.001s |
| PASS | tests.test_provider_generation_safety::test_provider_failures_never_fake_success[401] | Isolated backend regression; 0.001s |
| PASS | tests.test_provider_generation_safety::test_provider_failures_never_fake_success[402] | Isolated backend regression; 0.001s |
| PASS | tests.test_provider_generation_safety::test_provider_failures_never_fake_success[403] | Isolated backend regression; 0.001s |
| PASS | tests.test_provider_generation_safety::test_provider_failures_never_fake_success[404] | Isolated backend regression; 0.001s |
| PASS | tests.test_provider_generation_safety::test_provider_failures_never_fake_success[429] | Isolated backend regression; 0.001s |
| PASS | tests.test_provider_generation_safety::test_provider_failures_never_fake_success[500] | Isolated backend regression; 0.001s |
| PASS | tests.test_provider_generation_safety::test_provider_failures_never_fake_success[503] | Isolated backend regression; 0.001s |
| PASS | tests.test_provider_generation_safety::test_online_adapter_supplies_evidence_and_parses_response | Isolated backend regression; 0.001s |
| PASS | tests.test_provider_generation_safety::test_unknown_role_without_evidence_is_an_unverified_draft | Isolated backend regression; 1.045s |
| PASS | tests.test_provider_generation_safety::test_unknown_role_offline_clear_error | Isolated backend regression; 1.376s |
| PASS | tests.test_provider_generation_safety::test_missing_credentials_clear_error | Isolated backend regression; 1.024s |
| PASS | tests.test_provider_generation_safety::test_catalog_precedes_provider_and_never_fabricates_statistics | Isolated backend regression; 1.049s |
| PASS | tests.test_provider_generation_safety::test_manual_review_approve_retrieve_reject | Isolated backend regression; 1.088s |
| PASS | tests.test_provider_generation_safety::test_manual_submission_requires_evidence | Isolated backend regression; 1.375s |
| PASS | tests.test_provider_generation_safety::test_unapproved_or_wrong_canonical_publication_not_reused | Isolated backend regression; 1.076s |
| PASS | tests.test_provider_generation_safety::test_evidence_backed_online_generation_and_unsupported_skill_rejection[False] | Isolated backend regression; 1.035s |
| PASS | tests.test_provider_generation_safety::test_evidence_backed_online_generation_and_unsupported_skill_rejection[True] | Isolated backend regression; 1.034s |
| PASS | tests.test_provider_generation_safety::test_tenant_owned_publication_does_not_leak | Isolated backend regression; 1.450s |
| PASS | tests.test_provider_generation_safety::test_publication_context_filters_do_not_reuse_wrong_variant | Isolated backend regression; 1.068s |
| PASS | tests.test_real_smtp_delivery::test_real_wire_smtp_transmission | Isolated backend regression; 0.334s |
| PASS | tests.test_role_abbreviation_canonical::test_cfo_canonical_expansion | Isolated backend regression; 0.089s |
| PASS | tests.test_role_abbreviation_canonical::test_pm_multiple_choice_clarification | Isolated backend regression; 0.008s |
| PASS | tests.test_role_abbreviation_canonical::test_auditor_specialization_selection | Isolated backend regression; 0.012s |
| PASS | tests.test_role_abbreviation_canonical::test_case_insensitive_matching | Isolated backend regression; 0.072s |
| PASS | tests.test_role_abbreviation_canonical::test_typographical_variations | Isolated backend regression; 0.021s |
| PASS | tests.test_role_abbreviation_canonical::test_correct_domain_and_seniority | Isolated backend regression; 0.024s |
| PASS | tests.test_role_abbreviation_canonical::test_canonical_title_consistency_in_ui_and_exports | Isolated backend regression; 0.025s |
| PASS | tests.test_role_abbreviation_canonical::test_no_generic_temporary_framework_before_resolution | Isolated backend regression; 0.047s |
| PASS | tests.test_role_abbreviation_canonical::test_expanded_search_returns_clarification_and_resolution | Isolated backend regression; 0.031s |
| PASS | tests.test_role_abbreviation_canonical::test_p0_1_software_developer_resolves_to_can_eng_sde | Isolated backend regression; 0.017s |
| PASS | tests.test_role_intelligence::test_all_16_target_roles_generate_role_specific_skills | Isolated backend regression; 0.001s |
| PASS | tests.test_role_intelligence::test_full_stack_specialization_decomposition | Isolated backend regression; 0.000s |
| PASS | tests.test_role_intelligence::test_animator_specialization_decomposition | Isolated backend regression; 0.000s |
| PASS | tests.test_role_intelligence::test_unlisted_offline_roles_fail_clearly_without_inventing_competencies | Isolated backend regression; 0.000s |
| PASS | tests.test_rsf_import_acceptance::test_alias_columns_missing_fields_preview_idempotency_and_partial_import | Isolated backend regression; 1.035s |
| PASS | tests.test_rsf_import_acceptance::test_excel_blank_header_does_not_shift_cells_and_duplicate_headers_fail | Isolated backend regression; 0.010s |
| PASS | tests.test_rsf_import_acceptance::test_fatal_confirmation_rolls_back_postings_and_batch_status | Isolated backend regression; 1.083s |
| PASS | tests.test_rsf_import_acceptance::test_mapping_import_creates_scoped_review_proposal_without_publishing | Isolated backend regression; 1.417s |
| PASS | tests.test_rsf_import_acceptance::test_mapping_import_publishes_only_after_review_and_rollback_is_then_blocked | Isolated backend regression; 1.027s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[SR Python Dev-Senior Python Developer] | Isolated backend regression; 1.012s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[Sr. Python Dev-Senior Python Developer] | Isolated backend regression; 0.006s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[Senior Python Developer-Senior Python Developer] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[sr python developer-Senior Python Developer] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[JR Java Dev-Junior Java Developer] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[Jr. Java Developer-Junior Java Developer] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[Jr. SDE-Junior Software Development Engineer] | Isolated backend regression; 0.006s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[junior sde-Junior Software Development Engineer] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[SDE 1-Software Development Engineer I] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[SDE I-Software Development Engineer I] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[SDE II-Software Development Engineer II] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[sde 2-Software Development Engineer II] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[sde1-Software Development Engineer I] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[sde-2-Software Development Engineer II] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[Fullstack Dev-Full Stack Developer] | Isolated backend regression; 0.003s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[Full Stack Engineer-Full Stack Developer] | Isolated backend regression; 0.003s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[full stack dev-Full Stack Developer] | Isolated backend regression; 0.003s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[FULLSTACK DEVELOPER-Full Stack Developer] | Isolated backend regression; 0.003s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[SWE-Software Engineer] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[software eng-Software Engineer] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[QA Automation-QA Automation Engineer] | Isolated backend regression; 0.003s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[qa automation eng-QA Automation Engineer] | Isolated backend regression; 0.003s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[AI/ML Engineer-AI/ML Engineer] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[ai / ml engineer-AI/ML Engineer] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[HRBP-Human Resources Business Partner] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[hr business partner-Human Resources Business Partner] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[CFO-Chief Financial Officer] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[c.f.o.-Chief Financial Officer] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[cf0-Chief Financial Officer] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[chief finacial officer-Chief Financial Officer] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[CTO-Chief Technology Officer] | Isolated backend regression; 0.006s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[c.t.o.-Chief Technology Officer] | Isolated backend regression; 0.006s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[CEO-Chief Executive Officer] | Isolated backend regression; 0.006s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[c.e.o.-Chief Executive Officer] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[CHRO-Chief Human Resources Officer] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[CA-Chartered Accountant] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[chartered accountant-Chartered Accountant] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[Python Developer-Python Developer] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[python developer-Python Developer] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[PYTHON DEVELOPER-Python Developer] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[Junior Python Developer-Junior Python Developer] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[jr python dev-Junior Python Developer] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[Fresher Python Developer-Fresher Python Developer] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[fresher java dev-Fresher Java Developer] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[Sr. Java Dev-Senior Java Developer] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[Senior SWE-Senior Software Engineer] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[Electrical Engineer-Electrical Engineer] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[video editor-Video Editor] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[Financial Data Analyst-Financial Data Analyst] | Isolated backend regression; 0.004s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_persisted_canonical_identity[Clinical Data Analyst-Clinical Data Analyst] | Isolated backend regression; 0.004s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_seniority_alone_requests_role_context[SR] | Isolated backend regression; 0.001s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_seniority_alone_requests_role_context[Sr.] | Isolated backend regression; 0.001s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_seniority_alone_requests_role_context[Senior] | Isolated backend regression; 0.001s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_seniority_alone_requests_role_context[JR] | Isolated backend regression; 0.001s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_seniority_alone_requests_role_context[Jr.] | Isolated backend regression; 0.001s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_seniority_alone_requests_role_context[fresher] | Isolated backend regression; 0.001s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_ambiguity_candidates_have_database_records[PM] | Isolated backend regression; 0.004s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_ambiguity_candidates_have_database_records[Auditor] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_ambiguity_candidates_have_database_records[engineer] | Isolated backend regression; 0.013s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_no_records_created_for_unknown_query[xqzv_739_unknown] | Isolated backend regression; 0.007s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_no_records_created_for_unknown_query[SR xqzv_unknown] | Isolated backend regression; 0.006s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_no_records_created_for_unknown_query[CHRO unknown xyz] | Isolated backend regression; 0.005s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_no_records_created_for_unknown_query[Senior imaginary occupation 555] | Isolated backend regression; 0.006s |
| PASS | tests.test_rsf_taxonomy_acceptance::test_sde_grades_have_distinct_immutable_records | Isolated backend regression; 0.011s |
| PASS | tests.test_search_synonyms::test_synonym_expansion_and_word_boundaries | Isolated backend regression; 0.001s |
| PASS | tests.test_search_synonyms::test_role_search_api_expands_abbreviations_across_roles_and_skills | Isolated backend regression; 4.152s |
| PASS | tests.test_search_synonyms::test_org_portal_search_supports_abbreviations_and_skill_names | Isolated backend regression; 0.295s |
| PASS | tests.test_search_synonyms::test_non_it_roles_search_suggestions_typos_and_generation | Isolated backend regression; 0.136s |
| PASS | tests.test_search_synonyms::test_clean_and_correct_role_title_and_typo_resolution | Isolated backend regression; 0.020s |
| PASS | tests.test_skill_id_resolution::test_resolution_covers_normalized_alias_archived_scope_and_review | Isolated backend regression; 4.988s |
| PASS | tests.test_skill_id_resolution::test_backend_reservation_blocks_second_equivalent_creation_and_preserves_history | Isolated backend regression; 4.119s |
| PASS | tests.test_skill_id_resolution::test_form_options_relationships_and_structured_validation_are_server_enforced | Isolated backend regression; 4.122s |
| PASS | tests.test_skill_intelligence_regressions::test_latest_verified_result_can_lower_previous_level | Isolated backend regression; 0.000s |
| PASS | tests.test_skill_intelligence_regressions::test_claim_future_and_other_tenant_cannot_replace_validation | Isolated backend regression; 0.000s |
| PASS | tests.test_skill_intelligence_regressions::test_capital_allocation_l4_requirement_met | Isolated backend regression; 0.000s |
| PASS | tests.test_skill_intelligence_regressions::test_l1_to_l4_skips_demonstrated_foundation | Isolated backend regression; 0.000s |
| PASS | tests.test_skill_intelligence_regressions::test_claim_is_not_assessment | Isolated backend regression; 0.000s |
| PASS | tests.test_skill_intelligence_regressions::test_exact_taxonomy_name_beats_related_technology | Isolated backend regression; 0.000s |
| PASS | tests.test_skill_intelligence_regressions::test_reviewed_alias_and_ambiguous_name | Isolated backend regression; 0.000s |
| PASS | tests.test_skill_intelligence_regressions::test_unknown_skill_is_flagged | Isolated backend regression; 0.000s |
| PASS | tests.test_skill_intelligence_regressions::test_ai_duplicate_cannot_raise_official_requirement | Isolated backend regression; 0.000s |
| PASS | tests.test_skill_intelligence_regressions::test_market_evidence_does_not_approve_ai_requirement | Isolated backend regression; 0.000s |
| PASS | tests.test_skill_intelligence_regressions::test_milestones_require_stored_descriptors | Isolated backend regression; 0.000s |
| PASS | tests.test_skill_intelligence_regressions::test_url_references_are_never_fetched_and_unsafe_urls_rejected | Isolated backend regression; 0.001s |
| PASS | tests.test_skill_intelligence_regressions::test_docx_cv_limits_and_text_extraction | Isolated backend regression; 0.003s |
| PASS | tests.test_skill_intelligence_regressions::test_manager_cannot_access_another_team | Isolated backend regression; 0.000s |
| PASS | tests.test_skill_intelligence_regressions::test_cv_preview_api_requires_consent_and_returns_unverified_claims | Isolated backend regression; 0.014s |
| PASS | tests.test_skill_intelligence_regressions::test_cv_related_technology_is_not_a_canonical_alias | Isolated backend regression; 0.001s |
| PASS | tests.test_skill_library::test_library_counts_archive_history_and_scope | Isolated backend regression; 4.531s |
| PASS | tests.test_skill_library::test_library_permissions_company_edit_and_version_history | Isolated backend regression; 4.492s |
| PASS | tests.test_skill_library::test_library_archive_restore_preserves_skill_and_history | Isolated backend regression; 4.463s |
| PASS | tests.test_skill_library_import::test_atomic_csv_excel_import_alias_search_and_company_isolation | Isolated backend regression; 0.217s |
| PASS | tests.test_universal_occupation_intelligence::test_15_occupational_domains_seeding_and_hierarchy | Isolated backend regression; 0.149s |
| PASS | tests.test_universal_occupation_intelligence::test_universal_title_disentangler_dimensions | Isolated backend regression; 0.008s |
| PASS | tests.test_universal_occupation_intelligence::test_seniority_invariance_rules | Isolated backend regression; 0.007s |
| PASS | tests.test_universal_occupation_intelligence::test_contextual_abbreviation_disambiguation | Isolated backend regression; 0.003s |
| PASS | tests.test_universal_occupation_intelligence::test_multi_directional_career_progression | Isolated backend regression; 0.002s |
| PASS | tests.test_universal_occupation_intelligence::test_universal_api_endpoints | Isolated backend regression; 0.174s |
| PASS | tests.test_universal_occupation_intelligence::test_search_precision_and_recall_across_15_domains | Isolated backend regression; 0.560s |
| PASS | tests.test_v041_hardening_and_dashboards::test_migration_0008_foreign_keys_and_hardening | Isolated backend regression; 0.060s |
| PASS | tests.test_v041_hardening_and_dashboards::test_manager_dashboard_team_scoping_and_isolation | Isolated backend regression; 0.303s |
| PASS | tests.test_v041_hardening_and_dashboards::test_daily_task_queue_execution_and_reschedule | Isolated backend regression; 0.395s |
| PASS | tests.test_v041_hardening_and_dashboards::test_streak_dashboard_and_365_day_heatmap_data | Isolated backend regression; 0.020s |
| PASS | tests.test_v050_assessment_management::test_assessment_creation_and_question_mapping | Isolated backend regression; 0.061s |
| PASS | tests.test_v050_assessment_management::test_scheduling_attempt_limits_and_assignments | Isolated backend regression; 0.037s |
| PASS | tests.test_v050_assessment_management::test_attempt_lifecycle_auto_grading_and_answer_protection | Isolated backend regression; 0.525s |
| PASS | tests.test_v050_assessment_management::test_manager_evaluation_for_manual_assessment | Isolated backend regression; 0.091s |
| PASS | tests.test_v050_assessment_management::test_verified_proficiency_never_downgraded_by_failed_attempt | Isolated backend regression; 0.067s |
| PASS | tests.test_v050_assessment_management::test_tenant_isolation_and_rbac | Isolated backend regression; 0.012s |
| PASS | tests.test_v050_assessment_management::test_duplicate_submission_prevention | Isolated backend regression; 0.070s |
| PASS | tests.test_v050_assessment_management::test_attempt_expiration_and_timeout_enforcement | Isolated backend regression; 0.050s |
| PASS | tests.test_v050_assessment_management::test_active_attempt_deduplication_and_concurrency | Isolated backend regression; 0.046s |
| PASS | tests.test_v050_assessment_management::test_p0_4_timezone_aware_duration_calculation_sqlite | Isolated backend regression; 0.059s |
| PASS | tests.test_v060_competency_validation::test_cv_skill_extraction_and_taxonomy_normalization | Isolated backend regression; 0.023s |
| PASS | tests.test_v060_competency_validation::test_false_or_unsupported_skill_claims_handling | Isolated backend regression; 0.565s |
| PASS | tests.test_v060_competency_validation::test_hr_employment_verification_does_not_certify_technical_skills | Isolated backend regression; 0.562s |
| PASS | tests.test_v060_competency_validation::test_diagnostic_generation_10_questions_and_adaptive_level | Isolated backend regression; 0.569s |
| PASS | tests.test_v060_competency_validation::test_diagnostic_80_percent_pass_threshold_per_skill | Isolated backend regression; 0.588s |
| PASS | tests.test_v060_competency_validation::test_prerequisite_competency_coverage_on_pass | Isolated backend regression; 0.566s |
| PASS | tests.test_v060_competency_validation::test_failure_offers_lower_diagnostic_and_foundation_learning | Isolated backend regression; 0.559s |
| PASS | tests.test_v060_competency_validation::test_existing_higher_proficiency_protection_anti_degradation | Isolated backend regression; 0.566s |
| PASS | tests.test_v060_competency_validation::test_experience_aware_role_gaps_and_roadmap_generation | Isolated backend regression; 0.606s |
| PASS | tests.test_v060_competency_validation::test_tenant_isolation_and_rbac_validation_engine | Isolated backend regression; 1.080s |
| PASS | tests.test_workforce_intelligence::test_workforce_intelligence_summary_active_only | Isolated backend regression; 0.172s |
| PASS | tests.test_workforce_intelligence::test_privacy_suppression_under_min_group_size | Isolated backend regression; 0.075s |
| PASS | tests.test_workforce_intelligence::test_skill_coverage_heatmap_and_risk_bands | Isolated backend regression; 0.003s |
| PASS | tests.test_workforce_intelligence::test_mobility_pipeline_and_no_pipeline_detection | Isolated backend regression; 0.031s |
| PASS | tests.test_workforce_intelligence::test_workforce_intelligence_api_endpoints_and_tenant_isolation | Isolated backend regression; 0.098s |

## Browser

8 PASS, 0 FAIL, 0 skipped. Includes an actual local-model foreman request and actual review rejection in an isolated test database. The separate manual-error UI test explicitly mocks its failure/submission transport.

Evidence: [Playwright JSON](browser.json).

| Result | Test | Evidence |
|---|---|---|
| PASS | signup, supported template, approved role framework and authenticated export | Playwright 6.10s; isolated backend |
| PASS | organization portal: skill trend filter, archived-on-request, and gap analysis | Playwright 2.12s; isolated backend |
| PASS | forgot password flow updates user password and signs in cleanly | Playwright 2.99s; isolated backend |
| PASS | interactive tutorial tour guides user through key functionalities with skip option | Playwright 1.30s; isolated backend |
| PASS | unavailable generation offers a manual framework with supporting references | Playwright 0.76s; isolated backend |
| PASS | foreman clarifies before real local inference and displays the unverified draft | Playwright 14.73s; isolated backend |
| PASS | admin reviews route exposes all decisions and rejection keeps a fixture unpublished | Playwright 1.79s; isolated backend |
| PASS | CFO expansion, PM ambiguity clarification, and Auditor specialization workflows | Playwright 3.42s; isolated backend |

## Real HTTP and record-preservation checks

Evidence: [live API and persistence checks](live.json), [real failure/no-key probes](failure-probes.json). The draft checks invoked the installed CPU Ollama model rather than a stub or a canned response. New application-database drafts were left pending; existing approvals, mappings, skills, roles, assessments, and prior framework rows were not changed.

| Result | Test | Evidence |
|---|---|---|
| PASS | installed_model | live.json / checks / installed_model |
| PASS | real_minimal_invocation | live.json / checks / real_minimal_invocation; 0.14s |
| PASS | safe_diagnostic | live.json / checks / safe_diagnostic |
| PASS | foreman_ambiguity | live.json / checks / foreman_ambiguity |
| PASS | existing_approved_framework | live.json / checks / existing_approved_framework; 0.13s; FW-R001-F448F9; 12 competencies |
| PASS | disambiguated_foreman | live.json / checks / disambiguated_foreman; 17.75s; TEMP-FW-56F690; 5 competencies |
| PASS | disambiguated_foreman_persistence | live.json / checks / disambiguated_foreman_persistence |
| PASS | disambiguated_foreman_review_queue | live.json / checks / disambiguated_foreman_review_queue |
| PASS | unknown_role_draft | live.json / checks / unknown_role_draft; 17.81s; TEMP-FW-D53397; 5 competencies |
| PASS | unknown_role_draft_persistence | live.json / checks / unknown_role_draft_persistence |
| PASS | unknown_role_draft_review_queue | live.json / checks / unknown_role_draft_review_queue |
| PASS | existing_records_unchanged | live.json / checks / existing_records_unchanged |
| PASS | real_connection_refused | failure-probes.json / real_connection_refused |
| PASS | real_missing_model | failure-probes.json / real_missing_model |
| PASS | real_minimal_without_credentials | failure-probes.json / real_minimal_without_credentials |

## Other checks

| Result | Test | Evidence |
|---|---|---|
| PASS | Frontend typecheck | [typecheck.txt](typecheck.txt); `tsc --noEmit` exited 0 |
| PASS | Frontend production build | [build.txt](build.txt); Next.js build completed, including `/admin/reviews` |
| PASS | Generated API types | [api-types.txt](api-types.txt); OpenAPI generation completed |
| PASS | Python compilation | `python -m compileall -q backend/app backend/scripts/verify_ollama_remediation.py backend/scripts/verify_ollama_failures.py` exited 0 |
| PASS | Final dedicated local regression | [final-local-tests.txt](final-local-tests.txt); 24 tests passed |

`initial-targeted.txt` and `initial-local-output.json` record investigation, including the initial rejected array wrapper. `backend.xml` records an earlier successful full run (387 passed). `backend-final.txt` was stopped after the empty-header probe exposed another bug. The final acceptance sources are `backend-acceptance.xml`, `browser.json`, `live.json`, and `failure-probes.json`.
