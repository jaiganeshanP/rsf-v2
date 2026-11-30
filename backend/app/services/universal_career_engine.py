"""Universal Career Intelligence, Skill Taxonomy, and Career Progression Engine.

Dynamic, data-driven engine supporting ANY profession, industry, domain, and career pathway.
Supports technical, corporate, healthcare, engineering, creative, and operational professions
with strict zero-contamination guarantees.
"""

from __future__ import annotations

import csv
import io
import json
import re
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Literal
from sqlalchemy import select, func, or_, and_
from sqlalchemy.orm import Session

from app.models import (
    UniversalIndustry,
    UniversalDomain,
    UniversalRole,
    UniversalSpecialization,
    UniversalCareerLevel,
    UniversalSkill,
    UniversalLearningStage,
    UserSkillProfileAssessment,
    MarketJobPosting,
    ValidatedRoleSkill,
)

# ---------------------------------------------------------------------------
# 1. TAXONOMY SEED DATA FOR 20 UNIVERSAL INDUSTRY FAMILIES
# ---------------------------------------------------------------------------

UNIVERSAL_INDUSTRY_FAMILIES = [
    {
        "name": "Information Technology",
        "slug": "information-technology",
        "description": "Software development, cloud infrastructure, AI/ML, data platforms, and cybersecurity.",
        "icon": "code",
    },
    {
        "name": "Banking and Financial Services",
        "slug": "banking-and-financial-services",
        "description": "Accounting, corporate financial reporting, investment analysis, audit, and risk management.",
        "icon": "landmark",
    },
    {
        "name": "Healthcare and Life Sciences",
        "slug": "healthcare-and-life-sciences",
        "description": "Clinical nursing, medical coding, health informatics, pharmacy, and patient care operations.",
        "icon": "heart-pulse",
    },
    {
        "name": "Manufacturing",
        "slug": "manufacturing",
        "description": "Production engineering, industrial automation, plant operations, quality assurance, and Six Sigma.",
        "icon": "factory",
    },
    {
        "name": "Automobile and Aerospace",
        "slug": "automobile-and-aerospace",
        "description": "Mechanical design, aerodynamics, powertrain systems, avionics, and vehicle dynamics.",
        "icon": "plane",
    },
    {
        "name": "Construction and Civil Engineering",
        "slug": "construction-and-civil-engineering",
        "description": "Structural engineering, geotechnical analysis, transportation, surveying, and site management.",
        "icon": "hard-hat",
    },
    {
        "name": "Education",
        "slug": "education",
        "description": "Instructional design, curriculum development, e-learning technology, and academic leadership.",
        "icon": "graduation-cap",
    },
    {
        "name": "Retail and E-commerce",
        "slug": "retail-and-e-commerce",
        "description": "Merchandising, inventory planning, e-commerce operations, and omnichannel customer journey.",
        "icon": "shopping-cart",
    },
    {
        "name": "Marketing and Advertising",
        "slug": "marketing-and-advertising",
        "description": "Digital marketing, search engine optimization, content strategy, brand growth, and analytics.",
        "icon": "megaphone",
    },
    {
        "name": "Human Resources",
        "slug": "human-resources",
        "description": "Talent acquisition, employee relations, HR business partnering, compensation, and people operations.",
        "icon": "users",
    },
    {
        "name": "Logistics and Supply Chain",
        "slug": "logistics-and-supply-chain",
        "description": "Supply chain optimization, freight forwarding, warehouse logistics, and procurement.",
        "icon": "truck",
    },
    {
        "name": "Telecommunications",
        "slug": "telecommunications",
        "description": "Network engineering, 5G / RF systems, optical networks, and telecom infrastructure.",
        "icon": "radio",
    },
    {
        "name": "Hospitality and Tourism",
        "slug": "hospitality-and-tourism",
        "description": "Hotel management, culinary operations, event planning, and guest experience.",
        "icon": "coffee",
    },
    {
        "name": "Media and Entertainment",
        "slug": "media-and-entertainment",
        "description": "2D/3D animation, video production, sound engineering, visual effects, and gaming.",
        "icon": "film",
    },
    {
        "name": "Government and Public Services",
        "slug": "government-and-public-services",
        "description": "Public administration, policy analysis, municipal governance, and urban planning.",
        "icon": "building",
    },
    {
        "name": "Energy and Utilities",
        "slug": "energy-and-utilities",
        "description": "Renewable solar & wind systems, power grid distribution, oil & gas, and energy transition.",
        "icon": "zap",
    },
    {
        "name": "Agriculture",
        "slug": "agriculture",
        "description": "Agronomy, precision agriculture, crop management, soil health, and farm technology.",
        "icon": "sprout",
    },
    {
        "name": "Legal and Compliance",
        "slug": "legal-and-compliance",
        "description": "Corporate compliance, contract governance, intellectual property, and regulatory risk.",
        "icon": "scale",
    },
    {
        "name": "Research and Development",
        "slug": "research-and-development",
        "description": "Applied materials science, scientific research, prototype testing, and clinical investigations.",
        "icon": "microscope",
    },
    {
        "name": "Emerging and Multidisciplinary Industries",
        "slug": "emerging-and-multidisciplinary",
        "description": "Cross-domain robotics, green technology, biotechnology, and autonomous systems.",
        "icon": "sparkles",
    },
]

# ---------------------------------------------------------------------------
# 2. SEED CATALOG OF BENCHMARK ROLES ACROSS DIVERSE PROFESSIONS
# ---------------------------------------------------------------------------

UNIVERSAL_ROLE_CATALOG = [
    # --- 1. Python Developer (IT) ---
    {
        "canonical_name": "Python Developer",
        "slug": "python-developer",
        "industry": "Information Technology",
        "domain": "Software Engineering",
        "role_family": "Software Development",
        "pathway_type": "individual_contributor",
        "description": "Designs, develops, tests, and deploys scalable backend services, RESTful APIs, data pipelines, and automation tools using Python.",
        "aliases": ["py developer", "python software engineer", "backend python developer", "python programmer", "python backend engineer"],
        "responsibilities": [
            "Develop clean, modular, and maintainable backend APIs using FastAPI and Django.",
            "Design relational database schemas and optimize query performance with PostgreSQL.",
            "Write comprehensive unit and integration tests using pytest and mock fixtures.",
            "Package and containerize applications with Docker and deploy to cloud environments.",
            "Implement asynchronous task queues and caching using Redis and Celery.",
        ],
        "key_tools": ["Python", "FastAPI", "Django", "PostgreSQL", "Docker", "pytest", "Git", "Redis"],
        "experience_min": 0,
        "experience_max": 8,
        "specializations": [
            {
                "name": "Web & API Engineering",
                "slug": "python-web-api",
                "description": "High-throughput REST and GraphQL backend services built with FastAPI, PostgreSQL, and Docker.",
                "badge": "Core Stack",
                "key_technologies": ["Python", "FastAPI", "PostgreSQL", "SQLAlchemy", "Docker", "Redis"],
            },
            {
                "name": "Data & Pipeline Automation",
                "slug": "python-data-pipeline",
                "description": "Data processing scripts, web scraping pipelines, and ETL workflows using pandas and asynchronous workers.",
                "badge": "High Demand",
                "key_technologies": ["Python", "Pandas", "Celery", "BeautifulSoup", "Airflow", "PostgreSQL"],
            },
        ],
        "career_levels": [
            {
                "level_number": 2,
                "level_name": "Fresher / Entry Level",
                "title": "Associate Python Developer",
                "typical_years_range": "0 – 1 Years",
                "responsibilities": ["Implement assigned endpoints", "Write unit test cases", "Follow code review feedback"],
                "decision_making": "Guided execution under direct supervision.",
                "practical_examples": ["Build a CRUD endpoint with request validation in FastAPI."],
                "qualifications": ["Bachelor's in Computer Science or equivalent practical portfolio."],
                "certifications": ["PCEP Certified Entry-Level Python Programmer (optional)"],
                "tools": ["Python", "FastAPI", "Git", "PostgreSQL"],
                "progression_requirements": ["Demonstrate independent bug fixing and end-to-end unit test writing."],
                "assessment_criteria": ["Correct syntax, clean function signatures, and passing automated test suites."],
            },
            {
                "level_number": 4,
                "level_name": "Mid-Level",
                "title": "Python Developer",
                "typical_years_range": "2 – 5 Years",
                "responsibilities": ["Own complete backend services", "Design DB schemas", "Optimize slow database queries"],
                "decision_making": "Routine independence on feature architecture and library selection.",
                "practical_examples": ["Design an asynchronous task worker with Redis and PostgreSQL transactions."],
                "qualifications": ["Proven track record of shipping production APIs."],
                "certifications": ["PCAP Certified Associate in Python Programming"],
                "tools": ["Python", "FastAPI", "Docker", "PostgreSQL", "Redis", "pytest"],
                "progression_requirements": ["Lead architectural reviews and mentor junior engineers."],
                "assessment_criteria": ["System resilience, concurrency handling, and API documentation clarity."],
            },
            {
                "level_number": 5,
                "level_name": "Senior",
                "title": "Senior Python Engineer",
                "typical_years_range": "5 – 8 Years",
                "responsibilities": ["Architect microservices systems", "Set coding standards", "Ensure security and performance"],
                "decision_making": "Technical authority on architecture, database scalability, and CI/CD.",
                "practical_examples": ["Architect a multi-tenant event-driven processing pipeline."],
                "qualifications": ["Extensive experience leading distributed system architecture."],
                "certifications": ["PCAD Certified Professional in Python Programming"],
                "tools": ["Python", "FastAPI", "Kubernetes", "AWS/GCP", "PostgreSQL", "Kafka"],
                "progression_requirements": ["Demonstrate cross-team technical governance and enterprise cost optimization."],
                "assessment_criteria": ["Fault tolerance, distributed transaction safety, and architectural trade-off analysis."],
            },
        ],
        "skills": [
            {
                "skill_uid": "SKL-PY-001",
                "name": "Python Language & OOP",
                "category": "Technical skills",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Proficient in Python syntax, object-oriented principles, generators, decorators, and type hinting.",
                "practical_task": "Write an abstract base repository class with type hints and generic models.",
                "assessment_method": "Code implementation and unit test verification.",
                "project_or_work_evidence": "Production GitHub pull request or tested library module.",
            },
            {
                "skill_uid": "SKL-PY-002",
                "name": "REST API Design & FastAPI",
                "category": "Technical skills",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Construct RESTful endpoints with Pydantic schema validation, dependency injection, and OpenAPI documentation.",
                "practical_task": "Build authenticated CRUD endpoints with rate limiting and structured error responses.",
                "assessment_method": "API test execution and schema inspection.",
                "project_or_work_evidence": "FastAPI service with passing pytest test suite.",
            },
            {
                "skill_uid": "SKL-PY-003",
                "name": "Relational Databases & PostgreSQL",
                "category": "Software and tools",
                "is_mandatory": "Mandatory",
                "proficiency_level": 3,
                "definition": "Write relational schemas, composite indexes, foreign key constraints, and SQL joins.",
                "practical_task": "Optimize a slow query using EXPLAIN ANALYZE and an appropriate index.",
                "assessment_method": "Database query plan analysis.",
                "project_or_work_evidence": "Alembic migration script and benchmarked SQL queries.",
            },
            {
                "skill_uid": "SKL-PY-004",
                "name": "Automated Testing & pytest",
                "category": "Practical operational skills",
                "is_mandatory": "Mandatory",
                "proficiency_level": 3,
                "definition": "Author isolated unit, integration, and fixture-driven tests with pytest.",
                "practical_task": "Write parametrized test cases verifying edge cases and exception handling.",
                "assessment_method": "Test suite coverage and assertion rigor.",
                "project_or_work_evidence": "Test directory with >80% statement coverage.",
            },
            {
                "skill_uid": "SKL-PY-005",
                "name": "Containerization & Docker",
                "category": "Software and tools",
                "is_mandatory": "Preferred",
                "proficiency_level": 3,
                "definition": "Build multi-stage Dockerfiles and multi-service docker-compose development environments.",
                "practical_task": "Package a FastAPI application into a minimal production Docker image.",
                "assessment_method": "Docker container build and security audit.",
                "project_or_work_evidence": "Dockerfile and docker-compose.yml configuration.",
            },
        ],
        "learning_stages": [
            {
                "stage_number": 1,
                "title": "Python Core & Modern Syntax",
                "description": "Master data structures, functions, OOP, exceptions, and virtual environments.",
                "why_needed": "Foundational code quality and readability required for all professional tasks.",
                "estimated_hours": 30,
                "topics": ["Type hinting", "List/dict comprehensions", "Classes and inheritance", "Context managers", "pip/venv"],
                "practical_exercises": ["Build a CLI task manager with JSON file persistence and error handling."],
                "real_world_assignments": ["Refactor a monolithic script into modular classes with unit tests."],
                "assessment_questions": [
                    {"question": "What is the difference between a list and a tuple in Python?", "options": ["Lists are immutable, tuples mutable", "Tuples are immutable, lists mutable", "Tuples can only store numbers", "No difference"], "answer": "Tuples are immutable, lists mutable", "explanation": "Tuples are fixed in size and cannot be modified after creation."}
                ],
                "completion_criteria": ["100% test pass on OOP exercises and clean linter run."],
                "skills_gained": ["Python Language & OOP"],
                "evidence_required": ["Git repository with CLI project."],
            },
            {
                "stage_number": 2,
                "title": "API Development with FastAPI & Databases",
                "description": "Build production-ready REST services with database persistence.",
                "why_needed": "APIs are the primary deliverable for professional backend developers.",
                "estimated_hours": 45,
                "topics": ["FastAPI routers", "Pydantic models", "SQLAlchemy ORM", "PostgreSQL joins", "Alembic migrations"],
                "practical_exercises": ["Create a multi-table CRUD application with relational foreign keys."],
                "real_world_assignments": ["Implement JWT authentication and role-based access control."],
                "assessment_questions": [
                    {"question": "How does FastAPI achieve automated request validation?", "options": ["Via eval()", "Through Pydantic type annotations", "Using regular expressions", "By SQL triggers"], "answer": "Through Pydantic type annotations", "explanation": "FastAPI parses type annotations using Pydantic to validate payload structures."}
                ],
                "completion_criteria": ["Deployable API service with OpenAPI documentation."],
                "skills_gained": ["REST API Design & FastAPI", "Relational Databases & PostgreSQL"],
                "evidence_required": ["Working API endpoints verified with automated pytest tests."],
            },
        ],
    },

    # --- 2. Financial Accountant (Banking & Financial Services) ---
    {
        "canonical_name": "Accountant",
        "slug": "accountant",
        "industry": "Banking and Financial Services",
        "domain": "Accounting & Financial Reporting",
        "role_family": "Accounting & Finance",
        "pathway_type": "licensing",
        "description": "Prepares financial statements, reconciles bank accounts, manages ledgers, and ensures tax and regulatory compliance.",
        "aliases": ["financial accountant", "staff accountant", "corporate accountant", "certified accountant", "cpa", "bookkeeper"],
        "responsibilities": [
            "Maintain general ledger accounts and post month-end journal entries.",
            "Prepare balance sheets, income statements, and cash flow statements in compliance with GAAP/IFRS.",
            "Reconcile bank accounts, credit cards, and intercompany transactions.",
            "Calculate tax liabilities and prepare filing schedules for sales tax, GST, and corporate income tax.",
            "Coordinate with external auditors during annual financial audits.",
        ],
        "key_tools": ["TallyPrime", "QuickBooks", "Microsoft Excel", "SAP ERP", "NetSuite", "Xero"],
        "experience_min": 0,
        "experience_max": 10,
        "specializations": [
            {
                "name": "Corporate Financial Reporting",
                "slug": "corporate-financial-reporting",
                "description": "General ledger accounting, monthly balance sheet closings, and statutory reporting under GAAP/IFRS.",
                "badge": "Core Practice",
                "key_technologies": ["GAAP/IFRS", "TallyPrime / SAP", "Advanced Excel (VLOOKUP, Pivot)", "Balance Sheet Reconciliation"],
            },
            {
                "name": "Taxation & Regulatory Compliance",
                "slug": "taxation-compliance",
                "description": "Direct and indirect tax computations, withholding taxes, GST/VAT filings, and statutory audits.",
                "badge": "Specialist",
                "key_technologies": ["Tax Filings", "GST / VAT", "Withholding Tax (TDS)", "Statutory Audit"],
            },
        ],
        "career_levels": [
            {
                "level_number": 2,
                "level_name": "Fresher / Entry Level",
                "title": "Junior Accountant / Accounts Associate",
                "typical_years_range": "0 – 1 Years",
                "responsibilities": ["Voucher entry and bank reconciliation", "Verify invoice receipts", "Maintain accounts payable/receivable records"],
                "decision_making": "Follow established accounting standard operating procedures under supervisor review.",
                "practical_examples": ["Reconcile a monthly bank statement with 150 transactions against the cash book."],
                "qualifications": ["Bachelor's in Commerce / Accounting / Finance."],
                "certifications": ["TallyPrime Certified / QuickBooks ProAdvisor (optional)"],
                "tools": ["TallyPrime", "QuickBooks", "Microsoft Excel"],
                "progression_requirements": ["Master month-end closing schedules and independent ledger balancing."],
                "assessment_criteria": ["Zero arithmetic errors, correct double-entry debit/credit classification."],
            },
            {
                "level_number": 4,
                "level_name": "Mid-Level",
                "title": "Senior Accountant",
                "typical_years_range": "2 – 5 Years",
                "responsibilities": ["Prepare quarterly financial statements", "Oversee depreciation schedules", "Lead tax filings"],
                "decision_making": "Autonomous application of accounting principles and revenue recognition rules.",
                "practical_examples": ["Prepare an adjusted trial balance and three-statement financial package."],
                "qualifications": ["B.Com / M.Com / Part-qualified CPA or Chartered Accountant."],
                "certifications": ["CPA / CA Inter / CMA / ACCA"],
                "tools": ["SAP ERP", "TallyPrime", "Microsoft Excel", "NetSuite"],
                "progression_requirements": ["Coordinate annual statutory audit and manage junior accountants."],
                "assessment_criteria": ["GAAP/IFRS compliance, audit trail integrity, and timely month-end close."],
            },
        ],
        "skills": [
            {
                "skill_uid": "SKL-ACC-001",
                "name": "General Ledger & Double-Entry Accounting",
                "category": "Core professional knowledge",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Proficient in recording debits and credits, adjusting journal entries, accruals, prepayments, and ledger posting.",
                "practical_task": "Post month-end accruals and depreciation entries into the general ledger.",
                "assessment_method": "Trial balance reconciliation exercise.",
                "project_or_work_evidence": "Reconciled trial balance spreadsheet and journal entry vouchers.",
            },
            {
                "skill_uid": "SKL-ACC-002",
                "name": "Financial Statement Preparation (GAAP/IFRS)",
                "category": "Domain knowledge",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Draft accurate Balance Sheets, Income Statements, and Cash Flow Statements adhering to accounting standards.",
                "practical_task": "Assemble a three-statement financial model from an unadjusted trial balance.",
                "assessment_method": "Financial statement accuracy and notes disclosure audit.",
                "project_or_work_evidence": "Audited year-end financial report package.",
            },
            {
                "skill_uid": "SKL-ACC-003",
                "name": "Bank & Ledger Reconciliation",
                "category": "Practical operational skills",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Identify and explain variances between internal ledger balances and external bank/vendor statements.",
                "practical_task": "Resolve outstanding checks, deposits in transit, and bank fees in a multi-currency reconciliation.",
                "assessment_method": "Reconciliation variance report inspection.",
                "project_or_work_evidence": "Signed monthly bank reconciliation statement.",
            },
            {
                "skill_uid": "SKL-ACC-004",
                "name": "Accounting Software (TallyPrime / QuickBooks / SAP)",
                "category": "Software and tools",
                "is_mandatory": "Mandatory",
                "proficiency_level": 3,
                "definition": "Operate enterprise accounting platforms to enter vouchers, manage charts of accounts, and extract reports.",
                "practical_task": "Configure a new company chart of accounts and generate profit & loss summaries.",
                "assessment_method": "Software practical task evaluation.",
                "project_or_work_evidence": "Accounting software ledger export and master setup report.",
            },
            {
                "skill_uid": "SKL-ACC-005",
                "name": "Tax Compliance & Statutory Filings",
                "category": "Regulatory and compliance knowledge",
                "is_mandatory": "Mandatory",
                "proficiency_level": 3,
                "definition": "Calculate corporate income tax, sales tax, VAT/GST, and withholding tax liabilities.",
                "practical_task": "Compute quarterly estimated tax liability and draft filing schedules.",
                "assessment_method": "Tax computation review against tax statutory code.",
                "project_or_work_evidence": "Filed tax return schedule with supporting documentation.",
            },
        ],
        "learning_stages": [
            {
                "stage_number": 1,
                "title": "Double-Entry Accounting & Bookkeeping Fundamentals",
                "description": "Understand the accounting equation, debits and credits, journal vouchers, and ledger posting.",
                "why_needed": "The foundation for all commercial and corporate finance workflows.",
                "estimated_hours": 35,
                "topics": ["Accounting equation", "Debit/Credit rules", "Journal entries", "Cash vs Accrual", "Bank reconciliation"],
                "practical_exercises": ["Record 30 daily transactions and prepare a trial balance."],
                "real_world_assignments": ["Reconcile bank statement with ledger discrepancies."],
                "assessment_questions": [
                    {"question": "When an asset increases in double-entry bookkeeping, is it debited or credited?", "options": ["Debited", "Credited", "Neither", "Both"], "answer": "Debited", "explanation": "In standard double-entry bookkeeping, an increase in an asset is recorded as a debit."}
                ],
                "completion_criteria": ["Balanced trial balance with zero unexplained discrepancy."],
                "skills_gained": ["General Ledger & Double-Entry Accounting", "Bank & Ledger Reconciliation"],
                "evidence_required": ["Completed trial balance workbook."],
            },
            {
                "stage_number": 2,
                "title": "Financial Statement Compilation & Standards",
                "description": "Compile Income Statement, Balance Sheet, and Cash Flow Statement under GAAP/IFRS.",
                "why_needed": "Statutory reporting and executive decision-making require standardized statements.",
                "estimated_hours": 45,
                "topics": ["Revenue recognition", "Depreciation methods", "Working capital", "Cash flow indirect method"],
                "practical_exercises": ["Build a balance sheet from an adjusted trial balance."],
                "real_world_assignments": ["Prepare a monthly executive financial review deck."],
                "assessment_questions": [
                    {"question": "Which financial statement reports a company's financial position at a specific point in time?", "options": ["Income Statement", "Balance Sheet", "Cash Flow Statement", "Statement of Retained Earnings"], "answer": "Balance Sheet", "explanation": "The Balance Sheet is a snapshot of assets, liabilities, and equity at a specific point in time."}
                ],
                "completion_criteria": ["Correctly balanced three-statement model."],
                "skills_gained": ["Financial Statement Preparation (GAAP/IFRS)"],
                "evidence_required": ["Three-statement financial package spreadsheet."],
            },
        ],
    },

    # --- 3. Mechanical Engineer (Automobile & Aerospace / Manufacturing) ---
    {
        "canonical_name": "Mechanical Engineer",
        "slug": "mechanical-engineer",
        "industry": "Automobile and Aerospace",
        "domain": "Mechanical & Structural Design",
        "role_family": "Mechanical Engineering",
        "pathway_type": "technical_specialist",
        "description": "Designs, models, analyzes, and tests mechanical components, machinery, thermal systems, and manufacturing fixtures.",
        "aliases": ["design engineer", "mechanical design engineer", "cad engineer", "mechanical systems engineer", "product design engineer"],
        "responsibilities": [
            "Create parametric 3D CAD models, assembly hierarchies, and 2D engineering drawings.",
            "Apply Geometric Dimensioning and Tolerancing (GD&T) according to ASME Y14.5 standards.",
            "Perform finite element stress, thermal, and deflection simulations using FEA software.",
            "Select engineering materials based on yield strength, fatigue limit, thermal expansion, and cost.",
            "Collaborate with manufacturing teams to resolve Design for Manufacturability (DFM) constraints.",
        ],
        "key_tools": ["SolidWorks", "AutoCAD", "PTC Creo", "ANSYS Workbench", "CATIA", "MATLAB / Simulink"],
        "experience_min": 0,
        "experience_max": 10,
        "specializations": [
            {
                "name": "CAD & Product Design",
                "slug": "cad-product-design",
                "description": "Parametric 3D solid modeling, sheet metal design, plastic injection mold parts, and GD&T drafting.",
                "badge": "Core Design",
                "key_technologies": ["SolidWorks", "ASME Y14.5 GD&T", "DFM / DFA", "AutoCAD"],
            },
            {
                "name": "Finite Element Analysis & Simulation",
                "slug": "fea-simulation",
                "description": "Linear and non-linear structural stress analysis, modal frequency analysis, and thermal simulation.",
                "badge": "Analysis",
                "key_technologies": ["ANSYS Workbench", "Stress Analysis", "Fatigue Simulation", "Thermal FEA"],
            },
        ],
        "career_levels": [
            {
                "level_number": 2,
                "level_name": "Fresher / Entry Level",
                "title": "Graduate Mechanical Engineer",
                "typical_years_range": "0 – 1 Years",
                "responsibilities": ["Detail 2D drafting from 3D models", "Perform basic tolerance stack-up checks", "Assist in prototype assembly testing"],
                "decision_making": "Work under senior design engineer guidance following corporate engineering drafting standards.",
                "practical_examples": ["Model a bracket assembly in SolidWorks with proper feature history and create manufacturing drawings."],
                "qualifications": ["Bachelor's in Mechanical / Aerospace / Automotive Engineering."],
                "certifications": ["CSWA (Certified SolidWorks Associate)"],
                "tools": ["SolidWorks", "AutoCAD", "Excel"],
                "progression_requirements": ["Demonstrate independent 3D parametric modeling and ASME GD&T drawing release."],
                "assessment_criteria": ["Fully defined sketches, proper dimensioning, and interference-free assemblies."],
            },
            {
                "level_number": 4,
                "level_name": "Mid-Level",
                "title": "Mechanical Design Engineer",
                "typical_years_range": "2 – 5 Years",
                "responsibilities": ["Lead sub-assembly design", "Conduct structural FEA simulations", "Specify supplier manufacturing tolerances"],
                "decision_making": "Autonomous component sizing, material specification, and safety factor validation.",
                "practical_examples": ["Execute FEA stress optimization to reduce part mass by 15% while preserving safety factor > 2.0."],
                "qualifications": ["B.Tech / M.Tech in Mechanical Engineering with 2+ years CAD/FEA experience."],
                "certifications": ["CSWP (Certified SolidWorks Professional) / FE exam"],
                "tools": ["SolidWorks", "ANSYS Workbench", "CATIA"],
                "progression_requirements": ["Lead complex system design and cross-functional manufacturing handoff."],
                "assessment_criteria": ["Simulation accuracy against physical tests, DFM compliance, and cost efficiency."],
            },
        ],
        "skills": [
            {
                "skill_uid": "SKL-MECH-001",
                "name": "3D Parametric CAD Modeling (SolidWorks / Creo)",
                "category": "Technical skills",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Build fully parametric solid, surface, and sheet metal parts and complex multi-component assemblies.",
                "practical_task": "Model a sheet metal enclosure with punch features, bend allowances, and flat pattern export.",
                "assessment_method": "CAD model inspection and assembly constraint check.",
                "project_or_work_evidence": "SolidWorks .SLDPRT / .SLDASM portfolio files.",
            },
            {
                "skill_uid": "SKL-MECH-002",
                "name": "Geometric Dimensioning & Tolerancing (GD&T)",
                "category": "Core professional knowledge",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Apply datum references, position tolerances, perpendicularity, parallelism, and MMC modifiers per ASME Y14.5.",
                "practical_task": "Create a fully toleranced manufacturing drawing for a precision machined shaft with bearing fits.",
                "assessment_method": "Drawing audit against ASME Y14.5 standard.",
                "project_or_work_evidence": "Production 2D manufacturing drawing release.",
            },
            {
                "skill_uid": "SKL-MECH-003",
                "name": "Finite Element Analysis (ANSYS / FEA)",
                "category": "Analytical skills",
                "is_mandatory": "Mandatory",
                "proficiency_level": 3,
                "definition": "Set up mesh sizing, boundary constraints, external loads, and evaluate von Mises stress and safety factors.",
                "practical_task": "Perform a structural static analysis on a load-bearing crane hook to identify stress concentrations.",
                "assessment_method": "FEA simulation report and mesh convergence study.",
                "project_or_work_evidence": "ANSYS simulation project and validation report.",
            },
            {
                "skill_uid": "SKL-MECH-004",
                "name": "Design for Manufacturability (DFM / DFA)",
                "category": "Practical operational skills",
                "is_mandatory": "Mandatory",
                "proficiency_level": 3,
                "definition": "Adapt component designs for CNC machining, sheet metal stamping, injection molding, and rapid assembly.",
                "practical_task": "Redesign a cast housing part for 3-axis CNC milling with standardized tool radii.",
                "assessment_method": "Manufacturing cost and tooling feasibility evaluation.",
                "project_or_work_evidence": "Before-and-after DFM revision notes and cost reduction summary.",
            },
        ],
        "learning_stages": [
            {
                "stage_number": 1,
                "title": "Parametric CAD & Engineering Drafting",
                "description": "Master sketch constraints, solid extrusions, revolves, patterns, and 2D drawing projections.",
                "why_needed": "Digital CAD models are the universal language of mechanical engineering production.",
                "estimated_hours": 40,
                "topics": ["Sketch geometry constraints", "Extrude / Revolve / Sweep", "Assembly mates", "2D projection views", "BOM tables"],
                "practical_exercises": ["Model a mechanical gearbox with 5 interconnected parts."],
                "real_world_assignments": ["Produce an inspection-ready 2D drawing of a machined component."],
                "assessment_questions": [
                    {"question": "What is the purpose of GD&T in mechanical design?", "options": ["To make drawings look neat", "To clearly communicate allowable geometric variations and ensure part interchangeability", "To calculate material cost", "To select paint color"], "answer": "To clearly communicate allowable geometric variations and ensure part interchangeability", "explanation": "GD&T explicitly defines permissible variations in geometry, ensuring parts fit and function as intended."}
                ],
                "completion_criteria": ["Fully defined CAD models with zero sketch under-constraints."],
                "skills_gained": ["3D Parametric CAD Modeling (SolidWorks / Creo)", "Geometric Dimensioning & Tolerancing (GD&T)"],
                "evidence_required": ["SolidWorks assembly package with 2D drawings."],
            },
        ],
    },

    # --- 4. Registered Nurse (Healthcare & Life Sciences) ---
    {
        "canonical_name": "Registered Nurse",
        "slug": "registered-nurse",
        "industry": "Healthcare and Life Sciences",
        "domain": "Clinical Nursing & Patient Care",
        "role_family": "Nursing & Clinical Care",
        "pathway_type": "licensing",
        "description": "Provides compassionate, evidence-based patient care, administers medications, monitors clinical status, and coordinates interdisciplinary treatment.",
        "aliases": ["staff nurse", "clinical nurse", "rn", "bedside nurse", "inpatient nurse"],
        "responsibilities": [
            "Conduct comprehensive clinical patient assessments and document vital signs.",
            "Administer medications through oral, IV, and subcutaneous routes adhering to the 'Six Rights'.",
            "Monitor patient hemodynamic stability and escalate clinical deteriorations using early warning scores.",
            "Develop, execute, and evaluate individualized patient nursing care plans.",
            "Educate patients and families on post-discharge medication management and rehabilitation.",
        ],
        "key_tools": ["Epic EHR", "Cerner EHR", "IV Infusion Pumps", "Cardiac Monitors", "Glucometers", "Pulse Oximeters"],
        "experience_min": 0,
        "experience_max": 10,
        "specializations": [
            {
                "name": "Inpatient Medical-Surgical Nursing",
                "slug": "med-surg-nursing",
                "description": "Acute care for adult patients with varied medical conditions, pre- and post-operative monitoring.",
                "badge": "Core Clinical",
                "key_technologies": ["EHR Documentation", "Post-Op Wound Care", "IV Medication Administration", "Patient Education"],
            },
            {
                "name": "Critical Care & ICU Nursing",
                "slug": "critical-care-nursing",
                "description": "Intensive monitoring of hemodynamically unstable patients, ventilators, and vasoactive infusions.",
                "badge": "Intensive Care",
                "key_technologies": ["Arterial Lines", "Mechanical Ventilation", "Cardiac Rhythms", "Vasoactive Titrations"],
            },
        ],
        "career_levels": [
            {
                "level_number": 2,
                "level_name": "Fresher / Entry Level",
                "title": "Graduate Staff Nurse (RN)",
                "typical_years_range": "0 – 1 Years",
                "responsibilities": ["Routine patient assessments", "Medication administration under preceptor", "Clinical EHR charting"],
                "decision_making": "Follow hospital clinical protocols with assigned preceptor supervision.",
                "practical_examples": ["Safely administer IV piggyback antibiotics following aseptic technique."],
                "qualifications": ["Associate Degree in Nursing (ADN) or Bachelor of Science in Nursing (BSN)."],
                "certifications": ["RN License (State / National Board)", "BLS (Basic Life Support)"],
                "tools": ["Epic / Cerner EHR", "IV Pumps", "Vital Signs Monitors"],
                "progression_requirements": ["Complete nurse residency program and take independent patient assignments."],
                "assessment_criteria": ["Safe medication administration, accurate EHR charting, and timely vital sign escalation."],
            },
        ],
        "skills": [
            {
                "skill_uid": "SKL-RN-001",
                "name": "Patient Clinical Assessment & Triage",
                "category": "Core professional knowledge",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Perform head-to-toe physical examinations, identify abnormal breath/heart sounds, and assess pain levels.",
                "practical_task": "Conduct a primary physical assessment on an admitted patient and calculate MEWS score.",
                "assessment_method": "Clinical simulation assessment and preceptor evaluation.",
                "project_or_work_evidence": "Comprehensive nursing assessment chart in EHR simulator.",
            },
            {
                "skill_uid": "SKL-RN-002",
                "name": "Safe Medication Administration & IV Therapy",
                "category": "Practical operational skills",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Verify right patient, medication, dose, route, time, and documentation; set up IV lines and prime tubing.",
                "practical_task": "Calculate IV flow rate, program an infusion pump, and administer prescribed medication.",
                "assessment_method": "Medication pass skills competency validation.",
                "project_or_work_evidence": "Preceptor-signed medication competency checklist.",
            },
            {
                "skill_uid": "SKL-RN-003",
                "name": "Electronic Health Record (EHR) Documentation",
                "category": "Software and tools",
                "is_mandatory": "Mandatory",
                "proficiency_level": 3,
                "definition": "Accurately chart assessments, interventions, medication administration records (eMAR), and intake/output in Epic/Cerner.",
                "practical_task": "Document a full shift assessment, care plan, and handover summary in EHR software.",
                "assessment_method": "Documentation completeness and compliance audit.",
                "project_or_work_evidence": "De-identified EHR chart record demonstrating SOAP/ISBAR standards.",
            },
            {
                "skill_uid": "SKL-RN-004",
                "name": "Patient & Family Health Education",
                "category": "Communication skills",
                "is_mandatory": "Mandatory",
                "proficiency_level": 3,
                "definition": "Communicate complex medical care instructions and lifestyle modifications using the teach-back method.",
                "practical_task": "Deliver discharge instructions for a newly diagnosed diabetic patient regarding insulin administration.",
                "assessment_method": "Simulated patient education role-play.",
                "project_or_work_evidence": "Patient educational material delivery notes in clinical log.",
            },
        ],
        "learning_stages": [
            {
                "stage_number": 1,
                "title": "Clinical Assessment & Patient Care Fundamentals",
                "description": "Master physical examination techniques, vital signs monitoring, aseptic principles, and documentation.",
                "why_needed": "Essential clinical baseline to prevent medical errors and recognize early patient deterioration.",
                "estimated_hours": 50,
                "topics": ["Head-to-toe assessment", "Infection control & PPE", "Vital signs interpretation", "ISBAR handover communication"],
                "practical_exercises": ["Perform and chart a full clinical vital sign assessment on a patient simulation."],
                "real_world_assignments": ["Draft an ISBAR clinical handover scenario for a deteriorating patient."],
                "assessment_questions": [
                    {"question": "What are the 'Six Rights' of medication administration?", "options": ["Right patient, medication, dose, route, time, documentation", "Right doctor, nurse, clinic, bed, shift, time", "Right pharmacy, drug, cost, insurance, doctor, room", "Right syringe, needle, swab, alcohol, bandage, glove"], "answer": "Right patient, medication, dose, route, time, documentation", "explanation": "The six rights are the standard clinical safety protocol before administering any medication."}
                ],
                "completion_criteria": ["100% score on medication calculation and aseptic simulation check."],
                "skills_gained": ["Patient Clinical Assessment & Triage", "Electronic Health Record (EHR) Documentation"],
                "evidence_required": ["Clinical skills validation log."],
            },
        ],
    },

    # --- 5. UI/UX Designer (Design & Technology) ---
    {
        "canonical_name": "UI/UX Designer",
        "slug": "ui-ux-designer",
        "industry": "Information Technology",
        "domain": "Product & User Experience Design",
        "role_family": "Product Design",
        "pathway_type": "individual_contributor",
        "description": "Designs intuitive user experiences, interactive prototypes, design systems, and conducts user research.",
        "aliases": ["product designer", "ux designer", "ui designer", "interaction designer", "user experience architect"],
        "responsibilities": [
            "Conduct qualitative user interviews, usability tests, and card sorting exercises.",
            "Create low-fidelity wireframes, user flow diagrams, and information architectures.",
            "Design polished, high-fidelity UI screens in Figma following responsive design principles.",
            "Maintain design system component libraries, design tokens, and style guides.",
            "Collaborate with frontend engineers to inspect implemented UI against design specs.",
        ],
        "key_tools": ["Figma", "Adobe XD", "Miro", "Protopie", "Maze", "Notion"],
        "experience_min": 0,
        "experience_max": 8,
        "specializations": [
            {
                "name": "Product Design & Design Systems",
                "slug": "product-design-systems",
                "description": "End-to-end web & mobile product design with scalable component libraries and auto-layout tokens.",
                "badge": "Core Design",
                "key_technologies": ["Figma Auto-Layout", "Design Tokens", "Component Variants", "Responsive Layouts"],
            },
            {
                "name": "UX Research & Usability Testing",
                "slug": "ux-research-testing",
                "description": "User journey mapping, quantitative usability benchmarking, heuristics, and user test facilitation.",
                "badge": "Research",
                "key_technologies": ["User Interviews", "Usability Testing (Maze)", "Heuristic Evaluation", "Information Architecture"],
            },
        ],
        "career_levels": [
            {
                "level_number": 2,
                "level_name": "Fresher / Entry Level",
                "title": "Junior UI/UX Designer",
                "typical_years_range": "0 – 1 Years",
                "responsibilities": ["Design interface components", "Prepare interactive prototypes", "Create user flow diagrams"],
                "decision_making": "Follow established product design systems and brand guidelines.",
                "practical_examples": ["Build a multi-screen mobile onboarding flow with interactive Figma component variants."],
                "qualifications": ["Bachelor's in Design / HCI / Arts or verified UI/UX project portfolio."],
                "certifications": ["Google UX Design Professional Certificate (optional)"],
                "tools": ["Figma", "FigJam", "Miro"],
                "progression_requirements": ["Conduct independent usability tests and design end-to-end features."],
                "assessment_criteria": ["Visual hierarchy, spacing consistency, accessible color contrast (WCAG AA)."],
            },
        ],
        "skills": [
            {
                "skill_uid": "SKL-UX-001",
                "name": "Figma & Component Design Systems",
                "category": "Software and tools",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Build scalable auto-layout components, interactive variants, properties, and design tokens.",
                "practical_task": "Create a responsive form component with default, hover, focus, disabled, and error states.",
                "assessment_method": "Component architecture review in Figma.",
                "project_or_work_evidence": "Published Figma community file or portfolio case study link.",
            },
            {
                "skill_uid": "SKL-UX-002",
                "name": "Wireframing & Information Architecture",
                "category": "Technical skills",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Structure application navigation, sitemaps, user flow diagrams, and low-fidelity prototypes.",
                "practical_task": "Design a 6-step checkout user flow diagram mapping error paths and edge states.",
                "assessment_method": "Information architecture logic and usability flow check.",
                "project_or_work_evidence": "User flow diagram in FigJam / Miro.",
            },
            {
                "skill_uid": "SKL-UX-003",
                "name": "User Research & Usability Testing",
                "category": "Analytical skills",
                "is_mandatory": "Mandatory",
                "proficiency_level": 3,
                "definition": "Design test protocols, recruit participants, conduct usability tests, and synthesize insights.",
                "practical_task": "Run an unmoderated usability study with 5 participants and synthesize a SUS score report.",
                "assessment_method": "Usability test report and affinity diagram inspection.",
                "project_or_work_evidence": "Usability study presentation deck with actionable recommendations.",
            },
        ],
        "learning_stages": [
            {
                "stage_number": 1,
                "title": "UX Foundations & Figma Mastery",
                "description": "Learn typography, color theory, layout grids, visual hierarchy, and Figma tools.",
                "why_needed": "Essential design craftsmanship to create production-quality digital interfaces.",
                "estimated_hours": 35,
                "topics": ["Auto-layout", "Variants", "Typography scales", "WCAG accessibility", "Grids"],
                "practical_exercises": ["Recreate a popular mobile app screen pixel-for-pixel using auto-layout."],
                "real_world_assignments": ["Design a responsive SaaS landing page in desktop and mobile viewports."],
                "assessment_questions": [
                    {"question": "What is the primary benefit of using Figma Auto-Layout?", "options": ["It changes font colors automatically", "It creates responsive layouts that adapt dynamically as content changes", "It writes CSS code", "It translates text into other languages"], "answer": "It creates responsive layouts that adapt dynamically as content changes", "explanation": "Auto-layout applies flexbox-like container behavior so UI elements resize and wrap predictably."}
                ],
                "completion_criteria": ["Clean component library passing WCAG 2.1 AA color contrast."],
                "skills_gained": ["Figma & Component Design Systems"],
                "evidence_required": ["Figma project link with interactive prototype."],
            },
        ],
    },

    # --- 6. HR Executive / HR Generalist (Human Resources) ---
    {
        "canonical_name": "HR Executive",
        "slug": "hr-executive",
        "industry": "Human Resources",
        "domain": "Talent Operations & HRBP",
        "role_family": "Human Resources",
        "pathway_type": "management",
        "description": "Coordinates full-cycle recruitment, employee onboarding, attendance/leave management, and labor law compliance.",
        "aliases": ["hr generalist", "human resources associate", "talent acquisition executive", "hr operations specialist", "people ops coordinator"],
        "responsibilities": [
            "Source, screen, and interview candidates for open job vacancies across departments.",
            "Manage employee onboarding, document verification, and orientation workflows.",
            "Track employee attendance, leave policies, and coordinate monthly payroll inputs.",
            "Address employee grievances and facilitate constructive employee relations.",
            "Ensure statutory labor law compliance (PF, ESI, gratuity, statutory registers).",
        ],
        "key_tools": ["LinkedIn Recruiter", "Keka HR", "Workday", "BambooHR", "Greenhouse", "Microsoft Excel"],
        "experience_min": 0,
        "experience_max": 8,
        "specializations": [
            {
                "name": "Talent Acquisition & Sourcing",
                "slug": "talent-acquisition",
                "description": "Active sourcing on job boards, candidate screening, interview scheduling, and offer negotiation.",
                "badge": "Recruitment",
                "key_technologies": ["LinkedIn Recruiter", "ATS Systems (Greenhouse/Lever)", "Job Portals (Naukri/Indeed)", "Behavioral Interviewing"],
            },
            {
                "name": "HR Operations & Compliance",
                "slug": "hr-operations-compliance",
                "description": "Employee lifecycle management, HR policies, payroll coordination, and labor compliance.",
                "badge": "Operations",
                "key_technologies": ["HRIS (Keka/Workday)", "Statutory Compliance", "Payroll Inputs", "Employee Grievance Handling"],
            },
        ],
        "career_levels": [
            {
                "level_number": 2,
                "level_name": "Fresher / Entry Level",
                "title": "Junior HR Executive / HR Trainee",
                "typical_years_range": "0 – 1 Years",
                "responsibilities": ["Screen resumes against job descriptions", "Coordinate interview schedules", "Prepare employee welcome kits"],
                "decision_making": "Follow standardized recruiting scripts and company HR policies under manager review.",
                "practical_examples": ["Screen 50 candidate profiles on LinkedIn for a specific job requirement and shortlist 10 qualified candidates."],
                "qualifications": ["Bachelor's in HR / Business Administration / Psychology / Commerce."],
                "certifications": ["SHRM-CP (optional)"],
                "tools": ["LinkedIn Recruiter", "Google Workspace", "Microsoft Excel"],
                "progression_requirements": ["Independently close mid-level job vacancies within target time-to-hire."],
                "assessment_criteria": ["Screening accuracy, candidate communication professionalism, and data integrity."],
            },
        ],
        "skills": [
            {
                "skill_uid": "SKL-HR-001",
                "name": "Talent Sourcing & Candidate Screening",
                "category": "Core professional knowledge",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Craft Boolean search strings, source active/passive talent, screen resumes, and conduct initial phone screens.",
                "practical_task": "Draft a structured phone screen scorecard and evaluate candidate fit for a target role.",
                "assessment_method": "Recruiting pipeline metrics and interview evaluation audit.",
                "project_or_work_evidence": "Candidate pipeline tracking sheet and interview scorecard summary.",
            },
            {
                "skill_uid": "SKL-HR-002",
                "name": "HR Information Systems (HRIS) & ATS",
                "category": "Software and tools",
                "is_mandatory": "Mandatory",
                "proficiency_level": 3,
                "definition": "Operate ATS platforms to manage candidate pipelines, track job postings, and log applicant status.",
                "practical_task": "Configure a job requisition in an ATS with hiring team stages and automated candidate notifications.",
                "assessment_method": "ATS workflow configuration review.",
                "project_or_work_evidence": "Requisition setup report and candidate stage funnel analysis.",
            },
            {
                "skill_uid": "SKL-HR-003",
                "name": "Labor Law & Statutory Compliance",
                "category": "Regulatory and compliance knowledge",
                "is_mandatory": "Mandatory",
                "proficiency_level": 3,
                "definition": "Maintain workplace compliance with applicable statutory employment laws, wage regulations, and leave rules.",
                "practical_task": "Audit an employee roster for compliance with statutory benefit deductions and leave carryovers.",
                "assessment_method": "Statutory audit simulation.",
                "project_or_work_evidence": "HR compliance audit report with corrective action items.",
            },
        ],
        "learning_stages": [
            {
                "stage_number": 1,
                "title": "Recruitment Lifecycle & Sourcing Techniques",
                "description": "Understand hiring funnels, job descriptions, Boolean search queries, and candidate screening.",
                "why_needed": "Accurate talent discovery directly drives business productivity.",
                "estimated_hours": 30,
                "topics": ["Boolean operators", "Job requisition drafting", "Candidate outreach", "Phone screening"],
                "practical_exercises": ["Write 5 Boolean search strings for complex technical and sales roles."],
                "real_world_assignments": ["Conduct a simulated 15-minute phone screening interview and produce a scorecard."],
                "assessment_questions": [
                    {"question": "What is the purpose of a Boolean search in talent acquisition?", "options": ["To filter candidates by combining keywords with operators like AND, OR, NOT", "To calculate salary taxes", "To schedule calendar meetings", "To run background checks"], "answer": "To filter candidates by combining keywords with operators like AND, OR, NOT", "explanation": "Boolean operators enable precise searches across large candidate databases like LinkedIn."}
                ],
                "completion_criteria": ["Complete candidate pipeline simulation with qualified shortlists."],
                "skills_gained": ["Talent Sourcing & Candidate Screening"],
                "evidence_required": ["Documented search strings and candidate screening scorecard."],
            },
        ],
    },

    # --- 7. Civil Engineer (Construction & Civil Engineering) ---
    {
        "canonical_name": "Civil Engineer",
        "slug": "civil-engineer",
        "industry": "Construction and Civil Engineering",
        "domain": "Structural & Civil Infrastructure",
        "role_family": "Civil Engineering",
        "pathway_type": "licensing",
        "description": "Plans, designs, constructs, and manages infrastructure projects including buildings, roads, bridges, and water systems.",
        "aliases": ["structural engineer", "site civil engineer", "construction engineer", "project civil engineer"],
        "responsibilities": [
            "Perform structural calculations and prepare detailed construction drawings in AutoCAD.",
            "Conduct soil mechanics, load-bearing capacity, and geotechnical assessments.",
            "Estimate material quantities, labor costs, and prepare Bill of Quantities (BOQ).",
            "Supervise on-site construction quality, concrete pouring, and safety compliance.",
            "Verify compliance with national building codes (NBC / ACI / Eurocodes).",
        ],
        "key_tools": ["AutoCAD Civil 3D", "STAAD.Pro", "ETABS", "Revit", "Microsoft Project", "Primavera P6"],
        "experience_min": 0,
        "experience_max": 10,
        "specializations": [
            {
                "name": "Structural Analysis & Design",
                "slug": "structural-analysis",
                "description": "Reinforced concrete (RCC) and structural steel analysis, load distribution, and seismic design.",
                "badge": "Core Civil",
                "key_technologies": ["STAAD.Pro / ETABS", "RCC Design (IS 456 / ACI)", "Steel Connections", "AutoCAD"],
            },
            {
                "name": "Site Construction & Quantity Surveying",
                "slug": "construction-site-management",
                "description": "On-site quality supervision, concrete batch inspection, contractor billing, and BOQ estimation.",
                "badge": "Site Execution",
                "key_technologies": ["Bill of Quantities (BOQ)", "Site Safety / Quality Check", "Project Scheduling (MS Project)"],
            },
        ],
        "career_levels": [
            {
                "level_number": 2,
                "level_name": "Fresher / Entry Level",
                "title": "Graduate Site Engineer",
                "typical_years_range": "0 – 1 Years",
                "responsibilities": ["Daily site inspection and labor logs", "Check reinforcement steel rebar placement", "Perform slump and cube tests"],
                "decision_making": "Follow construction blueprints and project manager directives.",
                "practical_examples": ["Calculate reinforcement rebar quantities from an RCC beam detail drawing."],
                "qualifications": ["Bachelor's in Civil Engineering."],
                "certifications": ["FE Exam (optional)"],
                "tools": ["AutoCAD", "Excel", "Total Station"],
                "progression_requirements": ["Demonstrate independent site coordination and structural calculation verification."],
                "assessment_criteria": ["Accurate bar bending schedules and zero non-conformance on concrete slump checks."],
            },
        ],
        "skills": [
            {
                "skill_uid": "SKL-CIV-001",
                "name": "Structural Analysis (STAAD.Pro / ETABS)",
                "category": "Technical skills",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Model 3D building frames, define dead/live/wind/seismic loads, and analyze shear forces and bending moments.",
                "practical_task": "Model a G+3 commercial building frame in STAAD.Pro and check maximum column moments.",
                "assessment_method": "Structural model analysis check and deflection validation.",
                "project_or_work_evidence": "STAAD.Pro structural analysis model file and output calculation report.",
            },
            {
                "skill_uid": "SKL-CIV-002",
                "name": "Construction Drafting & AutoCAD",
                "category": "Software and tools",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Draft architectural plans, structural foundation layouts, cross-sections, and bar bending details in AutoCAD.",
                "practical_task": "Draft a complete RCC slab reinforcement drawing with cut-off points and lap lengths.",
                "assessment_method": "AutoCAD DWG drawing audit against standard building codes.",
                "project_or_work_evidence": "Published .DWG construction drawing sheet.",
            },
            {
                "skill_uid": "SKL-CIV-003",
                "name": "Quantity Estimation & BOQ Preparation",
                "category": "Analytical skills",
                "is_mandatory": "Mandatory",
                "proficiency_level": 3,
                "definition": "Calculate concrete volume, steel reinforcement tonnage, formwork area, and estimate total cost.",
                "practical_task": "Prepare an itemized Bill of Quantities (BOQ) with unit rates for a commercial foundation structure.",
                "assessment_method": "Quantity takeoff reconciliation against structural blueprints.",
                "project_or_work_evidence": "Excel Bill of Quantities with rate analysis.",
            },
        ],
        "learning_stages": [
            {
                "stage_number": 1,
                "title": "Structural Mechanics & Concrete Technology",
                "description": "Understand stress-strain relations, bending moments, shear forces, and concrete mix design.",
                "why_needed": "Structural safety and stability are non-negotiable legal and engineering imperatives.",
                "estimated_hours": 40,
                "topics": ["Shear force & bending moment diagrams", "RCC principles", "Mix design (M25/M30)", "Bar bending schedules"],
                "practical_exercises": ["Draw shear force and bending moment diagrams for continuous beams."],
                "real_world_assignments": ["Prepare a detailed bar bending schedule for a multi-span bridge deck."],
                "assessment_questions": [
                    {"question": "What is the primary function of steel rebar in reinforced concrete?", "options": ["To resist tensile forces that concrete alone cannot withstand", "To make concrete lighter", "To prevent water seepage", "To accelerate curing"], "answer": "To resist tensile forces that concrete alone cannot withstand", "explanation": "Concrete has high compressive strength but low tensile strength; steel handles tensile stresses."}
                ],
                "completion_criteria": ["Correct structural calculation sheets with verified safety factors."],
                "skills_gained": ["Structural Analysis (STAAD.Pro / ETABS)", "Quantity Estimation & BOQ Preparation"],
                "evidence_required": ["Structural calculation dossier and verified drawings."],
            },
        ],
    },

    # --- 8. Data Analyst (Data & Analytics) ---
    {
        "canonical_name": "Data Analyst",
        "slug": "data-analyst",
        "industry": "Information Technology",
        "domain": "Data & Analytics",
        "role_family": "Data Analytics",
        "pathway_type": "individual_contributor",
        "description": "Transforms raw operational and market data into actionable business intelligence dashboards, KPI reports, and statistical insights.",
        "aliases": ["business data analyst", "bi analyst", "analytics specialist", "reporting analyst", "data specialist"],
        "responsibilities": [
            "Write complex SQL queries (CTEs, window functions, aggregations) to extract data from data warehouses.",
            "Design interactive, automated executive dashboards in Power BI and Tableau.",
            "Perform exploratory data analysis and statistical validation using Python / Pandas.",
            "Cleanse and transform messy datasets, resolving duplicates and missing values.",
            "Translate business stakeholder questions into measurable metrics and data models.",
        ],
        "key_tools": ["SQL", "Power BI", "Tableau", "Python (Pandas)", "Microsoft Excel", "Snowflake / BigQuery"],
        "experience_min": 0,
        "experience_max": 8,
        "specializations": [
            {
                "name": "Business Intelligence & Reporting",
                "slug": "bi-reporting",
                "description": "Enterprise KPI dashboards, data modeling with star schemas, and automated stakeholder reporting in Power BI.",
                "badge": "Core Stack",
                "key_technologies": ["SQL", "Power BI / DAX", "Data Modeling (Star Schema)", "Tableau"],
            },
            {
                "name": "Product & Growth Analytics",
                "slug": "product-analytics",
                "description": "Cohort analysis, customer retention, funnel conversion, and A/B test hypothesis evaluation in Python.",
                "badge": "Product Growth",
                "key_technologies": ["Python / Pandas", "SQL", "A/B Testing", "Funnel Analytics"],
            },
        ],
        "career_levels": [
            {
                "level_number": 2,
                "level_name": "Fresher / Entry Level",
                "title": "Junior Data Analyst",
                "typical_years_range": "0 – 1 Years",
                "responsibilities": ["Write data extraction queries", "Update weekly dashboard metrics", "Perform data quality checks"],
                "decision_making": "Execute predefined reporting workflows under senior analyst supervision.",
                "practical_examples": ["Write a SQL query using window functions to calculate monthly rolling user retention."],
                "qualifications": ["Bachelor's in Mathematics / Statistics / Computer Science / Engineering / Economics."],
                "certifications": ["Microsoft Certified: Power BI Data Analyst Associate (PL-300)"],
                "tools": ["SQL", "Power BI", "Excel", "Python"],
                "progression_requirements": ["Design end-to-end dimensional data models and deliver executive business presentations."],
                "assessment_criteria": ["Query accuracy, proper metric definitions, and dashboard usability."],
            },
        ],
        "skills": [
            {
                "skill_uid": "SKL-DA-001",
                "name": "SQL & Analytical Queries",
                "category": "Technical skills",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Write advanced SQL including CTEs, window functions (ROW_NUMBER, LAG, LEAD), multi-table joins, and aggregations.",
                "practical_task": "Calculate customer cohort retention rates across 12 months using a single recursive SQL query.",
                "assessment_method": "Live SQL query execution and optimization test.",
                "project_or_work_evidence": "SQL script repository with benchmarked query outputs.",
            },
            {
                "skill_uid": "SKL-DA-002",
                "name": "Interactive Dashboards & Power BI",
                "category": "Software and tools",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Construct star-schema data models, author DAX measures, and design visually intuitive KPI dashboards.",
                "practical_task": "Build an executive sales performance dashboard with dynamic filtering and drill-through capabilities.",
                "assessment_method": "Dashboard design review and DAX formula audit.",
                "project_or_work_evidence": "Published Power BI .PBIX report or interactive dashboard link.",
            },
            {
                "skill_uid": "SKL-DA-003",
                "name": "Data Wrangling with Python & Pandas",
                "category": "Technical skills",
                "is_mandatory": "Mandatory",
                "proficiency_level": 3,
                "definition": "Cleanse, pivot, transform, and aggregate dataframes; handle null values and outliers.",
                "practical_task": "Clean a raw CSV dataset of 100,000 records, normalize date formats, and export summary aggregates.",
                "assessment_method": "Jupyter Notebook code inspection and data transformation verification.",
                "project_or_work_evidence": "Documented Jupyter Notebook with exploratory data analysis.",
            },
        ],
        "learning_stages": [
            {
                "stage_number": 1,
                "title": "SQL Mastery & Relational Analysis",
                "description": "Master SQL querying from basic SELECT to advanced window functions and analytical aggregations.",
                "why_needed": "SQL is the foundational query language required across every data architecture.",
                "estimated_hours": 35,
                "topics": ["SELECT/WHERE/GROUP BY", "INNER/LEFT JOIN", "Window functions", "CTEs", "Subqueries"],
                "practical_exercises": ["Solve 25 real-world analytical SQL business problems."],
                "real_world_assignments": ["Query a transactional database to calculate month-over-month revenue growth."],
                "assessment_questions": [
                    {"question": "What is the difference between WHERE and HAVING in SQL?", "options": ["WHERE filters rows before aggregation; HAVING filters aggregated groups", "HAVING is faster than WHERE", "WHERE is only for numbers", "They are identical"], "answer": "WHERE filters rows before aggregation; HAVING filters aggregated groups", "explanation": "WHERE filters individual records prior to grouping, while HAVING filters the results of aggregate functions."}
                ],
                "completion_criteria": ["Passing grade on advanced SQL query suite."],
                "skills_gained": ["SQL & Analytical Queries"],
                "evidence_required": ["SQL solution script."],
            },
        ],
    },

    # --- 9. Java Developer (IT) ---
    {
        "canonical_name": "Java Developer",
        "slug": "java-developer",
        "industry": "Information Technology",
        "domain": "Software Engineering",
        "role_family": "Software Development",
        "pathway_type": "individual_contributor",
        "description": "Engineers high-throughput enterprise backend microservices, REST APIs, and event-driven architectures with Java and Spring Boot.",
        "aliases": ["java engineer", "backend java developer", "java software engineer", "spring boot developer", "core java developer"],
        "responsibilities": [
            "Develop robust, multi-threaded backend microservices in Java 17/21 with Spring Boot.",
            "Design relational database persistence models using Spring Data JPA and Hibernate.",
            "Implement secure RESTful APIs with OAuth2 / JWT authentication.",
            "Write comprehensive unit and integration tests using JUnit 5 and Mockito.",
            "Containerize microservices with Docker and deploy to Kubernetes clusters.",
        ],
        "key_tools": ["Java 17/21", "Spring Boot", "Hibernate / JPA", "PostgreSQL", "Maven / Gradle", "Docker", "JUnit 5", "Kafka"],
        "experience_min": 0,
        "experience_max": 8,
        "specializations": [
            {
                "name": "Enterprise Spring Boot Microservices",
                "slug": "spring-boot-microservices",
                "description": "Cloud-native microservices architecture, Eureka service discovery, resilience4j, and Kafka event streaming.",
                "badge": "Enterprise Core",
                "key_technologies": ["Spring Boot", "Spring Cloud", "Kafka", "PostgreSQL", "Docker", "Kubernetes"],
            },
        ],
        "career_levels": [
            {
                "level_number": 2,
                "level_name": "Fresher / Entry Level",
                "title": "Associate Java Developer",
                "typical_years_range": "0 – 1 Years",
                "responsibilities": ["Implement Spring REST controllers", "Write JPA repositories", "Write JUnit unit tests"],
                "decision_making": "Follow architecture guidelines and coding patterns under senior review.",
                "practical_examples": ["Build a CRUD Spring Boot service with Hibernate validation and JUnit tests."],
                "qualifications": ["Bachelor's in Computer Science or verified Java project portfolio."],
                "certifications": ["Oracle Certified Associate Java Programmer (optional)"],
                "tools": ["Java", "Spring Boot", "IntelliJ IDEA", "PostgreSQL", "Git"],
                "progression_requirements": ["Demonstrate independent bug fixing and end-to-end integration test writing."],
                "assessment_criteria": ["Clean OOP principles, proper exception handling, passing JUnit tests."],
            },
        ],
        "skills": [
            {
                "skill_uid": "SKL-JAV-001",
                "name": "Core Java & Concurrency",
                "category": "Technical skills",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Proficient in modern Java syntax, streams, lambda expressions, collection framework, and multi-threading.",
                "practical_task": "Implement a thread-safe producer-consumer queue with blocking collections.",
                "assessment_method": "Code implementation and concurrency test verification.",
                "project_or_work_evidence": "Production GitHub pull request or tested library module.",
            },
            {
                "skill_uid": "SKL-JAV-002",
                "name": "Spring Boot & Microservices",
                "category": "Technical skills",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Build cloud-native RESTful APIs using Spring Boot, dependency injection, and application properties.",
                "practical_task": "Build authenticated CRUD endpoints with rate limiting and structured error responses.",
                "assessment_method": "API test execution and schema inspection.",
                "project_or_work_evidence": "Spring Boot service with passing JUnit test suite.",
            },
            {
                "skill_uid": "SKL-JAV-003",
                "name": "Spring Data JPA & Hibernate",
                "category": "Software and tools",
                "is_mandatory": "Mandatory",
                "proficiency_level": 3,
                "definition": "Configure entity relationships (@OneToMany, @ManyToMany), query methods, and lazy/eager loading.",
                "practical_task": "Write custom JPQL queries and optimize N+1 query performance using JOIN FETCH.",
                "assessment_method": "Query plan and Hibernate SQL log audit.",
                "project_or_work_evidence": "Configured Spring Data repository and integration test.",
            },
        ],
        "learning_stages": [
            {
                "stage_number": 1,
                "title": "Java Fundamentals & Modern OOP",
                "description": "Master Java language features, generics, collections, streams, and exception handling.",
                "why_needed": "Solid Java foundations are mandatory before building enterprise Spring applications.",
                "estimated_hours": 40,
                "topics": ["OOP principles", "Collections Framework", "Streams & Lambdas", "Generics", "Maven"],
                "practical_exercises": ["Build a multi-tier banking ledger simulation with thread-safe accounts."],
                "real_world_assignments": ["Refactor a legacy application to use Java streams and records."],
                "assessment_questions": [
                    {"question": "What is the difference between equals() and == in Java?", "options": ["== checks reference equality; equals() checks value equality", "equals() checks reference equality; == checks value equality", "They are identical", "== is only for numbers"], "answer": "== checks reference equality; equals() checks value equality", "explanation": "== compares memory addresses of objects, whereas equals() compares logical equivalence."}
                ],
                "completion_criteria": ["100% test pass on OOP and stream exercises."],
                "skills_gained": ["Core Java & Concurrency"],
                "evidence_required": ["GitHub repository with Java project."],
            },
        ],
    },

    # --- 10. AI / ML Engineer (IT) ---
    {
        "canonical_name": "AI/ML Engineer",
        "slug": "ai-ml-engineer",
        "industry": "Information Technology",
        "domain": "Artificial Intelligence & Data Science",
        "role_family": "Artificial Intelligence",
        "pathway_type": "technical_specialist",
        "description": "Develops, fine-tunes, evaluates, and deploys machine learning models, neural networks, and LLM pipelines into production.",
        "aliases": ["machine learning engineer", "ai engineer", "deep learning engineer", "mlops engineer", "nlp engineer"],
        "responsibilities": [
            "Train, evaluate, and fine-tune supervised and unsupervised machine learning algorithms.",
            "Build deep learning architectures using PyTorch and Hugging Face Transformers.",
            "Deploy inference microservices using FastAPI, Triton, or ONNX Runtime.",
            "Implement feature engineering pipelines, data validation, and model drift monitoring.",
            "Construct Retrieval-Augmented Generation (RAG) pipelines using vector databases.",
        ],
        "key_tools": ["Python", "PyTorch", "Scikit-Learn", "Hugging Face", "LangChain / LlamaIndex", "Vector DBs (Qdrant/Pinecone)", "MLflow", "Docker"],
        "experience_min": 0,
        "experience_max": 8,
        "specializations": [
            {
                "name": "LLM & Generative AI Systems",
                "slug": "llm-generative-ai",
                "description": "Retrieval-Augmented Generation (RAG), prompt engineering, LoRA fine-tuning, and semantic embeddings.",
                "badge": "Cutting Edge",
                "key_technologies": ["PyTorch", "Hugging Face", "Qdrant / Chroma", "LangChain", "FastAPI"],
            },
        ],
        "career_levels": [
            {
                "level_number": 2,
                "level_name": "Fresher / Entry Level",
                "title": "Junior ML Engineer",
                "typical_years_range": "0 – 1 Years",
                "responsibilities": ["Prepare dataset splits", "Train baseline scikit-learn models", "Evaluate precision/recall metrics"],
                "decision_making": "Follow experimental protocols and benchmark datasets under senior ML scientist guidance.",
                "practical_examples": ["Train and evaluate a text classification model with 85%+ F1 score."],
                "qualifications": ["Bachelor's / Master's in Computer Science, Data Science, or Mathematics."],
                "certifications": ["AWS Certified Machine Learning - Specialty (optional)"],
                "tools": ["Python", "PyTorch", "Scikit-Learn", "Jupyter", "Pandas"],
                "progression_requirements": ["Deploy a model inference endpoint with latency under 100ms."],
                "assessment_criteria": ["Model cross-validation rigor, prevention of data leakage, code reproducibility."],
            },
        ],
        "skills": [
            {
                "skill_uid": "SKL-ML-001",
                "name": "Machine Learning Algorithms & Scikit-Learn",
                "category": "Technical skills",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Proficient in regression, classification, clustering, hyperparameter tuning, and cross-validation.",
                "practical_task": "Train an XGBoost model with cross-validation and evaluate feature importances.",
                "assessment_method": "Model performance metrics and validation report audit.",
                "project_or_work_evidence": "Jupyter Notebook with model training and validation pipeline.",
            },
            {
                "skill_uid": "SKL-ML-002",
                "name": "Deep Learning & PyTorch",
                "category": "Technical skills",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Design neural network architectures, loss functions, optimizers, and training loops in PyTorch.",
                "practical_task": "Implement a custom convolutional or transformer network and train on GPU.",
                "assessment_method": "PyTorch model architecture review and loss convergence check.",
                "project_or_work_evidence": "PyTorch training script and checkpoint weights.",
            },
            {
                "skill_uid": "SKL-ML-003",
                "name": "RAG & Vector Search Architectures",
                "category": "Technical skills",
                "is_mandatory": "Preferred",
                "proficiency_level": 3,
                "definition": "Chunk documents, compute embeddings, index vectors, and retrieve top-k semantic contexts.",
                "practical_task": "Build an end-to-end question-answering pipeline using Qdrant vector database and an LLM.",
                "assessment_method": "Retrieval accuracy and generation faithfulness evaluation.",
                "project_or_work_evidence": "Working RAG application repository with benchmark queries.",
            },
        ],
        "learning_stages": [
            {
                "stage_number": 1,
                "title": "Machine Learning Foundations & Mathematics",
                "description": "Master linear algebra, probability, loss functions, optimization, and classical algorithms.",
                "why_needed": "Foundational mathematical intuition prevents black-box misuse of machine learning.",
                "estimated_hours": 45,
                "topics": ["Gradient descent", "Overfitting & regularization", "Classification metrics", "Ensemble methods"],
                "practical_exercises": ["Implement logistic regression from scratch using NumPy."],
                "real_world_assignments": ["Build a customer churn predictor with calibrated probabilities."],
                "assessment_questions": [
                    {"question": "What is data leakage in machine learning?", "options": ["When data is stolen by hackers", "When information from outside the training dataset is inadvertently used to create the model", "When RAM runs out during training", "When a file is deleted"], "answer": "When information from outside the training dataset is inadvertently used to create the model", "explanation": "Data leakage occurs when test or future data inappropriately contaminates training features."}
                ],
                "completion_criteria": ["Clean model training pipeline with zero feature leakage."],
                "skills_gained": ["Machine Learning Algorithms & Scikit-Learn"],
                "evidence_required": ["Jupyter notebook and cross-validation report."],
            },
        ],
    },

    # --- 11. QA Automation Engineer (IT) ---
    {
        "canonical_name": "QA Automation Engineer",
        "slug": "qa-automation-engineer",
        "industry": "Information Technology",
        "domain": "Quality Assurance & Testing",
        "role_family": "Quality Engineering",
        "pathway_type": "individual_contributor",
        "description": "Designs, develops, and executes automated test suites across web, mobile, and API layers to guarantee software quality.",
        "aliases": ["sdet", "test automation engineer", "software development engineer in test", "qa engineer", "quality engineer"],
        "responsibilities": [
            "Develop end-to-end automated UI regression test suites using Playwright or Selenium.",
            "Author API contract and performance test suites using Postman and Pytest/RestAssured.",
            "Integrate automated test runs into CI/CD pipelines (GitHub Actions / Jenkins).",
            "Perform root cause analysis on flaky tests and log comprehensive bug reports.",
            "Maintain test data fixtures and test environment configurations.",
        ],
        "key_tools": ["Playwright", "Selenium", "Postman", "Pytest / JUnit", "Jenkins / GitHub Actions", "Jira", "Docker"],
        "experience_min": 0,
        "experience_max": 8,
        "specializations": [
            {
                "name": "Web & API Test Automation",
                "slug": "web-api-automation",
                "description": "Page Object Model (POM) frameworks using Playwright and automated REST API regression suites.",
                "badge": "Core Testing",
                "key_technologies": ["Playwright (TypeScript/Python)", "API Testing", "CI/CD Integration", "Page Object Model"],
            },
        ],
        "career_levels": [
            {
                "level_number": 2,
                "level_name": "Fresher / Entry Level",
                "title": "Associate QA Engineer",
                "typical_years_range": "0 – 1 Years",
                "responsibilities": ["Write manual test cases", "Automate happy-path test scenarios", "Execute regression suites"],
                "decision_making": "Follow established test plans and test case specifications.",
                "practical_examples": ["Write automated Playwright tests for a multi-step user checkout flow."],
                "qualifications": ["Bachelor's in Computer Science / IT / Engineering."],
                "certifications": ["ISTQB Foundation Level (CTFL)"],
                "tools": ["Playwright", "Postman", "Jira", "Git"],
                "progression_requirements": ["Design scalable Page Object Model architectures and CI test stages."],
                "assessment_criteria": ["Test locator robustness, zero flaky assertions, clear bug reports."],
            },
        ],
        "skills": [
            {
                "skill_uid": "SKL-QA-001",
                "name": "E2E Test Automation & Playwright",
                "category": "Technical skills",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Build automated browser test suites using Playwright, resilient locators, and Page Object Models.",
                "practical_task": "Write an automated test suite verifying login, error handling, and session persistence.",
                "assessment_method": "Test execution report and video trace inspection.",
                "project_or_work_evidence": "Playwright test repository running in CI pipeline.",
            },
            {
                "skill_uid": "SKL-QA-002",
                "name": "API Contract & Integration Testing",
                "category": "Technical skills",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Automate REST API testing verifying HTTP status codes, schema validation, and database state assertions.",
                "practical_task": "Author an automated suite testing an authenticated REST API with mock data generators.",
                "assessment_method": "Automated test suite pass rate and assertion depth.",
                "project_or_work_evidence": "Postman collection / Pytest API test suite.",
            },
        ],
        "learning_stages": [
            {
                "stage_number": 1,
                "title": "Software Testing Principles & Playwright",
                "description": "Learn test case design, boundary value analysis, locator strategies, and Playwright execution.",
                "why_needed": "Automated tests provide continuous confidence before shipping software to production.",
                "estimated_hours": 35,
                "topics": ["Testing pyramid", "Equivalence partitioning", "Playwright locators", "Assertions", "Trace viewer"],
                "practical_exercises": ["Automate 10 user scenarios on a demo e-commerce web application."],
                "real_world_assignments": ["Build a CI/CD workflow that runs Playwright tests on every git push."],
                "assessment_questions": [
                    {"question": "Why are resilient locators (e.g. role, label, testid) preferred over brittle XPath?", "options": ["They are faster to type", "They resist breaking when minor HTML DOM restructuring occurs", "They only work on Chrome", "They require less memory"], "answer": "They resist breaking when minor HTML DOM restructuring occurs", "explanation": "Accessible role and user-facing locators reflect what users see, making tests immune to structural DOM shifts."}
                ],
                "completion_criteria": ["Passing automated test suite with full coverage of test matrix."],
                "skills_gained": ["E2E Test Automation & Playwright"],
                "evidence_required": ["Playwright test project repository."],
            },
        ],
    },

    # --- 12. Business Analyst (Business) ---
    {
        "canonical_name": "Business Analyst",
        "slug": "business-analyst",
        "industry": "Banking and Financial Services",
        "domain": "Business Analysis & Product Management",
        "role_family": "Business Analysis",
        "pathway_type": "management",
        "description": "Bridges business stakeholders and engineering teams by eliciting requirements, modeling workflows, and authoring BRDs/User Stories.",
        "aliases": ["ba", "it business analyst", "functional analyst", "systems analyst", "agile business analyst"],
        "responsibilities": [
            "Facilitate stakeholder requirement elicitation workshops and document Business Requirements Documents (BRD).",
            "Translate high-level business vision into detailed Epics, User Stories, and Acceptance Criteria (Gherkin).",
            "Model business workflows using BPMN 2.0 process flow diagrams.",
            "Perform gap analysis between current operational state (As-Is) and target future state (To-Be).",
            "Coordinate User Acceptance Testing (UAT) and validate that implemented software matches specifications.",
        ],
        "key_tools": ["Jira", "Confluence", "Lucidchart / Miro", "Microsoft Visio", "Excel", "SQL (basic)"],
        "experience_min": 0,
        "experience_max": 8,
        "specializations": [
            {
                "name": "Agile Product & Systems Analysis",
                "slug": "agile-systems-analysis",
                "description": "Backlog grooming, user story authoring, BPMN workflow modeling, and UAT coordination.",
                "badge": "Core Practice",
                "key_technologies": ["Jira / Confluence", "BPMN 2.0 Process Modeling", "User Story Mapping", "UAT Planning"],
            },
        ],
        "career_levels": [
            {
                "level_number": 2,
                "level_name": "Fresher / Entry Level",
                "title": "Associate Business Analyst",
                "typical_years_range": "0 – 1 Years",
                "responsibilities": ["Draft user stories with acceptance criteria", "Create process flowcharts", "Document meeting minutes"],
                "decision_making": "Follow standard templates under lead business analyst guidance.",
                "practical_examples": ["Document As-Is and To-Be process flows for a customer loan application."],
                "qualifications": ["Bachelor's in Business Administration / Engineering / IT / Economics."],
                "certifications": ["ECBA (Entry Certificate in Business Analysis)"],
                "tools": ["Jira", "Confluence", "Lucidchart"],
                "progression_requirements": ["Independently lead requirement workshops and author comprehensive BRDs."],
                "assessment_criteria": ["Clarity of user stories, rigorous acceptance criteria, and edge-case identification."],
            },
        ],
        "skills": [
            {
                "skill_uid": "SKL-BA-001",
                "name": "Requirement Elicitation & BRD Authoring",
                "category": "Core professional knowledge",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Conduct stakeholder interviews, identify functional/non-functional requirements, and compile clear BRDs.",
                "practical_task": "Write a complete Business Requirements Document for a mobile payments feature.",
                "assessment_method": "BRD completeness and ambiguity audit.",
                "project_or_work_evidence": "Documented BRD specification with sign-off criteria.",
            },
            {
                "skill_uid": "SKL-BA-002",
                "name": "Process Modeling & BPMN 2.0",
                "category": "Analytical skills",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Diagram cross-functional workflows, swimlanes, decision gateways, and subprocesses using BPMN standards.",
                "practical_task": "Model an As-Is vs To-Be claims processing workflow in Lucidchart.",
                "assessment_method": "Process diagram audit against BPMN 2.0 notation standards.",
                "project_or_work_evidence": "BPMN process flow diagram in PDF/image format.",
            },
        ],
        "learning_stages": [
            {
                "stage_number": 1,
                "title": "Business Analysis Foundations & User Stories",
                "description": "Learn requirement types, stakeholder management, Agile ceremonies, and user story drafting.",
                "why_needed": "Clear requirements prevent wasted engineering effort and project failure.",
                "estimated_hours": 30,
                "topics": ["Functional vs Non-functional", "INVEST criteria", "Gherkin syntax", "BPMN notation"],
                "practical_exercises": ["Write 10 user stories with Gherkin acceptance criteria for an e-commerce feature."],
                "real_world_assignments": ["Document a complete As-Is process and identify 3 operational bottlenecks."],
                "assessment_questions": [
                    {"question": "What does the INVEST acronym for user stories stand for?", "options": ["Independent, Negotiable, Valuable, Estimable, Small, Testable", "Internal, Numerical, Verified, Engineered, Structured, Typed", "Investment, Network, Venture, Enterprise, System, Team", "None of these"], "answer": "Independent, Negotiable, Valuable, Estimable, Small, Testable", "explanation": "INVEST is the industry standard heuristic for writing high-quality Agile user stories."}
                ],
                "completion_criteria": ["BRD and user story package approved in peer review."],
                "skills_gained": ["Requirement Elicitation & BRD Authoring", "Process Modeling & BPMN 2.0"],
                "evidence_required": ["BRD portfolio document."],
            },
        ],
    },

    # --- 13. Digital Marketing Executive (Marketing & Advertising) ---
    {
        "canonical_name": "Digital Marketing Executive",
        "slug": "digital-marketing-executive",
        "industry": "Marketing and Advertising",
        "domain": "Digital Growth & Performance Marketing",
        "role_family": "Digital Marketing",
        "pathway_type": "individual_contributor",
        "description": "Executes performance marketing campaigns, manages social media advertising, optimizes search engine ranking, and analyzes conversion funnels.",
        "aliases": ["performance marketer", "digital marketing specialist", "growth marketer", "social media marketing executive"],
        "responsibilities": [
            "Set up and manage Google Ads and Meta Ads PPC campaigns to achieve target ROAS.",
            "Conduct keyword research, competitive benchmarking, and on-page SEO optimizations.",
            "Track web traffic, conversion funnels, and attribution models in Google Analytics 4 (GA4).",
            "Design email marketing nurturing drip campaigns and monitor open/click-through rates.",
            "Run A/B creative experiments to optimize landing page conversion rates.",
        ],
        "key_tools": ["Google Ads", "Meta Ads Manager", "Google Analytics 4", "Semrush / Ahrefs", "Mailchimp / HubSpot", "Canva"],
        "experience_min": 0,
        "experience_max": 8,
        "specializations": [
            {
                "name": "PPC & Performance Marketing",
                "slug": "ppc-performance-marketing",
                "description": "Paid acquisition via Google Search/Display and Meta Ads, ROAS optimization, and audience targeting.",
                "badge": "Paid Ads",
                "key_technologies": ["Google Ads", "Meta Ads Manager", "Google Analytics 4", "A/B Testing"],
            },
        ],
        "career_levels": [
            {
                "level_number": 2,
                "level_name": "Fresher / Entry Level",
                "title": "Junior Digital Marketing Executive",
                "typical_years_range": "0 – 1 Years",
                "responsibilities": ["Draft ad copy and social posts", "Monitor daily campaign budgets", "Compile weekly KPI reports"],
                "decision_making": "Execute predefined campaign briefs within allocated budgets.",
                "practical_examples": ["Set up a Google Ads search campaign targeting high-intent buyer keywords with negative match lists."],
                "qualifications": ["Bachelor's in Marketing / Communications / Business / Media."],
                "certifications": ["Google Ads Search Certification", "Google Analytics Individual Qualification (GA4)"],
                "tools": ["Google Ads", "Meta Ads", "Google Analytics 4"],
                "progression_requirements": ["Independently manage 5-figure ad budgets and improve customer acquisition cost (CAC)."],
                "assessment_criteria": ["Click-through rate (CTR), conversion rate, cost-per-click (CPC) control."],
            },
        ],
        "skills": [
            {
                "skill_uid": "SKL-MKT-001",
                "name": "Search & Paid Advertising (Google Ads)",
                "category": "Software and tools",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Structure search, display, and shopping campaigns; manage keyword match types, bids, and ad extensions.",
                "practical_task": "Build a search campaign with tightly themed ad groups, responsive search ads, and negative keywords.",
                "assessment_method": "Campaign structure audit and quality score analysis.",
                "project_or_work_evidence": "Google Ads campaign setup plan and performance report.",
            },
            {
                "skill_uid": "SKL-MKT-002",
                "name": "Web Analytics & GA4",
                "category": "Analytical skills",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Configure GA4 custom events, conversions, exploration funnels, and attribution models.",
                "practical_task": "Set up custom conversion events in Google Tag Manager and verify trigger fires in GA4 DebugView.",
                "assessment_method": "Analytics event audit and funnel analysis report.",
                "project_or_work_evidence": "GA4 custom exploration report export.",
            },
        ],
        "learning_stages": [
            {
                "stage_number": 1,
                "title": "Performance Marketing & Analytics Fundamentals",
                "description": "Learn campaign architecture, bidding models (CPC, CPM, CPA), conversion funnels, and GA4.",
                "why_needed": "Data-driven marketing prevents wasted budget and directly drives measurable sales.",
                "estimated_hours": 30,
                "topics": ["Keyword intent", "Ad copy testing", "UTM parameters", "GA4 events & funnels"],
                "practical_exercises": ["Plan a full search ad campaign with 3 ad groups, negative keywords, and budget allocation."],
                "real_world_assignments": ["Analyze a web traffic dataset to identify top converting acquisition channels."],
                "assessment_questions": [
                    {"question": "What is the purpose of negative keywords in Google Ads?", "options": ["To insult competitors", "To prevent ads from showing on irrelevant search queries that waste budget", "To reduce font size", "To pause the campaign"], "answer": "To prevent ads from showing on irrelevant search queries that waste budget", "explanation": "Negative keywords filter out non-converting traffic, improving campaign ROI."}
                ],
                "completion_criteria": ["Passing grade on campaign simulation and GA4 setup."],
                "skills_gained": ["Search & Paid Advertising (Google Ads)", "Web Analytics & GA4"],
                "evidence_required": ["Campaign setup plan and GA4 dashboard screenshot."],
            },
        ],
    },

    # --- 14. Medical Coder (Healthcare & Life Sciences) ---
    {
        "canonical_name": "Medical Coder",
        "slug": "medical-coder",
        "industry": "Healthcare and Life Sciences",
        "domain": "Medical Informatics & Coding",
        "role_family": "Healthcare Administration",
        "pathway_type": "licensing",
        "description": "Reviews clinical medical records and translates patient diagnoses and procedures into standardized alphanumeric codes (ICD-10, CPT, HCPCS).",
        "aliases": ["health data coder", "clinical coder", "certified medical coder", "cpc", "billing and coding specialist"],
        "responsibilities": [
            "Review clinical documentation in EHR to extract documented diagnoses, conditions, and procedures.",
            "Assign accurate ICD-10-CM diagnosis codes and CPT/HCPCS procedure codes adhering to coding guidelines.",
            "Ensure clinical documentation specificity justifies billing codes to avoid claim denials.",
            "Verify compliance with HIPAA privacy standards and healthcare billing regulations.",
            "Communicate with physicians via physician queries when clinical documentation is ambiguous.",
        ],
        "key_tools": ["ICD-10-CM Manual", "CPT Professional Edition", "HCPCS Level II", "3M Encoder", "Epic EHR", "Cerner"],
        "experience_min": 0,
        "experience_max": 8,
        "specializations": [
            {
                "name": "Outpatient Professional Coding",
                "slug": "outpatient-coding",
                "description": "Evaluation and management (E/M) coding, clinic visits, outpatient procedures, and CPT modifiers.",
                "badge": "Core Practice",
                "key_technologies": ["ICD-10-CM", "CPT E/M Guidelines", "HCPCS Modifiers", "Outpatient Claim Scrubbing"],
            },
        ],
        "career_levels": [
            {
                "level_number": 2,
                "level_name": "Fresher / Entry Level",
                "title": "Junior Medical Coder",
                "typical_years_range": "0 – 1 Years",
                "responsibilities": ["Code standard outpatient encounters", "Verify patient demographics", "Flag ambiguous charts"],
                "decision_making": "Follow official ICD-10-CM and CPT guidelines under senior auditor review.",
                "practical_examples": ["Assign correct ICD-10-CM and CPT codes for 20 outpatient clinic encounter notes with 95%+ accuracy."],
                "qualifications": ["Diploma or Bachelor's in Life Sciences / Health Information / Nursing."],
                "certifications": ["CPC (Certified Professional Coder) or CCS (Certified Coding Specialist)"],
                "tools": ["ICD-10-CM Codebook", "CPT Manual", "3M Encoder"],
                "progression_requirements": ["Consistently maintain 95%+ coding accuracy on complex surgical inpatient charts."],
                "assessment_criteria": ["Code accuracy, guideline compliance, zero unbundling errors."],
            },
        ],
        "skills": [
            {
                "skill_uid": "SKL-MED-001",
                "name": "ICD-10-CM Diagnostic Coding",
                "category": "Core professional knowledge",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Locate diagnostic terms in the Alphabetic Index, verify in the Tabular List, and apply conventions (Excludes1, Excludes2).",
                "practical_task": "Code 10 complex clinical vignettes identifying primary diagnosis, comorbidities, and manifestations.",
                "assessment_method": "Coding accuracy test against certified answer key.",
                "project_or_work_evidence": "Clinical coding audit worksheet with rationale.",
            },
            {
                "skill_uid": "SKL-MED-002",
                "name": "CPT & HCPCS Procedural Coding",
                "category": "Core professional knowledge",
                "is_mandatory": "Mandatory",
                "proficiency_level": 4,
                "definition": "Assign procedure codes, identify Evaluation and Management (E/M) service levels, and append appropriate modifiers.",
                "practical_task": "Determine correct E/M code level based on Medical Decision Making (MDM) complexity.",
                "assessment_method": "Procedural coding audit review.",
                "project_or_work_evidence": "Procedural coding case study log.",
            },
        ],
        "learning_stages": [
            {
                "stage_number": 1,
                "title": "Medical Terminology & Anatomy for Coders",
                "description": "Understand body systems, disease processes, prefixes, suffixes, and medical pharmacology.",
                "why_needed": "Accurate medical comprehension is essential before clinical charts can be translated to codes.",
                "estimated_hours": 35,
                "topics": ["Organ systems", "Pathology", "Diagnostic procedures", "Surgical terminology"],
                "practical_exercises": ["Deconstruct 50 complex clinical medical chart terms into roots and suffixes."],
                "real_world_assignments": ["Read a physician operative report and identify all documented procedures."],
                "assessment_questions": [
                    {"question": "In ICD-10-CM, what does the instructional note 'Excludes1' signify?", "options": ["The excluded code should be reported together with the main code", "The two conditions cannot occur together and the excluded code cannot be used with the main code", "The code is deprecated", "The patient is excluded from the clinic"], "answer": "The two conditions cannot occur together and the excluded code cannot be used with the main code", "explanation": "Excludes1 indicates pure exclusion: 'NOT CODED HERE'. The two conditions are mutually exclusive."}
                ],
                "completion_criteria": ["95%+ accuracy on medical terminology and guideline test."],
                "skills_gained": ["ICD-10-CM Diagnostic Coding"],
                "evidence_required": ["Certified mock exam report."],
            },
        ],
    },
]

# ---------------------------------------------------------------------------
# 3. IDEMPOTENT INITIALIZATION & DATABASE SEEDING
# ---------------------------------------------------------------------------

def ensure_universal_career_engine_seeded(db: Session) -> None:
    """Idempotently seed the universal 20 industries, domains, benchmark roles,

    specializations, career levels, skills, and learning stages.
    """
    # 1. Seed Universal Industries
    existing_industries = {
        ind.slug: ind
        for ind in db.execute(select(UniversalIndustry)).scalars().all()
    }

    for ind_spec in UNIVERSAL_INDUSTRY_FAMILIES:
        if ind_spec["slug"] not in existing_industries:
            ind = UniversalIndustry(
                name=ind_spec["name"],
                slug=ind_spec["slug"],
                description=ind_spec["description"],
                icon=ind_spec["icon"],
                is_custom=False,
            )
            db.add(ind)
            db.flush()
            existing_industries[ind_spec["slug"]] = ind

    # 2. Seed Roles and their associated hierarchies
    existing_roles = {
        r.slug: r
        for r in db.execute(select(UniversalRole)).scalars().all()
    }
    existing_domains = {
        d.slug: d
        for d in db.execute(select(UniversalDomain)).scalars().all()
    }

    for role_data in UNIVERSAL_ROLE_CATALOG:
        role_slug = role_data["slug"]
        ind_slug = re.sub(r"[^a-z0-9]+", "-", role_data["industry"].lower()).strip("-")
        ind = existing_industries.get(ind_slug)
        if not ind:
            # Fallback to general industry
            ind = next(iter(existing_industries.values()))

        dom_slug = re.sub(r"[^a-z0-9]+", "-", role_data["domain"].lower()).strip("-")
        dom = existing_domains.get(dom_slug)
        if not dom:
            dom = UniversalDomain(
                industry_id=ind.id,
                name=role_data["domain"],
                slug=dom_slug,
                category=role_data.get("role_family", "General"),
                description=f"{role_data['domain']} domain under {ind.name}.",
                is_custom=False,
            )
            db.add(dom)
            db.flush()
            existing_domains[dom_slug] = dom

        role = existing_roles.get(role_slug)
        if not role:
            role = UniversalRole(
                domain_id=dom.id,
                canonical_name=role_data["canonical_name"],
                slug=role_slug,
                role_family=role_data["role_family"],
                default_industry=role_data["industry"],
                description=role_data["description"],
                pathway_type=role_data.get("pathway_type", "individual_contributor"),
                aliases_json=role_data.get("aliases", []),
                responsibilities_json=role_data.get("responsibilities", []),
                key_tools_json=role_data.get("key_tools", []),
                typical_experience_min=float(role_data.get("experience_min", 0)),
                typical_experience_max=float(role_data.get("experience_max", 10)),
                is_custom=False,
            )
            db.add(role)
            db.flush()
            existing_roles[role_slug] = role

            # Add specializations
            for spec in role_data.get("specializations", []):
                spec_obj = UniversalSpecialization(
                    role_id=role.id,
                    name=spec["name"],
                    slug=spec["slug"],
                    description=spec.get("description"),
                    badge=spec.get("badge"),
                    key_technologies_json=spec.get("key_technologies", []),
                    is_custom=False,
                )
                db.add(spec_obj)

            # Add career levels
            for lvl in role_data.get("career_levels", []):
                lvl_obj = UniversalCareerLevel(
                    role_id=role.id,
                    level_number=lvl["level_number"],
                    level_name=lvl["level_name"],
                    title=lvl["title"],
                    typical_years_range=lvl["typical_years_range"],
                    responsibilities_json=lvl.get("responsibilities", []),
                    decision_making=lvl.get("decision_making"),
                    practical_examples_json=lvl.get("practical_examples", []),
                    qualifications_json=lvl.get("qualifications", []),
                    certifications_json=lvl.get("certifications", []),
                    tools_json=lvl.get("tools", []),
                    progression_requirements_json=lvl.get("progression_requirements", []),
                    assessment_criteria_json=lvl.get("assessment_criteria", []),
                )
                db.add(lvl_obj)

            # Add skills
            for sk in role_data.get("skills", []):
                sk_obj = UniversalSkill(
                    skill_uid=sk["skill_uid"],
                    canonical_name=sk["name"],
                    aliases_json=sk.get("aliases", []),
                    definition=sk["definition"],
                    industry=role_data["industry"],
                    domain=role_data["domain"],
                    role_id=role.id,
                    role_name=role_data["canonical_name"],
                    career_level=sk.get("career_level", "All Levels"),
                    skill_category=sk["category"],
                    is_mandatory=sk.get("is_mandatory", "Mandatory"),
                    proficiency_level=sk.get("proficiency_level", 3),
                    practical_task=sk.get("practical_task"),
                    assessment_method=sk.get("assessment_method"),
                    project_or_work_evidence=sk.get("project_or_work_evidence"),
                    source_reference="Universal Verified Taxonomy",
                )
                db.add(sk_obj)

            # Add learning stages
            for stage in role_data.get("learning_stages", []):
                stage_obj = UniversalLearningStage(
                    role_id=role.id,
                    stage_number=stage["stage_number"],
                    title=stage["title"],
                    description=stage.get("description"),
                    why_needed=stage.get("why_needed"),
                    estimated_hours=stage.get("estimated_hours", 40),
                    prerequisites_json=stage.get("prerequisites", []),
                    topics_json=stage.get("topics", []),
                    learning_order_json=stage.get("learning_order", stage.get("topics", [])),
                    practical_exercises_json=stage.get("practical_exercises", []),
                    real_world_assignments_json=stage.get("real_world_assignments", []),
                    projects_or_simulations_json=stage.get("projects_or_simulations", []),
                    assessment_questions_json=stage.get("assessment_questions", []),
                    completion_criteria_json=stage.get("completion_criteria", []),
                    skills_gained_json=stage.get("skills_gained", []),
                    evidence_required_json=stage.get("evidence_required", []),
                )
                db.add(stage_obj)

    db.commit()
    from app.services.industry_taxonomy_engine import seed_industry_specializations_and_food_officer_roles
    seed_industry_specializations_and_food_officer_roles(db)
    from app.services.role_taxonomy_store import register_source_identities
    register_source_identities(db)
    db.commit()


# ---------------------------------------------------------------------------
# 4. PHASE 1: UNIVERSAL ROLE SEARCH & RESOLVER
# ---------------------------------------------------------------------------

def universal_resolve_role(db: Session, query: str) -> dict[str, Any] | None:
    """Resolve an arbitrary user search query (full title, abbreviation, synonym,

    tool, skill, or responsibility) into a verified canonical role without cross-contamination.
    """
    ensure_universal_career_engine_seeded(db)
    q = query.strip().lower()
    if not q:
        return None

    roles = db.execute(select(UniversalRole)).scalars().all()

    # 1. Exact match on canonical name or slug
    for r in roles:
        if r.canonical_name.lower() == q or r.slug == q:
            return _format_role_summary(r)

    # 2. Check aliases / short forms / abbreviations
    for r in roles:
        aliases = [a.lower() for a in (r.aliases_json or [])]
        if q in aliases:
            return _format_role_summary(r)
        for a in aliases:
            if re.search(rf"\b{re.escape(q)}\b", a):
                return _format_role_summary(r)

    # 3. Check key tools and technologies
    for r in roles:
        tools = [t.lower() for t in (r.key_tools_json or [])]
        if any(q == t or q in t for t in tools):
            return _format_role_summary(r)

    # 4. Check core responsibilities
    for r in roles:
        resps = " ".join(r.responsibilities_json or []).lower()
        if q in resps:
            return _format_role_summary(r)

    # 5. Check role skills
    skills = db.execute(select(UniversalSkill)).scalars().all()
    for sk in skills:
        if q == sk.canonical_name.lower() or q in sk.canonical_name.lower():
            if sk.role_id:
                matched_role = db.execute(select(UniversalRole).where(UniversalRole.id == sk.role_id)).scalar_one_or_none()
                if matched_role:
                    return _format_role_summary(matched_role)

    # 6. Fallback fuzzy token search
    tokens = [t for t in re.split(r"\s+", q) if len(t) > 2]
    generic_suffixes = {
        "analyst", "engineer", "developer", "specialist", "executive", "manager",
        "lead", "officer", "associate", "coordinator", "director", "consultant", "technician",
    }
    non_generic_tokens = [t for t in tokens if t not in generic_suffixes]
    best_role = None
    best_score = 0
    for r in roles:
        score = 0
        has_non_generic_match = False
        r_text = f"{r.canonical_name} {r.role_family} {r.default_industry} {' '.join(r.aliases_json or [])} {' '.join(r.key_tools_json or [])}".lower()
        for tok in tokens:
            if tok in r_text:
                score += 1
                if tok in non_generic_tokens:
                    has_non_generic_match = True
        if non_generic_tokens and not has_non_generic_match:
            continue
        if len(tokens) >= 2 and score < 2:
            continue
        if score > best_score:
            best_score = score
            best_role = r

    if best_role and best_score > 0:
        return _format_role_summary(best_role)

    return None


def _format_role_summary(r: UniversalRole) -> dict[str, Any]:
    return {
        "id": r.id,
        "canonical_name": r.canonical_name,
        "slug": r.slug,
        "role_family": r.role_family,
        "domain": r.domain.name if r.domain else "",
        "industry": r.default_industry,
        "description": r.description,
        "pathway_type": r.pathway_type,
        "aliases": r.aliases_json or [],
        "key_tools": r.key_tools_json or [],
        "typical_experience_min": r.typical_experience_min,
        "typical_experience_max": r.typical_experience_max,
        "specializations_count": len(r.specializations or []),
        "career_levels_count": len(r.career_levels or []),
        "skills_count": len(r.skills or []),
    }


def universal_search_roles(db: Session, query: str, limit: int = 20) -> list[dict[str, Any]]:
    """Universal multi-modal search supporting titles, abbreviations, tools, skills, and industries."""
    ensure_universal_career_engine_seeded(db)
    q = (query or "").strip().lower()
    roles = db.execute(select(UniversalRole)).scalars().all()

    if not q:
        return [_format_role_summary(r) for r in roles[:limit]]

    results = []
    seen_ids = set()

    # Exact or alias matches first
    exact = universal_resolve_role(db, q)
    if exact:
        results.append(exact)
        seen_ids.add(exact["id"])

    # Broader search
    for r in roles:
        if r.id in seen_ids:
            continue
        haystack = f"{r.canonical_name} {r.role_family} {r.default_industry} {r.domain.name if r.domain else ''} {' '.join(r.aliases_json or [])} {' '.join(r.key_tools_json or [])}".lower()
        if q in haystack or any(term in haystack for term in q.split() if len(term) >= 2):
            results.append(_format_role_summary(r))
            seen_ids.add(r.id)
            if len(results) >= limit:
                break

    return results


# ---------------------------------------------------------------------------
# 5. PHASE 4: DYNAMIC CAREER PROGRESSION GENERATOR
# ---------------------------------------------------------------------------

def get_role_career_progression(db: Session, role_slug: str) -> dict[str, Any]:
    """Retrieve full dynamic career progression ladder with profession-specific expectations."""
    ensure_universal_career_engine_seeded(db)
    role = db.execute(select(UniversalRole).where(UniversalRole.slug == role_slug)).scalar_one_or_none()
    if not role:
        # Try finding by canonical name
        role = db.execute(select(UniversalRole).where(func.lower(UniversalRole.canonical_name) == role_slug.lower())).scalar_one_or_none()
    if not role:
        raise ValueError(f"Role '{role_slug}' not found in universal catalog.")

    levels = db.execute(
        select(UniversalCareerLevel).where(UniversalCareerLevel.role_id == role.id).order_by(UniversalCareerLevel.level_number)
    ).scalars().all()

    formatted_levels = []
    for lvl in levels:
        formatted_levels.append({
            "level_number": lvl.level_number,
            "level_name": lvl.level_name,
            "title": lvl.title,
            "typical_years_range": lvl.typical_years_range,
            "responsibilities": lvl.responsibilities_json or [],
            "decision_making": lvl.decision_making or "",
            "practical_examples": lvl.practical_examples_json or [],
            "qualifications": lvl.qualifications_json or [],
            "certifications": lvl.certifications_json or [],
            "tools": lvl.tools_json or [],
            "progression_requirements": lvl.progression_requirements_json or [],
            "assessment_criteria": lvl.assessment_criteria_json or [],
        })

    return {
        "role_name": role.canonical_name,
        "slug": role.slug,
        "industry": role.default_industry,
        "domain": role.domain.name if role.domain else "",
        "pathway_type": role.pathway_type,
        "total_levels": len(formatted_levels),
        "levels": formatted_levels,
    }


# ---------------------------------------------------------------------------
# 6. PHASE 5: UNIVERSAL ROLE LEARNING ENGINE
# ---------------------------------------------------------------------------

def get_role_learning_roadmap(db: Session, role_slug: str, specialization_slug: str | None = None) -> dict[str, Any]:
    """Retrieve profession-adapted learning roadmap with practical assignments, assessments, and criteria."""
    ensure_universal_career_engine_seeded(db)
    role = db.execute(select(UniversalRole).where(UniversalRole.slug == role_slug)).scalar_one_or_none()
    if not role:
        role = db.execute(select(UniversalRole).where(func.lower(UniversalRole.canonical_name) == role_slug.lower())).scalar_one_or_none()
    if not role:
        raise ValueError(f"Role '{role_slug}' not found in universal catalog.")

    stmt = select(UniversalLearningStage).where(UniversalLearningStage.role_id == role.id)
    if specialization_slug:
        spec = db.execute(select(UniversalSpecialization).where(UniversalSpecialization.slug == specialization_slug)).scalar_one_or_none()
        if spec:
            stmt = stmt.where(or_(UniversalLearningStage.specialization_id == spec.id, UniversalLearningStage.specialization_id.is_(None)))

    stages = db.execute(stmt.order_by(UniversalLearningStage.stage_number)).scalars().all()

    formatted_stages = []
    total_hours = 0
    for s in stages:
        total_hours += s.estimated_hours
        formatted_stages.append({
            "stage_number": s.stage_number,
            "title": s.title,
            "description": s.description or "",
            "why_needed": s.why_needed or "",
            "estimated_hours": s.estimated_hours,
            "prerequisites": s.prerequisites_json or [],
            "topics": s.topics_json or [],
            "learning_order": s.learning_order_json or [],
            "practical_exercises": s.practical_exercises_json or [],
            "real_world_assignments": s.real_world_assignments_json or [],
            "projects_or_simulations": s.projects_or_simulations_json or [],
            "assessment_questions": s.assessment_questions_json or [],
            "completion_criteria": s.completion_criteria_json or [],
            "skills_gained": s.skills_gained_json or [],
            "evidence_required": s.evidence_required_json or [],
        })

    return {
        "role_name": role.canonical_name,
        "slug": role.slug,
        "industry": role.default_industry,
        "domain": role.domain.name if role.domain else "",
        "total_stages": len(formatted_stages),
        "total_estimated_hours": total_hours,
        "stages": formatted_stages,
    }


# ---------------------------------------------------------------------------
# 7. PHASE 6: UNIVERSAL SKILL GAP ANALYSIS ENGINE
# ---------------------------------------------------------------------------

def calculate_universal_skill_gap(
    db: Session,
    *,
    target_role_slug: str,
    specialization_slug: str | None = None,
    current_level: str = "Fresher / Entry Level",
    target_level: str = "Mid-Level",
    user_skills: list[dict[str, Any]] | None = None,
    resume_text: str | None = None,
    user_id: int | None = None,
) -> dict[str, Any]:
    """Perform evidence-grounded skill gap analysis comparing user profile against target role requirements."""
    ensure_universal_career_engine_seeded(db)
    role = db.execute(select(UniversalRole).where(UniversalRole.slug == target_role_slug)).scalar_one_or_none()
    if not role:
        role = db.execute(select(UniversalRole).where(func.lower(UniversalRole.canonical_name) == target_role_slug.lower())).scalar_one_or_none()
    if not role:
        raise ValueError(f"Target role '{target_role_slug}' not found.")

    target_skills = db.execute(
        select(UniversalSkill).where(UniversalSkill.role_id == role.id)
    ).scalars().all()

    # Parse user skills and normalize names
    user_skill_map: dict[str, int] = {}
    if user_skills:
        for s in user_skills:
            name = str(s.get("name") or s.get("skill_name") or "").strip().lower()
            prof = int(s.get("proficiency") or s.get("proficiency_level") or 2)
            if name:
                user_skill_map[name] = prof

    # A resume can suggest skills to validate, but cannot establish proficiency.
    resume_skill_ids = set()
    if resume_text:
        for skill in target_skills:
            terms = [skill.canonical_name, *(skill.aliases_json or [])]
            if any(
                re.search(rf"(?<!\w){re.escape(term.strip())}(?!\w)", resume_text, re.IGNORECASE)
                for term in terms if term.strip()
            ):
                resume_skill_ids.add(skill.skill_uid)

    demonstrated = []
    missing_mandatory = []
    missing_preferred = []
    elevation_needed = []

    for sk in target_skills:
        sk_name_lower = sk.canonical_name.lower()
        user_prof = user_skill_map.get(sk_name_lower)
        if user_prof is None:
            # Check aliases
            for a in (sk.aliases_json or []):
                if a.lower() in user_skill_map:
                    user_prof = user_skill_map[a.lower()]
                    break

        item = {
            "skill_uid": sk.skill_uid,
            "skill_name": sk.canonical_name,
            "category": sk.skill_category,
            "required_proficiency": sk.proficiency_level,
            "definition": sk.definition,
            "practical_task": sk.practical_task,
            "resume_evidence_unverified": sk.skill_uid in resume_skill_ids,
        }

        if user_prof is not None:
            if user_prof >= sk.proficiency_level:
                demonstrated.append({**item, "user_proficiency": user_prof, "status": "Demonstrated"})
            else:
                elevation_needed.append({
                    **item,
                    "user_proficiency": user_prof,
                    "target_proficiency": sk.proficiency_level,
                    "proficiency_gap": sk.proficiency_level - user_prof,
                    "status": "Needs Elevation",
                })
        else:
            if sk.is_mandatory.lower() == "mandatory":
                missing_mandatory.append({**item, "status": "Missing Mandatory"})
            else:
                missing_preferred.append({**item, "status": "Missing Preferred"})

    total_req = len(target_skills)
    demonstrated_count = len(demonstrated)
    partial_count = len(elevation_needed) * 0.5
    has_declared_evidence = bool(demonstrated or elevation_needed)
    readiness_pct = (
        round(((demonstrated_count + partial_count) / total_req) * 100, 1)
        if has_declared_evidence and total_req
        else None
    )

    # Experience gaps & recommendations
    experience_gaps = []
    if missing_mandatory:
        experience_gaps.append(f"Acquire {len(missing_mandatory)} missing mandatory core competency/competencies.")
    if elevation_needed:
        experience_gaps.append(f"Elevate depth in {len(elevation_needed)} skill(s) to meet {target_level} expectations.")

    learning_sequence = [s["skill_name"] for s in missing_mandatory] + [s["skill_name"] for s in elevation_needed]

    record = UserSkillProfileAssessment(
        user_id=user_id,
        target_role=role.canonical_name,
        specialization=specialization_slug,
        current_level=current_level,
        target_level=target_level,
        demonstrated_skills_json=demonstrated,
        missing_mandatory_skills_json=missing_mandatory,
        missing_preferred_skills_json=missing_preferred,
        elevation_skills_json=elevation_needed,
        qualifications_needed_json=[],
        experience_gaps_json=experience_gaps,
        learning_sequence_json=learning_sequence,
        readiness_pct=readiness_pct if readiness_pct is not None else 0.0,
        evidence_summary=(
            f"Self-assessed estimate against {total_req} criteria for {role.canonical_name} ({target_level})."
            if has_declared_evidence
            else "Readiness unavailable because no proficiency evidence was supplied for the target role."
        ),
    )
    db.add(record)
    db.commit()

    return {
        "assessment_id": record.id,
        "target_role": role.canonical_name,
        "specialization": specialization_slug,
        "current_level": current_level,
        "target_level": target_level,
        "readiness_pct": readiness_pct,
        "readiness_basis": "self_declared" if has_declared_evidence else None,
        "resume_evidence_skill_ids": sorted(resume_skill_ids),
        "demonstrated_skills": demonstrated,
        "missing_mandatory_skills": missing_mandatory,
        "missing_preferred_skills": missing_preferred,
        "elevation_skills": elevation_needed,
        "experience_gaps": experience_gaps,
        "recommended_learning_order": learning_sequence,
        "total_evaluated_skills": total_req,
        "evaluated_at": record.created_at.isoformat() if record.created_at else datetime.now().isoformat(),
    }


# ---------------------------------------------------------------------------
# 8. PHASE 8: UNIVERSAL ADMIN EXCEL / CSV MANAGEMENT
# ---------------------------------------------------------------------------

def export_universal_taxonomy_csv(db: Session, export_type: str = "all") -> str:
    """Export complete universal taxonomy to standardized CSV text."""
    ensure_universal_career_engine_seeded(db)
    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "Industry",
        "Domain",
        "Role Family",
        "Canonical Role",
        "Role Slug",
        "Pathway Type",
        "Skill UID",
        "Skill Name",
        "Skill Category",
        "Is Mandatory",
        "Required Proficiency",
        "Definition",
        "Practical Task",
        "Assessment Method",
    ])

    roles = db.execute(select(UniversalRole).order_by(UniversalRole.default_industry, UniversalRole.canonical_name)).scalars().all()
    for r in roles:
        skills = db.execute(select(UniversalSkill).where(UniversalSkill.role_id == r.id)).scalars().all()
        if not skills:
            writer.writerow([
                r.default_industry,
                r.domain.name if r.domain else "",
                r.role_family,
                r.canonical_name,
                r.slug,
                r.pathway_type,
                "", "", "", "", "", r.description or "", "", "",
            ])
        else:
            for sk in skills:
                writer.writerow([
                    r.default_industry,
                    r.domain.name if r.domain else "",
                    r.role_family,
                    r.canonical_name,
                    r.slug,
                    r.pathway_type,
                    sk.skill_uid,
                    sk.canonical_name,
                    sk.skill_category,
                    sk.is_mandatory,
                    sk.proficiency_level,
                    sk.definition,
                    sk.practical_task or "",
                    sk.assessment_method or "",
                ])

    return output.getvalue()


def preview_universal_taxonomy_import(csv_text: str) -> dict[str, Any]:
    """Inspect uploaded CSV data, identify columns, infer classifications, and prepare preview."""
    reader = csv.DictReader(io.StringIO(csv_text))
    fieldnames = [f.strip().lower() for f in (reader.fieldnames or [])]

    # Map possible column names
    col_map = {
        "industry": next((f for f in fieldnames if "industry" in f), None),
        "domain": next((f for f in fieldnames if "domain" in f), None),
        "role": next((f for f in fieldnames if "role" in f or "title" in f or "job" in f), None),
        "skill": next((f for f in fieldnames if "skill" in f), None),
        "category": next((f for f in fieldnames if "category" in f or "type" in f), None),
        "proficiency": next((f for f in fieldnames if "proficien" in f or "level" in f), None),
        "definition": next((f for f in fieldnames if "defin" in f or "desc" in f), None),
    }

    parsed_rows = []
    inferred_count = 0
    errors = []

    for idx, row in enumerate(reader, start=2):
        role_val = (row.get(col_map["role"] or "") or "").strip()
        skill_val = (row.get(col_map["skill"] or "") or "").strip()
        ind_val = (row.get(col_map["industry"] or "") or "").strip()
        dom_val = (row.get(col_map["domain"] or "") or "").strip()

        if not role_val and not skill_val:
            continue

        # Intelligent inference for missing optional fields
        if not ind_val:
            ind_val = "Information Technology" if any(k in role_val.lower() for k in ("developer", "software", "cloud", "data")) else "General Industry"
            inferred_count += 1
        if not dom_val:
            dom_val = "Engineering" if "engineer" in role_val.lower() else "Operations"
            inferred_count += 1

        prof_val = 3
        if col_map["proficiency"]:
            try:
                prof_val = max(1, min(5, int(re.search(r"\d+", str(row.get(col_map["proficiency"])))[0])))
            except Exception:
                prof_val = 3

        parsed_rows.append({
            "row_index": idx,
            "role": role_val,
            "skill": skill_val,
            "industry": ind_val,
            "domain": dom_val,
            "category": (row.get(col_map["category"] or "") or "Technical skills").strip(),
            "proficiency": prof_val,
            "definition": (row.get(col_map["definition"] or "") or f"Core requirement for {role_val}.").strip(),
        })

    return {
        "total_rows": len(parsed_rows),
        "inferred_fields_count": inferred_count,
        "detected_columns": col_map,
        "sample_preview": parsed_rows[:10],
        "errors": errors,
        "can_commit": len(parsed_rows) > 0,
    }


def commit_universal_taxonomy_import(db: Session, preview_rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Commit verified preview rows into universal taxonomy tables."""
    ensure_universal_career_engine_seeded(db)
    inserted_roles = 0
    inserted_skills = 0

    for r in preview_rows:
        role_name = r["role"]
        skill_name = r["skill"]
        if not role_name:
            continue

        role_slug = re.sub(r"[^a-z0-9]+", "-", role_name.lower()).strip("-")
        role = db.execute(select(UniversalRole).where(UniversalRole.slug == role_slug)).scalar_one_or_none()
        if not role:
            # Create domain if not exists
            dom_slug = re.sub(r"[^a-z0-9]+", "-", r["domain"].lower()).strip("-")
            dom = db.execute(select(UniversalDomain).where(UniversalDomain.slug == dom_slug)).scalar_one_or_none()
            if not dom:
                ind = db.execute(select(UniversalIndustry).limit(1)).scalar_one()
                dom = UniversalDomain(
                    industry_id=ind.id,
                    name=r["domain"],
                    slug=dom_slug,
                    is_custom=True,
                )
                db.add(dom)
                db.flush()

            role = UniversalRole(
                domain_id=dom.id,
                canonical_name=role_name,
                slug=role_slug,
                role_family=r["domain"],
                default_industry=r["industry"],
                description=f"Imported role: {role_name}",
                is_custom=True,
            )
            db.add(role)
            db.flush()
            inserted_roles += 1

        if skill_name:
            sk_uid = f"SKL-IMP-{abs(hash(f'{role_slug}-{skill_name}')) % 1000000:06d}"
            existing_sk = db.execute(select(UniversalSkill).where(UniversalSkill.skill_uid == sk_uid)).scalar_one_or_none()
            if not existing_sk:
                sk = UniversalSkill(
                    skill_uid=sk_uid,
                    canonical_name=skill_name,
                    definition=r.get("definition", f"Core competency for {role_name}."),
                    industry=r.get("industry", "General"),
                    domain=r.get("domain", "General"),
                    role_id=role.id,
                    role_name=role.canonical_name,
                    skill_category=r.get("category", "Technical skills"),
                    proficiency_level=r.get("proficiency", 3),
                    is_mandatory="Mandatory",
                    source_reference="Admin Excel/CSV Import",
                )
                db.add(sk)
                inserted_skills += 1

    db.commit()
    return {
        "status": "success",
        "inserted_roles": inserted_roles,
        "inserted_skills": inserted_skills,
    }
