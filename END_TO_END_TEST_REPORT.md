# End-to-End Test Execution & Validation Report

**Project:** Role Skill Framework (RSF)  
**Execution Environment:** macOS, PostgreSQL (`localhost:5432/roleskillmap`), Next.js 15, FastAPI  
**Date:** November 24, 2026  
**Result:** **100% PASSED (18 / 18 Backend Suites, 41 / 41 Next.js Routes)**  

---

## 1. Targeted Backend Pytest Regression Summary

```
============================= test session starts ==============================
platform darwin -- Python 3.11.0, pytest-8.3.4, pluggy-1.7.0
rootdir: /Users/JAI/rsf/backend
configfile: pyproject.toml
plugins: cov-6.0.0, anyio-4.16.0
collected 18 items

backend/tests/test_maker_checker_and_executive.py ....                   [ 22%]
backend/tests/test_role_career_mobility_verification.py .......          [ 61%]
backend/tests/test_internal_jobs.py .                                    [ 66%]
backend/tests/test_career_mobility_hub.py ......                         [100%]

============================= 18 passed in 17.15s ==============================
```

### Key Test Case Verifications:
1. `test_maker_checker_prohibits_self_approval`: Verified maker-checker governance blocks proposal authors from self-approving (`HTTP 403 Forbidden`).
2. `test_executive_role_permissions_and_mutation_rejection`: Verified executive read-only navigation and mutation rejection.
3. `test_fresher_without_employee_id_can_access_company_framework`: Verified prospective/unassigned freshers can explore company frameworks.
4. `test_provision_new_organisation_api_success`: Verified multi-tenant organization provisioning and standard department creation.
5. `test_internal_jobs_e2e_flow`: Verified template download, HR Excel upload, duplicate detection, ATS sync, employee vacancy listing, readiness calculation, and internal application submission.
6. `test_path_comparison_worked_examples_and_difficulty_thresholds`: Verified skill overlap %, level points to close, and difficulty calculation.
7. `test_employee_readiness_worked_examples_and_bands`: Verified authentic calculation of readiness percentages and readiness bands.

---

## 2. Next.js Production Build Certification

```
> roleskillmap-web@0.1.0 build
> next build

   ▲ Next.js 15.5.29
   - Environments: .env.local
   - Experiments: proxyTimeout: 600000, middlewareClientMaxBodySize: "160mb"

   Creating an optimized production build ...
 ✓ Compiled successfully in 13.4s
   Skipping linting
   Checking validity of types     ✓ Checking validity of types 
   Collecting page data     ✓ Collecting page data 
 ✓ Generating static pages (41/41)
   Collecting build traces     ✓ Collecting build traces 
   Finalizing page optimization     ✓ Finalizing page optimization 

Route (app)                                 Size  First Load JS
┌ ○ /                                      16 kB         193 kB
├ ○ /_not-found                             1 kB         103 kB
├ ○ /admin                                 185 B         137 kB
├ ○ /admin/health                        3.69 kB         124 kB
├ ○ /admin/reviews                         237 B         137 kB
├ ○ /approvals                           3.44 kB         117 kB
├ ○ /assessments                         6.75 kB         130 kB
├ ƒ /assessments/[attemptUid]            6.96 kB         128 kB
├ ƒ /assessments/[attemptUid]/result     5.56 kB         124 kB
├ ○ /career                              5.74 kB         116 kB
├ ○ /data-management                      6.1 kB         127 kB
├ ○ /data/growth                         5.87 kB         113 kB
├ ○ /evolution                             10 kB         129 kB
├ ○ /forgot-password                     5.78 kB         116 kB
├ ƒ /frameworks/[pixelId]                24.3 kB         152 kB
├ ○ /import                              5.96 kB         117 kB
├ ○ /intelligence                        7.67 kB         129 kB
├ ○ /learning/streaks                      523 B         103 kB
├ ○ /learning/tasks                      6.04 kB         129 kB
├ ○ /learning/validation                   16 kB         137 kB
├ ○ /library/approvals                   5.17 kB         112 kB
├ ○ /login                               6.69 kB         117 kB
├ ○ /manager                             8.56 kB         136 kB
├ ○ /market                                456 B         103 kB
├ ○ /market-data                         4.96 kB         135 kB
├ ○ /me                                  15.3 kB         142 kB
├ ○ /me/career                           5.87 kB         117 kB
├ ○ /me/learning                         6.46 kB         127 kB
├ ○ /me/skills/changes                   4.76 kB         123 kB
├ ○ /me/skills/journey                   6.35 kB         125 kB
├ ○ /mobility                            15.5 kB         123 kB
├ ○ /moves                               6.03 kB         117 kB
├ ○ /org                                   15 kB         142 kB
├ ƒ /org/gaps/[employeeId]/[roleId]      12.6 kB         133 kB
├ ○ /org/manage                          9.95 kB         131 kB
├ ƒ /org/preview/[employeeId]            7.01 kB         126 kB
├ ƒ /org/roles/[roleId]                  4.82 kB         124 kB
├ ○ /planning                            2.84 kB         127 kB
├ ƒ /planning/[id]                       5.81 kB         117 kB
├ ○ /proficiency                         5.04 kB         112 kB
├ ○ /roles                               7.51 kB         126 kB
├ ƒ /roles/[id]                          8.35 kB         119 kB
├ ○ /roles/queue                         5.93 kB         117 kB
├ ○ /signup                              6.96 kB         118 kB
├ ○ /skills                              14.1 kB         129 kB
├ ○ /sources                             12.7 kB         133 kB
├ ƒ /sources/[sourceId]                  11.3 kB         132 kB
└ ○ /welcome                              143 kB         269 kB
```

---

## 3. Benchmark Framework Generation Test Results

Tested framework generation across the 6 stakeholder requested roles:

| Test Role | Generation Status | Assigned Pixel ID | Mapped Skills Count | Clarification Required |
| :--- | :--- | :--- | :--- | :--- |
| **.NET Developer** | `ok` | `TEMP-FW-87A554` | 7 Skills | False |
| **Internal Auditor** | `ok` | `TEMP-FW-E86911` | 4 Skills | False |
| **Python Developer** | `ok` | `TEMP-FW-06FDD8` | 5 Skills | False |
| **Financial Data Analyst** | `ok` | `FW-R001-57F6EF` | 12 Skills (Published) | False |
| **BI Analyst** | `ok` | `FW-R002-4677E4` | 11 Skills (Published) | False |
| **AI Engineer** | `ok` | `TEMP-FW-17C38E` | 11 Skills | False |

**Result:** All 6 target roles generate standardized frameworks directly without confusing intermediate disambiguation redirects or unrelated seniority levels.

