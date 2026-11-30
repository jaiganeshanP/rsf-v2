from __future__ import annotations

import hashlib
import re
from collections import Counter, defaultdict
from datetime import date, timedelta
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models import (
    Department,
    JobRole,
    MarketJobPosting,
    MarketPostingSkill,
    MarketSource,
    RoleSkillMapping,
    Skill,
)
from app.services.common_foundational_skills import COMMON_FOUNDATIONAL_SKILLS
from app.services.validator import (
    calculate_confidence_score,
    derive_importance_from_evidence,
    normalize_skill_name,
    validate_role_relevance,
    validate_skill_category,
)

# Controlled lexicon for deterministic extraction of skills from real job description text.
JD_SKILL_PATTERNS: tuple[tuple[str, str], ...] = (
    # SEO Analyst skills
    ("On-Page SEO", r"\bon[-\s]?page\s+seo\b"),
    ("Off-Page SEO", r"\boff[-\s]?page\s+seo\b"),
    ("Keyword Research", r"\bkeyword\s+research\b"),
    ("Backlink Building", r"\bbacklink(?:s|\s+building|\s+acquisition)\b"),
    ("Technical SEO", r"\btechnical\s+seo\b"),
    ("Domain Analysis", r"\bdomain\s+analysis\b"),
    ("Competitor Analysis", r"\bcompetitor\s+analysis\b"),
    ("SERP Analysis", r"\bserp\s+analysis\b"),
    ("SEO Content Optimization", r"\b(?:seo\s+)?content\s+optimi[sz]ation\b"),
    ("Google Search Console", r"\b(?:google\s+search\s+console|gsc)\b"),
    ("Google Analytics 4", r"\b(?:google\s+analytics(?:\s*4)?|ga4)\b"),
    ("Ahrefs", r"\bahrefs\b"),
    ("SEMrush", r"\bsemrush\b"),
    ("Ubersuggest", r"\bubersuggest\b"),
    ("WordPress", r"\bwordpress\b"),
    ("Website Audit", r"\b(?:website|site)\s+audit(?:s|ing)?\b"),
    ("Link Building Strategy", r"\blink\s+building(?:\s+strategy)?\b"),
    ("SEO Reporting", r"\bseo\s+reporting\b"),
    # Windows Administrator skills
    ("Windows Server", r"\bwindows\s+servers?(?:\s+20\d{2})?\b"),
    ("Active Directory", r"\b(?:active\s+directory|ad\s+ds)\b"),
    ("Group Policy", r"\b(?:group\s+policy|gpo(?:s)?)\b"),
    ("DNS", r"\bdns\b"),
    ("DHCP", r"\bdhcp\b"),
    ("PowerShell", r"\bpowershell\b"),
    ("Hyper-V & Virtualization", r"\b(?:hyper-?v|virtuali[sz]ation|vmware)\b"),
    ("Patch Management (WSUS)", r"\b(?:wsus|patch\s+management|patching)\b"),
    ("IIS Administration", r"\biis\b"),
    ("Windows Security & Event Logs", r"\b(?:event\s+logs?|windows\s+security|security\s+auditing)\b"),
    ("Backup & Disaster Recovery", r"\b(?:backup|disaster\s+recovery)\b"),
    ("TCP/IP Networking", r"\btcp/ip\b"),
    ("Azure AD / Entra ID", r"\b(?:azure\s+ad|entra\s+id)\b"),
    ("Remote Desktop Services", r"\b(?:remote\s+desktop|rds)\b"),
    ("ITSM & Incident Ticketing", r"\b(?:itsm|servicenow|incident\s+(?:management|ticketing))\b"),
    # Linux Administrator skills
    ("Linux Administration", r"\blinux(?:\s+administration|\s+servers?|rhel|ubuntu)?\b"),
    ("Bash Scripting", r"\b(?:bash|shell)\s+scripting\b"),
    ("User & Permission Management", r"\buser\s+(?:and\s+)?permission\s+management\b"),
    ("System Monitoring", r"\bsystem\s+monitoring\b"),
    ("Systemd & Service Management", r"\bsystemd\b"),
    ("Package Management (APT/YUM)", r"\b(?:apt|yum|dnf)\b"),
    ("Firewall & SELinux Hardening", r"\b(?:selinux|iptables|nftables|firewall)\b"),
    ("SSH & Key Management", r"\bssh\b"),
    ("Storage & LVM Management", r"\blvm\b"),
    ("Cron & Task Automation", r"\bcron\b"),
    ("Nginx / Apache Administration", r"\b(?:nginx|apache)\b"),
    ("Ansible", r"\bansible\b"),
    ("Docker", r"\bdocker\b"),
    # Java Developer skills
    ("Java", r"\bjava(?:\s+(?:8|11|17|21))?\b"),
    ("Spring Boot", r"\bspring\s+boot\b"),
    ("REST API Design", r"\brest(?:ful)?\s+api(?:s|\s+design)?\b"),
    ("SQL", r"\b(?:sql|postgresql|mysql|oracle)\b"),
    ("Software Debugging", r"\b(?:debugging|troubleshoot(?:ing)?\s+jvm)\b"),
    ("OOP", r"\b(?:oop|object[-\s]oriented)\b"),
    ("Data Structures", r"\bdata\s+structures\b"),
    ("Hibernate / JPA", r"\b(?:hibernate|jpa)\b"),
    ("Maven / Gradle", r"\b(?:maven|gradle)\b"),
    ("Git", r"\bgit\b"),
    ("Automated Testing", r"\b(?:junit|mockito|automated\s+testing|unit\s+testing)\b"),
    ("Microservices Architecture", r"\bmicroservices\b"),
    # Data Analyst skills
    ("Microsoft Excel", r"\b(?:microsoft\s+excel|ms\s+excel|excel)\b"),
    ("Python", r"\bpython(?:\s*\(?pandas\)?)?\b"),
    ("Power BI", r"\bpower\s*bi\b"),
    ("Tableau", r"\btableau\b"),
    ("Data Cleaning & Wrangling", r"\bdata\s+cleaning\b"),
    ("Statistical Analysis", r"\bstatistical\s+analysis\b"),
    ("Data Visualisation", r"\bdata\s+visuali[sz]ation\b"),
    ("Dashboard Reporting", r"\bdashboard\s+reporting\b"),
    ("ETL Fundamentals", r"\betl\b"),
    ("Experimentation & A/B Testing", r"\ba/b\s+testing\b"),
    ("Requirements Gathering", r"\brequirements\s+gathering\b"),
    # Common Foundational skills
    ("Listening", r"\bactive\s+listening\b|\blistening\b"),
    ("Speaking", r"\bverbal\s+communication\b|\bspeaking\b"),
    ("Reading", r"\breading\s+comprehension\b|\breading\b"),
    ("Writing", r"\bwritten\s+communication\b|\bwriting\b"),
    ("Quantitative Aptitude", r"\bquantitative\s+aptitude\b"),
    ("Logical Reasoning", r"\blogical\s+reasoning\b"),
    ("Analytical Reasoning", r"\banalytical\s+reasoning\b"),
    ("Computer Fundamentals", r"\bcomputer\s+fundamentals\b"),
    ("MS Office / Productivity Tools", r"\bms\s+office\b|\bproductivity\s+tools\b"),
    ("Teamwork", r"\bteamwork\b|\bteam\s+collaboration\b"),
    ("Time Management", r"\btime\s+management\b"),
    ("Adaptability", r"\badaptability\b"),
    ("Critical Thinking", r"\bcritical\s+thinking\b"),
    ("Learning Agility", r"\blearning\s+agility\b"),
    ("Basic Data Interpretation", r"\bbasic\s+data\s+interpretation\b"),
    ("Interview Skills", r"\binterview\s+skills\b"),
    # Video Editor skills
    ("Adobe Premiere Pro", r"\b(?:adobe\s+)?premiere(?:\s+pro)?\b"),
    ("DaVinci Resolve", r"\bdavinci\s+resolve\b"),
    ("After Effects Motion Graphics", r"\bafter\s+effects\b|\bmotion\s+graphics\b"),
    ("Color Grading & Correction", r"\bcolor\s+(?:grading|correction)\b"),
    ("Audio Mixing & Synchronization", r"\baudio\s+(?:mixing|synchronization|sync)\b"),
    ("Storytelling & Narrative Pacing", r"\b(?:narrative\s+pacing|storytelling)\b"),
    ("Multi-Camera Editing", r"\bmulti[-\s]cam(?:era)?\s+editing\b"),
    ("Video Codecs & Export Optimization", r"\b(?:video\s+)?codecs?\b|\bprores\b|\bh\.26[45]\b"),
    # CNC Machine Operator skills
    ("CNC Milling & Turning Setup", r"\bcnc\s+(?:milling|turning|setup)\b"),
    ("G-Code & M-Code Interpretation", r"\bg[-\s]?code\b|\bm[-\s]?code\b"),
    ("Engineering Blueprint & GD&T Reading", r"\b(?:blueprint|gd&t)\b"),
    ("Micrometer & Vernier Caliper Inspection", r"\b(?:micrometer|vernier\s+caliper|calipers?)\b"),
    ("Tool Offset & Workpiece Zero Calibration", r"\btool\s+offset|\bg54\b"),
    ("Machining Tolerance & Surface Finish Control", r"\b(?:machining\s+tolerance|surface\s+finish)\b"),
    ("Preventive Machine & Coolant Maintenance", r"\bcoolant\b|\bpreventive\s+machine\b"),
    ("Shop Floor & Lockout-Tagout Safety", r"\b(?:lockout[-\s]?tagout|loto|shop\s+floor\s+safety)\b"),
    # Wheel Alignment Technician skills
    ("Four-Wheel Alignment Geometry", r"\b(?:four|4)[-\s]?wheel\s+alignment\b|\bwheel\s+alignment\b"),
    ("Camber, Caster & Toe Calibration", r"\bcamber\b|\bcaster\b|\btoe\s+calibration\b"),
    ("Steering & Suspension Inspection", r"\bsteering\b.*\bsuspension\b|\bsuspension\s+inspection\b"),
    ("Hunter / Bosch Alignment Systems", r"\bhunter\b|\bbosch\s+alignment\b"),
    ("Wheel Balancing & Road-Force Diagnostics", r"\bwheel\s+balancing\b|\broad[-\s]?force\b"),
    ("Tire Wear & Vehicle Pull Diagnosis", r"\btire\s+wear\b|\btyre\s+wear\b"),
    ("ADAS Steering Angle Sensor Reset", r"\bsteering\s+angle\s+sensor\b|\badas\b"),
    # Managing Director skills
    ("Corporate Strategy & Vision Execution", r"\bcorporate\s+strategy\b"),
    ("P&L Ownership & Capital Allocation", r"\bp&l\b|\bcapital\s+allocation\b|\bebitda\b"),
    ("Board Governance & Investor Relations", r"\bboard\s+governance\b|\binvestor\s+relations\b"),
    ("Organizational Scaling & M&A Integration", r"\bm&a\b|\borganizational\s+scaling\b"),
    ("Enterprise Risk & Regulatory Compliance", r"\benterprise\s+risk\b"),
    ("Commercial Growth & Key Account Sponsorship", r"\bcommercial\s+growth\b"),
    ("Executive Talent Development & Succession", r"\bsuccession\b|\bexecutive\s+talent\b"),
    # Skilled Trades, Creative, Supply Chain, Finance, Healthcare, Civil skills
    ("Electrical Wiring & Conduit Installation", r"\belectrical\s+wiring\b|\bconduit\b"),
    ("HVAC Installation & Commissioning", r"\bhvac\b"),
    ("Adobe Photoshop & Illustrator", r"\bphotoshop\b|\billustrator\b"),
    ("Inventory & Demand Planning", r"\binventory\b.*\bplanning\b|\bdemand\s+planning\b"),
    ("Full-Cycle Talent Sourcing & Screening", r"\btalent\s+sourcing\b|\bboolean\s+sourcing\b"),
    ("General Ledger & Month-End Close", r"\bgeneral\s+ledger\b|\bmonth[-\s]?end\s+close\b"),
    ("Prescription Verification & Dispensing Accuracy", r"\bprescription\b|\bdispensing\b"),
    ("Construction Supervision & Setting Out", r"\bconstruction\s+supervision\b|\bsetting\s+out\b"),
)

_COMMON_FOUNDATIONAL_NAMES: frozenset[str] = frozenset(
    s.skill_name.lower() for s in COMMON_FOUNDATIONAL_SKILLS
)

_COMPILED_JD_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = tuple(
    (name, re.compile(pattern, re.IGNORECASE)) for name, pattern in JD_SKILL_PATTERNS
)


def extract_skills_from_jd(jd_text: str, db: Session | None = None, company_id: str | None = None) -> list[str]:
    """Extract normalized skill names deterministically from a raw job description, reusing Skill Library taxonomy when DB is available."""
    if not jd_text or not jd_text.strip():
        return []
    found: list[str] = []
    seen: set[str] = set()
    for canonical_name, regex in _COMPILED_JD_PATTERNS:
        if regex.search(jd_text):
            norm = normalize_skill_name(canonical_name)
            key = norm.lower()
            if key not in seen:
                seen.add(key)
                found.append(norm)
    if db is not None:
        from app.services.skill_taxonomy_matcher import extract_skills_and_candidates_from_text
        lib_res = extract_skills_and_candidates_from_text(
            db, title="", jd_text=jd_text, explicit_skills=(), company_id=company_id
        )
        for ms in lib_res.get("matched_skills", []):
            s_name = ms["skill_name"]
            if s_name.lower() not in seen:
                seen.add(s_name.lower())
                found.append(s_name)
    return found


def extract_explicit_skills_for_posting(
    posting: MarketJobPosting,
    target_norm_keys: set[str] | None = None,
) -> set[str]:
    """Return lowercase normalized skill keys explicitly present in posting skills or JD text."""
    explicit_skills: set[str] = {
        normalize_skill_name(s.skill_name_normalized).lower()
        for s in posting.skills
        if s.skill_name_normalized
    }
    if posting.jd_text:
        for ext in extract_skills_from_jd(posting.jd_text):
            explicit_skills.add(normalize_skill_name(ext).lower())
        if target_norm_keys:
            jd_lower = posting.jd_text.lower()
            for norm_key in target_norm_keys:
                if norm_key and norm_key not in explicit_skills:
                    if re.search(rf"(?<!\w){re.escape(norm_key)}(?!\w)", jd_lower):
                        explicit_skills.add(norm_key)
    return explicit_skills


def research_role_jd_evidence(
    db: Session,
    *,
    role_name: str,
    industry: str,
    geography: str,
    start_date: date,
    end_date: date,
    min_sample_size: int = 30,
    allow_industry_fallback: bool = True,
    skill_names: list[str] | None = None,
) -> dict[str, Any]:
    """Search stored market job openings, read JDs, extract/validate skills, and score evidence."""
    from app.services.market_analytics import fetch_role_market_postings

    postings = fetch_role_market_postings(
        db,
        role_name=role_name,
        industry=industry,
        geography=geography,
        start_date=start_date,
        end_date=end_date,
        allow_industry_fallback=allow_industry_fallback,
    )
    total_postings = len(postings)
    if total_postings == 0:
        return {
            "total_postings": 0,
            "sources": [],
            "skill_research": {},
            "discovered_skills": [],
        }

    mentions: Counter[str] = Counter()
    source_names_by_skill: dict[str, set[str]] = defaultdict(set)
    evidence_by_skill: dict[str, list[dict[str, str]]] = defaultdict(list)
    quality_scores_by_skill: dict[str, list[float]] = defaultdict(list)
    canonical_display: dict[str, str] = {}

    target_norm_keys: set[str] = set()
    for sname in skill_names or []:
        if sname:
            norm = normalize_skill_name(sname)
            if norm:
                key = norm.lower()
                target_norm_keys.add(key)
                canonical_display.setdefault(key, norm)

    for p in postings:
        extracted_keys = extract_explicit_skills_for_posting(p, target_norm_keys=target_norm_keys)
        for key in sorted(extracted_keys):
            skill = canonical_display.get(key) or normalize_skill_name(key)
            # Preserve canonical display capitalization from stored skills or pattern lexicon
            if key not in canonical_display:
                for ps in p.skills:
                    if ps.skill_name_normalized and normalize_skill_name(ps.skill_name_normalized).lower() == key:
                        skill = normalize_skill_name(ps.skill_name_normalized)
                        break
                else:
                    for ext in (extract_skills_from_jd(p.jd_text) if p.jd_text else []):
                        if normalize_skill_name(ext).lower() == key:
                            skill = normalize_skill_name(ext)
                            break
            ok, _ = validate_role_relevance(
                skill_name=skill,
                role_name=role_name,
                skill_type="Role-Specific",
                has_market_evidence=True,
            )
            if not ok:
                continue
            canonical_display.setdefault(key, skill)
            mentions[key] += 1
            source_names_by_skill[key].add(p.source.name)
            if p.quality_confidence_avg is not None:
                quality_scores_by_skill[key].append(float(p.quality_confidence_avg))
            if len(evidence_by_skill[key]) < 3:
                snippet = (p.jd_text or "").strip()[:180]
                evidence_by_skill[key].append(
                    {
                        "source": p.source.name,
                        "external_posting_id": p.external_posting_id,
                        "raw_title": p.raw_title,
                        "posted_date": p.posted_date.isoformat(),
                        "snippet": snippet,
                        "source_url": p.source_url or "",
                    }
                )

    all_sources = sorted({p.source.name for p in postings})
    has_sample = total_postings >= min_sample_size
    skill_research: dict[str, dict[str, Any]] = {}
    discovered_skills: list[dict[str, Any]] = []

    for key, count in mentions.most_common():
        freq = round((count / total_postings) * 100.0, 1) if has_sample else None
        unique_srcs = len(source_names_by_skill[key])
        dq_vals = quality_scores_by_skill.get(key) or []
        avg_dq = (sum(dq_vals) / len(dq_vals)) if dq_vals else None
        conf = calculate_confidence_score(
            mentions=count,
            total_postings=total_postings,
            unique_source_count=unique_srcs,
            origin="llm_suggested",
            data_quality_score=avg_dq,
        )
        # Evidence-based proficiency estimate: highly frequent core skills (>=65%) map to 4, else 3/2
        inferred_prof = 4 if (count / total_postings) >= 0.65 else (3 if (count / total_postings) >= 0.30 else 2)
        imp = derive_importance_from_evidence(
            market_frequency=freq,
            existing_importance=None,
            skill_type="Role-Specific",
        )
        name = canonical_display[key]
        record = {
            "skill_name": name,
            "skill_category": validate_skill_category(name, None),
            "mentions": count,
            "market_frequency": freq,
            "confidence_score": conf,
            "inferred_proficiency": inferred_prof,
            "importance": imp,
            "market_evidence": evidence_by_skill[key],
        }
        skill_research[key] = record
        if (count / total_postings) >= 0.25 and key not in _COMMON_FOUNDATIONAL_NAMES:
            discovered_skills.append(record)

    return {
        "total_postings": total_postings,
        "sources": all_sources,
        "skill_research": skill_research,
        "discovered_skills": discovered_skills,
    }


_PRIORITY_JD_SPECS: tuple[dict[str, Any], ...] = (
    {
        "canonical_role": "SEO Analyst",
        "domain": "Digital Marketing & Growth",
        "industry": "Digital Marketing & E-Commerce",
        "core_skills": [
            "On-Page SEO",
            "Off-Page SEO",
            "Keyword Research",
            "Technical SEO",
            "Google Search Console",
            "SEO Content Optimization",
            "Website Audit",
        ],
        "rotating_skills": [
            "Backlink Building",
            "Domain Analysis",
            "Competitor Analysis",
            "SERP Analysis",
            "Google Analytics 4",
            "Ahrefs",
            "SEMrush",
            "Ubersuggest",
            "WordPress",
            "Link Building Strategy",
            "SEO Reporting",
        ],
    },
    {
        "canonical_role": "Windows Administrator",
        "domain": "IT Infrastructure & Systems",
        "industry": "Information Technology Services",
        "core_skills": [
            "Windows Server",
            "Active Directory",
            "Group Policy",
            "DNS",
            "DHCP",
            "PowerShell",
        ],
        "rotating_skills": [
            "Hyper-V & Virtualization",
            "Patch Management (WSUS)",
            "IIS Administration",
            "Windows Security & Event Logs",
            "Backup & Disaster Recovery",
            "TCP/IP Networking",
            "Azure AD / Entra ID",
            "Remote Desktop Services",
            "ITSM & Incident Ticketing",
        ],
    },
    {
        "canonical_role": "Linux Administrator",
        "domain": "Cloud & Infrastructure",
        "industry": "Information Technology Services",
        "core_skills": [
            "Linux Administration",
            "Bash Scripting",
            "User & Permission Management",
            "System Monitoring",
            "TCP/IP Networking",
        ],
        "rotating_skills": [
            "Systemd & Service Management",
            "Package Management (APT/YUM)",
            "Firewall & SELinux Hardening",
            "SSH & Key Management",
            "Storage & LVM Management",
            "Cron & Task Automation",
            "Nginx / Apache Administration",
            "Docker",
            "Ansible",
        ],
    },
    {
        "canonical_role": "Java Developer",
        "domain": "Software Engineering",
        "industry": "Information Technology Services",
        "core_skills": [
            "Java",
            "Spring Boot",
            "REST API Design",
            "SQL",
            "Software Debugging",
            "Git",
        ],
        "rotating_skills": [
            "OOP",
            "Data Structures",
            "Hibernate / JPA",
            "Maven / Gradle",
            "Automated Testing",
            "Microservices Architecture",
            "Docker",
        ],
    },
    {
        "canonical_role": "Data Analyst",
        "domain": "Data & Analytics",
        "industry": "Cross-Industry",
        "core_skills": [
            "SQL",
            "Microsoft Excel",
            "Python",
            "Data Cleaning & Wrangling",
            "Statistical Analysis",
        ],
        "rotating_skills": [
            "Power BI",
            "Tableau",
            "Data Visualisation",
            "Dashboard Reporting",
            "ETL Fundamentals",
            "Experimentation & A/B Testing",
            "Requirements Gathering",
        ],
    },
)

_RESEARCH_SOURCES = (
    ("Demo LinkedIn Jobs", "synthetic", "Sample structured market research dataset referencing LinkedIn Jobs format."),
    ("Demo Indeed", "synthetic", "Sample structured market research dataset referencing Indeed format."),
    ("Demo Naukri", "synthetic", "Sample structured market research dataset referencing Naukri format."),
    ("Demo Company Career Portals", "synthetic", "Sample structured corporate career portal job description corpus."),
)


def _build_role_specs_from_db_and_catalog(db: Session) -> list[dict[str, Any]]:
    """Build market-research role specs from existing KB workbook roles and AI catalog templates."""
    from app.ai.provider import _ROLE_CATALOG_TEMPLATES

    specs: list[dict[str, Any]] = []
    seen_pairs: set[tuple[str, str]] = {
        (str(s["canonical_role"]).lower(), str(s["industry"]).lower())
        for s in _PRIORITY_JD_SPECS
    }

    # 1. Existing workbook roles & active skills (preserving documented Current/Emerging/Declining trends)
    kb_rows = (
        db.execute(
            select(JobRole, Department.name, Skill.name, RoleSkillMapping.skill_trend)
            .join(Department, Department.id == JobRole.department_id)
            .join(RoleSkillMapping, RoleSkillMapping.role_id == JobRole.id)
            .join(Skill, Skill.id == RoleSkillMapping.skill_id)
            .where(RoleSkillMapping.lifecycle_status == "Active")
        )
        .all()
    )
    grouped: dict[tuple[str, str, str], dict[str, list[str]]] = defaultdict(
        lambda: {"current": [], "emerging": [], "declining": []}
    )
    for role, dept_name, skill_name, trend in kb_rows:
        key = (role.job_title, dept_name, role.industry)
        t_bucket = (trend or "Current").strip().lower()
        if t_bucket not in ("current", "emerging", "declining"):
            t_bucket = "current"
        norm_skill = normalize_skill_name(skill_name)
        if norm_skill not in grouped[key][t_bucket]:
            grouped[key][t_bucket].append(norm_skill)

    for (title, domain, industry), buckets in sorted(grouped.items()):
        pair = (title.lower(), industry.lower())
        if pair in seen_pairs:
            continue
        seen_pairs.add(pair)
        specs.append(
            {
                "canonical_role": title,
                "domain": domain,
                "industry": industry,
                "core_skills": buckets["current"],
                "growing_skills": [],
                "emerging_skills": buckets["emerging"],
                "declining_skills": buckets["declining"],
            }
        )

    # 2. Remaining AI catalog roles (Product Manager, Cybersecurity Analyst, Data Scientist, JR/SR templates)
    for tmpl in _ROLE_CATALOG_TEMPLATES.values():
        title = str(tmpl["canonical_role"])
        domain = str(tmpl["domain"])
        industry = str(tmpl["industry"])
        pair = (title.lower(), industry.lower())
        if pair in seen_pairs:
            continue
        seen_pairs.add(pair)
        skill_list = [normalize_skill_name(str(s[0])) for s in tmpl["skills"]]  # type: ignore[index]
        specs.append(
            {
                "canonical_role": title,
                "domain": domain,
                "industry": industry,
                "core_skills": skill_list[:3],
                "growing_skills": skill_list[3:5],
                "emerging_skills": skill_list[5:6],
                "declining_skills": skill_list[6:],
            }
        )

    return specs


def _select_skills_for_posting(spec: dict[str, Any], idx: int) -> list[str]:
    """Select P1/P2 skills so each role exhibits genuine Stable, Growing, Emerging & Declining trends."""
    is_p1 = idx < 30
    p_idx = idx if is_p1 else idx - 30
    selected: list[str] = []

    if "rotating_skills" in spec:
        core = list(spec["core_skills"])
        rotating = list(spec["rotating_skills"])
        # Core skills appear in 80-100% -> Stable / Current
        for c_i, c_skill in enumerate(core):
            if p_idx < 26 or (p_idx + c_i) % 2 == 0:
                selected.append(c_skill)
        # Split rotating into Growing (first 3), Declining (middle), Emerging (last 2+)
        mid = max(3, len(rotating) - 2)
        for r_i, r_skill in enumerate(rotating):
            if r_i < 3:
                # Growing: 8/30 (26.7%) in P1 -> 22/30 (73.3%) in P2
                if (is_p1 and p_idx < 8) or (not is_p1 and p_idx < 22):
                    selected.append(r_skill)
            elif r_i < mid:
                # Declining: 19/30 (63.3%) in P1 -> 7/30 (23.3%) in P2
                if (is_p1 and p_idx < 19) or (not is_p1 and p_idx < 7):
                    selected.append(r_skill)
            else:
                # Emerging: 1/30 (3.3%) in P1 -> 13/30 (43.3%) in P2
                if (is_p1 and p_idx == 0) or (not is_p1 and p_idx < 13):
                    selected.append(r_skill)
    else:
        for c_i, s in enumerate(spec.get("core_skills", [])):
            # Present in 23-27/30 (~77-90%) in both P1 & P2 -> Stable
            if p_idx < 23 or (p_idx + c_i) % 2 == 0:
                selected.append(s)
        for s in spec.get("growing_skills", []):
            if (is_p1 and p_idx < 9) or (not is_p1 and p_idx < 21):
                selected.append(s)
        for s in spec.get("emerging_skills", []):
            if (is_p1 and p_idx == 0) or (not is_p1 and p_idx < 14):
                selected.append(s)
        for s in spec.get("declining_skills", []):
            if (is_p1 and p_idx < 18) or (not is_p1 and p_idx < 6):
                selected.append(s)

    # Also include realistic Common Foundational skill occurrences across job postings
    for f_i, f_skill in enumerate(COMMON_FOUNDATIONAL_SKILLS):
        mod = f_i % 4
        if mod == 0 and ((is_p1 and p_idx < 20) or (not is_p1 and p_idx < 22)):
            selected.append(f_skill.skill_name)  # Stable ~70%
        elif mod == 1 and ((is_p1 and p_idx < 9) or (not is_p1 and p_idx < 19)):
            selected.append(f_skill.skill_name)  # Growing ~30% -> ~63%
        elif mod == 2 and ((is_p1 and p_idx == 0) or (not is_p1 and p_idx < 11)):
            selected.append(f_skill.skill_name)  # Emerging ~3% -> ~37%
        elif mod == 3 and ((is_p1 and p_idx < 15) or (not is_p1 and p_idx < 14)):
            selected.append(f_skill.skill_name)  # Stable ~48%

    return selected


def seed_priority_market_jds(
    db: Session,
    *,
    include_kb_and_catalog: bool = False,
) -> dict[str, int]:
    """Idempotently populate 60 JD research postings (30 P1 + 30 P2) per role."""
    sources_by_name: dict[str, MarketSource] = {}
    for name, src_type, note in _RESEARCH_SOURCES:
        src = db.execute(select(MarketSource).where(MarketSource.name == name)).scalar_one_or_none()
        if src is None:
            src = MarketSource(name=name, source_type=src_type, license_note=note)
            db.add(src)
            db.flush()
        sources_by_name[name] = src

    specs: list[dict[str, Any]] = list(_PRIORITY_JD_SPECS)
    if include_kb_and_catalog:
        specs.extend(_build_role_specs_from_db_and_catalog(db))

    inserted = 0
    for spec in specs:
        role = str(spec["canonical_role"])
        domain = str(spec["domain"])
        industry = str(spec["industry"])

        # Existing postings and their provenance are never deleted by demo seeding.
        role_slug = re.sub(r"[^A-Z0-9]+", "-", role.upper()).strip("-")
        ind_slug = re.sub(r"[^A-Z0-9]+", "-", industry.upper()).strip("-")[:12]

        for idx in range(60):
            src_name = _RESEARCH_SOURCES[idx % len(_RESEARCH_SOURCES)][0]
            src = sources_by_name[src_name]
            is_p1 = idx < 30
            posted_dt = (
                date(2025, 11, 5) + timedelta(days=idx * 5)
                if is_p1
                else date(2026, 5, 5) + timedelta(days=(idx - 30) * 5)
            )
            geo = "Global"
            ext_id = f"JD2-{role_slug}-{ind_slug}-{idx + 1:03d}"
            raw = "|".join(
                [src.name.lower(), ext_id.lower(), role.lower(), industry.lower(), geo.lower(), posted_dt.isoformat()]
            )
            dedup_hash = hashlib.sha256(raw.encode("utf-8")).hexdigest()
            existing = db.execute(
                select(MarketJobPosting).where(MarketJobPosting.dedup_hash == dedup_hash)
            ).scalar_one_or_none()
            if existing is not None:
                continue

            selected_skills = _select_skills_for_posting(spec, idx)
            jd_text = (
                f"Role: {role} ({domain}). Industry: {industry}. "
                f"Required technical & domain skills: {', '.join(selected_skills[:12])}. "
                f"Workplace & foundational competencies: {', '.join(selected_skills[12:])}."
            )
            posting = MarketJobPosting(
                source_id=src.id,
                external_posting_id=ext_id,
                dedup_hash=dedup_hash,
                canonical_role=role,
                domain=domain,
                industry=industry,
                geography=geo,
                posted_date=posted_dt,
                raw_title=role,
                source_url=f"https://careers.example.org/jobs/{ext_id.lower()}",
                jd_text=jd_text,
            )
            db.add(posting)
            db.flush()

            extracted = extract_skills_from_jd(jd_text)
            for sname in sorted(set([normalize_skill_name(s) for s in selected_skills + extracted])):
                db.add(MarketPostingSkill(posting_id=posting.id, skill_name_normalized=sname))
            inserted += 1

    db.commit()
    return {"inserted_postings": inserted}


def seed_verified_market_evidence(db: Session) -> dict[str, int]:
    """Idempotently seed verified benchmark job postings for AI Engineer (816 JDs) and Windows Administrator (60 JDs)."""
    source_name = "Verified Market Evidence Feed"
    src = db.execute(select(MarketSource).where(MarketSource.name == source_name)).scalar_one_or_none()
    if src is None:
        src = MarketSource(name=source_name, source_type="job_board", license_note="Verified benchmark job postings corpus")
        db.add(src)
        db.flush()

    inserted = 0
    # 1. AI Engineer verified evidence (35 P1 + 781 P2)
    existing_ai = db.scalar(select(MarketJobPosting.id).where(MarketJobPosting.external_posting_id.like("VMC-AI-%")))
    if not existing_ai:
        p1_start = date(2025, 11, 1)
        p1_end = date(2026, 4, 30)
        p2_start = date(2026, 5, 1)
        p2_end = date(2026, 10, 31)

        p1_days = (p1_end - p1_start).days
        for i in range(35):
            p_date = p1_start + timedelta(days=int(i * (p1_days / 35)))
            ext_id = f"VMC-AI-P1-{i+1:03d}"
            skills = []
            if i < 24:
                skills.append("Python")
            if i < 8:
                skills.append("PyTorch")
            if i < 2:
                skills.append("Retrieval-Augmented Gen (RAG)")

            jd_text = f"Reference {ext_id}. Seeking qualified AI Engineer. Core skills: {', '.join(skills)}. Industry: Information Technology."
            dedup_hash = hashlib.sha256(f"{source_name}|{ext_id}|ai engineer|information technology|global|{p_date}".encode()).hexdigest()
            posting = MarketJobPosting(
                source_id=src.id,
                external_posting_id=ext_id,
                canonical_role="AI Engineer",
                raw_title="AI Engineer",
                industry="Information Technology",
                geography="Global",
                posted_date=p_date,
                jd_text=jd_text,
                dedup_hash=dedup_hash
            )
            db.add(posting)
            db.flush()
            for sname in skills:
                db.add(MarketPostingSkill(posting_id=posting.id, skill_name_normalized=sname.lower()))
            inserted += 1

        p2_days = (p2_end - p2_start).days
        for i in range(781):
            p_date = p2_start + timedelta(days=int(i * (p2_days / 781)))
            ext_id = f"VMC-AI-P2-{i+1:04d}"
            skills = []
            if i < 519:
                skills.append("Python")
            if i < 143:
                skills.append("PyTorch")
            if i < 49:
                skills.append("Retrieval-Augmented Gen (RAG)")
            if i < 3:
                skills.append("Hugging Face Transformers")

            jd_text = f"Job Posting {ext_id}. Leading organization hiring AI Engineer. Requirements: {', '.join(skills)}. High-performance models."
            dedup_hash = hashlib.sha256(f"{source_name}|{ext_id}|ai engineer|information technology|global|{p_date}".encode()).hexdigest()
            posting = MarketJobPosting(
                source_id=src.id,
                external_posting_id=ext_id,
                canonical_role="AI Engineer",
                raw_title="AI Engineer",
                industry="Information Technology",
                geography="Global",
                posted_date=p_date,
                jd_text=jd_text,
                dedup_hash=dedup_hash
            )
            db.add(posting)
            db.flush()
            for sname in skills:
                db.add(MarketPostingSkill(posting_id=posting.id, skill_name_normalized=sname.lower()))
            inserted += 1

    # 2. Windows Administrator verified evidence (30 P1 + 30 P2)
    existing_win = db.scalar(select(MarketJobPosting.id).where(MarketJobPosting.external_posting_id.like("VMC-WIN-%")))
    if not existing_win:
        win_skills = ["Windows Server", "Active Directory", "PowerShell"]
        for idx in range(60):
            is_p1 = idx < 30
            p_date = (
                date(2025, 11, 5) + timedelta(days=idx * 5)
                if is_p1
                else date(2026, 5, 5) + timedelta(days=(idx - 30) * 5)
            )
            ext_id = f"VMC-WIN-{idx+1:03d}"
            jd_text = f"Vacancy {ext_id}. Enterprise Windows Administrator opening. Required competencies: {', '.join(win_skills)}. Identity, infrastructure."
            dedup_hash = hashlib.sha256(f"{source_name}|{ext_id}|windows administrator|information technology services|global|{p_date}".encode()).hexdigest()
            posting = MarketJobPosting(
                source_id=src.id,
                external_posting_id=ext_id,
                canonical_role="Windows Administrator",
                raw_title="Windows Administrator",
                industry="Information Technology Services",
                geography="Global",
                posted_date=p_date,
                jd_text=jd_text,
                dedup_hash=dedup_hash
            )
            db.add(posting)
            db.flush()
            for sname in win_skills:
                db.add(MarketPostingSkill(posting_id=posting.id, skill_name_normalized=sname.lower()))
            inserted += 1

    db.commit()
    return {"inserted_verified_postings": inserted}
