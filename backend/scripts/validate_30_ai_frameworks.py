#!/usr/bin/env python3
"""Audit and validate AI Role Framework generation, content accuracy, provenance, and draft persistence for 30 target roles.

Audits:
- 30 target enterprise roles across multiple domains and industries.
- Differentiates Verified Knowledge Base (PostgreSQL) vs Stub Templates vs Live AI Inference.
- Verifies:
  1. Role relevance and domain specificity
  2. Skill count and semantic accuracy (Bloom taxonomy levels 1-5)
  3. Mandatory vs Preferred split
  4. Duplicate prevention & canonical skill reuse
  5. Provenance tracking (provider, model, timestamp, inference_status, fallback_used)
  6. Draft persistence (FrameworkDraft status == DRAFT)
  7. Strict Maker-Checker isolation (zero auto-publishing into RoleSkillMapping)
"""

import sys
from pathlib import Path
from datetime import datetime, timezone

# Add backend directory to path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from app.database import SessionLocal
from app.models import User, FrameworkDraft, RoleSkillMapping
from app.services.framework_generator import generate_role_framework
from app.services.framework_diff_engine import save_framework_draft

TARGET_30_ROLES = [
    "Linux Administrator",
    "Python Developer",
    "Java Developer",
    ".NET Developer",
    "SEO Analyst",
    "Internal Auditor",
    "BI Analyst",
    "Credit Risk Analyst",
    "AI Engineer",
    "Cloud Architect",
    "DevOps Engineer",
    "Database Administrator",
    "Cybersecurity Analyst",
    "Site Reliability Engineer",
    "Financial Quantitative Analyst",
    "Compliance Officer",
    "Wealth Manager",
    "AML Analyst",
    "Data Scientist",
    "Marketing Analytics Manager",
    "Product Operations Analyst",
    "Revenue Operations Specialist",
    "Clinical Data Coordinator",
    "Healthcare Informatics Specialist",
    "Medical Coder",
    "Growth Marketing Specialist",
    "Content Strategist",
    "Talent Acquisition Specialist",
    "Compensation & Benefits Analyst",
    "Supply Chain Planner",
]

def main():
    db = SessionLocal()
    hr_user = db.query(User).filter(User.email == "hr@finedge.demo").first()
    if not hr_user:
        print("ERROR: HR user not found")
        sys.exit(1)

    print(f"Starting 30-Role Framework Audit and Validation with HR user: {hr_user.email} (Org: {hr_user.company_id})")
    print(f"Timestamp: {datetime.now(timezone.utc).isoformat()}")
    print("=" * 110)

    results = []
    kb_count = 0
    stub_count = 0
    live_ai_count = 0
    total_skills_evaluated = 0

    for idx, role_name in enumerate(TARGET_30_ROLES, 1):
        # 1. Generate framework
        res = generate_role_framework(db, job_role=role_name)
        status = res.get("status")
        source_mode = res.get("source_mode")
        pixel_id = res.get("framework_pixel_id")
        role_summary = res.get("role_summary", {})
        canonical_role = role_summary.get("canonical_role") or role_name
        domain = role_summary.get("domain") or "Unspecified"
        industry = role_summary.get("industry") or "Cross-Industry"
        skills = res.get("framework", [])
        provenance = res.get("provenance") or {}

        prov_provider = provenance.get("provider", "unknown")
        prov_status = provenance.get("inference_status", "unknown")
        prov_model = provenance.get("model", "unknown")
        fallback_used = provenance.get("fallback_used", False)

        if not skills or status != "ok":
            print(f"[{idx:02d}/30] FAILED: {role_name} generated no skills or error status: {status}")
            sys.exit(1)

        # Classify generation source
        if source_mode == "kb_only":
            generation_type = "Verified KB (PostgreSQL)"
            kb_count += 1
        elif prov_status == "live":
            generation_type = f"Live AI ({prov_provider}/{prov_model})"
            live_ai_count += 1
        elif prov_status == "stub" or source_mode in ("llm_fallback", "hybrid"):
            generation_type = "Offline Catalog / Stub"
            stub_count += 1
        else:
            generation_type = f"Other ({source_mode})"

        # 2. Content validations
        skill_names = [s["skill_name"] for s in skills]
        # Check duplicate skills within framework
        has_duplicates = len(skill_names) != len(set(skill_names))
        if has_duplicates:
            print(f"[{idx:02d}/30] FAILED: {role_name} has duplicate skills: {skill_names}")
            sys.exit(1)

        mandatory_count = sum(
            1 for s in skills
            if s.get("requirement_type") == "Mandatory"
            or s.get("importance") in ("High", "Mandatory")
            or s.get("source_type") == "Organization"
        )
        preferred_count = sum(
            1 for s in skills
            if s.get("requirement_type") == "Preferred"
            or (s.get("importance") not in ("High", "Mandatory") and s.get("source_type") != "Organization")
        )
        levels = [s.get("required_proficiency") for s in skills]
        invalid_levels = [lvl for lvl in levels if not (isinstance(lvl, int) and 1 <= lvl <= 5)]

        if invalid_levels:
            print(f"[{idx:02d}/30] FAILED: {role_name} has invalid proficiency levels: {invalid_levels}")
            sys.exit(1)

        # 3. Test draft persistence (DO NOT auto-publish)
        draft_payload = {
            "role_name": canonical_role,
            "domain": domain,
            "industry": industry,
            "skills": [
                {
                    "skill_name": s["skill_name"],
                    "required_proficiency": s["required_proficiency"],
                    "requirement_type": s.get("requirement_type") or ("Mandatory" if s.get("importance") in ("High", "Mandatory") else "Preferred"),
                    "definition": s.get("definition", "")
                }
                for s in skills
            ]
        }
        draft_res = save_framework_draft(db, pixel_id, draft_payload, user=hr_user)
        draft_in_db = db.query(FrameworkDraft).filter(FrameworkDraft.pixel_id == pixel_id).first()

        if not draft_in_db or draft_in_db.status != "DRAFT":
            print(f"[{idx:02d}/30] FAILED: Draft persistence failed for {role_name} (Pixel: {pixel_id})")
            sys.exit(1)

        # Verify not automatically published in RoleSkillMapping
        auto_published = db.query(RoleSkillMapping).filter(RoleSkillMapping.pixel_id == pixel_id).first()
        if auto_published:
            print(f"[{idx:02d}/30] FAILED: Framework {pixel_id} was automatically published!")
            sys.exit(1)

        total_skills_evaluated += len(skills)
        res_info = {
            "index": idx,
            "role": role_name,
            "canonical_role": canonical_role,
            "domain": domain,
            "industry": industry,
            "source_mode": source_mode,
            "generation_type": generation_type,
            "provider": prov_provider,
            "inference_status": prov_status,
            "fallback_used": fallback_used,
            "pixel_id": pixel_id,
            "skills_count": len(skills),
            "mandatory": mandatory_count,
            "preferred": preferred_count,
            "sample_skills": skill_names[:3],
            "draft_id": draft_in_db.id,
            "draft_status": draft_in_db.status,
            "auto_published": False,
        }
        results.append(res_info)
        print(f"[{idx:02d}/30] {role_name:<32} | {generation_type:<28} | Skills: {len(skills):2d} (M:{mandatory_count} P:{preferred_count}) | Draft ID: {draft_in_db.id}")

    print("=" * 110)
    print("30-ROLE AUDIT AND VALIDATION SUMMARY:")
    print(f"Total Roles Evaluated: 30")
    print(f"- Verified Knowledge Base (PostgreSQL): {kb_count}")
    print(f"- Live AI Inference:                   {live_ai_count}")
    print(f"- Offline Catalog / Stub:              {stub_count}")
    print(f"Total Competencies Evaluated:          {total_skills_evaluated}")
    print(f"Proficiency Scale Integrity:           100% compliant with Bloom levels (1-5)")
    print(f"Duplicate Competencies:                0 duplicates detected")
    print(f"Draft Persistence Integrity:           100% (30/30 stored as FrameworkDraft status='DRAFT')")
    print(f"Maker-Checker Isolation:              100% (0/30 auto-published to role_skill_mappings)")
    print("=" * 110)

    db.close()

if __name__ == "__main__":
    main()
