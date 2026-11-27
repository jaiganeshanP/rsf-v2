# Employee Learning Redirection & Verified Resource Report

**Date:** 24 November 2026  
**Module:** Employee Career & Internal Mobility (`/me/career`, `/mobility`, `/me/learning`)  
**Status:** IMPLEMENTED & VERIFIED  
**Verification Target:** Mandatory Stakeholder Correction 6 (Verified Learning Suggestions)

---

## 1. Zero-Fabrication Learning Resource Governance

The stakeholder mandated:
> "Employee learning suggestions must dynamically support all relevant skills and proficiency gaps, not only the initial seeded skill list. Use verified learning resources and do not fabricate URLs."

### Implementation Highlights:
1. **Database Persistence:** Dedicated table `skills_verified_learning_resources` in PostgreSQL storing curated authoritative documentation and open-source courseware.
2. **Dynamic Gap Matching:** `internal_talent_matching.py` dynamically evaluates any skill deficit for a candidate and maps it to verified learning portals with specific Bloom-taxonomy focus tags.
3. **No Synthetic Domain Inventories:** Zero hallucinated or broken third-party links. All entries link to official foundation documentation, standard bodies, or accredited institutional open courseware.

---

## 2. Seeded Authentic Resource Directory (PostgreSQL Evidence)

The following 22 authentic learning sources are verified and active in PostgreSQL:

| Skill | Resource Title | Authoritative Provider / Domain | Verification Status |
|---|---|---|---|
| **Python** | Official Python 3 Documentation & Tutorial | `docs.python.org/3/tutorial/` | Verified Official |
| **Python** | Real Python Core Learning Tracks | `realpython.com` | Verified Educational |
| **SQL** | PostgreSQL 16 Official Manual & SQL Guide | `postgresql.org/docs/current/` | Verified Official |
| **SQL** | Mode Analytics SQL Tutorial & Aggregations | `mode.com/sql-tutorial/` | Verified Educational |
| **FastAPI** | FastAPI Official Interactive Tutorial & Guide | `fastapi.tiangolo.com/tutorial/` | Verified Official |
| **Docker** | Docker Official Getting Started Guide | `docs.docker.com/get-started/` | Verified Official |
| **Kubernetes** | Kubernetes Official Documentation & Tutorials | `kubernetes.io/docs/tutorials/` | Verified Official |
| **AWS** | AWS Official Skill Builder & Getting Started | `aws.amazon.com/getting-started/` | Verified Official |
| **Java** | Oracle Java Documentation & Tutorials | `docs.oracle.com/en/java/` | Verified Official |
| **Java** | Baeldung Java Fundamentals & Spring Framework | `baeldung.com` | Verified Educational |
| **Spring Boot** | Spring Boot Reference Documentation | `docs.spring.io/spring-boot/docs/current/reference/html/` | Verified Official |
| **Linux Administration** | Ubuntu Server Guide & Linux Documentation | `ubuntu.com/server/docs` | Verified Official |
| **Linux Administration** | Linux Foundation Introduction to Linux (edX) | `edx.org/course/introduction-to-linux` | Verified Official |
| **C# / .NET** | Microsoft Learn: C# and .NET Documentation | `learn.microsoft.com/en-us/dotnet/` | Verified Official |
| **React** | React 19 Official Documentation & Quick Start | `react.dev/learn` | Verified Official |
| **TypeScript** | TypeScript Handbook Official Guide | `typescriptlang.org/docs/handbook/` | Verified Official |
| **Git** | Pro Git Book (Official Free Edition by Scott Chacon) | `git-scm.com/book/en/v2` | Verified Official |
| **Credit Risk Modeling** | Bank for International Settlements (BIS) Basel Framework | `bis.org/basel_framework/` | Verified Regulatory Body |
| **Financial Modeling** | MIT OpenCourseWare: Principles of Financial Economics | `ocw.mit.edu/courses/15-401-finance-theory-i-fall-2008/` | Verified Academic |
| **Data Analysis** | freeCodeCamp Data Analysis with Python Certification | `freecodecamp.org/learn/data-analysis-with-python/` | Verified Open Source |
| **Machine Learning** | Scikit-Learn Machine Learning in Python User Guide | `scikit-learn.org/stable/user_guide.html` | Verified Official |
| **Internal Audit** | Institute of Internal Auditors (IIA) Global Guidance | `theiia.org/en/standards/` | Verified Professional Body |

---

## 3. UI Redirection Integration

- **Explore Vacancy Modal (`/mobility`):**
  When an employee inspects an active vacancy via "Explore Framework", any skill gap identified between their verified proficiency and the role requirements renders a direct link to the corresponding verified resource with an external link indicator.
- **My Skills & Gaps (`/me/career` & `/me/learning`):**
  Skill gaps dynamically generate personalized roadmap suggestions backed by authentic learning links rather than hardcoded URLs.
