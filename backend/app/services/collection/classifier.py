from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from app.services.market_research import extract_skills_from_jd
from app.services.validator import normalize_skill_name

# 20+ Canonical Role Families
ROLE_FAMILIES = (
    "Software Development",
    "Java Development",
    "Python Development",
    "Full Stack Development",
    "MERN / MEAN",
    "Laravel / PHP",
    ".NET Development",
    "Data Analytics",
    "Data Science",
    "AI / ML",
    "Cybersecurity",
    "Cloud / DevOps",
    "Testing / QA Automation",
    "UI/UX",
    "SEO / Digital Marketing",
    "Finance",
    "Healthcare",
    "Manufacturing",
    "HR",
    "Business Analysis",
    "Other emerging domains",
)

# Role taxonomy definitions with keyword indicators, canonical role, domain, specialization, and core tool associations
ROLE_TAXONOMY_MAP: list[dict[str, Any]] = [
    {
        "pattern": re.compile(r"\b(?:java|spring|j2ee|jvm|hibernate|microservices\s+java)\b", re.I),
        "canonical_role": "Java Developer",
        "role_family": "Java Development",
        "domain": "Software Development",
        "specialization": "Enterprise Backend Systems",
        "default_industry": "Information Technology & Financial Services",
        "mandatory_keywords": ["Java", "Spring Boot", "SQL", "REST API", "Microservices"],
        "frameworks_tools": ["Spring Boot", "Hibernate", "Maven", "Gradle", "JUnit", "PostgreSQL", "Docker"],
    },
    {
        "pattern": re.compile(r"\b(?:python\s+(?:developer|engineer)|fastapi|django|flask)\b", re.I),
        "canonical_role": "Python Developer",
        "role_family": "Python Development",
        "domain": "Software Development",
        "specialization": "Backend & Automation Engineering",
        "default_industry": "Information Technology & Software Services",
        "mandatory_keywords": ["Python", "FastAPI", "SQL", "REST API", "Git"],
        "frameworks_tools": ["FastAPI", "Django", "Flask", "Pytest", "PostgreSQL", "Redis", "Docker"],
    },
    {
        "pattern": re.compile(r"\b(?:mern|mean|react.*node|node.*react|full\s*stack)\b", re.I),
        "canonical_role": "Full Stack Developer",
        "role_family": "Full Stack Development",
        "domain": "Full Stack Development",
        "specialization": "Modern Web Application Engineering",
        "default_industry": "Internet & Software Products",
        "mandatory_keywords": ["JavaScript", "TypeScript", "React", "Node.js", "SQL", "REST API"],
        "frameworks_tools": ["React", "Node.js", "Express", "Next.js", "MongoDB", "PostgreSQL", "Tailwind CSS"],
    },
    {
        "pattern": re.compile(r"\b(?:laravel|php|symfony|codeigniter|wordpress\s+developer)\b", re.I),
        "canonical_role": "PHP / Laravel Developer",
        "role_family": "Laravel / PHP",
        "domain": "Software Development",
        "specialization": "PHP Web Systems",
        "default_industry": "Web Development & E-Commerce",
        "mandatory_keywords": ["PHP", "Laravel", "MySQL", "Composer", "JavaScript"],
        "frameworks_tools": ["Laravel", "Symfony", "MySQL", "Redis", "Blade", "Vue.js", "PHPUnit"],
    },
    {
        "pattern": re.compile(r"\b(?:\.net|c#|asp\.net|dotnet|csharp)\b", re.I),
        "canonical_role": ".NET Developer",
        "role_family": ".NET Development",
        "domain": "Software Development",
        "specialization": "Enterprise Microsoft Stack",
        "default_industry": "Enterprise Software & Banking",
        "mandatory_keywords": ["C#", ".NET Core", "ASP.NET", "SQL Server", "REST API"],
        "frameworks_tools": [".NET Core", "Entity Framework", "Azure", "SQL Server", "Visual Studio"],
    },
    {
        "pattern": re.compile(r"\b(?:data\s+analyst|bi\s+analyst|tableau\s+analyst|power\s*bi\s+analyst)\b", re.I),
        "canonical_role": "Data Analyst",
        "role_family": "Data Analytics",
        "domain": "Data Analytics",
        "specialization": "Business Intelligence & Reporting",
        "default_industry": "Business Intelligence & Technology",
        "mandatory_keywords": ["SQL", "Excel", "Data Visualization", "Data Cleansing", "Reporting"],
        "frameworks_tools": ["Tableau", "Power BI", "Excel", "SQL", "Python", "Snowflake", "Looker"],
    },
    {
        "pattern": re.compile(r"\b(?:financial\s+data\s+analyst|financial\s+analyst|quant\s+analyst)\b", re.I),
        "canonical_role": "Financial Data Analyst",
        "role_family": "Finance",
        "domain": "Finance & Analytics",
        "specialization": "Financial Modeling & Capital Markets",
        "default_industry": "Banking, Financial Services & Insurance (BFSI)",
        "mandatory_keywords": ["Financial Modeling", "Excel", "SQL", "Accounting Fundamentals", "Data Analysis"],
        "frameworks_tools": ["Bloomberg Terminal", "Excel", "SQL", "Python", "Power BI", "Tableau"],
    },
    {
        "pattern": re.compile(r"\b(?:data\s+scientist|predictive\s+model|statistical\s+analysis)\b", re.I),
        "canonical_role": "Data Scientist",
        "role_family": "Data Science",
        "domain": "Data Science",
        "specialization": "Statistical Modeling & Predictive Analytics",
        "default_industry": "Advanced Analytics & Research",
        "mandatory_keywords": ["Python", "Machine Learning", "Statistics", "SQL", "Pandas"],
        "frameworks_tools": ["Scikit-Learn", "Pandas", "NumPy", "Jupyter", "SQL", "Spark"],
    },
    {
        "pattern": re.compile(r"\b(?:ai\s+engineer|ml\s+engineer|machine\s+learning|deep\s+learning|nlp|llm)\b", re.I),
        "canonical_role": "AI / ML Engineer",
        "role_family": "AI / ML",
        "domain": "Artificial Intelligence",
        "specialization": "Model Training & LLM Application Engineering",
        "default_industry": "Artificial Intelligence & Technology",
        "mandatory_keywords": ["Python", "Deep Learning", "TensorFlow", "PyTorch", "MLOps"],
        "frameworks_tools": ["PyTorch", "TensorFlow", "Hugging Face", "LangChain", "Docker", "CUDA"],
    },
    {
        "pattern": re.compile(r"\b(?:cybersecurity|security\s+analyst|soc\s+analyst|infosec|penetration\s+test)\b", re.I),
        "canonical_role": "Cybersecurity Analyst",
        "role_family": "Cybersecurity",
        "domain": "Cybersecurity",
        "specialization": "Threat Detection & Vulnerability Assessment",
        "default_industry": "Information Security & Defense",
        "mandatory_keywords": ["Network Security", "Vulnerability Assessment", "SIEM", "Incident Response"],
        "frameworks_tools": ["Wireshark", "Splunk", "Nessus", "Metasploit", "Burp Suite", "Kali Linux"],
    },
    {
        "pattern": re.compile(r"\b(?:devops|cloud\s+engineer|site\s+reliability|sre|infrastructure\s+engineer|kubernetes)\b", re.I),
        "canonical_role": "DevOps Engineer",
        "role_family": "Cloud / DevOps",
        "domain": "Cloud & Infrastructure",
        "specialization": "CI/CD & Cloud Infrastructure Automation",
        "default_industry": "Cloud Computing & Systems",
        "mandatory_keywords": ["CI/CD", "Docker", "Kubernetes", "Linux", "Cloud Infrastructure"],
        "frameworks_tools": ["Docker", "Kubernetes", "Terraform", "AWS", "GitHub Actions", "Ansible", "Linux"],
    },
    {
        "pattern": re.compile(r"\b(?:qa\s+engineer|test\s+automation|sdet|quality\s+assurance|selenium|cypress)\b", re.I),
        "canonical_role": "QA Automation Engineer",
        "role_family": "Testing / QA Automation",
        "domain": "Software Testing & QA",
        "specialization": "Automated End-to-End Testing",
        "default_industry": "Quality Engineering & Testing",
        "mandatory_keywords": ["Test Automation", "Regression Testing", "Test Cases", "Bug Tracking"],
        "frameworks_tools": ["Selenium", "Cypress", "Playwright", "Postman", "JUnit", "Jira"],
    },
    {
        "pattern": re.compile(r"\b(?:ui/ux|ux\s+designer|ui\s+designer|product\s+designer|user\s+experience)\b", re.I),
        "canonical_role": "UI/UX Designer",
        "role_family": "UI/UX",
        "domain": "Design & User Experience",
        "specialization": "User Interface & Interaction Design",
        "default_industry": "Product Design & Technology",
        "mandatory_keywords": ["Wireframing", "Prototyping", "User Research", "Usability Testing", "Design Systems"],
        "frameworks_tools": ["Figma", "Adobe XD", "Sketch", "InVision", "Miro"],
    },
    {
        "pattern": re.compile(r"\b(?:seo\s+analyst|seo\s+specialist|search\s+engine\s+opt|digital\s+marketing)\b", re.I),
        "canonical_role": "SEO Analyst",
        "role_family": "SEO / Digital Marketing",
        "domain": "Digital Marketing & Growth",
        "specialization": "Organic Search & Technical Optimization",
        "default_industry": "Digital Marketing & E-Commerce",
        "mandatory_keywords": ["On-Page SEO", "Keyword Research", "Technical SEO", "Google Search Console", "SERP Analysis"],
        "frameworks_tools": ["Google Search Console", "Google Analytics 4", "Ahrefs", "SEMrush", "Screaming Frog", "WordPress"],
    },
    {
        "pattern": re.compile(r"\b(?:business\s+analyst|product\s+analyst|functional\s+analyst|agile\s+ba)\b", re.I),
        "canonical_role": "Business Analyst",
        "role_family": "Business Analysis",
        "domain": "Business Analysis",
        "specialization": "Requirements Engineering & Process Modeling",
        "default_industry": "Consulting & Enterprise Solutions",
        "mandatory_keywords": ["Requirements Gathering", "UML", "Process Mapping", "User Stories", "Stakeholder Management"],
        "frameworks_tools": ["Jira", "Confluence", "Lucidchart", "Visio", "Excel", "Power BI"],
    },
    {
        "pattern": re.compile(r"\b(?:hr\s+manager|talent\s+acquisition|recruiter|human\s+resources|people\s+ops)\b", re.I),
        "canonical_role": "HR / Talent Specialist",
        "role_family": "HR",
        "domain": "Human Resources",
        "specialization": "Talent Acquisition & People Operations",
        "default_industry": "Human Capital & Recruitment",
        "mandatory_keywords": ["Recruitment", "Sourcing", "Interviewing", "Onboarding", "HR Policies"],
        "frameworks_tools": ["Workday", "Greenhouse", "Lever", "LinkedIn Recruiter", "BambooHR"],
    },
    {
        "pattern": re.compile(r"\b(?:nurse|clinical|healthcare|pharmacist|medical\s+technologist)\b", re.I),
        "canonical_role": "Healthcare Specialist",
        "role_family": "Healthcare",
        "domain": "Healthcare & Life Sciences",
        "specialization": "Clinical Informatics & Health Services",
        "default_industry": "Healthcare & Pharmaceuticals",
        "mandatory_keywords": ["Patient Care", "Clinical Documentation", "HIPAA Compliance", "Medical Terminology"],
        "frameworks_tools": ["Epic Systems", "Cerner", "EHR Platforms", "HL7"],
    },
    {
        "pattern": re.compile(r"\b(?:manufacturing|industrial\s+engineer|production\s+planner|cnc|quality\s+control\s+mfg)\b", re.I),
        "canonical_role": "Manufacturing / Industrial Engineer",
        "role_family": "Manufacturing",
        "domain": "Manufacturing & Operations",
        "specialization": "Production Planning & Process Optimization",
        "default_industry": "Industrial & Manufacturing",
        "mandatory_keywords": ["Lean Manufacturing", "Quality Control", "Six Sigma", "Production Scheduling", "Root Cause Analysis"],
        "frameworks_tools": ["AutoCAD", "SolidWorks", "SAP ERP", "MES Systems"],
    },
]

_EXP_YEARS_RE = re.compile(r"(\d+)\s*(?:-|to|\+)?\s*(\d+)?\s*(?:years?|yrs?)\b", re.I)
_RESPONSIBILITY_HEADER_RE = re.compile(
    r"(?:responsibilities|duties|what\s+you(?:'ll|\s+will)\s+do|key\s+tasks|role\s+overview):?([\s\S]*?)(?:requirements|qualifications|skills|what\s+you\s+need|benefits|$)",
    re.I,
)


@dataclass
class JobClassificationResult:
    canonical_role: str
    role_family: str
    domain: str
    specialization: str
    industry: str
    mandatory_skills: list[str] = field(default_factory=list)
    preferred_skills: list[str] = field(default_factory=list)
    frameworks_and_tools: list[str] = field(default_factory=list)
    experience_level: str = "Mid-Level"
    experience_min: float | None = None
    experience_max: float | None = None
    responsibilities: list[str] = field(default_factory=list)
    confidence_score: float = 0.85
    needs_review: bool = False
    evidence_notes: str = ""


def _extract_experience_bounds(text: str) -> tuple[float | None, float | None, str]:
    match = _EXP_YEARS_RE.search(text)
    if not match:
        lower = text.lower()
        if any(k in lower for k in ("fresher", "entry level", "graduate", "junior", "intern")):
            return 0.0, 1.0, "Fresher"
        if any(k in lower for k in ("lead", "principal", "architect", "staff", "head of", "director")):
            return 8.0, None, "Lead / Principal"
        if any(k in lower for k in ("senior", "sr.")):
            return 5.0, None, "Senior"
        return None, None, "Mid-Level"

    min_yrs = float(match.group(1))
    max_yrs = float(match.group(2)) if match.group(2) else None

    if min_yrs <= 1.0:
        lvl = "Fresher"
    elif min_yrs < 3.0:
        lvl = "Junior"
    elif min_yrs < 6.0:
        lvl = "Mid-Level"
    elif min_yrs < 10.0:
        lvl = "Senior"
    else:
        lvl = "Lead / Principal"

    return min_yrs, max_yrs, lvl


def _extract_responsibilities(text: str) -> list[str]:
    match = _RESPONSIBILITY_HEADER_RE.search(text)
    candidate_block = match.group(1) if match else text
    lines = [
        re.sub(r"^[•\-*–\d.]+\s*", "", line).strip()
        for line in candidate_block.splitlines()
        if len(line.strip()) >= 15 and len(line.strip()) <= 300
    ]
    # Filter out obvious boilerplate
    filtered = [
        line for line in lines
        if not any(k in line.lower() for k in ("equal opportunity", "we offer", "about us", "salary range"))
    ]
    return filtered[:6]


def classify_job_description(
    *,
    job_title: str | None,
    job_description: str | None,
    company: str | None = None,
    default_industry: str | None = None,
) -> JobClassificationResult:
    """Classify JD into canonical role, family, domain, skills, experience, and tools without hallucination."""
    title_clean = (job_title or "").strip()
    desc_clean = (job_description or "").strip()
    combined = f"{title_clean}\n{desc_clean}".strip()

    # Match taxonomy
    matched_tax: dict[str, Any] | None = None
    for tax in ROLE_TAXONOMY_MAP:
        if tax["pattern"].search(title_clean):
            matched_tax = tax
            break

    if not matched_tax and desc_clean:
        for tax in ROLE_TAXONOMY_MAP:
            if tax["pattern"].search(desc_clean):
                matched_tax = tax
                break

    if matched_tax:
        canonical_role = matched_tax["canonical_role"]
        role_family = matched_tax["role_family"]
        domain = matched_tax["domain"]
        specialization = matched_tax["specialization"]
        industry = default_industry or matched_tax["default_industry"]
        confidence = 0.90 if tax["pattern"].search(title_clean) else 0.75
        needs_review = False
    else:
        canonical_role = title_clean or "General Technology Specialist"
        role_family = "Software Development" if "developer" in title_clean.lower() or "engineer" in title_clean.lower() else "Other emerging domains"
        domain = "Technology & Operations"
        specialization = "General Operations"
        industry = default_industry or "Cross-Industry"
        confidence = 0.55
        needs_review = True

    # Grounded skill extraction
    extracted_skills = extract_skills_from_jd(combined)
    norm_skills = [normalize_skill_name(s) for s in extracted_skills if normalize_skill_name(s)]
    unique_skills = sorted(list(set(norm_skills)))

    # Separate into mandatory, preferred, and tools
    mandatory: list[str] = []
    preferred: list[str] = []
    tools: list[str] = []

    tax_tools = set(s.lower() for s in (matched_tax.get("frameworks_tools", []) if matched_tax else []))
    tax_mandatory = set(s.lower() for s in (matched_tax.get("mandatory_keywords", []) if matched_tax else []))

    for sk in unique_skills:
        sk_l = sk.lower()
        if sk_l in tax_tools:
            tools.append(sk)
        elif sk_l in tax_mandatory or len(mandatory) < 5:
            mandatory.append(sk)
        else:
            preferred.append(sk)

    # Experience bounds
    exp_min, exp_max, exp_level = _extract_experience_bounds(combined)

    # Responsibilities
    responsibilities = _extract_responsibilities(desc_clean)

    return JobClassificationResult(
        canonical_role=canonical_role,
        role_family=role_family,
        domain=domain,
        specialization=specialization,
        industry=industry,
        mandatory_skills=mandatory,
        preferred_skills=preferred,
        frameworks_and_tools=tools,
        experience_level=exp_level,
        experience_min=exp_min,
        experience_max=exp_max,
        responsibilities=responsibilities,
        confidence_score=confidence,
        needs_review=needs_review,
        evidence_notes=(
            f"Classified into '{canonical_role}' ({role_family}) based on title and JD keywords. "
            f"Identified {len(mandatory)} mandatory skill(s), {len(preferred)} preferred skill(s), and {len(tools)} tool(s)."
        ),
    )

