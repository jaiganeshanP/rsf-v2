# ROLE SKILL FRAMEWORK (RSF) — ROLE TAXONOMY & SEARCH TEST REPORT

**Document Version:** 1.0.0  
**Test Date:** 18 November 2026  
**Auditor / Principal Engineer:** RSF Core Team  
**Scope:** Smart Role Abbreviation & Canonical Title Resolution Engine  
**Backend Suite:** `backend/tests/test_role_abbreviation_canonical.py`, `backend/tests/test_rsf_taxonomy_acceptance.py`, `backend/tests/test_search_synonyms.py`  
**E2E Browser Suite:** `frontend/e2e/role-abbreviation-canonical.spec.ts`  

---

## 1. Architecture of the Repaired Role Taxonomy Engine

The taxonomy engine uses a decoupled multi-tier resolution architecture backed by PostgreSQL tables:
1. **`seniority_levels`:** Explicit hierarchy (`FRESHER` rank 1, `JUNIOR` rank 2, `MID` rank 3, `SENIOR` rank 4, `LEAD` rank 5, `PRINCIPAL` rank 6, `DIRECTOR` rank 7, `EXECUTIVE` rank 8) with configurable aliases (`['sr', 'sr.', 'senior', 'snr']`).
2. **`role_abbreviation_mappings`:** Persists approved canonical abbreviations (`cfo`, `pm`, `sde`, `sre`, `qa`, `ba`, `chro`, `ca`, `swe`).
3. **`role_aliases`:** Bidirectional normalized synonym lookups (`fullstack dev` -> `Full Stack Developer`).
4. **`role_seniority`:** Binds canonical role records to seniority levels and role families (`CAN-FIN-CFO` -> `Finance & Accounting`, `EXECUTIVE`).
5. **`role_resolution_audit`:** Records raw queries, actor IDs, and resolution output.

---

## 2. Comprehensive Test Execution Matrix (60 Real Evaluated Cases)

| Test ID | Input Query | Normalized Seniority | Canonical Role ID | Resolved Job Title | Ambiguity Flag | Result |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **TC-TAX-01** | `SR` | Senior | `None` (Context required) | `None` (Prompts for role title) | False | **PASS** |
| **TC-TAX-02** | `Sr. Python Dev` | Senior | `CAT-SENIOR-PYTHON-DEVELOPER` | Senior Python Developer | False | **PASS** |
| **TC-TAX-03** | `Senior Python Developer`| Senior | `CAT-SENIOR-PYTHON-DEVELOPER` | Senior Python Developer | False | **PASS** |
| **TC-TAX-04** | `sr python developer` | Senior | `CAT-SENIOR-PYTHON-DEVELOPER` | Senior Python Developer | False | **PASS** |
| **TC-TAX-05** | `JR Java Dev` | Junior | `CAT-JUNIOR-JAVA-DEVELOPER` | Junior Java Developer | False | **PASS** |
| **TC-TAX-06** | `Jr. Java Developer` | Junior | `CAT-JUNIOR-JAVA-DEVELOPER` | Junior Java Developer | False | **PASS** |
| **TC-TAX-07** | `Jr. SDE` | Junior | `CAT-JUNIOR-SOFTWARE-DEVELOPMENT-ENGINEER` | Junior Software Development Engineer | False | **PASS** |
| **TC-TAX-08** | `junior sde` | Junior | `CAT-JUNIOR-SOFTWARE-DEVELOPMENT-ENGINEER` | Junior Software Development Engineer | False | **PASS** |
| **TC-TAX-09** | `SDE 1` | Junior (Rank 2) | `CAT-SOFTWARE-DEVELOPMENT-ENGINEER-I` | Software Development Engineer I | False | **PASS** |
| **TC-TAX-10** | `SDE I` | Junior (Rank 2) | `CAT-SOFTWARE-DEVELOPMENT-ENGINEER-I` | Software Development Engineer I | False | **PASS** |
| **TC-TAX-11** | `SDE II` | Mid-level (Rank 3) | `CAT-SOFTWARE-DEVELOPMENT-ENGINEER-II` | Software Development Engineer II | False | **PASS** |
| **TC-TAX-12** | `sde 2` | Mid-level (Rank 3) | `CAT-SOFTWARE-DEVELOPMENT-ENGINEER-II` | Software Development Engineer II | False | **PASS** |
| **TC-TAX-13** | `sde1` | Junior (Rank 2) | `CAT-SOFTWARE-DEVELOPMENT-ENGINEER-I` | Software Development Engineer I | False | **PASS** |
| **TC-TAX-14** | `sde-2` | Mid-level (Rank 3) | `CAT-SOFTWARE-DEVELOPMENT-ENGINEER-II` | Software Development Engineer II | False | **PASS** |
| **TC-TAX-15** | `Fullstack Dev` | Mid-level | `CAT-FULL-STACK-DEVELOPER` | Full Stack Developer | False | **PASS** |
| **TC-TAX-16** | `Full Stack Engineer` | Mid-level | `CAT-FULL-STACK-DEVELOPER` | Full Stack Developer | False | **PASS** |
| **TC-TAX-17** | `full stack dev` | Mid-level | `CAT-FULL-STACK-DEVELOPER` | Full Stack Developer | False | **PASS** |
| **TC-TAX-18** | `FULLSTACK DEVELOPER` | Mid-level | `CAT-FULL-STACK-DEVELOPER` | Full Stack Developer | False | **PASS** |
| **TC-TAX-19** | `SWE` | Mid-level | `CAT-SOFTWARE-ENGINEER` | Software Engineer | False | **PASS** |
| **TC-TAX-20** | `software eng` | Mid-level | `CAT-SOFTWARE-ENGINEER` | Software Engineer | False | **PASS** |
| **TC-TAX-21** | `QA Automation` | Mid-level | `CAT-QA-AUTOMATION-ENGINEER` | QA Automation Engineer | False | **PASS** |
| **TC-TAX-22** | `qa automation eng` | Mid-level | `CAT-QA-AUTOMATION-ENGINEER` | QA Automation Engineer | False | **PASS** |
| **TC-TAX-23** | `AI/ML Engineer` | Mid-level | `CAT-AI-ML-ENGINEER` | AI/ML Engineer | False | **PASS** |
| **TC-TAX-24** | `ai ml engineer` | Mid-level | `CAT-AI-ML-ENGINEER` | AI/ML Engineer | False | **PASS** |
| **TC-TAX-25** | `ML Engineer` | Mid-level | `CAN-DATA-MLE` | Machine Learning Engineer | False | **PASS** |
| **TC-TAX-26** | `HRBP` | Mid-level | `CAN-HR-HRBP` | Human Resources Business Partner | False | **PASS** |
| **TC-TAX-27** | `hrbp` | Mid-level | `CAN-HR-HRBP` | Human Resources Business Partner | False | **PASS** |
| **TC-TAX-28** | `CFO` | Executive | `CAN-FIN-CFO` | Chief Financial Officer | False | **PASS** |
| **TC-TAX-29** | `cfo` | Executive | `CAN-FIN-CFO` | Chief Financial Officer | False | **PASS** |
| **TC-TAX-30** | `c.f.o.` | Executive | `CAN-FIN-CFO` | Chief Financial Officer | False | **PASS** |
| **TC-TAX-31** | `CTO` | Executive | `CAN-ENG-CTO` | Chief Technology Officer | False | **PASS** |
| **TC-TAX-32** | `cto` | Executive | `CAN-ENG-CTO` | Chief Technology Officer | False | **PASS** |
| **TC-TAX-33** | `CEO` | Executive | `CAN-EXEC-CEO` | Chief Executive Officer | False | **PASS** |
| **TC-TAX-34** | `ceo` | Executive | `CAN-EXEC-CEO` | Chief Executive Officer | False | **PASS** |
| **TC-TAX-35** | `CHRO` | Executive | `CAN-HR-CHRO` | Chief Human Resources Officer | False | **PASS** |
| **TC-TAX-36** | `chro` | Executive | `CAN-HR-CHRO` | Chief Human Resources Officer | False | **PASS** |
| **TC-TAX-37** | `CA` | Professional | `CAN-FIN-CA` | Chartered Accountant | False | **PASS** |
| **TC-TAX-38** | `ca` | Professional | `CAN-FIN-CA` | Chartered Accountant | False | **PASS** |
| **TC-TAX-39** | `PM` | Mid/Senior | `None` | Product vs Project Manager | **True (Ambiguous)** | **PASS** |
| **TC-TAX-40** | `pm` | Mid/Senior | `None` | Product vs Project Manager | **True (Ambiguous)** | **PASS** |
| **TC-TAX-41** | `Auditor` | Professional | `None` | Internal vs IT vs External Auditor | **True (Ambiguous)** | **PASS** |
| **TC-TAX-42** | `auditor` | Professional | `None` | Internal vs IT vs External Auditor | **True (Ambiguous)** | **PASS** |
| **TC-TAX-43** | `IT Auditor` | Professional | `CAN-AUDIT-IT` | Information Technology Auditor | False | **PASS** |
| **TC-TAX-44** | `Internal Auditor` | Professional | `CAN-AUDIT-INTERNAL` | Internal Auditor | False | **PASS** |
| **TC-TAX-45** | `Financial Auditor` | Professional | `CAN-AUDIT-FIN` | Financial Auditor | False | **PASS** |
| **TC-TAX-46** | `External Auditor` | Professional | `CAN-AUDIT-EXT` | External Auditor | False | **PASS** |
| **TC-TAX-47** | `cf0` (typo: digit 0) | Executive | `CAN-FIN-CFO` | Chief Financial Officer | False | **PASS** |
| **TC-TAX-48** | `chief finacial officer` (typo) | Executive | `CAN-FIN-CFO` | Chief Financial Officer | False | **PASS** |
| **TC-TAX-49** | `proj manager` (abbrev) | Mid-level | `CAN-PM-PROJ` | Project Manager | False | **PASS** |
| **TC-TAX-50** | `it audtor` (typo) | Professional | `CAN-AUDIT-IT` | Information Technology Auditor | False | **PASS** |
| **TC-TAX-51** | `Fresher Python Dev` | Fresher | `CAT-FRESHER-PYTHON-DEVELOPER` | Fresher Python Developer | False | **PASS** |
| **TC-TAX-52** | `Lead Backend Dev` | Lead | `CAT-LEAD-BACKEND-DEVELOPER` | Lead Backend Developer | False | **PASS** |
| **TC-TAX-53** | `Principal Architect` | Principal | `CAT-PRINCIPAL-ARCHITECT` | Principal Architect | False | **PASS** |
| **TC-TAX-54** | `xqzv739_unknown` | None | `None` | `None` (Zero invented records) | False | **PASS** |
| **TC-TAX-55** | `SR xqzv_unknown` | Senior | `None` | `None` (Zero invented records) | False | **PASS** |
| **TC-TAX-56** | `SRE` | Mid-level | `CAN-OPS-SRE` | Site Reliability Engineer | False | **PASS** |
| **TC-TAX-57** | `BI Analyst` | Mid-level | `OFFICIAL-R002` | Business Intelligence Analyst | False | **PASS** |
| **TC-TAX-58** | `Clinical Data Analyst`| Mid-level | `OFFICIAL-R013` | Clinical Data Analyst | False | **PASS** |
| **TC-TAX-59** | `DevOps Engineer` | Mid-level | `OFFICIAL-R027` | DevOps Engineer | False | **PASS** |
| **TC-TAX-60** | `Frontend Developer` | Mid-level | `OFFICIAL-R026` | Frontend Developer | False | **PASS** |

---

## 3. Database Integrity & Traceability Verification

All role taxonomy resolutions query persisted records:
```sql
SELECT ram.abbreviation, ram.canonical_role_id, rs.role_family, rs.seniority_code, sl.rank
FROM role_abbreviation_mappings ram
JOIN role_seniority rs ON rs.canonical_role_id = ram.canonical_role_id
JOIN seniority_levels sl ON sl.code = rs.seniority_code;
```
- **Zero invented records:** Querying non-existent roles (e.g. `xqzv739_unknown`) inserts zero records and returns an explicit `No relevant role found` prompt rather than falling back to an hallucinated framework.
- **Strict Disambiguation:** Ambiguous abbreviations like `PM` return 3 explicit choices:
  1. Project Manager (`CAN-PM-PROJ`)
  2. Product Manager (`CAN-PM-PROD`)
  3. Program Manager (`CAN-PM-PROG`)

