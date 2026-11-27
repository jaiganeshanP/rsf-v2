# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: role-abbreviation-canonical.spec.ts >> RoleSkillMap Smart Role Abbreviation & Canonical Title Resolution >> CFO expansion, PM ambiguity clarification, and Auditor specialization workflows
- Location: e2e/role-abbreviation-canonical.spec.ts:4:3

# Error details

```
Error: expect(locator).toBeVisible() failed

Locator: getByText(/Recognized Abbreviation:.*CFO.*Chief Financial Officer/i)
Expected: visible
Timeout: 10000ms
Error: element(s) not found

Call log:
  - Expect "toBeVisible" getByText(/Recognized Abbreviation:.*CFO.*Chief Financial Officer/i) with timeout 10000ms
  - waiting for getByText(/Recognized Abbreviation:.*CFO.*Chief Financial Officer/i)

```

```yaml
- banner:
  - link "Role Skill Framework":
    - /url: /
    - img
    - text: ROLESKILL FRAMEWORK Enterprise AI Competency & Market Intelligence
  - navigation "Primary navigation":
    - link "Role Generator":
      - /url: /
    - link "Market Data":
      - /url: /market-data
    - link "Organization Portal":
      - /url: /org
    - link "Career Mobility":
      - /url: /mobility
  - button "Start tutorial tour": Tour
  - button "Switch to dark theme"
  - button "Customize theme"
  - link "Sign in":
    - /url: /login
- main:
  - text: roleskill/generator
  - heading "Market insights" [level=3]
  - paragraph: Market measures are shown only when supported by permitted, non-synthetic job descriptions for the selected role and period.
  - button "Start Role Matching":
    - text: Start Role Matching
    - img
  - paragraph: Select a role to inspect its requirements, source evidence and any calculated market trends.
  - group "Experience level pathways":
    - button "Fresher Pathway Guided execution Calibrates role-specific knowledge and practical tasks to entry-level work. Communication competencies require role context.":
      - text: Fresher Pathway Guided execution
      - paragraph: Calibrates role-specific knowledge and practical tasks to entry-level work. Communication competencies require role context.
    - button "Experienced Professional Pathway Seniority-Scaled Generates Role-Specific skills calibrated to Mid-Level, Senior, or Lead seniority.":
      - text: Experienced Professional Pathway Seniority-Scaled
      - paragraph: Generates Role-Specific skills calibrated to Mid-Level, Senior, or Lead seniority.
  - text: Job Role
  - combobox "Job Role": CFO
  - button "Generate Framework"
  - text: "Quick fill:"
  - button "CFO"
  - button "PM"
  - button "Auditor"
  - button "SEO Analyst"
  - button "Windows Administrator"
  - button "Linux Administrator"
  - button "Java Developer"
  - button "Data Analyst"
  - button "Financial Data Analyst"
  - button "Backend Developer"
  - button "Video Editor"
  - button "CNC Machine Operator"
  - button "Wheel Alignment Technician"
  - button "Managing Director"
  - heading "Dynamic Domain → Role → Technology Stack Hierarchy (18 IT Domains)" [level=2]
  - text: 1. IT Domain
  - combobox "1. IT Domain":
    - option "All Domains (or pick one of 18 IT Domains)" [selected]
  - text: 2. Job Role in Domain
  - combobox "2. Job Role in Domain":
    - option "Select Role…" [selected]
  - heading "Context & Market Trend Filters" [level=2]
  - text: Domain
  - combobox "Domain"
  - text: Industry
  - combobox "Industry"
  - text: Geography
  - combobox "Geography": Global
  - text: Window Start
  - textbox "Window Start": 2025-11-01
  - text: Window End
  - textbox "Window End": 2026-10-31
  - text: Skill Trend
  - combobox "Skill Trend":
    - option "All trends" [selected]
    - option "Current"
    - option "Emerging"
    - option "Declining"
  - paragraph: Understand the work and its skills
  - heading "Build role and skill frameworks" [level=1]
  - paragraph: Explore role-specific requirements, compare validated skills and propose framework changes for authorised review.
  - button "TRY FOR FREE"
  - text: Published requirements, assessment evidence and review decisions remain separate and traceable.
  - region "Shortcuts and shorthand reference":
    - heading "Quick Presets & Workflows" [level=2]
    - paragraph: Pre-fill common role contexts or open market evidence and organization gap tools.
    - 'button "Career Planning: Full Stack → Lead Architect"'
    - 'button "Career Planning: Junior → Senior Data Scientist"'
    - button "Fresher Java Developer"
    - button "Senior Financial Analyst"
    - button "Audit Org Gaps"
    - button "Upload Job Postings"
    - paragraph: "Evidence policy: Competency frameworks are calibrated strictly against industry data; unmapped roles remain marked Pending Approval until reviewed by HR."
    - heading "Shorthand Lookup" [level=2]
    - paragraph: Select an abbreviation to populate the role search input.
    - button "CFO Chief Financial Officer (Finance)"
    - button "PM Project / Product / Program Manager"
    - button "Auditor Internal / External / Financial / IT Auditor"
    - button "SDE Software Development Engineer"
    - button "HRBP Human Resources Business Partner"
    - button "JR Junior / Jr / Associate"
    - button "SR Senior / Sr"
    - button "MD Managing Director / Dir"
- alert
```

# Test source

```ts
  1   | import { expect, test } from "@playwright/test";
  2   | 
  3   | test.describe("RoleSkillMap Smart Role Abbreviation & Canonical Title Resolution", () => {
  4   |   test("CFO expansion, PM ambiguity clarification, and Auditor specialization workflows", async ({
  5   |     page,
  6   |   }) => {
  7   |     test.slow();
  8   |     page.on("pageerror", (err) => console.log("CLIENT ERROR:", err));
  9   |     page.on("console", (msg) => {
  10  |       if (msg.type() === "error") console.log("BROWSER CONSOLE ERROR:", msg.text());
  11  |     });
  12  |     page.on("response", async (resp) => {
  13  |       if (resp.status() >= 400) {
  14  |         console.log("FAILED REQUEST:", resp.status(), resp.url());
  15  |         try {
  16  |           const body = await resp.text();
  17  |           console.log("FAILED BODY:", body);
  18  |         } catch {}
  19  |       }
  20  |     });
  21  | 
  22  |     // Dismiss tour modal permanently in this context
  23  |     await page.addInitScript(() => {
  24  |       try {
  25  |         localStorage.setItem("rsf_tour_dismissed", "true");
  26  |       } catch {}
  27  |     });
  28  | 
  29  |     // 1. Visit Home Page
  30  |     await page.goto("/");
  31  |     await expect(page.locator("#job-role-input")).toBeVisible();
  32  | 
  33  |     // 2. Test CFO: Abbreviation Recognition & Confirmation
  34  |     const roleInput = page.locator("#job-role-input");
  35  |     await roleInput.fill("CFO");
  36  | 
  37  |     // Confirmation card should appear for unambiguous abbreviation
> 38  |     await expect(page.getByText(/Recognized Abbreviation:.*CFO.*Chief Financial Officer/i)).toBeVisible({
      |                                                                                             ^ Error: expect(locator).toBeVisible() failed
  39  |       timeout: 10000,
  40  |     });
  41  |     await expect(page.getByText(/Classified under.*Finance & Accounting.*Executive/i)).toBeVisible();
  42  | 
  43  |     // Click confirm
  44  |     await page.getByRole("button", { name: /Confirm Chief Financial Officer/i }).click();
  45  | 
  46  |     // Generate framework
  47  |     await page.getByRole("button", { name: "Generate Framework" }).click();
  48  | 
  49  |     // Verify Framework Result Page
  50  |     await expect(page).toHaveURL(/\/frameworks\/(TEMP-)?FW-/, { timeout: 30000 });
  51  |     await expect(
  52  |       page.getByRole("heading", { name: /Chief Financial Officer/i })
  53  |     ).toBeVisible({ timeout: 15000 });
  54  |     await expect(page.getByText(/Taxonomy: CAN-FIN-CFO/i)).toBeVisible();
  55  |     await expect(page.getByText(/Domain: Finance & Accounting/i)).toBeVisible();
  56  |     await expect(page.getByText(/Seniority: Executive/i)).toBeVisible();
  57  |     await expect(page.getByText(/Search query:.*CFO/i)).toBeVisible();
  58  | 
  59  |     // Verify CSV & JSON export buttons
  60  |     await expect(page.getByRole("button", { name: "Export CSV" })).toBeVisible();
  61  |     await expect(page.getByRole("button", { name: "Export JSON" })).toBeVisible();
  62  | 
  63  |     // 3. Test PM: Ambiguity Clarification
  64  |     await page.goto("/");
  65  |     const roleInput2 = page.locator("#job-role-input");
  66  |     await roleInput2.fill("PM");
  67  | 
  68  |     // Clarification dialog should appear
  69  |     await expect(page.getByText(/Which role did you mean\?/i)).toBeVisible({ timeout: 10000 });
  70  |     await expect(page.getByRole("button", { name: /Project Manager \(PM\)/i }).first()).toBeVisible();
  71  |     await expect(page.getByRole("button", { name: /Product Manager \(PM\)/i }).first()).toBeVisible();
  72  |     await expect(page.getByRole("button", { name: /Program Manager \(PM\)/i }).first()).toBeVisible();
  73  | 
  74  |     // Click Project Manager candidate
  75  |     await page.getByRole("button", { name: /Project Manager \(PM\)/i }).first().click();
  76  | 
  77  |     // Generate framework for Project Manager
  78  |     const genBtn = page.getByRole("button", { name: "Generate Framework" });
  79  |     await expect(genBtn).toBeEnabled({ timeout: 10000 });
  80  |     await genBtn.click();
  81  |     await expect(page).toHaveURL(/\/frameworks\/(TEMP-)?FW-/, { timeout: 45000 });
  82  |     await expect(
  83  |       page.getByRole("heading", { name: /Project Manager/i })
  84  |     ).toBeVisible({ timeout: 15000 });
  85  |     await expect(page.getByText(/Taxonomy: CAN-PM-PROJ/i)).toBeVisible();
  86  | 
  87  |     // 4. Test Auditor: Specialization Selection
  88  |     await page.goto("/");
  89  |     const roleInput3 = page.locator("#job-role-input");
  90  |     await roleInput3.fill("Auditor");
  91  | 
  92  |     // Clarification for Auditor
  93  |     await expect(page.getByText(/Which role did you mean\?/i)).toBeVisible({ timeout: 10000 });
  94  |     await expect(page.getByRole("button", { name: /Internal Auditor/i }).first()).toBeVisible();
  95  |     await expect(page.getByRole("button", { name: /External Auditor/i }).first()).toBeVisible();
  96  |     await expect(page.getByRole("button", { name: /Financial Auditor/i }).first()).toBeVisible();
  97  |     await expect(page.getByRole("button", { name: /IT Auditor/i }).first()).toBeVisible();
  98  | 
  99  |     // Select IT Auditor candidate
  100 |     await page.getByRole("button", { name: /IT Auditor/i }).first().click();
  101 | 
  102 |     // Generate framework for IT Auditor
  103 |     await page.getByRole("button", { name: "Generate Framework" }).click();
  104 |     await expect(page).toHaveURL(/\/frameworks\/(TEMP-)?FW-/, { timeout: 30000 });
  105 |     await expect(
  106 |       page.getByRole("heading", { name: /IT Auditor/i })
  107 |     ).toBeVisible({ timeout: 15000 });
  108 |     await expect(page.getByText(/Taxonomy: CAN-AUD-IT/i)).toBeVisible();
  109 |     await expect(page.getByText(/Domain: Information Security & Risk Management/i)).toBeVisible();
  110 | 
  111 |     // 5. Test Typo tolerance: 'it audtor'
  112 |     await page.goto("/");
  113 |     const roleInput4 = page.locator("#job-role-input");
  114 |     await roleInput4.fill("it audtor");
  115 |     await expect(page.getByRole("button", { name: /Confirm IT Auditor/i }).first()).toBeVisible({
  116 |       timeout: 10000,
  117 |     });
  118 |   });
  119 | });
  120 | 
```