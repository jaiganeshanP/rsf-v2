# Provider and framework generation repair — 19 November 2026

Status: code changes and automated regressions verified; online-provider verification remains incomplete. Live Gemini generation is blocked by OpenRouter HTTP 402 (insufficient credits). Successful credential authentication is not successful model inference.

## Findings and changes

- Both root `.env` and `backend/.env` selected `ollama`, `http://127.0.0.1:11434/v1`, and `qwen2.5:1.5b` at inspection. They also contained OpenRouter configuration. No process-level AI environment overrides were present. No API listener was running at port 8000 at inspection, so the historical error cannot be attributed to an inspected running process. The source default remains explicit offline `stub`; unknown provider names now produce a configuration error instead of silently selecting it.
- `Settings` already loads absolute root `.env`, then backend `.env`, independently of the working directory. Explicit Settings constructor values take precedence over process environment, which takes precedence over backend `.env`, then root `.env`, then defaults. Cached settings require a backend restart after environment changes.
- Both active environment files now select `openrouter`, `https://openrouter.ai/api/v1`, and `google/gemini-2.5-flash`, preserving their existing credentials and database configuration. The existing OpenAI-compatible adapter is used. Generic `AI_BASE_URL` and `AI_MODEL` overrides now take precedence consistently. OpenRouter credential precedence is `OPENROUTER_API_KEY`, `AI_API_KEY`, then `OPENAI_API_KEY`.
- A misleading helper converted an HTTP 402 response into an apparent successful minimal response by checking credentials separately and returning synthetic response text. Removed that behavior. Upstream authentication, payment, quota, model, connection, timeout, and invalid-output failures remain explicit. Diagnostics say `configured`, rather than claiming a live provider is ready without invoking it.
- Reuse of published frameworks now requires a matching Approved database approval record, canonical role identity (with title matching for legacy records without an ID), tenant visibility, and supplied industry/domain/geography/experience/seniority context. Seniority-prefixed titles are matched consistently. Approved snapshots are not rewritten or augmented with draft skills during generation requests.
- Anonymous search, role resolution, and generation now consistently use public catalog scope. An explicit `OFFICIAL-*` selection cannot bypass tenant permissions. Shared approved publications containing tenant mapping provenance are excluded from anonymous generation.
- Generation selects an existing approved publication first, then verified KB mappings/configured stack skills/exact curated occupational catalogs. Curated catalog entries are drafts, not database-approved publications. Where AI assistance is needed, reliable role-specific posting evidence supplies an explicit skill allowlist. Unsupported or empty AI proposals are rejected. Industry fallback is disabled for generation evidence; market statistics remain unavailable when the required sample is absent. Existing synthetic posting exclusions are preserved.
- Offline and missing-evidence cases offer manual review. `POST /api/v1/frameworks/manual-review` accepts user-authored competencies, proficiency levels, definitions, and supporting references. It persists a draft in the existing GeneratedFramework/ValidatedRoleSkill approval workflow; no AI, market statistics, or new schema is required. References are labeled unverified and retained for administrator review. The generator error panel exposes this submission form.
- Approval checks existing reviewer permissions, updates both JSON and persisted skill validation state, and publishes only nonempty frameworks. Rejection removes approval and returns skills to review. Existing role permissions were not expanded.
- Draft labels no longer claim that all suggestions came from verified market intelligence.
- Removed a credential embedded in `.env.example`, replaced it with blank placeholders, and removed contradictory duplicate provider settings. Rotate the previously embedded key.

## Automated evidence

- PASS: full backend regression, 366 passed; 2 gated live checks are NOT VERIFIED.
- PASS: all 6 relevant Playwright browser tests.
- PASS: frontend TypeScript and Python compile checks.
- Every individual test is listed as PASS, FAIL, or NOT VERIFIED in [TEST-RESULTS.md](TEST-RESULTS.md), with links to JUnit, browser, and live evidence.

## Live evidence

See [live-verification.json](live-verification.json).

- PASS: real authenticated `POST /api/v1/frameworks/generate` for Financial Data Analyst, `OFFICIAL-R001`, HTTP 200, 12 competencies, existing approved framework `FW-R001-F448F9`.
- PASS: real authenticated generation for Chief Financial Officer, `CAN-FIN-CFO`, HTTP 200, 10 competencies, existing approved framework `TEMP-FW-D7683F`.
- FAIL: real minimal Gemini invocation, upstream HTTP 402.
- FAIL: real AI framework generation through the configured adapter, upstream payment failure returned as HTTP 503 with an actionable manual-review option.
- PASS: OpenRouter model catalogue returned HTTP 200 and lists `google/gemini-2.5-flash`.
- NOT VERIFIED: successful live Gemini inference and AI-generated framework contents. The account must have usable credits before this can pass. Catalogue availability is verified; successful inference and provider routing remain unverified.
- PASS: five existing published frameworks have matching Approved database records. The complete approval audit is in the JSON evidence.
- PASS: full-row table digests and counts before and after the live requests match for mappings (278), assessment attempts (22), skills (65), roles (36), and generated frameworks (662). No application database migration, reset, reseed, or deletion was performed. Regression fixtures use newly created test databases.

The successful framework requests above used real approved publications. They do not demonstrate successful Gemini inference.

## Reproduction

```sh
# Full deterministic backend suite: creates and seeds a fresh isolated test database.
cd backend
PYTHONPATH=. ../.venv/bin/python scripts/run_audit_regression.py

# Live checks: uses the configured application database and authenticated existing admin.
# Reuses existing approved frameworks; writes only redacted evidence files.
cd ..
PYTHONPATH=backend .venv/bin/python backend/scripts/verify_provider_generation.py

npm --prefix frontend run typecheck
```

Browser regressions require local backend/frontend servers. During verification the backend was pointed at an isolated test database, and test password delivery was enabled only for that backend. Browser test fixtures and mocked responses are not treated as real market evidence.

After adding usable OpenRouter credits or updating the key in `backend/.env`, restart the backend and rerun live verification. `RUN_LIVE_AI_TESTS=1` also enables the explicitly gated live pytest checks. No API keys should be placed in examples, reports, screenshots, command arguments, or frontend configuration.
