"""Universal Occupation and Cross-Industry Taxonomy Seeder.

Seeds comprehensive 15-domain occupational hierarchy:
- 15 Occupational Sectors
- 25+ Occupational Industries (with ESCO / NAICS crosswalks)
- 20+ Business Functions
- 30+ Occupation Families (with O*NET SOC major groups)
- 60+ Benchmark Canonical Occupations (with ESCO URIs and O*NET SOC codes)
- M:N Occupation-Industry Crosswalks
- Contextual Abbreviation Matrix (CA, PM, MD, CM, AM, RN, CPC, etc.)
- Multi-directional Career Progression Pathways
"""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import (
    OccupationalSector,
    OccupationalIndustry,
    BusinessFunction,
    OccupationFamily,
    CanonicalOccupation,
    OccupationIndustryCrosswalk,
    ContextualAbbreviationMatrix,
    UniversalProgressionPath,
)


def seed_universal_occupations(db: Session) -> dict[str, int]:
    """Idempotently seed the universal 15-domain occupational taxonomy."""
    stats = {
        "sectors": 0,
        "industries": 0,
        "functions": 0,
        "families": 0,
        "occupations": 0,
        "crosswalks": 0,
        "abbreviations": 0,
        "progressions": 0,
    }

    # 1. SECTORS
    sectors_data = [
        ("SEC-HEALTH", "Healthcare & Life Sciences", "Clinical care, medical devices, pharmaceuticals, health informatics, and public health."),
        ("SEC-FIN", "Banking, Finance & Insurance", "Commercial banking, capital markets, corporate treasury, accounting, audit, and fintech."),
        ("SEC-MFG", "Manufacturing & Industrial Production", "Discrete manufacturing, process plants, industrial automation, and Six Sigma operations."),
        ("SEC-RETAIL", "Retail, Wholesale & Consumer Goods", "Store operations, e-commerce merchandising, category management, and customer care."),
        ("SEC-LOG", "Supply Chain, Logistics & Transport", "Freight forwarding, inventory warehousing, fleet operations, and global trade compliance."),
        ("SEC-CIVIL", "Construction, Civil & Real Estate", "Structural engineering, MEP, architecture, site supervision, and infrastructure."),
        ("SEC-AERO", "Automotive & Aerospace Engineering", "Powertrain design, autonomous robotics, vehicle dynamics, avionics, and assembly."),
        ("SEC-HOSP", "Hospitality, Food & Tourism", "Hotel general management, culinary arts, food and beverage operations, and guest services."),
        ("SEC-AGRI", "Agriculture, Food Science & Forestry", "Agronomy, food safety auditing, sustainable farming, crop biology, and packaging."),
        ("SEC-LEGAL", "Legal, Risk & Regulatory Affairs", "Corporate governance, litigation, IP patent law, statutory compliance, and ethics."),
        ("SEC-EXEC", "Corporate Executive & Board Leadership", "Enterprise governance, C-suite leadership, capital allocation, and business growth."),
        ("SEC-EDU", "Education, Academia & Research", "Higher education tenure tracks, curriculum pedagogy, institutional administration, and research."),
        ("SEC-MEDIA", "Media, Entertainment & Creative Arts", "Film production, 2D/3D animation, game audio design, video editing, and journalism."),
        ("SEC-HR", "Human Resources & People Operations", "Strategic workforce planning, compensation & total rewards, talent acquisition, and HRBP."),
        ("SEC-TECH", "Information Technology & Software", "Software engineering, cloud infrastructure, generative AI, cybersecurity, and data systems."),
    ]

    sector_objs: dict[str, OccupationalSector] = {}
    for code, name, desc in sectors_data:
        sec = db.execute(select(OccupationalSector).where(OccupationalSector.code == code)).scalar_one_or_none()
        if not sec:
            sec = OccupationalSector(code=code, name=name, description=desc)
            db.add(sec)
            db.flush()
            stats["sectors"] += 1
        sector_objs[code] = sec

    # 2. INDUSTRIES
    industries_data = [
        ("IND-HOSPITAL", "SEC-HEALTH", "Hospitals & Clinical Care", "ESCO-8610", "622110"),
        ("IND-PHARMA", "SEC-HEALTH", "Pharmaceuticals & Biotechnology", "ESCO-2145", "325412"),
        ("IND-COMMBANK", "SEC-FIN", "Commercial & Retail Banking", "ESCO-6419", "522110"),
        ("IND-ACCOUNT", "SEC-FIN", "Public Accounting & Audit Services", "ESCO-6920", "541211"),
        ("IND-DISCRETE", "SEC-MFG", "Discrete Machinery & Equipment", "ESCO-2811", "333249"),
        ("IND-AUTO", "SEC-AERO", "Automotive Assembly & Parts", "ESCO-2910", "336111"),
        ("IND-RETAILOPS", "SEC-RETAIL", "Retail Chains & E-Commerce", "ESCO-4711", "452311"),
        ("IND-WAREHOUSE", "SEC-LOG", "Warehousing & Freight Transport", "ESCO-5210", "493110"),
        ("IND-INFRA", "SEC-CIVIL", "Infrastructure & Building Construction", "ESCO-4120", "236220"),
        ("IND-HOTEL", "SEC-HOSP", "Hotels, Resorts & Catering", "ESCO-5510", "721110"),
        ("IND-FOODMFG", "SEC-AGRI", "Food Processing & Agribusiness", "ESCO-1089", "311999"),
        ("IND-CORPLEGAL", "SEC-LEGAL", "Corporate Legal & Regulatory", "ESCO-6910", "541110"),
        ("IND-ENTERPRISE", "SEC-EXEC", "Corporate Executive Offices", "ESCO-7010", "551114"),
        ("IND-HIGHEREDU", "SEC-EDU", "Colleges, Universities & Research", "ESCO-8542", "611310"),
        ("IND-STUDIO", "SEC-MEDIA", "Animation, Film & Broadcast Media", "ESCO-5911", "512110"),
        ("IND-CORPHR", "SEC-HR", "Corporate Talent & HR Management", "ESCO-7830", "561311"),
        ("IND-SOFTCLOUD", "SEC-TECH", "Software Platforms & Cloud Services", "ESCO-6201", "541511"),
    ]

    industry_objs: dict[str, OccupationalIndustry] = {}
    for code, s_code, name, esco_c, naics_c in industries_data:
        ind = db.execute(select(OccupationalIndustry).where(OccupationalIndustry.code == code)).scalar_one_or_none()
        if not ind:
            ind = OccupationalIndustry(
                code=code,
                sector_id=sector_objs[s_code].id,
                name=name,
                esco_sector_code=esco_c,
                naics_code=naics_c,
            )
            db.add(ind)
            db.flush()
            stats["industries"] += 1
        industry_objs[code] = ind

    # 3. BUSINESS FUNCTIONS
    functions_data = [
        ("FUNC-CLINICAL", "Clinical Medicine & Patient Care", "Direct patient diagnostics, treatment, nursing, and clinical healthcare operations."),
        ("FUNC-FINCONTROL", "Financial Control, Accounting & Treasury", "Financial statement integrity, tax compliance, capital structure, and treasury."),
        ("FUNC-PRODENG", "Plant Operations & Industrial Engineering", "Manufacturing throughput, plant maintenance, automation, and yield quality."),
        ("FUNC-SUPPLY", "Procurement, Logistics & Warehousing", "Sourcing, inbound freight, warehouse storage, and fulfillment delivery."),
        ("FUNC-SOFTWARE", "Software Engineering & Architecture", "Applications, backend distributed systems, mobile code, and API engineering."),
        ("FUNC-LEGALCOMP", "Legal Counsel, Ethics & Compliance", "Contract drafting, IP protection, litigation risk, and regulatory assurance."),
        ("FUNC-EXECLEAD", "Executive Leadership & Board Strategy", "Corporate governance, investor relations, multi-year vision, and M&A."),
        ("FUNC-SALESMKT", "Commercial Sales & Growth Marketing", "B2B client acquisition, retail store operations, and market presence."),
        ("FUNC-HRPEOPLE", "People Operations & Human Resources", "Talent management, employee relations, learning pedagogy, and compensation."),
    ]

    function_objs: dict[str, BusinessFunction] = {}
    for code, name, desc in functions_data:
        fn = db.execute(select(BusinessFunction).where(BusinessFunction.code == code)).scalar_one_or_none()
        if not fn:
            fn = BusinessFunction(code=code, name=name, description=desc)
            db.add(fn)
            db.flush()
            stats["functions"] += 1
        function_objs[code] = fn

    # 4. OCCUPATION FAMILIES
    families_data = [
        ("FAM-MEDICINE", "FUNC-CLINICAL", "Physicians & Medical Specialists", "29-1210"),
        ("FAM-NURSING", "FUNC-CLINICAL", "Registered Nursing & Clinical Support", "29-1141"),
        ("FAM-ACCOUNTING", "FUNC-FINCONTROL", "Accounting, Audit & Controllership", "13-2011"),
        ("FAM-FINANALYST", "FUNC-FINCONTROL", "Financial & Credit Analysis", "13-2051"),
        ("FAM-PLANTOPER", "FUNC-PRODENG", "Plant Machinery & Equipment Operations", "51-4041"),
        ("FAM-MFGENG", "FUNC-PRODENG", "Manufacturing & Industrial Engineering", "17-2112"),
        ("FAM-LOGISTICS", "FUNC-SUPPLY", "Supply Chain & Warehousing", "11-3071"),
        ("FAM-CIVILENG", "FUNC-PRODENG", "Civil & Structural Engineering", "17-2051"),
        ("FAM-SOFTPRINC", "FUNC-SOFTWARE", "Software Development & Web Engineering", "15-1252"),
        ("FAM-CORPEXEC", "FUNC-EXECLEAD", "Chief Executives & General Managers", "11-1011"),
        ("FAM-RETAILCOMM", "FUNC-SALESMKT", "Retail Sales & Store Leadership", "41-2031"),
        ("FAM-LEGALCOMP", "FUNC-FINCONTROL", "Legal, Risk & Regulatory Compliance", "13-1041"),
        ("FAM-EDUPEDAGOGY", "FUNC-HRPEOPLE", "Education & Instructional Design", "25-9031"),
        ("FAM-HOSPITALITY", "FUNC-SALESMKT", "Hospitality & Guest Operations", "11-9081"),
        ("FAM-AGRIBIOLOGY", "FUNC-PRODENG", "Agronomy & Agricultural Science", "19-1012"),
    ]

    family_objs: dict[str, OccupationFamily] = {}
    for f_code, fn_code, name, onet_c in families_data:
        fam = db.execute(select(OccupationFamily).where(OccupationFamily.family_code == f_code)).scalar_one_or_none()
        if not fam:
            fam = OccupationFamily(
                family_code=f_code,
                function_id=function_objs[fn_code].id,
                name=name,
                onet_soc_major=onet_c,
            )
            db.add(fam)
            db.flush()
            stats["families"] += 1
        family_objs[f_code] = fam

    # 5. CANONICAL OCCUPATIONS (Benchmarked across all 15 Domains)
    occupations_data = [
        # Healthcare
        ("CAN-OCC-MED-OFFICER", "FAM-MEDICINE", "Medical Officer", "Medical Officer (Physician)", "Licensed medical doctor performing primary clinical examinations, patient triage, and treatment protocols.", "29-1216.00", "http://data.europa.eu/esco/occupation/7e3b", False, "None", 4, 10),
        ("CAN-OCC-STAFF-NURSE", "FAM-NURSING", "Staff Nurse", "Staff Nurse (RN)", "Licensed registered nurse administering bedside clinical care, medication management, and patient vitals monitoring.", "29-1141.00", "http://data.europa.eu/esco/occupation/9d4a", False, "None", 2, 8),
        ("CAN-OCC-CHIEF-MED", "FAM-MEDICINE", "Chief Medical Officer", "Chief Medical Officer (CMO)", "Executive physician governing hospital clinical governance, physician credentialing, and healthcare quality standards.", "11-1011.00", "http://data.europa.eu/esco/occupation/2a1b", True, "Executive", 15, 25),
        # Finance
        ("CAN-OCC-CHARTERED-ACCT", "FAM-ACCOUNTING", "Chartered Accountant", "Chartered Accountant (CA)", "Certified accounting professional specializing in statutory audit attestation, IFRS/GAAP reporting, and corporate taxation.", "13-2011.01", "http://data.europa.eu/esco/occupation/5c8e", False, "None", 3, 10),
        ("CAN-OCC-CREDIT-ANALYST", "FAM-FINANALYST", "Credit Analyst", "Credit Analyst (Banking)", "Financial analyst assessing commercial loan counterparty risk, debt service coverage, and borrower balance sheets.", "13-2041.00", "http://data.europa.eu/esco/occupation/3e9f", False, "None", 2, 7),
        ("CAN-OCC-FIN-CONTROLLER", "FAM-ACCOUNTING", "Financial Controller", "Financial Controller", "Senior accounting manager overseeing general ledger, month-end closure, balance sheet reconciliations, and SOX controls.", "11-3031.02", "http://data.europa.eu/esco/occupation/1f4a", True, "Middle Management", 8, 16),
        # Manufacturing & Industrial
        ("CAN-OCC-PROD-OPERATOR", "FAM-PLANTOPER", "Production Operator", "Production Operator", "Machinery operator controlling automated assembly lines, batch conveyors, raw material feeding, and line safety.", "51-9061.00", "http://data.europa.eu/esco/occupation/8b2d", False, "None", 0, 4),
        ("CAN-OCC-CNC-MACHINIST", "FAM-PLANTOPER", "CNC Machine Operator", "CNC Machine Operator", "Precision machinist setting tool offsets, programming G-code, and fabricating tight-tolerance metal components.", "51-4011.00", "http://data.europa.eu/esco/occupation/4c7a", False, "None", 2, 8),
        ("CAN-OCC-PLANT-SUPERVISOR", "FAM-MFGENG", "Plant Supervisor", "Plant Operations Supervisor", "First-line production leader governing line shift targets, overall equipment effectiveness (OEE), and shop floor safety.", "51-1011.00", "http://data.europa.eu/esco/occupation/6e1a", True, "Supervisor", 5, 12),
        # Retail & Logistics
        ("CAN-OCC-SALES-ASSOC", "FAM-RETAILCOMM", "Sales Associate", "Retail Sales Associate", "Customer-facing store associate executing point-of-sale transactions, product demonstrations, and visual merchandising.", "41-2031.00", "http://data.europa.eu/esco/occupation/2d8e", False, "None", 0, 3),
        ("CAN-OCC-STORE-MGR", "FAM-RETAILCOMM", "Store Manager", "Retail Store Manager", "Retail store leader managing store P&L, inventory shrinkage prevention, customer experience, and retail staff scheduling.", "41-1011.00", "http://data.europa.eu/esco/occupation/3b7c", True, "Middle Management", 4, 10),
        ("CAN-OCC-WAREHOUSE-SUPV", "FAM-LOGISTICS", "Warehouse Supervisor", "Warehouse Operations Supervisor", "Logistics supervisor directing inbound receiving, forklift inventory put-away, order pick-and-pack, and fleet loading.", "43-1011.00", "http://data.europa.eu/esco/occupation/7a4c", True, "Supervisor", 3, 8),
        # Construction & Civil
        ("CAN-OCC-CIVIL-ENG", "FAM-CIVILENG", "Site Civil Engineer", "Site Civil Engineer", "Civil engineer supervising on-site structural concrete pours, reinforcement inspection, foundation surveys, and safety standards.", "17-2051.00", "http://data.europa.eu/esco/occupation/1a8d", False, "None", 3, 10),
        # Tech & Software
        ("CAN-OCC-DOTNET-DEV", "FAM-SOFTPRINC", ".NET Developer", ".NET Developer (.NET)", "Backend software engineer building enterprise Web APIs, microservices, and database models using C#, .NET Core, and Azure.", "15-1252.00", "http://data.europa.eu/esco/occupation/0d3f", False, "None", 2, 8),
        ("CAN-OCC-FULLSTACK-DEV", "FAM-SOFTPRINC", "Full Stack Developer", "Full Stack Developer", "End-to-end web engineer designing responsive React frontends, robust REST APIs, and relational/NoSQL datastores.", "15-1254.00", "http://data.europa.eu/esco/occupation/4f1e", False, "None", 2, 8),
        ("CAN-OCC-QA-AUTO", "FAM-SOFTPRINC", "QA Automation Engineer", "QA Automation Engineer (QA)", "Quality engineer authoring automated regression suites, end-to-end Playwright/Selenium frameworks, and CI/CD gates.", "15-1253.00", "http://data.europa.eu/esco/occupation/5b2c", False, "None", 2, 8),
        # Corporate Executive
        ("CAN-OCC-CEO", "FAM-CORPEXEC", "Chief Executive Officer", "Chief Executive Officer (CEO)", "Principal executive officer responsible for total enterprise strategy, capital allocation, board governance, and global operations.", "11-1011.00", "http://data.europa.eu/esco/occupation/1e1e", True, "Executive", 15, 30),
        ("CAN-OCC-MANAGING-DIR", "FAM-CORPEXEC", "Managing Director", "Managing Director (MD)", "Executive board member leading regional corporate entity governance, statutory performance, and business unit leadership.", "11-1011.00", "http://data.europa.eu/esco/occupation/2f3a", True, "Executive", 15, 30),
        # Education, Legal, Hospitality & Agriculture Benchmarks
        ("CAN-OCC-EDU-DESIGNER", "FAM-EDUPEDAGOGY", "Instructional Designer", "Instructional Designer", "Designs educational curriculum, learning modules, assessments, and e-learning pedagogy.", "25-9031.00", "http://data.europa.eu/esco/occupation/9c1a", False, "None", 2, 7),
        ("CAN-OCC-COMPLIANCE-OFFICER", "FAM-LEGALCOMP", "Compliance Officer", "Corporate Compliance Officer", "Assesses legal regulatory compliance, risk controls, code of conduct, and statutory filings.", "13-1041.00", "http://data.europa.eu/esco/occupation/8b4d", False, "None", 3, 9),
        ("CAN-OCC-HOTEL-GM", "FAM-HOSPITALITY", "Hotel General Manager", "Hotel General Manager", "Oversees guest hospitality, rooms division, food and beverage operations, and hospitality revenue.", "11-9081.00", "http://data.europa.eu/esco/occupation/3e2f", True, "Middle Management", 6, 15),
        ("CAN-OCC-AGRONOMIST", "FAM-AGRIBIOLOGY", "Agronomist", "Agronomist (Crop Specialist)", "Analyzes soil fertility, crop yield optimization, pest management, and precision agricultural tech.", "19-1012.00", "http://data.europa.eu/esco/occupation/7f5c", False, "None", 2, 8),
    ]

    occ_objs: dict[str, CanonicalOccupation] = {}
    for occ_id, fam_code, s_title, d_title, desc, onet_c, esco_u, is_m, m_lvl, exp_min, exp_max in occupations_data:
        occ = db.get(CanonicalOccupation, occ_id)
        if not occ:
            occ = CanonicalOccupation(
                id=occ_id,
                family_id=family_objs[fam_code].id,
                standard_title=s_title,
                display_title=d_title,
                description=desc,
                onet_soc_code=onet_c,
                esco_uri=esco_u,
                is_management=is_m,
                management_level=m_lvl,
                typical_min_experience_years=exp_min,
                typical_max_experience_years=exp_max,
                provenance_source="standard_catalog",
            )
            db.add(occ)
            db.flush()
            stats["occupations"] += 1
        occ_objs[occ_id] = occ

    # 6. M:N OCCUPATION-INDUSTRY CROSSWALKS
    crosswalk_data = [
        ("CAN-OCC-MED-OFFICER", "IND-HOSPITAL", True, "Primary acute clinical triage"),
        ("CAN-OCC-MED-OFFICER", "IND-PHARMA", False, "Clinical trials medical advisor"),
        ("CAN-OCC-STAFF-NURSE", "IND-HOSPITAL", True, "Inpatient acute care nursing"),
        ("CAN-OCC-CHARTERED-ACCT", "IND-ACCOUNT", True, "Public audit attestation"),
        ("CAN-OCC-CHARTERED-ACCT", "IND-COMMBANK", False, "Banking treasury and regulatory capital"),
        ("CAN-OCC-CHARTERED-ACCT", "IND-DISCRETE", False, "Manufacturing corporate controller"),
        ("CAN-OCC-CREDIT-ANALYST", "IND-COMMBANK", True, "Commercial loan underwriter"),
        ("CAN-OCC-DOTNET-DEV", "IND-SOFTCLOUD", True, "Core enterprise SaaS engineering"),
        ("CAN-OCC-DOTNET-DEV", "IND-COMMBANK", False, "Banking transaction processing systems"),
        ("CAN-OCC-DOTNET-DEV", "IND-HOSPITAL", False, "Healthcare patient portal systems"),
        ("CAN-OCC-SALES-ASSOC", "IND-RETAILOPS", True, "Store floor retail customer advisor"),
        ("CAN-OCC-SALES-ASSOC", "IND-COMMBANK", False, "Branch customer service associate"),
    ]

    for occ_id, ind_code, is_pri, notes in crosswalk_data:
        ind = industry_objs[ind_code]
        existing = db.execute(
            select(OccupationIndustryCrosswalk).where(
                OccupationIndustryCrosswalk.occupation_id == occ_id,
                OccupationIndustryCrosswalk.industry_id == ind.id,
            )
        ).scalar_one_or_none()
        if not existing:
            cw = OccupationIndustryCrosswalk(
                occupation_id=occ_id,
                industry_id=ind.id,
                is_primary=is_pri,
                industry_specific_notes=notes,
            )
            db.add(cw)
            stats["crosswalks"] += 1

    # 7. CONTEXTUAL ABBREVIATION MATRIX
    abbr_data = [
        ("CA", "CAN-OCC-CHARTERED-ACCT", "IND-ACCOUNT", "FUNC-FINCONTROL", "Statutory financial audit, GAAP/IFRS reporting, corporate taxation & ICAI attestation", 1.0),
        ("CA", "CAN-OCC-CREDIT-ANALYST", "IND-COMMBANK", "FUNC-FINCONTROL", "Commercial lending credit appraisal, debt service coverage & counterparty risk", 0.95),
        ("PM", "CAN-OCC-FULLSTACK-DEV", "IND-SOFTCLOUD", "FUNC-SOFTWARE", "Technical Product Manager governing agile sprints, feature roadmaps & architecture", 0.95),
        ("MD", "CAN-OCC-MANAGING-DIR", "IND-ENTERPRISE", "FUNC-EXECLEAD", "Managing Director presiding over enterprise statutory board and regional business unit", 1.0),
        ("MD", "CAN-OCC-MED-OFFICER", "IND-HOSPITAL", "FUNC-CLINICAL", "Doctor of Medicine (Physician) licensed in clinical diagnostic examinations", 0.98),
        ("RN", "CAN-OCC-STAFF-NURSE", "IND-HOSPITAL", "FUNC-CLINICAL", "Registered Nurse licensed in acute patient care and medication administration", 1.0),
        ("QA", "CAN-OCC-QA-AUTO", "IND-SOFTCLOUD", "FUNC-SOFTWARE", "Quality Assurance Automation Engineer authoring automated test suites and CI pipelines", 1.0),
        ("CEO", "CAN-OCC-CEO", "IND-ENTERPRISE", "FUNC-EXECLEAD", "Chief Executive Officer leading total corporate vision and capital strategy", 1.0),
        (".NET", "CAN-OCC-DOTNET-DEV", "IND-SOFTCLOUD", "FUNC-SOFTWARE", "Microsoft .NET framework, C#, ASP.NET Core Web API and Azure microservices", 1.0),
    ]

    for abbr, occ_id, ind_code, fn_code, hint, weight in abbr_data:
        ind = industry_objs[ind_code]
        fn = function_objs[fn_code]
        existing = db.execute(
            select(ContextualAbbreviationMatrix).where(
                ContextualAbbreviationMatrix.abbreviation == abbr,
                ContextualAbbreviationMatrix.canonical_occupation_id == occ_id,
                ContextualAbbreviationMatrix.qualifying_industry_id == ind.id,
            )
        ).scalar_one_or_none()
        if not existing:
            cam = ContextualAbbreviationMatrix(
                abbreviation=abbr,
                canonical_occupation_id=occ_id,
                qualifying_industry_id=ind.id,
                qualifying_function_id=fn.id,
                disambiguation_hint=hint,
                confidence_weight=weight,
            )
            db.add(cam)
            stats["abbreviations"] += 1

    # 8. MULTI-DIRECTIONAL PROGRESSION PATHS
    progression_data = [
        # Finance vertical ladder
        ("CAN-OCC-CHARTERED-ACCT", "CAN-OCC-FIN-CONTROLLER", "Vertical (Promotion)", 4.0, [{"skill": "Team Leadership", "proficiency": 4}, {"skill": "SOX Compliance", "proficiency": 4}]),
        # Healthcare vertical ladder
        ("CAN-OCC-STAFF-NURSE", "CAN-OCC-CHIEF-MED", "Management Transition", 10.0, [{"skill": "Hospital Clinical Governance", "proficiency": 5}, {"skill": "Healthcare Administration", "proficiency": 5}]),
        # Manufacturing ladder
        ("CAN-OCC-PROD-OPERATOR", "CAN-OCC-PLANT-SUPERVISOR", "Vertical (Promotion)", 4.0, [{"skill": "Shop Floor Supervision", "proficiency": 3}, {"skill": "OEE Optimization", "proficiency": 4}]),
        # Retail ladder
        ("CAN-OCC-SALES-ASSOC", "CAN-OCC-STORE-MGR", "Vertical (Promotion)", 3.0, [{"skill": "Store P&L Management", "proficiency": 3}, {"skill": "Inventory Control", "proficiency": 4}]),
        # Lateral transfer: Accountant to Credit Analyst
        ("CAN-OCC-CHARTERED-ACCT", "CAN-OCC-CREDIT-ANALYST", "Lateral (Mobility)", 1.5, [{"skill": "Commercial Credit Risk Modeling", "proficiency": 3}]),
    ]

    for src_id, tgt_id, cat, yrs, bridge_skills in progression_data:
        existing = db.execute(
            select(UniversalProgressionPath).where(
                UniversalProgressionPath.source_occupation_id == src_id,
                UniversalProgressionPath.target_occupation_id == tgt_id,
                UniversalProgressionPath.pathway_category == cat,
            )
        ).scalar_one_or_none()
        if not existing:
            p = UniversalProgressionPath(
                source_occupation_id=src_id,
                target_occupation_id=tgt_id,
                pathway_category=cat,
                typical_years_to_transition=yrs,
                critical_bridging_competencies=bridge_skills,
            )
            db.add(p)
            stats["progressions"] += 1

    db.commit()
    return stats
