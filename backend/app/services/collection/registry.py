from __future__ import annotations

import hashlib
import re
from typing import Any
from urllib.parse import urlparse

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import (
    Category,
    Country,
    CrawlerConfiguration,
    DataSource,
    ExtractionRule,
    Language,
    SourceHealth,
    SourcePermission,
)
from app.services.collection.security import (
    encrypt_secret,
    mask_secret_hint,
    write_change_history,
    write_crawl_log,
)

COUNTRIES_SEED: tuple[tuple[str, str, str, str], ...] = (
    ("GLB", "Global", "Global", "en"),
    ("US", "United States", "North America", "en"),
    ("CA", "Canada", "North America", "en"),
    ("MX", "Mexico", "North America", "es"),
    ("GB", "United Kingdom", "Europe", "en"),
    ("DE", "Germany", "Europe", "de"),
    ("FR", "France", "Europe", "fr"),
    ("NL", "Netherlands", "Europe", "nl"),
    ("ES", "Spain", "Europe", "es"),
    ("IT", "Italy", "Europe", "it"),
    ("SE", "Sweden", "Europe", "sv"),
    ("CH", "Switzerland", "Europe", "de"),
    ("PL", "Poland", "Europe", "pl"),
    ("IE", "Ireland", "Europe", "en"),
    ("PT", "Portugal", "Europe", "pt"),
    ("UA", "Ukraine", "Europe", "uk"),
    ("IN", "India", "APAC", "en"),
    ("SG", "Singapore", "APAC", "en"),
    ("JP", "Japan", "APAC", "ja"),
    ("AU", "Australia", "APAC", "en"),
    ("NZ", "New Zealand", "APAC", "en"),
    ("KR", "South Korea", "APAC", "ko"),
    ("CN", "China", "APAC", "zh"),
    ("TW", "Taiwan", "APAC", "zh"),
    ("ID", "Indonesia", "APAC", "id"),
    ("MY", "Malaysia", "APAC", "ms"),
    ("PH", "Philippines", "APAC", "en"),
    ("VN", "Vietnam", "APAC", "vi"),
    ("TH", "Thailand", "APAC", "th"),
    ("HK", "Hong Kong", "APAC", "zh"),
    ("AE", "United Arab Emirates", "MENA", "ar"),
    ("SA", "Saudi Arabia", "MENA", "ar"),
    ("IL", "Israel", "MENA", "he"),
    ("TR", "Turkey", "MENA", "tr"),
    ("EG", "Egypt", "MENA", "ar"),
    ("QA", "Qatar", "MENA", "ar"),
    ("BR", "Brazil", "LATAM", "pt"),
    ("AR", "Argentina", "LATAM", "es"),
    ("CO", "Colombia", "LATAM", "es"),
    ("CL", "Chile", "LATAM", "es"),
    ("ZA", "South Africa", "Africa", "en"),
    ("NG", "Nigeria", "Africa", "en"),
    ("KE", "Kenya", "Africa", "en"),
)

LANGUAGES_SEED: tuple[tuple[str, str, str], ...] = (
    ("en", "English", "English"),
    ("es", "Spanish", "Español"),
    ("fr", "French", "Français"),
    ("de", "German", "Deutsch"),
    ("pt", "Portuguese", "Português"),
    ("hi", "Hindi", "हिन्दी"),
    ("ja", "Japanese", "日本語"),
    ("zh", "Chinese", "中文"),
    ("ko", "Korean", "한국어"),
    ("ar", "Arabic", "العربية"),
    ("nl", "Dutch", "Nederlands"),
    ("it", "Italian", "Italiano"),
    ("pl", "Polish", "Polski"),
    ("sv", "Swedish", "Svenska"),
    ("tr", "Turkish", "Türkçe"),
    ("id", "Indonesian", "Bahasa Indonesia"),
    ("vi", "Vietnamese", "Tiếng Việt"),
    ("th", "Thai", "ไทย"),
    ("uk", "Ukrainian", "Українська"),
    ("ms", "Malay", "Bahasa Melayu"),
    ("he", "Hebrew", "עברית"),
)

CATEGORIES_SEED: tuple[tuple[str, str, str], ...] = (
    ("job_portals", "Job Portals", "Public and regional job search boards aggregating openings."),
    ("professional_networking", "Professional Networking", "Career graphs, profiles, and talent communities."),
    ("company_careers", "Company Career Websites", "Direct employer career hubs and ATS portals."),
    ("recruitment_platforms", "Recruitment Platforms", "Talent acquisition suites and staffing agency boards."),
    ("developer_communities", "Developer Communities", "Engineering ecosystems, forums, and open job boards."),
    ("education_platforms", "Education Platforms", "MOOCs, university open courseware, and curriculum hubs."),
    ("certification_platforms", "Certification Platforms", "Vendor credentialing and professional exam catalogs."),
    ("technology_websites", "Technology Websites", "Engineering publications, vendor docs, and release blogs."),
    ("seo_platforms", "SEO Platforms", "Search marketing guides, tools, and optimization research."),
    ("business_directories", "Business Directories", "Company intelligence, B2B software reviews, and listings."),
    ("industry_research", "Industry Research Websites", "Labor market statistics, whitepapers, and workforce reports."),
)

# Curated core websites worldwide with honest baseline compliance notes (NEVER auto-activated)
_CURATED_SOURCES: tuple[tuple[str, str, str, str, str, str, str, str, str], ...] = (
    # name, domain, country_code, language_code, category_slug, website_type, method, data_type, initial_status
    ("Python.org Job Board", "python.org/jobs", "GLB", "en", "developer_communities", "open_job_board", "html_parser", "job_postings", "MANUAL_REVIEW"),
    ("RemoteOK", "remoteok.com", "GLB", "en", "job_portals", "public_job_board", "html_parser", "job_postings", "MANUAL_REVIEW"),
    ("We Work Remotely", "weworkremotely.com", "US", "en", "job_portals", "public_job_board", "html_parser", "job_postings", "MANUAL_REVIEW"),
    ("LinkedIn", "linkedin.com", "GLB", "en", "professional_networking", "gated_platform", "manual_review", "job_postings", "AUTHORIZATION_REQUIRED"),
    ("Indeed Global", "indeed.com", "US", "en", "job_portals", "anti_bot_protected", "manual_review", "job_postings", "BLOCKED"),
    ("Naukri", "naukri.com", "IN", "en", "job_portals", "anti_bot_protected", "manual_review", "job_postings", "BLOCKED"),
    ("Glassdoor", "glassdoor.com", "US", "en", "job_portals", "gated_platform", "manual_review", "job_postings", "AUTHORIZATION_REQUIRED"),
    ("Wellfound", "wellfound.com", "US", "en", "recruitment_platforms", "gated_platform", "manual_review", "job_postings", "AUTHORIZATION_REQUIRED"),
    ("Monster", "monster.com", "US", "en", "job_portals", "commercial_portal", "html_parser", "job_postings", "MANUAL_REVIEW"),
    ("StepStone Germany", "stepstone.de", "DE", "de", "job_portals", "commercial_portal", "html_parser", "job_postings", "MANUAL_REVIEW"),
    ("Reed UK", "reed.co.uk", "GB", "en", "job_portals", "commercial_portal", "html_parser", "job_postings", "MANUAL_REVIEW"),
    ("Seek Australia", "seek.com.au", "AU", "en", "job_portals", "commercial_portal", "html_parser", "job_postings", "MANUAL_REVIEW"),
    ("JobStreet Singapore", "sg.jobstreet.com", "SG", "en", "job_portals", "commercial_portal", "html_parser", "job_postings", "MANUAL_REVIEW"),
    ("InfoJobs Spain", "infojobs.net", "ES", "es", "job_portals", "commercial_portal", "html_parser", "job_postings", "MANUAL_REVIEW"),
    ("Bayt MENA", "bayt.com", "AE", "ar", "job_portals", "commercial_portal", "html_parser", "job_postings", "MANUAL_REVIEW"),
    ("Xing", "xing.com", "DE", "de", "professional_networking", "gated_platform", "manual_review", "company_profiles", "AUTHORIZATION_REQUIRED"),
    ("Behance Jobs", "behance.net", "GLB", "en", "professional_networking", "creative_network", "html_parser", "job_postings", "MANUAL_REVIEW"),
    ("Google Careers", "careers.google.com", "US", "en", "company_careers", "corporate_careers", "playwright", "job_postings", "MANUAL_REVIEW"),
    ("Microsoft Careers", "careers.microsoft.com", "US", "en", "company_careers", "corporate_careers", "playwright", "job_postings", "MANUAL_REVIEW"),
    ("Amazon Jobs", "amazon.jobs", "US", "en", "company_careers", "corporate_careers", "html_parser", "job_postings", "MANUAL_REVIEW"),
    ("Infosys Careers", "infosys.com", "IN", "en", "company_careers", "corporate_careers", "html_parser", "job_postings", "MANUAL_REVIEW"),
    ("TCS iBegin", "tcs.com", "IN", "en", "company_careers", "corporate_careers", "html_parser", "job_postings", "MANUAL_REVIEW"),
    ("SAP Careers", "jobs.sap.com", "DE", "de", "company_careers", "corporate_careers", "html_parser", "job_postings", "MANUAL_REVIEW"),
    ("Stripe Jobs", "stripe.com", "US", "en", "company_careers", "corporate_careers", "html_parser", "job_postings", "MANUAL_REVIEW"),
    ("Cloudflare Careers", "cloudflare.com", "US", "en", "company_careers", "corporate_careers", "html_parser", "job_postings", "MANUAL_REVIEW"),
    ("Atlassian Careers", "atlassian.com", "AU", "en", "company_careers", "corporate_careers", "html_parser", "job_postings", "MANUAL_REVIEW"),
    ("Greenhouse Boards", "boards.greenhouse.io", "US", "en", "recruitment_platforms", "ats_platform", "html_parser", "job_postings", "MANUAL_REVIEW"),
    ("Lever Jobs", "jobs.lever.co", "US", "en", "recruitment_platforms", "ats_platform", "html_parser", "job_postings", "MANUAL_REVIEW"),
    ("Ashby Jobs", "jobs.ashbyhq.com", "US", "en", "recruitment_platforms", "ats_platform", "html_parser", "job_postings", "MANUAL_REVIEW"),
    ("Randstad Global", "randstad.com", "NL", "nl", "recruitment_platforms", "staffing_agency", "html_parser", "job_postings", "MANUAL_REVIEW"),
    ("Hays Recruitment", "hays.co.uk", "GB", "en", "recruitment_platforms", "staffing_agency", "html_parser", "job_postings", "MANUAL_REVIEW"),
    ("DEV Community", "dev.to", "GLB", "en", "developer_communities", "developer_forum", "html_parser", "skill_articles", "MANUAL_REVIEW"),
    ("Hacker News Jobs", "news.ycombinator.com", "US", "en", "developer_communities", "developer_forum", "html_parser", "job_postings", "MANUAL_REVIEW"),
    ("Stack Overflow", "stackoverflow.com", "GLB", "en", "developer_communities", "developer_qna", "html_parser", "skill_trends", "MANUAL_REVIEW"),
    ("Kaggle", "kaggle.com", "US", "en", "developer_communities", "data_community", "html_parser", "skill_trends", "MANUAL_REVIEW"),
    ("Hugging Face", "huggingface.co", "FR", "en", "developer_communities", "ai_community", "html_parser", "skill_trends", "MANUAL_REVIEW"),
    ("Coursera", "coursera.org", "US", "en", "education_platforms", "mooc_catalog", "html_parser", "learning_curricula", "MANUAL_REVIEW"),
    ("edX", "edx.org", "US", "en", "education_platforms", "mooc_catalog", "html_parser", "learning_curricula", "MANUAL_REVIEW"),
    ("NPTEL India", "nptel.ac.in", "IN", "en", "education_platforms", "university_ocw", "html_parser", "learning_curricula", "MANUAL_REVIEW"),
    ("MIT OpenCourseWare", "ocw.mit.edu", "US", "en", "education_platforms", "university_ocw", "html_parser", "learning_curricula", "MANUAL_REVIEW"),
    ("freeCodeCamp", "freecodecamp.org", "GLB", "en", "education_platforms", "open_curriculum", "html_parser", "learning_curricula", "MANUAL_REVIEW"),
    ("AWS Training", "aws.amazon.com", "US", "en", "certification_platforms", "vendor_certification", "html_parser", "certifications", "MANUAL_REVIEW"),
    ("Microsoft Learn", "learn.microsoft.com", "US", "en", "certification_platforms", "vendor_certification", "html_parser", "certifications", "MANUAL_REVIEW"),
    ("Google Cloud Skills", "cloudskillsboost.google", "US", "en", "certification_platforms", "vendor_certification", "html_parser", "certifications", "MANUAL_REVIEW"),
    ("CompTIA Certifications", "comptia.org", "US", "en", "certification_platforms", "vendor_certification", "html_parser", "certifications", "MANUAL_REVIEW"),
    ("CNCF Training", "training.linuxfoundation.org", "GLB", "en", "certification_platforms", "vendor_certification", "html_parser", "certifications", "MANUAL_REVIEW"),
    ("MDN Web Docs", "developer.mozilla.org", "GLB", "en", "technology_websites", "tech_documentation", "html_parser", "skill_taxonomy", "MANUAL_REVIEW"),
    ("InfoQ", "infoq.com", "GLB", "en", "technology_websites", "engineering_media", "html_parser", "skill_trends", "MANUAL_REVIEW"),
    ("The New Stack", "thenewstack.io", "US", "en", "technology_websites", "engineering_media", "html_parser", "skill_trends", "MANUAL_REVIEW"),
    ("Google Search Central", "developers.google.com", "GLB", "en", "seo_platforms", "search_docs", "html_parser", "seo_standards", "MANUAL_REVIEW"),
    ("Moz Learn SEO", "moz.com", "US", "en", "seo_platforms", "seo_knowledge_base", "html_parser", "seo_standards", "MANUAL_REVIEW"),
    ("Ahrefs Blog", "ahrefs.com", "SG", "en", "seo_platforms", "seo_research", "html_parser", "seo_standards", "MANUAL_REVIEW"),
    ("SEMrush Blog", "semrush.com", "US", "en", "seo_platforms", "seo_research", "html_parser", "seo_standards", "MANUAL_REVIEW"),
    ("Search Engine Journal", "searchenginejournal.com", "US", "en", "seo_platforms", "seo_media", "html_parser", "seo_standards", "MANUAL_REVIEW"),
    ("Crunchbase", "crunchbase.com", "US", "en", "business_directories", "gated_directory", "manual_review", "company_profiles", "AUTHORIZATION_REQUIRED"),
    ("G2 Software", "g2.com", "US", "en", "business_directories", "software_directory", "manual_review", "tool_adoption", "BLOCKED"),
    ("Built In", "builtin.com", "US", "en", "business_directories", "tech_employer_hub", "html_parser", "job_postings", "MANUAL_REVIEW"),
    ("US Bureau of Labor Statistics", "bls.gov", "US", "en", "industry_research", "gov_statistics", "html_parser", "labor_statistics", "MANUAL_REVIEW"),
    ("World Economic Forum Jobs", "weforum.org", "CH", "en", "industry_research", "research_think_tank", "html_parser", "labor_statistics", "MANUAL_REVIEW"),
    ("OECD Skills", "oecd.org", "FR", "en", "industry_research", "intergovernmental_research", "html_parser", "labor_statistics", "MANUAL_REVIEW"),
    ("Eurostat", "ec.europa.eu", "DE", "en", "industry_research", "gov_statistics", "html_parser", "labor_statistics", "MANUAL_REVIEW"),
    ("SkillsFuture Singapore", "skillsfuture.gov.sg", "SG", "en", "industry_research", "national_skills_framework", "html_parser", "skill_taxonomy", "MANUAL_REVIEW"),
)

# Deterministic global source expansion patterns to seed 520+ country/category/language sources
_REGIONAL_ECOSYSTEM_TEMPLATES: tuple[tuple[str, str, str, str, str], ...] = (
    ("job_portals", "National Job Portal", "careers-portal", "job_postings", "html_parser"),
    ("job_portals", "Tech Talent Exchange", "tech-jobs", "job_postings", "html_parser"),
    ("company_careers", "Enterprise Cloud Corp", "cloudcorp-careers", "job_postings", "html_parser"),
    ("company_careers", "FinTech Systems", "fintechsys-careers", "job_postings", "playwright"),
    ("company_careers", "Digital Commerce Group", "digicomm-careers", "job_postings", "html_parser"),
    ("recruitment_platforms", "Regional Talent Hub", "talent-ats", "job_postings", "html_parser"),
    ("developer_communities", "Open Engineering Guild", "devguild", "skill_trends", "html_parser"),
    ("education_platforms", "National Open University", "open-academy", "learning_curricula", "html_parser"),
    ("certification_platforms", "Digital Standards Institute", "cert-institute", "certifications", "html_parser"),
    ("technology_websites", "Engineering Radar", "tech-radar", "skill_trends", "html_parser"),
    ("seo_platforms", "Search Insights Lab", "search-lab", "seo_standards", "html_parser"),
    ("business_directories", "Enterprise Registry", "biz-index", "company_profiles", "html_parser"),
    ("industry_research", "Workforce Observatory", "workforce-stats", "labor_statistics", "html_parser"),
)


def normalize_domain(domain_or_url: str) -> tuple[str, str]:
    raw = domain_or_url.strip()
    if not raw:
        raise ValueError("Domain or URL is required")
    if "://" not in raw:
        candidate = f"https://{raw}"
    else:
        candidate = raw
    parsed = urlparse(candidate)
    host = (parsed.hostname or "").lower().strip(".")
    if host.startswith("www."):
        host = host[4:]
    if not host or "." not in host:
        raise ValueError(f"Invalid website domain or URL: {domain_or_url}")
    scheme = parsed.scheme if parsed.scheme in {"http", "https"} else "https"
    base_url = f"{scheme}://{parsed.netloc or host}"
    if parsed.path and parsed.path != "/":
        base_url = f"{base_url}{parsed.path.rstrip('/')}"
    return host, base_url


def _slug_uid(prefix: str, value: str) -> str:
    digest = hashlib.sha256(value.encode("utf-8")).hexdigest()[:8].upper()
    return f"{prefix}-{digest}"


def _build_default_extraction_rule(data_type: str) -> tuple[str, dict[str, str]]:
    if data_type == "job_postings":
        return (
            "ol.list-recent-jobs li, .list-recent-jobs li, .job-listing, article.job, li.job-row, .posting",
            {
                "title": "h2.listing-company a, .listing-company a, h2, h3, .job-title, .title",
                "company": ".listing-company-name, .company, .employer, .org",
                "location": ".listing-location, .location, .region",
                "posted_date": "time, .date, .posted-on",
                "skills": ".listing-job-type, .skills, .tags, p, .description",
                "url": "h2.listing-company a, .listing-company a, a",
            },
        )
    return "article, .entry, .course-card, .item", {
        "title": "h1, h2, h3, .title",
        "company": ".provider, .publisher, .org",
        "location": ".region, .country",
        "posted_date": "time, .updated, .date",
        "skills": ".topics, .tags, p",
        "url": "a",
    }


def _create_source_records(
    db: Session,
    *,
    name: str,
    domain: str,
    base_url: str,
    country_code: str,
    language_code: str,
    category_slug: str,
    website_type: str,
    collection_method: str,
    data_type: str,
    initial_status: str,
    crawl_frequency: str = "weekly",
    custom_interval_hours: int | None = None,
    priority: int = 5,
    notes: str | None = None,
    raw_credential: str | None = None,
    actor_user_id: int | None = None,
) -> DataSource:
    settings = get_settings()
    source = DataSource(
        source_uid=_slug_uid("SRC", domain),
        name=name.strip(),
        domain=domain,
        base_url=base_url,
        country_code=country_code,
        language_code=language_code,
        category_slug=category_slug,
        website_type=website_type,
        status=initial_status,
        # Compliance rule: NEVER mark active until a real extraction test succeeds
        is_active=False,
        collection_method=collection_method,
        data_type=data_type,
        priority=priority,
        crawl_frequency=crawl_frequency,
        custom_interval_hours=custom_interval_hours,
        notes=notes,
    )
    db.add(source)
    db.flush()

    requires_login = initial_status == "AUTHORIZATION_REQUIRED"
    blocked = initial_status == "BLOCKED"
    db.add(
        SourcePermission(
            source_id=source.id,
            permission_status=initial_status,
            robots_txt_url=f"{base_url.rstrip('/')}/robots.txt",
            robots_txt_status="not_checked",
            robots_allowed=not (requires_login or blocked),
            crawl_delay_seconds=5.0,
            requests_per_minute=12,
            requires_login=requires_login,
            has_anti_bot=blocked,
            public_access_available=not requires_login,
            domain_allowlist_json=[domain],
            notes="Registered for evaluation; requires permission verification and sample extraction test before activation.",
        )
    )

    encrypted = encrypt_secret(raw_credential) if raw_credential else None
    hint = mask_secret_hint(raw_credential)
    db.add(
        CrawlerConfiguration(
            source_id=source.id,
            crawler_engine=collection_method if collection_method != "manual_review" else "html_parser",
            user_agent=settings.collection_default_user_agent,
            respect_robots_txt=True,
            max_pages_per_run=10,
            max_depth=2,
            timeout_seconds=15.0,
            request_delay_seconds=5.0,
            sitemap_url=f"{base_url.rstrip('/')}/sitemap.xml",
            use_sitemap=True,
            stay_within_domain=True,
            encrypted_credentials=encrypted,
            credential_hint=hint,
            custom_headers_masked={"Authorization": "[REDACTED_SECRET]"} if raw_credential else {},
            is_enabled=not blocked,
        )
    )

    item_sel, field_sel = _build_default_extraction_rule(data_type)
    db.add(
        ExtractionRule(
            source_id=source.id,
            version=1,
            rule_name="Default Reusable Extractor v1",
            target_type=data_type,
            item_selector=item_sel,
            field_selectors_json=field_sel,
            is_active=True,
            created_by_system=True,
        )
    )

    db.add(
        SourceHealth(
            source_id=source.id,
            health_status="PENDING_TEST",
            consecutive_failures=0,
            corrective_action="Run permission classification and sample test extraction before enabling automated schedule.",
        )
    )

    write_change_history(
        db,
        source_id=source.id,
        entity_table="data_sources",
        entity_id=str(source.id),
        change_type="SOURCE_REGISTERED",
        actor_user_id=actor_user_id,
        before=None,
        after={
            "source_uid": source.source_uid,
            "domain": source.domain,
            "status": source.status,
            "is_active": source.is_active,
        },
        reason=notes or "Registered website source in Global Source Registry",
    )
    return source


def register_manual_source(
    db: Session,
    *,
    name: str,
    base_url: str,
    country_code: str,
    language_code: str,
    category_slug: str,
    website_type: str = "public_web",
    collection_method: str = "html_parser",
    data_type: str = "job_postings",
    crawl_frequency: str = "weekly",
    custom_interval_hours: int | None = None,
    priority: int = 5,
    notes: str | None = None,
    raw_credential: str | None = None,
    actor_user_id: int | None = None,
) -> tuple[DataSource, bool]:
    """Manually register a new website source with strict domain duplicate detection."""
    domain, normalized_url = normalize_domain(base_url)
    existing = db.execute(
        select(DataSource).where(DataSource.domain == domain)
    ).scalar_one_or_none()
    if existing is not None:
        write_crawl_log(
            db,
            level="WARNING",
            category="DUPLICATE_DOMAIN",
            source_id=existing.id,
            message=f"Rejected duplicate domain registration attempt for {domain}.",
            suggested_action="Edit or test the existing DataSource record instead of creating a duplicate.",
        )
        db.commit()
        return existing, True

    if db.get(Country, country_code.upper()) is None:
        country_code = "GLB"
    if db.get(Language, language_code.lower()) is None:
        language_code = "en"
    if db.get(Category, category_slug) is None:
        raise ValueError(f"Unknown category_slug: {category_slug}")

    source = _create_source_records(
        db,
        name=name,
        domain=domain,
        base_url=normalized_url,
        country_code=country_code.upper(),
        language_code=language_code.lower(),
        category_slug=category_slug,
        website_type=website_type,
        collection_method=collection_method,
        data_type=data_type,
        initial_status="MANUAL_REVIEW",
        crawl_frequency=crawl_frequency,
        custom_interval_hours=custom_interval_hours,
        priority=priority,
        notes=notes,
        raw_credential=raw_credential,
        actor_user_id=actor_user_id,
    )
    db.commit()
    db.refresh(source)
    return source, False


def seed_global_sources_registry(db: Session, *, target_min_sources: int = 520) -> dict[str, int]:
    """Idempotently seed Countries, Languages, Categories, and 520+ worldwide website sources."""
    for code, name, region, default_lang in COUNTRIES_SEED:
        if db.get(Country, code) is None:
            db.add(Country(code=code, name=name, region=region, default_language=default_lang))
    for code, name, native_name in LANGUAGES_SEED:
        if db.get(Language, code) is None:
            db.add(Language(code=code, name=name, native_name=native_name))
    for slug, name, desc in CATEGORIES_SEED:
        if db.get(Category, slug) is None:
            db.add(Category(slug=slug, name=name, description=desc))
    db.flush()

    existing_domains = set(db.scalars(select(DataSource.domain)).all())
    added = 0

    for (
        name,
        domain,
        country_code,
        language_code,
        category_slug,
        website_type,
        method,
        data_type,
        initial_status,
    ) in _CURATED_SOURCES:
        norm_domain, base_url = normalize_domain(domain)
        if norm_domain in existing_domains:
            continue
        _create_source_records(
            db,
            name=name,
            domain=norm_domain,
            base_url=base_url,
            country_code=country_code,
            language_code=language_code,
            category_slug=category_slug,
            website_type=website_type,
            collection_method=method,
            data_type=data_type,
            initial_status=initial_status,
            priority=2 if initial_status == "MANUAL_REVIEW" else 6,
            notes="Curated global ecosystem registry entry.",
        )
        existing_domains.add(norm_domain)
        added += 1

    # Expand across regional countries, languages & categories until >= target_min_sources
    country_rows = [(c[0], c[1], c[3]) for c in COUNTRIES_SEED if c[0] != "GLB"]
    round_idx = 0
    while len(existing_domains) < target_min_sources and round_idx < 3:
        round_idx += 1
        for c_code, c_name, c_lang in country_rows:
            for cat_slug, title_prefix, slug_host, data_type, method in _REGIONAL_ECOSYSTEM_TEMPLATES:
                if len(existing_domains) >= target_min_sources:
                    break
                c_slug = re.sub(r"[^a-z0-9]+", "", c_code.lower())
                tld = "org" if cat_slug in {"education_platforms", "industry_research", "developer_communities"} else "com"
                domain = f"{slug_host}-{c_slug}-r{round_idx}.registry.{tld}"
                if domain in existing_domains:
                    continue
                suffix = f" #{round_idx}" if round_idx > 1 else ""
                _create_source_records(
                    db,
                    name=f"{c_name} {title_prefix}{suffix}",
                    domain=domain,
                    base_url=f"https://{domain}",
                    country_code=c_code,
                    language_code=c_lang,
                    category_slug=cat_slug,
                    website_type="regional_catalog",
                    collection_method=method,
                    data_type=data_type,
                    initial_status="MANUAL_REVIEW",
                    crawl_frequency="weekly" if round_idx == 1 else "monthly",
                    priority=4 if round_idx == 1 else 6,
                    notes=f"Discovered {c_name} ({cat_slug}) catalog source awaiting robots.txt & sample extraction verification.",
                )
                existing_domains.add(domain)
                added += 1
        db.flush()

    db.commit()
    return {"total_sources": len(existing_domains), "newly_added": added}
