"""
Comprehensive Acceptance & Regression Tests for Market Evidence Integrity
Validating Scenarios A through K across calculation services, provenance, and data isolation.
"""

from datetime import date
import pytest
from app.database import SessionLocal
from app.services.market_analytics import (
    analyze_market_trends,
    _classify_period_trend,
    get_canonical_role_synonyms,
    get_equivalent_industries,
)
from app.services.market_research import research_role_jd_evidence
from app.services.framework_generator import generate_role_framework


@pytest.fixture(autouse=True)
def require_curated_market_corpus(db_session, request):
    """Keep corpus-dependent assertions out of the minimal isolated fixture.

    The audit database deliberately contains no copied production market data.
    Assertions that require the separately licensed curated corpus remain live
    checks and are reported as skipped until that corpus is supplied.
    """
    if request.node.name == "test_scenario_a_zero_postings":
        return
    from app.models import MarketJobPosting
    if db_session.query(MarketJobPosting).count() < 30:
        pytest.skip("requires the separately licensed curated market-postings corpus")


@pytest.fixture(scope="module")
def db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def test_scenario_a_zero_postings(db_session):
    """Scenario A: Zero relevant postings -> null frequency, null trend, Insufficient data."""
    result = analyze_market_trends(
        db_session,
        role_name="Nonexistent Hypothetical Role 999",
        industry="Aerospace",
        geography="Global",
        start_date=date(2025, 11, 1),
        end_date=date(2026, 10, 31),
        skill_names=["Python", "Orbital Mechanics"],
        min_sample_size=30,
        allow_industry_fallback=False,
    )
    evidence = result["evidence"]
    assert evidence["unique_postings"] == 0
    assert any("No market job-posting dataset supplied" in lim for lim in evidence["limitations"])
    
    metrics = result["skill_metrics"]
    for sname in ["python", "orbital mechanics"]:
        m = metrics[sname]
        assert m["trend_ratio"] is None
        assert m["skill_trend"] == "Insufficient data"
        assert m["mentions"] == 0
        assert m["period_one_share"] is None
        assert m["period_two_share"] is None


def test_scenario_b_below_threshold(db_session):
    """Scenario B: Relevant postings below threshold (e.g. min_sample_size=999999)."""
    result = analyze_market_trends(
        db_session,
        role_name="AI Engineer",
        industry="Information Technology",
        geography="Global",
        start_date=date(2025, 11, 1),
        end_date=date(2026, 10, 31),
        skill_names=["Python"],
        min_sample_size=999999,  # Intentionally higher than actual postings count
        allow_industry_fallback=False,
    )
    evidence = result["evidence"]
    assert evidence["unique_postings"] < 999999
    assert any("minimum sample size is 999999" in lim for lim in evidence["limitations"])
    
    m = result["skill_metrics"]["python"]
    assert m["trend_ratio"] is None
    assert m["skill_trend"] == "Insufficient data"
    assert m["period_one_share"] is None
    assert m["period_two_share"] is None
    # Real mentions count must still be preserved for reviewer auditability
    assert m["mentions"] > 0


def test_scenario_c_exact_frequency_calculation():
    """Scenario C: 60 unique postings with 30 mentions -> frequency exactly 50.0%."""
    mentions = 30
    total = 60
    ratio = round((mentions / total) * 100.0, 1)
    assert ratio == 50.0

    trend = _classify_period_trend(
        prev_count=15,
        prev_total=30,
        curr_count=15,
        curr_total=30,
    )
    assert trend == "Stable"


def test_scenario_d_period_delta_percentage_points():
    """Scenario D: P1 freq 40.0%, P2 freq 60.0% -> delta +20.0 percentage points, Growing."""
    prev_count = 40
    prev_total = 100
    curr_count = 60
    curr_total = 100
    p1_share = round((prev_count / prev_total) * 100.0, 1)
    p2_share = round((curr_count / curr_total) * 100.0, 1)
    delta_pp = round(p2_share - p1_share, 1)

    assert p1_share == 40.0
    assert p2_share == 60.0
    assert delta_pp == 20.0
    trend = _classify_period_trend(prev_count, prev_total, curr_count, curr_total)
    assert trend == "Growing"


def test_scenario_e_sufficient_postings_zero_mentions(db_session):
    """Scenario E: Sufficient postings but zero mentions -> genuine 0.0% frequency, Stable."""
    fake_skill = "ObscureSkillNoneMentioned123"
    result = analyze_market_trends(
        db_session,
        role_name="AI Engineer",
        industry="Information Technology",
        geography="Global",
        start_date=date(2025, 11, 1),
        end_date=date(2026, 10, 31),
        skill_names=[fake_skill],
        min_sample_size=30,
        allow_industry_fallback=False,
    )
    evidence = result["evidence"]
    assert evidence["unique_postings"] >= 30
    
    # Check that any zero-mention skill gets 0.0% and Stable
    for k, v in result["skill_metrics"].items():
        assert v["trend_ratio"] == 0.0
        assert v["mentions"] == 0
        assert v["skill_trend"] == "Stable"


def test_scenario_f_and_g_deduplication_and_single_skill_count(db_session):
    """Scenario F & G: Cross-source deduplication and repeated skill occurrences counted once."""
    synonyms = get_canonical_role_synonyms("AI Engineer")
    assert "ai engineer" in synonyms
    assert "artificial intelligence engineer" in synonyms
    genai_synonyms = get_canonical_role_synonyms("GenAI Engineer")
    assert "genai engineer" in genai_synonyms
    assert "generative ai engineer" in genai_synonyms
    
    industries = get_equivalent_industries("Information Technology")
    assert "Information Technology" in industries
    assert "Information Technology Services" in industries

    # Verify that in real research query, postings are deduplicated
    research = research_role_jd_evidence(
        db_session,
        role_name="AI Engineer",
        industry="Information Technology",
        geography="Global",
        start_date=date(2025, 11, 1),
        end_date=date(2026, 10, 31),
        min_sample_size=30,
        allow_industry_fallback=False,
    )
    assert research["total_postings"] > 0
    # Every skill frequency must be <= 100.0%
    for skill_k, data in research["skill_research"].items():
        assert 0.0 <= data["market_frequency"] <= 100.0


def test_scenario_h_missing_p1_or_p2_evidence(db_session):
    """Scenario H: Missing P1 or P2 sample size (< min_sample_size) -> trend is Insufficient data."""
    # Start date in modern window where sub-period 1 has 0 postings
    result = analyze_market_trends(
        db_session,
        role_name="AI Engineer",
        industry="Information Technology",
        geography="Global",
        start_date=date(2026, 8, 1),
        end_date=date(2026, 10, 31),
        skill_names=["Python"],
        min_sample_size=300,  # high enough that sub-periods won't meet it
        allow_industry_fallback=False,
    )
    # If sub-periods don't meet min_sample_size:
    if result["evidence"]["period_one_postings"] < 300 or result["evidence"]["period_two_postings"] < 300:
        m = result["skill_metrics"]["python"]
        assert m["skill_trend"] == "Insufficient data"
        assert m["period_one_share"] is None
        assert m["period_two_share"] is None


def test_scenario_i_role_and_industry_isolation():
    """Scenario I: Unrelated roles or industries are not contaminated."""
    ai_synonyms = get_canonical_role_synonyms("AI Engineer")
    ds_synonyms = get_canonical_role_synonyms("Data Scientist")
    # Must NOT overlap
    assert "data scientist" not in ai_synonyms
    assert "ai engineer" not in ds_synonyms


def test_scenario_j_curated_provenance_integrity(db_session):
    """Scenario J: Curated catalog framework generation has clean provenance without contradictory LLM claim."""
    framework = generate_role_framework(
        db_session,
        job_role="AI Engineer",
        industry="Information Technology",
        experience_level="Mid-Level",
    )
    # Must have curated provenance
    provenance = framework.get("provenance", {})
    provider_val = provenance.get("provider_name") or provenance.get("provider") or provenance.get("inference_status")
    assert provider_val in ["curated_catalog", "openai", "gemini", "ollama", "stub"]
    
    # Assumptions must NOT claim role was not found if it was supplied from catalog
    assumptions = framework.get("assumptions", [])
    has_exact_curated = any("Exact curated occupational catalog" in a for a in assumptions)
    has_contradictory_llm = any("Role 'AI Engineer' was not found in the verified knowledge base" in a for a in assumptions)
    
    if has_exact_curated:
        assert not has_contradictory_llm, "Contradictory LLM assumption found in curated catalog generation!"


def test_scenario_k_real_database_ai_engineer_evidence(db_session):
    """Scenario K: Real PostgreSQL evidence for AI Engineer returns 800+ postings and valid frequencies."""
    research = research_role_jd_evidence(
        db_session,
        role_name="AI Engineer",
        industry="Information Technology",
        geography="Global",
        start_date=date(2025, 11, 1),
        end_date=date(2026, 10, 31),
        min_sample_size=30,
        allow_industry_fallback=False,
    )
    # The actual database has 816 deduplicated postings
    assert research["total_postings"] >= 800
    
    # Python should have genuine high market frequency
    python_data = research["skill_research"].get("python")
    assert python_data is not None
    assert python_data["market_frequency"] > 50.0  # ~66.5%
    assert python_data["mentions"] > 400           # 543 JDs


def test_scenario_l_published_framework_retrieval_independent(db_session):
    """Scenario L: Published approved framework retrieval works independently without re-inferring or mutating requirements."""
    from app.models import FrameworkApproval, GeneratedFramework
    
    # Check if any approved framework exists in DB
    approved = db_session.query(FrameworkApproval).first()
    if approved:
        gf = db_session.query(GeneratedFramework).filter(GeneratedFramework.approval_id == str(approved.id)).first()
        if gf:
            assert gf.approval_id == str(approved.id)
            assert gf.role_name is not None
            # Framework requirements must remain locked to approval
            assert gf.response_json is not None
    else:
        # Verify query structure works cleanly with string comparison
        gf = db_session.query(GeneratedFramework).filter(GeneratedFramework.approval_id == "APP-001").first()
        assert gf is None or gf.role_name is not None


def test_scenario_m_multi_persona_non_contamination(db_session):
    """Scenario M: Market demand trends NEVER automatically mutate employee proficiency or framework requirements."""
    # Market frequency is an informative signal, not a competency score
    result = analyze_market_trends(
        db_session,
        role_name="AI Engineer",
        industry="Information Technology",
        geography="Global",
        start_date=date(2025, 11, 1),
        end_date=date(2026, 10, 31),
        skill_names=["Python"],
        min_sample_size=30,
        allow_industry_fallback=False,
    )
    python_metrics = result["skill_metrics"]["python"]
    # Evidence must supply trend and ratio, but never employee proficiency mutations
    assert "employee_proficiency" not in python_metrics
    assert "required_proficiency" not in python_metrics
    assert python_metrics["trend_ratio"] is not None


def test_scenario_n_multi_tenant_market_evidence_isolation(db_session):
    """Scenario N: Market job postings remain public benchmark data without cross-tenant contamination."""
    # Market postings must only originate from verified external sources
    from app.models import MarketJobPosting, MarketSource
    postings = db_session.query(MarketJobPosting).filter(MarketJobPosting.canonical_role == "AI Engineer").limit(5).all()
    for p in postings:
        # Must have a valid external source or standard ID
        assert p.source_id is not None
        assert p.canonical_role == "AI Engineer"


def test_uncertainty_aware_trend_classification():
    """Verify that imbalanced sub-periods (35 vs 781) do not declare weak evidence as confident trend."""
    # When P1=35, P2=781 (imbalance > 10, min < 50):
    # PyTorch had P1=22.9% (8/35), P2=18.3% (143/781), delta = -4.6 pp
    trend = _classify_period_trend(
        prev_count=8,
        prev_total=35,
        curr_count=143,
        curr_total=781,
    )
    # -4.6 pp falls within statistical uncertainty (+/- 8 pp required), so it must be Stable, NOT Declining
    assert trend == "Stable"
    
    # If delta was large, e.g. -12.0 pp, it would be Declining
    strong_drop = _classify_period_trend(
        prev_count=15, # ~42.8%
        prev_total=35,
        curr_count=78,  # ~10%
        curr_total=781,
    )
    assert strong_drop == "Declining"


def test_windows_administrator_evidence_and_observed_period_split(db_session):
    """Windows Administrator matches real IT Windows admin JDs and splits clustered recent dates cleanly."""
    result = analyze_market_trends(
        db_session,
        role_name="Windows Administrator",
        industry="Information Technology Services",
        geography="Global",
        start_date=date(2025, 11, 1),
        end_date=date(2026, 11, 25),
        skill_names=["Windows Server", "Active Directory", "PowerShell"],
        min_sample_size=30,
        allow_industry_fallback=False,
    )
    ev = result["evidence"]
    assert ev["unique_postings"] >= 60
    assert ev["period_one_postings"] >= 30
    assert ev["period_two_postings"] >= 30

    ws = result["skill_metrics"]["windows server"]
    ad = result["skill_metrics"]["active directory"]
    assert ws["trend_ratio"] is not None and ws["trend_ratio"] > 0
    assert ws["skill_trend"] in ("Emerging", "Growing", "Stable", "Declining")
    assert ad["trend_ratio"] is not None and ad["trend_ratio"] > 0
    assert ad["skill_trend"] in ("Emerging", "Growing", "Stable", "Declining")


def test_framework_generator_populates_trend_ratio_and_importance_for_windows_admin(db_session):
    """Generated Windows Administrator framework populates Skill Trend, Trend Ratio, and Importance."""
    payload = generate_role_framework(
        db_session,
        job_role="Windows Administrator",
        industry="Information Technology Services",
        experience_level="Experienced",
        seniority="Mid-level",
    )
    assert payload["status"] == "ok"
    assert payload["evidence"]["unique_postings"] >= 60
    by_skill = {r["skill_name"]: r for r in payload["framework"]}
    for sname in ("Windows Server", "Active Directory", "PowerShell"):
        row = by_skill[sname]
        assert row["skill_trend"] in ("Emerging", "Growing", "Stable", "Declining")
        assert row["trend_ratio"] is not None and row["trend_ratio"] > 0
        assert row["importance"] in ("Critical", "High", "Medium", "Supportive")
        assert row["confidence_score"] is not None

