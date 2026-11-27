"""Industry Taxonomy & Food Officer Specialization Engine.

Implements:
1. 14 Industry/Domain Specializations:
   - Manufacturing & Production
   - Food Processing & Manufacturing
   - Food Safety & Quality Assurance
   - Food Regulatory & Compliance
   - Agriculture & Food Technology
   - Supply Chain & Logistics
   - Pharmaceutical Manufacturing
   - Automotive & Mechanical Engineering
   - Electrical & Electronics Manufacturing
   - Chemical & Process Industries
   - Textile & Apparel Manufacturing
   - FMCG & Consumer Goods
   - Government & Public Administration
   - Environmental Health & Safety

2. 5 Food Officer Role Specializations:
   - Food Safety Officer — Inspection & Regulatory Compliance
   - Food Quality Control Officer — Manufacturing & QA
   - Food Production Officer — Manufacturing Operations
   - Food Technology Officer — Processing & Product Development
   - Food Procurement Officer — Supply Chain
"""

from __future__ import annotations

import re
from typing import Any
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import (
    DataChangeHistory,
    IndustryCompetencyVariation,
    RoleAbbreviationMapping,
    RoleAlias,
    RoleSeniority,
    SeniorityLevel,
    TaxonomyDomain,
    TaxonomyRole,
    TaxonomyTechStack,
    UniversalCareerLevel,
    UniversalDomain,
    UniversalIndustry,
    UniversalLearningStage,
    UniversalRole,
    UniversalSkill,
    UniversalSpecialization,
)


def _slugify(val: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", val.strip().lower()).strip("-")
    return slug or "item"


# ---------------------------------------------------------------------------
# 1. 14 INDUSTRY / DOMAIN SPECIALIZATIONS
# ---------------------------------------------------------------------------

INDUSTRY_SPECIALIZATIONS_14: list[dict[str, Any]] = [
    {
        "name": "Manufacturing & Production",
        "slug": "manufacturing-production",
        "category": "Industrial Operations",
        "description": "Continuous and discrete plant manufacturing, assembly line engineering, OEE optimization, and industrial automation.",
        "icon": "factory",
    },
    {
        "name": "Food Processing & Manufacturing",
        "slug": "food-processing-manufacturing",
        "category": "Food & Beverage",
        "description": "Thermal food preservation, extrusion, aseptic filling, pasteurization, and commercial food production lines.",
        "icon": "utensils",
    },
    {
        "name": "Food Safety & Quality Assurance",
        "slug": "food-safety-quality-assurance",
        "category": "Food & Beverage",
        "description": "HACCP hazard controls, microbiological food testing, GMP audits, organoleptic analysis, and quality standards.",
        "icon": "shield-check",
    },
    {
        "name": "Food Regulatory & Compliance",
        "slug": "food-regulatory-compliance",
        "category": "Food & Beverage",
        "description": "Statutory food law enforcement, FSSAI/FDA inspections, allergen declarations, labeling standards, and recalls.",
        "icon": "scale",
    },
    {
        "name": "Agriculture & Food Technology",
        "slug": "agriculture-food-technology",
        "category": "Agriculture & Science",
        "description": "Agronomy, post-harvest engineering, functional ingredient chemistry, recipe formulation (NPD), and food science.",
        "icon": "sprout",
    },
    {
        "name": "Supply Chain & Logistics",
        "slug": "supply-chain-logistics",
        "category": "Supply Chain & Operations",
        "description": "Multi-modal freight forwarding, temperature-controlled cold chain, inventory FEFO management, and vendor procurement.",
        "icon": "truck",
    },
    {
        "name": "Pharmaceutical Manufacturing",
        "slug": "pharmaceutical-manufacturing",
        "category": "Healthcare & Life Sciences",
        "description": "cGMP cleanrooms, API synthesis, sterile injectable formulation, validation master plans, and pharmacopeial compliance.",
        "icon": "pill",
    },
    {
        "name": "Automotive & Mechanical Engineering",
        "slug": "automotive-mechanical-engineering",
        "category": "Engineering & Automotive",
        "description": "Powertrain dynamics, CAD/CAM mechanical tooling, vehicle aerodynamics, chassis systems, and precision machining.",
        "icon": "cog",
    },
    {
        "name": "Electrical & Electronics Manufacturing",
        "slug": "electrical-electronics-manufacturing",
        "category": "High-Tech Manufacturing",
        "description": "SMT PCB assembly, semiconductor fabrication, power electronics, embedded firmware testing, and electrical wiring.",
        "icon": "cpu",
    },
    {
        "name": "Chemical & Process Industries",
        "slug": "chemical-process-industries",
        "category": "Process Chemistry",
        "description": "Chemical reaction engineering, distillation columns, petrochemical refining, hazardous material handling, and safety valves.",
        "icon": "flask",
    },
    {
        "name": "Textile & Apparel Manufacturing",
        "slug": "textile-apparel-manufacturing",
        "category": "Consumer Goods & Apparel",
        "description": "Yarn spinning, automated loom weaving, wet chemical dyeing, garment stitching automation, and fabric tensile testing.",
        "icon": "scissors",
    },
    {
        "name": "FMCG & Consumer Goods",
        "slug": "fmcg-consumer-goods",
        "category": "Consumer Goods",
        "description": "High-velocity consumer packaged goods, brand packaging engineering, distribution trade channels, and FMCG brand growth.",
        "icon": "shopping-bag",
    },
    {
        "name": "Government & Public Administration",
        "slug": "government-public-administration",
        "category": "Public Sector",
        "description": "Municipal governance, statutory public health enforcement, policy execution, e-governance, and civil services administration.",
        "icon": "landmark",
    },
    {
        "name": "Environmental Health & Safety",
        "slug": "environmental-health-safety",
        "category": "Safety & Environment",
        "description": "OSHA occupational health standards, industrial effluent treatment (ETP), air emission monitoring, and hazard mitigation.",
        "icon": "leaf",
    },
]


# ---------------------------------------------------------------------------
# 2. 5 FOOD OFFICER CANONICAL ROLES
# ---------------------------------------------------------------------------

FOOD_OFFICER_ROLES_5: list[dict[str, Any]] = [
    {
        "canonical_role_id": "CAN-FOOD-FSO",
        "canonical_title": "Food Safety Officer",
        "display_title": "Food Safety Officer (Inspection & Regulatory Compliance)",
        "display_abbreviation": "FSO",
        "abbreviation": "fso",
        "domain": "Food Regulatory & Compliance",
        "industry": "Food Safety & Quality Assurance",
        "role_family": "Food Safety & Inspection",
        "pathway_type": "individual_contributor",
        "seniority": "Mid-level",
        "disambiguation_hint": "Inspection & Regulatory Compliance: FSSAI/FDA audit, hygiene standards, statutory inspection & HACCP compliance",
        "aliases_json": [
            "food officer",
            "fso",
            "food safety officer",
            "food safety inspector",
            "food inspector",
            "food safety auditor",
            "regulatory food officer",
            "food safety & compliance officer",
        ],
        "description": "Enforces statutory food safety laws, conducts hygiene audits across food establishments, verifies HACCP critical control points, and manages regulatory compliance and product recall procedures.",
        "key_tools": [
            "HACCP Plans",
            "ISO 22000 / FSSC 22000",
            "FSSAI Compliance Portal (FoSCoS)",
            "FDA FSMA CFR 117",
            "ATP Bioluminescence Swab Meters",
            "Digital Temperature Dataloggers",
            "Audit Checklists",
            "LIMS",
        ],
        "responsibilities": [
            "Conduct unannounced and scheduled statutory hygiene inspections of food processing, packaging, and retail facilities.",
            "Verify Critical Control Points (CCPs) in manufacturing HACCP plans to prevent biological, chemical, physical, and allergen hazards.",
            "Enforce national and international food standards (FSSAI, FDA FSMA, Codex Alimentarius, ISO 22000).",
            "Collect official food samples using aseptic protocols for accredited laboratory microbiological and chemical testing.",
            "Issue statutory non-conformance notices, review CAPA submissions, and lead emergency product recall operations.",
        ],
        "specialization": {
            "name": "Inspection & Regulatory Compliance",
            "slug": "fso-inspection-regulatory",
            "badge": "Regulatory Authority",
            "description": "Statutory auditing, food facility licensing, hygiene rating inspections, and recall governance.",
            "key_technologies": ["HACCP", "ISO 22000", "FSSAI FoSCoS", "FDA FSMA", "ATP Swab Systems", "CAPA Management"],
        },
        "career_levels": [
            {
                "level_number": 2,
                "level_name": "Fresher / Junior",
                "title": "Junior Food Safety Inspector",
                "typical_years_range": "0 – 2 Years",
                "responsibilities": [
                    "Perform routine pre-operational sanitation walkthroughs",
                    "Collect surface ATP swab samples and record readings",
                    "Verify daily temperature and calibration logs",
                ],
                "decision_making": "Guided inspection following standard statutory checklist templates.",
                "practical_examples": ["Execute 10 environmental ATP swab checks on conveyor contact surfaces."],
                "qualifications": ["Bachelor's in Food Science, Microbiology, Chemistry, or Food Technology."],
                "certifications": ["FSSAI Food Safety Training and Certification (FoSTaC) - Basic"],
                "tools": ["ATP Swab Meter", "Thermocouple Probe", "Digital Inspection Tablet"],
                "progression_requirements": ["Demonstrate independent routine facility inspection and violation reporting."],
                "assessment_criteria": ["Aseptic sampling technique, accurate documentation, and knowledge of CCP thresholds."],
            },
            {
                "level_number": 4,
                "level_name": "Mid-Level",
                "title": "Food Safety Officer",
                "typical_years_range": "2 – 6 Years",
                "responsibilities": [
                    "Lead comprehensive statutory food safety and hygiene audits",
                    "Validate plant HACCP plans and allergen management protocols",
                    "Issue and follow up on Corrective Action Preventive Action (CAPA) orders",
                ],
                "decision_making": "Independent statutory authority to issue improvement notices or recommend line suspension.",
                "practical_examples": ["Lead full-day HACCP validation audit of thermal pasteurization and canning lines."],
                "qualifications": ["Master's or Bachelor's in Food Science, Dairy Technology, or related discipline."],
                "certifications": ["ISO 22000 / FSSC 22000 Lead Auditor, PCQI (Preventive Controls Qualified Individual)"],
                "tools": ["FoSCoS Portal", "HACCP Validation Models", "LIMS", "Audit Software"],
                "progression_requirements": ["Supervise junior inspectors, manage complex regulatory inquiries, and lead mock recalls."],
                "assessment_criteria": ["Audit rigor, evidence synthesis, legal defensibility of notices, and root-cause verification."],
            },
            {
                "level_number": 5,
                "level_name": "Senior",
                "title": "Senior Food Safety Auditor & Compliance Lead",
                "typical_years_range": "6 – 12 Years",
                "responsibilities": [
                    "Govern enterprise Food Safety Management Systems (FSMS) across multi-facility footprints",
                    "Liaise with national food regulators, ministries of health, and trade bodies",
                    "Direct emergency crisis response teams during potential contamination or recall incidents",
                ],
                "decision_making": "Enterprise-level executive authority over food safety policy, plant clearances, and recalls.",
                "practical_examples": ["Direct 2-hour end-to-end mock recall spanning 50 regional distribution hubs."],
                "qualifications": ["Extensive regulatory audit leadership and postgraduate credentials."],
                "certifications": ["GFSI Benchmark Auditor, Lead Assessor ISO 17020 / ISO 22000"],
                "tools": ["Enterprise Risk Dashboard", "National Regulatory Portals", "Global Recall Platforms"],
                "progression_requirements": ["Represent organization at regulatory hearings and establish regional food safety benchmarks."],
                "assessment_criteria": ["Zero critical regulatory sanctions, swift recall containment, and FSMS maturity index."],
            },
        ],
        "skills": [
            {
                "skill_uid": "SKL-FOOD-001",
                "name": "HACCP & Critical Control Point (CCP) Management",
                "category": "Food Safety & Compliance",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Design, validate, and verify HACCP plans, identifying biological, chemical, physical, and allergen hazards and critical limits.",
                "proficiency_description": "Validate critical control limits, lead hazard identification across complex processing steps, and verify corrective action efficacy.",
                "prerequisites": ["Food Microbiology Fundamentals", "Principles of Food Sanitation"],
                "related_skills": ["Sanitation SOPs & Hygiene Auditing", "Allergen Control & Cross-Contamination Prevention"],
                "practical_task": "Formulate a complete 7-principle HACCP study for a continuous thermal processing line with validated critical limits.",
                "assessment_method": "HACCP Plan Technical Defense & Simulated Critical Limit Deviation Scenario.",
                "project_or_work_evidence": "Validated HACCP Hazard Analysis Matrix and Annual Verification Audit Report.",
                "source_reference": "Codex Alimentarius General Principles of Food Hygiene (CXC 1-1969 / 2020 Rev)",
            },
            {
                "skill_uid": "SKL-FOOD-002",
                "name": "Food Law & Statutory Regulatory Compliance",
                "category": "Regulatory Compliance",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Interpret, apply, and audit compliance against national and international food legislation (FSSAI, FDA, EU Food Law).",
                "proficiency_description": "Manage statutory inspections, address regulatory notices/show-cause queries, and ensure 100% legal compliance across operations.",
                "prerequisites": ["HACCP & Critical Control Point (CCP) Management"],
                "related_skills": ["Food Traceability & Product Recall Operations"],
                "practical_task": "Draft a legally compliant technical response to a statutory show-cause notice regarding nutrient labeling variance.",
                "assessment_method": "Regulatory Dossier Review & Mock Statutory Inspection Defense.",
                "project_or_work_evidence": "Approved Regulatory Inspection Audit Dossier with Zero Unresolved Statutory Infractions.",
                "source_reference": "Food Safety and Standards Act / FDA 21 CFR Part 117",
            },
            {
                "skill_uid": "SKL-FOOD-003",
                "name": "Sanitation SOPs & Hygiene Auditing",
                "category": "Operations & Hygiene",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Formulate and audit Sanitation Standard Operating Procedures (SSOPs), Clean-In-Place (CIP), and environmental pathogen monitoring.",
                "proficiency_description": "Design plant-wide environmental monitoring programs (EMP) and eradicate persistent biofilm and pathogen harborages.",
                "prerequisites": ["Food Microbiology Fundamentals"],
                "related_skills": ["HACCP & Critical Control Point (CCP) Management"],
                "practical_task": "Design an environmental pathogen monitoring zone map (Zones 1-4) with swab frequencies and action limits.",
                "assessment_method": "Hygiene Audit Walkthrough & EMP Trend Evaluation.",
                "project_or_work_evidence": "Comprehensive Environmental Monitoring Plan and Verified Swab Audit Log.",
                "source_reference": "ISO 22002-1 Prerequisite Programmes on Food Safety",
            },
            {
                "skill_uid": "SKL-FOOD-004",
                "name": "Allergen Control & Cross-Contamination Prevention",
                "category": "Food Safety & Compliance",
                "is_mandatory": "Mandatory",
                "proficiency_level": 3,
                "definition": "Implement segregation, validated cleaning, and labeling control measures for major food allergens.",
                "proficiency_description": "Verify allergen changeover cleaning using lateral flow test kits, assess cross-contact risks, and validate zero carryover.",
                "prerequisites": ["Sanitation SOPs & Hygiene Auditing"],
                "related_skills": ["Food Law & Statutory Regulatory Compliance"],
                "practical_task": "Execute an allergen changeover validation swab protocol and verify zero protein carryover on product contact surfaces.",
                "assessment_method": "Allergen Validation Assay Execution & Matrix Audit.",
                "project_or_work_evidence": "Signed Allergen Changeover Validation Protocol and Risk Assessment Matrix.",
                "source_reference": "Codex Code of Practice on Food Allergen Management (CXC 80-2020)",
            },
            {
                "skill_uid": "SKL-FOOD-005",
                "name": "Food Traceability & Product Recall Operations",
                "category": "Supply Chain & Compliance",
                "is_mandatory": "Mandatory",
                "proficiency_level": 3,
                "definition": "Maintain backward and forward lot traceability across farm-to-fork supply chains and execute mock recalls within 2 hours.",
                "proficiency_description": "Execute mass-balance reconciliation audits, trace 100% of suspect product lots within 2 hours, and coordinate regulatory communications.",
                "prerequisites": ["Food Law & Statutory Regulatory Compliance"],
                "related_skills": ["HACCP & Critical Control Point (CCP) Management"],
                "practical_task": "Conduct a 2-hour unannounced mock recall drill tracing 500 cases of distributed product through warehouse lots.",
                "assessment_method": "Timed Recall Simulation & Mass Balance Reconciliation Audit.",
                "project_or_work_evidence": "Mock Recall Execution Summary with 100.0% Mass-Balance Accounting within 120 Minutes.",
                "source_reference": "ISO 22005 Traceability in the Feed and Food Chain",
            },
            {
                "skill_uid": "SKL-FOOD-006",
                "name": "Audit Documentation & Non-Conformance Reporting",
                "category": "Quality Assurance",
                "is_mandatory": "Preferred",
                "proficiency_level": 3,
                "definition": "Document objective audit evidence, issue Corrective and Preventive Action (CAPA) requests, and verify root-cause closure.",
                "proficiency_description": "Facilitate 5-Why and Ishikawa root-cause investigations for repeat audit findings and verify permanent corrective closure.",
                "prerequisites": ["HACCP & Critical Control Point (CCP) Management"],
                "related_skills": ["Sanitation SOPs & Hygiene Auditing"],
                "practical_task": "Complete an incident investigation report utilizing 5-Why methodology for an environmental pathogen finding.",
                "assessment_method": "CAPA Portfolio Review & Root Cause Verification.",
                "project_or_work_evidence": "Documented Root-Cause Investigation Report with Verified Corrective Action Validation.",
                "source_reference": "ISO 19011 Guidelines for Auditing Management Systems",
            },
        ],
        "learning_stages": [
            {
                "stage_number": 1,
                "title": "Food Microbiology, Pathogen Vectors & Hygiene Fundamentals",
                "estimated_hours": 40,
                "topics_json": ["Bacterial growth curves", "Salmonella & Listeria vectors", "Personal hygiene SOPs", "Chemical sanitizers"],
                "completion_criteria_json": ["Pass microbiological identification exam", "Demonstrate aseptic surface swab technique"],
            },
            {
                "stage_number": 2,
                "title": "HACCP Hazard Analysis, CCP Critical Limits & SSOP Enforcement",
                "estimated_hours": 50,
                "topics_json": ["7 HACCP principles", "Hazard identification matrix", "Critical limit validation", "Deviation management"],
                "completion_criteria_json": ["Construct approved HACCP flow chart", "Document CCP corrective actions with zero errors"],
            },
            {
                "stage_number": 3,
                "title": "Statutory Auditing, CAPA Investigations & Global Export Standards",
                "estimated_hours": 60,
                "topics_json": ["FSSAI FoSCoS portal", "FDA CFR 117 rules", "5-Why root cause analysis", "Mock recall execution"],
                "completion_criteria_json": ["Lead simulated statutory inspection", "Execute 2-hour mass-balance mock recall"],
            },
        ],
    },
    {
        "canonical_role_id": "CAN-FOOD-FQCO",
        "canonical_title": "Food Quality Control Officer",
        "display_title": "Food Quality Control Officer (Manufacturing & QA)",
        "display_abbreviation": "FQCO",
        "abbreviation": "fqco",
        "domain": "Food Safety & Quality Assurance",
        "industry": "Food Processing & Manufacturing",
        "role_family": "Quality Assurance & Testing",
        "pathway_type": "individual_contributor",
        "seniority": "Mid-level",
        "disambiguation_hint": "Manufacturing & QA: Batch sampling, QA laboratory testing, GMP verification, microbiological assays & sensory evaluation",
        "aliases_json": [
            "food officer",
            "fqco",
            "food quality control officer",
            "food qc officer",
            "food qa officer",
            "food quality assurance officer",
            "food qc analyst",
            "food laboratory quality officer",
        ],
        "description": "Oversees factory laboratory analytical testing, in-process quality control, microbiological plating, GMP verification, sensory analysis, and out-of-specification batch disposition.",
        "key_tools": [
            "LIMS",
            "Spectrophotometer",
            "Digital Refractometer (Brix)",
            "Moisture Analyzer",
            "pH Meter",
            "Texture Analyzer",
            "Autoclave & Incubators",
            "HPLC / GC-MS",
        ],
        "responsibilities": [
            "Execute physical, chemical, and microbiological testing of raw ingredients, in-line products, and packaged goods.",
            "Enforce Good Manufacturing Practices (GMP) and Good Laboratory Practices (GLP) across factory production floors.",
            "Run Statistical Process Control (SPC) charting on key quality parameters (viscosity, brix, acidity, package weights).",
            "Convene and moderate organoleptic sensory evaluation panels to ensure flavor, texture, and appearance standards.",
            "Quarantine out-of-specification batches, investigate testing anomalies, and disposition release status.",
        ],
        "specialization": {
            "name": "Manufacturing & QA",
            "slug": "fqco-manufacturing-qa",
            "badge": "Plant QA Operations",
            "description": "Production line testing, laboratory analytical assays, sensory profiling, and SPC metrics.",
            "key_technologies": ["LIMS", "SPC Control Charts", "Spectrophotometry", "GLP / GMP", "Sensory Panels", "HPLC"],
        },
        "career_levels": [
            {
                "level_number": 2,
                "level_name": "Fresher / Junior",
                "title": "Associate QC Chemist / Lab Analyst",
                "typical_years_range": "0 – 2 Years",
                "responsibilities": [
                    "Perform standard titrations, moisture checks, and Brix readings",
                    "Pour agar plates and inoculate microbiological dilution tubes",
                    "Enter laboratory test values into digital record sheets",
                ],
                "decision_making": "Follows standard testing SOPs under the guidance of the QC Lead.",
                "practical_examples": ["Run 20 batch Brix and pH readings following laboratory calibration SOPs."],
                "qualifications": ["Bachelor's in Chemistry, Biochemistry, Microbiology, or Food Science."],
                "certifications": ["GLP Certificate, Basic Food Microbiology Testing"],
                "tools": ["Digital pH Meter", "Refractometer", "Analytical Balance"],
                "progression_requirements": ["Demonstrate proficiency on spectrophotometer calibration and microbiological count validation."],
                "assessment_criteria": ["Pipetting precision, analytical repeatability, and error-free lab notebook maintenance."],
            },
            {
                "level_number": 4,
                "level_name": "Mid-Level",
                "title": "Food Quality Control Officer",
                "typical_years_range": "2 – 6 Years",
                "responsibilities": [
                    "Authorize batch release and issue Certificates of Analysis (CoA)",
                    "Maintain statistical process control charts and flag trending variances",
                    "Conduct OOS investigations and coordinate quarantine dispositions",
                ],
                "decision_making": "Independent batch release authority and quarantine disposition power.",
                "practical_examples": ["Isolate out-of-spec lot, conduct 5-Why laboratory investigation, and prevent shipment."],
                "qualifications": ["Bachelor's or Master's in Food Science, Chemistry, or Analytical Chemistry."],
                "certifications": ["Certified Quality Technician (ASQ CQT) or Six Sigma Green Belt"],
                "tools": ["LIMS", "Minitab / SPC Software", "HPLC", "Sensory Panel Suite"],
                "progression_requirements": ["Implement inline testing automation and optimize test cycle times by >20%."],
                "assessment_criteria": ["Defect catch rate, laboratory turnaround time, and OOS investigation thoroughness."],
            },
            {
                "level_number": 5,
                "level_name": "Senior",
                "title": "Quality Control Laboratory Manager",
                "typical_years_range": "6 – 12 Years",
                "responsibilities": [
                    "Direct ISO 17025 accredited central laboratory operations",
                    "Lead corporate QA governance across manufacturing facilities",
                    "Validate next-generation rapid pathogen detection platforms",
                ],
                "decision_making": "Executive authority on corporate quality standards, vendor approval, and testing investments.",
                "practical_examples": ["Achieve ISO 17025 laboratory accreditation renewal with zero major non-conformances."],
                "qualifications": ["Postgraduate degree in Food Science, Chemistry, or QA Engineering."],
                "certifications": ["Certified Manager of Quality/Organizational Excellence (ASQ CMQ/OE)"],
                "tools": ["Enterprise LIMS", "Advanced Spectroscopy", "Corporate Quality Scorecard"],
                "progression_requirements": ["Mentor junior chemists and drive multi-plant quality standardization."],
                "assessment_criteria": ["Zero consumer quality escapes, lab accreditation standing, and analytical accuracy."],
            },
        ],
        "skills": [
            {
                "skill_uid": "SKL-FOOD-007",
                "name": "Microbiological & Chemical Food Testing",
                "category": "Laboratory Analysis",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Execute aerobic plate counts, coliform/E. coli detection, yeast/mold assays, moisture, ash, and fat determinations.",
                "proficiency_description": "Validate analytical test methods, operate spectrophotometers and chromatographic equipment, and calibrate lab instruments.",
                "prerequisites": ["Food Microbiology Fundamentals", "General Chemistry Lab Safety"],
                "related_skills": ["Good Manufacturing Practices (GMP) & GLP Enforcement", "Statistical Process Control (SPC) & Quality Metrics"],
                "practical_task": "Perform serial dilutions, colony enumeration, and proximate composition tests on 5 finished food samples.",
                "assessment_method": "Laboratory Practical Exam & Analytical Proficiency Test Verification.",
                "project_or_work_evidence": "Signed Laboratory Analysis Certificates and Instrument Calibration Records.",
                "source_reference": "AOAC Official Methods of Analysis / ISO 4833-1 Microbiology of Food Chain",
            },
            {
                "skill_uid": "SKL-FOOD-008",
                "name": "Good Manufacturing Practices (GMP) & GLP Enforcement",
                "category": "Quality Assurance",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Enforce sanitation, cross-contamination barrier discipline, documentation hygiene, and calibration routines.",
                "proficiency_description": "Design GMP training modules, lead line clearance verification audits, and eliminate chronic compliance defects.",
                "prerequisites": ["Food Safety Fundamentals"],
                "related_skills": ["Microbiological & Chemical Food Testing"],
                "practical_task": "Execute a pre-operational line clearance audit across blending and packaging zones before product startup.",
                "assessment_method": "Line Clearance Walkthrough Audit & Observation Log.",
                "project_or_work_evidence": "Monthly Plant GMP Inspection Scorecard and Corrective Action Verification Log.",
                "source_reference": "WHO Good Manufacturing Practices / FDA 21 CFR Part 110/117",
            },
            {
                "skill_uid": "SKL-FOOD-009",
                "name": "Statistical Process Control (SPC) & Quality Metrics",
                "category": "Process Quality",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Apply X-bar and R charts, Cp/Cpk process capability studies, and statistical sampling plans (ANSI/ASQ Z1.4).",
                "proficiency_description": "Calculate standard deviation and Cp/Cpk indices, detect process drift before defects occur, and optimize sampling plans.",
                "prerequisites": ["Basic Industrial Statistics"],
                "related_skills": ["Microbiological & Chemical Food Testing"],
                "practical_task": "Construct X-bar and R control charts for fill weights from 100 consecutive production batches and compute Cp/Cpk.",
                "assessment_method": "SPC Control Chart Interpretation & Process Capability Calculation.",
                "project_or_work_evidence": "Process Capability Study Report demonstrating Cp/Cpk > 1.33 for critical parameters.",
                "source_reference": "ISO 2859-1 Sampling Procedures / AIAG Statistical Process Control",
            },
            {
                "skill_uid": "SKL-FOOD-010",
                "name": "Sensory Evaluation & Organoleptic Testing",
                "category": "Product Quality",
                "is_mandatory": "Mandatory",
                "proficiency_level": 3,
                "definition": "Administer triangle tests, hedonic scaling, descriptive sensory profiling, and shelf-life sensory panels.",
                "proficiency_description": "Moderate sensory panel sessions, evaluate flavor degradation over shelf-life, and flag off-notes.",
                "prerequisites": ["Basic Food Chemistry"],
                "related_skills": ["Microbiological & Chemical Food Testing"],
                "practical_task": "Conduct a double-blind triangle sensory test with 12 panellists to detect flavor differences between ingredient suppliers.",
                "assessment_method": "Sensory Panel Moderation & Statistical Discrimination Analysis.",
                "project_or_work_evidence": "Sensory Profile Evaluation Report with Triangle Test Statistical Significance Output.",
                "source_reference": "ISO 8586 Sensory Analysis General Guidelines for Selection of Assessors",
            },
            {
                "skill_uid": "SKL-FOOD-011",
                "name": "Laboratory Information Management Systems (LIMS)",
                "category": "Tools & Data",
                "is_mandatory": "Preferred",
                "proficiency_level": 3,
                "definition": "Log sample batches, capture automated instrument data, manage Certificates of Analysis (CoA), and trend QC data.",
                "proficiency_description": "Authorize batch release in LIMS against technical specification ranges and issue automated digital CoAs.",
                "prerequisites": ["Microbiological & Chemical Food Testing"],
                "related_skills": ["Statistical Process Control (SPC) & Quality Metrics"],
                "practical_task": "Configure a finished product testing specification profile in LIMS with automated upper and lower control limits.",
                "assessment_method": "LIMS Administration & Batch Disposition Test.",
                "project_or_work_evidence": "Automated Certificate of Analysis (CoA) Generated Directly from LIMS Database.",
                "source_reference": "ASTM E1578 Standard Guide for Laboratory Information Management Systems",
            },
        ],
        "learning_stages": [
            {
                "stage_number": 1,
                "title": "Analytical Chemistry, Food Testing Assays & GLP Safety",
                "estimated_hours": 40,
                "topics_json": ["Titration & Proximate analysis", "Plate counts & dilution math", "Balance & pH calibration", "Laboratory safety"],
                "completion_criteria_json": ["Pass GLP compliance quiz", "Demonstrate accurate calibration of analytical balance and pH meter"],
            },
            {
                "stage_number": 2,
                "title": "SPC Process Capability, In-line QC & Sensory Panel Profiling",
                "estimated_hours": 50,
                "topics_json": ["X-bar / R control charts", "Cp/Cpk computation", "Sensory triangle tests", "Organoleptic scorecards"],
                "completion_criteria_json": ["Analyze sample data and detect non-random patterns", "Moderate simulated sensory panel"],
            },
            {
                "stage_number": 3,
                "title": "Out-of-Spec Investigations, LIMS Administration & GFSI Audit Leadership",
                "estimated_hours": 60,
                "topics_json": ["FDA OOS investigation protocol", "CAPA root cause analysis", "LIMS workflow authoring", "GFSI benchmark audit"],
                "completion_criteria_json": ["Author comprehensive OOS laboratory investigation report", "Demonstrate batch disposition in LIMS"],
            },
        ],
    },
    {
        "canonical_role_id": "CAN-FOOD-FPO",
        "canonical_title": "Food Production Officer",
        "display_title": "Food Production Officer (Manufacturing Operations)",
        "display_abbreviation": "FPO",
        "abbreviation": "fpo",
        "domain": "Manufacturing & Production",
        "industry": "Food Processing & Manufacturing",
        "role_family": "Production & Manufacturing Operations",
        "pathway_type": "individual_contributor",
        "seniority": "Mid-level",
        "disambiguation_hint": "Manufacturing Operations: Shift management, continuous processing lines, OEE optimization & food packaging operations",
        "aliases_json": [
            "food officer",
            "fpo",
            "food production officer",
            "food plant officer",
            "food manufacturing officer",
            "food production supervisor",
            "food processing officer",
            "plant operations officer",
        ],
        "description": "Directs daily food processing lines, manages shift production targets, monitors continuous thermal equipment, drives Overall Equipment Effectiveness (OEE), and ensures packaging seal integrity.",
        "key_tools": [
            "SCADA",
            "PLC HMI Terminals",
            "Industrial Retorts & Autoclaves",
            "Aseptic Fillers",
            "Continuous Pasteurizers",
            "SAP PP / ERP",
            "CIP Stations",
        ],
        "responsibilities": [
            "Supervise shift processing machinery (mixers, extruders, pasteurizers, retorts, aseptic form-fill-seal packaging).",
            "Control continuous process parameters (temperature, pressure, hold times, homogenizer pressure, line speeds).",
            "Maximize Overall Equipment Effectiveness (OEE) while minimizing production downtime and material scrap.",
            "Schedule and monitor Clean-In-Place (CIP) and Sterilize-In-Place (SIP) cycles between product changeovers.",
            "Enforce plant floor occupational safety, Lean 5S hygiene discipline, and standard operating procedures.",
        ],
        "specialization": {
            "name": "Manufacturing Operations",
            "slug": "fpo-manufacturing-operations",
            "badge": "Plant Floor Operations",
            "description": "Processing line leadership, thermal sterilization, packaging machinery, and OEE throughput.",
            "key_technologies": ["SCADA / PLC", "HTST / UHT Systems", "OEE Tracking", "Aseptic Packaging", "CIP / SIP Automation"],
        },
        "career_levels": [
            {
                "level_number": 2,
                "level_name": "Fresher / Junior",
                "title": "Associate Production Trainee / Shift Operator",
                "typical_years_range": "0 – 2 Years",
                "responsibilities": [
                    "Operate packaging line feeder stations and verify batch label prints",
                    "Record hourly line output and mechanical stoppage durations",
                    "Perform standard line cleaning and housekeeping checklists",
                ],
                "decision_making": "Follows shift operating instructions and reports stoppages to Senior Lead.",
                "practical_examples": ["Execute line startup checklist on high-speed pouch filling machine."],
                "qualifications": ["Diploma or Bachelor's in Mechanical, Production, Chemical, or Food Engineering."],
                "certifications": ["Industrial Safety Certificate, Basic GMP for Operators"],
                "tools": ["PLC Touchscreen HMI", "Barcode Scanner", "Mechanical Torque Wrench"],
                "progression_requirements": ["Demonstrate independent setup and changeover on primary packaging lines."],
                "assessment_criteria": ["Adherence to line safety, clean changeover speed, and accurate shift logs."],
            },
            {
                "level_number": 4,
                "level_name": "Mid-Level",
                "title": "Food Production Officer",
                "typical_years_range": "2 – 6 Years",
                "responsibilities": [
                    "Direct shift operations across multiple high-speed food processing lines",
                    "Optimize line balancing and reduce changeover time using SMED principles",
                    "Investigate yield loss root causes and drive line OEE past 85%",
                ],
                "decision_making": "Authority to adjust line operating speeds, reallocate shift manpower, and pause out-of-spec lines.",
                "practical_examples": ["Lead rapid product changeover reducing line downtime from 90 to 35 minutes."],
                "qualifications": ["Bachelor's in Food Engineering, Mechanical Engineering, or Food Technology."],
                "certifications": ["Lean Manufacturing Bronze, Thermal Processing Specialist (Better Process Control School)"],
                "tools": ["SCADA", "SAP PP", "CIP Central Control", "OEE Telemetry"],
                "progression_requirements": ["Lead successful factory volume ramp-up without increasing scrap rates."],
                "assessment_criteria": ["Shift output vs target, OEE achievement, safety record, and scrap percentage."],
            },
            {
                "level_number": 5,
                "level_name": "Senior",
                "title": "Plant Operations & Production Manager",
                "typical_years_range": "6 – 12 Years",
                "responsibilities": [
                    "Lead overall factory production departments across all shifts",
                    "Formulate annual production budgets, capital equipment upgrades, and capacity plans",
                    "Champion World Class Manufacturing (WCM) and autonomous maintenance culture",
                ],
                "decision_making": "Plant-wide operational decision making on CAPEX, maintenance shutdowns, and labor strategies.",
                "practical_examples": ["Commission new continuous aseptic packaging line increasing factory output by 40%."],
                "qualifications": ["Master's in Engineering Management or Food Process Engineering."],
                "certifications": ["Six Sigma Black Belt, Certified Supply Chain Professional (CSCP)"],
                "tools": ["Plant ERP", "MES (Manufacturing Execution Systems)", "CAPEX Portfolio Management"],
                "progression_requirements": ["Deliver multi-year cost reductions and maintain zero lost-time injury record."],
                "assessment_criteria": ["Total factory conversion cost, asset utilization, and safety excellence metrics."],
            },
        ],
        "skills": [
            {
                "skill_uid": "SKL-FOOD-012",
                "name": "Food Processing Line Operations",
                "category": "Manufacturing Operations",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Supervise industrial mixing, batching, extrusion, baking, frying, evaporation, and conveying machinery.",
                "proficiency_description": "Troubleshoot line disruptions, manage product changeovers within target times (SMED), and optimize line throughput.",
                "prerequisites": ["Industrial Machine Safety", "GMP in Production"],
                "related_skills": ["Thermal Processing & Commercial Sterilization", "Overall Equipment Effectiveness (OEE) & Yield Optimization"],
                "practical_task": "Lead a shift changeover between two distinct product recipes, reconfiguring extruder die heads and temperature zones.",
                "assessment_method": "Changeover Speed & Startup Quality Verification Audit.",
                "project_or_work_evidence": "Production Shift Summary Report demonstrating on-target production with < 1.0% scrap.",
                "source_reference": "Food Process Engineering Principles and Practice",
            },
            {
                "skill_uid": "SKL-FOOD-013",
                "name": "Thermal Processing & Commercial Sterilization",
                "category": "Food Engineering",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Control HTST/UHT pasteurization, retort sterilization, blanching, and chilling processes to achieve required Fo values.",
                "proficiency_description": "Validate temperature distribution and heat penetration in industrial retorts and continuous UHT tubular heaters.",
                "prerequisites": ["Food Processing Line Operations"],
                "related_skills": ["Food Processing Line Operations"],
                "practical_task": "Calculate Fo lethality values from thermocouple temperature logger data during a 121°C retort sterilization cycle.",
                "assessment_method": "Thermal Lethality Math Evaluation & Retort Operation Audit.",
                "project_or_work_evidence": "Sterilization Cycle Validation Dossier signed by Process Authority.",
                "source_reference": "FDA 21 CFR Part 113 Thermally Processed Low-Acid Foods",
            },
            {
                "skill_uid": "SKL-FOOD-014",
                "name": "Overall Equipment Effectiveness (OEE) & Yield Optimization",
                "category": "Operational Excellence",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Measure and optimize line availability, performance efficiency, and quality yield rate to minimize manufacturing cost.",
                "proficiency_description": "Drive autonomous maintenance routines, implement SMED quick-changeover toolkits, and elevate line OEE past 85%.",
                "prerequisites": ["Basic Manufacturing Metrics"],
                "related_skills": ["Food Processing Line Operations"],
                "practical_task": "Perform a Pareto loss analysis on line stoppages over 30 days and implement counter-measures to boost OEE by 5%.",
                "assessment_method": "OEE Improvement Case Defense & Kaizen Project Presentation.",
                "project_or_work_evidence": "Verified OEE Trend Dashboard showing sustainable 85%+ performance over 90 days.",
                "source_reference": "Total Productive Maintenance (TPM) Implementation Guidelines",
            },
            {
                "skill_uid": "SKL-FOOD-015",
                "name": "Food Packaging & Aseptic Sealing Technology",
                "category": "Packaging Operations",
                "is_mandatory": "Mandatory",
                "proficiency_level": 3,
                "definition": "Operate modified atmosphere packaging (MAP), form-fill-seal (FFS), aseptic bottling, and seam integrity inspection systems.",
                "proficiency_description": "Calibrate seal temperature bars, adjust vacuum/gas injection ratios, and validate hermetic package integrity.",
                "prerequisites": ["Food Processing Line Operations"],
                "related_skills": ["Thermal Processing & Commercial Sterilization"],
                "practical_task": "Execute double-seam tear-down inspection and calculate seam overlap, tightness, and thickness against specifications.",
                "assessment_method": "Seam Teardown Inspection Practical & Hermetic Leak Testing.",
                "project_or_work_evidence": "Seam Dimension Integrity Report with 100% compliance to packaging standards.",
                "source_reference": "Can Manufacturers Institute Seam Manual / ASTM F88",
            },
            {
                "skill_uid": "SKL-FOOD-016",
                "name": "Clean-In-Place (CIP) & Sanitation Systems",
                "category": "Plant Engineering",
                "is_mandatory": "Preferred",
                "proficiency_level": 3,
                "definition": "Sequence pre-rinse, caustic wash, acid wash, sanitize, and final rinse cycles to ensure absolute microbial cleanliness.",
                "proficiency_description": "Validate titration strengths of cleaning chemicals, inspect spray ball coverage, and optimize wash cycle durations.",
                "prerequisites": ["Food Processing Line Operations"],
                "related_skills": ["Food Packaging & Aseptic Sealing Technology"],
                "practical_task": "Program a multi-phase CIP cycle on the central SCADA terminal and verify chemical concentration titrations.",
                "assessment_method": "CIP Cycle Validation & Chemical Titration Practical.",
                "project_or_work_evidence": "CIP Wash Cycle Telemetry Log with Verified Chemical Conductivity Records.",
                "source_reference": "3-A Sanitary Standards for CIP Systems",
            },
        ],
        "learning_stages": [
            {
                "stage_number": 1,
                "title": "Industrial Food Machinery, Safety Interlocks & Processing Basics",
                "estimated_hours": 40,
                "topics_json": ["Conveyor dynamics", "Emergency stop interlocks", "Ingredient feeder hoppers", "Pump curves & valves"],
                "completion_criteria_json": ["Pass machinery safety certification", "Perform line startup following safety checklists"],
            },
            {
                "stage_number": 2,
                "title": "Thermal Processing Lethality, CIP Systems & Packaging Technology",
                "estimated_hours": 50,
                "topics_json": ["D, z, and Fo lethality math", "Retort operation", "CIP sequencing", "Double-seam inspection"],
                "completion_criteria_json": ["Calculate thermal death time curves", "Demonstrate valid hermetic seal teardown"],
            },
            {
                "stage_number": 3,
                "title": "OEE Optimization, Lean Manufacturing & Plant Capacity Governance",
                "estimated_hours": 60,
                "topics_json": ["OEE calculation breakdown", "SMED changeover acceleration", "Six Sigma defect reduction", "Shift capacity modeling"],
                "completion_criteria_json": ["Complete line balancing simulation", "Present Kaizen project delivering > 5% OEE lift"],
            },
        ],
    },
    {
        "canonical_role_id": "CAN-FOOD-FTO",
        "canonical_title": "Food Technology Officer",
        "display_title": "Food Technology Officer (Processing & Product Development)",
        "display_abbreviation": "FTO",
        "abbreviation": "fto",
        "domain": "Agriculture & Food Technology",
        "industry": "Food Processing & Manufacturing",
        "role_family": "R&D & Food Technology",
        "pathway_type": "individual_contributor",
        "seniority": "Mid-level",
        "disambiguation_hint": "Processing & Product Development: New product formulation (NPD), nutritional profiling, food chemistry & shelf-life extension",
        "aliases_json": [
            "food officer",
            "fto",
            "food technology officer",
            "food technologist",
            "food product development officer",
            "food npd officer",
            "food scientist",
            "food formulation technologist",
        ],
        "description": "Drives novel food and beverage formulation, optimizes functional food ingredient matrices, runs accelerated shelf-life studies, formulates nutritional labeling, and leads pilot-to-plant scale-up.",
        "key_tools": [
            "Pilot Plant Extruder",
            "Spray Dryer",
            "Texture Profile Analyzer",
            "Colorimeter (Hunter L*a*b*)",
            "Rheometer",
            "Genesis R&D Formulation Software",
            "Water Activity Meter (Aw)",
        ],
        "responsibilities": [
            "Formulate and iterate commercial food and beverage product recipes from benchtop through pilot trials.",
            "Optimize ingredient functional properties (hydrocolloids, starches, emulsifiers, plant proteins, natural sweeteners).",
            "Execute accelerated shelf-life testing (ASLT), modeling degradation kinetics and lipid oxidation pathways.",
            "Formulate recipes to achieve clean-label claims and comply with front-of-pack nutritional labeling (FOPNL).",
            "Draft technical product specifications, processing parameters, and direct plant tech-transfer trials.",
        ],
        "specialization": {
            "name": "Processing & Product Development",
            "slug": "fto-processing-product-dev",
            "badge": "R&D Innovation",
            "description": "Recipe prototyping, functional food ingredients, shelf-life modeling, and pilot plant scale-up.",
            "key_technologies": ["Genesis R&D", "Texture Analyzers", "Extrusion Systems", "ASLT Kinetics", "Spray Drying", "Clean-Label Reformulation"],
        },
        "career_levels": [
            {
                "level_number": 2,
                "level_name": "Fresher / Junior",
                "title": "Associate Food Technologist / R&D Assistant",
                "typical_years_range": "0 – 2 Years",
                "responsibilities": [
                    "Prepare benchtop formulation prototypes and weigh raw ingredients accurately",
                    "Measure prototype water activity, pH, viscosity, and color values",
                    "Maintain raw ingredient technical data sheets and allergen declarations",
                ],
                "decision_making": "Follows bench formulation briefs under direction of Senior Food Scientist.",
                "practical_examples": ["Prepare 5 recipe variants adjusting sugar-reduction levels by 10-30%."],
                "qualifications": ["Bachelor's in Food Technology, Food Engineering, or Applied Chemistry."],
                "certifications": ["IFT Student Member, Basic Food Formulation Principles"],
                "tools": ["Precision Balance", "Benchtop Water Activity Meter", "Digital Viscometer"],
                "progression_requirements": ["Independently formulate successful benchtop prototypes meeting cost targets."],
                "assessment_criteria": ["Weighing precision, formulation documentation, and sensory observation accuracy."],
            },
            {
                "level_number": 4,
                "level_name": "Mid-Level",
                "title": "Food Technology Officer",
                "typical_years_range": "2 – 6 Years",
                "responsibilities": [
                    "Lead end-to-end NPD projects from concept brief to commercial plant production",
                    "Model accelerated shelf-life kinetics and determine stabilization strategies",
                    "Conduct pilot plant trials, author tech-transfer dossiers, and validate critical processing specs",
                ],
                "decision_making": "Technical authority over ingredient selection, formulation ratios, and process specifications.",
                "practical_examples": ["Scale clean-label emulsion dressing recipe from 2 kg lab bench to 1,000 kg pilot run."],
                "qualifications": ["Master's or Bachelor's in Food Science, Food Engineering, or Dairy Technology."],
                "certifications": ["Certified Food Scientist (CFS - IFT)"],
                "tools": ["Genesis R&D", "Pilot Extruder", "Texture Analyzer", "Stability Incubators"],
                "progression_requirements": ["Deliver commercial product launches achieving target margin and shelf-life."],
                "assessment_criteria": ["Product launch success rate, target cost adherence, and formulation stability."],
            },
            {
                "level_number": 5,
                "level_name": "Senior",
                "title": "Principal Food Scientist & R&D Lead",
                "typical_years_range": "6 – 12 Years",
                "responsibilities": [
                    "Govern corporate multi-year product innovation pipelines and patent portfolios",
                    "Pioneer disruptive food platforms (alternative proteins, precision fermentation, functional foods)",
                    "Establish strategic open-innovation partnerships with ingredient suppliers and universities",
                ],
                "decision_making": "Strategic authority on technology roadmaps, patent filings, and platform architectures.",
                "practical_examples": ["Author patent filing for novel plant-protein micro-encapsulation stabilization system."],
                "qualifications": ["Ph.D. or Master's in Food Science, Macromolecular Chemistry, or Bioengineering."],
                "certifications": ["Fellow of the Institute of Food Technologists (FIFST / FIFT)"],
                "tools": ["Advanced Rheology Suite", "Pilot Plant Research Center", "Patent Research Engines"],
                "progression_requirements": ["Establish industry-recognized category innovations and author granted patents."],
                "assessment_criteria": ["Patent grant portfolio, commercial innovation revenue contribution, and scientific leadership."],
            },
        ],
        "skills": [
            {
                "skill_uid": "SKL-FOOD-017",
                "name": "New Product Development (NPD) & Recipe Formulation",
                "category": "Product Innovation",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Formulate scalable recipes balancing sensory delight, target unit cost, nutritional goals, and factory feasibility.",
                "proficiency_description": "Direct bench-to-pilot scale-up trials, resolve processing shear/thermal breakdown, and deliver commercial product launches.",
                "prerequisites": ["Food Chemistry Fundamentals", "Sensory Analysis"],
                "related_skills": ["Food Chemistry & Ingredient Functionality", "Shelf-Life Studies & Accelerated Stability Testing"],
                "practical_task": "Formulate a clean-label high-protein plant beverage meeting target viscosity (< 50 cP) and 12-month ambient stability.",
                "assessment_method": "Benchtop Formulation Defense & Sensory Taste Panel Evaluation.",
                "project_or_work_evidence": "Commercial Formulation Dossier and Successful Pilot Run Verification Sign-off.",
                "source_reference": "IFT New Product Development Framework / Food Formulation Science",
            },
            {
                "skill_uid": "SKL-FOOD-018",
                "name": "Food Chemistry & Ingredient Functionality",
                "category": "Food Science",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Leverage protein denaturation, Maillard browning, starch gelatinization, lipid crystallization, and emulsion stability.",
                "proficiency_description": "Replace synthetic stabilizers and artificial colors with clean-label plant starches and extracts without mouthfeel loss.",
                "prerequisites": ["Organic & Biochemistry Basics"],
                "related_skills": ["New Product Development (NPD) & Recipe Formulation"],
                "practical_task": "Optimize a ternary hydrocolloid blend (xanthan, acacia, guar) to eliminate phase separation in a low-fat sauce.",
                "assessment_method": "Emulsion Stability Index Testing & Rheological Profile Analysis.",
                "project_or_work_evidence": "Ingredient Replacement Evaluation Study demonstrating equivalent viscosity curves.",
                "source_reference": "Fennema's Food Chemistry / Food Hydrocolloids Science",
            },
            {
                "skill_uid": "SKL-FOOD-019",
                "name": "Shelf-Life Studies & Accelerated Stability Testing",
                "category": "Product Stability",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Model product degradation kinetics (Q10 rule, Arrhenius equation), water activity isotherms, and lipid rancidity (PV, TBARS).",
                "proficiency_description": "Calculate shelf-life curves from accelerated test data and formulate antioxidant systems to double product stability.",
                "prerequisites": ["Food Chemistry & Ingredient Functionality"],
                "related_skills": ["New Product Development (NPD) & Recipe Formulation"],
                "practical_task": "Design an accelerated shelf-life protocol (35°C / 75% RH) and model peroxide value degradation over 90 days.",
                "assessment_method": "Arrhenius Kinetic Modeling & Stability Data Analysis.",
                "project_or_work_evidence": "Validated Shelf-Life Determination Report with Kinetic Degradation Projections.",
                "source_reference": "Food Storage Stability and Shelf-Life Testing Protocols",
            },
            {
                "skill_uid": "SKL-FOOD-020",
                "name": "Nutritional Analysis & FOPNL Labelling Formulation",
                "category": "Regulatory Science",
                "is_mandatory": "Mandatory",
                "proficiency_level": 3,
                "definition": "Calculate nutritional facts panels, sodium/sugar reduction strategies, dietary fiber enrichment, and regulatory claim substantiation.",
                "proficiency_description": "Reformulate recipes to satisfy 'Low Sodium', 'High Fiber', or 'No Added Sugar' statutory nutrient claims.",
                "prerequisites": ["New Product Development (NPD) & Recipe Formulation"],
                "related_skills": ["Food Chemistry & Ingredient Functionality"],
                "practical_task": "Formulate nutritional facts panel for a snack bar utilizing Genesis R&D and substantiate a 'Source of Protein' claim.",
                "assessment_method": "Nutritional Calculation Accuracy & Regulatory Claim Defense.",
                "project_or_work_evidence": "Genesis R&D Nutritional Facts Panel and Regulatory Claim Substantiation Memo.",
                "source_reference": "FDA Nutrition Labeling CFR Part 101 / FSSAI Packaging & Labelling Regulations",
            },
            {
                "skill_uid": "SKL-FOOD-021",
                "name": "Pilot Plant Scaling & Technology Transfer",
                "category": "Process Development",
                "is_mandatory": "Preferred",
                "proficiency_level": 3,
                "definition": "Translate kitchen/lab recipes into high-volume pilot trials, establishing Critical Process Parameters (CPPs) for manufacturing.",
                "proficiency_description": "Author Technology Transfer Dossiers, standard manufacturing instructions, and oversee first commercial production trials.",
                "prerequisites": ["New Product Development (NPD) & Recipe Formulation"],
                "related_skills": ["Food Chemistry & Ingredient Functionality"],
                "practical_task": "Draft a Technology Transfer Dossier specifying critical blending temperatures, shear speeds, and thermal hold times.",
                "assessment_method": "Tech Transfer Documentation Audit & Trial Run Observation.",
                "project_or_work_evidence": "Signed Factory Technology Transfer Acceptance Protocol.",
                "source_reference": "ISPE Good Practice Guide: Technology Transfer",
            },
        ],
        "learning_stages": [
            {
                "stage_number": 1,
                "title": "Food Chemistry, Emulsion Science & Functional Ingredients",
                "estimated_hours": 40,
                "topics_json": ["Hydrocolloids & emulsifiers", "Water activity & pH interactions", "Starch gelatinization", "Protein functionality"],
                "completion_criteria_json": ["Formulate stable prototype emulsion", "Measure water activity isotherms accurately"],
            },
            {
                "stage_number": 2,
                "title": "Recipe Formulation, Nutritional Profiling & Shelf-life Modeling",
                "estimated_hours": 50,
                "topics_json": ["Genesis R&D nutrition calculation", "Arrhenius accelerated testing math", "Peroxide value testing", "Sugar-reduction toolkits"],
                "completion_criteria_json": ["Generate compliant Nutrition Facts panel", "Model shelf-life curves from incubator data"],
            },
            {
                "stage_number": 3,
                "title": "Pilot Scale-up, Tech Transfer & Clean-label Product Commercialization",
                "estimated_hours": 60,
                "topics_json": ["Pilot extruder & homogenizer operations", "Scale-up shear equations", "Tech transfer protocol authoring", "Factory trial troubleshooting"],
                "completion_criteria_json": ["Lead pilot scale-up trial run", "Deliver signed commercial tech-transfer package"],
            },
        ],
    },
    {
        "canonical_role_id": "CAN-FOOD-FPRO",
        "canonical_title": "Food Procurement Officer",
        "display_title": "Food Procurement Officer (Supply Chain)",
        "display_abbreviation": "FPRO",
        "abbreviation": "fpro",
        "domain": "Supply Chain & Logistics",
        "industry": "FMCG & Consumer Goods",
        "role_family": "Procurement & Supply Chain Operations",
        "pathway_type": "individual_contributor",
        "seniority": "Mid-level",
        "disambiguation_hint": "Supply Chain: Perishable raw material sourcing, farmgate procurement, cold chain tracking & vendor price negotiation",
        "aliases_json": [
            "food officer",
            "fpro",
            "food procurement officer",
            "food sourcing officer",
            "food supply chain officer",
            "agricultural procurement officer",
            "raw material buyer",
            "agri commodity buyer",
        ],
        "description": "Manages agricultural raw material procurement, farmgate sourcing, commodity price negotiation, temperature-controlled cold chain logistics, vendor quality audits, and FEFO perishable inventory rotation.",
        "key_tools": [
            "SAP MM / SCM",
            "Commodity Exchange Portals (CBOT/NCDEX)",
            "Cold Chain IoT Dataloggers",
            "Vendor Scorecard Portals",
            "Ariba",
            "Transportation Management Systems (TMS)",
        ],
        "responsibilities": [
            "Source agricultural commodities, perishable produce, spices, dairy ingredients, and packaging materials from qualified suppliers.",
            "Analyze market trends, seasonal harvests, weather forecasts, and commodity indices to time purchases and negotiate forward contracts.",
            "Monitor refrigerated transportation fleets to ensure unbroken cold chain integrity from farmgate to manufacturing intake.",
            "Conduct vendor quality audits and supplier evaluations in coordination with QA teams to maintain supplier compliance.",
            "Manage ingredient inventory levels to prevent stock-outs while minimizing perishable write-offs using FEFO principles.",
        ],
        "specialization": {
            "name": "Supply Chain",
            "slug": "fpro-supply-chain",
            "badge": "Strategic Sourcing",
            "description": "Perishable sourcing, farmgate procurement, commodity price hedging, and cold chain logistics.",
            "key_technologies": ["SAP MM / SCM", "Cold Chain IoT", "Commodity Indices", "Vendor Auditing", "FEFO Rotation", "Ariba"],
        },
        "career_levels": [
            {
                "level_number": 2,
                "level_name": "Fresher / Junior",
                "title": "Associate Procurement Buyer / Supply Chain Trainee",
                "typical_years_range": "0 – 2 Years",
                "responsibilities": [
                    "Create purchase requisitions and purchase orders in ERP",
                    "Track supplier delivery confirmations and incoming shipping notices",
                    "Verify incoming supplier Certificates of Analysis and invoice quantities",
                ],
                "decision_making": "Processes purchase orders against approved master agreements under supervision.",
                "practical_examples": ["Execute 20 PO issuances in SAP MM matching purchase requisitions and contract rates."],
                "qualifications": ["Bachelor's in Supply Chain, Agriculture Business, Economics, or Business Administration."],
                "certifications": ["APICS CPIM Part 1, Basic Sourcing & Procurement Certification"],
                "tools": ["SAP MM", "Excel Sourcing Models", "Email RFQ Templates"],
                "progression_requirements": ["Demonstrate independent vendor price quotation analysis and delivery tracking."],
                "assessment_criteria": ["PO accuracy, on-time delivery tracking, and invoice discrepancy reconciliation."],
            },
            {
                "level_number": 4,
                "level_name": "Mid-Level",
                "title": "Food Procurement Officer",
                "typical_years_range": "2 – 6 Years",
                "responsibilities": [
                    "Negotiate annual commodity contracts and forward purchase agreements",
                    "Manage cold chain logistics partners and resolve transit temperature deviations",
                    "Audit tier-1 agricultural suppliers and manage supplier scorecards",
                ],
                "decision_making": "Commercial negotiation authority within established commodity budget thresholds.",
                "practical_examples": ["Negotiate 10% volume discount on annual wheat flour procurement while securing 60-day credit."],
                "qualifications": ["Bachelor's or Master's in Supply Chain Management, Agribusiness, or Commerce."],
                "certifications": ["Certified Professional in Supply Management (CPSM - ISM) or CSCP (ASCM)"],
                "tools": ["SAP SCM", "Commodity Exchange Feeds", "Cold Chain IoT Dashboards", "Vendor Portals"],
                "progression_requirements": ["Deliver annual cost savings > 8% while maintaining 99%+ OTIF supply reliability."],
                "assessment_criteria": ["Purchase price variance (PPV), supplier OTIF rating, and cold chain breach rate."],
            },
            {
                "level_number": 5,
                "level_name": "Senior",
                "title": "Head of Agricultural Sourcing & Procurement",
                "typical_years_range": "6 – 12 Years",
                "responsibilities": [
                    "Direct corporate procurement strategy across multi-category commodity portfolios",
                    "Establish long-term direct-to-farm contract farming initiatives with grower cooperatives",
                    "Govern commodity hedging strategies across international derivative markets",
                ],
                "decision_making": "Executive authority on multi-million dollar annual procurement budgets and supplier contracts.",
                "practical_examples": ["Establish contract farming program with 500 growers ensuring steady dairy supply."],
                "qualifications": ["Master's in Agribusiness, Supply Chain Management, or MBA."],
                "certifications": ["Fellow of the Chartered Institute of Procurement & Supply (FCIPS)"],
                "tools": ["Enterprise SCM", "Commodity Risk Management Systems", "Global Sourcing Portals"],
                "progression_requirements": ["Secure enterprise supply resilience against major global climate or trade disruptions."],
                "assessment_criteria": ["Total cost of ownership (TCO) reduction, supply security, and sustainability milestones."],
            },
        ],
        "skills": [
            {
                "skill_uid": "SKL-FOOD-022",
                "name": "Agricultural Commodity Sourcing & Market Intelligence",
                "category": "Strategic Sourcing",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Track commodity indices, crop harvest yields, weather forecasts, and supply disruptions to time purchases.",
                "proficiency_description": "Negotiate forward volume contracts, hedge against commodity price volatility, and architect multi-geography sourcing portfolios.",
                "prerequisites": ["Supply Chain Fundamentals"],
                "related_skills": ["Cold Chain Logistics & Temperature Monitoring", "Vendor Contract Negotiation & Cost Optimization"],
                "practical_task": "Formulate a forward procurement strategy for 1,000 MT of edible vegetable oil hedging against commodity index spikes.",
                "assessment_method": "Sourcing Strategy Defense & Commodity Market Trend Analysis.",
                "project_or_work_evidence": "Annual Commodity Sourcing Plan with Demonstrated Price Variance Savings.",
                "source_reference": "ISM Strategic Sourcing & Commodity Management Guidelines",
            },
            {
                "skill_uid": "SKL-FOOD-023",
                "name": "Cold Chain Logistics & Temperature Monitoring",
                "category": "Logistics & Distribution",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Govern refrigerated reefer fleets, cold storage facilities, transit temperature loggers, and unbroken cold chain integrity.",
                "proficiency_description": "Optimize multi-modal refrigerated transit routes, investigate temperature excursions, and reduce transit perishable loss below 1%.",
                "prerequisites": ["Logistics & Transportation Basics"],
                "related_skills": ["Agricultural Commodity Sourcing & Market Intelligence"],
                "practical_task": "Analyze IoT data logger telemetry across a 500-mile refrigerated haul and resolve an identified temperature excursion.",
                "assessment_method": "Cold Chain Audit & Transit Investigation Practical.",
                "project_or_work_evidence": "Cold Chain Route Optimization Study and Corrective Action Verification Dossier.",
                "source_reference": "Global Cold Chain Alliance (GCCA) Cold Chain Best Practices",
            },
            {
                "skill_uid": "SKL-FOOD-024",
                "name": "Supplier Quality Auditing & Packhouse Standards",
                "category": "Supplier Management",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Audit farmpackhouses, slaughterhouses, and ingredient processors against GAP (Good Agricultural Practices) and GFSI standards.",
                "proficiency_description": "Perform on-site supplier quality audits, evaluate post-harvest hygiene, and implement vendor quality scorecards.",
                "prerequisites": ["Food Safety & Quality Basics"],
                "related_skills": ["Vendor Contract Negotiation & Cost Optimization"],
                "practical_task": "Conduct an on-site audit of a dairy supplier packhouse utilizing a comprehensive GAP and hygiene audit checklist.",
                "assessment_method": "Supplier Audit Report Evaluation & Corrective Action Review.",
                "project_or_work_evidence": "Completed Supplier Quality Audit Assessment with Objective Evidence and Rating.",
                "source_reference": "GLOBALG.A.P. Farm Assurance Standards / ISO 22000 Supplier Requirements",
            },
            {
                "skill_uid": "SKL-FOOD-025",
                "name": "Perishable Inventory Management & FEFO Rotation",
                "category": "Inventory Control",
                "is_mandatory": "Mandatory",
                "proficiency_level": 3,
                "definition": "Apply First-Expired, First-Out (FEFO) warehouse rotation, safety stock modeling, and shelf-life countdown dashboards.",
                "proficiency_description": "Eliminate scrap write-offs by synchronizing procurement order cycles directly with live manufacturing production pull.",
                "prerequisites": ["Basic Inventory Accounting"],
                "related_skills": ["Cold Chain Logistics & Temperature Monitoring"],
                "practical_task": "Design a dynamic FEFO staging schedule for perishable pasteurized dairy ingredients with 14-day remaining shelf life.",
                "assessment_method": "Warehouse Inventory Simulation & FEFO Calculation.",
                "project_or_work_evidence": "Warehouse Perishable Aging Dashboard showing zero expired obsolescence losses.",
                "source_reference": "APICS CPIM Inventory Management Body of Knowledge",
            },
            {
                "skill_uid": "SKL-FOOD-026",
                "name": "Vendor Contract Negotiation & Cost Optimization",
                "category": "Procurement Commercials",
                "is_mandatory": "Mandatory",
                "proficiency_level": 3,
                "definition": "Negotiate Master Service Agreements (MSAs), payment terms, volume rebate tiers, delivery SLAs, and non-performance penalties.",
                "proficiency_description": "Lead competitive e-auctions, establish Should-Cost models, and deliver recurring 8-12% annual cost reductions.",
                "prerequisites": ["Commercial Contracting Fundamentals"],
                "related_skills": ["Agricultural Commodity Sourcing & Market Intelligence"],
                "practical_task": "Build a Should-Cost breakdown model for a custom packaging component and negotiate a 7% rate reduction with supplier.",
                "assessment_method": "Negotiation Simulation & Should-Cost Model Defense.",
                "project_or_work_evidence": "Executed Master Supply Agreement with Verified Annual Price Reductions and SLA Terms.",
                "source_reference": "CIPS Procurement & Supply Negotiations Framework",
            },
        ],
        "learning_stages": [
            {
                "stage_number": 1,
                "title": "Agricultural Commodity Markets, Contract Terms & Purchase Orders",
                "estimated_hours": 40,
                "topics_json": ["Spot vs forward commodity contracts", "SAP MM purchasing workflows", "Incoterms 2020", "Purchase order lifecycles"],
                "completion_criteria_json": ["Pass Incoterms 2020 commercial exam", "Create error-free PO in SAP MM"],
            },
            {
                "stage_number": 2,
                "title": "Cold Chain Operations, FEFO Inventory & Vendor Quality Audits",
                "estimated_hours": 50,
                "topics_json": ["Reefer temperature control", "IoT data logger diagnostics", "FEFO inventory rotation", "GLOBALG.A.P. audit checklists"],
                "completion_criteria_json": ["Analyze transit temperature log and identify breach causes", "Conduct simulated supplier audit"],
            },
            {
                "stage_number": 3,
                "title": "Commodity Risk Hedging, Strategic Negotiations & Sustainable Sourcing",
                "estimated_hours": 60,
                "topics_json": ["Commodity hedging & futures", "Supplier Should-Cost modeling", "Scope 3 carbon reduction in agriculture", "Contract farming joint ventures"],
                "completion_criteria_json": ["Construct commodity hedging proposal", "Present supplier negotiation strategy delivering > 5% savings"],
            },
        ],
    },
]


# ---------------------------------------------------------------------------
# 3. IDEMPOTENT DATABASE INITIALIZATION / AUDITED TAXONOMY SEEDER
# ---------------------------------------------------------------------------

def seed_industry_specializations_and_food_officer_roles(db: Session, actor_user_id: int | None = None) -> dict[str, int]:
    """Idempotently seed the 14 specializations and 5 Food Officer roles.

    Validates against the existing database, creates missing records only through
    the authorized, audited taxonomy workflow, preserving all existing records.
    """
    if db.get_bind().dialect.name == "postgresql":
        db.execute(select(func.pg_advisory_xact_lock(func.hashtext("rsf.industry_taxonomy.seed"))))

    counts = {
        "industries_created": 0,
        "domains_created": 0,
        "roles_created": 0,
        "specializations_created": 0,
        "skills_created": 0,
        "levels_created": 0,
        "stages_created": 0,
        "aliases_created": 0,
    }

    # 1. Seed the 14 Industry Specializations into UniversalIndustry & UniversalDomain
    for spec in INDUSTRY_SPECIALIZATIONS_14:
        # Check if UniversalIndustry exists
        existing_ind = db.execute(
            select(UniversalIndustry).where(
                (UniversalIndustry.slug == spec["slug"]) | (func.lower(UniversalIndustry.name) == spec["name"].lower())
            )
        ).scalar_one_or_none()

        if not existing_ind:
            ind = UniversalIndustry(
                name=spec["name"],
                slug=spec["slug"],
                description=spec["description"],
                icon=spec["icon"],
                is_custom=False,
            )
            db.add(ind)
            db.flush()
            existing_ind = ind
            counts["industries_created"] += 1
            db.add(DataChangeHistory(
                entity_table="universal_industries",
                entity_id=str(ind.id),
                change_type="create",
                actor_user_id=actor_user_id,
                after_json={"name": ind.name, "slug": ind.slug},
                reason="Idempotent seed of industry specialization",
            ))

        # Check if UniversalDomain exists under this industry
        existing_dom = db.execute(
            select(UniversalDomain).where(
                (UniversalDomain.slug == spec["slug"]) | (func.lower(UniversalDomain.name) == spec["name"].lower())
            )
        ).scalar_one_or_none()

        if not existing_dom:
            dom = UniversalDomain(
                industry_id=existing_ind.id,
                name=spec["name"],
                slug=spec["slug"],
                category=spec["category"],
                description=spec["description"],
                is_custom=False,
            )
            db.add(dom)
            db.flush()
            counts["domains_created"] += 1
            db.add(DataChangeHistory(
                entity_table="universal_domains",
                entity_id=str(dom.id),
                change_type="create",
                actor_user_id=actor_user_id,
                after_json={"name": dom.name, "slug": dom.slug, "industry_id": existing_ind.id},
                reason="Idempotent seed of domain specialization",
            ))

        # Also ensure TaxonomyDomain exists for the configurable domain hierarchy
        existing_tax_dom = db.execute(
            select(TaxonomyDomain).where(
                (TaxonomyDomain.slug == spec["slug"]) | (func.lower(TaxonomyDomain.name) == spec["name"].lower())
            )
        ).scalar_one_or_none()

        if not existing_tax_dom:
            tax_dom = TaxonomyDomain(
                name=spec["name"],
                slug=spec["slug"],
                description=spec["description"],
                is_custom=False,
            )
            db.add(tax_dom)
            db.flush()

    # 2. Seed the 5 Food Officer Roles into UniversalRole hierarchy & RoleAbbreviationMapping
    for r_data in FOOD_OFFICER_ROLES_5:
        # 2a. Seed UniversalRole
        role_slug = _slugify(r_data["canonical_title"])
        existing_u_role = db.execute(
            select(UniversalRole).where(
                (UniversalRole.slug == role_slug) | (func.lower(UniversalRole.canonical_name) == r_data["canonical_title"].lower())
            )
        ).scalar_one_or_none()

        # Find or fallback parent domain
        target_dom_slug = _slugify(r_data["domain"])
        parent_dom = db.execute(
            select(UniversalDomain).where(UniversalDomain.slug == target_dom_slug)
        ).scalar_one_or_none()
        if not parent_dom:
            parent_dom = db.execute(select(UniversalDomain)).scalars().first()

        if not existing_u_role and parent_dom:
            u_role = UniversalRole(
                domain_id=parent_dom.id,
                canonical_name=r_data["canonical_title"],
                slug=role_slug,
                role_family=r_data["role_family"],
                default_industry=r_data["industry"],
                description=r_data["description"],
                pathway_type=r_data["pathway_type"],
                aliases_json=r_data["aliases_json"],
                responsibilities_json=r_data["responsibilities"],
                key_tools_json=r_data["key_tools"],
                typical_experience_min=2.0,
                typical_experience_max=8.0,
                is_custom=False,
            )
            db.add(u_role)
            db.flush()
            existing_u_role = u_role
            counts["roles_created"] += 1

            # Seed UniversalSpecialization
            spec_info = r_data.get("specialization")
            if spec_info:
                spec_obj = UniversalSpecialization(
                    role_id=u_role.id,
                    name=spec_info["name"],
                    slug=spec_info["slug"],
                    description=spec_info["description"],
                    badge=spec_info["badge"],
                    key_technologies_json=spec_info["key_technologies"],
                    is_custom=False,
                )
                db.add(spec_obj)
                counts["specializations_created"] += 1

            # Seed Career Levels
            for lvl in r_data.get("career_levels", []):
                lvl_obj = UniversalCareerLevel(
                    role_id=u_role.id,
                    level_number=lvl["level_number"],
                    level_name=lvl["level_name"],
                    title=lvl["title"],
                    typical_years_range=lvl["typical_years_range"],
                    responsibilities_json=lvl["responsibilities"],
                    decision_making=lvl.get("decision_making"),
                    practical_examples_json=lvl.get("practical_examples", []),
                    qualifications_json=lvl.get("qualifications", []),
                    certifications_json=lvl.get("certifications", []),
                    tools_json=lvl.get("tools", []),
                    progression_requirements_json=lvl.get("progression_requirements", []),
                    assessment_criteria_json=lvl.get("assessment_criteria", []),
                )
                db.add(lvl_obj)
                counts["levels_created"] += 1

            # Seed UniversalSkills
            for sk in r_data.get("skills", []):
                sk_obj = UniversalSkill(
                    skill_uid=sk["skill_uid"],
                    canonical_name=sk["name"],
                    aliases_json=[sk["name"].lower()],
                    definition=sk["definition"],
                    industry=r_data["industry"],
                    domain=r_data["domain"],
                    role_id=u_role.id,
                    role_name=r_data["canonical_title"],
                    skill_category=sk["category"],
                    is_mandatory=sk["is_mandatory"],
                    proficiency_level=sk["proficiency_level"],
                    proficiency_description=sk.get("proficiency_description"),
                    prerequisites_json=sk.get("prerequisites", []),
                    related_skills_json=sk.get("related_skills", []),
                    practical_task=sk.get("practical_task"),
                    assessment_method=sk.get("assessment_method"),
                    project_or_work_evidence=sk.get("project_or_work_evidence"),
                    source_reference=sk.get("source_reference"),
                )
                db.add(sk_obj)
                counts["skills_created"] += 1

            # Seed UniversalLearningStages
            for stg in r_data.get("learning_stages", []):
                stg_obj = UniversalLearningStage(
                    role_id=u_role.id,
                    stage_number=stg["stage_number"],
                    title=stg["title"],
                    estimated_hours=stg["estimated_hours"],
                    topics_json=stg["topics_json"],
                    completion_criteria_json=stg["completion_criteria_json"],
                )
                db.add(stg_obj)
                counts["stages_created"] += 1

        # 2b. Seed RoleAbbreviationMapping
        existing_abbrev = db.execute(
            select(RoleAbbreviationMapping).where(
                RoleAbbreviationMapping.canonical_role_id == r_data["canonical_role_id"]
            )
        ).scalar_one_or_none()

        if not existing_abbrev:
            abbrev_entry = RoleAbbreviationMapping(
                abbreviation=r_data["abbreviation"],
                canonical_role_id=r_data["canonical_role_id"],
                canonical_title=r_data["canonical_title"],
                display_abbreviation=r_data["display_abbreviation"],
                domain=r_data["domain"],
                industry=r_data["industry"],
                seniority=r_data["seniority"],
                pathway_type=r_data["pathway_type"],
                disambiguation_hint=r_data["disambiguation_hint"],
                is_ambiguous=True,  # Part of the ambiguous "Food Officer" group
                is_active=True,
                aliases_json=r_data["aliases_json"],
            )
            db.add(abbrev_entry)
            db.flush()

            # Seed RoleAlias records for each alias
            for alias in r_data["aliases_json"]:
                norm_alias = re.sub(r"\s+", " ", alias.replace(".", "").strip().casefold())
                existing_ra = db.execute(
                    select(RoleAlias).where(
                        RoleAlias.normalized_alias == norm_alias,
                        RoleAlias.canonical_role_id == r_data["canonical_role_id"],
                    )
                ).scalar_one_or_none()
                if not existing_ra:
                    db.add(RoleAlias(
                        normalized_alias=norm_alias,
                        canonical_role_id=r_data["canonical_role_id"],
                        is_active=True,
                    ))
                    counts["aliases_created"] += 1

            # Seed RoleSeniority
            existing_rs = db.execute(
                select(RoleSeniority).where(RoleSeniority.canonical_role_id == r_data["canonical_role_id"])
            ).scalar_one_or_none()
            if not existing_rs:
                db.add(RoleSeniority(
                    canonical_role_id=r_data["canonical_role_id"],
                    seniority_code="MID",
                    role_family=r_data["role_family"],
                ))

            # Audit record
            db.add(DataChangeHistory(
                entity_table="role_abbreviation_mappings",
                entity_id=r_data["canonical_role_id"],
                change_type="create",
                actor_user_id=actor_user_id,
                after_json={
                    "canonical_title": r_data["canonical_title"],
                    "domain": r_data["domain"],
                    "industry": r_data["industry"],
                },
                reason="Idempotent seed of Food Officer specialization",
            ))

    # Seed IndustryCompetencyVariation records (L1-L5) for Food Safety & Manufacturing
    variations_data = [
        {
            "skill_name": "HACCP & FSMS Implementation",
            "industry": "Food Safety & Quality Assurance",
            "domain": "Food Regulatory & Compliance",
            "level": 1,
            "role_context": "Junior Food Safety Inspector / QA Assistant",
            "variation_descriptor": "Assists with basic hygiene log verification and recognizes standard critical limits.",
            "observable_criteria": ["Follows documented sanitation checklist", "Reports temperature deviations to supervisor"],
            "source_reference": "Codex Alimentarius CXC 1-1969",
        },
        {
            "skill_name": "HACCP & FSMS Implementation",
            "industry": "Food Safety & Quality Assurance",
            "domain": "Food Regulatory & Compliance",
            "level": 2,
            "role_context": "Food Safety Auditor / QA Technician",
            "variation_descriptor": "Conducts pre-operational hygiene audits and verifies critical control point monitoring logs.",
            "observable_criteria": ["Calibrates testing thermometers and pH meters", "Verifies CCP monitoring frequency"],
            "source_reference": "ISO 22000:2018 Clause 8.5",
        },
        {
            "skill_name": "HACCP & FSMS Implementation",
            "industry": "Food Safety & Quality Assurance",
            "domain": "Food Regulatory & Compliance",
            "level": 3,
            "role_context": "Food Safety Officer",
            "variation_descriptor": "Validates process hazard analysis and conducts comprehensive plant sanitation audits.",
            "observable_criteria": ["Constructs process flow diagrams", "Defines critical control limits with scientific validation"],
            "source_reference": "FDA FSMA 21 CFR Part 117",
        },
        {
            "skill_name": "HACCP & FSMS Implementation",
            "industry": "Food Safety & Quality Assurance",
            "domain": "Food Regulatory & Compliance",
            "level": 4,
            "role_context": "Senior Food Safety Auditor",
            "variation_descriptor": "Leads multi-facility FSMS compliance audits and directs mock recalls and allergen segregation.",
            "observable_criteria": ["Authorizes facility CAPA closures", "Executes full-traceability mass balance audits"],
            "source_reference": "GFSI Benchmarking Requirements v2020",
        },
        {
            "skill_name": "HACCP & FSMS Implementation",
            "industry": "Food Safety & Quality Assurance",
            "domain": "Food Regulatory & Compliance",
            "level": 5,
            "role_context": "Head of Food Regulatory Affairs",
            "variation_descriptor": "Establishes enterprise food defense and regulatory strategy across international trade corridors.",
            "observable_criteria": ["Formulates crisis management protocols", "Represents organization before statutory food safety authorities"],
            "source_reference": "FSSAI Food Safety Act / EU Regulation 178/2002",
        },
    ]

    for var in variations_data:
        existing_var = db.execute(
            select(IndustryCompetencyVariation).where(
                IndustryCompetencyVariation.skill_name == var["skill_name"],
                IndustryCompetencyVariation.industry == var["industry"],
                IndustryCompetencyVariation.level == var["level"],
            )
        ).scalar_one_or_none()
        if not existing_var:
            db.add(IndustryCompetencyVariation(
                skill_name=var["skill_name"],
                industry=var["industry"],
                domain=var["domain"],
                level=var["level"],
                role_context=var["role_context"],
                variation_descriptor=var["variation_descriptor"],
                observable_criteria_json=var["observable_criteria"],
                source_reference=var["source_reference"],
                is_active=True,
            ))

    from app.services.role_taxonomy_store import register_source_identities

    register_source_identities(db)
    db.commit()
    return counts
