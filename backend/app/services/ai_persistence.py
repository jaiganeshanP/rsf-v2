"""
Centralized AI Knowledge Persistence Service.

Provides a common, provider-independent persistence pipeline for Ollama, OpenRouter,
and other LLM providers into PostgreSQL relational tables:
- skills
- skill_library_metadata
- skill_level_competencies (L1-L5 descriptors and assessment criteria)
- learning_resources (learning roadmaps and courses)
- role_abbreviation_mappings (canonical role registry)
- role_seniority
- role_aliases
- role_responsibilities
- framework_drafts (governance drafts with status="DRAFT")
- generated_frameworks (framework snapshot with structured JSON and provenance)
- validated_role_skills (role-skill mappings with validation_status="Needs Review")
- data_change_history (sanitized platform audit history)
"""

from __future__ import annotations

import logging
import re
import uuid
from datetime import date, datetime, timezone
from typing import Any

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models import (
    Category,
    DataChangeHistory,
    FrameworkDraft,
    GeneratedFramework,
    JobRole,
    LearningResource,
    RoleAbbreviationMapping,
    RoleAlias,
    RoleResponsibility,
    RoleSeniority,
    Skill,
    SkillLevelCompetency,
    SkillLibraryMetadata,
    ValidatedRoleSkill,
)

logger = logging.getLogger("app.services.ai_persistence")

_LEVEL_DESCRIPTIONS: dict[int, tuple[str, str]] = {
    1: ("Awareness", "Understands foundational concepts and terminology under guidance."),
    2: ("Foundational", "Performs standard routine tasks adhering to established SOPs."),
    3: ("Competent", "Autonomously executes end-to-end deliverables and solves regular problems."),
    4: ("Advanced", "Leads complex initiatives, resolves non-standard edge cases, and mentors others."),
    5: ("Expert", "Defines organizational standards, architectural patterns, and strategic direction."),
}


def _detect_competency_archetype(role_title: str, category: str, domain: str, seniority: str) -> str:
    role_l = (role_title or "").lower()
    domain_l = (domain or "").lower()
    cat_l = (category or "").lower()
    sen_l = (seniority or "").lower()

    if any(k in role_l for k in ("ciso", "chief", "executive", "vp", "vice president", "partner")) or "executive" in sen_l:
        return "executive"
    if any(k in role_l for k in ("manager", "head of", "director", "operations lead", "supervisor")) or "management" in domain_l:
        return "managerial"
    if any(k in role_l for k in ("account executive", "sales", "commercial", "marketing", "business development", "b2b", "revenue")):
        return "commercial"
    if any(k in role_l for k in ("supply chain", "logistics", "fulfillment", "warehouse", "procurement", "inventory", "operations coordinator")):
        return "operational"
    return "technical"


def _generate_skill_level_details(
    s_name: str,
    role_title: str,
    lvl: int,
    category: str | None = None,
    domain: str | None = None,
    seniority: str | None = None,
) -> dict[str, Any]:
    """Generate role-, domain-, category-, and archetype-specific L1-L5 competency descriptors, deliverables, and assessment criteria."""
    role = role_title.strip() or "occupational"
    cat = (category or "Technical Methods").strip()
    dom = (domain or "General").strip()
    sen = (seniority or "Mid-Level").strip()
    archetype = _detect_competency_archetype(role, cat, dom, sen)

    level_names = {1: "Awareness", 2: "Foundational", 3: "Competent", 4: "Advanced", 5: "Expert"}
    title = level_names.get(lvl, "Competent")

    if archetype == "executive":
        descriptors = {
            1: (
                f"Understands enterprise governance frameworks, risk taxonomy, and regulatory obligations governing {s_name} within executive oversight.",
                [
                    f"Evaluate enterprise exposure, compliance obligations, and risk posture relating to {s_name}.",
                    f"Interpret audit findings and regulatory guidance concerning {s_name} in {role} governance.",
                ],
                [f"Enterprise risk taxonomy in {s_name}", f"Regulatory compliance standards for {role}"],
                [
                    f"Verify understanding of regulatory baselines and legal exposure for {s_name}.",
                    f"Accurately interpret risk assessment reports across organizational units.",
                ],
                f"Documented review of enterprise compliance audit reports and risk registers for {s_name}.",
                {"title": f"Level 1 {s_name} Executive Risk Audit Review", "deliverable": f"Executive Governance Summary on {s_name}", "scenario": f"Review baseline organizational compliance report for {s_name} and identify critical policy gaps."}
            ),
            2: (
                f"Applies risk management protocols, reviews department security/operational metrics, and aligns {s_name} programs with strategic objectives.",
                [
                    f"Assess cross-department operational adherence to established {s_name} policies.",
                    f"Evaluate capital allocations and resource utilization for {s_name} initiatives.",
                ],
                [f"Operational risk management in {s_name}", f"Departmental metrics and KPI oversight for {role}"],
                [
                    f"Conduct rigorous risk-reward assessments of proposed {s_name} investments.",
                    f"Ensure policy enforcement meets statutory and board-mandated deadlines.",
                ],
                f"Quarterly operational risk assessment report and policy compliance metrics for {s_name}.",
                {"title": f"Level 2 {s_name} Operational Compliance Assessment", "deliverable": f"Departmental {s_name} Risk and Allocation Memo", "scenario": f"Perform a gap analysis of departmental adherence to enterprise {s_name} protocols."}
            ),
            3: (
                f"Directs organization-wide policy formulation, champions resource allocation, and resolves high-severity compliance crises in {s_name}.",
                [
                    f"Authoritatively guide executive response during significant {s_name} incidents or audits.",
                    f"Negotiate cross-functional budget allocations and organizational commitments for {s_name}.",
                ],
                [f"Enterprise crisis governance in {s_name}", f"Resource and capital allocation strategy for {role}"],
                [
                    f"Successfully lead crisis response and containment for high-severity {s_name} escalations.",
                    f"Secure board and C-suite sponsorship for multi-year {s_name} strategic roadmaps.",
                ],
                f"Board-approved policy charter, incident post-mortem governance reports, and budget allocations for {s_name}.",
                {"title": f"Level 3 {s_name} Crisis Response and Policy Defense", "deliverable": f"C-Suite Incident Governance Action Plan", "scenario": f"Simulate a critical breach or audit failure in {s_name} and defend mitigation plan to executive committee."}
            ),
            4: (
                f"Formulates comprehensive enterprise strategy, establishes zero-trust or multi-tier operating models, and aligns {s_name} with enterprise growth.",
                [
                    f"Design multi-year organizational resilience architectures incorporating {s_name}.",
                    f"Lead M&A due diligence, vendor risk governance, and regulatory interface for {s_name}.",
                ],
                [f"Enterprise architecture governance for {s_name}", f"M&A due diligence and vendor risk models"],
                [
                    f"Deliver forward-looking institutional roadmaps aligning {s_name} with business model pivots.",
                    f"Establish verifiable governance metrics demonstrating enterprise risk reduction.",
                ],
                f"Multi-year enterprise strategy whitepaper, board committee briefings, and risk mitigation index for {s_name}.",
                {"title": f"Level 4 {s_name} Enterprise Strategy and M&A Governance", "deliverable": f"Enterprise Strategic Operating Model for {s_name}", "scenario": f"Architect a comprehensive 3-year organizational strategy integrating {s_name} across multiple business divisions."}
            ),
            5: (
                f"Shapes global industry standards, pioneers transformative risk/technology governance paradigms, and advises corporate boards on {s_name}.",
                [
                    f"Pioneer industry-leading governance frameworks, regulatory standards, and public policies for {s_name}.",
                    f"Represent the enterprise as keynote authority, regulatory advisor, and industry consortium leader.",
                ],
                [f"Global regulatory leadership in {s_name}", f"Transformational institutional governance"],
                [
                    f"Establish internationally recognized best practices and industry consortium guidelines for {s_name}.",
                    f"Proven track record of defending enterprise strategy before regulatory bodies and shareholders.",
                ],
                f"Published industry standards, board governance mandates, and external regulatory accreditations for {s_name}.",
                {"title": f"Level 5 {s_name} Global Industry Consortium Defense", "deliverable": f"Global Standard and Board Policy Charter for {s_name}", "scenario": f"Present and defend a new international regulatory benchmark or enterprise paradigm for {s_name} before the Board of Directors."}
            ),
        }
    elif archetype == "managerial":
        descriptors = {
            1: (
                f"Understands team workflow orchestration, standard sprint/operational metrics, and basic performance review frameworks for {s_name}.",
                [f"Track and report team milestones and task dependencies in {s_name} workflows."],
                [f"Agile/SOP workflow mechanics in {s_name}", f"Team communication protocols for {role}"],
                [f"Accurately track and report team milestone deliverables in {s_name} without omissions."],
                f"Weekly delivery reports, task assignment verification, and sprint tracking in {s_name}.",
                {"title": f"Level 1 {s_name} Sprint Tracking Walkthrough", "deliverable": f"Team Milestone Report for {s_name}", "scenario": f"Review team task dependencies and prepare weekly delivery tracking report."}
            ),
            2: (
                f"Facilitates operational routines, removes team blockers, conducts 1-on-1 performance coaching, and manages sprint backlogs in {s_name}.",
                [f"Conduct effective performance 1-on-1s and resolve cross-member blockers in {s_name} assignments."],
                [f"Team capacity forecasting in {s_name}", f"Conflict de-escalation and performance coaching"],
                [f"Consistently maintain team sprint velocity and resolve 90%+ of operational blockers within 24 hours."],
                f"Documented 1-on-1 meeting records, capacity planning sheets, and resolved blocker logs in {s_name}.",
                {"title": f"Level 2 {s_name} Blocker Resolution and Coaching", "deliverable": f"Team Capacity and Blocker Remediation Plan", "scenario": f"Resolve a cross-functional dependency bottleneck hindering team execution in {s_name}."}
            ),
            3: (
                f"Optimizes end-to-end team throughput, balances headcount capacity, leads incident retrospectives, and drives cross-team delivery in {s_name}.",
                [f"Lead multi-team delivery commitments, hiring intake, and quarterly KPI achievement in {s_name}."],
                [f"Cross-team dependency management in {s_name}", f"Retrospective facilitation and continuous improvement"],
                [f"Deliver quarterly commitments on schedule with zero unmanaged dependency slips."],
                f"Quarterly department deliverables, hiring rubric completions, and blameless retrospective summaries for {s_name}.",
                {"title": f"Level 3 {s_name} Quarterly Commitment Delivery", "deliverable": f"Department Delivery Charter and Retrospective Log", "scenario": f"Execute quarterly delivery milestone in {s_name} while managing concurrent scope changes."}
            ),
            4: (
                f"Directs multiple specialized teams, manages budget allocations, develops future managers, and aligns department OKRs for {s_name}.",
                [f"Architect multi-team organizational structures and strategic talent development programs in {s_name}."],
                [f"Multi-team resource planning in {s_name}", f"Department budget governance and manager mentoring"],
                [f"Demonstrate measurable talent retention, leadership promotion pipeline, and operational efficiency gains."],
                f"Department budget allocations, manager-of-managers succession plan, and strategic OKR scorecards for {s_name}.",
                {"title": f"Level 4 {s_name} Multi-Team Operational Alignment", "deliverable": f"Multi-Team Delivery Strategy and Budget Model", "scenario": f"Reorganize cross-functional delivery pods to accelerate throughput for {s_name}."}
            ),
            5: (
                f"Architects enterprise delivery models, establishes organizational operating standards, and leads large-scale organizational transformations for {s_name}.",
                [f"Institute enterprise operational paradigms and scalable management methodologies across organizations in {s_name}."],
                [f"Enterprise operating models for {s_name}", f"Executive talent succession and organizational design"],
                [f"Achieve enterprise-wide operational excellence benchmarks and sustained strategic ROI."],
                f"Enterprise operational transformation roadmap, organizational design blueprints, and executive audit approvals.",
                {"title": f"Level 5 {s_name} Enterprise Operating Model Transformation", "deliverable": f"Enterprise Organizational Operating Charter", "scenario": f"Design and implement a company-wide delivery framework restructuring operational workflows for {s_name}."}
            ),
        }
    elif archetype == "commercial":
        descriptors = {
            1: (
                f"Understands market segmentation, value proposition fundamentals, CRM pipeline hygiene, and outreach standards for {s_name}.",
                [f"Accurately research customer profiles, update CRM stages, and follow outreach playbooks in {s_name}."],
                [f"CRM pipeline mechanics in {s_name}", f"Buyer persona research for {role}"],
                [f"Maintain 100% CRM data accuracy and execute verified lead qualification checklists."],
                f"Verified CRM activity logs, qualified discovery call notes, and outreach metrics in {s_name}.",
                {"title": f"Level 1 {s_name} Discovery and CRM Qualification", "deliverable": f"Account Research Dossier and CRM Profile", "scenario": f"Conduct structured discovery research for an enterprise prospect utilizing {s_name} methodologies."}
            ),
            2: (
                f"Conducts structured discovery meetings, qualifies commercial opportunities, delivers tailored product demos, and handles common objections in {s_name}.",
                [f"Deliver structured commercial presentations and overcome functional objections during sales cycles in {s_name}."],
                [f"Solution presentation frameworks in {s_name}", f"Objection handling and commercial discovery"],
                [f"Achieve standard discovery-to-pilot conversion rates and eliminate unforced pipeline drop-offs."],
                f"Recorded discovery demonstrations, structured mutual evaluation plans, and validated objection response logs in {s_name}.",
                {"title": f"Level 2 {s_name} Solution Demonstration and Objection Defense", "deliverable": f"Mutual Evaluation Agreement for {s_name}", "scenario": f"Lead a technical demonstration addressing severe stakeholder objections regarding {s_name}."}
            ),
            3: (
                f"Orchestrates complex multi-stakeholder enterprise deals, negotiates commercial terms, and closes high-value contracts in {s_name}.",
                [f"Navigate multi-threaded executive buying committees, legal contracting, and procurement negotiations for {s_name}."],
                [f"Executive deal structuring in {s_name}", f"Contract negotiation and commercial risk management"],
                [f"Consistently achieve quarterly revenue targets with average contract value exceeding quota baselines."],
                f"Executed master services agreements, signed enterprise statements of work, and win-loss retrospective analyses.",
                {"title": f"Level 3 {s_name} Complex Enterprise Negotiation", "deliverable": f"Negotiated Master Services Agreement and Commercial Terms", "scenario": f"Structure and close a multi-stakeholder enterprise contract resolving legal and pricing impasses."}
            ),
            4: (
                f"Architects major account territory expansion strategies, displaces incumbent competitors, and mentors deal teams on {s_name}.",
                [f"Formulate strategic account growth plans, competitive takeout playbooks, and cross-sell roadmaps for {s_name}."],
                [f"Strategic account planning in {s_name}", f"Competitive displacement methodologies and deal coaching"],
                [f"Drive 30%+ year-over-year expansion in strategic enterprise accounts and mentor junior commercial leads."],
                f"Multi-year account business plans, competitive battlecards, and executive sponsor endorsement letters.",
                {"title": f"Level 4 {s_name} Strategic Account Expansion and Incumbent Displacement", "deliverable": f"3-Year Strategic Account Expansion Charter", "scenario": f"Formulate and execute a competitive displacement strategy against established market incumbents."}
            ),
            5: (
                f"Establishes enterprise pricing models, defines global commercial go-to-market strategies, and pioneers new revenue streams for {s_name}.",
                [f"Define global pricing, packaging, and commercial ecosystem partnerships driving market dominance in {s_name}."],
                [f"Global go-to-market architecture in {s_name}", f"Monetization models and strategic channel ecosystems"],
                [f"Directly contribute to company valuation growth, new market capture, and sustained revenue expansion."],
                f"Board-approved commercial GTM strategy, global pricing schedules, and strategic alliance contracts for {s_name}.",
                {"title": f"Level 5 {s_name} Global Commercial Ecosystem Architecture", "deliverable": f"Global Commercial Go-To-Market and Monetization Blueprint", "scenario": f"Architect a new global commercial packaging and channel distribution model for {s_name}."}
            ),
        }
    elif archetype == "operational":
        descriptors = {
            1: (
                f"Understands supply chain fulfillment terminology, warehouse safety protocols, dispatch workflows, and inventory tracking for {s_name}.",
                [f"Execute routine dispatch checklists and record stock movements adhering to {s_name} SOPs."],
                [f"Inventory tracking fundamentals in {s_name}", f"Warehouse safety and dispatch procedures"],
                [f"Execute dispatch checklists with zero safety violations and 99%+ scanning accuracy."],
                f"Signed dispatch logs, verified inventory audit sheets, and safety inspection records in {s_name}.",
                {"title": f"Level 1 {s_name} Dispatch and Safety Verification", "deliverable": f"Daily Fulfillment and Inventory Verification Sheet", "scenario": f"Conduct inbound inventory receiving and dispatch verification adhering strictly to {s_name} standards."}
            ),
            2: (
                f"Manages routine fulfillment orders, resolves shipment discrepancies, tracks SLA metrics, and coordinates carrier handoffs in {s_name}.",
                [f"Resolve carrier exceptions, reconcile order mismatches, and maintain delivery SLA benchmarks in {s_name}."],
                [f"Carrier dispatch coordination in {s_name}", f"Exception handling and SLA monitoring"],
                [f"Maintain 98%+ on-time fulfillment rates and resolve order discrepancies within 4 operational hours."],
                f"Exception resolution reports, carrier SLA scorecards, and daily fulfillment balance reconciliations.",
                {"title": f"Level 2 {s_name} Fulfillment Exception Triage", "deliverable": f"Carrier SLA and Discrepancy Resolution Report", "scenario": f"Triage a critical carrier delay and reroute shipment batches to fulfill strict customer SLAs."}
            ),
            3: (
                f"Balances distribution capacity, eliminates fulfillment bottlenecks, manages inventory turnover, and audits vendor performance in {s_name}.",
                [f"Optimize multi-node fulfillment distribution, inventory replenishment, and supplier vendor quality in {s_name}."],
                [f"Capacity planning and queue balancing in {s_name}", f"Vendor performance auditing and root cause triage"],
                [f"Demonstrate measurable reductions in stockout rates, transit damages, and operational cycle times."],
                f"Root cause corrective action reports, distribution network balance sheets, and supplier audit scorecards.",
                {"title": f"Level 3 {s_name} Distribution Bottleneck Optimization", "deliverable": f"Operational Capacity and Vendor Remediation Plan", "scenario": f"Identify root cause of fulfillment backlog and rebalance operational resources across distribution hubs."}
            ),
            4: (
                f"Leads regional logistics network design, negotiates carrier contracts, and architects continuous process improvements in {s_name}.",
                [f"Design multi-hub logistics topologies, establish operational SLAs, and implement automation in {s_name}."],
                [f"Logistics network engineering in {s_name}", f"Carrier contract negotiation and automation systems"],
                [f"Deliver double-digit unit cost reductions while improving regional fulfillment on-time performance."],
                f"Regional logistics master plan, carrier rate negotiation agreements, and continuous improvement project audits.",
                {"title": f"Level 4 {s_name} Regional Logistics Topology Design", "deliverable": f"Regional Supply Chain Engineering Master Plan", "scenario": f"Redesign regional fulfillment network to cut transit latency and reduce total logistics expenditures."}
            ),
            5: (
                f"Architects global resilient supply networks, pioneers predictive fulfillment intelligence, and establishes enterprise logistics governance for {s_name}.",
                [f"Establish global business continuity frameworks, autonomous logistics technologies, and carbon-efficient supply chains in {s_name}."],
                [f"Global supply chain resilience architecture in {s_name}", f"Autonomous logistics innovation and sustainability"],
                [f"Proven organizational resilience through geopolitical disruptions and macroeconomic logistics shocks."],
                f"Enterprise supply chain charter, global continuity plans, and executive board operational risk endorsements.",
                {"title": f"Level 5 {s_name} Global Supply Chain Resilience Architecture", "deliverable": f"Global Enterprise Logistics and Continuity Charter", "scenario": f"Develop an enterprise-wide risk mitigation blueprint safeguarding global supply continuity against systemic shocks."}
            ),
        }
    else:  # technical
        descriptors = {
            1: (
                f"Understands foundational architecture principles, syntax, toolsets, and testing environments of {s_name} under guided supervision for {role}.",
                [
                    f"Explain foundational principles, operational constraints, and syntax of {s_name} in {role} workflows.",
                    f"Execute guided implementation tasks and unit tests following standard documentation and review checklists.",
                ],
                [f"{s_name} syntax and command fundamentals", f"{s_name} standard environment setup and testing workflows"],
                [
                    f"Correctly explains core data structures, algorithms, or mechanics of {s_name}.",
                    f"Accurately follows guided implementation tasks with zero regression in existing test suites.",
                ],
                f"Guided code submissions, completed unit tests, and verified peer review sign-offs for {s_name}.",
                {"title": f"Level 1 {s_name} Guided Implementation", "deliverable": f"Functional Unit Test Suite and Module Code for {s_name}", "scenario": f"Implement a basic routine task in {s_name} adhering to established coding conventions and test requirements."}
            ),
            2: (
                f"Independently implements standard features, handles defect triage, and executes CI/CD build scripts in {s_name} adhering to {role} best practices.",
                [
                    f"Develop and deploy standard production components utilizing {s_name} with minimal senior intervention.",
                    f"Diagnose and remediate defects, runtime exceptions, and configuration errors in {s_name}.",
                ],
                [f"{s_name} feature development", f"{s_name} debugging, profiling, and CI/CD integration"],
                [
                    f"Independently delivers standard features in {s_name} adhering to code style, maintainability, and test coverage standards.",
                    f"Accurately isolates and resolves reproducible defects in {s_name} within agreed SLA limits.",
                ],
                f"Production pull requests, merged bug fixes, and continuous integration pipeline green builds for {s_name}.",
                {"title": f"Level 2 {s_name} Feature Implementation and Triage", "deliverable": f"Production-Ready Feature Pull Request and Test Coverage", "scenario": f"Develop and test a production feature in {s_name} with automated CI/CD validation."}
            ),
            3: (
                f"Autonomously architects, builds, and maintains end-to-end production systems, optimizes performance, and resolves non-trivial anomalies in {s_name} for {role}.",
                [
                    f"Design and deliver resilient, scalable software or system components utilizing {s_name}.",
                    f"Perform deep-dive performance profiling, concurrency optimization, and fault isolation in {s_name}.",
                ],
                [f"{s_name} production system design", f"Concurrency, latency optimization, and memory profiling"],
                [
                    f"Delivers robust, production-hardened deliverables in {s_name} meeting strict performance, security, and scalability benchmarks.",
                    f"Successfully resolves complex edge-case failures and production incidents in {s_name} with comprehensive root cause analysis.",
                ],
                f"Merged architectural pull requests, performance benchmark reports, and incident post-mortem documentation in {s_name}.",
                {"title": f"Level 3 {s_name} End-to-End System Delivery and Optimization", "deliverable": f"Scalable Production Component and Benchmark Analysis", "scenario": f"Architect and benchmark an end-to-end component in {s_name} achieving target latency and throughput thresholds."}
            ),
            4: (
                f"Leads technical design reviews, sets component architecture standards, diagnoses systemic distributed bottlenecks, and mentors engineering teams in {s_name}.",
                [
                    f"Architect distributed, fault-tolerant topologies and critical integration boundaries leveraging {s_name}.",
                    f"Establish team-wide coding benchmarks, conduct rigorous architectural reviews, and mentor engineers across projects.",
                ],
                [f"Distributed systems architecture in {s_name}", f"Fault tolerance, threat modeling, and team technical leadership"],
                [
                    f"Proven design of multi-component systems in {s_name} handling significant scale, failover, and security boundaries.",
                    f"Recognized technical authority driving engineering excellence and mentoring peer contributors in {s_name}.",
                ],
                f"Published Request for Comments (RFCs), system design documents, automated lint/security rules, and team mentorship records.",
                {"title": f"Level 4 {s_name} Distributed System Architecture and RFC", "deliverable": f"System Design Document (RFC) and Security Review for {s_name}", "scenario": f"Author an architectural RFC and lead a cross-team design review for a mission-critical distributed service in {s_name}."}
            ),
            5: (
                f"Defines enterprise technical paradigms, pioneers novel architectural patterns, evaluates emerging technologies, and standardizes engineering direction for {s_name}.",
                [
                    f"Formulate multi-year technology roadmaps, engineering governance, and foundational platforms centered on {s_name}.",
                    f"Resolve company-critical architectural bottlenecks, security vulnerabilities, and platform modernization initiatives.",
                ],
                [f"Enterprise architectural governance for {s_name}", f"Emerging paradigm evaluation and strategic technology roadmaps"],
                [
                    f"Successfully establishes company-wide engineering standards for {s_name} adopted across multiple independent engineering groups.",
                    f"Demonstrated transformative impact on system scalability, operational reliability, and engineering velocity with {s_name}.",
                ],
                f"Enterprise architecture blueprints, technology radars, open-source or patented contributions, and executive technical governance approvals.",
                {"title": f"Level 5 {s_name} Enterprise Platform Paradigm Blueprint", "deliverable": f"Enterprise Architecture Strategy Blueprint and Technical Standards", "scenario": f"Define and defend an enterprise-wide technology transition and standard architecture blueprint for {s_name}."}
            ),
        }

    desc, outcomes, concepts, criteria, evidence, practical = descriptors[lvl]
    return {
        "title": title,
        "expected_performance": desc,
        "assessment_criteria": criteria,
        "learning_outcomes": outcomes,
        "concepts_and_subskills": concepts,
        "evidence_of_proficiency": evidence,
        "practical_exercises": [practical],
    }

_SENIORITY_MAP: dict[str, str] = {
    "fresher": "FRESHER",
    "entry": "FRESHER",
    "junior": "JUNIOR",
    "mid": "MID",
    "senior": "SENIOR",
    "lead": "LEAD",
    "staff": "STAFF",
    "principal": "PRINCIPAL",
    "executive": "EXECUTIVE",
}


class AIPersistenceService:
    """Centralized, provider-independent persistence service for AI-generated knowledge."""

    @staticmethod
    def persist_framework_artifacts(
        db: Session,
        *,
        framework_pixel_id: str,
        canonical_role: str,
        resolved_canonical_id: str | None,
        cleaned_role: str,
        resolved_domain: str,
        resolved_industry: str,
        geo: str,
        resolved_experience: str,
        resolved_seniority: str,
        obs_start: date,
        obs_end: date,
        source_mode: str,
        created_by_user_id: int | None,
        company_scope: str | None,
        actor: Any,
        validated_rows: list[dict[str, Any]],
        response_payload: dict[str, Any],
        role_description: str = "",
        responsibilities: list[dict[str, Any]] | None = None,
        aliases: list[str] | None = None,
    ) -> str | None:
        """Atomically persist validated AI-generated knowledge into PostgreSQL.
        
        Guarantees that:
        1. OpenRouter, Ollama, and OpenAI results follow the exact same persistence pipeline.
        2. Relational tables (skills, competencies, resources, aliases, drafts, frameworks) are populated.
        3. Provider provenance ('openrouter', model name, generation timestamp, fallback reason, tenant scope)
           is recorded in generated_frameworks and audit history.
        4. No partial records remain on failure (automatic rollback).
        """
        try:
            tenant_id = company_scope if company_scope not in ("__PUBLIC_CATALOG__", "__UNASSIGNED__") else None
            # 1. Canonical role & abbreviation mapping
            if not resolved_canonical_id:
                existing_c = db.execute(
                    select(RoleAbbreviationMapping).where(
                        func.lower(RoleAbbreviationMapping.canonical_title) == canonical_role.lower()
                    )
                ).scalars().first()
                if existing_c:
                    resolved_canonical_id = existing_c.canonical_role_id
                else:
                    resolved_canonical_id = f"CAN-ROLE-{uuid.uuid4().hex[:8].upper()}"
                    db.add(
                        RoleAbbreviationMapping(
                            canonical_role_id=resolved_canonical_id,
                            canonical_title=canonical_role,
                            abbreviation=canonical_role[:10].upper(),
                            display_abbreviation=canonical_role[:10].upper(),
                            domain=resolved_domain,
                            industry=resolved_industry,
                            seniority=resolved_seniority or "Mid-level",
                            pathway_type="individual_contributor",
                            is_active=False,
                        )
                    )
                    db.flush()

            # Workbook identities may be backed by job_roles instead of the abbreviation registry.
            registry_id = db.scalar(select(RoleAbbreviationMapping.id).where(
                RoleAbbreviationMapping.canonical_role_id == resolved_canonical_id
            ))
            if registry_id is not None:
                # 1b. Seniority Level
                sen_code = "MID"
                for k, v in _SENIORITY_MAP.items():
                    if k in (resolved_seniority or "").lower():
                        sen_code = v
                        break
                if not db.get(RoleSeniority, resolved_canonical_id):
                    db.add(
                        RoleSeniority(
                            canonical_role_id=resolved_canonical_id,
                            seniority_code=sen_code,
                            role_family=resolved_domain,
                        )
                    )

                # 1c. Aliases
                alias_candidates = {cleaned_role.strip().lower(), canonical_role.strip().lower()}
                if aliases:
                    for a in aliases:
                        if a and str(a).strip():
                            alias_candidates.add(str(a).strip().lower())
                for a_norm in alias_candidates:
                    if not db.execute(
                        select(RoleAlias).where(
                            RoleAlias.normalized_alias == a_norm,
                            RoleAlias.canonical_role_id == resolved_canonical_id,
                        )
                    ).scalars().first():
                        db.add(
                            RoleAlias(
                                normalized_alias=a_norm,
                                canonical_role_id=resolved_canonical_id,
                                is_active=False,
                            )
                        )

            # 2. Reusing or creating Skills with name deduplication
            for row in validated_rows:
                s_name = row["skill_name"].strip()
                existing_s = db.execute(
                    select(Skill)
                    .outerjoin(SkillLibraryMetadata, SkillLibraryMetadata.skill_id == Skill.id)
                    .where(
                        func.lower(Skill.name) == s_name.lower(),
                        or_(SkillLibraryMetadata.company_id.is_(None), SkillLibraryMetadata.company_id == tenant_id),
                    )
                    .order_by(SkillLibraryMetadata.company_id.asc().nulls_first(), Skill.id)
                ).scalars().first()
                if existing_s:
                    s_id = existing_s.id
                    row["skill_id"] = s_id
                else:
                    s_id = f"SKL-{uuid.uuid4().hex[:8].upper()}"
                    row["skill_id"] = s_id
                    category = row.get("skill_category") or "Technical Methods"
                    category_slug = db.scalar(select(Category.slug).where(
                        func.lower(Category.name) == category.lower()
                    ).order_by(Category.slug))
                    if not category_slug:
                        category_slug = re.sub(r"[^a-z0-9]+", "-", category.lower()).strip("-") or "uncategorized"
                        if not db.get(Category, category_slug):
                            db.add(Category(
                                slug=category_slug,
                                name=category,
                                description="Category supplied with validated generated skill content.",
                            ))
                            db.flush()
                    db.add(
                        Skill(
                            id=s_id,
                            name=s_name,
                            category=category,
                            category_slug=category_slug,
                            definition=row.get("definition") or f"Core occupational competency in {s_name}.",
                            skill_type=row.get("skill_type") or "Technical Methods",
                            version_id=1,
                        )
                    )
                    db.flush()
                    if tenant_id:
                        if not db.execute(select(SkillLibraryMetadata).where(SkillLibraryMetadata.skill_id == s_id)).scalars().first():
                            db.add(
                                SkillLibraryMetadata(
                                    skill_id=s_id,
                                    company_id=tenant_id,
                                )
                            )

                # 3. L1-L5 Proficiency Requirements & Descriptors & Practical Assessment Criteria
                existing_comps = db.execute(
                    select(SkillLevelCompetency).where(SkillLevelCompetency.skill_id == s_id)
                ).scalars().all()
                if not existing_comps:
                    for lvl in range(1, 6):
                        details = _generate_skill_level_details(
                            s_name,
                            canonical_role,
                            lvl,
                            category=row.get("skill_category"),
                            domain=resolved_domain,
                            seniority=resolved_seniority,
                        )
                        db.add(
                            SkillLevelCompetency(
                                skill_id=s_id,
                                level=lvl,
                                learning_outcomes=details["learning_outcomes"],
                                concepts_and_subskills=details["concepts_and_subskills"],
                                practical_exercises=details.get("practical_exercises") or [{"title": f"Level {lvl} Practical Assessment", "description": f"Applied assessment scenario for {s_name} in {canonical_role}."}],
                                expected_performance=details["expected_performance"],
                                assessment_criteria=details["assessment_criteria"],
                                evidence_of_proficiency=details["evidence_of_proficiency"],
                                estimated_learning_hours=10.0 * lvl,
                            )
                        )

                # 4. Learning Recommendations & Roadmaps
                existing_res = db.execute(
                    select(LearningResource).where(LearningResource.skill_id == s_id)
                ).scalars().first()
                if not existing_res:
                    db.add(
                        LearningResource(
                            resource_uid=f"RES-{uuid.uuid4().hex[:8].upper()}",
                            title=f"Practical Mastery: {s_name}",
                            resource_type="course",
                            url=None,
                            provider="AI Suggested (Unverified)",
                            skill_id=s_id,
                            skill_name=s_name,
                            target_level=int(row["required_proficiency"]),
                            estimated_minutes=120,
                            difficulty="intermediate",
                            is_official=False,
                        )
                    )

            # 5. Role Responsibilities
            matching_job_role = db.scalar(select(JobRole).where(
                func.lower(JobRole.job_title) == canonical_role.lower(),
                JobRole.company_id == tenant_id,
            ).order_by(JobRole.id)) if tenant_id and responsibilities else None
            if matching_job_role:
                for idx, r in enumerate(responsibilities):
                    r_uid = f"RESP-{matching_job_role.id}-{idx+1:03d}"
                    if not db.execute(select(RoleResponsibility).where(RoleResponsibility.responsibility_uid == r_uid)).scalars().first():
                        db.add(
                            RoleResponsibility(
                                responsibility_uid=r_uid,
                                role_id=matching_job_role.id,
                                company_id=matching_job_role.company_id,
                                function_name=r.get("function_name", resolved_domain),
                                task_statement=r.get("task_statement", f"Core responsibility for {canonical_role}."),
                                source="ai_generated",
                            )
                        )

            # 6. Governance Framework Draft (status="DRAFT" enforces maker-checker review)
            existing_draft = db.execute(
                select(FrameworkDraft).where(FrameworkDraft.pixel_id == framework_pixel_id)
            ).scalars().first()
            if not existing_draft:
                db.add(
                    FrameworkDraft(
                        pixel_id=framework_pixel_id,
                        role_id=resolved_canonical_id,
                        company_id=company_scope if company_scope not in ("__PUBLIC_CATALOG__", "__UNASSIGNED__") else None,
                        version=1,
                        author_id=created_by_user_id,
                        author_name=actor.full_name if actor else "AI Engine",
                        draft_payload=response_payload,
                        status="DRAFT",
                    )
                )

            # 7. GeneratedFramework Snapshot & ValidatedRoleSkills
            existing_gf = db.execute(
                select(GeneratedFramework).where(GeneratedFramework.pixel_id == framework_pixel_id)
            ).scalar_one_or_none()
            if existing_gf is None:
                # Ensure provenance contains complete required fields
                prov = dict(response_payload.get("provenance") or {})
                prov.setdefault("generation_timestamp", datetime.now(timezone.utc).isoformat())
                prov.setdefault("validation_status", "Needs Review")
                prov["organization_scope"] = tenant_id
                response_payload["provenance"] = prov

                db.add(
                    GeneratedFramework(
                        pixel_id=framework_pixel_id,
                        canonical_role_id=resolved_canonical_id,
                        role_name=canonical_role,
                        domain=resolved_domain,
                        industry=resolved_industry,
                        geography=geo,
                        observation_start=obs_start,
                        observation_end=obs_end,
                        approval_id=None,
                        source_mode=source_mode,
                        created_by_user_id=created_by_user_id,
                        response_json=response_payload,
                    )
                )
                db.flush()

                provider_name = prov.get("provider", "ai").lower()
                source_label = "OpenRouter" if provider_name == "openrouter" else ("Ollama" if provider_name == "ollama" else "AI")

                for row in validated_rows:
                    db.add(
                        ValidatedRoleSkill(
                            framework_pixel_id=framework_pixel_id,
                            skill_id=row["skill_id"],
                            pixel_id=row["pixel_id"],
                            role_name=row["role_name"],
                            experience_level=resolved_experience,
                            skill_name=row["skill_name"],
                            skill_category=row["skill_category"],
                            skill_type=row.get("skill_type") or "Role-Specific",
                            skill_level=row.get("skill_level") or row["required_level"],
                            required_proficiency=int(row["required_proficiency"]),
                            source_type=row.get("source_type") or source_label,
                            market_frequency=row.get("market_frequency"),
                            confidence_score=row.get("confidence_score"),
                            market_evidence=row.get("market_evidence") or [],
                            validation_status="Needs Review",
                        )
                    )

            # 8. Platform Audit Activity Stream Entry (sanitized, PII-free)
            prov_data = response_payload.get("provenance") or {}
            prov_name = str(prov_data.get("provider", source_mode)).lower()
            model_name = str(prov_data.get("model", "unknown"))
            fb_used = bool(prov_data.get("fallback_used", False))
            fb_reason = prov_data.get("fallback_reason")

            db.add(
                DataChangeHistory(
                    entity_table="generated_frameworks",
                    entity_id=framework_pixel_id,
                    change_type=f"ai_generate_{prov_name}",
                    actor_user_id=created_by_user_id,
                    after_json={
                        "framework_pixel_id": framework_pixel_id,
                        "canonical_role": canonical_role,
                        "canonical_role_id": resolved_canonical_id,
                        "domain": resolved_domain,
                        "industry": resolved_industry,
                        "skills_count": len(validated_rows),
                        "provider": prov_name,
                        "model": model_name,
                        "fallback_used": fb_used,
                        "fallback_reason": fb_reason,
                        "latency_ms": prov_data.get("latency_ms"),
                        "estimated_cost_usd": prov_data.get("estimated_cost_usd"),
                        "company_scope": company_scope,
                        "company_id": tenant_id,
                        "feature": "framework_generation",
                        "token_usage": {
                            key: sum(call[key] for call in prov.get("provider_calls", ()))
                            for key in ("input_tokens", "output_tokens", "total_tokens")
                        } if prov.get("provider_calls") else prov_data.get("token_usage"),
                        "persistence_status": "COMMITTED_POSTGRESQL",
                    },
                    reason=f"AI framework generated via {prov_name} ({model_name})"
                    + (f" [fallback from primary: {fb_reason}]" if fb_used and fb_reason else ""),
                )
            )

            # 9. Atomic Transaction Commit: committed before confirmation is returned
            db.commit()
            logger.info(
                "Successfully persisted AI framework artifacts for '%s' (pixel_id=%s, provider=%s, model=%s)",
                canonical_role,
                framework_pixel_id,
                prov_name,
                model_name,
            )
            return resolved_canonical_id
        except Exception as exc:
            db.rollback()
            logger.error("Failed to persist generated framework artifacts: %s", exc)
            raise
