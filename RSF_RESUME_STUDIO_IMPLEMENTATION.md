# RSF Resume Studio Implementation

## Full Integration & End-to-End Flows
- **Frontend Route**: `/resume-studio` (`frontend/src/app/resume-studio/page.tsx`) wrapped in `Suspense`, wired into `ApplicationShell.tsx` navigation, `/career-intelligence`, `/me`, `/org/gaps/[employeeId]/[roleId]`, and `/assessments/[attemptUid]/result`.
- **Three Creation Methods Verified in Browser**:
  1. Auto-fill from existing uploaded CV (`creation_method: "cv_upload"` + extraction selector)
  2. Auto-fill from RSF profile (`creation_method: "profile_autofill"`)
  3. Create manually from scratch (`creation_method: "scratch"`)
- **Fresher & Experienced Tracks**: Separate guided sections, undo/redo, section reordering, auto-save, multi-versioning (`parent_version_id`), finalization lock (`409` overwrite guard unless explicitly confirmed), authenticated Blob downloads for **PDF** and **DOCX**, and cross-tenant isolation (`403` for non-owners).
- **Continuous Career Loop**: Passing an assessment on `/assessments/[attemptUid]/result` offers **"Refresh Resume"** (`/resume-studio?refreshFromProfile=1`) and **"Refresh Recommendations"** (`/career-intelligence`) without automatically overwriting finalized resumes.

## Screenshots & Verification
- Fresher Resume Studio: `backend/docs/audit-evidence/fresher-resume-studio.png`
- Experienced Resume Studio (Finalized + A4 Preview): `backend/docs/audit-evidence/resume-studio-experienced.png`
- PDF & DOCX parser round-trip verified in `test_pdf_and_docx_export_roundtrip_readable_by_parsers`.
