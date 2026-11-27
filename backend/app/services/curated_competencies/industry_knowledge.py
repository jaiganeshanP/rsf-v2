"""Curated competency definitions for Industry Knowledge (S010, S011, S012, S027, S029, S030, S033, S044, S056, S057, S063, S064, S065)."""

from typing import Any

INDUSTRY_KNOWLEDGE_SKILLS: dict[str, dict[str, Any]] = {
    "S010": {
        "id": "S010", "name": "Credit Risk Analysis", "category": "Industry Knowledge",
        "definition": "Analyse borrower and portfolio information to assess credit risk.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand the 5 Cs of Credit: Character, Capacity, Capital, Collateral, and Conditions.", "Calculate debt-to-income (DTI) and loan-to-value (LTV) ratios from financial statements.", "Interpret consumer and commercial credit bureau reports (FICO / Experian / Dun & Bradstreet)."],
                "concepts_and_subskills": ["5 Cs of Credit framework", "Debt-to-Income (DTI) & Loan-to-Value (LTV)", "Credit scores (FICO range 300-850)", "Credit bureau report inspection", "Delinquency and default definitions"],
                "practical_exercises": [{"title": "Consumer Credit Underwriting Assessment", "description": "Review loan applicant financials, calculate DTI and LTV ratios, and document an approval/denial recommendation based on underwriting guidelines.", "task_type": "underwriting_case"}],
                "expected_performance": "Calculates debt ratios and evaluates basic creditworthiness against standard underwriting criteria under supervision.",
                "assessment_criteria": ["Accurate DTI and LTV mathematical calculations", "Proper credit bureau trade-line interpretation", "Clear justification of underwriting recommendations"],
                "evidence_of_proficiency": "Completed loan underwriting evaluation sheet with ratio calculations.", "hours": 12.0
            },
            2: {
                "learning_outcomes": ["Perform financial statement spreading: analyze income statements, balance sheets, and cash flows to calculate DSCR (Debt Service Coverage Ratio).", "Assess collateral valuation, loan covenants, and borrower repayment capacity.", "Assign internal credit risk ratings according to institutional risk rating scorecards."],
                "concepts_and_subskills": ["Financial statement spreading & normalization", "Debt Service Coverage Ratio (DSCR)", "Working Capital and leverage ratios", "Collateral haircuts and perfection of liens", "Commercial risk rating scorecards (1 to 10 scale)"],
                "practical_exercises": [{"title": "Commercial Borrower Financial Spreading", "description": "Spread 3 years of audited commercial financial statements, calculate historical DSCR and leverage, and assign an internal credit risk grade.", "task_type": "financial_spreading"}],
                "expected_performance": "Autonomously spreads financial statements, calculates DSCR coverage, and assigns risk ratings.",
                "assessment_criteria": ["Accurate EBITDA adjustments and cash flow calculation", "Proper DSCR calculation reflecting debt amortization", "Defensible internal risk rating assignment"],
                "evidence_of_proficiency": "Commercial credit memorandum with financial spreading analysis.", "hours": 20.0
            },
            3: {
                "learning_outcomes": ["Model Credit Risk parameters: Probability of Default (PD), Loss Given Default (LGD), and Exposure at Default (EAD).", "Calculate Expected Loss (EL = PD x LGD x EAD) across commercial and consumer portfolios.", "Perform sensitivity analysis and scenario testing on portfolio credit quality under economic downturns."],
                "concepts_and_subskills": ["Basel III/IV Credit Risk framework (PD, LGD, EAD)", "Expected Loss (EL) vs Unexpected Loss (UL)", "Transition matrices and credit migration tracking", "Sensitivity stress testing (interest rate hikes, recession shocks)", "Allowance for Credit Losses (CECL - Current Expected Credit Losses)"],
                "practical_exercises": [{"title": "Portfolio Expected Loss & Stress Testing Model", "description": "Build an analytical model in Python/Excel calculating portfolio Expected Loss and stress-testing default rates under a 300bps interest rate shock.", "task_type": "credit_risk_model"}],
                "expected_performance": "Models portfolio PD/LGD/EAD parameters, estimates CECL allowances, and conducts portfolio stress tests.",
                "assessment_criteria": ["Mathematically sound Expected Loss formulation", "Statistically valid credit migration matrix transitions", "Actionable portfolio risk mitigation recommendations"],
                "evidence_of_proficiency": "Portfolio Credit Risk Stress Testing Model and Executive Risk Report.", "hours": 30.0
            },
            4: {
                "learning_outcomes": ["Build and validate statistical credit scoring scorecards using Weight of Evidence (WoE) and Information Value (IV).", "Develop macroeconomic credit loss forecasting models for regulatory capital (CCAR / DFAST / Basel Internal Ratings-Based - IRB).", "Design credit risk mitigation structures: syndicated facilities, credit default swaps (CDS), and collateral optimization."],
                "concepts_and_subskills": ["Scorecard development (Logistic Regression, WoE, IV)", "Regulatory capital modeling (Basel Advanced IRB, RWA calculations)", "CCAR / DFAST macroeconomic scenario forecasting", "Credit concentration risk and limits monitoring", "Credit derivative hedging basics (CDS)"],
                "practical_exercises": [{"title": "Credit Scorecard Development & WoE Transformation", "description": "Develop a statistical credit scoring scorecard in Python using Weight of Evidence transformations and validate discriminatory power via Gini / AUC.", "task_type": "scorecard_development"}],
                "expected_performance": "Develops regulatory-compliant credit scorecards, models risk-weighted assets (RWA), and calculates regulatory capital.",
                "assessment_criteria": ["High model discriminatory power (Gini coefficient > 0.45 / AUC > 0.75)", "Compliance with Basel IRB regulatory specifications", "Stable Information Value metrics across validation samples"],
                "evidence_of_proficiency": "Credit Risk Scorecard Development Technical Documentation and Validation Report.", "hours": 40.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise credit risk appetite frameworks, risk-adjusted return on capital (RAROC), and capital allocation strategies.", "Lead executive credit committees, board risk reporting, and regulatory examinations (Federal Reserve, OCC, ECB).", "Establish corporate credit policy, concentration limits, and crisis management frameworks."],
                "concepts_and_subskills": ["Enterprise Risk Appetite Framework (RAF)", "Risk-Adjusted Return on Capital (RAROC)", "Supervisory regulatory relations (Fed / OCC / EBA)", "Concentration limit governance and economic capital allocation"],
                "practical_exercises": [{"title": "Enterprise Credit Risk Appetite & Capital Allocation Blueprint", "description": "Architect an enterprise credit risk appetite framework for a commercial bank, establishing portfolio limits, RAROC hurdle rates, and board reporting KPIs.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Chief Credit Officer / Principal Risk Architect setting enterprise credit risk policy, capital allocation, and regulatory compliance.",
                "assessment_criteria": ["Comprehensive credit risk appetite framework aligned with corporate strategy", "Full regulatory examination clearance with zero supervisory matters requiring attention (MRAs)", "Optimized capital allocation maximizing shareholder value"],
                "evidence_of_proficiency": "Enterprise Credit Risk Policy Framework and Capital Allocation Charter.", "hours": 50.0
            }
        }
    },
    "S011": {
        "id": "S011", "name": "AML Transaction Monitoring", "category": "Industry Knowledge",
        "definition": "Identify suspicious transaction patterns for anti-money-laundering controls.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand money laundering stages: Placement, Layering, and Integration.", "Recognize classic suspicious indicators: structuring (smurfing below $10,000 reporting threshold), rapid velocity, and unusual cash deposits.", "Triage transaction monitoring alerts in financial crime compliance platforms (Actimize, Mantas, Verafin)."],
                "concepts_and_subskills": ["Stages of Money Laundering (Placement, Layering, Integration)", "Bank Secrecy Act (BSA) & USA PATRIOT Act basics", "Currency Transaction Reports (CTR - $10,000 threshold)", "Suspicious Activity Report (SAR) red flags", "Alert triage and case disposition"],
                "practical_exercises": [{"title": "Suspicious Transaction Alert Triage", "description": "Review 5 flagged transaction alerts, inspect customer transaction history, and document initial justification for escalating or clearing the alert.", "task_type": "alert_triage"}],
                "expected_performance": "Triages automated transaction monitoring alerts and identifies common money laundering red flags under supervision.",
                "assessment_criteria": ["Accurate identification of structuring and layering patterns", "Clear, evidence-backed alert disposition notes", "Adherence to operational triage SLAs"],
                "evidence_of_proficiency": "Documented alert review workbook with narrative escalation justifications.", "hours": 12.0
            },
            2: {
                "learning_outcomes": ["Conduct comprehensive Anti-Money Laundering (AML) investigations across customer accounts and counterparties.", "Perform Know Your Customer (KYC) / Customer Due Diligence (CDD) reviews and beneficial ownership verification.", "Draft detailed, narrative Suspicious Activity Reports (SARs) meeting FinCEN regulatory standards."],
                "concepts_and_subskills": ["End-to-End AML investigation methodology", "Customer Due Diligence (CDD) & Enhanced Due Diligence (EDD)", "Ultimate Beneficial Ownership (UBO) identification", "FinCEN Suspicious Activity Report (SAR) narrative drafting", "Sanctions screening (OFAC, PEP checks)"],
                "practical_exercises": [{"title": "Full SAR Investigation & Narrative Drafting", "description": "Conduct a full investigation into a high-risk commercial account exhibiting structuring and rapid wire movement, and draft a complete FinCEN-compliant SAR narrative.", "task_type": "sar_investigation"}],
                "expected_performance": "Autonomously conducts financial crime investigations, verifies beneficial ownership, and authors audit-ready SAR narratives.",
                "assessment_criteria": ["Comprehensive 5Ws SAR narrative (Who, What, When, Where, Why)", "Rigorous counterparty flow-of-funds tracing", "Strict compliance with FinCEN filing timelines"],
                "evidence_of_proficiency": "Completed investigative case file and finalized FinCEN SAR narrative.", "hours": 20.0
            },
            3: {
                "learning_outcomes": ["Design, calibrate, and backtest automated transaction monitoring rules and threshold parameters.", "Perform Below-the-Line (BTL) and Above-the-Line (ATL) statistical testing to validate detection scenarios.", "Analyze trade-based money laundering (TBML) and cross-border correspondent banking risks."],
                "concepts_and_subskills": ["Rule threshold tuning and calibration methodology", "Above-The-Line (ATL) and Below-The-Line (BTL) statistical sampling", "Trade-Based Money Laundering (TBML) detection", "Correspondent banking nested account risk", "False positive reduction strategies"],
                "practical_exercises": [{"title": "Transaction Monitoring Rule Calibration & BTL Analysis", "description": "Analyze 6 months of wire transfer data, conduct BTL statistical sampling on a rapid movement rule, and recommend adjusted thresholds cutting false positives by 35%.", "task_type": "rule_calibration"}],
                "expected_performance": "Calibrates transaction monitoring rules, performs ATL/BTL statistical validation, and optimizes alert productivity.",
                "assessment_criteria": ["Statistically sound BTL sample validation showing zero missed true positives", "Significant reduction in false positive alert volumes", "Comprehensive model calibration documentation"],
                "evidence_of_proficiency": "Rule Calibration and BTL Validation Report with recommended threshold adjustments.", "hours": 30.0
            },
            4: {
                "learning_outcomes": ["Implement machine learning and graph network analytics to uncover hidden money laundering syndicates and mule rings.", "Model customer peer group dynamic profiling (outlier detection relative to peer behavioral distributions).", "Lead regulatory AML audits and ensure compliance with FinCEN, OCC, and Financial Action Task Force (FATF) standards."],
                "concepts_and_subskills": ["Graph network analytics (Louvain community detection for mule rings)", "Unsupervised anomaly detection (Isolation Forests, Autoencoders for outlier detection)", "Customer peer group segmentation", "FATF 40 Recommendations compliance", "Independent AML audit preparation"],
                "practical_exercises": [{"title": "Graph Analytics Mule Network Detection", "description": "Build a network graph analysis pipeline in Python (NetworkX) analyzing transactional flows to identify connected money mule rings across retail accounts.", "task_type": "graph_aml"}],
                "expected_performance": "Applies network graph analytics to uncover complex illicit networks and defends monitoring models during regulatory exams.",
                "assessment_criteria": ["Accurate identification of circular fund flows and mule aggregators", "Clear audit trail explaining algorithmic detection decisions", "Rigorous compliance with regulatory examination standards"],
                "evidence_of_proficiency": "Graph Analytics Detection Package and Regulatory AML Examination Defense Pack.", "hours": 40.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise Financial Crime Compliance (FCC) technology roadmaps, surveillance platforms, and corporate risk appetite.", "Formulate institutional AML/BSA policies, sanctions compliance programs, and board risk reporting.", "Direct enterprise defense during regulatory enforcement actions, consent decrees, and monitorships."],
                "concepts_and_subskills": ["Enterprise Financial Crime Compliance Architecture", "Corporate AML Risk Appetite & Risk Assessment (EWRA)", "Regulatory enforcement defense (Consent decree remediation)", "Global sanctions evasion architecture and geopolitical risk governance"],
                "practical_exercises": [{"title": "Enterprise Financial Crime Compliance Blueprint & EWRA", "description": "Architect a global financial crime surveillance framework, formulating the Enterprise-Wide Risk Assessment (EWRA) for a multi-jurisdictional bank.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Chief Compliance Officer / Head of AML Surveillance setting institutional financial crime policy, technology strategy, and regulatory relations.",
                "assessment_criteria": ["Comprehensive institutional AML governance and regulatory alignment", "Zero regulatory enforcement actions or consent decrees", "C-suite and board endorsement of financial crime risk strategy"],
                "evidence_of_proficiency": "Enterprise AML Surveillance Architecture Blueprint and Institutional AML Policy Charter.", "hours": 50.0
            }
        }
    },
    "S012": {
        "id": "S012", "name": "Regulatory Reporting", "category": "Industry Knowledge",
        "definition": "Prepare and validate reports required by financial regulators.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand the regulatory reporting landscape: Federal Reserve, OCC, FDIC, SEC, and international equivalents (PRA / EBA).", "Navigate core regulatory return schedules (e.g. Call Report / FFIEC 031/041, balance sheet line items).", "Reconcile reported line items back to source general ledger balances."],
                "concepts_and_subskills": ["Regulatory reporting objectives and supervisory authorities", "FFIEC Call Report structure (Schedules RC, RI, RC-R)", "General Ledger (GL) to regulatory line mapping", "Basic variance analysis across quarters", "Filing deadlines and submission portals"],
                "practical_exercises": [{"title": "Call Report Schedule RC Reconciliation", "description": "Reconcile bank loan and deposit general ledger account balances to Call Report Schedule RC line items, documenting variance explanations.", "task_type": "gl_reconciliation"}],
                "expected_performance": "Performs general ledger to regulatory return reconciliations and validates line mappings under supervision.",
                "assessment_criteria": ["Zero unexplained reconciliation variances", "Accurate mapping to regulatory reporting instructions", "Timely completion ahead of filing deadlines"],
                "evidence_of_proficiency": "Reconciliation workpaper and completed regulatory reporting schedule.", "hours": 12.0
            },
            2: {
                "learning_outcomes": ["Prepare intermediate regulatory returns: FR Y-9C (Consolidated Financial Statements for Bank Holding Companies) schedules.", "Perform quarter-over-quarter analytical reviews and document meaningful variance explanations for examiners.", "Validate regulatory reporting arithmetic logic and internal cross-schedule validation rules (edit checks)."],
                "concepts_and_subskills": ["FR Y-9C schedule preparation (HC, HC-R, HC-L)", "Intercompany elimination entries in consolidation", "Quality Edit Checks (Validity, Quality, and Intra-series checks)", "Quarter-over-Quarter (QoQ) variance threshold analysis", "Regulatory instruction changes tracking"],
                "practical_exercises": [{"title": "FR Y-9C Schedule HC Consolidation & Edit Check Validation", "description": "Prepare FR Y-9C Schedule HC from subsidiary trial balances, perform intercompany eliminations, and execute regulatory edit checks.", "task_type": "regulatory_filing"}],
                "expected_performance": "Autonomously prepares bank holding company regulatory returns and resolves internal edit checks.",
                "assessment_criteria": ["100% resolution of regulatory edit check warnings", "Auditable intercompany elimination trail", "Clear, examiner-ready variance narratives"],
                "evidence_of_proficiency": "Validated regulatory return filing package and documented edit check resolutions.", "hours": 20.0
            },
            3: {
                "learning_outcomes": ["Prepare capital adequacy and liquidity regulatory returns: Basel III / IV standardized approach, Schedule RC-R, and FR 2052a (LCR / NSFR).", "Automate data extraction from core banking systems and data warehouses into regulatory reporting engines (AxiomSL / OneSumX).", "Implement automated regulatory change management tracking supervisory instruction revisions."],
                "concepts_and_subskills": ["Risk-Weighted Assets (RWA) calculation under standardized approach", "Liquidity Coverage Ratio (LCR) and Net Stable Funding Ratio (NSFR) - FR 2052a", "Regulatory reporting engines (AxiomSL, Wolters Kluwer OneSumX)", "Automated ETL pipeline validation for regulatory feeds", "BCBS 239 Risk Data Aggregation principles"],
                "practical_exercises": [{"title": "RWA Calculation & FR 2052a Liquidity Pipeline", "description": "Build an automated SQL pipeline calculating standardized Risk-Weighted Assets for commercial exposures, feeding directly into regulatory capital returns.", "task_type": "rwa_calculation"}],
                "expected_performance": "Models Basel capital calculations, manages liquidity returns, and automates regulatory data pipelines.",
                "assessment_criteria": ["Accurate RWA risk-weight bucket assignments conforming to Basel rules", "Automated regulatory reporting feed passing all reconciliation checks", "Full alignment with BCBS 239 governance principles"],
                "evidence_of_proficiency": "Automated regulatory capital pipeline code and validated regulatory return workpapers.", "hours": 30.0
            },
            4: {
                "learning_outcomes": ["Lead Comprehensive Capital Analysis and Review (CCAR) and Dodd-Frank Act Stress Testing (DFAST) reporting (FR Y-14A/Q/M).", "Implement automated end-to-end data lineage from atomic transaction to final regulatory cell (BCBS 239 compliance).", "Defend regulatory returns during target supervisory examinations and audit reviews."],
                "concepts_and_subskills": ["FR Y-14A/Q/M schedules and stress testing submission", "BCBS 239 full compliance and data lineage architecture", "Regulatory data quality issue management & remediation", "Supervisory examination defense (Federal Reserve / OCC reviews)", "Attestation controls and SOX-like regulatory testing"],
                "practical_exercises": [{"title": "FR Y-14Q Wholesale Credit Schedule Automation & Lineage", "description": "Design an automated generation pipeline for FR Y-14Q Schedule H (Wholesale Risk) with complete automated column-to-cell data lineage.", "task_type": "ccar_automation"}],
                "expected_performance": "Leads CCAR/DFAST stress testing filings, establishes BCBS 239 data lineage, and leads regulatory audits.",
                "assessment_criteria": ["Zero material restatements or reporting errors across filing cycles", "Comprehensive BCBS 239 data lineage documentation", "Successful defense of regulatory filings before supervisory examiners"],
                "evidence_of_proficiency": "FR Y-14Q Automated Reporting Architecture and BCBS 239 Data Lineage Specification.", "hours": 40.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise regulatory reporting platforms, regulatory technology (RegTech) strategy, and CFO attestation frameworks.", "Establish corporate regulatory reporting policy, supervisory relationship governance, and board audit reporting.", "Direct enterprise response to regulatory reporting enforcement actions, restatements, and structural changes."],
                "concepts_and_subskills": ["Enterprise Regulatory Reporting Architecture & RegTech Strategy", "Executive Attestation & Governance Frameworks (Section 165 Dodd-Frank)", "Supervisory Agency Relations and Examination Strategy", "Corporate Capital Strategy & Regulatory Policy Alignment"],
                "practical_exercises": [{"title": "Enterprise RegTech Architecture & Attestation Blueprint", "description": "Architect a centralized enterprise regulatory reporting platform integrating core banking, risk, and treasury with formal CFO attestation controls.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Chief Regulatory Reporting Officer / Principal RegTech Architect directing corporate regulatory filings, governance, and supervisory relations.",
                "assessment_criteria": ["100% timely, error-free regulatory submissions across global jurisdictions", "Robust executive attestation framework protecting senior leadership", "Seamless regulatory agency relationship and positive examination ratings"],
                "evidence_of_proficiency": "Enterprise Regulatory Reporting Strategy Blueprint and CFO Attestation Charter.", "hours": 50.0
            }
        }
    },
    "S027": {
        "id": "S027", "name": "HL7 FHIR", "category": "Industry Knowledge",
        "definition": "Exchange healthcare information using HL7 FHIR standards.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand FHIR core principles: RESTful API design, resources, elements, and JSON/XML representations.", "Inspect core FHIR resources: Patient, Practitioner, Observation, Condition, Encounter, and MedicationRequest.", "Perform read and search requests on public FHIR test servers (HAPI FHIR) using GET."],
                "concepts_and_subskills": ["FHIR paradigm (Resources, Elements, References)", "Core clinical resources (Patient, Observation, Condition)", "FHIR JSON syntax and resource structure", "FHIR RESTful interactions (GET [base]/Patient/[id])", "FHIR search parameters (?name=Smith&birthdate=1980)"],
                "practical_exercises": [{"title": "FHIR Server Query & Resource Parsing", "description": "Execute queries against a public HAPI FHIR server, extract patient demographics and vital sign observations, and validate JSON syntax.", "task_type": "fhir_query"}],
                "expected_performance": "Queries FHIR endpoints using RESTful parameters and parses FHIR JSON resource structures under supervision.",
                "assessment_criteria": ["Valid FHIR REST search syntax", "Accurate parsing of resource elements and references", "Understanding of resource lifecycle"],
                "evidence_of_proficiency": "Executed FHIR API search script and parsed JSON output.", "hours": 12.0
            },
            2: {
                "learning_outcomes": ["Create, update, and delete FHIR resources using standard REST interactions (POST, PUT, DELETE).", "Construct FHIR Bundles: transaction bundles, batch bundles, and searchset bundles.", "Understand FHIR data types: primitives, complex types (CodeableConcept, Coding, Quantity, Period, Identifier)."],
                "concepts_and_subskills": ["FHIR RESTful mutations (POST create, PUT update, DELETE)", "FHIR Bundles (type: transaction, batch, searchset)", "CodeableConcept vs Coding", "Identifier and reference resolution (urn:uuid vs literal references)", "ETags and version-aware updates (If-Match)"],
                "practical_exercises": [{"title": "FHIR Transaction Bundle Creation", "description": "Construct a FHIR transaction bundle creating a new Patient, an associated Encounter, and two Observation vitals in a single atomic POST request.", "task_type": "fhir_bundle"}],
                "expected_performance": "Autonomously constructs atomic FHIR transaction bundles and implements version-aware updates.",
                "assessment_criteria": ["Valid transaction bundle syntax with proper local urn:uuid resolution", "Correct CodeableConcept and Coding structures", "Atomic execution in FHIR server without rollback"],
                "evidence_of_proficiency": "Functional FHIR transaction bundle JSON payload and verified server response.", "hours": 20.0
            },
            3: {
                "learning_outcomes": ["Work with FHIR Profiling: StructureDefinitions, ElementDefinitions, and Implementation Guides (US Core / mCODE).", "Validate FHIR resource instances against profiles using the official HL7 Java FHIR Validator.", "Implement SMART on FHIR OAuth2 app authorization flows (launch context, token exchange, scopes)."],
                "concepts_and_subskills": ["FHIR Profiling (StructureDefinition, slicing, cardinality constraints)", "US Core Implementation Guide profiles", "FHIR instance validation (HL7 Validator CLI)", "SMART on FHIR specification (patient/*.read, launch context)", "Extensions and modifierExtensions handling"],
                "practical_exercises": [{"title": "US Core Profile Validation & SMART App Launch", "description": "Profile a clinical dataset to US Core Patient and Condition standards, validate using the FHIR validator, and simulate a SMART on FHIR authorization launch.", "task_type": "fhir_profiling"}],
                "expected_performance": "Profiles clinical data to national Implementation Guides (US Core) and validates resources with the HL7 validator.",
                "assessment_criteria": ["Zero validation errors or unrecognized slice errors against US Core profiles", "Accurate mapping of clinical concepts to required ValueSets", "Secure SMART on FHIR token exchange"],
                "evidence_of_proficiency": "Validated FHIR JSON resources and official HL7 Validator execution report.", "hours": 30.0
            },
            4: {
                "learning_outcomes": ["Author custom FHIR Implementation Guides using FSH (FHIR Shorthand) and SUSHI compiler.", "Deploy and manage enterprise HAPI FHIR / Azure Health Data Services / Google Cloud Healthcare API servers.", "Implement advanced FHIR operations: $everything, $match (MPI), $export (Bulk Data Access)."],
                "concepts_and_subskills": ["FHIR Shorthand (FSH) and SUSHI compiler", "Implementation Guide publisher tooling", "FHIR Bulk Data Access specification ($export, ndjson)", "High-throughput FHIR server architecture and database indexing", "FHIR Subscriptions (webhooks / rest-hook)"],
                "practical_exercises": [{"title": "Custom Implementation Guide with FSH & Bulk Export", "description": "Author a custom FHIR profile using FHIR Shorthand (FSH), compile with SUSHI, and build an automated client consuming $export Bulk Data.", "task_type": "fsh_implementation_guide"}],
                "expected_performance": "Authors custom Implementation Guides in FSH, compiles with SUSHI, and manages enterprise FHIR server infrastructure.",
                "assessment_criteria": ["Clean SUSHI compilation with zero warnings or errors", "Generated IG conforming to HL7 publishing standards", "High-throughput Bulk Data processing"],
                "evidence_of_proficiency": "Published custom Implementation Guide website and FSH source repository.", "hours": 40.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise healthcare data platforms natively centered on FHIR across health systems and payers.", "Establish national and international FHIR governance, regulatory compliance (CMS Interoperability Rule, ONC Cures Act).", "Contribute to HL7 FHIR work groups, standard specifications, and global interoperability accelerators (Argonaut, Da Vinci)."],
                "concepts_and_subskills": ["Enterprise FHIR-Native Healthcare Architecture", "CMS / ONC Regulatory Mandates & Compliance", "Global Interoperability Accelerators (Da Vinci, Gravity, Vulcan)", "FHIR semantic translation governance across legacy health systems"],
                "practical_exercises": [{"title": "Enterprise FHIR-Native Health Platform Blueprint", "description": "Architect a centralized health system data platform unifying clinical and payer data under FHIR APIs, compliant with CMS and ONC rules.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Chief FHIR Architect / National Interoperability Leader directing enterprise FHIR platform strategy, regulatory compliance, and standards work.",
                "assessment_criteria": ["Complete compliance with all federal interoperability mandates", "Enterprise-wide adoption of standardized FHIR profiles", "Active contribution to HL7 standard development"],
                "evidence_of_proficiency": "Enterprise FHIR Architecture Strategy Blueprint and National Interoperability Governance Charter.", "hours": 50.0
            }
        }
    },
    "S029": {
        "id": "S029", "name": "Clinical Data Standards", "category": "Industry Knowledge",
        "definition": "Apply healthcare data standards and terminology in clinical datasets.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand the purpose of standardized clinical terminologies in reducing healthcare ambiguity.", "Identify major clinical code systems: SNOMED CT (concepts/findings), LOINC (labs), RxNorm (medications), ICD-10-CM (diagnoses).", "Look up clinical terms and codes using public terminology browsers (NIH NLM, SNOMED browser)."],
                "concepts_and_subskills": ["Clinical terminology vs classifications", "SNOMED CT overview (Concept ID, Description ID)", "LOINC overview (Component, Property, Time, System, Scale, Method)", "RxNorm overview (RxCUI, brand vs generic)", "ICD-10-CM overview"],
                "practical_exercises": [{"title": "Clinical Terminology Lookup & Mapping", "description": "Lookup standard codes for 10 common diagnoses, laboratory tests, and medications across ICD-10, LOINC, and RxNorm.", "task_type": "terminology_lookup"}],
                "expected_performance": "Navigates terminology browsers and identifies standard codes for clinical conditions under supervision.",
                "assessment_criteria": ["Accurate code matching for specified clinical concepts", "Proper distinction between lab tests (LOINC) and diagnoses (ICD-10)", "Understanding of code structure"],
                "evidence_of_proficiency": "Completed terminology crosswalk worksheet with verified standard codes.", "hours": 12.0
            },
            2: {
                "learning_outcomes": ["Map local laboratory test catalogs to standard LOINC codes following Regenstrief mapping guidelines.", "Map local pharmacy formularies to RxNorm Clinical Drug concepts (RxCUI).", "Validate clinical datasets against national value sets from the Value Set Authority Center (VSAC)."],
                "concepts_and_subskills": ["LOINC 6-axis mapping methodology", "RxNorm term types (IN, PIN, SCD, SBD)", "Value Set Authority Center (VSAC) navigation and OIDs", "Mapping local master files to standard terminologies", "Handling unmapped concepts and exceptions"],
                "practical_exercises": [{"title": "Hospital Lab Catalog to LOINC Mapping", "description": "Map 25 hospital chemistry and hematology lab test order items to canonical LOINC codes, documenting mapping rationale for each axis.", "task_type": "loinc_mapping"}],
                "expected_performance": "Autonomously maps local hospital lab and medication catalogs to LOINC and RxNorm standards.",
                "assessment_criteria": ["Accurate mapping across all 6 LOINC axes", "Correct RxNorm term type resolution", "Documentation of unmapped edge cases"],
                "evidence_of_proficiency": "Hospital Laboratory and Medication Terminology Mapping Spreadsheet with clinician sign-off.", "hours": 20.0
            },
            3: {
                "learning_outcomes": ["Perform complex semantic mapping using SNOMED CT concept hierarchies, relationships, and attributes.", "Build terminology transformation pipelines using UMLS (Unified Medical Language System) APIs.", "Implement FHIR Terminology Services ($lookup, $validate-code, $expand, $translate) on terminology servers."],
                "concepts_and_subskills": ["SNOMED CT compositional grammar and relationship attributes", "UMLS Metathesaurus and CUI mapping", "FHIR Terminology Service operations (CodeSystem, ValueSet, ConceptMap)", "Automated code translation pipelines", "Terminology versioning and deprecation handling"],
                "practical_exercises": [{"title": "FHIR Terminology Service & ConceptMap Deployment", "description": "Deploy a FHIR ConceptMap translating local hospital clinic codes to SNOMED CT and test translation via the $translate operation.", "task_type": "fhir_terminology"}],
                "expected_performance": "Deploys FHIR Terminology Services, maps complex SNOMED CT hierarchies, and automates translation.",
                "assessment_criteria": ["Correct ConceptMap equivalence mappings (equivalent, wider, narrower)", "Seamless $translate execution returning valid target codes", "Accurate UMLS CUI cross-referencing"],
                "evidence_of_proficiency": "FHIR ConceptMap resource JSON and automated terminology translation script.", "hours": 30.0
            },
            4: {
                "learning_outcomes": ["Design and maintain enterprise Terminology Management Systems (Health Language / Apelon DTS / Ontoserver).", "Transform disparate clinical datasets into the OMOP Common Data Model (CDM) for observational research.", "Govern local terminology extensions and author formal Value Sets for clinical quality reporting."],
                "concepts_and_subskills": ["OMOP Common Data Model (CDM) transformation and Athena vocabulary mapping", "Enterprise Terminology Server architecture (Ontoserver)", "Authoring and publishing custom Value Sets with VSAC", "Quality measure terminology auditing (eCQM / HEDIS value sets)", "Semantic consistency validation in research data warehouses"],
                "practical_exercises": [{"title": "EHR to OMOP Common Data Model ETL", "description": "Map an EHR encounters and conditions dataset to OMOP CDM v5.4, resolving non-standard source concepts to standard OMOP concept IDs.", "task_type": "omop_mapping"}],
                "expected_performance": "Architects OMOP Common Data Model transformations and governs enterprise terminology servers.",
                "assessment_criteria": ["100% of source records mapped to standard OMOP concepts or marked 0 with audit trail", "Clean OMOP table constraints and relationship adherence", "Consistent terminology server synchronization"],
                "evidence_of_proficiency": "OMOP CDM ETL mapping specification and validated research dataset extract.", "hours": 40.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise-wide clinical data standards governance, health system semantic interoperability, and terminology ontology.", "Direct national/international clinical terminology development and standards harmonization (HL7, SNOMED International).", "Govern clinical AI semantic data integrity, knowledge graph ontologies, and regulatory terminology compliance."],
                "concepts_and_subskills": ["Enterprise Health System Semantic Ontology Strategy", "Standards Development Organization (SDO) leadership", "Clinical Knowledge Graph architecture and OWL/RDF ontologies", "Regulatory healthcare semantics compliance (Cures Act, HIPAA code sets)"],
                "practical_exercises": [{"title": "Enterprise Clinical Semantics & Ontology Blueprint", "description": "Architect a centralized health system semantic ontology framework harmonizing data across 10 hospital systems into an enterprise knowledge graph.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Chief Healthcare Ontologist / Principal Clinical Data Standards Architect setting enterprise semantic standards and ontology strategy.",
                "assessment_criteria": ["Unification of healthcare data semantics across all health system platforms", "Zero data loss or semantic drift during clinical information exchange", "International recognition and standards committee alignment"],
                "evidence_of_proficiency": "Enterprise Clinical Data Standards Strategy Blueprint and Healthcare Ontology Charter.", "hours": 50.0
            }
        }
    },
    "S030": {
        "id": "S030", "name": "Healthcare Data Privacy", "category": "Industry Knowledge",
        "definition": "Handle patient and health information in line with applicable privacy controls.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand HIPAA Privacy and Security Rules: Protected Health Information (PHI) definitions and the 18 direct identifiers.", "Apply the Minimum Necessary rule when accessing patient medical records.", "Recognize common patient privacy breaches (snooping, unauthorized disclosure, unencrypted transmission)."],
                "concepts_and_subskills": ["HIPAA Privacy, Security, and Breach Notification Rules", "18 HIPAA PHI Identifiers (Names, Dates, SSN, MRN, etc.)", "The Minimum Necessary Rule", "Business Associate Agreements (BAA) basics", "Clean desk and workstation privacy physical security"],
                "practical_exercises": [{"title": "PHI Identification & De-identification Exercise", "description": "Review a simulated medical record extract, highlight all 18 HIPAA identifiers, and redact them to create a safe document.", "task_type": "phi_redaction"}],
                "expected_performance": "Identifies all 18 HIPAA PHI identifiers and follows minimum necessary principles under supervision.",
                "assessment_criteria": ["100% accurate identification of all direct PHI identifiers", "Zero unauthorized disclosures", "Strict adherence to access logging"],
                "evidence_of_proficiency": "PHI identification and redaction assessment workpaper.", "hours": 10.0
            },
            2: {
                "learning_outcomes": ["Implement the HIPAA Safe Harbor de-identification method (removal of 18 identifiers and geographic/date constraints).", "Configure Role-Based Access Controls (RBAC) and data classification tags on patient databases.", "Draft compliant Business Associate Agreements (BAAs) and understand subcontractor liability."],
                "concepts_and_subskills": ["HIPAA Safe Harbor De-identification standard", "Limited Data Sets (LDS) and Data Use Agreements (DUA)", "Database encryption at rest (AES-256) and in transit (TLS 1.3)", "BAA provisions and compliance monitoring", "Privacy incident reporting workflows"],
                "practical_exercises": [{"title": "Safe Harbor De-identification Pipeline", "description": "Write a Python script that takes patient clinical records and automatically applies HIPAA Safe Harbor rules (shifting dates, generalizing ZIPs).", "task_type": "safe_harbor_script"}],
                "expected_performance": "Autonomously applies Safe Harbor de-identification and manages Business Associate Agreements.",
                "assessment_criteria": ["Complete removal of all 18 identifiers matching Safe Harbor rules", "Proper handling of dates (year only, age >89 grouped)", "Legally compliant BAA terms"],
                "evidence_of_proficiency": "Automated Safe Harbor de-identification script and verified de-identified dataset.", "hours": 18.0
            },
            3: {
                "learning_outcomes": ["Implement the HIPAA Expert Determination statistical de-identification method (managing re-identification risk thresholds).", "Conduct comprehensive Privacy Impact Assessments (PIA) and HIPAA Security Risk Assessments (SRA).", "Audit EHR access logs to detect employee Snooping and suspicious access patterns."],
                "concepts_and_subskills": ["Expert Determination methodology (k-anonymity, l-diversity, t-closeness)", "HIPAA Security Risk Assessment (SRA) execution", "EHR access audit trail analysis (FairWarning / Protenus / custom SQL)", "Breach risk assessment (Four-factor risk assessment test)", "State privacy law compliance (CCPA/CPRA, Texas Medical Records Privacy Act)"],
                "practical_exercises": [{"title": "EHR Snooping Audit & Breach Risk Assessment", "description": "Analyze 100,000 EHR chart access logs in SQL to detect suspicious employee access on VIP/family charts, and execute a 4-factor breach risk test.", "task_type": "privacy_audit"}],
                "expected_performance": "Executes statistical re-identification risk assessments, conducts SRAs, and audits access logs for snooping.",
                "assessment_criteria": ["Rigorous k-anonymity verification on quasi-identifiers", "Comprehensive documentation of 4-factor breach assessment", "Accurate detection of unauthorized chart views in audit logs"],
                "evidence_of_proficiency": "HIPAA Security Risk Assessment Document and EHR Privacy Audit Report.", "hours": 28.0
            },
            4: {
                "learning_outcomes": ["Architect technical privacy infrastructure: Privacy-Enhancing Technologies (PETs), Homomorphic Encryption, and Differential Privacy.", "Automate data subject rights (access, amendment, accounting of disclosures) across complex healthcare databases.", "Lead response to OCR (Office for Civil Rights) breach investigations and regulatory enforcement actions."],
                "concepts_and_subskills": ["Differential Privacy in health analytics (epsilon parameter tuning)", "Homomorphic encryption and secure multi-party computation (SMPC)", "Automated Accounting of Disclosures tracking", "OCR breach reporting and corrective action plan (CAP) management", "Consent management infrastructure (FHIR Consent resource)"],
                "practical_exercises": [{"title": "Differential Privacy Healthcare Analytics Pipeline", "description": "Implement a Python pipeline injecting calibrated Laplacian noise to satisfy differential privacy on epidemiological query results while preserving clinical utility.", "task_type": "differential_privacy"}],
                "expected_performance": "Engineers advanced privacy-preserving architectures (Differential Privacy / SMPC) and leads OCR breach responses.",
                "assessment_criteria": ["Mathematical proof of differential privacy guarantees (epsilon bounded)", "Preservation of analytical clinical validity", "Comprehensive OCR compliance documentation"],
                "evidence_of_proficiency": "Differentially private analytics codebase and OCR Corrective Action Response Package.", "hours": 38.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise-wide healthcare privacy governance, health system compliance strategy, and ethical data monetization frameworks.", "Formulate institutional privacy policies, chief privacy officer operating models, and board risk reporting.", "Direct health system defense during major national cybersecurity and privacy incidents, ensuring patient safety and regulatory clearance."],
                "concepts_and_subskills": ["Enterprise Health System Privacy Governance Architecture", "Chief Privacy Officer (CPO) Strategic Charter", "Ethical health data sharing and commercialization frameworks", "National regulatory privacy relations (HHS / OCR / FTC enforcement defense)"],
                "practical_exercises": [{"title": "Enterprise Healthcare Privacy & Data Governance Blueprint", "description": "Architect a centralized privacy framework for a 15-hospital academic medical center governing clinical research, AI data access, and vendor BAAs.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Chief Privacy Officer / Principal Healthcare Privacy Architect setting enterprise privacy strategy, research ethics, and regulatory defense.",
                "assessment_criteria": ["Zero OCR penalties or unresolved privacy violations", "Robust data trust enabling clinical innovation without privacy compromise", "Executive board endorsement and institutional charter adoption"],
                "evidence_of_proficiency": "Enterprise Healthcare Privacy Architecture Blueprint and Institutional Privacy Policy Charter.", "hours": 45.0
            }
        }
    },
    "S033": {
        "id": "S033", "name": "Revenue Cycle Management", "category": "Industry Knowledge",
        "definition": "Understand patient billing, claims and reimbursement workflows.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand the healthcare revenue cycle workflow: front-end (registration/scheduling), mid-cycle (coding/charge capture), and back-end (billing/collections).", "Differentiate between institutional claims (UB-04 / CMS-1450) and professional claims (CMS-1500).", "Verify patient insurance eligibility and co-pay/deductible requirements."],
                "concepts_and_subskills": ["Revenue cycle stages (Front-end, Mid-cycle, Back-end)", "CMS-1500 (Professional) vs UB-04 (Institutional) claim forms", "Insurance eligibility verification (EDI 270/271)", "Co-pay, deductible, and co-insurance definitions", "Prior authorization basics"],
                "practical_exercises": [{"title": "Insurance Eligibility & Patient Estimation", "description": "Review patient insurance benefits, parse an EDI 271 eligibility response, and calculate estimated out-of-pocket patient liability.", "task_type": "eligibility_check"}],
                "expected_performance": "Verifies patient insurance eligibility and understands core claim form structures under supervision.",
                "assessment_criteria": ["Accurate calculation of patient co-pay and deductible balances", "Proper distinction between professional and institutional billing", "Understanding of claim submission timing"],
                "evidence_of_proficiency": "Completed patient insurance verification workpaper with out-of-pocket cost calculation.", "hours": 12.0
            },
            2: {
                "learning_outcomes": ["Inspect and validate electronic healthcare claims using EDI standards: EDI 837 (Claims) and EDI 835 (Remittance Advice).", "Analyze Explanation of Benefits (EOB) and Claim Adjustment Reason Codes (CARC / RARC).", "Manage claim scrubbing and correct common billing edit errors ahead of clearinghouse submission."],
                "concepts_and_subskills": ["ANSI X12 EDI standards (EDI 837P, 837I, 835 ERA)", "CARC and RARC denial codes", "Claim Scrubber engines and clearinghouse edits", "Remittance reconciliation and payment posting", "Timely filing limits by payer"],
                "practical_exercises": [{"title": "EDI 837/835 Parsing & Claim Scrubbing", "description": "Parse an EDI 837P claim file in Python, identify missing modifier errors, and reconcile against an EDI 835 remittance advice showing paid amounts.", "task_type": "edi_parsing"}],
                "expected_performance": "Autonomously parses EDI 837/835 transactions, resolves claim scrubber edits, and interprets CARC/RARC codes.",
                "assessment_criteria": ["Clean EDI X12 parsing and validation", "Accurate resolution of claim billing edits", "Correct reconciliation of billed vs allowed amounts"],
                "evidence_of_proficiency": "EDI claim validation script and reconciled payment posting report.", "hours": 20.0
            },
            3: {
                "learning_outcomes": ["Design and execute structured Denial Management workflows: categorize denials, write appeals, and track recovery rates.", "Calculate and monitor core RCM KPIs: Days in Accounts Receivable (A/R), Clean Claim Rate (CCR), and Denial Rate.", "Perform Charge Capture auditing and clinical documentation improvement (CDI) reviews to prevent revenue leakage."],
                "concepts_and_subskills": ["Denial Management lifecycle and appeal letter drafting", "HFMA MAP Key Performance Indicators (Days in A/R, Clean Claim Rate, Cash Collection %)", "Charge Capture audits and Charge Description Master (CDM)", "Aging A/R analysis (0-30, 31-60, 61-90, 90+ days)", "Underpayment identification and contract compliance auditing"],
                "practical_exercises": [{"title": "Denial Remediation & A/R Aging Dashboard", "description": "Analyze hospital claims data in SQL to identify top denial reasons by payer, draft successful appeal templates, and build an A/R aging dashboard.", "task_type": "denial_management"}],
                "expected_performance": "Manages denial remediation workflows, authors effective appeal letters, and tracks HFMA MAP key indicators.",
                "assessment_criteria": ["Measurable reduction in hospital Days in A/R", "Comprehensive appeal justification citing payer medical policy", "Accurate calculation of Clean Claim Rate"],
                "evidence_of_proficiency": "Denial Management Analysis Report and executive A/R Performance Dashboard.", "hours": 30.0
            },
            4: {
                "learning_outcomes": ["Build automated predictive denial models predicting claim rejection probability prior to submission using ML.", "Implement automated Prior Authorization workflows using FHIR Da Vinci Implementation Guides (CRD, DTR, PAS).", "Manage value-based reimbursement models: Bundled Payments, Shared Savings, and Capitation contracts."],
                "concepts_and_subskills": ["Machine Learning for predictive claim denials", "Da Vinci Prior Authorization (Coverage Requirements Discovery, Documentation Templates, Prior Auth Support)", "Value-Based Care reimbursement (MIPS, APMs, Bundled Payments)", "Payer contract modeling and expected reimbursement engines", "Automated payment posting and robotic process automation (RPA)"],
                "practical_exercises": [{"title": "Predictive Denial Engine & Da Vinci Prior Auth", "description": "Train an XGBoost model predicting claim denials based on diagnosis/procedure pairings, and architect an automated prior authorization FHIR pipeline.", "task_type": "predictive_rcm"}],
                "expected_performance": "Engineers predictive denial prevention models and implements automated FHIR prior authorization workflows.",
                "assessment_criteria": ["Predictive model catches >80% of preventable denials before clearinghouse submission", "Compliance with FHIR Da Vinci PAS standards", "Accurate value-based contract settlement calculations"],
                "evidence_of_proficiency": "Predictive Claim Denial Model repository and Da Vinci Prior Authorization architecture document.", "hours": 40.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise Revenue Cycle strategy, health system financial operations, and payer-provider contracting.", "Establish health system-wide RCM governance, executive cash-acceleration programs, and bad debt reduction.", "Govern transition to Value-Based Care, risk-bearing clinical networks, and automated autonomous billing infrastructure."],
                "concepts_and_subskills": ["Enterprise Health System Financial Architecture", "Value-Based Care Strategy & Risk Contracting", "Autonomous Revenue Cycle Operating Models", "Payer Contracting Strategy and Executive Negotiation"],
                "practical_exercises": [{"title": "Enterprise Revenue Cycle Transformation Blueprint", "description": "Architect a centralized revenue cycle transformation blueprint for a $2B health system, integrating autonomous AI billing and cutting Days in A/R from 52 to 36.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Chief Revenue Officer / Head of Revenue Cycle setting enterprise health system billing strategy, payer contracts, and financial engineering.",
                "assessment_criteria": ["Millions in recovered net revenue and cash acceleration", "Substantial improvement in hospital operating margins", "C-suite and board endorsement of RCM transformation charter"],
                "evidence_of_proficiency": "Enterprise Revenue Cycle Transformation Blueprint and Health System Financial Strategy Charter.", "hours": 50.0
            }
        }
    },
    "S044": {
        "id": "S044", "name": "Information Security Fundamentals", "category": "Industry Knowledge",
        "definition": "Apply security principles including access control and secure handling.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand the CIA Triad: Confidentiality, Integrity, and Availability.", "Identify common cyber threats: phishing, malware, ransomware, and social engineering.", "Apply personal security hygiene: strong password generation, password managers, and multi-factor authentication (MFA)."],
                "concepts_and_subskills": ["CIA Triad principles", "Threat actors and common attack vectors", "Multi-Factor Authentication (MFA / 2FA)", "Password complexity and credential stuffing defenses", "Phishing identification and reporting"],
                "practical_exercises": [{"title": "Security Threat Assessment & MFA Setup", "description": "Audit personal authentication posture, configure hardware/TOTP MFA, and evaluate 5 suspicious email headers for phishing indicators.", "task_type": "security_audit"}],
                "expected_performance": "Demonstrates strong security hygiene, enforces MFA, and identifies social engineering attempts under guidance.",
                "assessment_criteria": ["Correct identification of phishing email indicators", "Proper MFA configuration", "Understanding of core CIA triad concepts"],
                "evidence_of_proficiency": "Completed Security Awareness and MFA Verification Workpaper.", "hours": 8.0
            },
            2: {
                "learning_outcomes": ["Implement the Principle of Least Privilege and Role-Based Access Control (RBAC).", "Understand cryptographic fundamentals: symmetric encryption (AES), asymmetric encryption (RSA/ECC), and hashing (SHA-256).", "Recognize the OWASP Top 10 web application security vulnerabilities (SQL Injection, XSS, Broken Access Control)."],
                "concepts_and_subskills": ["Principle of Least Privilege & Separation of Duties", "Symmetric vs Asymmetric Encryption & Digital Signatures", "Cryptographic Hashing (SHA-256, bcrypt)", "OWASP Top 10 vulnerabilities overview", "HTTPS, TLS certificates, and Public Key Infrastructure (PKI)"],
                "practical_exercises": [{"title": "OWASP Vulnerability Inspection & Cryptographic Hashing", "description": "Review sample code snippets to identify SQL Injection and XSS vulnerabilities, and write a Python script demonstrating secure password hashing with bcrypt.", "task_type": "owasp_review"}],
                "expected_performance": "Identifies OWASP Top 10 vulnerabilities in source code and applies cryptographic hashing and least privilege.",
                "assessment_criteria": ["Accurate spotting of unsanitized SQL queries and XSS vectors", "Proper use of salt and work factor in password hashing", "Clean RBAC privilege allocation"],
                "evidence_of_proficiency": "Code security review report and Python cryptographic script.", "hours": 15.0
            },
            3: {
                "learning_outcomes": ["Conduct threat modeling using frameworks like STRIDE or PASTA to identify system architectural vulnerabilities.", "Perform vulnerability assessments using automated scanning tools (Nessus, OpenVAS, OWASP ZAP).", "Manage incident response procedures: identification, containment, eradication, recovery, and lessons learned."],
                "concepts_and_subskills": ["STRIDE Threat Modeling (Spoofing, Tampering, Repudiation, Info Disclosure, DoS, Elevation of Privilege)", "Vulnerability management and CVE / CVSS scoring", "NIST SP 800-61 Computer Security Incident Handling Guide", "Security Information and Event Management (SIEM) basics", "Network segmentation and firewall rules"],
                "practical_exercises": [{"title": "STRIDE Threat Model & OWASP ZAP Scan", "description": "Conduct a STRIDE threat model on an e-commerce payment flow, run an OWASP ZAP vulnerability scan against a staging API, and document mitigations.", "task_type": "threat_modeling"}],
                "expected_performance": "Conducts structured threat models, analyzes vulnerability scans, and formulates incident response steps.",
                "assessment_criteria": ["Exhaustive threat identification across all STRIDE categories", "Accurate prioritization of vulnerabilities based on CVSS scores", "Clear, actionable remediation plans for engineering teams"],
                "evidence_of_proficiency": "STRIDE Threat Modeling Document and Vulnerability Assessment Remediation Report.", "hours": 25.0
            },
            4: {
                "learning_outcomes": ["Architect Zero Trust Architecture (ZTA) principles: verify explicitly, use least privilege, assume breach.", "Implement identity federation, Single Sign-On (SSO - SAML 2.0 / OIDC), and adaptive risk-based authentication.", "Conduct security compliance audits against enterprise frameworks: SOC 2 Type II, ISO 27001, and NIST CSF."],
                "concepts_and_subskills": ["Zero Trust Architecture (NIST SP 800-207)", "Identity Federation (SAML 2.0, OpenID Connect)", "SOC 2 Trust Services Criteria & ISO 27001 ISMS", "Public Key Infrastructure (PKI) and automated certificate rotation (Certbot / Vault)", "Cloud Security Posture Management (CSPM)"],
                "practical_exercises": [{"title": "Zero Trust Architecture & SOC 2 Gap Audit", "description": "Design an enterprise Zero Trust network architecture enforcing mTLS and identity verification, and perform a SOC 2 Type II security gap assessment.", "task_type": "zero_trust_design"}],
                "expected_performance": "Designs Zero Trust enterprise architectures, configures identity federation, and leads compliance audits.",
                "assessment_criteria": ["Zero trust verification enforced at every network layer", "Seamless SAML/OIDC SSO integration", "Actionable SOC 2 remediation plan addressing control deficiencies"],
                "evidence_of_proficiency": "Zero Trust Security Architecture Blueprint and SOC 2 Gap Assessment Document.", "hours": 35.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise cybersecurity strategy, corporate resilience programs, and C-suite / Board risk reporting.", "Establish corporate security governance, third-party vendor risk management, and regulatory oversight.", "Direct corporate crisis response during major nation-state attacks, ransomware incidents, and regulatory disclosure."],
                "concepts_and_subskills": ["Chief Information Security Officer (CISO) Operating Charter", "Enterprise Cyber Risk Quantification (FAIR framework)", "Board-level Cyber Risk Reporting and SEC Cybersecurity Rules compliance", "Ransomware crisis management, legal disclosure, and business continuity"],
                "practical_exercises": [{"title": "Enterprise Cybersecurity Strategy & Board Risk Charter", "description": "Formulate a 3-year enterprise cybersecurity strategy quantifying financial risk via the FAIR framework and defining board reporting KPIs.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Chief Information Security Officer / Principal Security Architect setting corporate cyber strategy, board governance, and crisis response.",
                "assessment_criteria": ["Measurable reduction in enterprise financial cyber risk", "Full regulatory compliance with SEC and global disclosure rules", "C-suite and board endorsement of corporate security charter"],
                "evidence_of_proficiency": "Enterprise Cybersecurity Strategy Blueprint and Board Risk Governance Charter.", "hours": 45.0
            }
        }
    },
    "S056": {
        "id": "S056", "name": "ICD-9-CM Coding", "category": "Industry Knowledge",
        "definition": "Assign diagnosis and procedure codes using the ICD-9-CM code set.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand the structure of legacy ICD-9-CM: 3 to 5-digit numeric codes with decimal notation.", "Navigate Volume 1 (Tabular List) and Volume 2 (Alphabetic Index) of ICD-9-CM.", "Look up basic legacy diagnosis codes in historical medical records."],
                "concepts_and_subskills": ["ICD-9-CM code format (3 digits + 1-2 decimal places)", "Volume 1 Tabular List vs Volume 2 Alphabetic Index", "V-codes (supplementary classification of factors) and E-codes (external causes)", "ICD-9 to ICD-10 transition timeline (Oct 2015 in US)", "Historical medical record review"],
                "practical_exercises": [{"title": "Legacy ICD-9 Record Inspection", "description": "Inspect an archived medical record from 2014, identify assigned ICD-9-CM diagnosis codes, and verify descriptions in the Tabular List.", "task_type": "code_lookup"}],
                "expected_performance": "Looks up and verifies legacy ICD-9-CM codes in historical clinical documents under supervision.",
                "assessment_criteria": ["Accurate code identification in historical records", "Correct navigation of Tabular list", "Understanding of legacy code boundaries"],
                "evidence_of_proficiency": "Completed legacy ICD-9 lookup worksheet with verified descriptions.", "hours": 8.0
            },
            2: {
                "learning_outcomes": ["Assign ICD-9-CM codes accurately based on legacy clinical documentation guidelines.", "Understand Volume 3 ICD-9-CM procedure codes (2 numeric digits followed by decimal and 1-2 digits).", "Apply General Equivalence Mappings (GEMs) to convert forward from ICD-9 to ICD-10-CM."],
                "concepts_and_subskills": ["ICD-9 coding conventions (excludes, includes, code first)", "Volume 3 Inpatient Procedure Codes", "CMS General Equivalence Mappings (GEMs) forward mapping", "Approximate vs Exact mapping flags in GEMs", "One-to-many and many-to-one mapping challenges"],
                "practical_exercises": [{"title": "ICD-9 to ICD-10 GEMs Crosswalk", "description": "Apply CMS GEMs crosswalk files to map 20 historical ICD-9 diagnosis codes to their appropriate ICD-10-CM equivalents, documenting approximate flags.", "task_type": "gems_mapping"}],
                "expected_performance": "Autonomously utilizes CMS GEMs crosswalks to map historical ICD-9 codes to ICD-10 equivalents.",
                "assessment_criteria": ["Accurate translation using official GEMs tables", "Proper interpretation of No Map and Combination flags", "Clinical validity preserved across mapping"],
                "evidence_of_proficiency": "ICD-9 to ICD-10 GEMs Mapping Spreadsheet with clinical rationale notes.", "hours": 15.0
            },
            3: {
                "learning_outcomes": ["Perform backward mapping (ICD-10 to ICD-9) for longitudinal epidemiological research and legacy payer contracts.", "Resolve complex mapping ambiguities where a single ICD-9 code maps to dozens of specific ICD-10 codes.", "Audit historical claims datasets for coding accuracy and compliance with historical billing guidelines."],
                "concepts_and_subskills": ["Backward GEMs mapping methodology", "Handling lateral specificity expansion in ICD-10", "Longitudinal clinical cohort study normalization", "Historical claims data audit and fraud investigation", "Secondary data analysis in epidemiological registries"],
                "practical_exercises": [{"title": "Longitudinal Clinical Research Cohort Harmonization", "description": "Harmonize a 15-year patient registry spanning pre-2015 (ICD-9) and post-2015 (ICD-10) data to ensure consistent disease definition over time.", "task_type": "data_harmonization"}],
                "expected_performance": "Harmonizes historical longitudinal datasets across code set boundaries, resolving mapping ambiguities.",
                "assessment_criteria": ["Consistent longitudinal cohort definitions without artificial trend jumps", "Clinically sound resolution of non-specific legacy codes", "Comprehensive documentation of mapping decisions"],
                "evidence_of_proficiency": "Longitudinal Healthcare Dataset Harmonization Specification and Analysis Report.", "hours": 25.0
            },
            4: {
                "learning_outcomes": ["Design automated ETL conversion algorithms translating multi-decade historical clinical databases from ICD-9 to ICD-10 and SNOMED CT.", "Analyze the financial and clinical impact of historical code set transitions in longitudinal actuarial models.", "Validate data integrity in legal and medical malpractice cases involving historical medical records."],
                "concepts_and_subskills": ["Algorithmic legacy code crosswalks in SQL/Python", "Actuarial risk adjustment model backward compatibility", "Forensic clinical documentation auditing", "Medical-legal record validation and expert witness analysis"],
                "practical_exercises": [{"title": "Automated Historical Claims Conversion Engine", "description": "Build an automated SQL pipeline converting 10 million historical ICD-9 claim records into mapped ICD-10 and SNOMED concept IDs with confidence scoring.", "task_type": "legacy_conversion"}],
                "expected_performance": "Engineers automated multi-million record historical conversion engines and conducts forensic audits.",
                "assessment_criteria": ["Deterministic conversion with automated confidence scoring", "Zero data loss in historical claims archives", "Full auditability for legal and regulatory compliance"],
                "evidence_of_proficiency": "Historical Healthcare Code Conversion Engine Codebase and Forensic Audit Report.", "hours": 35.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise historical health data archiving, legacy code retention governance, and longitudinal data trust.", "Direct corporate healthcare data modernization programs, ensuring multi-decade research continuity.", "Establish institutional policies for legacy code deprecation, regulatory archives, and historical data ethics."],
                "concepts_and_subskills": ["Enterprise Health Data Archiving Architecture", "Longitudinal Clinical Research Continuity Governance", "Regulatory historical record retention rules (CMS / HIPAA 7-year vs lifetime requirements)", "Legacy software and code set retirement policy"],
                "practical_exercises": [{"title": "Enterprise Longitudinal Healthcare Data Governance Strategy", "description": "Architect a centralized health data archive preserving 30 years of clinical records across ICD-9, ICD-10, and modern terminologies for ongoing cancer research.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Chief Health Informatics Historian / Principal Healthcare Data Architect governing enterprise historical archives and longitudinal data continuity.",
                "assessment_criteria": ["Preservation of longitudinal research integrity across disparate code set eras", "Full legal and regulatory compliance for long-term health record retention", "Seamless integration into modern clinical data warehouses"],
                "evidence_of_proficiency": "Enterprise Longitudinal Clinical Data Governance Strategy Document and Archival Charter.", "hours": 45.0
            }
        }
    },
    "S057": {
        "id": "S057", "name": "LIBOR Rate Reporting", "category": "Industry Knowledge",
        "definition": "Prepare pricing and exposure reports referenced to LIBOR benchmark rates.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand the London Interbank Offered Rate (LIBOR) mechanics: currency panels, tenors (Overnight, 1M, 3M, 6M, 12M).", "Inspect loan contracts and derivative term sheets referencing legacy LIBOR benchmarks.", "Understand the cessation and decommissioning timeline of USD/GBP LIBOR."],
                "concepts_and_subskills": ["LIBOR benchmark rate definition and calculation methodology", "Tenors (1M, 3M, 6M, 12M)", "LIBOR scandal and index manipulation history", "Alternative Reference Rates (ARR) introduction: SOFR, SONIA", "LIBOR cessation timelines (Dec 2021 / June 2023)"],
                "practical_exercises": [{"title": "Legacy Contract Benchmark Inspection", "description": "Inspect an archived commercial loan agreement, identify the LIBOR reference rate, tenor, margin spread, and note fallback language.", "task_type": "contract_review"}],
                "expected_performance": "Identifies LIBOR benchmark terms in financial contracts and explains index cessation under supervision.",
                "assessment_criteria": ["Accurate identification of LIBOR tenor and spread", "Understanding of cessation timeline implications", "Clear explanation of ARR replacements"],
                "evidence_of_proficiency": "Completed loan contract benchmark inspection workpaper.", "hours": 8.0
            },
            2: {
                "learning_outcomes": ["Identify and catalog enterprise LIBOR exposure across loans, bonds, and derivatives portfolios.", "Calculate contract interest payments under synthetic LIBOR and replacement Alternative Reference Rates (SOFR).", "Understand fallback provisions and ARRC (Alternative Reference Rates Committee) recommended fallback language."],
                "concepts_and_subskills": ["Enterprise LIBOR exposure inventory and cataloging", "Secured Overnight Financing Rate (SOFR) mechanics (SOFR vs LIBOR differences)", "ARRC fallback language and triggers", "Credit Spread Adjustment (CSA) calculation to account for credit risk differences", "Synthetic LIBOR temporary provisions"],
                "practical_exercises": [{"title": "LIBOR to SOFR Interest Calculation with CSA", "description": "Calculate interest payment differences transitioning a $10M floating rate loan from 3M USD LIBOR to Compounded SOFR + ARRC Credit Spread Adjustment.", "task_type": "sofr_calculation"}],
                "expected_performance": "Autonomously calculates SOFR replacement rates with Credit Spread Adjustments and inventories legacy contracts.",
                "assessment_criteria": ["Accurate compounding of daily SOFR rates", "Correct application of statutory ARRC Credit Spread Adjustments (26.161 bps for 3M)", "Comprehensive contract inventory documentation"],
                "evidence_of_proficiency": "LIBOR Transition Exposure Spreadsheet and interest rate reconciliation workbook.", "hours": 15.0
            },
            3: {
                "learning_outcomes": ["Perform valuation and risk adjustments on derivative portfolios transitioning from LIBOR to SOFR (OIS discounting).", "Implement automated contract remediation workflows using Legal AI tools to identify tough legacy contracts.", "Model the basis risk between LIBOR and alternative benchmarks during transition periods."],
                "concepts_and_subskills": ["OIS (Overnight Index Swap) discounting curve transition", "ISDA IBOR Fallbacks Protocol and fallback rate calculations", "Tough Legacy contracts identification and statutory legislative solutions (LIBOR Act)", "Basis risk modeling and curve construction", "Treasury Asset-Liability Management (ALM) implications"],
                "practical_exercises": [{"title": "Interest Rate Swap Valuation Transition (LIBOR to SOFR)", "description": "Re-value a portfolio of interest rate swaps transitioning from LIBOR discounting to SOFR discounting, quantifying net present value (NPV) impact.", "task_type": "derivatives_valuation"}],
                "expected_performance": "Models derivative valuations under SOFR discounting curves and manages contract remediation.",
                "assessment_criteria": ["Accurate multi-curve discounting calculations", "Precise NPV delta quantification", "Clean compliance with ISDA Fallbacks Protocol"],
                "evidence_of_proficiency": "Derivatives Valuation and Basis Risk Analysis Report with financial models.", "hours": 25.0
            },
            4: {
                "learning_outcomes": ["Lead end-to-end operational and systems modernization transitioning trading, risk, and core banking engines to SOFR / SONIA.", "Manage regulatory reporting for benchmark transition progress to supervisory agencies (Fed, OCC, FCA).", "Formulate client outreach and bilateral contract amendment negotiation programs for corporate borrowers."],
                "concepts_and_subskills": ["Core banking engine benchmark parameter modernization", "Supervisory reporting on benchmark transition progress", "Bilateral contract remediation negotiation strategy", "Conduct risk mitigation during benchmark transition", "Hedge accounting under benchmark replacement (ASC 848)"],
                "practical_exercises": [{"title": "Core Banking Benchmark Transition System Cutover", "description": "Configure core banking interest calculation parameters to deprecate LIBOR and transition 10,000 active credit facilities to Term SOFR.", "task_type": "system_cutover"}],
                "expected_performance": "Directs core banking system parameter modernization and manages bilateral client contract remediation.",
                "assessment_criteria": ["Flawless core system calculation transition with zero billing disputes", "Hedge accounting continuity maintained under ASC 848", "Supervisory regulatory milestone compliance"],
                "evidence_of_proficiency": "Enterprise Benchmark Transition System Verification Pack and Regulatory Audit Report.", "hours": 35.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise balance sheet benchmark risk governance, treasury transformation, and post-LIBOR financial engineering.", "Establish corporate interest rate benchmark governance councils, legal risk mitigation, and executive reporting.", "Direct institutional strategy during future global financial index transitions and regulatory reforms."],
                "concepts_and_subskills": ["Enterprise Treasury & Financial Engineering Strategy", "Global Benchmark Governance Council Charter", "Balance sheet immunization against index basis volatility", "C-suite and Board Financial Risk Oversight"],
                "practical_exercises": [{"title": "Enterprise Post-LIBOR Treasury Governance Blueprint", "description": "Architect the post-LIBOR treasury risk governance framework for an international financial institution, establishing multi-index policies and ALM controls.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Chief Investment Officer / Principal Treasury Risk Architect setting institutional benchmark governance and balance sheet risk strategy.",
                "assessment_criteria": ["Complete institutional retirement of legacy benchmark operational risks", "Robust multi-index treasury risk framework", "Executive board endorsement and regulatory supervisory sign-off"],
                "evidence_of_proficiency": "Enterprise Benchmark Risk Governance Strategy Blueprint and Post-LIBOR Treasury Policy.", "hours": 45.0
            }
        }
    },
    "S063": {
        "id": "S063", "name": "ISO 20022 Payment Data", "category": "Industry Knowledge",
        "definition": "Interpret and map structured payment messages under the ISO 20022 standard.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand the ISO 20022 messaging framework: XML-based business messages across payments (pacs, camt, pain).", "Differentiate core payment message types: Customer Credit Transfer (pacs.008), Financial Institution Transfer (pacs.009), Bank-to-Customer Statement (camt.053).", "Inspect structured XML payment messages and identify key blocks (GrpHdr, CdtTrfTxInf, Dbtr, Cdtr)."],
                "concepts_and_subskills": ["ISO 20022 standard overview and XML schema", "Business message families (pacs, camt, pain, admi)", "Core messages: pacs.008 (Customer Credit Transfer), pacs.009, camt.053", "Message anatomy: Group Header vs Transaction Information", "SWIFT CBPR+ (Cross-Border Payments and Reporting Plus) timeline"],
                "practical_exercises": [{"title": "ISO 20022 pacs.008 XML Message Inspection", "description": "Inspect a pacs.008 customer payment XML message, extract Debtor (Dbtr), Creditor (Cdtr), Interbank Settlement Amount, and Remittance Info.", "task_type": "iso20022_inspection"}],
                "expected_performance": "Inspects structured ISO 20022 XML messages and identifies key party and payment elements under supervision.",
                "assessment_criteria": ["Accurate extraction of payment parties and amounts", "Understanding of XML hierarchical message blocks", "Proper distinction between pacs and camt messages"],
                "evidence_of_proficiency": "Annotated ISO 20022 payment message inspection workpaper.", "hours": 12.0
            },
            2: {
                "learning_outcomes": ["Map legacy SWIFT MT payment formats to ISO 20022 MX equivalents (e.g. MT 103 -> pacs.008, MT 940 -> camt.053).", "Handle structured remittance data and extended character sets (UTF-8).", "Validate ISO 20022 XML instances against official schemas (XSD) and Market Practice guidelines."],
                "concepts_and_subskills": ["SWIFT MT to MX mapping specifications (MT 103 to pacs.008)", "Structured creditor reference (SCOR) and unstructured remittance data", "XML Schema Validation (XSD) using xmllint", "CBPR+ Usage Guidelines validation", "Postal address truncation vs structured address fields (StrtNm, BldgNb, PstCd, TwnNm)"],
                "practical_exercises": [{"title": "SWIFT MT 103 to pacs.008 Mapping & XSD Validation", "description": "Write a transformation mapping a legacy MT 103 text message into a compliant pacs.008 XML document and validate against official CBPR+ XSD schemas.", "task_type": "mt_to_mx_mapping"}],
                "expected_performance": "Autonomously maps legacy MT messages to ISO 20022 XML and validates against XSD schemas.",
                "assessment_criteria": ["Full schema validity without XSD compilation errors", "Correct mapping of truncated MT fields into structured XML tags", "Proper handling of BIC and IBAN routing identifiers"],
                "evidence_of_proficiency": "MT-to-MX mapping specification and valid pacs.008 XML file.", "hours": 20.0
            },
            3: {
                "learning_outcomes": ["Implement payment enrichment and exception handling for Payment Return (pacs.004) and Status Report (pacs.002).", "Integrate ISO 20022 messaging pipelines with core payment engines (FedNow, RTP, SEPA, CHIPS, CHAPS).", "Handle truncated data truncation rules and anti-money laundering (AML) screening implications of rich data."],
                "concepts_and_subskills": ["Payment Status Reports (pacs.002) and Return messages (pacs.004)", "Real-Time Gross Settlement (RTGS) integration (FedNow, RTP, Target2)", "Sanctions screening on rich ISO 20022 data fields", "Payment tracking and Unique End-to-End Transaction Reference (UETR)", "Payment exception and investigation workflows (camt.056 / camt.029)"],
                "practical_exercises": [{"title": "Real-Time Payment Pipeline with pacs.002 Status Handling", "description": "Build an asynchronous payment processing pipeline that receives a pacs.008 transfer, validates account status, and emits a pacs.002 accept/reject response.", "task_type": "payment_pipeline"}],
                "expected_performance": "Develops end-to-end payment processing pipelines handling returns, status reports, and UETR tracking.",
                "assessment_criteria": ["Instantaneous generation of compliant pacs.002 responses", "Unbroken UETR tracking throughout payment lifecycle", "Enhanced sanctions screening on structured address components"],
                "evidence_of_proficiency": "Payment processing engine codebase and test suite handling pacs.008, pacs.002, and pacs.004 messages.", "hours": 30.0
            },
            4: {
                "learning_outcomes": ["Architect high-throughput payment translation gateways translating millions of legacy MT messages in flight (coexistence period).", "Optimize XML parsing and serialization latency using streaming XML parsers (StAX / Woodstox).", "Design automated reconciliation engines matching statements (camt.053) against ledger entries."],
                "concepts_and_subskills": ["Coexistence architecture (dual MT/MX translation gateways)", "High-performance XML streaming serialization", "Automated reconciliation engines (camt.053 statement matching)", "B2B corporate-to-bank payment integration (pain.001 / pain.002)", "Clearinghouse settlement latency optimization"],
                "practical_exercises": [{"title": "High-Throughput Streaming ISO 20022 Translation Gateway", "description": "Construct a high-throughput Java/Python gateway translating 1,000 payment messages/sec between MT and MX formats with sub-10ms latency.", "task_type": "translation_gateway"}],
                "expected_performance": "Architects high-speed translation gateways, optimizes XML serialization, and automates statement reconciliation.",
                "assessment_criteria": ["Sub-10ms translation latency under peak load", "Zero data loss or character set corruption during bidirectional translation", "Automated camt.053 statement reconciliation matching >99% of entries"],
                "evidence_of_proficiency": "Payment Translation Gateway repository and performance benchmark load test report.", "hours": 40.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise payment modernization platforms across global transaction banking, RTGS, and instant payments.", "Lead global standards harmonization initiatives with SWIFT, national clearing houses, and central banks.", "Govern corporate cash management modernization, open banking payments, and programmable payment infrastructure."],
                "concepts_and_subskills": ["Enterprise Payment Platform Modernization Strategy", "Global Clearing House & Central Bank Harmonization", "Programmable Payments & Open Banking API Integration", "Enterprise Payment Risk, Liquidity Optimization, and Board Governance"],
                "practical_exercises": [{"title": "Enterprise Global Payment Platform Modernization Blueprint", "description": "Architect a centralized multi-currency payment platform for a global bank unifying FedNow, SEPA, and SWIFT CBPR+ under native ISO 20022 standards.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Chief Payments Architect / Global Head of Transaction Banking Technology directing enterprise payment platforms and ISO 20022 transformation.",
                "assessment_criteria": ["Seamless global payment processing across 20+ clearing networks", "Complete elimination of legacy MT dependency", "Executive board endorsement and regulatory compliance clearance"],
                "evidence_of_proficiency": "Enterprise Global Payments Architecture Strategy Blueprint and ISO 20022 Governance Charter.", "hours": 50.0
            }
        }
    },
    "S064": {
        "id": "S064", "name": "AI Model Risk Management", "category": "Industry Knowledge",
        "definition": "Document, validate and monitor AI and analytical models under model-risk guidance.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand Model Risk Management (MRM) fundamentals: model definition, model inventory, and model risk lifecycle.", "Differentiate between model risk, data risk, and operational software risk.", "Inspect Model Development Documentation (MDD) and model validation reports."],
                "concepts_and_subskills": ["Model definition under regulatory guidance (Inputs, Processing, Outputs)", "Model Risk Lifecycle (Development, Validation, Governance, Monitoring)", "SR 11-7 / OCC 2011-12 regulatory guidance basics", "Enterprise Model Inventory components", "Model limitation and assumption identification"],
                "practical_exercises": [{"title": "Model Inventory Entry & Assumption Review", "description": "Review a machine learning credit scoring model, draft an entry for the enterprise model inventory, and catalog 3 critical assumptions and limitations.", "task_type": "model_inventory"}],
                "expected_performance": "Catalogs models into enterprise inventories and documents core assumptions and limitations under supervision.",
                "assessment_criteria": ["Clear explanation of model conceptual design", "Accurate identification of boundary conditions and limitations", "Complete model inventory metadata entry"],
                "evidence_of_proficiency": "Completed Model Inventory Registry Entry and Assumption Assessment Workpaper.", "hours": 12.0
            },
            2: {
                "learning_outcomes": ["Author comprehensive Model Development Documentation (MDD) detailing data preprocessing, variable selection, and methodology.", "Conduct initial conceptual soundness reviews evaluating whether chosen algorithms are appropriate for business objectives.", "Implement benchmark comparison models to evaluate incremental predictive performance."],
                "concepts_and_subskills": ["Model Development Documentation (MDD) standards", "Conceptual soundness assessment", "Variable selection justification and collinearity review", "Benchmark / challenger models", "Overfitting prevention and cross-validation rigor"],
                "practical_exercises": [{"title": "Model Development Document & Challenger Comparison", "description": "Author an MDD for a customer churn model, justifying XGBoost algorithm choice against a benchmark logistic regression challenger.", "task_type": "mdd_authoring"}],
                "expected_performance": "Autonomously authors complete Model Development Documentation and evaluates conceptual soundness.",
                "assessment_criteria": ["Thorough explanation of mathematical methodology", "Clear empirical justification of model superiority over simpler benchmarks", "Transparent documentation of data lineage and exclusions"],
                "evidence_of_proficiency": "Comprehensive Model Development Documentation (MDD) package.", "hours": 20.0
            },
            3: {
                "learning_outcomes": ["Conduct independent model validation: test conceptual soundness, verify mathematical implementation, and execute sensitivity stress tests.", "Evaluate model explainability using SHAP (Shapley Additive exPlanations) and LIME to interpret black-box predictions.", "Establish ongoing performance monitoring metrics: Population Stability Index (PSI) and Characteristic Analysis."],
                "concepts_and_subskills": ["Independent Model Validation (Three Lines of Defense)", "Model explainability (SHAP values, LIME feature importance)", "Population Stability Index (PSI - thresholds <0.1 stable, >0.2 significant shift)", "Sensitivity stress testing and adverse economic scenarios", "Outcome analysis and backtesting against realized defaults"],
                "practical_exercises": [{"title": "Independent Model Validation & SHAP Explainability Audit", "description": "Conduct an independent validation of a credit risk model, compute SHAP feature attributions, and implement automated monthly PSI drift monitoring.", "task_type": "independent_validation"}],
                "expected_performance": "Conducts independent model validations, produces SHAP explainability analyses, and tracks PSI drift.",
                "assessment_criteria": ["Unbiased independent critique of developmental choices", "Accurate calculation of SHAP values explaining adverse predictions", "Statistically rigorous PSI tracking alerting on distribution shift"],
                "evidence_of_proficiency": "Independent Model Validation Report and Automated Drift Monitoring Dashboard.", "hours": 30.0
            },
            4: {
                "learning_outcomes": ["Validate Large Language Models (LLMs) and Generative AI applications: hallucination risk, prompt injection, and stochastic variability.", "Evaluate algorithmic bias, disparate impact, and fairness metrics (Equal Opportunity, Disparate Impact Ratio) across demographic protected classes.", "Formulate Model Risk Tiering methodologies (High, Medium, Low risk tiers based on business materiality)."],
                "concepts_and_subskills": ["GenAI / LLM Model Risk Validation (RAG evaluation, prompt injection testing)", "Algorithmic Fairness and Disparate Impact Ratio (4/5ths rule)", "Model Risk Tiering framework", "Model override tracking and performance degradation controls", "Automated continuous validation pipelines"],
                "practical_exercises": [{"title": "LLM Model Risk Validation & Algorithmic Bias Audit", "description": "Validate a Generative AI customer support agent for hallucination rates and prompt injection vulnerabilities, alongside a Fairlearn bias audit of loan outcomes.", "task_type": "genai_mrm_validation"}],
                "expected_performance": "Validates Generative AI models, audits algorithmic fairness across protected classes, and establishes risk tiering.",
                "assessment_criteria": ["Demonstrated protection against prompt injection exploits", "Disparate impact ratio >= 0.80 across demographic groups", "Defensible model risk tiering categorization"],
                "evidence_of_proficiency": "Generative AI Validation Report and Algorithmic Fairness Audit Documentation.", "hours": 40.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise Model Risk Management frameworks, corporate AI governance policy, and regulatory board oversight.", "Lead regulatory examinations and defense before financial and technology regulators (Federal Reserve, OCC, ECB, EU AI Act).", "Establish institutional AI ethics charters, model risk appetite statements, and enterprise AI transformation governance."],
                "concepts_and_subskills": ["Enterprise Model Risk Management (MRM) Strategy", "Regulatory Compliance (SR 11-7, EU AI Act, NIST AI RMF)", "Model Risk Appetite Statement (RAS) & Board Reporting", "AI Ethics Council charter and executive accountability"],
                "practical_exercises": [{"title": "Enterprise Model Risk Governance & EU AI Act Blueprint", "description": "Architect an enterprise MRM governance framework for a multinational institution aligning with SR 11-7 and EU AI Act high-risk AI system mandates.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Head of Model Risk Management / Chief AI Risk Officer setting institutional model governance, ethics, and regulatory strategy.",
                "assessment_criteria": ["Complete regulatory examination clearance with zero model risk supervisory findings", "Enterprise-wide adoption of model risk policies across all quantitative squads", "C-suite and board endorsement of corporate AI governance charter"],
                "evidence_of_proficiency": "Enterprise Model Risk Governance Policy Framework and Board AI Risk Charter.", "hours": 50.0
            }
        }
    },
    "S065": {
        "id": "S065", "name": "AI-Assisted Clinical Documentation Review", "category": "Industry Knowledge",
        "definition": "Review and validate documentation or coding suggestions produced by AI tools.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand the role of ambient voice scribes and clinical NLP in generating automated progress notes.", "Review AI-generated clinical documentation drafts against clinician audio recordings and visit notes.", "Identify obvious AI omissions, hallucinations, and medical terminology transcription errors."],
                "concepts_and_subskills": ["Ambient clinical intelligence concepts", "Clinical NLP extraction from doctor-patient dialogue", "Clinician-in-the-loop validation responsibility", "Common AI transcription failure modes in medical terminology", "Basic EHR documentation structure (SOAP note: Subjective, Objective, Assessment, Plan)"],
                "practical_exercises": [{"title": "AI Clinical SOAP Note Verification", "description": "Review an AI-generated SOAP note draft against a recorded patient encounter transcript, highlighting 2 missed medications and correcting a misheard clinical term.", "task_type": "clinical_review"}],
                "expected_performance": "Reviews AI-drafted clinical progress notes, correcting terminology and transcription errors under supervision.",
                "assessment_criteria": ["100% detection of erroneous clinical statements or omissions", "Accurate SOAP note formatting", "Timely review turnaround"],
                "evidence_of_proficiency": "Corrected and verified clinical progress note with tracked AI changes.", "hours": 12.0
            },
            2: {
                "learning_outcomes": ["Validate AI-suggested diagnostic (ICD-10-CM) and procedure (CPT) billing codes against clinical documentation.", "Ensure clinical specificity is preserved (e.g. chronic vs acute conditions, laterality, disease staging).", "Formulate compliant Clinical Documentation Improvement (CDI) physician clarification queries."],
                "concepts_and_subskills": ["Computer-Assisted Coding (CAC) and AI coding engines", "Clinical Documentation Improvement (CDI) guidelines", "Validating laterality, acuity, and manifestation codes", "Physician query guidelines (non-leading clarification requests)", "EHR integration of AI draft notes"],
                "practical_exercises": [{"title": "AI Code Suggestion Audit & Physician Query", "description": "Audit 5 AI-suggested ICD-10 diagnosis codes, identify an unsupported high-severity diagnosis, and draft a non-leading CDI physician query.", "task_type": "cdi_audit"}],
                "expected_performance": "Autonomously audits AI-suggested billing codes and drafts compliant physician queries.",
                "assessment_criteria": ["Elimination of upcoding or unverified AI code suggestions", "Preservation of exact clinical specificity and laterality", "Strict compliance with non-leading physician query standards"],
                "evidence_of_proficiency": "Audited clinical documentation case file and validated physician query form.", "hours": 20.0
            },
            3: {
                "learning_outcomes": ["Design automated validation pipelines evaluating clinical NLP accuracy: Precision, Recall, and F1-score across clinical entities.", "Measure clinician review time, cognitive burden, and note editing delta (Levenshtein distance / note churn).", "Analyze patient safety risk in automated documentation (e.g. hallucinated negative findings on allergy lists)."],
                "concepts_and_subskills": ["Clinical Named Entity Recognition (NER) evaluation metrics", "Clinician documentation time & note edit distance analysis", "Clinical safety risk assessment in AI scribing", "Risk Adjustment Factor (RAF) score validation", "Regulatory compliance in automated charting (CMS billing guidelines)"],
                "practical_exercises": [{"title": "Clinical NLP Entity Benchmark & Note Churn Analysis", "description": "Evaluate an ambient clinical NLP model on 50 consultation transcripts, calculating entity F1-scores and analyzing clinician edit distance to measure efficiency.", "task_type": "nlp_evaluation"}],
                "expected_performance": "Evaluates clinical NLP entity extraction accuracy, quantifies note churn, and assesses patient safety risks.",
                "assessment_criteria": ["Rigorous entity-level evaluation against clinical gold standards", "Accurate measurement of clinician documentation time savings", "Proactive mitigation of clinical safety risks"],
                "evidence_of_proficiency": "Clinical NLP Evaluation Benchmark Report and Note Churn Analysis.", "hours": 30.0
            },
            4: {
                "learning_outcomes": ["Implement human-in-the-loop (HITL) exception routing triage algorithms dynamically directing high-risk AI notes to senior reviewers.", "Conduct Failure Modes and Effects Analysis (FMEA) on ambient voice scribe workflows.", "Fine-tune and calibrate clinical prompt architectures and domain-specific LLM adapters for medical specialties."],
                "concepts_and_subskills": ["Human-in-the-Loop (HITL) exception routing algorithms", "Clinical FMEA for ambient documentation tools", "Prompt engineering for medical specialty workflows (Cardiology, Oncology, Pediatrics)", "CMS medical necessity and signature compliance audit trails", "Medicolegal liability in AI-assisted documentation"],
                "practical_exercises": [{"title": "HITL Exception Router & Specialty Prompt Calibration", "description": "Build an exception routing algorithm that flags AI notes containing contradictory diagnostic findings for mandatory peer review, and calibrate oncology prompt templates.", "task_type": "hitl_routing"}],
                "expected_performance": "Engineers HITL exception routing algorithms, executes clinical FMEAs, and calibrates specialty prompts.",
                "assessment_criteria": ["Flawless routing of high-risk cases to human review", "Complete mitigation of patient safety failure modes in FMEA", "Clinician acceptance rate >90% on calibrated specialty prompts"],
                "evidence_of_proficiency": "HITL Routing Pipeline Codebase and Clinical AI Documentation FMEA Document.", "hours": 40.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise-wide Ambient Clinical Intelligence strategies, clinical documentation governance, and health system AI integration.", "Establish medical executive committee oversight, medicolegal liability policies, and clinician well-being initiatives.", "Lead strategic health system deployment scaling ambient clinical AI across thousands of practicing physicians."],
                "concepts_and_subskills": ["Enterprise Ambient AI Clinical Strategy", "Health System AI Governance & Medicolegal Policy", "Physician Well-Being & Burnout Remediation Strategy", "Enterprise EHR vendor partnership and integration governance"],
                "practical_exercises": [{"title": "Enterprise Ambient Clinical AI Strategy Blueprint", "description": "Architect an enterprise-wide ambient AI clinical documentation strategy for a 2,000-physician health system, cutting documentation burnout by 50% while ensuring 100% compliance.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Chief Medical Information Officer / Principal Clinical AI Architect setting health system ambient AI strategy, governance, and clinical safety.",
                "assessment_criteria": ["Enterprise-wide clinical adoption with >85% daily physician utilization", "Measurable reduction in physician documentation burnout and pajama time", "Complete medicolegal, billing compliance, and medical staff executive clearance"],
                "evidence_of_proficiency": "Enterprise Ambient Clinical Intelligence Strategy Blueprint and Clinical AI Governance Charter.", "hours": 50.0
            }
        }
    }
}

