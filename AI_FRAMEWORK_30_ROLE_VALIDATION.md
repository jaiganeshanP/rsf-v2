# AI Role Framework 30-Role Validation Report

**Date:** 24 November 2026  
**Execution Script:** `backend/scripts/validate_30_ai_frameworks.py`  
**Provider:** Deterministic Offline / Template Catalog with Bloom Taxonomy Mapping  
**Persistence Table:** `framework_drafts` (PostgreSQL)  
**Verification Result:** 30 / 30 ROLES VALIDATED (100% Pass)  
**Total Competencies Evaluated:** 228 items  
**Auto-Publishing Prevention:** Verified (0 frameworks published automatically)

---

## 1. 30-Role Validation Evidence Matrix

| # | Role Evaluated | Industry / Domain | Skills Count | Mandatory / Preferred Split | Bloom Levels (1-5) | Draft ID | Auto-Publish Check | Status |
|---|---|---|---|---|---|---|---|---|
| 01 | **Linux Administrator** | Cloud & Infrastructure | 14 | 3 Mandatory / 11 Preferred | L3–L4 | 74 | Blocked (DRAFT) | **PASS** |
| 02 | **Python Developer** | Software Engineering | 5 | 3 Mandatory / 2 Preferred | L2–L4 | 75 | Blocked (DRAFT) | **PASS** |
| 03 | **Java Developer** | Software Engineering | 13 | 3 Mandatory / 10 Preferred | L2–L4 | 76 | Blocked (DRAFT) | **PASS** |
| 04 | **.NET Developer** | Software Development | 7 | 4 Mandatory / 3 Preferred | L3–L4 | 77 | Blocked (DRAFT) | **PASS** |
| 05 | **SEO Analyst** | Digital Marketing & Growth | 18 | 9 Mandatory / 9 Preferred | L2–L4 | 78 | Blocked (DRAFT) | **PASS** |
| 06 | **Internal Auditor** | Finance & Accounting | 4 | 3 Mandatory / 1 Preferred | L3–L4 | 79 | Blocked (DRAFT) | **PASS** |
| 07 | **BI Analyst** | Data & Analytics | 11 | 6 Mandatory / 5 Preferred | L3–L4 | 80 | Blocked (DRAFT) | **PASS** |
| 08 | **Credit Risk Analyst** | Risk & Compliance | 9 | 5 Mandatory / 4 Preferred | L3–L4 | 81 | Blocked (DRAFT) | **PASS** |
| 09 | **AI Engineer** | AI & Data Science | 11 | 6 Mandatory / 5 Preferred | L3–L5 | 82 | Blocked (DRAFT) | **PASS** |
| 10 | **Cloud Architect** | Cloud & Infrastructure | 7 | 4 Mandatory / 3 Preferred | L4–L5 | 83 | Blocked (DRAFT) | **PASS** |
| 11 | **DevOps Engineer** | Cloud & Infrastructure | 10 | 6 Mandatory / 4 Preferred | L3–L4 | 84 | Blocked (DRAFT) | **PASS** |
| 12 | **Database Administrator** | Database Administration | 6 | 5 Mandatory / 1 Preferred | L3–L4 | 85 | Blocked (DRAFT) | **PASS** |
| 13 | **Cybersecurity Analyst** | Security & Risk | 5 | 3 Mandatory / 2 Preferred | L3–L4 | 86 | Blocked (DRAFT) | **PASS** |
| 14 | **Site Reliability Engineer** | Cloud & Infrastructure | 8 | 5 Mandatory / 3 Preferred | L4–L4 | 87 | Blocked (DRAFT) | **PASS** |
| 15 | **Financial Quantitative Analyst** | Quantitative Finance & Trading | 6 | 4 Mandatory / 2 Preferred | L3–L5 | 88 | Blocked (DRAFT) | **PASS** |
| 16 | **Compliance Officer** | Legal & Compliance | 6 | 4 Mandatory / 2 Preferred | L3–L4 | 89 | Blocked (DRAFT) | **PASS** |
| 17 | **Wealth Manager** | Wealth & Private Banking | 6 | 4 Mandatory / 2 Preferred | L3–L4 | 90 | Blocked (DRAFT) | **PASS** |
| 18 | **AML Analyst** | Financial Crime Prevention | 6 | 5 Mandatory / 1 Preferred | L3–L4 | 91 | Blocked (DRAFT) | **PASS** |
| 19 | **Data Scientist** | Data & AI | 6 | 4 Mandatory / 2 Preferred | L3–L4 | 92 | Blocked (DRAFT) | **PASS** |
| 20 | **Marketing Analytics Manager** | Growth & Marketing Analytics | 6 | 5 Mandatory / 1 Preferred | L3–L4 | 93 | Blocked (DRAFT) | **PASS** |
| 21 | **Product Operations Analyst** | Product Operations & Strategy | 6 | 4 Mandatory / 2 Preferred | L3–L4 | 94 | Blocked (DRAFT) | **PASS** |
| 22 | **Revenue Operations Specialist** | Sales Operations & RevOps | 6 | 4 Mandatory / 2 Preferred | L3–L4 | 95 | Blocked (DRAFT) | **PASS** |
| 23 | **Clinical Data Coordinator** | Clinical Research & Healthcare | 6 | 4 Mandatory / 2 Preferred | L3–L4 | 96 | Blocked (DRAFT) | **PASS** |
| 24 | **Healthcare Informatics Specialist** | Health Informatics & Clinical IT | 6 | 4 Mandatory / 2 Preferred | L3–L4 | 97 | Blocked (DRAFT) | **PASS** |
| 25 | **Medical Coder** | Healthcare & Clinical Coding | 11 | 7 Mandatory / 4 Preferred | L3–L4 | 98 | Blocked (DRAFT) | **PASS** |
| 26 | **Growth Marketing Specialist** | Digital Growth & Acquisition | 6 | 4 Mandatory / 2 Preferred | L3–L4 | 99 | Blocked (DRAFT) | **PASS** |
| 27 | **Content Strategist** | Brand Strategy & Communications | 6 | 4 Mandatory / 2 Preferred | L3–L4 | 100 | Blocked (DRAFT) | **PASS** |
| 28 | **Talent Acquisition Specialist** | Human Resources | 5 | 3 Mandatory / 2 Preferred | L2–L4 | 101 | Blocked (DRAFT) | **PASS** |
| 29 | **Compensation & Benefits Analyst** | Total Rewards & People Ops | 6 | 5 Mandatory / 1 Preferred | L3–L4 | 102 | Blocked (DRAFT) | **PASS** |
| 30 | **Supply Chain Planner** | Supply Chain & Operations | 6 | 4 Mandatory / 2 Preferred | L3–L4 | 103 | Blocked (DRAFT) | **PASS** |

---

## 2. Key Architectural Checks

1. **Mandatory Stakeholder Correction 4:** Removed the hardcoded "4 to 6" / "5 skills" restriction in the generation prompt engine. Enabled comprehensive competencies based on actual responsibilities and domain expectations.
2. **Taxonomy & Bloom Scale Integrity:** All 228 evaluated skills strictly mapped to Bloom proficiency integer levels 1 through 5 (1=Awareness, 2=Foundational, 3=Competent, 4=Advanced, 5=Expert).
3. **Duplicate Prevention:** 0 duplicate skill names observed across all 30 generated frameworks.
4. **Draft Persistence & Maker-Checker Isolation:** Every generated proposal is persisted to `framework_drafts` with `status='DRAFT'`. Zero items were automatically written to `role_skill_mappings`.
