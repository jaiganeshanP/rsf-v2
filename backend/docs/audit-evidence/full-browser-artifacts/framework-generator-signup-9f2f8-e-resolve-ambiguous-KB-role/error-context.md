# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: framework-generator.spec.ts >> signup, generate unmapped LLM role, resolve ambiguous KB role
- Location: e2e/framework-generator.spec.ts:3:1

# Error details

```
Error: expect(locator).toBeVisible() failed

Locator: getByText(/16 Common Foundational/)
Expected: visible
Timeout: 15000ms
Error: element(s) not found

Call log:
  - Expect "toBeVisible" getByText(/16 Common Foundational/) with timeout 15000ms
  - waiting for getByText(/16 Common Foundational/)

```

```yaml
- banner:
  - link "Role Skill Framework":
    - /url: /
    - img
    - text: ROLESKILL FRAMEWORK Enterprise AI Competency & Market Intelligence
  - navigation "Primary navigation":
    - link "Career Mobility":
      - /url: /mobility
  - button "Start tutorial tour": Tour
  - button "Switch to dark theme"
  - button "Customize theme"
  - link "0 day learning streak":
    - /url: /learning/streaks
    - text: 0 days
  - text: E2E Tester
  - button "Sign out"
- alert
- complementary "Application sidebar":
  - button "Collapse sidebar" [expanded]: Navigation
  - navigation "Role navigation"
- main:
  - link "← Search another role":
    - /url: /
  - button "Export CSV"
  - button "Export JSON"
  - heading "SEO Analyst" [level=1]
  - text: "Taxonomy: TAX-17 By Role Skill Framework Canonical ID: TAX-17 Domain: SEO & Digital Marketing Industry: Digital Marketing & Growth Seniority: Entry / Fresher Pathway: Fresher"
  - region "Career Planning & Seniority Progression Roadmap":
    - text: Career Planning Use Case 4-Tier Seniority Horizon SEO & Digital Marketing
    - heading "Career Planning & Seniority Progression Roadmap" [level=2]
    - paragraph:
      - text: Chart skill growth milestones for
      - strong: SEO Analyst
      - text: from entry-level execution to senior and principal architect leadership.
    - button "Highlight 18 Promotion Skills in Table"
    - text: Tier 01 Current
    - heading "Junior / Associate" [level=3]
    - paragraph: 0 – 2 Years
    - paragraph:
      - strong: "Focus:"
      - text: Foundational execution, core syntax, feature implementation, and team agile workflows.
    - paragraph:
      - strong: "Scope:"
      - text: Individual task execution, learning agility, and code review participation.
    - button "✓ Set as Current" [disabled]
    - button "Set Target →"
    - text: Tier 02
    - heading "Mid-Level Professional" [level=3]
    - paragraph: 2 – 5 Years
    - paragraph:
      - strong: "Focus:"
      - text: Autonomous feature delivery, unit & integration testing, API design, and database queries.
    - paragraph:
      - strong: "Scope:"
      - text: Feature ownership, pull-request reviews, and cross-functional task coordination.
    - button "Mark Current"
    - button "Set Target →"
    - text: Tier 03 Target Goal
    - heading "Senior Specialist" [level=3]
    - paragraph: 5 – 8 Years
    - paragraph:
      - strong: "Focus:"
      - text: System architecture, fault tolerance, performance profiling, caching, and CI/CD automation.
    - paragraph:
      - strong: "Scope:"
      - text: Technical module ownership, mentoring junior engineers, and design reviews.
    - button "Mark Current"
    - button "★ Active Target" [disabled]
    - text: Tier 04
    - heading "Lead / Principal Architect" [level=3]
    - paragraph: 8+ Years
    - paragraph:
      - strong: "Focus:"
      - text: Enterprise system design, distributed scaling, technology strategy, governance, and cloud resilience.
    - paragraph:
      - strong: "Scope:"
      - text: Department-wide technical vision, hiring bar, roadmap alignment, and executive communication.
    - button "Mark Current"
    - button "Set Target →"
    - text: "Starting Level:"
    - combobox "Starting Level:":
      - option "Junior / Associate (0 – 2 Years)" [selected]
      - option "Mid-Level Professional (2 – 5 Years)"
      - option "Senior Specialist (5 – 8 Years)"
      - option "Lead / Principal Architect (8+ Years)"
    - text: "Career Goal:"
    - combobox "Career Goal:":
      - option "Junior / Associate (0 – 2 Years)"
      - option "Mid-Level Professional (2 – 5 Years)"
      - option "Senior Specialist (5 – 8 Years)" [selected]
      - option "Lead / Principal Architect (8+ Years)"
    - text: "Readiness Score:"
    - paragraph: 0% Target Fit
    - heading "Critical Transition Skills (Ranked by Market Demand)" [level=4]
    - text: 18 skill(s) need level elevation
    - paragraph: On-Page SEO
    - paragraph: Core Domain
    - text: L2 (Foundational) L4 (Advanced)
    - paragraph: Off-Page SEO
    - paragraph: Core Domain
    - text: L2 (Foundational) L4 (Advanced)
    - paragraph: Keyword Research
    - paragraph: Core Domain
    - text: L2 (Foundational) L4 (Advanced)
    - paragraph: Backlink Building
    - paragraph: Core Domain
    - text: L2 (Foundational) L4 (Advanced)
    - paragraph: Technical SEO
    - paragraph: Core Domain
    - text: L2 (Foundational) L4 (Advanced)
    - heading "Promotion Milestone Timeline (12 Months)" [level=4]
    - list:
      - listitem:
        - paragraph: "Months 1 – 3: Technical Depth & Autonomous Delivery"
        - paragraph: Master core stack patterns, complete advanced unit/integration testing, and eliminate supervision on key features.
      - listitem:
        - paragraph: "Months 4 – 6: System Design, Performance & DevOps"
        - paragraph: Lead module refactoring, optimize database query latency, and manage automated deployment pipelines.
      - listitem:
        - paragraph: "Months 7 – 12: Leadership, Architecture & Mentorship"
        - paragraph: Author Technical Design Documents (TDDs), conduct architectural peer reviews, and mentor onboarding engineers.
  - region "Filter framework table":
    - text: Filter Skill / Pixel ID
    - searchbox "Filter Skill / Pixel ID"
    - text: Skill Type
    - combobox "Skill Type":
      - option "All types" [selected]
      - option "Common Foundational"
      - option "Role-Specific"
    - text: Skill Category
    - combobox "Skill Category":
      - option "All categories" [selected]
      - option "Analytics"
      - option "Core Domain"
      - option "Tools"
    - text: Required Level
    - combobox "Required Level":
      - option "All levels" [selected]
      - option "L1 · Awareness (6)"
      - option "L2 · Foundational (12)"
      - option "L3 · Competent (0)"
      - option "L4 · Advanced (0)"
      - option "L5 · Expert (0)"
    - 'button "Filter by Level 1 Awareness: 6 skill(s)"': L1 (6)
    - 'button "Filter by Level 2 Foundational: 12 skill(s)"': L2 (12)
    - 'button "Filter by Level 3 Competent: 0 skill(s)"': L3 (0)
    - 'button "Filter by Level 4 Advanced: 0 skill(s)"': L4 (0)
    - 'button "Filter by Level 5 Expert: 0 skill(s)"': L5 (0)
    - text: Skill Trend
    - combobox "Skill Trend":
      - option "All trends" [selected]
      - option "Current"
      - option "Emerging"
      - option "Declining"
      - option "Insufficient data"
    - text: Source
    - combobox "Source":
      - option "All sources" [selected]
      - option "KB Verified"
      - option "Market Synthesized"
    - text: Showing 18 of 18 skills
  - heading "Standardized Role Skill Framework" [level=2]
  - text: "18 skills Proficiency Scale:"
  - button "Filter by Level 1 Awareness": L1 Awareness 6
  - text: Level 1 · Awareness 1 / 5
  - paragraph: Basic Conceptual Knowledge
  - paragraph: Knows definitions, fundamental syntax, and purpose. Works under direct supervision following step-by-step guidance.
  - strong: "Autonomy:"
  - text: Guided / Supervised Click to filter
  - button "Filter by Level 2 Foundational": L2 Foundational 12
  - text: Level 2 · Foundational 2 / 5
  - paragraph: Working Operational Knowledge
  - paragraph: Performs simple tasks and standard procedures with guidance; recognises when assistance is required.
  - strong: "Autonomy:"
  - text: Guided Routine Tasks Click to filter
  - button "Filter by Level 3 Competent": L3 Competent 0
  - text: Level 3 · Competent 3 / 5
  - paragraph: Full Applied Mastery (Core Standard)
  - paragraph: Thorough end-to-end task execution. Adapts methods to non-standard scenarios, conducts root cause diagnostics autonomously.
  - strong: "Autonomy:"
  - text: Fully Autonomous Click to filter
  - button "Filter by Level 4 Advanced": L4 Advanced 0
  - text: Level 4 · Advanced 4 / 5
  - paragraph: Deep Technical & Design Mastery
  - paragraph: Handles multi-system complexity, designs architectures, mentors junior colleagues, and optimizes workflow pipelines.
  - strong: "Autonomy:"
  - text: Technical Lead / Specialist Click to filter
  - button "Filter by Level 5 Expert": L5 Expert 0
  - text: Level 5 · Expert 5 / 5
  - paragraph: Authoritative Industry Expert
  - paragraph: Sets organizational standards, guides enterprise technology decisions, and drives industry-level innovation.
  - strong: "Autonomy:"
  - text: Strategic Authority Click to filter
  - button "Proficiency Guide"
  - text: "Role Perspective: Employee View · Internal metrics restricted (Approval ID, Validation, Trend Ratio, Market Frequency)"
  - button "Employee View" [pressed]
  - button "HR / Admin View"
  - text: "Filter Classification:"
  - button "All Skills (18)"
  - button "📋 Practices 12"
  - button "🛠️ Tools & Tech 6"
  - text: Skills separated into operational
  - strong: Practices
  - text: and underlying
  - strong: Tools & Utilities
  - text: .
  - table:
    - rowgroup:
      - row "Pixel ID Role Name Domain Industry Skill ID Skill Name Skill Nature Tools & Key Utilities Practice / Workflow Skill Category Skill Type Required Level Required Proficiency Importance Skill Trend":
        - columnheader "Pixel ID"
        - columnheader "Role Name"
        - columnheader "Domain"
        - columnheader "Industry"
        - columnheader "Skill ID"
        - columnheader "Skill Name"
        - columnheader "Skill Nature"
        - columnheader "Tools & Key Utilities"
        - columnheader "Practice / Workflow"
        - columnheader "Skill Category"
        - columnheader "Skill Type"
        - columnheader "Required Level"
        - columnheader "Required Proficiency"
        - columnheader "Importance"
        - columnheader "Skill Trend"
    - rowgroup:
      - row "TEMP-PX-8AEB74-001 SEO Analyst SEO & Digital Marketing Digital Marketing & Growth SKL-001 On-Page SEO Synthesized 📋 Practice Domain-specific tooling Optimize title tags, meta descriptions, headings, internal links, and page structure for organic visibility. Core Domain Role-Specific L2 · Foundational 2 / 5 Insufficient data Insufficient data":
        - cell "TEMP-PX-8AEB74-001"
        - cell "SEO Analyst"
        - cell "SEO & Digital Marketing"
        - cell "Digital Marketing & Growth"
        - cell "SKL-001"
        - cell "On-Page SEO Synthesized"
        - cell "📋 Practice"
        - cell "Domain-specific tooling"
        - cell "Optimize title tags, meta descriptions, headings, internal links, and page structure for organic visibility."
        - cell "Core Domain"
        - cell "Role-Specific"
        - cell "L2 · Foundational"
        - cell "2 / 5"
        - cell "Insufficient data"
        - cell "Insufficient data"
      - row "TEMP-PX-8AEB74-002 SEO Analyst SEO & Digital Marketing Digital Marketing & Growth SKL-002 Off-Page SEO Synthesized 📋 Practice Domain-specific tooling Execute external authority building, digital PR, and brand mention acquisition campaigns. Core Domain Role-Specific L2 · Foundational 2 / 5 Insufficient data Insufficient data":
        - cell "TEMP-PX-8AEB74-002"
        - cell "SEO Analyst"
        - cell "SEO & Digital Marketing"
        - cell "Digital Marketing & Growth"
        - cell "SKL-002"
        - cell "Off-Page SEO Synthesized"
        - cell "📋 Practice"
        - cell "Domain-specific tooling"
        - cell "Execute external authority building, digital PR, and brand mention acquisition campaigns."
        - cell "Core Domain"
        - cell "Role-Specific"
        - cell "L2 · Foundational"
        - cell "2 / 5"
        - cell "Insufficient data"
        - cell "Insufficient data"
      - row "TEMP-PX-8AEB74-003 SEO Analyst SEO & Digital Marketing Digital Marketing & Growth SKL-003 Keyword Research Synthesized 📋 Practice Domain-specific tooling Identify high-intent search queries, search volumes, and topic clusters across user funnels. Core Domain Role-Specific L2 · Foundational 2 / 5 Insufficient data Insufficient data":
        - cell "TEMP-PX-8AEB74-003"
        - cell "SEO Analyst"
        - cell "SEO & Digital Marketing"
        - cell "Digital Marketing & Growth"
        - cell "SKL-003"
        - cell "Keyword Research Synthesized"
        - cell "📋 Practice"
        - cell "Domain-specific tooling"
        - cell "Identify high-intent search queries, search volumes, and topic clusters across user funnels."
        - cell "Core Domain"
        - cell "Role-Specific"
        - cell "L2 · Foundational"
        - cell "2 / 5"
        - cell "Insufficient data"
        - cell "Insufficient data"
      - row "TEMP-PX-8AEB74-004 SEO Analyst SEO & Digital Marketing Digital Marketing & Growth SKL-004 Backlink Building Synthesized 📋 Practice Domain-specific tooling Acquire high-authority editorial backlinks and disavow toxic referring domains. Core Domain Role-Specific L2 · Foundational 2 / 5 Insufficient data Insufficient data":
        - cell "TEMP-PX-8AEB74-004"
        - cell "SEO Analyst"
        - cell "SEO & Digital Marketing"
        - cell "Digital Marketing & Growth"
        - cell "SKL-004"
        - cell "Backlink Building Synthesized"
        - cell "📋 Practice"
        - cell "Domain-specific tooling"
        - cell "Acquire high-authority editorial backlinks and disavow toxic referring domains."
        - cell "Core Domain"
        - cell "Role-Specific"
        - cell "L2 · Foundational"
        - cell "2 / 5"
        - cell "Insufficient data"
        - cell "Insufficient data"
      - row "TEMP-PX-8AEB74-005 SEO Analyst SEO & Digital Marketing Digital Marketing & Growth SKL-005 Technical SEO Synthesized 📋 Practice Domain-specific tooling Audit crawlability, XML sitemaps, robots.txt, canonicals, schema markup, and Core Web Vitals. Core Domain Role-Specific L2 · Foundational 2 / 5 Insufficient data Insufficient data":
        - cell "TEMP-PX-8AEB74-005"
        - cell "SEO Analyst"
        - cell "SEO & Digital Marketing"
        - cell "Digital Marketing & Growth"
        - cell "SKL-005"
        - cell "Technical SEO Synthesized"
        - cell "📋 Practice"
        - cell "Domain-specific tooling"
        - cell "Audit crawlability, XML sitemaps, robots.txt, canonicals, schema markup, and Core Web Vitals."
        - cell "Core Domain"
        - cell "Role-Specific"
        - cell "L2 · Foundational"
        - cell "2 / 5"
        - cell "Insufficient data"
        - cell "Insufficient data"
      - row "TEMP-PX-8AEB74-006 SEO Analyst SEO & Digital Marketing Digital Marketing & Growth SKL-006 Domain Analysis Synthesized 📋 Practice Relevant CLI / Utilities Evaluate domain authority, backlink profiles, indexation health, and organic footprint. Core Domain Role-Specific L2 · Foundational 2 / 5 Insufficient data Insufficient data":
        - cell "TEMP-PX-8AEB74-006"
        - cell "SEO Analyst"
        - cell "SEO & Digital Marketing"
        - cell "Digital Marketing & Growth"
        - cell "SKL-006"
        - cell "Domain Analysis Synthesized"
        - cell "📋 Practice"
        - cell "Relevant CLI / Utilities"
        - cell "Evaluate domain authority, backlink profiles, indexation health, and organic footprint."
        - cell "Core Domain"
        - cell "Role-Specific"
        - cell "L2 · Foundational"
        - cell "2 / 5"
        - cell "Insufficient data"
        - cell "Insufficient data"
      - row "TEMP-PX-8AEB74-007 SEO Analyst SEO & Digital Marketing Digital Marketing & Growth SKL-007 Competitor Analysis Synthesized 📋 Practice Relevant CLI / Utilities Benchmark competing domains for keyword gaps, content velocity, and SERP share. Core Domain Role-Specific L2 · Foundational 2 / 5 Insufficient data Insufficient data":
        - cell "TEMP-PX-8AEB74-007"
        - cell "SEO Analyst"
        - cell "SEO & Digital Marketing"
        - cell "Digital Marketing & Growth"
        - cell "SKL-007"
        - cell "Competitor Analysis Synthesized"
        - cell "📋 Practice"
        - cell "Relevant CLI / Utilities"
        - cell "Benchmark competing domains for keyword gaps, content velocity, and SERP share."
        - cell "Core Domain"
        - cell "Role-Specific"
        - cell "L2 · Foundational"
        - cell "2 / 5"
        - cell "Insufficient data"
        - cell "Insufficient data"
      - row "TEMP-PX-8AEB74-008 SEO Analyst SEO & Digital Marketing Digital Marketing & Growth SKL-008 SERP Analysis Synthesized 📋 Practice Relevant CLI / Utilities Inspect search result features, intent shifts, featured snippets, and ranking volatility. Core Domain Role-Specific L2 · Foundational 2 / 5 Insufficient data Insufficient data":
        - cell "TEMP-PX-8AEB74-008"
        - cell "SEO Analyst"
        - cell "SEO & Digital Marketing"
        - cell "Digital Marketing & Growth"
        - cell "SKL-008"
        - cell "SERP Analysis Synthesized"
        - cell "📋 Practice"
        - cell "Relevant CLI / Utilities"
        - cell "Inspect search result features, intent shifts, featured snippets, and ranking volatility."
        - cell "Core Domain"
        - cell "Role-Specific"
        - cell "L2 · Foundational"
        - cell "2 / 5"
        - cell "Insufficient data"
        - cell "Insufficient data"
      - row "TEMP-PX-8AEB74-009 SEO Analyst SEO & Digital Marketing Digital Marketing & Growth SKL-009 SEO Content Optimization Synthesized 📋 Practice Relevant CLI / Utilities Align heading hierarchy, semantic entities, title tags, and readability with search intent. Core Domain Role-Specific L2 · Foundational 2 / 5 Insufficient data Insufficient data":
        - cell "TEMP-PX-8AEB74-009"
        - cell "SEO Analyst"
        - cell "SEO & Digital Marketing"
        - cell "Digital Marketing & Growth"
        - cell "SKL-009"
        - cell "SEO Content Optimization Synthesized"
        - cell "📋 Practice"
        - cell "Relevant CLI / Utilities"
        - cell "Align heading hierarchy, semantic entities, title tags, and readability with search intent."
        - cell "Core Domain"
        - cell "Role-Specific"
        - cell "L2 · Foundational"
        - cell "2 / 5"
        - cell "Insufficient data"
        - cell "Insufficient data"
      - row "TEMP-PX-8AEB74-010 SEO Analyst SEO & Digital Marketing Digital Marketing & Growth SKL-010 Google Search Console Synthesized 🛠️ Tool Google Search Console Monitor index coverage, search impressions, CTR, core web vitals, and crawl anomalies. Tools Role-Specific L1 · Awareness 1 / 5 Insufficient data Insufficient data":
        - cell "TEMP-PX-8AEB74-010"
        - cell "SEO Analyst"
        - cell "SEO & Digital Marketing"
        - cell "Digital Marketing & Growth"
        - cell "SKL-010"
        - cell "Google Search Console Synthesized"
        - cell "🛠️ Tool"
        - cell "Google Search Console"
        - cell "Monitor index coverage, search impressions, CTR, core web vitals, and crawl anomalies."
        - cell "Tools"
        - cell "Role-Specific"
        - cell "L1 · Awareness"
        - cell "1 / 5"
        - cell "Insufficient data"
        - cell "Insufficient data"
      - row "TEMP-PX-8AEB74-011 SEO Analyst SEO & Digital Marketing Digital Marketing & Growth SKL-011 Google Analytics 4 Synthesized 🛠️ Tool Google Analytics 4 Track organic sessions, custom event conversions, engagement time, and attribution paths. Tools Role-Specific L1 · Awareness 1 / 5 Insufficient data Insufficient data":
        - cell "TEMP-PX-8AEB74-011"
        - cell "SEO Analyst"
        - cell "SEO & Digital Marketing"
        - cell "Digital Marketing & Growth"
        - cell "SKL-011"
        - cell "Google Analytics 4 Synthesized"
        - cell "🛠️ Tool"
        - cell "Google Analytics 4"
        - cell "Track organic sessions, custom event conversions, engagement time, and attribution paths."
        - cell "Tools"
        - cell "Role-Specific"
        - cell "L1 · Awareness"
        - cell "1 / 5"
        - cell "Insufficient data"
        - cell "Insufficient data"
      - row "TEMP-PX-8AEB74-012 SEO Analyst SEO & Digital Marketing Digital Marketing & Growth SKL-012 Ahrefs Synthesized 🛠️ Tool Ahrefs Conduct competitive domain gap analysis, backlink audits, and keyword rank tracking in Ahrefs. Tools Role-Specific L1 · Awareness 1 / 5 Insufficient data Insufficient data":
        - cell "TEMP-PX-8AEB74-012"
        - cell "SEO Analyst"
        - cell "SEO & Digital Marketing"
        - cell "Digital Marketing & Growth"
        - cell "SKL-012"
        - cell "Ahrefs Synthesized"
        - cell "🛠️ Tool"
        - cell "Ahrefs"
        - cell "Conduct competitive domain gap analysis, backlink audits, and keyword rank tracking in Ahrefs."
        - cell "Tools"
        - cell "Role-Specific"
        - cell "L1 · Awareness"
        - cell "1 / 5"
        - cell "Insufficient data"
        - cell "Insufficient data"
      - row "TEMP-PX-8AEB74-013 SEO Analyst SEO & Digital Marketing Digital Marketing & Growth SKL-013 SEMrush Synthesized 🛠️ Tool SEMrush Run position tracking, keyword gap reports, and site audit diagnostics in SEMrush. Tools Role-Specific L1 · Awareness 1 / 5 Insufficient data Insufficient data":
        - cell "TEMP-PX-8AEB74-013"
        - cell "SEO Analyst"
        - cell "SEO & Digital Marketing"
        - cell "Digital Marketing & Growth"
        - cell "SKL-013"
        - cell "SEMrush Synthesized"
        - cell "🛠️ Tool"
        - cell "SEMrush"
        - cell "Run position tracking, keyword gap reports, and site audit diagnostics in SEMrush."
        - cell "Tools"
        - cell "Role-Specific"
        - cell "L1 · Awareness"
        - cell "1 / 5"
        - cell "Insufficient data"
        - cell "Insufficient data"
      - row "TEMP-PX-8AEB74-014 SEO Analyst SEO & Digital Marketing Digital Marketing & Growth SKL-014 Ubersuggest Synthesized 🛠️ Tool Ubersuggest Generate long-tail keyword ideas and lightweight competitive domain checks. Tools Role-Specific L1 · Awareness 1 / 5 Insufficient data Insufficient data":
        - cell "TEMP-PX-8AEB74-014"
        - cell "SEO Analyst"
        - cell "SEO & Digital Marketing"
        - cell "Digital Marketing & Growth"
        - cell "SKL-014"
        - cell "Ubersuggest Synthesized"
        - cell "🛠️ Tool"
        - cell "Ubersuggest"
        - cell "Generate long-tail keyword ideas and lightweight competitive domain checks."
        - cell "Tools"
        - cell "Role-Specific"
        - cell "L1 · Awareness"
        - cell "1 / 5"
        - cell "Insufficient data"
        - cell "Insufficient data"
      - row "TEMP-PX-8AEB74-015 SEO Analyst SEO & Digital Marketing Digital Marketing & Growth SKL-015 WordPress Synthesized 🛠️ Tool WordPress Configure SEO plugins, URL permalinks, metadata, and structured publishing in WordPress. Tools Role-Specific L1 · Awareness 1 / 5 Insufficient data Insufficient data":
        - cell "TEMP-PX-8AEB74-015"
        - cell "SEO Analyst"
        - cell "SEO & Digital Marketing"
        - cell "Digital Marketing & Growth"
        - cell "SKL-015"
        - cell "WordPress Synthesized"
        - cell "🛠️ Tool"
        - cell "WordPress"
        - cell "Configure SEO plugins, URL permalinks, metadata, and structured publishing in WordPress."
        - cell "Tools"
        - cell "Role-Specific"
        - cell "L1 · Awareness"
        - cell "1 / 5"
        - cell "Insufficient data"
        - cell "Insufficient data"
      - row "TEMP-PX-8AEB74-016 SEO Analyst SEO & Digital Marketing Digital Marketing & Growth SKL-016 Website Audit Synthesized 📋 Practice Domain-specific tooling Diagnose broken links, redirect chains, duplicate content, and page-speed bottlenecks. Core Domain Role-Specific L2 · Foundational 2 / 5 Insufficient data Insufficient data":
        - cell "TEMP-PX-8AEB74-016"
        - cell "SEO Analyst"
        - cell "SEO & Digital Marketing"
        - cell "Digital Marketing & Growth"
        - cell "SKL-016"
        - cell "Website Audit Synthesized"
        - cell "📋 Practice"
        - cell "Domain-specific tooling"
        - cell "Diagnose broken links, redirect chains, duplicate content, and page-speed bottlenecks."
        - cell "Core Domain"
        - cell "Role-Specific"
        - cell "L2 · Foundational"
        - cell "2 / 5"
        - cell "Insufficient data"
        - cell "Insufficient data"
      - row "TEMP-PX-8AEB74-017 SEO Analyst SEO & Digital Marketing Digital Marketing & Growth SKL-017 Link Building Strategy Synthesized 📋 Practice Domain-specific tooling Plan ethical editorial outreach campaigns and earn high-authority contextual backlinks. Core Domain Role-Specific L2 · Foundational 2 / 5 Insufficient data Insufficient data":
        - cell "TEMP-PX-8AEB74-017"
        - cell "SEO Analyst"
        - cell "SEO & Digital Marketing"
        - cell "Digital Marketing & Growth"
        - cell "SKL-017"
        - cell "Link Building Strategy Synthesized"
        - cell "📋 Practice"
        - cell "Domain-specific tooling"
        - cell "Plan ethical editorial outreach campaigns and earn high-authority contextual backlinks."
        - cell "Core Domain"
        - cell "Role-Specific"
        - cell "L2 · Foundational"
        - cell "2 / 5"
        - cell "Insufficient data"
        - cell "Insufficient data"
      - row "TEMP-PX-8AEB74-018 SEO Analyst SEO & Digital Marketing Digital Marketing & Growth SKL-018 SEO Reporting Synthesized 📋 Practice Domain-specific tooling Synthesize organic rankings, traffic growth, and ROI KPIs for stakeholders. Analytics Role-Specific L2 · Foundational 2 / 5 Insufficient data Insufficient data":
        - cell "TEMP-PX-8AEB74-018"
        - cell "SEO Analyst"
        - cell "SEO & Digital Marketing"
        - cell "Digital Marketing & Growth"
        - cell "SKL-018"
        - cell "SEO Reporting Synthesized"
        - cell "📋 Practice"
        - cell "Domain-specific tooling"
        - cell "Synthesize organic rankings, traffic growth, and ROI KPIs for stakeholders."
        - cell "Analytics"
        - cell "Role-Specific"
        - cell "L2 · Foundational"
        - cell "2 / 5"
        - cell "Insufficient data"
        - cell "Insufficient data"
  - text: Employee Competency View Active
  - paragraph: Internal governance metrics (Approval ID, Validation status, Trend Ratio, and Market JD Frequency) are restricted for standard employee profiles. Switch to HR / Admin view above to review administrative evidence and approval auditing.
  - heading "Market Evidence Metadata" [level=2]
  - link "Manage market data →":
    - /url: /market-data
  - term: "Unique relevant postings:"
  - definition: "0"
  - term: "Sub-period postings (P1 / P2):"
  - definition: 0 / 0
  - term: "Sources:"
  - definition: None supplied
  - term: "Calculation method:"
  - definition: Skill Trend (%) = (Number of unique original job descriptions for the selected role that explicitly mention the skill / Total number of unique original job descriptions collected for that role) × 100
  - term: "Important Alerts & Limitations:"
  - definition:
    - list:
      - listitem: No market job-posting dataset supplied for this role, industry, geography, and observation window.
  - heading "Validation & Review Report" [level=2]
  - heading "Assumptions" [level=3]
  - list:
    - listitem: "Proficiency scale: 1 Awareness, 2 Foundational, 3 Competent, 4 Advanced, 5 Expert."
    - listitem: Role 'SEO Analyst' was not found in the verified knowledge base; skills are LLM-proposed and require human review.
    - listitem: Applied the documented 5-level proficiency scale (1 Awareness to 5 Expert).
    - listitem: Only role-specific source competencies are included. Generic LSRW and aptitude are not automatically added.
  - heading "Important Warnings" [level=3]
  - list:
    - listitem: One or more skills have 'Insufficient data' for Skill Trend / Market Frequency because verified job-posting volume is below threshold.
  - heading "Generated Suggestions Requiring Review (18)" [level=3]
  - list:
    - listitem: "On-Page SEO (SKL-001): Requirement requires SME/HR review; supporting evidence does not constitute approval."
    - listitem: "Off-Page SEO (SKL-002): Requirement requires SME/HR review; supporting evidence does not constitute approval."
    - listitem: "Keyword Research (SKL-003): Requirement requires SME/HR review; supporting evidence does not constitute approval."
    - listitem: "Backlink Building (SKL-004): Requirement requires SME/HR review; supporting evidence does not constitute approval."
    - listitem: "Technical SEO (SKL-005): Requirement requires SME/HR review; supporting evidence does not constitute approval."
    - listitem: "Domain Analysis (SKL-006): Requirement requires SME/HR review; supporting evidence does not constitute approval."
    - listitem: "Competitor Analysis (SKL-007): Requirement requires SME/HR review; supporting evidence does not constitute approval."
    - listitem: "SERP Analysis (SKL-008): Requirement requires SME/HR review; supporting evidence does not constitute approval."
    - listitem: "SEO Content Optimization (SKL-009): Requirement requires SME/HR review; supporting evidence does not constitute approval."
    - listitem: "Google Search Console (SKL-010): Requirement requires SME/HR review; supporting evidence does not constitute approval."
    - listitem: "Google Analytics 4 (SKL-011): Requirement requires SME/HR review; supporting evidence does not constitute approval."
    - listitem: "Ahrefs (SKL-012): Requirement requires SME/HR review; supporting evidence does not constitute approval."
    - listitem: "SEMrush (SKL-013): Requirement requires SME/HR review; supporting evidence does not constitute approval."
    - listitem: "Ubersuggest (SKL-014): Requirement requires SME/HR review; supporting evidence does not constitute approval."
    - listitem: "WordPress (SKL-015): Requirement requires SME/HR review; supporting evidence does not constitute approval."
    - listitem: "Website Audit (SKL-016): Requirement requires SME/HR review; supporting evidence does not constitute approval."
    - listitem: "Link Building Strategy (SKL-017): Requirement requires SME/HR review; supporting evidence does not constitute approval."
    - listitem: "SEO Reporting (SKL-018): Requirement requires SME/HR review; supporting evidence does not constitute approval."
```

# Test source

```ts
  1   | import { expect, test } from "@playwright/test";
  2   | 
  3   | test("signup, generate unmapped LLM role, resolve ambiguous KB role", async ({ page }) => {
  4   |   test.slow();
  5   |   const uniqueEmail = `e2e-${Date.now()}@example.com`;
  6   | 
  7   |   // 1. Signup flow
  8   |   await page.goto("/signup");
  9   |   await page.getByLabel("Full name").fill("E2E Tester");
  10  |   await page.getByLabel("Email address").fill(uniqueEmail);
  11  |   await page.getByLabel("Password (minimum 8 characters)").fill("strongpass123");
  12  |   await expect(page.getByText(/^Strength:\s+(Good|Fair|Strong)/)).toBeVisible();
  13  |   await page.getByLabel("Confirm password").fill("strongpass123");
  14  |   await page.getByRole("button", { name: "Create account" }).click();
  15  | 
  16  |   await expect(page).toHaveURL("/");
  17  |   await expect(page.getByText("E2E Tester")).toBeVisible();
  18  |   await expect(page.getByRole("link", { name: "Role Skill Framework", exact: true })).toBeVisible();
  19  |   await expect(page.getByRole("navigation", { name: "Primary navigation" })).toBeVisible();
  20  |   await expect(page.locator("canvas")).toHaveCount(0);
  21  | 
  22  |   // 1b. Verify Dark mode neutral background, elevated dark cards, white input text, and theme customizer
  23  |   await page.getByRole("button", { name: /Switch to dark theme/i }).click();
  24  |   await expect(page.locator("html")).toHaveClass(/dark/);
  25  |   await expect(page.getByLabel("Job Role", { exact: true })).toHaveCSS("color", "rgb(250, 250, 250)");
  26  |   await expect(page.locator("body")).toHaveCSS("background-color", "rgb(13, 22, 42)");
  27  |   await expect(page.locator("#framework-builder")).toHaveCSS(
  28  |     "background-color",
  29  |     "rgb(23, 33, 57)",
  30  |   );
  31  | 
  32  |   const quickBtn = page.getByRole("button", { name: "Fresher Java Developer" });
  33  |   await quickBtn.hover();
  34  |   await expect(quickBtn).toHaveCSS("color", /rgb\((147, 197, 253|228, 228, 231|250, 250, 250)\)/);
  35  | 
  36  |   await page.getByRole("button", { name: /Switch to light theme/i }).click();
  37  |   await expect(page.locator("html")).not.toHaveClass(/dark/);
  38  | 
  39  |   await page.getByRole("button", { name: "Customize theme" }).click();
  40  |   const themeDialog = page.getByRole("dialog", { name: "Theme customizer" });
  41  |   await expect(themeDialog).toBeVisible();
  42  |   // Verify Surface Tone (obsidian, paper, mist, sand) and Corners (soft, crisp) buttons have zero bounding-box overlap
  43  |   const overlapCount = await themeDialog.evaluate((dlg) => {
  44  |     const labels = ["obsidian", "paper", "mist", "sand", "soft", "crisp"];
  45  |     const boxes = Array.from(dlg.querySelectorAll("button"))
  46  |       .filter((b) => labels.includes((b.textContent || "").trim().toLowerCase()))
  47  |       .map((b) => b.getBoundingClientRect());
  48  |     let overlaps = 0;
  49  |     for (let i = 0; i < boxes.length; i++) {
  50  |       for (let j = i + 1; j < boxes.length; j++) {
  51  |         const a = boxes[i];
  52  |         const b = boxes[j];
  53  |         if (a.left < b.right && a.right > b.left && a.top < b.bottom && a.bottom > b.top) {
  54  |           overlaps++;
  55  |         }
  56  |       }
  57  |     }
  58  |     return { count: boxes.length, overlaps };
  59  |   });
  60  |   expect(overlapCount.count).toBe(6);
  61  |   expect(overlapCount.overlaps).toBe(0);
  62  |   await page.getByRole("button", { name: "Royal Blue" }).click();
  63  |   await page.getByRole("button", { name: "Done" }).click();
  64  | 
  65  |   // 1c. Synonym/abbreviation search ("JR" -> Junior roles) & Quick Use Cases magnetic buttons
  66  |   await expect(page.getByRole("button", { name: "Career Planning: Full Stack → Lead Architect" })).toBeVisible();
  67  |   await expect(page.getByRole("button", { name: "Career Planning: Junior → Senior Data Scientist" })).toBeVisible();
  68  |   await expect(page.getByRole("button", { name: "Fresher Java Developer" })).toBeVisible();
  69  |   await expect(page.getByRole("button", { name: "Audit Org Gaps" })).toBeVisible();
  70  |   await page.getByLabel("Job Role", { exact: true }).fill("JR");
  71  |   await expect(page.getByText("Junior Java Developer")).toBeVisible();
  72  |   await expect(page.getByText("Jr Python Developer")).toBeVisible();
  73  |   await expect(page.getByText("Junior Software Engineer")).toBeVisible();
  74  |   await expect(page.getByText("Junior Data Analyst")).toBeVisible();
  75  | 
  76  |   // 1d. Non-IT role suggestions including typos & abbreviations
  77  |   const matchRegion = page.getByRole("region", { name: "Expanded keyword search matches" });
  78  |   await page.getByLabel("Job Role", { exact: true }).fill("wheel alaignment");
  79  |   await expect(matchRegion.getByText("Wheel Alignment Technician", { exact: true })).toBeVisible();
  80  |   await page.getByLabel("Job Role", { exact: true }).fill("managing dir");
  81  |   await expect(matchRegion.getByText("Managing Director", { exact: true })).toBeVisible();
  82  |   await page.getByLabel("Job Role", { exact: true }).fill("cnc");
  83  |   await expect(matchRegion.getByText("CNC Machine Operator", { exact: true })).toBeVisible();
  84  |   await page.getByLabel("Job Role", { exact: true }).fill("video editor");
  85  |   await expect(matchRegion.getByText("Video Editor", { exact: true })).toBeVisible();
  86  | 
  87  |   // 2. Generate two-layer Fresher framework for SEO Analyst (verified role-specific + 16 Common Foundational + JD evidence)
  88  |   await page.getByRole("button", { name: /Fresher Pathway/i }).click();
  89  |   await page.getByLabel("Job Role", { exact: true }).fill("SEO Analyst");
  90  |   await page.getByRole("button", { name: "Generate Framework" }).click();
  91  | 
  92  |   await expect(page).toHaveURL(/\/frameworks\/TEMP-FW-/);
  93  |   await expect(page.getByRole("heading", { name: "SEO Analyst" })).toBeVisible();
> 94  |   await expect(page.getByText(/16 Common Foundational/)).toBeVisible();
      |                                                          ^ Error: expect(locator).toBeVisible() failed
  95  | 
  96  |   // Verify Career Planning & Seniority Progression Roadmap on the framework
  97  |   const careerSection = page.getByRole("region", { name: "Career Planning & Seniority Progression Roadmap" });
  98  |   await expect(careerSection).toBeVisible();
  99  |   await expect(careerSection.getByText("Career Planning Use Case")).toBeVisible();
  100 |   await expect(careerSection.getByText("4-Tier Seniority Horizon")).toBeVisible();
  101 | 
  102 |   // Verify Employee view restricts internal governance metrics: Approval ID, Validation, Trend Ratio, Market Frequency
  103 |   const employeeHeaders = await page.locator("thead th").allTextContents();
  104 |   expect(employeeHeaders).not.toContain("Approval ID");
  105 |   expect(employeeHeaders).not.toContain("Validation");
  106 |   expect(employeeHeaders).not.toContain("Trend Ratio");
  107 |   expect(employeeHeaders).not.toContain("Market Frequency");
  108 |   await expect(page.getByText(/Internal metrics restricted/i)).toBeVisible();
  109 | 
  110 |   // Switch to HR / Admin view to verify full standardized 18 columns and approval workflow
  111 |   await page.getByRole("button", { name: "HR / Admin View" }).click();
  112 |   const headers = await page.locator("thead th").allTextContents();
  113 |   expect(headers).toEqual([
  114 |     "Pixel ID",
  115 |     "Role Name",
  116 |     "Domain",
  117 |     "Industry",
  118 |     "Approval ID",
  119 |     "Skill ID",
  120 |     "Skill Name",
  121 |     "Skill Nature",
  122 |     "Tools & Key Utilities",
  123 |     "Practice / Workflow",
  124 |     "Skill Category",
  125 |     "Skill Type",
  126 |     "Required Level",
  127 |     "Required Proficiency",
  128 |     "Importance",
  129 |     "Skill Trend",
  130 |     "Trend Ratio",
  131 |     "Market Frequency",
  132 |     "Confidence Score",
  133 |     "Validation",
  134 |   ]);
  135 |   await expect(page.locator("tbody").getByText("On-Page SEO", { exact: true })).toBeVisible();
  136 |   await expect(page.locator("tbody").getByText("Active Directory")).toHaveCount(0);
  137 |   await expect(page.locator("tbody").getByText("COM-001", { exact: true })).toBeVisible();
  138 |   await expect(page.locator("tbody").getByText("Common Foundational").first()).toBeVisible();
  139 |   await expect(page.locator("tbody").getByText("Role-Specific").first()).toBeVisible();
  140 |   await expect(page.locator("tbody").getByText("Pending approval").first()).toBeVisible();
  141 |   await expect(page.locator("tbody").getByText("Insufficient data")).toHaveCount(0);
  142 | 
  143 |   // Verify rich hover card on Required Level
  144 |   const firstRow = page.locator("tbody tr").first();
  145 |   await firstRow.locator(".group\\/req").hover();
  146 |   await expect(firstRow.getByText(/L1 · Foundation Required/i)).toBeVisible();
  147 |   await expect(firstRow.getByText("Supervision / Autonomy:")).toBeVisible();
  148 | 
  149 |   // Filter table by Skill Type = Common Foundational
  150 |   await page.getByLabel("Skill Type").selectOption("Common Foundational");
  151 |   await expect(page.getByText(/Showing 16 of /)).toBeVisible();
  152 |   await page.getByRole("button", { name: "Clear table filters" }).click();
  153 | 
  154 |   // 3. Navigate back and test ambiguity clarification for Backend Developer
  155 |   await page.getByRole("link", { name: /Search another role/i }).click();
  156 |   await expect(page).toHaveURL("/");
  157 |   await page.getByLabel("Job Role", { exact: true }).fill("Backend Developer");
  158 |   await page.getByRole("button", { name: "Generate Framework" }).click();
  159 | 
  160 |   await expect(page.getByText("Clarification needed")).toBeVisible();
  161 |   await page
  162 |     .getByRole("region", { name: "Role context clarification" })
  163 |     .getByRole("button", { name: /Information Technology Services/i })
  164 |     .click();
  165 | 
  166 |   await expect(page).toHaveURL(/\/frameworks\/FW-/);
  167 |   await expect(page.getByRole("heading", { name: "Backend Developer" })).toBeVisible();
  168 |   await expect(page.getByText("By Role Skill Framework")).toBeVisible();
  169 | 
  170 |   // 4. Filter the framework table by skill name
  171 |   await page.getByLabel("Filter Skill / Pixel ID").fill("REST API");
  172 |   await expect(page.getByText(/Showing 1 of /)).toBeVisible();
  173 |   await page.getByRole("button", { name: "Clear table filters" }).click();
  174 | 
  175 |   // 5. Verify Global Sources & Admin Portal are hidden for regular user and Market Data is read-only
  176 |   await expect(page.getByRole("link", { name: "Global Sources", exact: true })).toHaveCount(0);
  177 |   await expect(page.getByRole("link", { name: "Admin Portal", exact: true })).toHaveCount(0);
  178 | 
  179 |   await page.getByRole("link", { name: "Market Data", exact: true }).click();
  180 |   await expect(page).toHaveURL("/market-data");
  181 |   await expect(page.getByRole("heading", { name: "Market Job-Posting Datasets" })).toBeVisible();
  182 |   await expect(page.getByText(/restricted to Super Admin/i)).toBeVisible();
  183 | 
  184 |   // 6. Sign in as Super Admin and verify Global Sources + CSV upload access
  185 |   await page.getByRole("button", { name: "Sign out" }).click();
  186 |   await page.goto("/login");
  187 |   await page.getByLabel("Email address").fill("platform@rsf.local");
  188 |   await page.getByLabel("Password").fill("demo-password-123");
  189 |   await page.getByRole("button", { name: "Sign in" }).click();
  190 |   await expect(page).toHaveURL("/");
  191 |   await expect(page.getByRole("link", { name: "Global Sources", exact: true })).toBeVisible();
  192 |   await expect(page.getByRole("link", { name: "Admin Portal", exact: true })).toBeVisible();
  193 | 
  194 |   await page.getByRole("link", { name: "Market Data", exact: true }).click();
```