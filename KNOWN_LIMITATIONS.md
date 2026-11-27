# Known Limitations & Enterprise Clarification Tracker

**Project:** Role Skill Framework (RSF)  
**Version:** 3.0 Production Upgrade  
**Date:** November 24, 2026  

---

## 1. Technical & Integration Limitations

| Item | Description & Scope | Current Staging Behavior | Enterprise Production Requirement |
| :--- | :--- | :--- | :--- |
| **1. Live ATS Connectivity** | Direct API synchronization with third-party applicant tracking systems (Workday, BambooHR, SuccessFactors). | The integration contract engine validates credentials and simulates verified staging synchronization when live client keys are absent. | Customer enterprise must provide client-specific OAuth2/API credentials and firewall whitelisting. |
| **2. Offline AI Provider Benchmark** | Benchmark tests querying local Ollama (`localhost:11434/v1`) for semantic embedding distance. | Tests automatically skip cleanly when Ollama daemon is offline (`RUN_LIVE_AI_TESTS != 1`), preserving CI/CD pipeline stability. | Production environments utilizing Ollama or OpenAI endpoints enable live benchmark flags. |
| **3. Web Scraping & Crawling Exclusion** | PRD §34 explicitly excludes unsanctioned public web scraping from the v1 enterprise release. | External source collection engine is restricted to authorized registry sources (`registry.py`) and verified file uploads. | Enterprise customers must license specific commercial job posting feeds before activating live crawlers. |
| **4. Historical Data Preservation** | Production database preservation rules strictly prohibit running destructive migrations or re-seeding live databases. | Additive migrations and SQLAlchemy table initialization ensure all existing employee records, roles, and mappings are preserved. | Any future schema adjustments must remain strictly additive. |

---

## 2. Clarified Business Decisions

1. **Career Readiness vs. Defined Path Independence:**
   - **Approved Decision:** Career readiness measures an individual employee's verified skill match against target role mappings. Defined Path indicates whether organization leadership published an official career ladder between two roles. Both indicators are displayed independently without artificial label manipulation.

2. **Proficiency Level Bounding:**
   - **Approved Decision:** Passing a multiple-choice assessment only certifies proficiency up to the calibrated level of that assessment. Master/Expert (L5) proficiency cannot be granted via short MCQs and requires portfolio evidence or manager validation.

3. **Learning Completion Separation:**
   - **Approved Decision:** Completing educational coursework or tasks logs learning hours and task status (`completed`) but does NOT alter verified skill proficiencies.

4. **Maker-Checker Dual Authorization:**
   - **Approved Decision:** Strict maker-checker rules prohibit users from reviewing or approving their own mapping proposals, ensuring audit compliance.

