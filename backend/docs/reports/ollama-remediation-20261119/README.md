# Architecture audit and local Ollama remediation — 19 November 2026

Implementation and verification complete: 390 backend tests passed, 2 gated live-only pytest checks were skipped, and all 8 browser tests passed. Typechecking, production build, real local inference, persistence, error probes, and existing-record integrity checks passed. See [TEST-RESULTS.md](TEST-RESULTS.md) for every test and its evidence.

## Audit reconciliation

The pasted audit describes an earlier revision. At the start of this task, both environment files selected OpenRouter, not Ollama. Ollama 0.40.16 and `qwen2.5:1.5b` were installed, but the local server was not listening. Ollama resolution, foreman candidates, ambiguity checking for unlisted roles, and removal of generator-to-stub error masking were already present from prior work.

The current gaps were an evidence allowlist that rejected every unknown-role request before inference, generic HTTP error types, local configuration precedence, permissive proficiency coercion, missing `/admin/reviews` routing/rejection controls, and small-model JSON reliability. A real no-key probe also found that an empty `Authorization: Bearer ` header failed HTTP validation before Ollama could return a model error.

## Implemented flow

1. The frontend submits the title, selected canonical ID, original query, and context to `POST /api/v1/frameworks/generate`.
2. Canonical resolution treats generic foreman titles as ambiguous before broad occupation records can select one industry. The API returns four choices: Construction, Manufacturing, Electrical/Utilities, and Warehouse/Logistics. No provider is invoked at this point.
3. Industry/domain context or a selected `CAN-AMB-FOREMAN-*` ID resolves the occupation consistently. Selected IDs also work when the frontend submits the full chosen title rather than the original word `foreman`.
4. Existing Approved publications and verified KB mappings retain priority. Exact curated catalogs remain reviewable drafts. An existing approved Construction Foreman publication is reused rather than regenerated merely to exercise the model.
5. If generation is required, the service retrieves matching role-specific posting evidence and up to three visible Approved publications in the same domain or industry. Related publications supply terminology only; they do not become evidence for the requested role. Tenant and anonymous visibility rules apply to this context.
6. Authorized AI may propose competencies for an identifiable unknown occupation even when verified role evidence is unavailable. Such responses carry `validation.codes` containing `unknown_role` and/or `insufficient_evidence`, plus an explicit review warning. Nonsensical occupations or unusable output are rejected. If role-specific evidence supplies an allowlist, proposals outside it are rejected.
7. Local inference requests five concise skills, JSON-object output, at most 512 output tokens, one attempt, and a 120-second timeout in the active environment. A one-element array wrapper can be normalized; arbitrary malformed output is not accepted.
8. Pydantic requires skills, nonblank names/definitions, and proficiency integers 1–5 without out-of-range clamping. Level labels are made consistent with the numeric value. Unsupported model metadata is discarded; obvious invented URL, numeric posting-count, percentage, and approval claims in competency text are rejected. Model-written assumptions are not used as provenance. Duplicate/invalid skills cannot reduce a local draft below five competencies unnoticed.
9. The API persists `generated_frameworks` and `validated_role_skills` with no approval, `source_mode=llm_fallback`, `origin=llm_suggested`, and `validation_status=Needs Review`. Market counts, percentages, confidence, and trends come only from accepted database postings. Without evidence, those values remain absent/null; no postings are fabricated.
10. `/admin/reviews` exposes the existing approval portal, now with Approve, Reject, and Request Changes controls. Existing `approval:write` permissions remain required; role permissions were not expanded. The stock `hr_admin` role does not gain global approval access. Approval publication remains an explicit authorized administrator action.

## Provider configuration and errors

Root `.env` and `backend/.env` now consistently select local Ollama. Existing cloud credentials are preserved without printing them. `.env.example` documents the local default and an explicit OpenRouter alternative.

- Provider: `ollama`
- Endpoint: `http://127.0.0.1:11434/v1`
- Model: `qwen2.5:1.5b`
- Timeout: 120 seconds
- Attempts: 1
- Output cap: 512 tokens

For dedicated `ollama`, `local`, and `localai` providers, `OLLAMA_BASE_URL`, `OLLAMA_MODEL`, and `OLLAMA_API_KEY` take precedence over generic cloud settings. Local requests require no cloud secret; an empty key omits the Authorization header. [Ollama's local OpenAI-compatible API documentation](https://docs.ollama.com/api/openai-compatibility) documents the same local authentication behavior.

HTTP problem responses retain trace IDs and human-readable detail, with an additional machine-readable `code` and corresponding `type`:

| Code | Behavior |
|---|---|
| `ai_unavailable` | Connection refusal, timeout, or provider failure; never substituted with an offline-template error |
| `model_unavailable` | Upstream model 404; local model-install troubleshooting supplied |
| `invalid_model_output` | Invalid JSON/schema, forbidden evidence claims, or fewer than five distinct usable local competencies |
| `missing_credentials` | Cloud secret missing; local providers exempt |
| `ai_authentication_failed` | Cloud credentials/permissions rejected |
| `ai_payment_required` | Upstream credits unavailable |
| `ai_rate_limited` | Upstream quota/rate limit |
| `missing_template` | Explicitly configured offline provider lacks a template; manual submission remains available |
| `provider_configuration_invalid` | Unknown configured provider name |
| `unknown_role` | Unknown occupation draft flag; an error if no usable occupation/skills can be proposed |
| `insufficient_evidence` | Unverified draft flag, or rejection of unsupported additions to an evidence allowlist |
| `ambiguous_role` | Clarification response type; no framework or AI call yet |

Diagnostics report `configured` when configuration is present; this is not a fabricated runtime health claim. Real inference is verified separately below.

## Real verification

[Live checks](live.json) and [real error probes](failure-probes.json) contain the exact responses, persisted IDs, timings, and integrity evidence.

- PASS: cached model present and a real minimal inference returned `OK`.
- PASS: `foreman` without context returned exactly four clarification choices.
- PASS: Financial Data Analyst reused its approved framework, HTTP 200, 12 competencies.
- PASS: `foreman` + Industrial Manufacturing invoked actual CPU Ollama, HTTP 200, five competencies, 17.75 seconds; persisted as `TEMP-FW-56F690` with `CAN-AMB-FOREMAN-MFG` and no approval.
- PASS: Subsea Acoustic Calibration Specialist invoked actual CPU Ollama, HTTP 200, five competencies, 17.81 seconds; persisted as `TEMP-FW-D53397` with `unknown_role` and `insufficient_evidence` flags and no approval.
- PASS: both real drafts have five persisted `Needs Review` skill rows and appear as Pending in the authorized admin review queue.
- PASS: real unreachable-service and nonexistent-model probes return distinct expected machine codes and HTTP 503, without an offline-provider message.
- PASS: real local inference with an empty API key succeeds after omitting the empty bearer header.
- PASS: existing-row digests match for mappings, assessments, skills, roles, generated frameworks, validated skills, and approval records. The recorded successful run appended two pending frameworks and ten pending skill rows. Mappings (278), assessment attempts (22), skills (65), roles (36), and approvals (6) were unchanged. No existing framework or assessment was reset, reseeded, deleted, or approved by verification.

Browser checks use an isolated test database. They include real local inference through the frontend, the insufficient-evidence banner, and an actual rejection of a newly created test-only review fixture. No production draft was automatically approved.

## Validation and reproduction

The final acceptance run passed 390 tests with two gated live checks skipped. It includes three additional draft-integrity cases and the empty-header regression assertion. The separately executed live local checks passed. See [TEST-RESULTS.md](TEST-RESULTS.md) for final per-test status and source evidence.

```sh
# Installed model and local service (already running following this verification)
ollama list
ollama serve

# Full isolated backend regression
cd backend
AUDIT_JUNIT_PATH=../docs/reports/ollama-remediation-20261119/backend-acceptance.xml \
  PYTHONPATH=. ../.venv/bin/python scripts/run_audit_regression.py
cd ..

# Real checks: appends unapproved drafts; never approves or changes existing records
PYTHONPATH=backend .venv/bin/python backend/scripts/verify_ollama_remediation.py
# Real error/no-key probes: no database writes
PYTHONPATH=backend .venv/bin/python backend/scripts/verify_ollama_failures.py

npm --prefix frontend run typecheck
npm --prefix frontend run build
```

The temporary frontend and isolated browser backend were stopped after browser verification. Ollama remains available at port 11434. Restart any separately running backend after changing environment files because settings are cached per process.

This implementation produces reviewable AI proposals, not independently verified competency facts. Human validation remains mandatory when evidence is absent. No approval IDs or market evidence are invented.
