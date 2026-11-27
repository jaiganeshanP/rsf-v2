from datetime import date, datetime, timedelta, timezone
from types import SimpleNamespace

from app.services.adaptive_proficiency import evaluate_adaptive_proficiency
from app.services.proficiency_records import latest_verified_by_skill
from app.services.skill_identity import attach_canonical_identities, resolve_skill
from app.services.validator import deduplicate_and_validate_rows


def record(level, days=0, provenance="Validated", company="A"):
    return SimpleNamespace(id=days + 20, skill_id="capital", company_id=company,
                           assessed_level=level, provenance=provenance,
                           assessed_on=date.today() + timedelta(days=days),
                           recorded_at=datetime.now(timezone.utc))


def test_latest_verified_result_can_lower_previous_level():
    result = latest_verified_by_skill([record(5, -10), record(2)], company_id="A")
    assert result["capital"].assessed_level == 2


def test_claim_future_and_other_tenant_cannot_replace_validation():
    result = latest_verified_by_skill([
        record(2, -1), record(5, provenance="Self-assessed"),
        record(5, 1), record(5, company="B")], company_id="A")
    assert result["capital"].assessed_level == 2


def test_capital_allocation_l4_requirement_met():
    result = evaluate_adaptive_proficiency(required_level=4, verified_level=4)
    assert result.status == "meets_requirement"
    assert result.recommended_levels == []


def test_l1_to_l4_skips_demonstrated_foundation():
    result = evaluate_adaptive_proficiency(required_level=4, verified_level=1)
    assert result.recommended_levels == [2, 3, 4]


def test_claim_is_not_assessment():
    result = evaluate_adaptive_proficiency(required_level=4, verified_level=None, self_assessed_level=4)
    assert result.status == "not_assessed"
    assert result.gap_levels is None
    assert result.recommended_levels == []


def test_exact_taxonomy_name_beats_related_technology():
    catalog = [SimpleNamespace(id="python", name="Python"), SimpleNamespace(id="fastapi", name="FastAPI")]
    skill, method = resolve_skill("FastAPI", catalog)
    assert (skill.id, method) == ("fastapi", "exact")
    assert resolve_skill("Django", catalog)[0] is None


def test_reviewed_alias_and_ambiguous_name():
    catalog = [SimpleNamespace(id="js", name="JavaScript")]
    assert resolve_skill("js", catalog)[0].id == "js"
    assert resolve_skill("JavaScript", catalog * 2) == (None, "ambiguous")


def test_unknown_skill_is_flagged():
    rows = [{"skill_name": "Invented skill", "origin": "llm_suggested"}]
    attach_canonical_identities(rows, [])
    assert rows[0]["canonical_skill_id"] is None
    assert rows[0]["validation_status"] == "Needs Review"


def row(origin, level):
    return dict(approval_id=None, definition="Python", importance="High", trend_ratio=None, pixel_id=origin, role_name="Engineer", domain="IT", industry="IT", skill_id="python",
                skill_name="Python", skill_category="Programming", required_level="Foundation",
                required_proficiency=level, skill_trend="Insufficient data", origin=origin,
                validation_status="Validated", market_evidence=[{"source": "job posting"}])


def test_ai_duplicate_cannot_raise_official_requirement():
    result, _, _ = deduplicate_and_validate_rows([row("knowledge_base", 2), row("llm_suggested", 5)])
    assert len(result) == 1
    assert result[0]["required_proficiency"] == 2


def test_market_evidence_does_not_approve_ai_requirement():
    result, review, _ = deduplicate_and_validate_rows([row("llm_suggested", 4)])
    assert result[0]["validation_status"] == "Needs Review"
    assert review


def test_milestones_require_stored_descriptors():
    from app.services.progression import build_milestones
    result = build_milestones(required_level=4, verified_level=1, descriptors=[])
    assert [item['level'] for item in result['milestones']] == [2, 3, 4]
    assert all(item['review_required'] for item in result['milestones'])
    assert build_milestones(required_level=4, verified_level=None, descriptors=[])['placement_required']
    assert build_milestones(required_level=4, verified_level=4, descriptors=[])['milestones'] == []


def test_url_references_are_never_fetched_and_unsafe_urls_rejected():
    import pytest
    from app.services.evidence_urls import validate_evidence_url
    for url in ['http://example.com', 'https://127.0.0.1', 'https://localhost',
                'file:///etc/passwd', 'https://user:secret@example.com', 'https://example.com:8080']:
        with pytest.raises(ValueError):
            validate_evidence_url(url)
    assert validate_evidence_url('https://github.com/example', github=True)
    with pytest.raises(ValueError):
        validate_evidence_url('https://github.com.example.org/example', github=True)


def test_docx_cv_limits_and_text_extraction():
    import io
    import pytest
    from zipfile import ZipFile
    from app.services.cv_upload import extract_cv_text, MAX_CV_BYTES
    buffer = io.BytesIO()
    with ZipFile(buffer, 'w') as archive:
        archive.writestr('word/document.xml', '<document><p>Python SQL</p></document>')
    assert extract_cv_text('cv.docx', buffer.getvalue()) == 'Python SQL'
    for name, data in [('cv.pdf', b'fake'), ('cv.exe', b'fake'), ('cv.docx', b'PKbad'), ('cv.pdf', b'x' * (MAX_CV_BYTES + 1))]:
        with pytest.raises(ValueError):
            extract_cv_text(name, data)


def test_manager_cannot_access_another_team():
    import pytest
    from fastapi import HTTPException
    from app.routers.competency_validation import _resolve_emp_id
    manager = SimpleNamespace(role='manager', employee_id='manager', company_id='A')
    employee = SimpleNamespace(id='other', company_id='A', manager_id='another-manager')
    db = SimpleNamespace(get=lambda *args: employee)
    with pytest.raises(HTTPException) as result:
        _resolve_emp_id(manager, employee.id, db)
    assert result.value.status_code == 403


def test_cv_preview_api_requires_consent_and_returns_unverified_claims():
    import io
    from zipfile import ZipFile
    from fastapi.testclient import TestClient
    from app.main import app
    from app.auth import get_current_user
    from app.database import get_db
    catalog = [SimpleNamespace(id='python', name='Python', category='Programming')]
    db = SimpleNamespace(execute=lambda *args: SimpleNamespace(scalars=lambda: SimpleNamespace(all=lambda: catalog)))
    previous = dict(app.dependency_overrides)
    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(role='employee', employee_id='employee')
    buffer = io.BytesIO()
    with ZipFile(buffer, 'w') as archive:
        archive.writestr('word/document.xml', '<document>Python</document>')
    try:
        with TestClient(app) as client:
            rejected = client.post('/api/v1/validation/cv/preview', data={'consent': 'false'}, files={'file': ('cv.docx', buffer.getvalue())})
            assert rejected.status_code == 400
            response = client.post('/api/v1/validation/cv/preview', data={'consent': 'true'}, files={'file': ('cv.docx', buffer.getvalue())})
            assert response.status_code == 200
            assert response.json()['verified'] is False
            assert response.json()['claims'][0]['skill_id'] == 'python'
            assert response.json()['review_required'] is True
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous)


def test_cv_related_technology_is_not_a_canonical_alias():
    from app.services.evidence_engine import extract_skills_from_cv
    catalog = [SimpleNamespace(id='python', name='Python', category='Programming')]
    db = SimpleNamespace(execute=lambda *args: SimpleNamespace(scalars=lambda: SimpleNamespace(all=lambda: catalog)))
    assert extract_skills_from_cv('Experienced with FastAPI and Django', db) == []
    assert extract_skills_from_cv('Python 3 developer', db)[0]['skill_id'] == 'python'
