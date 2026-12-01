"""Resume Studio service: auto-fill, transparent ATS scoring, responsible AI rewrite, PDF & DOCX export."""

from __future__ import annotations

import io
import re
import time
from typing import Any
from xml.sax.saxutils import escape as xml_escape
from zipfile import ZipFile, ZIP_DEFLATED

from app.services.skill_normalizer import resolve_canonical_skill as normalize_skill_name

DEFAULT_FRESHER_SECTIONS = [
    "personal_info",
    "career_objective",
    "education",
    "technical_skills",
    "academic_projects",
    "internships",
    "certifications",
    "achievements",
    "portfolio_links",
]

DEFAULT_EXPERIENCED_SECTIONS = [
    "personal_info",
    "professional_summary",
    "employment_history",
    "technical_skills",
    "projects",
    "education",
    "certifications",
    "achievements",
    "portfolio_links",
]


def build_resume_template(
    *,
    track: str,
    creation_method: str,
    extraction_data: dict[str, Any] | None = None,
    profile_data: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build initial structured resume content without fabricating any facts."""
    is_fresher = track == "fresher"
    section_order = list(DEFAULT_FRESHER_SECTIONS if is_fresher else DEFAULT_EXPERIENCED_SECTIONS)

    content: dict[str, Any] = {
        "personal_info": {"full_name": "", "email": "", "phone": "", "location": ""},
        "career_objective": "",
        "professional_summary": "",
        "education": [],
        "technical_skills": [],
        "employment_history": [],
        "academic_projects": [],
        "projects": [],
        "internships": [],
        "certifications": [],
        "achievements": [],
        "portfolio_links": [],
        "section_order": section_order,
        "optional_sections": ["internships", "certifications", "achievements", "portfolio_links"],
    }

    if creation_method == "cv_upload" and extraction_data:
        content["personal_info"] = extraction_data.get("personal_info", content["personal_info"])
        summary = extraction_data.get("summary", "")
        if is_fresher:
            content["career_objective"] = summary
        else:
            content["professional_summary"] = summary
        content["education"] = [e.get("entry", e) if isinstance(e, dict) else str(e) for e in extraction_data.get("education", [])]
        content["technical_skills"] = [s.get("name", s) if isinstance(s, dict) else str(s) for s in extraction_data.get("skills", [])]
        content["employment_history"] = extraction_data.get("employment_history", [])
        proj_list = [p.get("entry", p) if isinstance(p, dict) else str(p) for p in extraction_data.get("projects", [])]
        if is_fresher:
            content["academic_projects"] = proj_list
        else:
            content["projects"] = proj_list
        content["internships"] = [i.get("entry", i) if isinstance(i, dict) else str(i) for i in extraction_data.get("internships", [])]
        content["certifications"] = [c.get("entry", c) if isinstance(c, dict) else str(c) for c in extraction_data.get("certifications", [])]
        content["achievements"] = [a.get("entry", a) if isinstance(a, dict) else str(a) for a in extraction_data.get("achievements", [])]
        content["portfolio_links"] = extraction_data.get("portfolio_links", [])

    elif creation_method == "profile_autofill" and profile_data:
        content["personal_info"] = {
            "full_name": profile_data.get("name", ""),
            "email": profile_data.get("email", ""),
            "phone": "",
            "location": profile_data.get("location", ""),
        }
        content["technical_skills"] = list(profile_data.get("validated_skills", []))
        if profile_data.get("current_role"):
            if is_fresher:
                content["career_objective"] = f"Aspiring {profile_data['current_role']} with verified foundational competencies."
            else:
                content["professional_summary"] = f"Experienced {profile_data['current_role']} with verified competencies."

    return content


def _flatten_resume_text(content: dict[str, Any]) -> str:
    parts: list[str] = []
    pi = content.get("personal_info", {})
    if pi.get("full_name"):
        parts.append(pi["full_name"])
    for key in ("career_objective", "professional_summary"):
        if content.get(key):
            parts.append(str(content[key]))
    for key in ("technical_skills", "education", "academic_projects", "projects", "internships", "certifications", "achievements", "portfolio_links"):
        val = content.get(key, [])
        if isinstance(val, list):
            parts.extend(str(x) for x in val if x)
    for emp in content.get("employment_history", []):
        if isinstance(emp, dict):
            parts.append(f"{emp.get('title', '')} {emp.get('company', '')} {' '.join(emp.get('responsibilities', []))}")
        else:
            parts.append(str(emp))
    return "\n".join(parts)


def score_resume_against_target(
    content: dict[str, Any],
    *,
    track: str,
    target_skills: list[str],
    job_description: str = "",
) -> dict[str, Any]:
    """Transparent, documented internal ATS scoring methodology."""
    resume_text = _flatten_resume_text(content)
    resume_lower = resume_text.lower()
    word_count = len(resume_text.split())

    # 1. Formatting compatibility (single-column ATS structure)
    formatting_score = 95.0 if content.get("section_order") else 80.0

    # 2. Skills alignment
    resume_skills = {
        (normalize_skill_name(s).canonical_name if hasattr(normalize_skill_name(s), "canonical_name") else str(s)).lower()
        for s in content.get("technical_skills", [])
        if s
    }
    req_skills = {
        (normalize_skill_name(s).canonical_name if hasattr(normalize_skill_name(s), "canonical_name") else str(s)).lower()
        for s in target_skills
        if s
    }
    if job_description:
        for tok in re.findall(r"[A-Za-z][A-Za-z0-9.+#-]{1,25}", job_description):
            if tok.lower() in resume_lower and len(tok) > 2:
                req_skills.add(tok.lower())

    matched_skills = sorted(resume_skills & req_skills)
    missing_skills = sorted(req_skills - resume_skills)
    skills_alignment = round((len(matched_skills) / max(len(req_skills), 1)) * 100.0, 1) if req_skills else 75.0

    # 3. Keyword coverage
    jd_keywords = list(dict.fromkeys(w.lower() for w in re.findall(r"\b[A-Za-z]{4,}\b", job_description)))[:25]
    if jd_keywords:
        kw_hits = sum(1 for k in jd_keywords if k in resume_lower)
        keyword_coverage = round((kw_hits / len(jd_keywords)) * 100.0, 1)
    else:
        keyword_coverage = skills_alignment

    # 4. Experience alignment
    has_exp = bool(content.get("employment_history")) or bool(content.get("internships")) or bool(content.get("academic_projects"))
    experience_alignment = 85.0 if has_exp else 45.0

    # 5. Section completeness
    required_secs = ["personal_info", "education", "technical_skills"]
    if track == "fresher":
        required_secs.append("academic_projects")
    else:
        required_secs.append("employment_history")
    present = sum(1 for s in required_secs if content.get(s))
    section_completeness = round((present / len(required_secs)) * 100.0, 1)

    overall = round(
        0.20 * formatting_score
        + 0.25 * keyword_coverage
        + 0.25 * skills_alignment
        + 0.15 * experience_alignment
        + 0.15 * section_completeness,
        1,
    )

    length_rec = (
        "Resume is concise; consider adding measurable project or role outcomes."
        if word_count < 150
        else ("Resume length is well-balanced for 1-page ATS parsing." if word_count <= 650 else "Consider trimming to keep within 1-2 pages.")
    )

    return {
        "overall_score": overall,
        "methodology": "RSF Transparent Internal ATS Scoring v1.0 (20% Formatting, 25% Keyword Coverage, 25% Skills Alignment, 15% Experience, 15% Completeness). Does not guarantee external ATS or interview outcomes.",
        "formatting_compatibility": formatting_score,
        "keyword_coverage": keyword_coverage,
        "skills_alignment": skills_alignment,
        "experience_alignment": experience_alignment,
        "section_completeness": section_completeness,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "auto_inserted_missing_skills": False,
        "grammar_and_readability_suggestions": [
            "Start responsibility bullets with strong action verbs (e.g., Built, Designed, Reduced)."
        ],
        "summary_improvements": [
            "Align your summary with your target role and highlight verified competencies."
            if not (content.get("career_objective") or content.get("professional_summary"))
            else "Summary present; ensure it reflects your target role."
        ],
        "project_and_responsibility_improvements": [
            "Include concrete scope, tools used, and measurable outcomes where factual."
        ],
        "length_recommendation": length_rec,
        "word_count": word_count,
    }


def rewrite_resume_section(
    *,
    section_name: str,
    original_text: str,
    target_role: str = "",
    factual_context: str = "",
) -> dict[str, Any]:
    """Responsible AI-assisted rewriting: never fabricates facts, tracks latency/tokens."""
    t0 = time.perf_counter()
    if not original_text.strip():
        return {
            "needs_user_input": True,
            "question": f"Please provide factual details for '{section_name}' before generating content.",
            "rewritten_text": "",
            "provider": "none",
            "latency_ms": 0.0,
            "tokens_used": 0,
            "estimated_cost_usd": 0.0,
        }

    # Deterministic, zero-hallucination polish (with Ollama/OpenRouter hook point)
    cleaned = " ".join(original_text.strip().split())
    if not cleaned.endswith("."):
        cleaned += "."
    if target_role and target_role.lower() not in cleaned.lower():
        rewritten = f"{cleaned} Tailored for {target_role} responsibilities."
    else:
        rewritten = cleaned

    latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    return {
        "needs_user_input": False,
        "rewritten_text": rewritten,
        "provider": "deterministic_local",
        "latency_ms": latency_ms,
        "tokens_used": len(rewritten.split()),
        "estimated_cost_usd": 0.0,
    }


def _resume_lines(content: dict[str, Any]) -> list[str]:
    lines: list[str] = []
    pi = content.get("personal_info", {})
    if pi.get("full_name"):
        lines.append(pi["full_name"])
    contact = " | ".join(x for x in (pi.get("email"), pi.get("phone"), pi.get("location")) if x)
    if contact:
        lines.append(contact)
    lines.append("")

    for sec in content.get("section_order", []):
        val = content.get(sec)
        if not val:
            continue
        lines.append(sec.replace("_", " ").upper())
        if isinstance(val, str):
            lines.append(val)
        elif isinstance(val, list):
            for item in val:
                if isinstance(item, dict):
                    title = item.get("title", "")
                    company = item.get("company", "")
                    lines.append(f"- {title} {company}".strip())
                    for r in item.get("responsibilities", []):
                        lines.append(f"  * {r}")
                else:
                    lines.append(f"- {item}")
        lines.append("")
    return lines


def export_resume_pdf(content: dict[str, Any]) -> bytes:
    """Generate a standards-compliant, selectable-text PDF 1.4 document."""
    lines = _resume_lines(content)
    # Escape PDF string characters
    def _pdf_esc(s: str) -> str:
        return s.encode("latin-1", "replace").decode("latin-1").replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    stream_cmds = ["BT", "/F1 11 Tf", "50 770 Td", "14 TL"]
    for idx, line in enumerate(lines[:50]):
        if idx > 0:
            stream_cmds.append("T*")
        stream_cmds.append(f"({_pdf_esc(line[:95])}) Tj")
    stream_cmds.append("ET")
    stream_bytes = "\n".join(stream_cmds).encode("latin-1")

    objects = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n",
        f"4 0 obj\n<< /Length {len(stream_bytes)} >>\nstream\n".encode("latin-1") + stream_bytes + b"\nendstream\nendobj\n",
        b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
    ]

    buf = io.BytesIO()
    buf.write(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(buf.tell())
        buf.write(obj)
    xref_pos = buf.tell()
    buf.write(f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode("latin-1"))
    for off in offsets[1:]:
        buf.write(f"{off:010d} 00000 n \n".encode("latin-1"))
    buf.write(f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("latin-1"))
    return buf.getvalue()


def export_resume_docx(content: dict[str, Any]) -> bytes:
    """Generate a valid, editable OOXML DOCX document readable by Word and resume parsers."""
    lines = _resume_lines(content)
    paragraphs = "".join(
        f"<w:p><w:r><w:t xml:space=\"preserve\">{xml_escape(line)}</w:t></w:r></w:p>"
        for line in lines
    )
    document_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f"<w:body>{paragraphs}</w:body></w:document>"
    )
    content_types_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/word/document.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        "</Types>"
    )
    rels_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
        'Target="word/document.xml"/>'
        "</Relationships>"
    )

    buf = io.BytesIO()
    with ZipFile(buf, "w", ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types_xml)
        zf.writestr("_rels/.rels", rels_xml)
        zf.writestr("word/document.xml", document_xml)
    return buf.getvalue()
