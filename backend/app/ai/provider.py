from __future__ import annotations

import json
import logging
import re
import ssl
import time
from abc import ABC, abstractmethod
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

import httpx
from pydantic import BaseModel, Field, ValidationError, field_validator, model_validator
from urllib.parse import urlsplit
from app.ai.errors import GenerationError

logger = logging.getLogger(__name__)
_chat_response: ContextVar[dict[str, Any] | None] = ContextVar("chat_response", default=None)
_chat_usage: ContextVar[dict[str, int] | None] = ContextVar("chat_usage", default=None)
_usage_events: ContextVar[list[dict[str, Any]] | None] = ContextVar("usage_events", default=None)


@contextmanager
def capture_ai_usage():
    events: list[dict[str, Any]] = []
    token = _usage_events.set(events)
    try:
        yield events
    finally:
        _usage_events.reset(token)


def _record_usage(provider: str, model: str, usage: dict[str, int]) -> None:
    _chat_usage.set(usage)
    events = _usage_events.get()
    if events is not None:
        events.append({"provider": provider, "model": model, **usage})

from app.config import get_settings
from app.services.universal_taxonomy import UNIVERSAL_ROLE_TEMPLATES


class LLMSkillItemSchema(BaseModel):
    skill_name: str = Field(..., min_length=2, max_length=200)
    skill_category: str = Field(default="Technical Methods", max_length=100)
    definition: str = Field(..., min_length=5, max_length=1000)
    required_level: str = Field(default="Competent")
    required_proficiency: int = Field(..., ge=1, le=5)
    skill_type: str = Field(default="Role-Specific", max_length=100)
    requirement_type: str = Field(default="Mandatory", max_length=32)
    assessment_criteria: list[str] = Field(default_factory=list)
    learning_recommendations: list[str] = Field(default_factory=list)

    @field_validator("skill_name", mode="before")
    @classmethod
    def strip_skill_text(cls, value):
        return value.strip() if isinstance(value, str) else value

    @field_validator("definition", mode="before")
    @classmethod
    def validate_and_strip_definition(cls, value):
        s = value.strip() if isinstance(value, str) else str(value or "")
        if re.search(r"https?://|www\.|\bAPR-\w+|\b\d+(?:\.\d+)?\s*%|\b\d+\s+(?:job postings?|companies|sources)", s, re.I):
            raise ValueError("Unsupported model-generated evidence claim or URL in definition")
        return s

    @field_validator("skill_category", mode="before")
    @classmethod
    def normalize_category(cls, value: Any) -> str:
        s = str(value or "Technical Methods").strip()
        from app.services.validator import normalize_category_to_taxonomy
        return normalize_category_to_taxonomy(s)

    @field_validator("required_level", mode="before")
    @classmethod
    def normalize_level(cls, v: Any) -> str:
        s = str(v or "Competent").strip().title()
        if s in ("1", "Awareness"):
            return "Awareness"
        if s in ("2", "Foundational", "Developing"):
            return "Foundational"
        if s in ("3", "Competent", "Proficient"):
            return "Competent"
        if s in ("4", "Advanced"):
            return "Advanced"
        if s in ("5", "Expert"):
            return "Expert"
        raise ValueError("Unknown proficiency level")

    @field_validator("required_proficiency", mode="before")
    @classmethod
    def normalize_proficiency(cls, v: Any) -> int:
        if isinstance(v, bool) or not str(v).isdigit() or not 1 <= int(v) <= 5:
            raise ValueError("Proficiency must be an integer from 1 to 5")
        return int(v)

    @model_validator(mode="after")
    def consistent_level(self):
        self.required_level = {1:"Awareness", 2:"Foundational", 3:"Competent", 4:"Advanced", 5:"Expert"}[self.required_proficiency]
        return self


class LLMRoleFrameworkSchema(BaseModel):
    is_valid_occupation: bool = Field(default=True)
    canonical_role: str = Field(default="")
    domain: str = Field(default="General Operations")
    industry: str = Field(default="Cross-Industry")
    role_description: str = Field(default="")
    responsibilities: list[dict[str, Any] | str] = Field(default_factory=list)
    aliases: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    skills: list[LLMSkillItemSchema] = Field(...)


_ALLOWED_ALNUM_ROLE_TOKENS = frozenset({
    "web3", "5g", "4g", "2d", "3d", "b2b", "b2c", "s4hana", "k8s", "v2x",
    "l1", "l2", "l3", "l4", "l5", "sde1", "sde2", "sde3", "tier1", "tier2", "tier3",
    "level1", "level2", "level3", "level4", "level5", "i2c", "p2p", "o2c", "c2c",
    "ec2", "s3", "es6", "vue2", "vue3", "ng2", "win32", "x64", "x86", "arm64",
    "iso9001", "iso27001", "sap4hana", "h2o",
})

_KEYBOARD_MASH_SUBSTRINGS = (
    "asdf", "sdfg", "dfgh", "fghj", "ghjk", "hjkl",
    "qwer", "wert", "erty", "rtyu", "tyui", "yuio", "uiop",
    "zxcv", "xcvb", "cvbn", "vbnm",
    "xqzv", "qzvx", "zzzz", "xxxx", "qqqq",
)


def is_plausible_role_title(role_title: str) -> tuple[bool, str]:
    """Validate generically whether an input looks like a plausible occupation title."""
    raw = (role_title or "").strip()
    if len(raw) < 2:
        return False, "Role title is too short."
    letters_only = re.sub(r"[^a-zA-Z]", "", raw)
    if len(letters_only) < 2:
        return False, "Role title must contain recognizable alphabetic occupational terms."

    lowered = raw.lower()
    if re.search(r"\b(?:invalid|fake|dummy|nonsense|gibberish|placeholder)\s+(?:role|job|title|position)\b", lowered):
        return False, "Input is explicitly marked as an invalid or placeholder role."

    tokens = [t for t in re.split(r"[\s/_,-]+", lowered) if t]
    meaningful_tokens = 0
    for tok in tokens:
        clean = tok.strip(".+-&#()")
        if not clean:
            continue
        if any(mash in clean for mash in _KEYBOARD_MASH_SUBSTRINGS):
            return False, f"Unrecognized keyboard-mash or nonsensical token '{tok}'."
        if re.search(r"(.)\1{3,}", clean):
            return False, f"Repeated character sequence in '{tok}'."
        if re.search(r"[a-z]+\d+|\d+[a-z]+", clean) and clean not in _ALLOWED_ALNUM_ROLE_TOKENS:
            return False, f"Unrecognized alphanumeric code '{tok}' is not a known occupational term."
        if len(clean) >= 5 and clean.isalpha() and not re.search(r"[aeiouy]", clean):
            return False, f"Unpronounceable non-acronym token '{tok}'."
        if len(clean) >= 4 and clean.isalpha() and re.search(r"[bcdfghjklmnpqrstvwxz]{6,}", clean):
            return False, f"Improbable consonant cluster in '{tok}'."
        if len(clean) >= 2 and re.search(r"[a-z]", clean):
            meaningful_tokens += 1

    if meaningful_tokens == 0:
        return False, "No valid occupational words found."
    return True, ""


@dataclass(frozen=True)
class RoleGenerationInput:
    job_role: str
    domain: str | None = None
    industry: str | None = None
    geography: str = "Global"
    experience_level: str = "Experienced"
    seniority: str | None = None
    tech_stacks: tuple[str, ...] = ()
    evidence_skills: tuple[str, ...] = ()
    reference_frameworks: tuple[dict[str, Any], ...] = ()
    allow_unverified_proposals: bool = False
    tenant_id: str | None = None
    cache_provider_result: bool = True


@dataclass(frozen=True)
class GeneratedSkillProposal:
    skill_name: str
    skill_category: str
    definition: str
    required_level: str
    required_proficiency: int
    skill_type: str = "Role-Specific"
    requirement_type: str = "Mandatory"
    assessment_criteria: tuple[str, ...] = ()
    learning_recommendations: tuple[str, ...] = ()


@dataclass(frozen=True)
class RoleGenerationOutput:
    canonical_role: str
    domain: str
    industry: str
    provider_name: str
    model_name: str
    assumptions: list[str]
    skills: list[GeneratedSkillProposal]
    provenance: dict[str, Any] | None = None
    role_description: str = ""
    responsibilities: tuple[dict[str, Any], ...] = ()
    aliases: tuple[str, ...] = ()
    occupation_rejected: bool = False


class LLMProvider(ABC):
    """Provider-independent interface for structured Role Skill Framework fallback.

    Implementations may propose role context, canonical skills, definitions, and
    proficiency expectations when a role is missing from the verified knowledge base.
    Implementations MUST NEVER fabricate job-posting counts, trend ratios, sources,
    confidence scores, or approval identifiers.
    """

    @abstractmethod
    def generate_role_framework(
        self, payload: RoleGenerationInput
    ) -> RoleGenerationOutput:
        """Return structured candidate skills for a role missing from the KB."""

    @abstractmethod
    def generate_study_recommendations(
        self, employee_name: str, target_role: str, gaps: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        """Return tailored study recommendations based on skill gaps."""


_ROLE_CATALOG_TEMPLATES: dict[str, dict[str, object]] = {
    "food safety officer": {
        "canonical_role": "Food Safety Officer",
        "domain": "Food Regulatory & Compliance",
        "industry": "Food Safety & Quality Assurance",
        "skills": [
            ("HACCP & Critical Control Point (CCP) Management", "Food Safety & Compliance", "Design, validate, and verify HACCP plans, identifying biological, chemical, physical, and allergen hazards and critical limits.", "Advanced", 4),
            ("Food Law & Statutory Regulatory Compliance", "Regulatory Compliance", "Interpret, apply, and audit compliance against national and international food legislation (FSSAI, FDA, EU Food Law).", "Advanced", 4),
            ("Sanitation SOPs & Hygiene Auditing", "Operations & Hygiene", "Formulate and audit Sanitation Standard Operating Procedures (SSOPs), Clean-In-Place (CIP), and environmental pathogen monitoring.", "Advanced", 4),
            ("Allergen Control & Cross-Contamination Prevention", "Food Safety & Compliance", "Implement segregation, validated cleaning, and labeling control measures for major food allergens.", "Competent", 3),
            ("Food Traceability & Product Recall Operations", "Supply Chain & Compliance", "Maintain backward and forward lot traceability across farm-to-fork supply chains and execute mock recalls within 2 hours.", "Competent", 3),
            ("Audit Documentation & Non-Conformance Reporting", "Quality Assurance", "Document objective audit evidence, issue Corrective and Preventive Action (CAPA) requests, and verify root-cause closure.", "Competent", 3),
        ],
    },
    "food quality control officer": {
        "canonical_role": "Food Quality Control Officer",
        "domain": "Food Safety & Quality Assurance",
        "industry": "Food Processing & Manufacturing",
        "skills": [
            ("Microbiological & Chemical Food Testing", "Laboratory Analysis", "Execute aerobic plate counts, coliform/E. coli detection, yeast/mold assays, moisture, ash, and fat determinations.", "Advanced", 4),
            ("Good Manufacturing Practices (GMP) & GLP Enforcement", "Quality Assurance", "Enforce sanitation, cross-contamination barrier discipline, documentation hygiene, and calibration routines.", "Advanced", 4),
            ("Statistical Process Control (SPC) & Quality Metrics", "Process Quality", "Apply X-bar and R charts, Cp/Cpk process capability studies, and statistical sampling plans (ANSI/ASQ Z1.4).", "Advanced", 4),
            ("Sensory Evaluation & Organoleptic Testing", "Product Quality", "Administer triangle tests, hedonic scaling, descriptive sensory profiling, and shelf-life sensory panels.", "Competent", 3),
            ("Laboratory Information Management Systems (LIMS)", "Tools & Data", "Log sample batches, capture automated instrument data, manage Certificates of Analysis (CoA), and trend QC data.", "Competent", 3),
        ],
    },
    "food production officer": {
        "canonical_role": "Food Production Officer",
        "domain": "Manufacturing & Production",
        "industry": "Food Processing & Manufacturing",
        "skills": [
            ("Food Processing Line Operations", "Manufacturing Operations", "Supervise industrial mixing, batching, extrusion, baking, frying, evaporation, and conveying machinery.", "Advanced", 4),
            ("Thermal Processing & Commercial Sterilization", "Food Engineering", "Control HTST/UHT pasteurization, retort sterilization, blanching, and chilling processes to achieve required Fo values.", "Advanced", 4),
            ("Overall Equipment Effectiveness (OEE) & Yield Optimization", "Operational Excellence", "Measure and optimize line availability, performance efficiency, and quality yield rate to minimize manufacturing cost.", "Advanced", 4),
            ("Food Packaging & Aseptic Sealing Technology", "Packaging Operations", "Operate modified atmosphere packaging (MAP), form-fill-seal (FFS), aseptic bottling, and seam integrity inspection systems.", "Competent", 3),
            ("Clean-In-Place (CIP) & Sanitation Systems", "Plant Engineering", "Sequence pre-rinse, caustic wash, acid wash, sanitize, and final rinse cycles to ensure absolute microbial cleanliness.", "Competent", 3),
        ],
    },
    "food technology officer": {
        "canonical_role": "Food Technology Officer",
        "domain": "Agriculture & Food Technology",
        "industry": "Food Processing & Manufacturing",
        "skills": [
            ("New Product Development (NPD) & Recipe Formulation", "Product Innovation", "Formulate scalable recipes balancing sensory delight, target unit cost, nutritional goals, and factory feasibility.", "Advanced", 4),
            ("Food Chemistry & Ingredient Functionality", "Food Science", "Leverage protein denaturation, Maillard browning, starch gelatinization, lipid crystallization, and emulsion stability.", "Advanced", 4),
            ("Shelf-Life Studies & Accelerated Stability Testing", "Product Stability", "Model product degradation kinetics (Q10 rule, Arrhenius equation), water activity isotherms, and lipid rancidity (PV, TBARS).", "Advanced", 4),
            ("Nutritional Analysis & FOPNL Labelling Formulation", "Regulatory Science", "Calculate nutritional facts panels, sodium/sugar reduction strategies, dietary fiber enrichment, and regulatory claim substantiation.", "Competent", 3),
            ("Pilot Plant Scaling & Technology Transfer", "Process Development", "Translate kitchen/lab recipes into high-volume pilot trials, establishing Critical Process Parameters (CPPs) for manufacturing.", "Competent", 3),
        ],
    },
    "food procurement officer": {
        "canonical_role": "Food Procurement Officer",
        "domain": "Supply Chain & Logistics",
        "industry": "FMCG & Consumer Goods",
        "skills": [
            ("Agricultural Commodity Sourcing & Market Intelligence", "Strategic Sourcing", "Track commodity indices, crop harvest yields, weather forecasts, and supply disruptions to time purchases.", "Advanced", 4),
            ("Cold Chain Logistics & Temperature Monitoring", "Logistics & Distribution", "Govern refrigerated reefer fleets, cold storage facilities, transit temperature loggers, and unbroken cold chain integrity.", "Advanced", 4),
            ("Supplier Quality Auditing & Packhouse Standards", "Supplier Management", "Audit farmpackhouses, slaughterhouses, and ingredient processors against GAP (Good Agricultural Practices) and GFSI standards.", "Advanced", 4),
            ("Perishable Inventory Management & FEFO Rotation", "Inventory Control", "Apply First-Expired, First-Out (FEFO) warehouse rotation, safety stock modeling, and shelf-life countdown dashboards.", "Competent", 3),
            ("Vendor Contract Negotiation & Cost Optimization", "Procurement Commercials", "Negotiate Master Service Agreements (MSAs), payment terms, volume rebate tiers, delivery SLAs, and non-performance penalties.", "Competent", 3),
        ],
    },
    "enterprise architecture lead": {
        "canonical_role": "Enterprise Architecture Lead",
        "domain": "Information Technology",
        "industry": "Information Technology Services",
        "skills": [
            ("Technology Strategy & Architecture Vision", "Architecture", "Define multi-year technical vision, platform scalability, and technology innovation roadmaps.", "Expert", 5),
            ("Cloud Infrastructure & Scalability Architecture", "Infrastructure", "Govern enterprise cloud strategy, distributed resilience, and disaster recovery architectures.", "Advanced", 4),
            ("Distributed Systems Architecture", "Architecture", "Design horizontally scalable, fault-tolerant microservices and asynchronous message queues.", "Advanced", 4),
            ("Enterprise Integration & API Strategy", "Architecture", "Standardize enterprise event streams, integration patterns, and secure API boundaries.", "Advanced", 4),
            ("Technical Governance & Risk Mitigation", "Governance", "Establish technology standards, reference architectures, and security compliance roadmaps.", "Advanced", 4),
        ],
    },
    "seo analyst": {
        "canonical_role": "SEO Analyst",
        "domain": "Digital Marketing & Growth",
        "industry": "Digital Marketing & E-Commerce",
        "skills": [
            ("On-Page SEO", "Core Domain", "Optimize title tags, meta descriptions, headings, internal links, and page structure for organic visibility.", "Advanced", 4),
            ("Off-Page SEO", "Core Domain", "Execute external authority building, digital PR, and brand mention acquisition campaigns.", "Advanced", 4),
            ("Keyword Research", "Core Domain", "Identify high-intent search queries, search volumes, and topic clusters across funnels.", "Advanced", 4),
            ("Backlink Building", "Core Domain", "Acquire high-authority editorial backlinks and disavow toxic referring domains.", "Competent", 3),
            ("Technical SEO", "Core Domain", "Audit crawlability, XML sitemaps, robots.txt, canonicals, schema markup, and Core Web Vitals.", "Advanced", 4),
            ("Domain Analysis", "Core Domain", "Evaluate domain authority, backlink profiles, indexation health, and organic footprint.", "Competent", 3),
            ("Competitor Analysis", "Core Domain", "Benchmark competing domains for keyword gaps, content velocity, and SERP share.", "Competent", 3),
            ("SERP Analysis", "Core Domain", "Inspect search result features, intent shifts, featured snippets, and ranking volatility.", "Competent", 3),
            ("SEO Content Optimization", "Core Domain", "Align copy depth, semantic entities, and readability with search intent.", "Advanced", 4),
            ("Google Search Console", "Tools", "Monitor index coverage, search impressions, clicks, CTR, and crawl errors.", "Advanced", 4),
            ("Google Analytics 4", "Tools", "Track organic sessions, landing page conversions, and attribution paths.", "Competent", 3),
            ("Ahrefs", "Tools", "Conduct backlink audits, keyword explorer research, and site crawl diagnostics in Ahrefs.", "Competent", 3),
            ("SEMrush", "Tools", "Run position tracking, keyword gap reports, and site audit diagnostics in SEMrush.", "Competent", 3),
            ("Ubersuggest", "Tools", "Generate long-tail keyword ideas and lightweight competitive domain checks.", "Competent", 3),
            ("WordPress", "Platform", "Configure SEO plugins, URL permalinks, metadata, and structured publishing in WordPress.", "Competent", 3),
            ("Website Audit", "Core Domain", "Diagnose broken links, redirect chains, duplicate content, and page-speed bottlenecks.", "Advanced", 4),
            ("Link Building Strategy", "Core Domain", "Plan outreach workflows, guest contributions, and linkable assets sustainably.", "Competent", 3),
            ("SEO Reporting", "Analytics", "Synthesize organic rankings, traffic growth, and ROI KPIs for stakeholders.", "Competent", 3),
        ],
    },
    "windows administrator": {
        "canonical_role": "Windows Administrator",
        "domain": "IT Infrastructure & Systems",
        "industry": "Information Technology Services",
        "skills": [
            ("Windows Server", "Operating Systems", "Install, configure, harden, and maintain Windows Server (2019/2022) environments.", "Advanced", 4),
            ("Active Directory", "Infrastructure", "Administer AD DS forests, OUs, trusts, replication, and identity lifecycle.", "Advanced", 4),
            ("Group Policy", "Infrastructure", "Author, scope, troubleshoot, and enforce GPO security and configuration baselines.", "Advanced", 4),
            ("DNS", "Networking", "Manage forward/reverse zones, conditional forwarders, and name resolution diagnostics.", "Competent", 3),
            ("DHCP", "Networking", "Configure DHCP scopes, reservations, failover clusters, and IP lease policies.", "Competent", 3),
            ("PowerShell", "Tools", "Automate server administration, user provisioning, and health audits with PowerShell scripts.", "Competent", 3),
            ("Hyper-V & Virtualization", "Infrastructure", "Deploy and maintain Windows virtual machines, checkpoints, and host clusters.", "Competent", 3),
            ("Patch Management (WSUS)", "Tools", "Schedule, approve, and verify OS security updates and compliance across fleets.", "Competent", 3),
            ("IIS Administration", "Platform", "Host, secure, and troubleshoot web applications and SSL certificates on IIS.", "Competent", 3),
            ("Windows Security & Event Logs", "Security & Compliance", "Investigate Event Viewer telemetry, Kerberos/NTLM auth errors, and hardening alerts.", "Competent", 3),
            ("Backup & Disaster Recovery", "Infrastructure", "Verify volume snapshots, bare-metal restores, and RPO/RTO recovery drills.", "Competent", 3),
            ("TCP/IP Networking", "Networking", "Troubleshoot subnetting, VLAN routing, firewall rules, and SMB/RDP connectivity.", "Competent", 3),
            ("Azure AD / Entra ID", "Platform", "Synchronize hybrid identities, SSO, and MFA policies with Entra ID Connect.", "Competent", 3),
            ("Remote Desktop Services", "Platform", "Administer RD session hosts, licensing, and secure remote access gateways.", "Proficiency", 2),
            ("ITSM & Incident Ticketing", "Tools", "Manage SLA-backed L2/L3 infrastructure incidents, change requests, and runbooks.", "Competent", 3),
        ],
    },
    "java developer": {
        "canonical_role": "Java Developer",
        "domain": "Software Engineering",
        "industry": "Information Technology Services",
        "skills": [
            ("Java", "Programming", "Develop object-oriented and concurrent server applications in Java.", "Advanced", 4),
            ("Spring Boot", "Framework", "Build production REST microservices and enterprise backends with Spring Boot.", "Advanced", 4),
            ("REST API Design", "Software & Architecture", "Design versioned, secure, and consistent HTTP APIs.", "Competent", 3),
            ("SQL", "Database", "Query, index, and optimize relational databases using SQL.", "Competent", 3),
            ("Software Debugging", "Technical Methods", "Profile JVM memory/threads, inspect stack traces, and isolate defects.", "Competent", 3),
            ("OOP", "Programming", "Design modular, maintainable software using object-oriented principles.", "Competent", 3),
            ("Data Structures", "Computer Science", "Select and implement appropriate data structures and algorithms.", "Competent", 3),
            ("Hibernate / JPA", "Framework", "Implement ORM entity mappings, lazy loading, and transactional persistence.", "Competent", 3),
            ("Maven / Gradle", "Tools", "Manage multi-module Java dependencies, builds, and plugin lifecycles.", "Competent", 3),
            ("Git", "Tools", "Manage branching, code review, and source history with Git.", "Competent", 3),
            ("Automated Testing", "Quality & Testing", "Write JUnit 5, Mockito, and integration test suites.", "Competent", 3),
            ("Microservices Architecture", "Software & Architecture", "Decompose domain services cleanly with resilience and observability patterns.", "Competent", 3),
            ("Docker", "Cloud & Infrastructure", "Package and run Java services reproducibly in containers.", "Proficiency", 2),
        ],
    },
    "linux administrator": {
        "canonical_role": "Linux Administrator",
        "domain": "Cloud & Infrastructure",
        "industry": "Information Technology Services",
        "skills": [
            ("Linux Administration", "Operating Systems", "Configure, harden, patch, and troubleshoot enterprise Linux servers (RHEL/Ubuntu).", "Advanced", 4),
            ("Bash Scripting", "Programming", "Automate system administration and operational checks with shell scripts.", "Competent", 3),
            ("User & Permission Management", "Security & Compliance", "Manage POSIX users, groups, sudoers, ACLs, and PAM policies.", "Competent", 3),
            ("System Monitoring", "Observability", "Track host health, logs, CPU/memory/disk I/O bottlenecks, and alerts.", "Competent", 3),
            ("TCP/IP Networking", "Networking", "Diagnose TCP/IP, DNS, routing tables, interfaces, and packet captures.", "Competent", 3),
            ("Systemd & Service Management", "Operating Systems", "Configure unit files, journald logging, and daemon recovery policies.", "Competent", 3),
            ("Package Management (APT/YUM)", "Tools", "Maintain repositories, OS packages, and kernel updates safely.", "Competent", 3),
            ("Firewall & SELinux Hardening", "Security & Compliance", "Enforce nftables/iptables/ufw rules, SSH hardening, and SELinux/AppArmor policies.", "Competent", 3),
            ("SSH & Key Management", "Security & Compliance", "Configure bastion access, key rotation, and secure remote administration.", "Competent", 3),
            ("Storage & LVM Management", "Infrastructure", "Provision partitions, LVM volumes, filesystems, and fstab mounts.", "Competent", 3),
            ("Cron & Task Automation", "Operating Systems", "Schedule recurring maintenance jobs and monitor execution logs.", "Proficiency", 2),
            ("Nginx / Apache Administration", "Platform", "Configure reverse proxies, virtual hosts, and TLS termination on Linux.", "Competent", 3),
            ("Docker", "Cloud & Infrastructure", "Run and troubleshoot Linux containers and host runtime storage.", "Proficiency", 2),
            ("Ansible", "Tools", "Automate fleet provisioning and configuration management declaratively.", "Proficiency", 2),
        ],
    },
    "data analyst": {
        "canonical_role": "Data Analyst",
        "domain": "Data & Analytics",
        "industry": "Cross-Industry",
        "skills": [
            ("SQL", "Database", "Write complex SELECT, CTE, window, and aggregation queries for analysis.", "Advanced", 4),
            ("Microsoft Excel", "Tools", "Clean datasets, build PivotTables, lookup formulas, and analytical models.", "Advanced", 4),
            ("Python", "Programming", "Automate data preparation and exploratory analysis using pandas and NumPy.", "Competent", 3),
            ("Power BI", "Tools", "Build interactive semantic models, DAX measures, and executive dashboards.", "Competent", 3),
            ("Tableau", "Tools", "Design calculated fields and visual analytical workbooks in Tableau.", "Competent", 3),
            ("Data Cleaning & Wrangling", "Core Domain", "Profile, deduplicate, impute, and validate raw multi-source datasets.", "Advanced", 4),
            ("Statistical Analysis", "Analytics", "Apply descriptive statistics, variance analysis, correlation, and hypothesis testing.", "Competent", 3),
            ("Data Visualisation", "Core Domain", "Choose clear charts, KPI cards, and visual hierarchies for decision-makers.", "Competent", 3),
            ("Dashboard Reporting", "Analytics", "Automate recurring business performance reporting and KPI scorecards.", "Competent", 3),
            ("ETL Fundamentals", "Infrastructure", "Understand extraction, schema transformations, and warehouse staging tables.", "Proficiency", 2),
            ("Experimentation & A/B Testing", "Analytics", "Evaluate conversion lifts, sample power, and statistical significance.", "Competent", 3),
            ("Requirements Gathering", "Business Analysis", "Translate stakeholder questions into verifiable metric definitions.", "Competent", 3),
        ],
    },
    "product manager": {
        "canonical_role": "Product Manager",
        "domain": "Product & Delivery",
        "industry": "Information Technology Services",
        "skills": [
            ("Product Strategy", "Product Management", "Define product vision, positioning, and measurable outcome roadmaps.", "Advanced", 4),
            ("Requirements Engineering", "Business Analysis", "Translate user and business needs into prioritized specifications.", "Advanced", 4),
            ("Stakeholder Management", "Communication & Alignment", "Align engineering, design, legal, and leadership around trade-offs.", "Competent", 3),
            ("Product Analytics", "Data & Analytics", "Use funnels, cohorts, and experimentation metrics to guide product decisions.", "Competent", 3),
            ("Agile Delivery", "Technical Methods", "Lead backlog refinement, sprint prioritization, and iterative releases.", "Competent", 3),
        ],
    },
    "cybersecurity analyst": {
        "canonical_role": "Cybersecurity Analyst",
        "domain": "Security & Risk",
        "industry": "Information Technology Services",
        "skills": [
            ("Security Operations (SIEM)", "Security & Compliance", "Monitor, triage, and correlate security alerts across enterprise telemetry.", "Advanced", 4),
            ("Incident Response", "Security & Compliance", "Contain, investigate, and remediate security incidents.", "Competent", 3),
            ("Vulnerability Management", "Security & Compliance", "Assess CVE severity, exploitability, and remediation SLAs.", "Competent", 3),
            ("Networking Fundamentals", "Cloud & Infrastructure", "Analyze packet captures, firewall rules, and network traffic anomalies.", "Competent", 3),
            ("Identity & Access Management", "Security & Compliance", "Audit authentication flows, least-privilege policies, and RBAC.", "Competent", 3),
        ],
    },
    "data scientist": {
        "canonical_role": "Data Scientist",
        "domain": "Data & AI",
        "industry": "Cross-Industry",
        "skills": [
            ("Python", "Programming & Query Languages", "Build statistical models, data pipelines, and machine learning workflows in Python.", "Advanced", 4),
            ("SQL", "Programming & Query Languages", "Extract, join, and aggregate large analytical datasets in relational/cloud warehouses.", "Advanced", 4),
            ("Statistical Analysis", "Technical Methods", "Design hypothesis tests, confidence intervals, and regression analyses.", "Advanced", 4),
            ("Machine Learning", "AI & Modelling", "Train, evaluate, and validate supervised and unsupervised predictive models.", "Competent", 3),
            ("Experimentation & A/B Testing", "Technical Methods", "Design controlled experiments and measure causal product impact.", "Competent", 3),
            ("Data Visualisation", "Tools & Applications", "Communicate model insights and analytical findings clearly to stakeholders.", "Competent", 3),
        ],
    },
    "junior java developer": {
        "canonical_role": "Junior Java Developer",
        "domain": "Software Engineering",
        "industry": "Information Technology Services",
        "skills": [
            ("Java", "Programming & Query Languages", "Write clean object-oriented Java code and follow team conventions.", "Proficiency", 2),
            ("SQL", "Programming & Query Languages", "Write basic SELECT, JOIN, and aggregation queries in relational databases.", "Proficiency", 2),
            ("Spring Boot", "Frameworks & Technologies", "Implement simple REST endpoints and services under guidance.", "Proficiency", 2),
            ("Git", "Tools & Applications", "Use branching, commits, and pull requests for version control.", "Proficiency", 2),
            ("Automated Testing", "Quality & Testing", "Write unit tests with JUnit for service and repository classes.", "Proficiency", 2),
        ],
    },
    "jr python developer": {
        "canonical_role": "Jr Python Developer",
        "domain": "Software Engineering",
        "industry": "Information Technology Services",
        "skills": [
            ("Python", "Programming & Query Languages", "Develop backend scripts, APIs, and data utilities in Python.", "Proficiency", 2),
            ("SQL", "Programming & Query Languages", "Query relational databases for application features.", "Proficiency", 2),
            ("REST API Design", "Software & Architecture", "Consume and build basic JSON REST APIs.", "Proficiency", 2),
            ("Git", "Tools & Applications", "Collaborate via Git branches and code reviews.", "Proficiency", 2),
            ("Automated Testing", "Quality & Testing", "Write pytest unit tests for modules and endpoints.", "Proficiency", 2),
        ],
    },
    "python developer": {
        "canonical_role": "Python Developer",
        "domain": "Software Engineering",
        "industry": "Information Technology Services",
        "skills": [
            ("Python", "Programming & Query Languages", "Develop backend services, APIs, and data utilities in Python.", "Competent", 3),
            ("SQL", "Programming & Query Languages", "Query and optimize relational databases for application features.", "Competent", 3),
            ("REST API Design", "Software & Architecture", "Design and build production-grade REST APIs.", "Competent", 3),
            ("Git", "Tools & Applications", "Collaborate via Git branches and code reviews.", "Competent", 3),
            ("Automated Testing", "Quality & Testing", "Write pytest unit and integration tests.", "Competent", 3),
        ],
    },
    "senior python developer": {
        "canonical_role": "Senior Python Developer",
        "domain": "Software Engineering",
        "industry": "Information Technology Services",
        "skills": [
            ("Python", "Programming & Query Languages", "Architect complex Python backend services and microservices.", "Advance", 4),
            ("SQL", "Programming & Query Languages", "Design schemas, tune queries, and manage database performance.", "Advance", 4),
            ("REST API Design", "Software & Architecture", "Architect scalable API systems and event-driven architectures.", "Advance", 4),
            ("Git", "Tools & Applications", "Drive Git branching strategies and code governance.", "Advance", 4),
            ("Automated Testing", "Quality & Testing", "Establish test automation frameworks and CI/CD pipelines.", "Advance", 4),
        ],
    },
    "junior software engineer": {
        "canonical_role": "Junior Software Engineer",
        "domain": "Software Engineering",
        "industry": "Information Technology Services",
        "skills": [
            ("Python", "Programming & Query Languages", "Implement software modules and bug fixes cleanly.", "Proficiency", 2),
            ("SQL", "Programming & Query Languages", "Read and write structured relational queries.", "Proficiency", 2),
            ("Git", "Tools & Applications", "Use Git workflows for collaborative software delivery.", "Proficiency", 2),
            ("Automated Testing", "Quality & Testing", "Write unit and integration tests for new features.", "Proficiency", 2),
            ("Software Debugging", "Technical Methods", "Reproduce defects, inspect logs, and verify fixes.", "Proficiency", 2),
        ],
    },
    "junior data analyst": {
        "canonical_role": "Junior Data Analyst",
        "domain": "Data & Analytics",
        "industry": "Cross-Industry",
        "skills": [
            ("SQL", "Programming & Query Languages", "Write basic SELECT, JOIN, and GROUP BY queries for reporting.", "Proficiency", 2),
            ("Microsoft Excel", "Tools & Applications", "Clean datasets, build formulas, and summarize tables in spreadsheets.", "Competent", 3),
            ("Power BI", "Software & Platforms", "Build standard dashboards and visualizations from prepared datasets.", "Proficiency", 2),
            ("Statistical Analysis", "Technical Methods", "Compute descriptive statistics and validate data distributions.", "Proficiency", 2),
        ],
    },
    "senior backend developer": {
        "canonical_role": "Senior Backend Developer",
        "domain": "Software Engineering",
        "industry": "Information Technology Services",
        "skills": [
            ("Python", "Programming & Query Languages", "Architect high-throughput backend services and guide engineering standards.", "Advanced", 4),
            ("SQL", "Programming & Query Languages", "Optimize complex database queries, indexing, and transaction boundaries.", "Advanced", 4),
            ("System Design", "Software & Architecture", "Design resilient, scalable distributed backend architectures.", "Advanced", 4),
            ("REST API Design", "Software & Architecture", "Define API versioning, contracts, and security standards.", "Advanced", 4),
            ("Docker", "Cloud & Infrastructure", "Standardize containerized builds, CI/CD, and runtime reliability.", "Competent", 3),
        ],
    },
    "software engineering intern": {
        "canonical_role": "Software Engineering Intern",
        "domain": "Software Engineering",
        "industry": "Information Technology Services",
        "skills": [
            ("Python", "Programming & Query Languages", "Write foundational scripts and assist with feature tasks.", "Foundation", 1),
            ("Git", "Tools & Applications", "Commit code, open pull requests, and respond to review feedback.", "Proficiency", 2),
            ("SQL", "Programming & Query Languages", "Write simple data retrieval queries with guidance.", "Foundation", 1),
        ],
    },
    "video editor": {
        "canonical_role": "Video Editor",
        "domain": "Media & Creative Production",
        "industry": "Media, Film & Digital Content",
        "skills": [
            ("Adobe Premiere Pro", "Tools", "Assemble rough cuts, timelines, transitions, and multi-track video sequences in Premiere Pro.", "Advanced", 4),
            ("DaVinci Resolve", "Tools", "Perform primary/secondary color grading, node trees, and LUT matching in DaVinci Resolve.", "Advanced", 4),
            ("After Effects Motion Graphics", "Tools", "Animate lower thirds, title sequences, keyframe motion graphics, and visual compositing.", "Competent", 3),
            ("Color Grading & Correction", "Core Domain", "Balance exposure, skin tones, white balance, and Rec.709/HDR color pipelines.", "Advanced", 4),
            ("Audio Mixing & Synchronization", "Core Domain", "Clean dialogue noise, balance LUFS loudness, sync multi-mic audio, and mix sound effects.", "Competent", 3),
            ("Storytelling & Narrative Pacing", "Core Domain", "Structure hooks, shot rhythm, continuity, and emotional pacing for audience retention.", "Advanced", 4),
            ("Multi-Camera Editing", "Core Domain", "Synchronize and cut multi-angle studio, podcast, or event footage smoothly.", "Competent", 3),
            ("Video Codecs & Export Optimization", "Platform", "Configure H.264/H.265/ProRes proxies, bitrates, aspect ratios, and delivery specs.", "Competent", 3),
            ("Footage Ingest & Media Asset Management", "Core Domain", "Organize camera cards, metadata bins, proxy workflows, and project backups.", "Competent", 3),
            ("YouTube & Social Format Adaptation", "Core Domain", "Deliver 16:9, 9:16 Reels/Shorts, captions, and high-retention pacing hooks.", "Competent", 3),
        ],
    },
    "cnc machine operator": {
        "canonical_role": "CNC Machine Operator",
        "domain": "Manufacturing & Precision Engineering",
        "industry": "Industrial Manufacturing",
        "skills": [
            ("CNC Milling & Turning Setup", "Core Domain", "Set up 3-axis/5-axis CNC mills and lathes, chucks, vises, and workholding fixtures.", "Advanced", 4),
            ("G-Code & M-Code Interpretation", "Technical Methods", "Read, verify, and perform minor feed/speed edits in ISO G-code and M-code programs.", "Competent", 3),
            ("Engineering Blueprint & GD&T Reading", "Core Domain", "Interpret engineering drawings, orthographic views, tolerances, and GD&T datums.", "Advanced", 4),
            ("Micrometer & Vernier Caliper Inspection", "Tools", "Measure part dimensions accurately with micrometers, digital calipers, and bore gauges.", "Advanced", 4),
            ("Tool Offset & Workpiece Zero Calibration", "Core Domain", "Touch off cutting tools, set G54 work offsets, and compensate for tool wear.", "Advanced", 4),
            ("Machining Tolerance & Surface Finish Control", "Quality & Testing", "Monitor chatter, chip evacuation, burrs, and surface roughness specs.", "Competent", 3),
            ("Preventive Machine & Coolant Maintenance", "Infrastructure", "Check spindle oil, coolant concentration, filter hygiene, and daily machine checklists.", "Competent", 3),
            ("Shop Floor & Lockout-Tagout Safety", "Security & Compliance", "Enforce PPE, emergency-stop readiness, chip guarding, and LOTO safety protocols.", "Advanced", 4),
        ],
    },
    "wheel alignment technician": {
        "canonical_role": "Wheel Alignment Technician",
        "domain": "Automotive Service & Maintenance",
        "industry": "Automotive Aftermarket & Service",
        "skills": [
            ("Four-Wheel Alignment Geometry", "Core Domain", "Perform precision 2-wheel and 4-wheel computerized alignment across passenger and light commercial vehicles.", "Advanced", 4),
            ("Camber, Caster & Toe Calibration", "Core Domain", "Adjust tie rods, eccentric bolts, shims, and control arms to OEM alignment specifications.", "Advanced", 4),
            ("Steering & Suspension Inspection", "Core Domain", "Diagnose worn ball joints, tie-rod ends, bushings, struts, and wheel bearings before alignment.", "Advanced", 4),
            ("Hunter / Bosch Alignment Systems", "Tools", "Mount laser/camera targets, run vehicle compensation, and interpret live alignment consoles.", "Advanced", 4),
            ("Wheel Balancing & Road-Force Diagnostics", "Core Domain", "Eliminate high-speed steering vibration through dynamic spin balancing and runout checks.", "Competent", 3),
            ("Tire Wear & Vehicle Pull Diagnosis", "Quality & Testing", "Identify cupping, feathering, inner/outer shoulder wear, and road-crown drift root causes.", "Competent", 3),
            ("ADAS Steering Angle Sensor Reset", "Platform", "Calibrate steering angle sensors (SAS) and ADAS centerlines post-alignment via OBD-II.", "Competent", 3),
            ("Customer Inspection Reporting & Workshop Safety", "Communication & Delivery", "Explain before/after alignment printouts clearly and follow two-post lift safety procedures.", "Competent", 3),
        ],
    },
    "managing director": {
        "canonical_role": "Managing Director",
        "domain": "Executive Leadership & General Management",
        "industry": "Corporate Leadership",
        "skills": [
            ("Corporate Strategy & Vision Execution", "Core Domain", "Define multi-year market expansion, competitive positioning, and enterprise strategic roadmaps.", "Expert", 5),
            ("P&L Ownership & Capital Allocation", "Analytics", "Govern revenue targets, EBITDA margins, cash flow discipline, and capital investments.", "Expert", 5),
            ("Board Governance & Investor Relations", "Communication & Alignment", "Lead board reporting, quarterly performance reviews, and institutional investor communications.", "Advanced", 4),
            ("Organizational Scaling & M&A Integration", "Core Domain", "Design executive operating rhythms, cross-functional structure, and post-merger integrations.", "Advanced", 4),
            ("Enterprise Risk & Regulatory Compliance", "Security & Compliance", "Oversee statutory compliance, fiduciary controls, and enterprise continuity planning.", "Advanced", 4),
            ("Commercial Growth & Key Account Sponsorship", "Communication & Alignment", "Sponsor strategic partnerships, enterprise revenue deals, and market entry initiatives.", "Advanced", 4),
            ("Executive Talent Development & Succession", "Workplace Skills", "Build high-performing C-suite/VP leadership benches and succession pipelines.", "Advanced", 4),
        ],
    },
    "electrician": {
        "canonical_role": "Electrician",
        "domain": "Skilled Trades & Facilities",
        "industry": "Construction & Facilities",
        "skills": [
            ("Electrical Wiring & Conduit Installation", "Core Domain", "Install, terminate, and route single-phase and three-phase commercial and residential wiring.", "Advanced", 4),
            ("Circuit Breaker Panels & Switchgear", "Infrastructure", "Wire distribution boards, MCB/MCCB breakers, earthing, and load balancing.", "Advanced", 4),
            ("Multimeter & Insulation Fault Diagnostics", "Tools", "Troubleshoot short circuits, earth leakage, and voltage drops using clamp meters and meggers.", "Advanced", 4),
            ("Electrical Blueprint & Load Schedule Reading", "Core Domain", "Interpret single-line diagrams, schematic symbols, and NEC/IEC wiring standards.", "Competent", 3),
            ("Lockout-Tagout & Arc-Flash Safety", "Security & Compliance", "Execute strict de-energization, testing before touch, PPE, and arc-flash compliance.", "Advanced", 4),
        ],
    },
    "hvac technician": {
        "canonical_role": "HVAC Technician",
        "domain": "Building Systems & Maintenance",
        "industry": "Facilities & Construction",
        "skills": [
            ("HVAC Installation & Commissioning", "Core Domain", "Install split systems, chillers, AHUs, ductwork, and variable refrigerant flow units.", "Advanced", 4),
            ("Refrigeration Cycle & Pressure Diagnostics", "Quality & Testing", "Measure superheat, subcooling, and manifold pressures to diagnose compressor faults.", "Advanced", 4),
            ("EPA Refrigerant Handling & Recovery", "Security & Compliance", "Perform compliant refrigerant recovery, vacuum evacuation, and leak detection.", "Competent", 3),
            ("Thermostat, BMS & Control Wiring", "Tools", "Troubleshoot 24V relays, VFDs, actuators, and building management sensors.", "Competent", 3),
            ("Preventive Chiller & Coil Maintenance", "Core Domain", "Maintain condenser coils, airflow balancing, belts, and seasonal maintenance logs.", "Competent", 3),
        ],
    },
    "graphic designer": {
        "canonical_role": "Graphic Designer",
        "domain": "Design & Creative",
        "industry": "Media, Film & Digital Content",
        "skills": [
            ("Adobe Photoshop & Illustrator", "Tools", "Create vector brand marks, composite imagery, and print/digital production assets.", "Advanced", 4),
            ("Figma Layout & Design Systems", "Tools", "Design responsive marketing landing visuals, component libraries, and social templates.", "Competent", 3),
            ("Typography & Visual Hierarchy", "Core Domain", "Pair typefaces, grid spacing, and visual focal order for high readability.", "Advanced", 4),
            ("Brand Identity & Guidelines", "Core Domain", "Maintain cohesive color palettes, iconography, and brand consistency across channels.", "Competent", 3),
            ("Print Pre-Press & CMYK Packaging", "Platform", "Prepare bleed, trim marks, CMYK separations, and print-ready PDF proofs.", "Competent", 3),
        ],
    },
    "supply chain coordinator": {
        "canonical_role": "Supply Chain Coordinator",
        "domain": "Supply Chain & Operations",
        "industry": "Logistics & Distribution",
        "skills": [
            ("Inventory & Demand Planning", "Core Domain", "Monitor safety stock, reorder points, SKU velocity, and forecast variances.", "Advanced", 4),
            ("Freight & Carrier Coordination", "Core Domain", "Schedule FTL/LTL, ocean, and air shipments while managing customs documentation.", "Competent", 3),
            ("ERP & Warehouse Management Systems (SAP/WMS)", "Platform", "Process purchase orders, ASN receipts, and stock reconciliations in ERP/WMS.", "Competent", 3),
            ("Vendor & Lead-Time Management", "Communication & Delivery", "Track supplier OTIF SLA compliance and resolve transit bottlenecks.", "Competent", 3),
            ("Excel Supply Chain Modeling", "Tools", "Build landed-cost sheets, SKU ABC classification, and KPI trackers.", "Competent", 3),
        ],
    },
    "hr recruiter": {
        "canonical_role": "HR Recruiter",
        "domain": "Human Resources",
        "industry": "Staffing & People Operations",
        "skills": [
            ("Full-Cycle Talent Sourcing & Screening", "Core Domain", "Manage intake briefs, boolean sourcing, structured screening, and offer closing.", "Advanced", 4),
            ("Applicant Tracking Systems (ATS)", "Platform", "Maintain pipeline hygiene, stage SLAs, and compliance audit trails in ATS.", "Competent", 3),
            ("Competency-Based Interviewing", "Core Domain", "Calibrate scorecards and behavioral interviews with hiring managers.", "Competent", 3),
            ("Candidate Experience & Offer Negotiation", "Communication & Alignment", "Coordinate timely feedback, compensation benchmarking, and counteroffer resolution.", "Competent", 3),
            ("Hiring Funnel & Time-to-Fill Analytics", "Analytics", "Track conversion ratios, source quality, and diversity pipeline metrics.", "Proficiency", 2),
        ],
    },
    "accountant": {
        "canonical_role": "Accountant",
        "domain": "Finance & Accounting",
        "industry": "Financial Services",
        "skills": [
            ("General Ledger & Month-End Close", "Core Domain", "Prepare journal entries, accruals, bank reconciliations, and trial balance reviews.", "Advanced", 4),
            ("GAAP / IFRS Financial Reporting", "Security & Compliance", "Compile balance sheets, P&L statements, and statutory audit schedules cleanly.", "Advanced", 4),
            ("Accounts Payable & Receivable", "Core Domain", "Manage vendor invoicing, aging schedules, credit controls, and collections.", "Competent", 3),
            ("Tax Filing & GST / VAT Compliance", "Security & Compliance", "Calculate indirect taxes, TDS/withholding reconciliations, and timely statutory returns.", "Competent", 3),
            ("Microsoft Excel & Accounting Software (Tally/QuickBooks)", "Tools", "Automate ledger reconciliations and financial schedules in spreadsheets and ERP.", "Advanced", 4),
        ],
    },
    "pharmacist": {
        "canonical_role": "Pharmacist",
        "domain": "Healthcare & Clinical Operations",
        "industry": "Healthcare & Pharmaceuticals",
        "skills": [
            ("Prescription Verification & Dispensing Accuracy", "Core Domain", "Verify dosage ranges, contraindications, and legal validity prior to dispensing.", "Expert", 5),
            ("Drug Interaction & Clinical Counseling", "Core Domain", "Screen polypharmacy interactions and counsel patients on safe medication adherence.", "Advanced", 4),
            ("Controlled Substance & Pharmacy Law Compliance", "Security & Compliance", "Maintain DEA/regulatory narcotics logs, batch traceability, and cold-chain audits.", "Advanced", 4),
            ("Pharmacy Inventory & Cold-Chain Storage", "Core Domain", "Control expiry rotation (FEFO), refrigerator temperature logs, and formulary stock.", "Competent", 3),
            ("Pharmacy Management Software & Claims", "Platform", "Process e-prescriptions, insurance prior authorizations, and patient profiles.", "Competent", 3),
        ],
    },
    "civil site engineer": {
        "canonical_role": "Civil Site Engineer",
        "domain": "Civil Engineering & Construction",
        "industry": "Infrastructure & Real Estate",
        "skills": [
            ("Construction Supervision & Setting Out", "Core Domain", "Translate structural drawings onto site elevations, grids, and formwork.", "Advanced", 4),
            ("Concrete Mix, Reinforcement & Quality Testing", "Quality & Testing", "Inspect rebar bar-bending schedules, slump tests, and cube compressive strength.", "Advanced", 4),
            ("AutoCAD & Structural Drawing Interpretation", "Tools", "Verify architectural, structural, and MEP clash details on CAD blueprints.", "Competent", 3),
            ("Bill of Quantities (BOQ) & Progress Billing", "Analytics", "Measure site quantities, contractor measurements, and cost-to-complete tracking.", "Competent", 3),
            ("Site HSE & Scaffolding Safety", "Security & Compliance", "Enforce working-at-height, excavation shoring, and construction site safety audits.", "Advanced", 4),
        ],
    },
    "chief financial officer": {
        "canonical_role": "Chief Financial Officer",
        "domain": "Finance & Accounting",
        "industry": "Banking & Financial Services",
        "job_family": "Executive Leadership",
        "career_level": "Executive",
        "skills": [
            ("Capital Allocation & Corporate Investment Strategy", "Financial Strategy", "Determine corporate investment strategy, dividend policies, and portfolio capital deployment.", "Expert", 5),
            ("Treasury & Cash Flow Governance", "Treasury", "Manage organizational liquidity, cash flows, debt covenants, and foreign exchange exposure.", "Advanced", 4),
            ("Financial Planning & Analysis (FP&A)", "Financial Planning", "Direct corporate forecasting, enterprise budgeting, long-range financial modeling, and variance analysis.", "Expert", 5),
            ("SEC & Statutory Financial Reporting (GAAP/IFRS)", "Financial Reporting", "Oversee GAAP/IFRS compliance, 10-K/10-Q filing accuracy, and regulatory disclosure standards.", "Expert", 5),
            ("Enterprise Risk Management & Internal Controls", "Risk Governance", "Design corporate risk frameworks, internal financial controls, and SOX compliance architectures.", "Advanced", 4),
            ("Mergers & Acquisitions (M&A) Due Diligence", "Corporate Development", "Lead financial valuation, target due diligence, deal structuring, and post-merger integration.", "Advanced", 4),
            ("Board of Directors & Investor Relations", "Executive Leadership", "Present financial performance, quarterly earnings, and strategic capital plans to the Board.", "Expert", 5),
            ("Corporate Tax Strategy & Transfer Pricing", "Taxation", "Optimize multi-jurisdictional corporate tax planning, transfer pricing, and statutory compliance.", "Advanced", 4),
            ("ERP Financial Architecture & Ledger Integrity", "Financial Technology", "Govern enterprise ERP financial architectures (SAP, Oracle, NetSuite) and ledger integrity.", "Competent", 3),
            ("P&L Governance & Strategic Cost Optimization", "Operations Finance", "Enforce operating margin targets, EBITDA optimization, and strategic cost containment.", "Expert", 5),
        ],
    },
    "chief executive officer": {
        "canonical_role": "Chief Executive Officer",
        "domain": "Corporate Executive & Leadership",
        "industry": "Executive Management",
        "job_family": "Executive Leadership",
        "career_level": "Executive",
        "skills": [
            ("Enterprise Corporate Strategy & Vision", "Leadership", "Formulate long-term organizational vision, market positioning, and enterprise growth vectors.", "Expert", 5),
            ("Board Governance & Stakeholder Alignment", "Governance", "Lead Board relations, shareholder communications, and corporate fiduciary responsibilities.", "Expert", 5),
            ("Executive Capital Allocation", "Finance", "Direct capital deployment, strategic M&A investments, and shareholder return frameworks.", "Expert", 5),
            ("Organizational Leadership & Culture", "Talent", "Inspire global workforces, define company culture, and cultivate C-suite leadership benches.", "Expert", 5),
            ("Enterprise Crisis Management", "Risk", "Navigate geopolitical, regulatory, reputational, and systemic crises with decisive leadership.", "Expert", 5),
        ],
    },
    "chief technology officer": {
        "canonical_role": "Chief Technology Officer",
        "domain": "Technology & Engineering Leadership",
        "industry": "Information Technology & Services",
        "job_family": "Executive Leadership",
        "career_level": "Executive",
        "skills": [
            ("Technology Strategy & Architecture Vision", "Architecture", "Define multi-year technical vision, platform scalability, and technology innovation roadmaps.", "Expert", 5),
            ("Engineering Leadership & R&D Governance", "Engineering", "Lead global engineering organizations, establish engineering velocity metrics, and mentor VPs.", "Expert", 5),
            ("Cloud Infrastructure & Scalability Architecture", "Infrastructure", "Govern enterprise cloud strategy, distributed resilience, and disaster recovery architectures.", "Advanced", 4),
            ("Cybersecurity & Enterprise Risk Oversight", "Security", "Direct enterprise cybersecurity posture, data protection compliance, and threat mitigation.", "Advanced", 4),
            ("AI & Emerging Technology Adoption", "Innovation", "Evaluate and integrate generative AI, LLM systems, and disruptive platforms strategically.", "Advanced", 4),
        ],
    },
    "chief operating officer": {
        "canonical_role": "Chief Operating Officer",
        "domain": "Operations & Supply Chain",
        "industry": "Corporate Operations & Management",
        "job_family": "Executive Leadership",
        "career_level": "Executive",
        "skills": [
            ("Global Operations Optimization", "Operations", "Direct cross-functional operational workflows, KPIs, and enterprise productivity initiatives.", "Expert", 5),
            ("Supply Chain Resilience & Logistics", "Supply Chain", "Govern end-to-end global supply chain networks, vendor agreements, and inventory velocity.", "Advanced", 4),
            ("Business Continuity & Crisis Response", "Risk", "Establish operational risk management protocols and global business continuity plans.", "Advanced", 4),
        ],
    },
    "human resources business partner": {
        "canonical_role": "Human Resources Business Partner",
        "domain": "Human Resources & Talent Management",
        "industry": "Human Resources & People Operations",
        "job_family": "People Operations",
        "career_level": "Senior",
        "skills": [
            ("Strategic Workforce Planning", "People Strategy", "Partner with business leaders to align headcount growth, talent acquisition, and workforce capacity.", "Advanced", 4),
            ("Employee Relations & Conflict Resolution", "Employee Relations", "Investigate workplace grievances, mediate employee conflicts, and ensure fair labor practice compliance.", "Advanced", 4),
            ("Organizational Design & Change Management", "Organizational Development", "Architect departmental reorganizations, transition frameworks, and change communication.", "Competent", 3),
            ("Performance Management Frameworks", "Talent Governance", "Drive annual performance review cycles, merit planning, and promotion calibration.", "Advanced", 4),
            ("Labor Law & Regulatory Compliance", "Compliance", "Ensure adherence to federal, state, and local employment laws, EEOC, and workplace regulations.", "Advanced", 4),
        ],
    },
    "software development engineer": {
        "canonical_role": "Software Development Engineer",
        "domain": "Software & Web Development",
        "industry": "Information Technology & Services",
        "job_family": "Engineering",
        "career_level": "Mid-level",
        "skills": [
            ("Data Structures & Algorithms", "Computer Science", "Implement optimal algorithms, memory-efficient data structures, and computational complexity bounds.", "Advanced", 4),
            ("Distributed Systems Architecture", "Architecture", "Design horizontally scalable, fault-tolerant microservices and asynchronous message queues.", "Advanced", 4),
            ("Clean Code & Software Design Patterns", "Engineering", "Apply SOLID principles, design patterns, refactoring techniques, and comprehensive automated testing.", "Advanced", 4),
            ("API Design & Microservices (REST/gRPC)", "API Engineering", "Author declarative OpenAPI and gRPC interfaces with strict serialization and rate-limiting.", "Advanced", 4),
            ("CI/CD & Cloud Infrastructure Automation", "DevOps", "Construct robust deployment pipelines, Docker containers, and infrastructure-as-code scripts.", "Competent", 3),
        ],
    },
    "internal auditor": {
        "canonical_role": "Internal Auditor",
        "domain": "Finance & Accounting",
        "industry": "Banking, Financial Services & Corporate",
        "job_family": "Audit & Compliance",
        "career_level": "Mid-level",
        "skills": [
            ("Internal Audit Methodologies (IIA Standards)", "Audit", "Execute risk-based internal audits adhering to Institute of Internal Auditors (IIA) standards.", "Advanced", 4),
            ("SOX 404 & Internal Controls Assessment", "Compliance", "Test and document design and operating effectiveness of key internal controls over financial reporting.", "Advanced", 4),
            ("Operational Audit & Fraud Risk Reviews", "Risk", "Identify operational vulnerabilities, process inefficiencies, and red flags for corporate fraud.", "Advanced", 4),
            ("Audit Sampling & Data Analytics (ACL/IDEA)", "Analytics", "Analyze full ledger transaction sets using data extraction tools to isolate control exceptions.", "Competent", 3),
        ],
    },
    "external auditor": {
        "canonical_role": "External Auditor",
        "domain": "Finance & Accounting",
        "industry": "Public Accounting & Professional Services",
        "job_family": "Public Accounting",
        "career_level": "Mid-level",
        "skills": [
            ("Statutory Financial Statement Audit (GAAP/IFRS)", "Audit", "Perform substantive testing of balance sheets, income statements, and cash flows under PCAOB/AICPA.", "Advanced", 4),
            ("Substantive Audit Procedures & Testing", "Audit", "Conduct confirmation of receivables, inventory physical observations, and cutoff testing.", "Advanced", 4),
            ("Audit Opinion Drafting & Workpaper Documentation", "Documentation", "Prepare rigorous workpapers supporting external independent auditor opinions.", "Advanced", 4),
        ],
    },
    "financial auditor": {
        "canonical_role": "Financial Auditor",
        "domain": "Finance & Accounting",
        "industry": "Banking & Financial Services",
        "job_family": "Financial Audit",
        "career_level": "Mid-level",
        "skills": [
            ("General Ledger & Account Reconciliation Audit", "Accounting", "Audit balance sheet accounts, reconcile complex bank accounts, and verify journal entries.", "Advanced", 4),
            ("Financial Statement Analysis & Ratio Diagnostics", "Analysis", "Calculate financial ratios, variance anomalies, and assess going-concern solvency assumptions.", "Advanced", 4),
            ("Financial Risk & Regulatory Compliance (SOX/Basel)", "Compliance", "Audit adherence to banking regulations, capital adequacy, and statutory disclosure requirements.", "Advanced", 4),
        ],
    },
    "it auditor": {
        "canonical_role": "IT Auditor",
        "domain": "Information Security & Risk Management",
        "industry": "Information Technology & Financial Services",
        "job_family": "IT Governance",
        "career_level": "Mid-level",
        "skills": [
            ("IT General Controls (ITGC) Audit", "Audit", "Evaluate logical access, user provisioning, change management, and computer operations controls.", "Advanced", 4),
            ("SOC 1 & SOC 2 Attestation Standards", "Compliance", "Assess third-party service organization controls against AICPA Trust Services Criteria.", "Advanced", 4),
            ("Information Security Frameworks (ISO 27001 / NIST)", "Security", "Audit enterprise adherence to ISO 27001, NIST CSF, and CIS security benchmarks.", "Advanced", 4),
            ("CISA & Cybersecurity Governance", "Governance", "Review identity & access management, penetration test remediation, and DR/BCP testing.", "Advanced", 4),
        ],
    },
    "project manager": {
        "canonical_role": "Project Manager",
        "domain": "Project & Delivery Management",
        "industry": "Information Technology & Enterprise Services",
        "job_family": "Delivery Management",
        "career_level": "Mid-level",
        "skills": [
            ("Agile & Waterfall Project Management (PMP/Scrum)", "Delivery", "Manage end-to-end project lifecycles, sprint ceremonies, milestones, and deliverable commitments.", "Advanced", 4),
            ("Project Scope & Schedule Management", "Planning", "Construct detailed WBS, critical path schedules, Gantt charts, and change-control protocols.", "Advanced", 4),
            ("Budget & Resource Allocation Management", "Financials", "Track project cost variance (EVM), burn rates, contractor staffing, and resource utilization.", "Advanced", 4),
            ("Risk & Issue Mitigation (RAID Logs)", "Risk", "Maintain proactive RAID logs, facilitate escalation paths, and resolve operational blockers.", "Advanced", 4),
        ],
    },
    "program manager": {
        "canonical_role": "Program Manager",
        "domain": "Program & Operations Management",
        "industry": "Enterprise & Cross-Functional Operations",
        "job_family": "Program Governance",
        "career_level": "Senior",
        "skills": [
            ("Multi-Project Portfolio Governance (PgMP)", "Governance", "Govern multi-year strategic program portfolios, interdependent workstreams, and business benefits.", "Expert", 5),
            ("Cross-Functional Stakeholder Alignment", "Stakeholder Management", "Align executive sponsors, engineering leads, product directors, and commercial teams.", "Expert", 5),
            ("Program Budgeting & Capital Tracking", "Financial Governance", "Manage aggregate multi-million dollar program budgets and return-on-investment realization.", "Advanced", 4),
        ],
    },
    "chief human resources officer": {
        "canonical_role": "Chief Human Resources Officer",
        "domain": "Human Resources & Talent Management",
        "industry": "Corporate Services & Human Resources",
        "job_family": "Executive Leadership",
        "career_level": "Executive",
        "skills": [
            ("Strategic Workforce Planning", "People Strategy", "Align multi-year talent acquisition, capability development, and organizational capacity with enterprise goals.", "Expert", 5),
            ("Executive Succession", "Leadership Development", "Govern executive talent pipelines, board succession roadmaps, and C-suite talent retention.", "Expert", 5),
            ("Compensation Committee Governance", "Total Rewards", "Formulate executive compensation structures, equity incentive policies, and regulatory compliance.", "Advanced", 4),
            ("Organizational Design", "Organizational Development", "Architect enterprise organizational models, spans and layers, and change leadership frameworks.", "Advanced", 4),
        ],
    },
    "chartered accountant": {
        "canonical_role": "Chartered Accountant",
        "domain": "Finance & Accounting",
        "industry": "Accounting & Professional Services",
        "job_family": "Professional Accounting",
        "career_level": "Professional",
        "skills": [
            ("Statutory Financial Audit", "Audit & Assurance", "Conduct comprehensive statutory audits of financial statements in accordance with auditing standards.", "Advanced", 4),
            ("IFRS/GAAP Compliance", "Financial Reporting", "Ensure rigorous adherence to international and national financial reporting frameworks and disclosures.", "Advanced", 4),
            ("Corporate Taxation", "Taxation", "Manage direct and indirect tax filings, transfer pricing compliance, and corporate tax strategy.", "Advanced", 4),
            ("Financial Risk Management", "Risk & Advisory", "Identify, quantify, and mitigate enterprise financial, credit, and operational risk exposures.", "Competent", 3),
        ],
    },
    "electrical engineer": {
        "canonical_role": "Electrical Engineer",
        "domain": "Electrical Engineering",
        "industry": "Engineering & Technology",
        "job_family": "Engineering",
        "career_level": "Mid-level",
        "skills": [
            ("Power Distribution Systems", "Power Systems", "Design, analyze, and maintain medium and low voltage power distribution architectures.", "Advanced", 4),
            ("Circuit Analysis", "Electronics", "Perform AC/DC circuit analysis, schematic design, and simulation using SPICE tools.", "Competent", 3),
            ("Embedded Systems", "Hardware Systems", "Develop microcontroller interfaces, firmware integration, and sensor data acquisition systems.", "Competent", 3),
            ("PLC Programming", "Industrial Automation", "Program and troubleshoot programmable logic controllers (PLCs) and SCADA systems for automation.", "Competent", 3),
            ("Industrial Safety", "Safety & Compliance", "Enforce OSHA, NEC, and NFPA electrical safety standards, lock-out/tag-out, and arc flash safety.", "Advanced", 4),
        ],
    },
    ".net developer": {
        "canonical_role": ".NET Developer",
        "domain": "Software Development",
        "industry": "Information Technology Services",
        "job_family": "Engineering",
        "career_level": "Mid-level",
        "skills": [
            ("C# & Object-Oriented Programming", "Programming & Query Languages", "Develop enterprise applications using modern C# features, object-oriented design patterns, asynchronous programming, and LINQ.", "Advanced", 4),
            (".NET Core & ASP.NET Core Web API", "Frameworks & Technologies", "Design, build, and deploy high-performance RESTful Web APIs and microservices using ASP.NET Core.", "Advanced", 4),
            ("Entity Framework Core & Data Access", "Software Platforms", "Model and optimize database persistence, code-first migrations, queries, and transactions with Entity Framework Core and SQL Server.", "Advanced", 4),
            ("Relational Database Design & SQL Server", "Tools & Applications", "Write optimized T-SQL queries, stored procedures, indexing strategies, and database schemas on Microsoft SQL Server.", "Advanced", 4),
            ("Cloud Deployment & Azure Services", "Software Platforms", "Deploy and manage containerized .NET applications using Azure App Service, Azure Functions, Azure SQL, and Docker.", "Competent", 3),
            ("Unit Testing & CI/CD Pipelines", "Technical Methods", "Implement test-driven development with xUnit/NUnit, Moq, and automated build and release pipelines using GitHub Actions or Azure DevOps.", "Competent", 3),
            ("Microservices Architecture & Event Streaming", "Technical Methods", "Build distributed decoupled services using message brokers (RabbitMQ, Kafka, Azure Service Bus) and API gateways.", "Competent", 3),
        ],
    },
    "backend developer": {
        "canonical_role": "Backend Developer",
        "domain": "Software & Web Development",
        "industry": "Information Technology & Services",
        "job_family": "Engineering",
        "career_level": "Mid-level",
        "skills": [
            ("API & Microservices Architecture", "Architecture", "Design and build scalable RESTful and gRPC microservices with declarative contracts and rate-limiting.", "Advanced", 4),
            ("Database Design & Query Optimization (SQL/NoSQL)", "Data Management", "Architect relational schemas, indexes, partitioning, and transactional integrity across Postgres and distributed stores.", "Advanced", 4),
            ("Server-Side Logic & Business Workflows", "Software Engineering", "Implement clean domain models, enterprise service patterns, and event-driven business processing.", "Advanced", 4),
            ("Authentication, Authorization & Security Protocols", "Security", "Enforce robust identity management, OAuth2/OIDC flows, JWT verification, and zero-trust API boundaries.", "Advanced", 4),
            ("Asynchronous Processing & Message Queues", "Distributed Systems", "Integrate message queues (Kafka, RabbitMQ) and distributed task workers with retry policies.", "Competent", 3),
            ("Automated Testing & CI/CD Deployment", "DevOps & Quality", "Author comprehensive unit and integration test suites and deploy containerized services via automated pipelines.", "Competent", 3),
        ],
    },
    "frontend developer": {
        "canonical_role": "Frontend Developer",
        "domain": "Software & Web Development",
        "industry": "Information Technology & Services",
        "job_family": "Engineering",
        "career_level": "Mid-level",
        "skills": [
            ("Modern Web Frameworks (React/Vue/Next.js)", "Software Engineering", "Build responsive single-page and server-rendered web applications using modern component architectures.", "Advanced", 4),
            ("Responsive UI/UX Implementation & CSS Systems", "User Interface", "Translate design system tokens, flexbox/grid layouts, and responsive behaviors into semantic HTML and CSS.", "Advanced", 4),
            ("Client-Side State Management & Data Fetching", "Software Engineering", "Manage global state, cache policies, and reactive data streams using modern state libraries.", "Advanced", 4),
            ("Web Accessibility (WCAG 2.1) & Standards", "Accessibility", "Enforce ARIA semantics, keyboard navigation, contrast compliance, and screen-reader compatibility.", "Competent", 3),
            ("Frontend Performance Optimization & Core Web Vitals", "Web Performance", "Optimize bundle sizes, lazy loading, code splitting, and Core Web Vitals (LCP, FID, CLS).", "Advanced", 4),
            ("Component Testing & E2E Test Automation", "Quality Assurance", "Author component tests with Vitest/Jest and end-to-end user workflows using Playwright or Cypress.", "Competent", 3),
        ],
    },
    "chief marketing officer": {
        "canonical_role": "Chief Marketing Officer",
        "domain": "Marketing & Brand Strategy",
        "industry": "Marketing, Advertising & Media",
        "job_family": "Executive Leadership",
        "career_level": "Executive",
        "skills": [
            ("Enterprise Marketing Strategy & Brand Positioning", "Executive Leadership", "Architect unified global brand identity, value propositions, and market differentiation strategy.", "Expert", 5),
            ("Omnichannel Customer Acquisition & Revenue Growth", "Growth & Acquisition", "Direct performance marketing, lifecycle conversion funnels, and customer lifetime value expansion.", "Expert", 5),
            ("Marketing Budget Allocation & ROI Governance", "Financial Management", "Allocate capital across channels, optimize customer acquisition costs (CAC), and defend marketing ROI to the board.", "Advanced", 4),
            ("Market Research & Competitive Positioning", "Strategic Planning", "Evaluate market dynamics, customer sentiment, competitive vectors, and addressable market expansion.", "Advanced", 4),
            ("Executive Leadership & Cross-Functional Alignment", "Governance & Leadership", "Align marketing objectives with product roadmaps, sales targets, and executive board governance.", "Expert", 5),
        ],
    },
    "chief information officer": {
        "canonical_role": "Chief Information Officer",
        "domain": "Information Technology & Systems",
        "industry": "Information Technology & Services",
        "job_family": "Executive Leadership",
        "career_level": "Executive",
        "skills": [
            ("Enterprise IT Strategy & Digital Transformation", "Executive Leadership", "Formulate long-term technology vision, enterprise architecture modernization, and business alignment.", "Expert", 5),
            ("Cloud & Infrastructure Modernization", "Technology Architecture", "Drive hybrid-cloud migration, legacy system decommissioning, and scalable enterprise computing.", "Expert", 5),
            ("Enterprise IT Governance, Risk & Compliance", "IT Governance", "Establish ITIL service governance, vendor risk oversight, disaster recovery, and regulatory compliance.", "Advanced", 4),
            ("Strategic Vendor & Contract Management", "Procurement & Partnerships", "Negotiate enterprise software licenses, cloud master agreements, and strategic systems integrator partnerships.", "Advanced", 4),
            ("IT Capital Expenditure & Operational Budgeting", "Financial Management", "Manage multimillion-dollar technology operating and capital expenditure budgets with rigorous financial controls.", "Advanced", 4),
        ],
    },
    "chief information security officer": {
        "canonical_role": "Chief Information Security Officer",
        "domain": "Cybersecurity & Risk Management",
        "industry": "Information Security & Enterprise Risk",
        "job_family": "Executive Leadership",
        "career_level": "Executive",
        "skills": [
            ("Enterprise Cybersecurity Posture & Risk Management", "Executive Leadership", "Establish enterprise cyber risk tolerance, board reporting, threat surface reduction, and cyber insurance posture.", "Expert", 5),
            ("Regulatory Compliance & Security Frameworks", "Compliance & Governance", "Enforce audit-ready compliance against SOC2, ISO 27001, HIPAA, GDPR, and NIST cybersecurity frameworks.", "Expert", 5),
            ("Security Operations Center (SOC) & Incident Response", "Security Operations", "Oversee 24/7 SIEM/SOAR monitoring, breach containment playbooks, digital forensics, and crisis communications.", "Expert", 5),
            ("Threat Intelligence & Vulnerability Management", "Cyber Defense", "Track emerging advanced persistent threats (APTs), zero-day exploits, and prioritize patch remediation.", "Advanced", 4),
            ("Zero Trust Security Architecture Engineering", "Architecture", "Design identity-based perimeter security, micro-segmentation, mutual TLS, and privileged access management.", "Expert", 5),
        ],
    },
    "site reliability engineer": {
        "canonical_role": "Site Reliability Engineer",
        "domain": "DevOps & Infrastructure",
        "industry": "Information Technology & Services",
        "job_family": "Engineering",
        "career_level": "Mid-level",
        "skills": [
            ("Service Level Objectives (SLO/SLI) & Error Budgets", "Reliability Engineering", "Define, instrument, and enforce SLI/SLO metrics and manage error budgets to balance velocity and reliability.", "Advanced", 4),
            ("Distributed Observability & Telemetry (OpenTelemetry)", "Monitoring & Metrics", "Instrument distributed tracing, high-cardinality metrics, and structured log aggregation for microservices.", "Advanced", 4),
            ("Automated Incident Response & Blameless Postmortems", "Incident Management", "Execute automated incident runbooks, PagerDuty triage, and author blameless post-incident corrective actions.", "Advanced", 4),
            ("Infrastructure as Code & Cloud Automation", "Cloud & Infrastructure", "Manage production cloud resources idempotently using Terraform, CloudFormation, and GitOps workflows.", "Advanced", 4),
            ("Container Orchestration & Kubernetes Operations", "Platforms & Systems", "Architect high-availability Kubernetes clusters, ingress controllers, horizontal pod autoscalers, and service meshes.", "Advanced", 4),
        ],
    },
    "business intelligence analyst": {
        "canonical_role": "Business Intelligence Analyst",
        "domain": "Data & Analytics",
        "industry": "Financial Services & Technology",
        "job_family": "Analytics",
        "career_level": "Mid-level",
        "skills": [
            ("Power BI", "Data Visualization", "Design enterprise semantic models, DAX measures, and executive dashboards.", "Advanced", 4),
            ("SQL", "Database & Querying", "Write high-performance SQL queries, window functions, and aggregation procedures.", "Advanced", 4),
            ("Data Warehousing", "Data Architecture", "Model star and snowflake dimensional schemas for business intelligence.", "Competent", 3),
            ("ETL Pipeline Development", "Data Engineering", "Extract, transform, and load multi-source operational data into analytics marts.", "Competent", 3),
            ("Executive KPI Reporting", "Business Analysis", "Translate business KPIs into real-time decision scorecards and variance reports.", "Advanced", 4),
            ("Tableau", "Data Visualization", "Develop interactive Tableau workbooks, LOD expressions, and dashboard actions.", "Competent", 3),
        ],
    },
    "financial data analyst": {
        "canonical_role": "Financial Data Analyst",
        "domain": "Financial Analytics",
        "industry": "Financial Services & Banking",
        "job_family": "Finance & Analytics",
        "career_level": "Mid-level",
        "skills": [
            ("Financial Modeling", "Corporate Finance", "Build discounted cash flow, three-statement, and sensitivity analysis models.", "Advanced", 4),
            ("SQL", "Database & Querying", "Query transactional banking and general ledger databases for variance reporting.", "Advanced", 4),
            ("Python for Finance", "Quantitative Analysis", "Analyze time-series financial returns, risk metrics, and automated reconciliations.", "Competent", 3),
            ("Advanced Excel & VBA", "Financial Modeling", "Construct dynamic financial workbooks with index-match, solver, and automated macros.", "Advanced", 4),
            ("Regulatory & Compliance Reporting", "Risk & Governance", "Prepare SOX, Basel, and statutory financial compliance audit schedules.", "Competent", 3),
            ("Variance & Trend Analysis", "FP&A", "Explain budget versus actual variances and deliver quarterly forecasts to leadership.", "Advanced", 4),
        ],
    },
    "credit risk analyst": {
        "canonical_role": "Credit Risk Analyst",
        "domain": "Risk & Compliance",
        "industry": "Banking & Financial Services",
        "job_family": "Risk Management",
        "career_level": "Mid-level",
        "skills": [
            ("Credit Risk Modeling & Scoring", "Technical Methods", "Build and calibrate probability of default (PD), loss given default (LGD), and exposure at default (EAD) rating models.", "Advanced", 4),
            ("Financial Statement Analysis", "Industry Knowledge", "Analyze audited corporate balance sheets, cash flows, and debt service coverage ratios (DSCR).", "Advanced", 4),
            ("Regulatory Capital & Basel Frameworks (Basel III/IV)", "Industry Knowledge", "Apply Basel capital adequacy rules, standardized credit approaches, and stress testing guidelines.", "Advanced", 4),
            ("SQL & Data Extraction", "Programming & Query Languages", "Query borrower transactional histories, delinquency trends, and credit bureau feeds.", "Competent", 3),
            ("Python / R Risk Analytics", "Technical Methods", "Implement statistical scoring models, logistic regressions, and portfolio migration matrices.", "Competent", 3),
            ("Underwriting Governance & Policy Assessment", "Industry Knowledge", "Evaluate loan covenants, security collaterals, and credit committee approval memos.", "Competent", 3),
            ("Credit Portfolio Stress Testing", "Technical Methods", "Simulate macroeconomic stress scenarios and evaluate impairment loss provisions under IFRS 9 / CECL.", "Advanced", 4),
        ],
    },
    "cloud architect": {
        "canonical_role": "Cloud Architect",
        "domain": "Cloud & Infrastructure",
        "industry": "Information Technology Services",
        "job_family": "Architecture",
        "career_level": "Senior",
        "skills": [
            ("Cloud Architecture & Well-Architected Framework", "Software & Architecture", "Design resilient, multi-region enterprise solutions adhering to AWS/Azure/GCP Well-Architected principles.", "Expert", 5),
            ("Infrastructure as Code (Terraform / CloudFormation)", "Cloud & Infrastructure", "Standardize modular, reusable infrastructure templates and automated drift detection.", "Advanced", 4),
            ("Cloud Security & Identity Governance (IAM)", "Security & Compliance", "Enforce zero-trust architecture, role-based access, least privilege, and KMS encryption standards.", "Advanced", 4),
            ("Container Orchestration & Kubernetes", "Cloud & Infrastructure", "Architect production Kubernetes clusters, ingress controllers, service meshes, and auto-scaling.", "Advanced", 4),
            ("Cost Optimization & FinOps", "Industry Knowledge", "Govern cloud spending, compute reservations, rightsizing, and cost allocation tags.", "Advanced", 4),
            ("High Availability & Disaster Recovery Planning", "Technical Methods", "Architect cross-region active-active failover, RTO/RPO SLAs, and backup replication topologies.", "Expert", 5),
            ("Cloud Networking (VPC, Transit Gateway, DirectConnect)", "Cloud & Infrastructure", "Design hybrid connectivity, private link endpoints, BGP routing, and network firewalls.", "Advanced", 4),
        ],
    },
    "devops engineer": {
        "canonical_role": "DevOps Engineer",
        "domain": "DevOps & Infrastructure",
        "industry": "Information Technology Services",
        "job_family": "Engineering",
        "career_level": "Mid-level",
        "skills": [
            ("CI/CD Pipeline Automation (GitHub Actions / GitLab CI / Jenkins)", "Tools & Applications", "Build, test, and deploy automated release pipelines with automated quality gates.", "Advanced", 4),
            ("Docker & Containerization", "Software & Platforms", "Author optimized multi-stage Dockerfiles and manage container image registries with vulnerability scanning.", "Advanced", 4),
            ("Kubernetes Administration", "Cloud & Infrastructure", "Deploy, monitor, and troubleshoot workloads, ConfigMaps, Secrets, and Helm charts.", "Competent", 3),
            ("Infrastructure as Code (Terraform)", "Cloud & Infrastructure", "Provision cloud infrastructure and state management using declarative Terraform modules.", "Competent", 3),
            ("Linux System Administration & Shell Scripting", "Software & Platforms", "Troubleshoot Linux OS services, network sockets, file permissions, and Bash automation.", "Advanced", 4),
            ("Observability & Monitoring (Prometheus / Grafana)", "Tools & Applications", "Configure alerting rules, scrape exporters, metrics collection, and operational dashboards.", "Competent", 3),
            ("Git & Branching Strategies", "Tools & Applications", "Enforce trunk-based development, semantic release tagging, and branch protection policies.", "Competent", 3),
        ],
    },
    "database administrator": {
        "canonical_role": "Database Administrator",
        "domain": "Data & Architecture",
        "industry": "Information Technology Services",
        "job_family": "Database Administration",
        "career_level": "Mid-level",
        "skills": [
            ("Relational Database Administration (PostgreSQL / MySQL / Oracle)", "Software & Platforms", "Install, configure, patch, and manage high-availability enterprise database instances.", "Advanced", 4),
            ("SQL Query Tuning & Index Optimization", "Programming & Query Languages", "Analyze execution plans (EXPLAIN ANALYZE), index strategies, and eliminate table scans.", "Advanced", 4),
            ("Backup, Restore & Point-in-Time Recovery (PITR)", "Technical Methods", "Implement automated WAL archiving, pg_dump/RMAN backups, and disaster recovery drills.", "Advanced", 4),
            ("Database High Availability & Replication", "Software & Architecture", "Configure physical streaming replication, logical replication, failover clustering, and load balancing.", "Advanced", 4),
            ("Database Security & Access Control", "Security & Compliance", "Enforce role-based privilege grants, TLS connection encryption, row-level security, and audit logging.", "Advanced", 4),
            ("Capacity Planning & Storage Management", "Technical Methods", "Monitor tablespace growth, disk I/O IOPS, connection pools (PgBouncer), and autovacuum tuning.", "Competent", 3),
        ],
    },
    "financial quantitative analyst": {
        "canonical_role": "Financial Quantitative Analyst",
        "domain": "Quantitative Finance & Trading",
        "industry": "Investment Banking & Capital Markets",
        "job_family": "Quantitative Analytics",
        "career_level": "Senior",
        "skills": [
            ("Quantitative Asset Pricing & Derivative Valuation", "Technical Methods", "Implement Black-Scholes, binomial trees, and Monte Carlo option pricing models.", "Expert", 5),
            ("Python & Numerical Computing (NumPy, SciPy)", "Programming & Query Languages", "Develop high-throughput algorithmic backtesting engines and risk simulation algorithms.", "Advanced", 4),
            ("Stochastic Calculus & Time-Series Modeling", "Technical Methods", "Estimate GARCH volatility models, jump-diffusion processes, and cointegration statistical arbitrage.", "Advanced", 4),
            ("SQL & High-Frequency Market Data Ingestion", "Programming & Query Languages", "Query tick-level trade databases, limit order books, and corporate action feeds.", "Advanced", 4),
            ("Value at Risk (VaR) & Stress Testing", "Industry Knowledge", "Compute parametric, historical, and Cornish-Fisher VaR metrics alongside expected shortfall.", "Advanced", 4),
            ("Machine Learning for Financial Signals", "Technical Methods", "Train gradient boosted trees and regularized regressions on financial feature sets without data snooping.", "Competent", 3),
        ],
    },
    "compliance officer": {
        "canonical_role": "Compliance Officer",
        "domain": "Governance, Risk & Compliance",
        "industry": "Banking, Financial Services & Healthcare",
        "job_family": "Compliance",
        "career_level": "Mid-level",
        "skills": [
            ("Statutory & Regulatory Policy Governance", "Industry Knowledge", "Interpret, implement, and monitor compliance with FINRA, SEC, GDPR, or HIPAA regulatory mandates.", "Advanced", 4),
            ("Compliance Risk Assessment & Gap Analysis", "Technical Methods", "Conduct periodic risk reviews, audit controls, and identify regulatory non-compliance exposure.", "Advanced", 4),
            ("Policy Drafting & Standard Operating Procedures (SOP)", "Industry Knowledge", "Author enterprise compliance handbooks, ethical conduct standards, and employee guidelines.", "Advanced", 4),
            ("Internal Investigations & Incident Resolution", "Technical Methods", "Investigate whistleblower complaints, regulatory breaches, and coordinate remediation plans.", "Advanced", 4),
            ("Regulatory Filings & External Examination Management", "Industry Knowledge", "Prepare periodic disclosures, audit filings, and manage relationship with external regulators.", "Competent", 3),
            ("Compliance Training & Culture Program Delivery", "Industry Knowledge", "Design and deliver mandatory enterprise training on AML, anti-bribery, ethics, and fraud prevention.", "Competent", 3),
        ],
    },
    "wealth manager": {
        "canonical_role": "Wealth Manager",
        "domain": "Wealth & Private Banking",
        "industry": "Financial Services & Investment Advisory",
        "job_family": "Advisory & Private Wealth",
        "career_level": "Senior",
        "skills": [
            ("High-Net-Worth Portfolio Construction & Asset Allocation", "Technical Methods", "Construct strategic and tactical asset allocation portfolios tailored to client risk tolerances.", "Advanced", 4),
            ("Financial Planning & Retirement Structuring", "Industry Knowledge", "Formulate cash flow projections, estate transfer plans, and tax-efficient drawdown strategies.", "Advanced", 4),
            ("Investment Advisory & Capital Markets Advisory", "Industry Knowledge", "Recommend equities, fixed income, private equity, and hedge fund investment vehicles.", "Advanced", 4),
            ("Client Relationship Management & Trust Advisory", "Industry Knowledge", "Cultivate ultra-HNW relationships, family office governance, and discretionary investment mandates.", "Advanced", 4),
            ("Tax Minimization & Wealth Transfer Planning", "Industry Knowledge", "Advise on irrevocable trusts, gift tax strategies, capital gains sheltering, and succession structures.", "Competent", 3),
            ("Fiduciary Duty & Wealth Regulatory Compliance", "Industry Knowledge", "Maintain full adherence to SEC investment adviser rules, KYC/AML, and suitability mandates.", "Advanced", 4),
        ],
    },
    "aml analyst": {
        "canonical_role": "AML Analyst",
        "domain": "Risk & Financial Crime Compliance",
        "industry": "Banking & Financial Services",
        "job_family": "Financial Crime Prevention",
        "career_level": "Mid-level",
        "skills": [
            ("Transaction Monitoring & Alert Adjudication", "Technical Methods", "Review transaction monitoring alerts in Actimize/Mantas for suspicious velocity, structuring, or smurfing.", "Advanced", 4),
            ("Suspicious Activity Reporting (SAR / STR)", "Industry Knowledge", "Author detailed narrative Suspicious Activity Reports (SARs) complying with FinCEN/regulatory deadlines.", "Advanced", 4),
            ("Know Your Customer (KYC) & Customer Due Diligence (CDD)", "Industry Knowledge", "Verify beneficial ownership structures (UBO), politically exposed persons (PEP), and adverse media.", "Advanced", 4),
            ("Sanctions Screening (OFAC / EU / UN)", "Industry Knowledge", "Screen parties and wire messages against global sanctions lists and resolve true/false positive alerts.", "Advanced", 4),
            ("Financial Crime Investigation & Audit Trails", "Technical Methods", "Conduct comprehensive end-to-end case investigations linking shell companies and offshore money flows.", "Advanced", 4),
            ("Anti-Money Laundering Regulations (BSA / USA PATRIOT Act)", "Industry Knowledge", "Apply Bank Secrecy Act rules, currency transaction reporting (CTR), and anti-terrorist financing standards.", "Competent", 3),
        ],
    },
    "marketing analytics manager": {
        "canonical_role": "Marketing Analytics Manager",
        "domain": "Growth & Marketing Analytics",
        "industry": "E-Commerce & Digital Media",
        "job_family": "Marketing Analytics",
        "career_level": "Manager",
        "skills": [
            ("Marketing Mix Modeling (MMM) & Multi-Touch Attribution", "Technical Methods", "Quantify channel attribution, incremental lift, and marketing efficiency ratios (MER / ROAS).", "Advanced", 4),
            ("SQL & Customer Analytics", "Programming & Query Languages", "Query cohort retention tables, customer lifetime value (LTV), and churn probability datasets.", "Advanced", 4),
            ("Experimentation & Controlled Incrementality Testing", "Technical Methods", "Design geo-lift experiments, conversion lift studies, and holdout groups for marketing campaigns.", "Advanced", 4),
            ("BI Dashboarding & Data Visualization (Tableau / Looker)", "Tools & Applications", "Build real-time performance dashboards tracking customer acquisition cost (CAC) and conversion funnels.", "Advanced", 4),
            ("MarTech & Web Tracking Architecture (GA4, CDP, Segment)", "Software & Platforms", "Oversee client/server tag management, tracking pixels, privacy compliance, and attribution pipelines.", "Competent", 3),
            ("Cross-Functional Stakeholder Strategic Alignment", "Industry Knowledge", "Present performance reviews, budget allocations, and forecasting roadmaps to CMO and growth leads.", "Advanced", 4),
        ],
    },
    "product operations analyst": {
        "canonical_role": "Product Operations Analyst",
        "domain": "Product Operations & Strategy",
        "industry": "Technology & SaaS",
        "job_family": "Product Management",
        "career_level": "Mid-level",
        "skills": [
            ("Product Telemetry & Usage Analytics (Mixpanel / Amplitude)", "Tools & Applications", "Instrument product event funnels, user drop-offs, feature adoption rates, and retention curves.", "Advanced", 4),
            ("SQL & Behavioral Data Querying", "Programming & Query Languages", "Analyze user activity, cohort engagement, feature usage correlation, and session paths.", "Advanced", 4),
            ("Voice of Customer (VoC) & Feedback Synthesis", "Technical Methods", "Aggregate NPS surveys, CSAT tickets, user interview tags, and churn reasons into product prioritization themes.", "Competent", 3),
            ("Cross-Functional Launch & Release Readiness", "Industry Knowledge", "Coordinate GTM timelines, product release notes, operational runbooks, and enablement with support.", "Competent", 3),
            ("Product Process Optimization & Experimentation Tracking", "Technical Methods", "Track A/B test results, feature rollout rings, and bug triage escalation cycles with engineering.", "Competent", 3),
            ("Executive Product KPI Reporting", "Tools & Applications", "Compile weekly active user (WAU/MAU) scorecards, onboarding completion rates, and executive health reports.", "Competent", 3),
        ],
    },
    "revenue operations specialist": {
        "canonical_role": "Revenue Operations Specialist",
        "domain": "Sales Operations & RevOps",
        "industry": "Enterprise Software & B2B SaaS",
        "job_family": "Revenue Operations",
        "career_level": "Mid-level",
        "skills": [
            ("CRM Administration & Pipeline Architecture (Salesforce / HubSpot)", "Software & Platforms", "Configure opportunity stages, validation rules, custom objects, and lead-to-opportunity workflows.", "Advanced", 4),
            ("Sales Pipeline & Forecast Analytics", "Technical Methods", "Model sales velocity, win/loss conversion ratios, quota attainment, and commit forecasting.", "Advanced", 4),
            ("RevOps Tech Stack Integration (Salesloft, Gong, Chili Piper)", "Tools & Applications", "Maintain seamless bi-directional data flow between outreach tools, enrichment feeds, and CRM.", "Competent", 3),
            ("Territory Planning & Commission Modeling", "Industry Knowledge", "Design sales territories, account tiers, compensation payout tiers, and quota allocations.", "Competent", 3),
            ("SQL & Revenue Reporting", "Programming & Query Languages", "Analyze annual recurring revenue (ARR), net retention rate (NRR), and expansion velocity.", "Competent", 3),
            ("Data Hygiene & Lead Routing Optimization", "Technical Methods", "Implement lead deduplication algorithms, round-robin distribution, and enrich inbound firmographics.", "Competent", 3),
        ],
    },
    "clinical data coordinator": {
        "canonical_role": "Clinical Data Coordinator",
        "domain": "Clinical Research & Healthcare",
        "industry": "Pharmaceuticals & Biotechnology",
        "job_family": "Clinical Data Management",
        "career_level": "Mid-level",
        "skills": [
            ("Electronic Data Capture (EDC) Systems (Medidata Rave / Veeva)", "Software & Platforms", "Manage clinical trial subject books, eCRF workflows, and data entry validations in EDC.", "Advanced", 4),
            ("Clinical Data Cleaning & Discrepancy Management", "Technical Methods", "Issue, track, and resolve data queries with investigative trial sites regarding missing/inconsistent lab values.", "Advanced", 4),
            ("Good Clinical Practice (GCP) & Regulatory Compliance (FDA 21 CFR Part 11)", "Industry Knowledge", "Ensure trial data integrity, audit trails, investigator electronic signatures, and regulatory adherence.", "Advanced", 4),
            ("Medical Terminology & Coding (MedDRA / WHO-DD)", "Industry Knowledge", "Review adverse event terms and concomitant medications against standard medical dictionaries.", "Competent", 3),
            ("Data Management Plan (DMP) Execution", "Technical Methods", "Implement trial-specific data review plans, SAE reconciliations, and milestone lock schedules.", "Competent", 3),
            ("Audit Readiness & Trial Master File (eTMF) Support", "Industry Knowledge", "Maintain data management documentation and query logs ready for sponsor and regulatory audits.", "Competent", 3),
        ],
    },
    "healthcare informatics specialist": {
        "canonical_role": "Healthcare Informatics Specialist",
        "domain": "Health Informatics & Clinical IT",
        "industry": "Hospital & Health Care",
        "job_family": "Healthcare Technology",
        "career_level": "Mid-level",
        "skills": [
            ("Electronic Health Records (EHR / EMR) Optimization (Epic / Cerner)", "Software & Platforms", "Configure clinical workflows, order sets, documentation templates, and clinical decision support.", "Advanced", 4),
            ("Health Data Interoperability Standards (HL7 / FHIR)", "Software & Architecture", "Design and validate HL7 v2/v3 feeds and FHIR resource APIs for cross-system clinical exchange.", "Advanced", 4),
            ("Healthcare Terminology & Standards (ICD-10, CPT, SNOMED CT, LOINC)", "Industry Knowledge", "Map disparate clinical concepts and lab orders to standard ontologies and billing taxonomies.", "Advanced", 4),
            ("SQL & Clinical Outcomes Analytics", "Programming & Query Languages", "Query clinical data repositories to extract patient cohort outcomes, readmission rates, and quality metrics.", "Competent", 3),
            ("HIPAA Security & Patient Health Information (PHI) Governance", "Security & Compliance", "Enforce strict patient privacy protocols, access logs, and de-identification of research datasets.", "Advanced", 4),
            ("Clinical Workflow Analysis & Change Management", "Technical Methods", "Observe nurse/physician operational rhythms, eliminate documentation friction, and train healthcare staff.", "Competent", 3),
        ],
    },
    "growth marketing specialist": {
        "canonical_role": "Growth Marketing Specialist",
        "domain": "Digital Growth & Acquisition",
        "industry": "Technology & Consumer Internet",
        "job_family": "Digital Marketing",
        "career_level": "Mid-level",
        "skills": [
            ("Performance Paid Acquisition (Google Ads, Meta Ads, LinkedIn)", "Tools & Applications", "Manage high-budget ad campaigns, creative testing, bidding strategies, and audience targeting.", "Advanced", 4),
            ("Conversion Rate Optimization (CRO) & Landing Page A/B Testing", "Technical Methods", "Formulate hypotheses, design user landing variants in Webflow/Unbounce, and optimize funnel conversion.", "Advanced", 4),
            ("Marketing Analytics & Funnel Tracking (GA4, Mixpanel)", "Tools & Applications", "Analyze acquisition funnels, drop-off rates, attribution channels, and blended CAC.", "Advanced", 4),
            ("Lifecycle Email & Retention Automation (HubSpot, Customer.io)", "Tools & Applications", "Build automated behavioral drip sequences, lead nurturing flows, and win-back campaigns.", "Competent", 3),
            ("Search Engine Optimization (SEO) & Content Growth", "Technical Methods", "Identify keyword intent clusters, programmatic SEO opportunities, and on-page technical optimization.", "Competent", 3),
            ("Rapid Experimentation Framework & Growth Loops", "Technical Methods", "Execute weekly growth sprints testing creative, copy, and channel viral loops.", "Advanced", 4),
        ],
    },
    "content strategist": {
        "canonical_role": "Content Strategist",
        "domain": "Brand Strategy & Communications",
        "industry": "Media, Marketing & Corporate Communications",
        "job_family": "Content & Communications",
        "career_level": "Mid-level",
        "skills": [
            ("Editorial Strategy & Content Roadmap Planning", "Industry Knowledge", "Define brand voice, content pillars, thematic editorial calendars, and multi-channel publishing plans.", "Advanced", 4),
            ("Content Architecture & Taxonomy Modeling", "Technical Methods", "Structure website content hierarchies, topic clusters, metadata schemas, and content models.", "Advanced", 4),
            ("SEO Content Optimization & Keyword Research", "Tools & Applications", "Conduct keyword gap analysis, intent mapping, and optimize long-form thought leadership articles.", "Advanced", 4),
            ("Content Performance & Engagement Analytics", "Tools & Applications", "Track organic traffic, scroll depth, conversion attribution, and content decay in analytics platforms.", "Competent", 3),
            ("Copywriting & Technical Narrative Synthesis", "Industry Knowledge", "Author high-impact whitepapers, case studies, executive thought leadership, and storytelling narratives.", "Advanced", 4),
            ("Content Governance & Brand Voice Guidelines", "Industry Knowledge", "Establish review workflows, style guides, translation standards, and legal compliance reviews.", "Competent", 3),
        ],
    },
    "compensation & benefits analyst": {
        "canonical_role": "Compensation & Benefits Analyst",
        "domain": "Total Rewards & People Operations",
        "industry": "Human Resources & Corporate",
        "job_family": "Total Rewards",
        "career_level": "Mid-level",
        "skills": [
            ("Market Salary Benchmarking & Survey Participation (Radford / Mercer)", "Technical Methods", "Participate in global salary surveys, match roles to salary grades, and establish compa-ratio benchmarks.", "Advanced", 4),
            ("Salary Band Structuring & Pay Equity Analysis", "Technical Methods", "Model compensation grade ranges, geographic differentials, and perform gender/race pay equity audits.", "Advanced", 4),
            ("Benefits Program Design & Vendor Management", "Industry Knowledge", "Evaluate group health plans, 401(k)/retirement matching, wellness stipends, and negotiate broker renewals.", "Advanced", 4),
            ("Advanced Excel & Compensation Modeling", "Tools & Applications", "Build executive salary modeling sheets, merit matrix allocation calculators, and bonus pool models.", "Advanced", 4),
            ("Incentive Plan & Equity Compensation Administration", "Industry Knowledge", "Administer short-term incentive plans (STIP), sales commission plans, and stock option/RSU vesting.", "Competent", 3),
            ("FLSA & Regulatory Compensation Compliance", "Security & Compliance", "Ensure adherence to FLSA exempt/non-exempt classifications, minimum wage laws, and pay transparency rules.", "Advanced", 4),
        ],
    },
    "supply chain planner": {
        "canonical_role": "Supply Chain Planner",
        "domain": "Supply Chain & Operations",
        "industry": "Logistics & Manufacturing",
        "job_family": "Supply Chain Planning",
        "career_level": "Mid-level",
        "skills": [
            ("Demand Forecasting & Sales and Operations Planning (S&OP)", "Technical Methods", "Generate statistical baseline forecasts, consensus demand plans, and facilitate cross-functional S&OP cycles.", "Advanced", 4),
            ("Inventory Optimization & Safety Stock Modeling", "Technical Methods", "Model multi-echelon safety stock, economic order quantity (EOQ), reorder triggers, and SKU rationalization.", "Advanced", 4),
            ("Supply & Master Production Scheduling (MPS)", "Industry Knowledge", "Develop feasible production schedules, capacity utilization models, and rough-cut capacity plans.", "Advanced", 4),
            ("ERP Supply Chain Systems (SAP SCM / Oracle SCM / JDA)", "Software & Platforms", "Manage material requirements planning (MRP) runs, planned orders, and BOM explosion in ERP.", "Competent", 3),
            ("Supplier Lead-Time & Capacity Risk Management", "Industry Knowledge", "Assess supplier bottleneck risks, buffer stock policies, and OTIF delivery compliance.", "Competent", 3),
            ("Supply Chain Analytics & KPI Dashboards (OTIF, DSI, MAPE)", "Tools & Applications", "Track forecast accuracy (MAPE/WAPE), days of supply (DSI), inventory turns, and landed freight costs.", "Advanced", 4),
        ],
    },
}


# Merge universal templates into catalog
_ROLE_CATALOG_TEMPLATES.update(UNIVERSAL_ROLE_TEMPLATES)


def list_template_roles() -> list[dict[str, object]]:
    return [
        {
            "role_name": str(t["canonical_role"]),
            "domain": str(t["domain"]),
            "industry": str(t["industry"]),
            "job_family": str(t.get("job_family") or t["domain"]),
            "career_level": "Entry / Junior"
            if any(k in key for k in ("junior", "jr", "intern"))
            else ("Senior" if "senior" in key else "Mid-level"),
            "skills": [s[0] for s in t["skills"]],  # type: ignore[index]
        }
        for key, t in _ROLE_CATALOG_TEMPLATES.items()
    ]


_ROLE_ALIAS_MAP: dict[str, str] = {
    # SEO
    "seo specialist": "seo analyst",
    "seo executive": "seo analyst",
    "search engine optimization analyst": "seo analyst",
    "seo": "seo analyst",
    "search engine optimization": "seo analyst",
    # Animation
    "2d animation": "2d animator",
    "2d artist": "2d animator",
    "traditional animator": "2d animator",
    "flash animator": "2d animator",
    "3d animation": "3d animator",
    "3d character animator": "3d animator",
    "cgi animator": "3d animator",
    "character animator": "3d animator",
    # Full Stack & Web
    "full stack": "full stack developer",
    "fullstack": "full stack developer",
    "full stack engineer": "full stack developer",
    "fullstack developer": "full stack developer",
    "fullstack engineer": "full stack developer",
    "full-stack developer": "full stack developer",
    ".net": ".net developer",
    ".net developer": ".net developer",
    "dotnet": ".net developer",
    "dotnet developer": ".net developer",
    "dot net developer": ".net developer",
    "c# developer": ".net developer",
    "c# .net developer": ".net developer",
    "python full stack": "python full stack developer",
    "python fullstack": "python full stack developer",
    "python full stack engineer": "python full stack developer",
    "django react developer": "python full stack developer",
    "fastapi react developer": "python full stack developer",
    "java full stack": "java full stack developer",
    "java fullstack": "java full stack developer",
    "java full stack engineer": "java full stack developer",
    "spring boot react developer": "java full stack developer",
    "spring boot angular developer": "java full stack developer",
    "laravel full stack": "laravel full stack developer",
    "laravel fullstack": "laravel full stack developer",
    "laravel developer": "laravel full stack developer",
    "php laravel developer": "laravel full stack developer",
    "mern": "mern stack developer",
    "mern stack": "mern stack developer",
    "mern full stack": "mern stack developer",
    "mern developer": "mern stack developer",
    # AI & ML
    "ai engineer": "ai engineer",
    "artificial intelligence engineer": "ai engineer",
    "genai engineer": "ai engineer",
    "generative ai engineer": "ai engineer",
    "llm engineer": "ai engineer",
    "machine learning engineer": "machine learning engineer",
    "ml engineer": "machine learning engineer",
    "mlops engineer": "machine learning engineer",
    # Healthcare & Medical Coding
    "medical coding": "medical coder",
    "cpc coder": "medical coder",
    "certified medical coder": "medical coder",
    "clinical coder": "medical coder",
    "inpatient coder": "medical coder",
    "outpatient coder": "medical coder",
    # Engineering & Quality
    "production engineering": "production engineer",
    "manufacturing engineer": "production engineer",
    "industrial engineer": "production engineer",
    "plant engineer": "production engineer",
    "quality analyst": "quality analyst",
    "qa engineer": "quality analyst",
    "qa analyst": "quality analyst",
    "software test engineer": "quality analyst",
    "manual and automation tester": "quality analyst",
    "test engineer": "quality analyst",
    # Design & Video
    "ui/ux": "ui/ux designer",
    "ui ux designer": "ui/ux designer",
    "ui designer": "ui/ux designer",
    "ux designer": "ui/ux designer",
    "product designer": "ui/ux designer",
    "interaction designer": "ui/ux designer",
    "freelance video editor": "freelance video editor",
    "video editor freelance": "freelance video editor",
    "freelance editor": "freelance video editor",
    "video editor": "video editor",
    "video editing": "video editor",
    "film editor": "video editor",
    "youtube video editor": "video editor",
    # Systems & Data
    "windows admin": "windows administrator",
    "windows server administrator": "windows administrator",
    "windows system administrator": "windows administrator",
    "linux admin": "linux administrator",
    "linux system administrator": "linux administrator",
    "java software engineer": "java developer",
    "java backend developer": "java developer",
    "business data analyst": "data analyst",
    "data analytics": "data analyst",
    "cnc operator": "cnc machine operator",
    "cnc machinist": "cnc machine operator",
    "cnc setter": "cnc machine operator",
    "wheel alignment": "wheel alignment technician",
    "wheel alaignment": "wheel alignment technician",
    "wheel alignment specialist": "wheel alignment technician",
    "tyre alignment technician": "wheel alignment technician",
    "tire alignment technician": "wheel alignment technician",
    "managing dir": "managing director",
    "managing dir.": "managing director",
    "md": "managing director",
    "executive director": "managing director",
    "hvac engineer": "hvac technician",
    "supply chain planner": "supply chain planner",
    "supply chain specialist": "supply chain coordinator",
    "logistics coordinator": "supply chain coordinator",
    "talent acquisition specialist": "hr recruiter",
    "recruiter": "hr recruiter",
    "site civil engineer": "civil site engineer",
    "site engineer": "civil site engineer",
    # Professional Canonical Role Abbreviations & Aliases
    "cfo": "chief financial officer",
    "c.f.o.": "chief financial officer",
    "cf0": "chief financial officer",
    "chief financial officer": "chief financial officer",
    "chief finance officer": "chief financial officer",
    "chief finacial officer": "chief financial officer",
    "ceo": "chief executive officer",
    "c.e.o.": "chief executive officer",
    "chief executive officer": "chief executive officer",
    "cto": "chief technology officer",
    "c.t.o.": "chief technology officer",
    "chief technology officer": "chief technology officer",
    "coo": "chief operating officer",
    "c.o.o.": "chief operating officer",
    "chief operating officer": "chief operating officer",
    "hrbp": "human resources business partner",
    "sde": "software development engineer",
    "software dev engineer": "software development engineer",
    "internal auditor": "internal auditor",
    "external auditor": "external auditor",
    "financial auditor": "financial auditor",
    "it auditor": "it auditor",
    "it audtor": "it auditor",
    "project manager": "project manager",
    "proj manager": "project manager",
    "program manager": "program manager",
    "prog manager": "program manager",
    "chro": "chief human resources officer",
    "c.h.r.o.": "chief human resources officer",
    "chief human resources officer": "chief human resources officer",
    "can-hr-chro": "chief human resources officer",
    "ca": "chartered accountant",
    "c.a.": "chartered accountant",
    "chartered accountant": "chartered accountant",
    "can-fin-ca": "chartered accountant",
    "electrical engineer": "electrical engineer",
    "can-eng-ee": "electrical engineer",
    "can-eng-electrical": "electrical engineer",
    "ee": "electrical engineer",
    "can-eng-dotnet": ".net developer",
    ".net developer": ".net developer",
    "dotnet developer": ".net developer",
    "dot net developer": ".net developer",
    "c# developer": ".net developer",
    "c# .net developer": ".net developer",
    # Software Engineering & Developers
    "software engineer": "software development engineer",
    "software developer": "software development engineer",
    "swe": "software development engineer",
    "sde 1": "software development engineer",
    "sde 2": "software development engineer",
    "sde-1": "software development engineer",
    "sde-2": "software development engineer",
    "sde i": "software development engineer",
    "sde ii": "software development engineer",
    "sde iii": "software development engineer",
    "backend developer": "backend developer",
    "backend engineer": "backend developer",
    "python backend developer": "backend developer",
    "java backend developer": "backend developer",
    "frontend developer": "frontend developer",
    "frontend engineer": "frontend developer",
    "ui developer": "frontend developer",
    "web frontend developer": "frontend developer",
    # Executive & Operations
    "cmo": "chief marketing officer",
    "c.m.o.": "chief marketing officer",
    "cio": "chief information officer",
    "c.i.o.": "chief information officer",
    "ciso": "chief information security officer",
    "c.i.s.o.": "chief information security officer",
    "sre": "site reliability engineer",
    "site reliability engineer": "site reliability engineer",
    "site reliability devops engineer": "site reliability engineer",
    "bi analyst": "business intelligence analyst",
    "business intelligence analyst": "business intelligence analyst",
    "financial data analyst": "financial data analyst",
}


def _resolve_template_for_role(role_query: str, *, exact_only: bool = False) -> tuple[dict[str, object] | None, str | None]:
    from app.services.role_normalizer import title_key, variant_key

    norm = role_query.strip().lower()
    if norm in _ROLE_CATALOG_TEMPLATES:
        return _ROLE_CATALOG_TEMPLATES[norm], norm
    aliased = _ROLE_ALIAS_MAP.get(norm)
    if aliased and aliased in _ROLE_CATALOG_TEMPLATES:
        return _ROLE_CATALOG_TEMPLATES[aliased], aliased

    tk = title_key(role_query)
    if tk and tk in _ROLE_CATALOG_TEMPLATES:
        return _ROLE_CATALOG_TEMPLATES[tk], tk
    tk_alias = _ROLE_ALIAS_MAP.get(tk) if tk else None
    if tk_alias and tk_alias in _ROLE_CATALOG_TEMPLATES:
        return _ROLE_CATALOG_TEMPLATES[tk_alias], tk_alias

    vk = variant_key(role_query)
    if vk and vk in _ROLE_CATALOG_TEMPLATES:
        return _ROLE_CATALOG_TEMPLATES[vk], vk
    vk_alias = _ROLE_ALIAS_MAP.get(vk) if vk else None
    if vk_alias and vk_alias in _ROLE_CATALOG_TEMPLATES:
        return _ROLE_CATALOG_TEMPLATES[vk_alias], vk_alias

    # Grade-specific or seniority-prefixed exact family resolution (no arbitrary substring guesses)
    if re.fullmatch(r"software development engineer (?:i|ii|iii)", norm):
        return _resolve_template_for_role("software development engineer", exact_only=True)
    base = re.sub(r"^(?:junior|jr\.?|senior|sr\.?|lead|principal|staff|entry[ -]level|fresher)\s+", "", norm)
    if base != norm:
        return _resolve_template_for_role(base, exact_only=True)
    return None, None


class StubLLMProvider(LLMProvider):
    """Deterministic offline LLM fallback provider with domain-specific role skills."""

    def generate_role_framework(
        self, payload: RoleGenerationInput
    ) -> RoleGenerationOutput:
        template, _ = _resolve_template_for_role(payload.job_role, exact_only=True)

        if template is None:
            # Check universal role catalog from universal career engine
            from app.services.universal_career_engine import UNIVERSAL_ROLE_CATALOG
            norm_q = payload.job_role.strip().lower()
            u_role = None
            for r in UNIVERSAL_ROLE_CATALOG:
                if r["canonical_name"].lower() == norm_q or norm_q in [a.lower() for a in r.get("aliases", [])]:
                    u_role = r
                    break
            if u_role is not None:
                prof_names = {1: "Foundational", 2: "Developing", 3: "Proficient", 4: "Advanced", 5: "Expert"}
                template = {
                    "canonical_role": u_role["canonical_name"],
                    "domain": u_role["domain"],
                    "industry": u_role["industry"],
                    "skills": [
                        (
                            s["name"],
                            s.get("category", "Core professional knowledge"),
                            s.get("definition", ""),
                            prof_names.get(s.get("proficiency_level", 3), "Proficient"),
                            s.get("proficiency_level", 3),
                        )
                        for s in u_role.get("skills", [])
                    ],
                }

        if template is not None:
            canon = str(template["canonical_role"])
            sen = str(payload.seniority or "").strip()
            skip_sen_prefix = (
                not sen
                or sen.lower() in ("entry / fresher", "mid-level", "fresher", "executive")
                or canon.lower().startswith(sen.lower())
                or any(canon.lower().startswith(p) for p in ("chief", "head of", "director", "vp", "vice president", "managing director", "partner"))
            )
            if not skip_sen_prefix:
                canonical_role = f"{sen} {canon}"
            else:
                canonical_role = canon
            domain = payload.domain or str(template["domain"])
            industry = payload.industry or str(template["industry"])
            raw_skills = template["skills"]
            proposals = [
                GeneratedSkillProposal(
                    skill_name=s[0],
                    skill_category=s[1],
                    definition=s[2],
                    required_level=s[3],
                    required_proficiency=int(s[4]),
                )
                for s in raw_skills  # type: ignore[attr-defined]
            ]
        else:
            from fastapi import HTTPException
            raise GenerationError(
                "missing_template",
                f"No approved role template found for '{payload.job_role}'. The offline provider cannot generate evidence-supported competencies for unlisted roles. Add an approved role framework or submit this role for manual HR/Admin taxonomy review.",
            )

        assumptions = [
            f"Role '{canonical_role}' was retrieved from the curated occupational catalog; skills require HR/Admin review before publication.",
            "Applied the documented 5-level proficiency scale (1 Awareness to 5 Expert).",
        ]
        if not payload.domain:
            assumptions.append(f"Inferred domain '{domain}' because no domain was supplied.")
        if not payload.industry:
            assumptions.append(f"Defaulted industry context to '{industry}' because no industry was supplied.")

        return RoleGenerationOutput(
            canonical_role=canonical_role,
            domain=domain,
            industry=industry,
            provider_name="curated_catalog",
            model_name="curated-catalog-v1",
            assumptions=assumptions,
            skills=proposals,
            provenance={
                "provider": "curated_catalog",
                "provider_name": "curated_catalog",
                "model": "catalog_template",
                "model_name": "curated-catalog-v1",
                "generation_timestamp": datetime.now(timezone.utc).isoformat(),
                "inference_status": "curated_catalog",
                "fallback_used": False,
            },
        )

    def generate_study_recommendations(
        self, employee_name: str, target_role: str, gaps: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        recommendations = []
        for g in gaps:
            s_name = g.get("skill_name", "Skill")
            req_lvl = g.get("required_level", 3)
            cur_lvl = g.get("actual_level") or 0
            gap = g.get("gap_levels") or req_lvl
            est_hours = round(max(gap * 12.0, 4.0), 1)

            recommendations.append({
                "skill_name": s_name,
                "current_level": cur_lvl,
                "target_level": req_lvl,
                "gap": gap,
                "recommended_focus": f"Master core competencies and industry standards for {s_name} to achieve Level {req_lvl}.",
                "recommended_resource": f"Official Curriculum: {s_name} Mastery Path",
                "estimated_hours": est_hours,
                "suggested_task_type": "practice" if gap >= 2 else "reading",
                "action_items": [
                    f"Review official documentation and foundational concepts for {s_name}.",
                    f"Complete 2-3 hands-on practical scenarios covering Level {req_lvl} requirements.",
                    f"Participate in technical peer review or manager demonstration for {s_name}.",
                ],
            })
        return recommendations


DeterministicCatalogProvider = StubLLMProvider


def _clean_and_parse_json(content: str) -> dict[str, Any]:
    text = content.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
        text = text.strip()
    try:
        return json.loads(text)
    except Exception:
        pass

    start = text.find("{")
    start_bracket = text.find("[")
    if start_bracket != -1 and (start == -1 or start_bracket < start):
        end_bracket = text.rfind("]")
        if end_bracket != -1 and end_bracket > start_bracket:
            try:
                return json.loads(text[start_bracket : end_bracket + 1])
            except Exception:
                pass

    if start != -1:
        end = text.rfind("}")
        if end != -1 and end > start:
            try:
                return json.loads(text[start : end + 1])
            except Exception:
                pass

        # Truncated JSON recovery: if output was cut off, attempt to close open arrays/objects
        sub = text[start:]
        last_brace = sub.rfind("}")
        if last_brace != -1:
            candidate = sub[: last_brace + 1]
            for suffix in ("]}", "}", "\"]}"):
                try:
                    return json.loads(candidate + suffix)
                except Exception:
                    continue

    # Attempt to clean trailing commas which often cause JSONDecodeError
    cleaned = re.sub(r",\s*([\]}])", r"\1", text)
    try:
        return json.loads(cleaned)
    except Exception:
        pass

    raise json.JSONDecodeError("Failed to parse JSON response from LLM", text, 0)


def _parse_proficiency(val: Any) -> int:
    if isinstance(val, (int, float)):
        return max(1, min(5, int(val)))
    if isinstance(val, str):
        val_str = val.strip().lower()
        mapping = {
            "awareness": 1,
            "beginner": 1,
            "novice": 1,
            "foundational": 2,
            "developing": 2,
            "competent": 3,
            "intermediate": 3,
            "skilled": 3,
            "proficient": 3,
            "advanced": 4,
            "senior": 4,
            "expert": 5,
            "lead": 5,
            "master": 5,
        }
        if val_str in mapping:
            return mapping[val_str]
        try:
            return max(1, min(5, int(val_str)))
        except ValueError:
            return 3
    return 3


class OpenAICompatibleLLMProvider(LLMProvider):
    """Configurable OpenAI-compatible provider enforcing structured JSON, retries, and graceful fallback."""

    def __init__(
        self,
        *,
        api_key: str,
        base_url: str,
        model: str,
        timeout: float = 30.0,
        max_retries: int = 3,
        max_tokens: int | None = None,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout
        self.max_retries = max_retries
        self.max_tokens = max_tokens
        self._fallback_provider = StubLLMProvider()
        self._allow_study_rules_fallback = True

    @property
    def is_local(self) -> bool:
        return urlsplit(self.base_url).hostname in ("localhost", "127.0.0.1", "::1")

    def _post_chat(self, url: str, headers: dict[str, str], payload: dict[str, Any]) -> httpx.Response:
        if self.is_local and urlsplit(url).scheme == "http":
            # Plain loopback HTTP needs neither proxy routing nor TLS key logging.
            # HTTPX still requires a verification-enabled context for its transport.
            return httpx.post(
                url, headers=headers, json=payload, timeout=self.timeout,
                trust_env=False, verify=ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT),
            )
        return httpx.post(url, headers=headers, json=payload, timeout=self.timeout)

    def _call_chat_completions(self, system_prompt: str, user_prompt: str) -> dict[str, Any]:
        url = f"{self.base_url}/chat/completions"
        headers = {
            "HTTP-Referer": "https://roleskillframework.local",
            "X-Title": "Role Skill Framework",
        }
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        payload: dict[str, Any] = {
            "model": self.model,
            "temperature": 0.2,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        # Constrain syntax on local and cloud providers; Pydantic checks the content.
        payload["response_format"] = {"type": "json_object"}

        if self.max_tokens is not None and self.max_tokens > 0:
            payload["max_tokens"] = self.max_tokens
        if getattr(self, "provider_name", "") in ("local_gguf", "llama_cpp", "auto"):
            payload["timeout_ms"] = round(self.timeout * 1000)
            payload["temperature"] = 0
        active_schema = getattr(self, "_active_json_schema", None)
        if active_schema and getattr(self, "provider_name", "") in ("local_gguf", "llama_cpp", "auto", "ollama"):
            payload["response_format"] = {
                "type": "json_schema",
                "json_schema": {"name": "role_framework", "schema": active_schema},
            }

        last_exc: Exception | None = None
        for attempt in range(self.max_retries):
            try:
                resp = self._post_chat(url, headers, payload)
                if (attempt + 1 < self.max_retries and resp.status_code in (402, 404)
                        and urlsplit(self.base_url).hostname == "openrouter.ai" and payload["model"] != "openrouter/free"):
                    logger.info("OpenRouter returned %s for %s; retrying with openrouter/free", resp.status_code, payload.get("model"))
                    payload["model"] = "openrouter/free"
                    continue
                resp.raise_for_status()
                data = resp.json()
                usage = data.get("usage") or {}
                reported_cost = usage.get("cost")
                _chat_response.set({
                    "model": data.get("model") or payload["model"],
                    "reported_cost": reported_cost if type(reported_cost) in (int, float) and 0 <= reported_cost < float("inf") else None,
                })
                if isinstance(usage.get("prompt_tokens"), int) and isinstance(usage.get("completion_tokens"), int):
                    input_tokens = usage["prompt_tokens"]
                    output_tokens = usage["completion_tokens"]
                    _record_usage(getattr(self, "provider_name", "openai-compatible"), data.get("model") or payload["model"], {
                        "input_tokens": input_tokens,
                        "output_tokens": output_tokens,
                        "total_tokens": usage.get("total_tokens") or input_tokens + output_tokens,
                    })
                msg = data["choices"][0]["message"]
                content = msg.get("content") or ""
                return _clean_and_parse_json(content)
            except Exception as e:
                last_exc = e
                if isinstance(e, httpx.HTTPStatusError) and e.response.status_code in (401, 403):
                    break
                if attempt + 1 < self.max_retries:
                    time.sleep(0.4 * (2 ** attempt))

        raise last_exc or RuntimeError("LLM request failed after retries")

    def test_auth_and_minimal_response(self) -> dict[str, Any]:
        """Test actual provider authentication and a minimal model response."""
        url = f"{self.base_url}/chat/completions"
        headers = {
            "HTTP-Referer": "https://roleskillframework.local",
            "X-Title": "Role Skill Framework",
        }
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": "Reply with OK only."}],
            "max_tokens": 16,
            "reasoning": {"enabled": False},
        }
        resp = self._post_chat(url, headers, payload)
        resp.raise_for_status()
        data = resp.json()
        return {
            "status": "authenticated",
            "status_code": resp.status_code,
            "model": data.get("model", self.model),
            "provider": data.get("provider", "openai-compatible"),
            "response_sample": data["choices"][0]["message"]["content"] if data.get("choices") else "",
        }

    def test_service_availability(self) -> dict[str, Any]:
        """Test service reachability and minimal inference."""
        t0 = time.perf_counter()
        try:
            auth_res = self.test_auth_and_minimal_response()
            latency_ms = round((time.perf_counter() - t0) * 1000, 2)
            return {
                "reachable": True,
                "inference_verified": bool((auth_res.get("response_sample") or "").strip()),
                "latency_ms": latency_ms,
                "provider": getattr(self, "provider_name", "openai-compatible"),
                "model": auth_res.get("model", self.model),
                "error": None,
            }
        except Exception as exc:
            latency_ms = round((time.perf_counter() - t0) * 1000, 2)
            return {
                "reachable": isinstance(exc, httpx.HTTPStatusError),
                "inference_verified": False,
                "latency_ms": latency_ms,
                "provider": getattr(self, "provider_name", "openai-compatible"),
                "model": self.model,
                "error": type(exc).__name__,
            }

    def generate_role_framework(
        self, payload: RoleGenerationInput
    ) -> RoleGenerationOutput:
        plausible, _plausible_reason = is_plausible_role_title(payload.job_role)
        if not plausible:
            return RoleGenerationOutput(
                canonical_role=payload.job_role,
                domain=payload.domain or "Unknown",
                industry=payload.industry or "Unknown",
                provider_name=getattr(self, "provider_name", "openai-compatible"),
                model_name=getattr(self, "model", "default"),
                assumptions=[],
                skills=[],
            )
        system_prompt = (
            "You are the Role Skill Framework Generation Engine. "
            "Generate a structured, comprehensive Role Skill Framework in JSON ONLY with keys: "
            "canonical_role (string), domain (string), industry (string), "
            "assumptions (list of strings), skills (comprehensive list of role-specific competency objects with skill_name, "
            "skill_category, definition, required_level in [Awareness, Foundational, "
            "Competent, Advanced, Expert], required_proficiency integer 1..5). "
            "Each skill_category must strictly follow the structured taxonomy: 'Programming & Query Languages', "
            "'Frameworks & Technologies', 'Software & Platforms', 'Tools & Applications', 'Technical Methods', or 'Industry Knowledge'. "
            "Follow vertical proficiency mapping from L1 (Junior) to senior levels: L1 (Awareness / guided execution) for Junior/Fresher entry, "
            "L2 (Foundational / routine SOPs) for Junior, L3 (Competent / autonomous delivery) for Mid-Level, "
            "L4 (Advanced / mentoring & edge cases) for Senior, and L5 (Expert / strategic standards) for Lead/Principal/Executive. "
            "Use evidence_skills when supplied. When allow_unverified_proposals is true, you may propose plausible role-specific competencies as unverified draft suggestions. Otherwise return no skills without evidence. "
            "Generate comprehensive competencies based on actual responsibilities, domain requirements, and appropriate proficiency levels rather than artificially restricting skill count. "
            "Keep skills specific to the requested job title and supplied context. If the title does not describe an identifiable occupation, return an empty skills list. "
            "Do not automatically add generic Listening, Speaking, Reading, Writing or aptitude. "
            "Differentiate guided foundational work from independent, complex, decision-making and leadership work according to seniority. "
            "Label unsupported inferences as proposals needing human review, never as verified source evidence. "
            "Never invent companies, job postings, counts, percentages, trend ratios, confidence scores, or approvals."
        )
        if self.is_local:
            system_prompt = (
                "Classify the input job_role by meaning. A new or uncommon job title is valid when it describes recognisable work. "
                "The title can be valid without a catalog match or evidence. Reject gibberish, non-job concepts, and meaningless titles. "
                'Return one JSON object: {"is_valid_occupation":true,"canonical_role":"...","domain":"...","industry":"...","skills":[{"skill_name":"...","skill_category":"...","definition":"...","required_proficiency":3}]}. '
                "Cover the occupation's responsibilities with distinct, domain-relevant competencies. Avoid generic soft skills. "
                "Generate between 5 and 7 distinct core competencies in the skills list. "
                "Keep each definition concise. "
                "required_proficiency must be an integer 1..5 (1 Awareness, 2 Foundational, 3 Competent, 4 Advanced, 5 Expert) matching seniority. "
                "Use evidence_skills when present. References supply terminology only. Without evidence, propose skills only if allow_unverified_proposals=true. "
                "All proposals need human review. Never assert sources, citations, counts, percentages, or approvals. "
                "For a valid role use is_valid_occupation=true and keep the requested title. "
                "For an invalid role use is_valid_occupation=false and skills:[]."
            )
        if self.is_local:
            role_title = payload.job_role
            inferred_seniority = payload.experience_level or "Mid-Level"
            if role_title.strip().casefold() == "cfro":
                role_title = "Chief Financial and Risk Officer"
                inferred_seniority = "Executive"
            user_data = {
                "job_role": role_title,
                "domain": payload.domain or "General Operations",
                "industry": payload.industry or "Cross-Industry",
                "geography": payload.geography,
                "experience_level": payload.experience_level,
                "seniority": payload.seniority or inferred_seniority,
                "tech_stacks": payload.tech_stacks,
                "evidence_skills": payload.evidence_skills,
                "reference_frameworks": payload.reference_frameworks,
                "allow_unverified_proposals": payload.allow_unverified_proposals,
            }
            if payload.tech_stacks:
                user_data["tech_stacks"] = list(payload.tech_stacks)
            user_prompt = json.dumps(user_data)
        else:
            user_prompt = json.dumps(
                {
                    "job_role": payload.job_role,
                    "domain": payload.domain,
                    "industry": payload.industry,
                    "geography": payload.geography,
                    "experience_level": payload.experience_level,
                    "seniority": payload.seniority,
                    "tech_stacks": payload.tech_stacks,
                    "evidence_skills": payload.evidence_skills,
                    "reference_frameworks": payload.reference_frameworks,
                    "allow_unverified_proposals": payload.allow_unverified_proposals,
                }
            )

        unverified_local_draft = self.is_local and payload.allow_unverified_proposals and not payload.evidence_skills
        try:
            if getattr(self, "provider_name", "") in ("local_gguf", "llama_cpp", "auto", "ollama"):
                self._active_json_schema = {
                    "type": "object",
                    "properties": {
                        "is_valid_occupation": {"type": "boolean"},
                        "canonical_role": {"type": "string"},
                        "domain": {"type": "string"},
                        "industry": {"type": "string"},
                        "skills": {
                            "type": "array",
                            **({"maxItems": 7} if unverified_local_draft else {}),
                            "items": {
                                "type": "object",
                                "properties": {
                                    "skill_name": {"type": "string"},
                                    "skill_category": {"type": "string"},
                                    "definition": {"type": "string"},
                                    "required_proficiency": {"type": "integer", "minimum": 1, "maximum": 5},
                                },
                                "required": ["skill_name", "definition", "required_proficiency"],
                            },
                        },
                    },
                    "required": ["is_valid_occupation", "canonical_role", "domain", "industry", "skills"],
                }
            started = time.perf_counter()
            usage_context = _chat_usage.set(None)
            response_context = _chat_response.set(None)
            try:
                raw_parsed = self._call_chat_completions(system_prompt, user_prompt)
                token_usage = _chat_usage.get()
                response_metadata = _chat_response.get() or {}
            finally:
                _chat_usage.reset(usage_context)
                _chat_response.reset(response_context)
                self._active_json_schema = None
            if isinstance(raw_parsed, list) and len(raw_parsed) == 1 and isinstance(raw_parsed[0], dict):
                raw_parsed = raw_parsed[0]
            if isinstance(raw_parsed, list) and all(isinstance(item, dict) for item in raw_parsed):
                raw_parsed = {"skills": raw_parsed}

            if isinstance(raw_parsed, dict):
                if self.is_local:
                    for field in ("canonical_role", "domain", "industry"):
                        if raw_parsed.get(field) is None:
                            raw_parsed.pop(field, None)
                skills_list = (
                    raw_parsed.get("skills")
                    or raw_parsed.get("competencies")
                    or raw_parsed.get("framework")
                    or raw_parsed.get("data")
                    or []
                )
                norm_skills = []
                for s in skills_list:
                    if isinstance(s, dict):
                        norm_skills.append({
                            "skill_name": str(s.get("skill_name") or s.get("name") or s.get("title") or "").strip(),
                            "skill_category": str(s.get("skill_category") or s.get("category") or "Technical Methods").strip(),
                            "definition": str(s.get("definition") or s.get("description") or "Core occupational competency for this role.").strip(),
                            "required_proficiency": _parse_proficiency(s.get("required_proficiency") or s.get("proficiency") or s.get("level") or 3),
                            "required_level": str(s.get("required_level") or "Competent").strip(),
                        })
                raw_parsed["skills"] = [s for s in norm_skills if len(s["skill_name"]) >= 2]

            framework_model = LLMRoleFrameworkSchema.model_validate(raw_parsed)
            if not framework_model.is_valid_occupation:
                return RoleGenerationOutput(
                    canonical_role=payload.job_role.strip(),
                    domain=payload.domain or framework_model.domain or "Unknown",
                    industry=payload.industry or framework_model.industry or "Unknown",
                    provider_name=getattr(self, "provider_name", "openai-compatible"),
                    model_name=self.model,
                    assumptions=[],
                    skills=[],
                    occupation_rejected=True,
                )

            if unverified_local_draft:
                from app.services.validator import normalize_skill_name
                distinct_skills = {}
                for skill in framework_model.skills:
                    distinct_skills.setdefault(normalize_skill_name(skill.skill_name).casefold(), skill)
                framework_model.skills = list(distinct_skills.values())[:7]

            if self.is_local and 0 < len(framework_model.skills) < 5:
                raise ValueError("Local draft requires at least five distinct competencies")

            if self.is_local and payload.evidence_skills and framework_model.skills:
                from app.services.validator import normalize_skill_name
                existing_norms = {normalize_skill_name(s.skill_name).casefold() for s in framework_model.skills}
                for ev_name in payload.evidence_skills:
                    ev_norm = normalize_skill_name(ev_name).casefold()
                    if ev_norm not in existing_norms:
                        framework_model.skills.append(LLMSkillItemSchema(
                            skill_name=ev_name,
                            skill_category="Tools" if any(w in ev_name.lower() for w in ("excel", "power", "bi", "tableau", "software", "tool")) else "Technical Methods",
                            definition=f"Core occupational competency in {ev_name} for {payload.job_role} analysis.",
                            required_proficiency=3,
                            required_level="Competent",
                        ))
                        existing_norms.add(ev_norm)
            for item in framework_model.skills:
                if re.search(r"https?://|www\.|\bAPR-|\b\d+(?:\.\d+)?\s*%|\b\d+\s+(?:job postings?|companies|sources)", item.skill_name + " " + item.definition, re.I):
                    raise ValueError("Unsupported model-generated evidence claim")
            norm_resps = []
            for r in getattr(framework_model, "responsibilities", []):
                if isinstance(r, str) and r.strip():
                    norm_resps.append({"task_statement": r.strip(), "function_name": framework_model.domain or "General"})
                elif isinstance(r, dict):
                    norm_resps.append({
                        "task_statement": str(r.get("task_statement") or r.get("description") or "").strip(),
                        "function_name": str(r.get("function_name") or framework_model.domain or "General").strip(),
                    })
            proposals = [
                GeneratedSkillProposal(
                    skill_name=s.skill_name.strip(),
                    skill_category=s.skill_category.strip() or "Technical Methods",
                    definition=s.definition.strip(),
                    required_level=s.required_level.strip(),
                    required_proficiency=s.required_proficiency,
                    skill_type=getattr(s, "skill_type", "Role-Specific") or "Role-Specific",
                    requirement_type=getattr(s, "requirement_type", "Mandatory") or "Mandatory",
                    assessment_criteria=tuple(getattr(s, "assessment_criteria", ())),
                    learning_recommendations=tuple(getattr(s, "learning_recommendations", ())),
                )
                for s in framework_model.skills
                if s.skill_name.strip()
            ]
            return RoleGenerationOutput(
                canonical_role=framework_model.canonical_role.strip() or payload.job_role.strip(),
                domain=payload.domain or framework_model.domain.strip() or "General Operations",
                industry=payload.industry or framework_model.industry.strip() or "Cross-Industry",
                provider_name=getattr(self, "provider_name", "openai-compatible"),
                model_name=response_metadata.get("model") or self.model,
                assumptions=["AI-assisted competency proposals require HR/Admin review; no external evidence claims were accepted from the model."],
                skills=proposals,
                provenance={
                    "provider": getattr(self, "provider_name", "openai-compatible"),
                    "model": response_metadata.get("model") or self.model,
                    "token_usage": token_usage or {},
                    "reported_cost": response_metadata.get("reported_cost"),
                    "estimated_cost_usd": _framework_cost(
                        getattr(self, "provider_name", "openai-compatible"),
                        response_metadata.get("model") or self.model,
                        token_usage or {},
                        response_metadata.get("reported_cost"),
                    ),
                    "latency_ms": round((time.perf_counter() - started) * 1000, 2),
                },
                role_description=getattr(framework_model, "role_description", "").strip(),
                responsibilities=tuple(norm_resps),
                aliases=tuple(getattr(framework_model, "aliases", ())),
            )
        except Exception as exc:
            logger.warning("OpenAI-compatible generation failed (%s)", type(exc).__name__)
            from fastapi import HTTPException
            if isinstance(exc, HTTPException):
                raise
            if isinstance(exc, httpx.HTTPStatusError):
                sc = exc.response.status_code
                code, detail = {
                    404: ("model_unavailable", f"Model unavailable: configured model '{self.model}' is not accessible. Retry or submit this role for manual HR/Admin review."),
                    402: ("ai_payment_required", "AI provider payment required: upstream account has insufficient credits. Submit a framework for manual HR/Admin review."),
                    429: ("ai_rate_limited", "AI provider rate limit reached. Retry later or submit a framework for manual HR/Admin review."),
                    401: ("ai_authentication_failed", "AI provider authentication failed. Check configured credentials."),
                    403: ("ai_authentication_failed", "AI provider authentication failed. Check configured permissions."),
                }.get(sc, ("ai_unavailable", f"AI provider failed with HTTP {sc}. Retry or submit a framework for manual HR/Admin review."))
                raise GenerationError(code, detail) from exc
            if isinstance(exc, httpx.TimeoutException):
                raise GenerationError("ai_unavailable", f"AI provider unavailable: timed out after {self.timeout}s. Retry or submit a framework for manual HR/Admin review.") from exc
            if isinstance(exc, httpx.ConnectError):
                raise GenerationError("ai_unavailable", "AI provider unavailable: configured service is unreachable. Retry or submit a framework for manual HR/Admin review.") from exc
            if isinstance(exc, (ValueError, ValidationError, KeyError, IndexError, TypeError)):
                raise GenerationError("invalid_model_output", "Invalid model output: JSON or competency schema validation failed. Retry or submit a framework for manual HR/Admin review.", 502) from exc
            raise GenerationError("ai_unavailable", "AI provider failed. Retry or submit a framework for manual HR/Admin review.") from exc

    def generate_study_recommendations(
        self, employee_name: str, target_role: str, gaps: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        system_prompt = (
            "You are an AI Career Development Coach. Generate tailored study recommendations "
            "in JSON ONLY with root key 'recommendations', containing an array of objects with: "
            "skill_name (string), current_level (int), target_level (int), gap (int), "
            "recommended_focus (string), recommended_resource (string), estimated_hours (float), "
            "suggested_task_type (string in ['reading', 'practice', 'project', 'quiz', 'review']), "
            "action_items (list of strings)."
        )
        user_prompt = json.dumps({
            "employee_name": employee_name,
            "target_role": target_role,
            "gaps": gaps,
        })

        try:
            parsed = self._call_chat_completions(system_prompt, user_prompt)
            recs = parsed.get("recommendations", [])
            if recs:
                return recs
        except Exception as exc:
            logger.warning("AI study recommendations failed (%s)", type(exc).__name__)

        if self._allow_study_rules_fallback:
            return self._fallback_provider.generate_study_recommendations(employee_name, target_role, gaps)
        return []


_MODEL_COST_PER_1M_TOKENS: dict[str, tuple[float, float]] = {
    "gpt-6-luna": (0.40, 1.60),
    "gpt-6.1-terra": (2.50, 10.00),
    "gpt-4o-mini": (0.15, 0.60),
    "qwen2.5:1.5b": (0.0, 0.0),
}


def estimate_token_cost_usd(model: str, input_tokens: int, output_tokens: int) -> float:
    """Estimate API cost in USD from token counts and model pricing."""
    in_rate, out_rate = _MODEL_COST_PER_1M_TOKENS.get((model or "").strip().lower(), (0.40, 1.60))
    return round((max(0, input_tokens) * in_rate + max(0, output_tokens) * out_rate) / 1_000_000.0, 6)


class CircuitBreaker:
    """Thread-safe circuit breaker for external AI provider calls."""

    def __init__(self, failure_threshold: int = 3, recovery_timeout_seconds: float = 60.0) -> None:
        import threading
        self.failure_threshold = failure_threshold
        self.recovery_timeout_seconds = recovery_timeout_seconds
        self._lock = threading.Lock()
        self._failures: dict[str, int] = {}
        self._opened_at: dict[str, float] = {}
        self._recovery_in_progress: set[str] = set()

    def allow_request(self, key: str) -> bool:
        with self._lock:
            opened = self._opened_at.get(key)
            if opened is None:
                return True
            if time.monotonic() - opened >= self.recovery_timeout_seconds and key not in self._recovery_in_progress:
                self._recovery_in_progress.add(key)
                return True
            return False

    def record_success(self, key: str) -> None:
        with self._lock:
            self._recovery_in_progress.discard(key)
            self._failures.pop(key, None)
            self._opened_at.pop(key, None)

    def record_failure(self, key: str) -> None:
        with self._lock:
            self._recovery_in_progress.discard(key)
            count = self._failures.get(key, 0) + 1
            self._failures[key] = count
            if count >= self.failure_threshold:
                self._opened_at[key] = time.monotonic()

    def state(self, key: str) -> str:
        with self._lock:
            opened = self._opened_at.get(key)
            if opened is None:
                return "CLOSED"
            if time.monotonic() - opened >= self.recovery_timeout_seconds:
                return "HALF_OPEN"
            return "OPEN"

    def reset(self, key: str | None = None) -> None:
        with self._lock:
            if key is None:
                self._failures.clear()
                self._opened_at.clear()
                self._recovery_in_progress.clear()
            else:
                self._recovery_in_progress.discard(key)
                self._failures.pop(key, None)
                self._opened_at.pop(key, None)


class TenantAICache:
    """Thread-safe, tenant-isolated TTL cache for validated AI framework outputs."""

    def __init__(self, ttl_seconds: float = 3600.0, max_entries: int = 512) -> None:
        import threading
        self.ttl_seconds = ttl_seconds
        self.max_entries = max_entries
        self._lock = threading.Lock()
        self._store: dict[str, tuple[float, RoleGenerationOutput]] = {}

    @staticmethod
    def build_key(tenant_id: str | None, provider_name: str, model: str, payload: RoleGenerationInput) -> str:
        import hashlib
        tenant = (tenant_id or "global").strip() or "global"
        raw = json.dumps(
            {
                "tenant": tenant,
                "provider": provider_name,
                "model": model,
                "job_role": payload.job_role.strip().lower(),
                "domain": (payload.domain or "").strip().lower(),
                "industry": (payload.industry or "").strip().lower(),
                "geography": (payload.geography or "Global").strip().lower(),
                "experience_level": (payload.experience_level or "").strip().lower(),
                "seniority": (payload.seniority or "").strip().lower(),
                "tech_stacks": sorted(s.strip().lower() for s in payload.tech_stacks),
                "evidence_skills": sorted(s.strip().lower() for s in payload.evidence_skills),
                "reference_frameworks": payload.reference_frameworks,
                "allow_unverified_proposals": payload.allow_unverified_proposals,
            },
            sort_keys=True,
        )
        digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()
        return f"{tenant}:{digest}"

    def get(self, key: str) -> RoleGenerationOutput | None:
        with self._lock:
            entry = self._store.get(key)
            if not entry:
                return None
            expires_at, value = entry
            if time.monotonic() > expires_at:
                self._store.pop(key, None)
                return None
            return value

    def set(self, key: str, value: RoleGenerationOutput) -> None:
        with self._lock:
            if len(self._store) >= self.max_entries:
                oldest_key = next(iter(self._store))
                self._store.pop(oldest_key, None)
            self._store[key] = (time.monotonic() + self.ttl_seconds, value)

    def clear(self) -> None:
        with self._lock:
            self._store.clear()


_GLOBAL_CIRCUIT_BREAKER = CircuitBreaker(
    failure_threshold=get_settings().ai_circuit_breaker_failure_threshold,
    recovery_timeout_seconds=get_settings().ai_circuit_breaker_recovery_seconds,
)


def framework_circuit_breaker_state() -> str:
    cfg = resolve_ai_config()
    key = f"{cfg['provider']}:{cfg['base_url']}"
    return _GLOBAL_CIRCUIT_BREAKER.state(key)


def _framework_cost(name: str, model: str, usage: dict[str, int], reported: float | None) -> float | None:
    if reported is not None:
        return reported
    if name in ("ollama", "local", "localai", "local_gguf", "llama_cpp") or model.endswith(":free") or model == "openrouter/free":
        return 0.0
    if model.lower() in _MODEL_COST_PER_1M_TOKENS and "input_tokens" in usage and "output_tokens" in usage:
        return estimate_token_cost_usd(model, usage["input_tokens"], usage["output_tokens"])
    return None


def _framework_usage(provider: OpenAICompatibleLLMProvider, name: str, output: RoleGenerationOutput, started: float) -> dict[str, Any]:
    provenance = output.provenance or {}
    model = getattr(provider, "_last_model_used", None) or output.model_name or provider.model
    usage = provenance.get("token_usage") or getattr(provider, "_last_usage", None) or {}
    cost = _framework_cost(name, model, usage, provenance.get("reported_cost"))
    return {
        "model": model,
        "token_usage": usage,
        "latency_ms": round((time.perf_counter() - started) * 1000, 2),
        "estimated_cost_usd": cost,
    }
_GLOBAL_AI_CACHE = TenantAICache()


def clear_global_ai_cache() -> None:
    """Clear the tenant AI response cache."""
    _GLOBAL_AI_CACHE.clear()
    _GLOBAL_CIRCUIT_BREAKER.reset()


class OpenAIResponsesLLMProvider(OpenAICompatibleLLMProvider):
    """OpenAI Responses API (/v1/responses) provider with Luna/Terra model routing and telemetry."""

    def __init__(
        self,
        *,
        api_key: str,
        base_url: str = "https://api.openai.com/v1",
        model: str = "gpt-6-luna",
        complex_model: str = "gpt-6.1-terra",
        timeout: float = 60.0,
        max_retries: int = 2,
        max_tokens: int | None = 2048,
    ) -> None:
        super().__init__(
            api_key=api_key,
            base_url=base_url,
            model=model,
            timeout=timeout,
            max_retries=max_retries,
            max_tokens=max_tokens,
        )
        self.complex_model = complex_model
        self.provider_name = "openai"
        self._last_usage: dict[str, int] = {}
        self._last_latency_ms: float = 0.0
        self._last_cost_usd: float = 0.0
        self._last_model_used: str = model

    def select_model(self, payload: RoleGenerationInput | None = None) -> str:
        """Select GPT-6 Luna for standard roles or GPT-6.1 Terra for complex multi-stack/seniority roles."""
        if payload is None:
            return self.model
        seniority = (payload.seniority or "").strip().lower()
        is_complex = (
            len(payload.tech_stacks) >= 2
            or len(payload.evidence_skills) >= 8
            or len(payload.reference_frameworks) >= 2
            or any(k in seniority for k in ("principal", "staff", "architect", "director", "vp", "chief", "head", "lead"))
        )
        return self.complex_model if is_complex else self.model

    def generate_role_framework(self, payload: RoleGenerationInput) -> RoleGenerationOutput:
        self._last_model_used = self.select_model(payload)
        original_model = self.model
        self.model = self._last_model_used
        try:
            return super().generate_role_framework(payload)
        finally:
            self.model = original_model

    def _call_chat_completions(self, system_prompt: str, user_prompt: str) -> dict[str, Any]:
        """Execute structured JSON inference via the OpenAI Responses API (/v1/responses)."""
        url = f"{self.base_url}/responses"
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        active_model = self._last_model_used or self.model
        payload: dict[str, Any] = {
            "model": active_model,
            "instructions": system_prompt,
            "input": user_prompt,
        }
        active_schema = getattr(self, "_active_json_schema", None)
        if active_schema:
            payload["text"] = {
                "format": {
                    "type": "json_schema",
                    "name": "role_framework",
                    "strict": True,
                    "schema": active_schema,
                }
            }
        else:
            payload["text"] = {"format": {"type": "json_object"}}

        if self.max_tokens is not None and self.max_tokens > 0:
            payload["max_output_tokens"] = self.max_tokens

        last_exc: Exception | None = None
        for attempt in range(self.max_retries):
            t0 = time.perf_counter()
            try:
                resp = httpx.post(url, headers=headers, json=payload, timeout=self.timeout)
                resp.raise_for_status()
                self._last_latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
                data = resp.json()
                usage = data.get("usage") or {}
                in_tok = int(usage.get("input_tokens") or 0)
                out_tok = int(usage.get("output_tokens") or 0)
                tot_tok = int(usage.get("total_tokens") or (in_tok + out_tok))
                self._last_usage = {
                    "input_tokens": in_tok,
                    "output_tokens": out_tok,
                    "total_tokens": tot_tok,
                }
                if isinstance(usage.get("input_tokens"), int) and isinstance(usage.get("output_tokens"), int):
                    _record_usage(getattr(self, "provider_name", "openai"), data.get("model") or active_model, self._last_usage)
                self._last_cost_usd = estimate_token_cost_usd(active_model, in_tok, out_tok)

                content = data.get("output_text") or ""
                if not content and isinstance(data.get("output"), list):
                    for item in data["output"]:
                        if isinstance(item, dict):
                            for block in item.get("content") or []:
                                if isinstance(block, dict) and block.get("type") == "output_text":
                                    content += block.get("text") or ""
                return _clean_and_parse_json(content)
            except Exception as e:
                last_exc = e
                self._last_latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
                if isinstance(e, httpx.HTTPStatusError) and e.response.status_code in (400, 401, 403):
                    break
                if attempt + 1 < self.max_retries:
                    time.sleep(0.4 * (2 ** attempt))

        raise last_exc or RuntimeError("OpenAI Responses API request failed after retries")


class ResilientLLMProvider(OpenAICompatibleLLMProvider):
    """Resilient LLM Provider coordinating primary and fallback providers with provenance tracking."""

    def __init__(
        self,
        primary: OpenAICompatibleLLMProvider,
        fallback: OpenAICompatibleLLMProvider | None = None,
        primary_name: str = "primary",
        fallback_name: str = "fallback",
    ) -> None:
        super().__init__(
            api_key=getattr(primary, "api_key", ""),
            base_url=getattr(primary, "base_url", "http://127.0.0.1"),
            model=getattr(primary, "model", "default"),
            timeout=getattr(primary, "timeout", 30.0),
            max_retries=getattr(primary, "max_retries", 1),
            max_tokens=getattr(primary, "max_tokens", None),
        )
        self.primary = primary
        self.fallback = fallback
        self.primary_name = primary_name
        self.fallback_name = fallback_name
        for provider in (primary, fallback):
            if isinstance(provider, OpenAICompatibleLLMProvider):
                provider._allow_study_rules_fallback = False

    @property
    def is_local(self) -> bool:
        return getattr(self.primary, "is_local", False)

    def generate_role_framework(
        self, payload: RoleGenerationInput
    ) -> RoleGenerationOutput:
        from app.ai.errors import GenerationError

        plausible, reason = is_plausible_role_title(payload.job_role)
        if not plausible:
            raise GenerationError("unknown_role", reason, 422)

        # Guardrail: payload must contain only authorized occupational inputs; never employee PII
        sanitized_payload = RoleGenerationInput(
            job_role=payload.job_role.strip(),
            domain=payload.domain.strip() if payload.domain else None,
            industry=payload.industry.strip() if payload.industry else None,
            geography=payload.geography,
            experience_level=payload.experience_level,
            seniority=payload.seniority,
            tech_stacks=payload.tech_stacks,
            evidence_skills=payload.evidence_skills,
            reference_frameworks=payload.reference_frameworks,
            allow_unverified_proposals=payload.allow_unverified_proposals,
        )

        cache_key = _GLOBAL_AI_CACHE.build_key(
            getattr(payload, "tenant_id", None),
            self.primary_name,
            self.primary.model,
            sanitized_payload,
        )
        cached = _GLOBAL_AI_CACHE.get(cache_key) if payload.cache_provider_result else None
        if cached is not None:
            return cached

        cb_key = f"{self.primary_name}:{self.primary.base_url}"
        primary_error: Exception | None = None
        try:
            if not _GLOBAL_CIRCUIT_BREAKER.allow_request(cb_key):
                raise GenerationError(
                    "circuit_breaker_open",
                    f"AI provider ({self.primary_name}) circuit breaker is open due to repeated failures.",
                )
            started = time.perf_counter()
            out = self.primary.generate_role_framework(sanitized_payload)
            if getattr(out, "occupation_rejected", False) is True:
                _GLOBAL_CIRCUIT_BREAKER.record_success(cb_key)
                return out
            if len(out.skills) < 5:
                raise GenerationError(
                    "insufficient_output",
                    f"Primary AI provider ({self.primary_name}) returned fewer than five competencies.",
                    502,
                )
            _GLOBAL_CIRCUIT_BREAKER.record_success(cb_key)
            metrics = _framework_usage(self.primary, self.primary_name, out, started)
            used_model = metrics["model"]
            provenance = {
                "provider": self.primary_name,
                "model": used_model,
                "generation_timestamp": datetime.now(timezone.utc).isoformat(),
                "inference_status": "live_primary",
                "fallback_used": False,
                "fallback_reason": None,
                "organization_scope": getattr(payload, "company_id", None) or getattr(payload, "organization_scope", None),
                "validation_status": "Needs Review",
                **metrics,
                "validation_results": {
                    "skills_count": len(out.skills),
                    "status": "success",
                },
            }
            result = RoleGenerationOutput(
                canonical_role=out.canonical_role,
                domain=out.domain,
                industry=out.industry,
                provider_name=self.primary_name,
                model_name=used_model,
                assumptions=out.assumptions,
                skills=out.skills,
                provenance=provenance,
                role_description=getattr(out, "role_description", ""),
                responsibilities=getattr(out, "responsibilities", ()),
                aliases=getattr(out, "aliases", ()),
            )
            if payload.cache_provider_result:
                _GLOBAL_AI_CACHE.set(cache_key, result)
            return result
        except Exception as exc:
            primary_error = exc
            if not isinstance(exc, GenerationError) or exc.code != "circuit_breaker_open":
                _GLOBAL_CIRCUIT_BREAKER.record_failure(cb_key)
            logger.warning("Primary AI provider (%s) failed (%s)", self.primary_name, type(exc).__name__)

            if self.fallback is not None:
                logger.info("Attempting configured fallback AI provider (%s)", self.fallback_name)
                fallback_key = f"{self.fallback_name}:{self.fallback.base_url}"
                try:
                    if not _GLOBAL_CIRCUIT_BREAKER.allow_request(fallback_key):
                        raise GenerationError("circuit_breaker_open", "Fallback AI provider circuit breaker is open.")
                    started = time.perf_counter()
                    out = self.fallback.generate_role_framework(sanitized_payload)
                    if getattr(out, "occupation_rejected", False) is True:
                        _GLOBAL_CIRCUIT_BREAKER.record_success(fallback_key)
                        return out
                    if len(out.skills) < 5:
                        raise GenerationError("insufficient_output", "Fallback provider returned fewer than five competencies.", 502)
                    _GLOBAL_CIRCUIT_BREAKER.record_success(fallback_key)
                    metrics = _framework_usage(self.fallback, self.fallback_name, out, started)
                    used_fb_model = metrics["model"]
                    fb_reason = getattr(primary_error, "code", type(primary_error).__name__)
                    provenance = {
                        "provider": self.fallback_name,
                        "model": used_fb_model,
                        "generation_timestamp": datetime.now(timezone.utc).isoformat(),
                        "inference_status": "live_fallback",
                        "fallback_used": True,
                        "fallback_reason": fb_reason,
                        "primary_error": type(primary_error).__name__,
                        "organization_scope": getattr(payload, "company_id", None) or getattr(payload, "organization_scope", None),
                        "validation_status": "Needs Review",
                        "validation_results": {
                            "skills_count": len(out.skills),
                            "status": "fallback_success",
                        },
                        **metrics,
                    }
                    result = RoleGenerationOutput(
                        canonical_role=out.canonical_role,
                        domain=out.domain,
                        industry=out.industry,
                        provider_name=self.fallback_name,
                        model_name=used_fb_model,
                        assumptions=out.assumptions + [f"Generated via fallback AI provider ({self.fallback_name}) after primary provider ({self.primary_name}) outage."],
                        skills=out.skills,
                        provenance=provenance,
                        role_description=getattr(out, "role_description", ""),
                        responsibilities=getattr(out, "responsibilities", ()),
                        aliases=getattr(out, "aliases", ()),
                    )
                    if payload.cache_provider_result:
                        _GLOBAL_AI_CACHE.set(cache_key, result)
                    return result
                except Exception as fb_exc:
                    if not isinstance(fb_exc, GenerationError) or fb_exc.code != "circuit_breaker_open":
                        _GLOBAL_CIRCUIT_BREAKER.record_failure(fallback_key)
                    logger.error("Fallback AI provider (%s) failed (%s)", self.fallback_name, type(fb_exc).__name__)
                    raise GenerationError(
                        "ai_unavailable",
                        "AI provider unavailable: configured services are unreachable. Retry or submit a framework for manual HR/Admin review."
                    ) from fb_exc

            raise primary_error

    def generate_study_recommendations(
        self, employee_name: str, target_role: str, gaps: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        for provider in (self.primary, self.fallback):
            if provider is not None:
                try:
                    recommendations = provider.generate_study_recommendations("Employee", target_role, gaps)
                except Exception:
                    continue
                if recommendations:
                    return recommendations
        return self._fallback_provider.generate_study_recommendations("Employee", target_role, gaps)

    def test_health(self) -> dict[str, Any]:
        p_health = self.primary.test_service_availability() if hasattr(self.primary, "test_service_availability") else {"reachable": False, "inference_verified": False}
        fb_health = (
            self.fallback.test_service_availability()
            if self.fallback and hasattr(self.fallback, "test_service_availability")
            else None
        )
        overall = "healthy" if p_health.get("inference_verified") else ("degraded" if (fb_health and fb_health.get("inference_verified")) else "unavailable")
        return {
            "status": overall,
            "primary": p_health,
            "fallback": fb_health,
            "active_mode": "primary" if p_health.get("inference_verified") else ("fallback" if (fb_health and fb_health.get("inference_verified")) else "none"),
        }

    def test_service_availability(self) -> dict[str, Any]:
        return self.test_health()


def resolve_fallback_ai_config() -> dict[str, Any] | None:
    settings = get_settings()
    fallback_provider = (
        (getattr(settings, "ai_fallback_provider", None) or "").strip()
        or (getattr(settings, "fallback_provider", None) or "").strip()
    ).lower()

    if not fallback_provider and resolve_ai_config()["provider"] not in ("openrouter", "gemini"):
        # Check if openrouter is configured as implicit fallback
        fb_key = (getattr(settings, "openrouter_api_key", None) or "").strip()
        if has_provider_credentials(fb_key):
            fallback_provider = "openrouter"

    if not fallback_provider:
        return None

    if fallback_provider in ("off", "none", "disabled"):
        return None

    if fallback_provider in ("local_gguf", "llama_cpp", "ollama", "local"):
        is_ollama = fallback_provider == "ollama"
        api_key = (
            (getattr(settings, "ai_fallback_api_key", None) or "").strip()
            or (getattr(settings, "ollama_api_key" if is_ollama else "local_gguf_api_key", None) or "").strip()
            or ("ollama-local" if is_ollama else "local-gguf")
        )
        base_url = (
            (getattr(settings, "ai_fallback_base_url", None) or "").strip()
            or (getattr(settings, "ollama_base_url" if is_ollama else "local_gguf_base_url", None) or "").strip()
            or ("http://127.0.0.1:11434/v1" if is_ollama else "http://127.0.0.1:11435/v1")
        )
        model = (
            (getattr(settings, "ai_fallback_model", None) or "").strip()
            or (getattr(settings, "ollama_model" if is_ollama else "local_gguf_model", None) or "").strip()
            or "qwen2.5:1.5b"
        )
        timeout = float(getattr(settings, "ai_fallback_timeout_seconds", 60.0))
        max_tokens = int(getattr(settings, "ai_max_tokens", 512))
        return {
            "provider": fallback_provider,
            "api_key": api_key,
            "base_url": base_url.rstrip("/"),
            "model": model,
            "timeout": timeout,
            "max_retries": getattr(settings, "ai_fallback_max_retries", None) or 1,
            "max_tokens": min(max_tokens, 512) if max_tokens > 512 else max_tokens,
        }

    if fallback_provider in ("openrouter", "gemini"):
        api_key = (
            (getattr(settings, "ai_fallback_api_key", None) or "").strip()
            or (getattr(settings, "openrouter_api_key", None) or "").strip()
        )
        base_url = (
            (getattr(settings, "ai_fallback_base_url", None) or "").strip()
            or (getattr(settings, "openrouter_base_url", None) or "").strip()
            or "https://openrouter.ai/api/v1"
        )
        model = (
            (getattr(settings, "ai_fallback_model", None) or "").strip()
            or (getattr(settings, "openrouter_model", None) or "").strip()
            or "openrouter/free"
        )
        if urlsplit(base_url).hostname == "openrouter.ai" and not (
            model == "openrouter/free" or model.endswith(":free")
        ):
            raise RuntimeError("OpenRouter fallback requires a free model ID or openrouter/free.")
        timeout = float(getattr(settings, "ai_fallback_timeout_seconds", 45.0))
        max_tokens = int(getattr(settings, "ai_max_tokens", 4096))
        return {
            "provider": fallback_provider,
            "api_key": api_key,
            "base_url": base_url.rstrip("/"),
            "model": model,
            "timeout": timeout,
            "max_retries": getattr(settings, "ai_fallback_max_retries", None) or 2,
            "max_tokens": max_tokens,
        }
    elif fallback_provider in ("openai", "openai_compatible"):
        api_key = (
            (getattr(settings, "ai_fallback_api_key", None) or "").strip()
            or (getattr(settings, "openai_api_key", None) or "").strip()
        )
        base_url = (
            (getattr(settings, "ai_fallback_base_url", None) or "").strip()
            or (getattr(settings, "openai_base_url", None) or "").strip()
            or "https://api.openai.com/v1"
        )
        model = (
            (getattr(settings, "ai_fallback_model", None) or "").strip()
            or (getattr(settings, "openai_model", None) or "").strip()
            or "gpt-4o-mini"
        )
        timeout = float(getattr(settings, "ai_fallback_timeout_seconds", 30.0))
        max_tokens = int(getattr(settings, "ai_max_tokens", 4096))
        return {
            "provider": fallback_provider,
            "api_key": api_key,
            "base_url": base_url.rstrip("/"),
            "model": model,
            "timeout": timeout,
            "max_retries": getattr(settings, "ai_fallback_max_retries", None) or 2,
            "max_tokens": max_tokens,
        }
    return None


def resolve_ai_config() -> dict[str, Any]:
    """Resolve active AI provider settings with verified precedence.

    Precedence rules:
    - Provider: AI_PROVIDER then LLM_PROVIDER (defaults to 'stub')
    - Key: When using OpenRouter/Gemini, check OPENROUTER_API_KEY, AI_API_KEY, then OPENAI_API_KEY.
           For OpenAI/compatible, check AI_API_KEY, OPENAI_API_KEY, then OPENROUTER_API_KEY.
    - Base URL: AI_BASE_URL then OPENROUTER_BASE_URL / OPENAI_BASE_URL.
                If provider is openrouter and OPENAI_BASE_URL is still the openai.com default,
                it resolves cleanly to OpenRouter endpoint.
    - Model: AI_MODEL then OPENROUTER_MODEL / OPENAI_MODEL.
             If provider is openrouter and OPENAI_MODEL is the default gpt-4o-mini,
             it resolves cleanly to google/gemini-2.5-flash.
    """
    settings = get_settings()

    provider_name = (
        (getattr(settings, "ai_provider", None) or "").strip()
        or (getattr(settings, "llm_provider", None) or "").strip()
        or "stub"
    ).lower()

    if provider_name in ("openrouter", "gemini"):
        api_key = (
            (getattr(settings, "openrouter_api_key", None) or "").strip()
            or (getattr(settings, "openai_api_key", None) or "").strip()
            or (getattr(settings, "ai_api_key", None) or "").strip()
        )
        base_url = (
            ((settings.ai_base_url or "").strip() if "11434" not in (settings.ai_base_url or "") else "")
            or (settings.openrouter_base_url or "").strip()
            or ((settings.openai_base_url or "").strip() if "api.openai.com" not in (settings.openai_base_url or "") else "")
            or ((settings.ai_base_url or "").strip() if "11434" not in (settings.ai_base_url or "") else "")
            or "https://openrouter.ai/api/v1"
        )
        model = (
            ((settings.ai_model or "").strip() if "qwen" not in (settings.ai_model or "") else "")
            or (settings.openrouter_model or "").strip()
            or ((settings.openai_model or "").strip() if settings.openai_model != "gpt-4o-mini" else "")
            or ((settings.ai_model or "").strip() if "qwen" not in (settings.ai_model or "") else "")
            or "google/gemini-2.5-flash"
        )
        timeout = float(getattr(settings, "ai_timeout_seconds", 60.0))
        max_tokens = int(getattr(settings, "ai_max_tokens", 4096))
    elif provider_name in ("local_gguf", "llama_cpp", "auto"):
        api_key = (getattr(settings, "local_gguf_api_key", None) or "").strip() or (settings.ai_api_key or "local-gguf")
        raw_ai_url = (settings.ai_base_url or "").strip()
        if "openrouter.ai" in raw_ai_url or "api.openai.com" in raw_ai_url:
            raw_ai_url = ""
        base_url = (getattr(settings, "local_gguf_base_url", None) or "").strip() or raw_ai_url or "http://127.0.0.1:11435/v1"
        raw_ai_model = (settings.ai_model or "").strip()
        if "gemini" in raw_ai_model or raw_ai_model == "gpt-4o-mini":
            raw_ai_model = ""
        model = (getattr(settings, "local_gguf_model", None) or "").strip() or raw_ai_model or settings.ollama_model or "qwen2.5:1.5b"
        timeout = float(getattr(settings, "ai_timeout_seconds", 90.0))
        max_tokens = int(settings.ai_max_tokens) if (getattr(settings, "ai_max_tokens", None) and int(settings.ai_max_tokens) != 4096) else 512
    elif provider_name in ("ollama", "local", "localai") or (
        provider_name in ("openai", "openai_compatible")
        and any(
            h in ((getattr(settings, "ai_base_url", None) or "") + (getattr(settings, "openai_base_url", None) or ""))
            for h in ("11434", "localhost", "127.0.0.1")
        )
    ):
        dedicated = provider_name in ("ollama", "local", "localai")
        api_key = (settings.ollama_api_key or settings.ai_api_key or "ollama-local") if dedicated else (settings.ai_api_key or settings.ollama_api_key or "ollama-local")
        base_url = (settings.ollama_base_url or settings.ai_base_url or settings.openai_base_url) if dedicated else (settings.ai_base_url or settings.ollama_base_url or settings.openai_base_url)
        model = (settings.ollama_model or settings.ai_model or settings.openai_model) if dedicated else (settings.ai_model or settings.ollama_model or settings.openai_model)
        timeout = float(settings.ai_timeout_seconds)
        max_tokens = (
            int(settings.ai_max_tokens)
            if dedicated
            else (int(settings.ai_max_tokens) if getattr(settings, "ai_max_tokens", None) else 1024)
        )

    else:
        api_key = (
            (getattr(settings, "ai_api_key", None) or "").strip()
            or (getattr(settings, "openai_api_key", None) or "").strip()
            or (getattr(settings, "openrouter_api_key", None) or "").strip()
        )
        base_url = (
            (getattr(settings, "ai_base_url", None) or "").strip()
            or (getattr(settings, "openai_base_url", None) or "").strip()
            or "https://api.openai.com/v1"
        )
        model = (
            (getattr(settings, "ai_model", None) or "").strip()
            or (getattr(settings, "openai_model", None) or "").strip()
            or "gpt-6-luna"
        )
        timeout = float(getattr(settings, "ai_timeout_seconds", 60.0))
        max_tokens = int(getattr(settings, "ai_max_tokens", 2048))

    return {
        "provider": provider_name,
        "api_key": api_key,
        "base_url": base_url.rstrip("/"),
        "model": model,
        "complex_model": (getattr(settings, "openai_complex_model", None) or "gpt-6.1-terra").strip(),
        "use_responses_api": bool(getattr(settings, "openai_use_responses_api", True)),
        "timeout": timeout,
        "max_retries": (
            1 if provider_name in _LOCAL_PROVIDERS
            else settings.ai_max_retries
        ),
        "max_tokens": max_tokens,
    }


_LOCAL_PROVIDERS = ("local_gguf", "llama_cpp", "auto", "ollama", "local", "localai", "vllm")
_OFFLINE_PROVIDERS = ("stub", "offline", "none")
_LIVE_PROVIDERS = _LOCAL_PROVIDERS + ("openai", "openai_compatible", "groq", "openrouter", "gemini")


def has_provider_credentials(api_key: str) -> bool:
    return bool(api_key and api_key not in (
        "sk-dummy", "your-openrouter-api-key-here", "your-openai-api-key-here", "ollama-local", "local-gguf",
    ))


def validate_ai_configuration() -> None:
    settings = get_settings()
    primary = resolve_ai_config()
    if primary["provider"] in _OFFLINE_PROVIDERS:
        return
    if primary["provider"] not in _LIVE_PROVIDERS:
        raise RuntimeError("AI_PROVIDER or LLM_PROVIDER selects an unsupported provider.")
    fallback = resolve_fallback_ai_config()
    selection = settings.ai_fallback_provider.strip().lower()
    if selection not in ("", "off", "none", "disabled") and fallback is None:
        raise RuntimeError("AI_FALLBACK_PROVIDER selects an unsupported provider.")
    for label, cfg in (("Primary AI provider", primary), ("Fallback AI provider", fallback)):
        if cfg is None:
            continue
        try:
            url = urlsplit(cfg["base_url"])
            port = url.port
        except ValueError:
            raise RuntimeError(f"{label} has an invalid base URL.") from None
        if (url.scheme not in ("http", "https") or not url.hostname or
                url.username is not None or url.password is not None or url.query or url.fragment or port == 0):
            raise RuntimeError(f"{label} has an invalid base URL.")
        if not cfg["model"].strip():
            raise RuntimeError(f"{label} requires a model.")
        local = cfg["provider"] in _LOCAL_PROVIDERS or url.hostname in ("localhost", "127.0.0.1", "::1")
        if not local and not has_provider_credentials(cfg["api_key"]):
            raise RuntimeError(f"{label} requires an API key.")


def get_llm_provider() -> LLMProvider:
    cfg = resolve_ai_config()
    provider_name = cfg["provider"]

    if provider_name in _LIVE_PROVIDERS:
        api_key = cfg["api_key"]
        if provider_name == "openai" and cfg.get("use_responses_api", True):
            primary: OpenAICompatibleLLMProvider = OpenAIResponsesLLMProvider(
                api_key=api_key,
                base_url=cfg["base_url"],
                model=cfg["model"],
                complex_model=cfg.get("complex_model", "gpt-6.1-terra"),
                timeout=cfg["timeout"],
                max_retries=cfg["max_retries"],
                max_tokens=cfg["max_tokens"],
            )
        else:
            primary = OpenAICompatibleLLMProvider(
                api_key=api_key,
                base_url=cfg["base_url"],
                model=cfg["model"],
                timeout=cfg["timeout"],
                max_retries=cfg["max_retries"],
                max_tokens=cfg["max_tokens"],
            )
        primary.provider_name = provider_name

        fallback_cfg = resolve_fallback_ai_config()
        fallback = None
        if fallback_cfg and (fallback_cfg["provider"] != provider_name or fallback_cfg["base_url"] != cfg["base_url"]):
            fb_key = fallback_cfg["api_key"]
            is_local_fb = fallback_cfg["provider"] in ("local_gguf", "llama_cpp", "ollama", "local")
            if is_local_fb or has_provider_credentials(fb_key):
                fallback = OpenAICompatibleLLMProvider(
                    api_key=fb_key,
                    base_url=fallback_cfg["base_url"],
                    model=fallback_cfg["model"],
                    timeout=fallback_cfg["timeout"],
                    max_retries=fallback_cfg["max_retries"],
                    max_tokens=fallback_cfg["max_tokens"],
                )
                fallback.provider_name = fallback_cfg["provider"]

        return ResilientLLMProvider(
            primary=primary,
            fallback=fallback,
            primary_name=provider_name,
            fallback_name=fallback_cfg["provider"] if fallback_cfg else "fallback",
        )
    if provider_name not in ("stub", "offline", "none"):
        from fastapi import HTTPException
        raise GenerationError("provider_configuration_invalid", "AI provider configuration invalid: unknown provider. Submit a framework for manual HR/Admin review.")
    return StubLLMProvider()
