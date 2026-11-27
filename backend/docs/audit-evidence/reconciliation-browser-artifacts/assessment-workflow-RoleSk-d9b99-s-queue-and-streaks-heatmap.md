# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: assessment-workflow.spec.ts >> RoleSkillMap v0.5.0 Assessment & Learning Browser Workflows >> Employee signs in, views assessments portal, tasks queue, and streaks heatmap
- Location: e2e/assessment-workflow.spec.ts:4:3

# Error details

```
Test timeout of 60000ms exceeded.
```

```
Error: expect(locator).toBeVisible() failed

Locator: getByRole('heading', { name: /Formal Skill Assessments/i })
Expected: visible
Error: element(s) not found

Call log:
  - Expect "toBeVisible" getByRole('heading', { name: /Formal Skill Assessments/i }) with timeout 15000ms
  - waiting for getByRole('heading', { name: /Formal Skill Assessments/i })
  - Test timeout of 60000ms exceeded.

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
  - paragraph: Sign in to view your formal assessments and skill verifications.
  - link "Sign In":
    - /url: /login
```

# Test source

```ts
  1   | import { expect, test } from "@playwright/test";
  2   | 
  3   | test.describe("RoleSkillMap v0.5.0 Assessment & Learning Browser Workflows", () => {
  4   |   test("Employee signs in, views assessments portal, tasks queue, and streaks heatmap", async ({ page }) => {
  5   |     // 1. Sign in as employee Rahul Sharma
  6   |     await page.goto("/login");
  7   |     await page.getByLabel("Email address").fill("emp.finedge@rsf.local");
  8   |     await page.getByLabel("Password").fill("demo-password-123");
  9   |     await page.getByRole("button", { name: "Sign in" }).click();
  10  | 
  11  |     await expect(page).toHaveURL(/.*\/assessments/);
  12  |     await expect(page.getByText("Rahul Sharma (Demo)").first()).toBeVisible();
  13  | 
  14  |     // 2. Navigate to Assessment Portal
  15  |     await page.goto("/assessments");
> 16  |     await expect(page.getByRole("heading", { name: /Formal Skill Assessments/i })).toBeVisible();
      |                                                                                    ^ Error: expect(locator).toBeVisible() failed
  17  |     await expect(page.getByRole("button", { name: /^Assigned to Me/i })).toBeVisible();
  18  |     await expect(page.getByRole("button", { name: /^Assessment Catalog/i })).toBeVisible();
  19  |     await expect(page.getByRole("button", { name: /^Scheduled Windows/i })).toBeVisible();
  20  | 
  21  |     // Switch to Assessment Catalog
  22  |     await page.getByRole("button", { name: /^Assessment Catalog/i }).click();
  23  |     await expect(page.getByText(/Showing \d+ official assessments/i)).toBeVisible();
  24  | 
  25  |     // 3. Navigate to Daily Learning Task Queue
  26  |     await page.goto("/learning/tasks");
  27  |     await expect(page.getByRole("heading", { name: "Daily Learning Tasks" })).toBeVisible();
  28  |     await expect(page.getByText("Actionable micro-learning tasks generated from your active career roadmap")).toBeVisible();
  29  |     await expect(page.getByRole("button", { name: "all" })).toBeVisible();
  30  |     await expect(page.getByRole("button", { name: "today" })).toBeVisible();
  31  |     await expect(page.getByRole("button", { name: "completed" })).toBeVisible();
  32  |     await expect(page.getByText("Scheduled Today")).toBeVisible();
  33  |     await expect(page.getByText("Study Time (Est / Done)")).toBeVisible();
  34  | 
  35  |     // 4. Navigate to Learning Streaks Dashboard
  36  |     await page.goto("/learning/streaks");
  37  |     await expect(page.getByRole("heading", { name: /Learning Activity & Streak Dashboard/i })).toBeVisible();
  38  |     await expect(page.getByText("365-Day Learning Heatmap")).toBeVisible();
  39  |     await expect(page.getByText("Milestone Credentials & Badges")).toBeVisible();
  40  |     await expect(page.getByText(/Current Streak/i)).toBeVisible();
  41  |     await expect(page.getByText(/Total Learning Hours/i)).toBeVisible();
  42  |   });
  43  | 
  44  |   test("Manager signs in, views direct reports, career readiness and pending evaluations", async ({ page }) => {
  45  |     // 1. Sign in as manager FinEdge Manager
  46  |     await page.goto("/login");
  47  |     await page.getByLabel("Email address").fill("mgr.finedge@rsf.local");
  48  |     await page.getByLabel("Password").fill("demo-password-123");
  49  |     await page.getByRole("button", { name: "Sign in" }).click();
  50  | 
  51  |     await expect(page).toHaveURL(/.*\/manager/);
  52  |     await expect(page.getByText("FinEdge Manager (Demo)").first()).toBeVisible();
  53  | 
  54  |     // 2. Navigate to Manager Dashboard
  55  |     await page.goto("/manager");
  56  |     await expect(page.getByRole("heading", { name: /Manager Workforce Dashboard/i })).toBeVisible();
  57  |     await expect(page.getByText("Direct Reports")).toBeVisible();
  58  |     await expect(page.getByText("Team Avg Readiness")).toBeVisible();
  59  |     await expect(page.getByText("Job-Ready for Promotion")).toBeVisible();
  60  |     await expect(page.getByText("Team Member Career Readiness Cards")).toBeVisible();
  61  |     await expect(page.getByText("Rahul Sharma (Demo)")).toBeVisible();
  62  |     await expect(page.getByText("Priya Nair (Demo)")).toBeVisible();
  63  |   });
  64  | 
  65  |   test("End-to-end Assessment Attempt, auto-grading and results verification", async ({ page }) => {
  66  |     test.slow();
  67  |     // 1. Sign in as employee
  68  |     await page.goto("/login");
  69  |     await page.getByLabel("Email address").fill("emp.finedge@rsf.local");
  70  |     await page.getByLabel("Password").fill("demo-password-123");
  71  |     await page.getByRole("button", { name: "Sign in" }).click();
  72  | 
  73  |     await expect(page).toHaveURL(/.*\/assessments/);
  74  |     await expect(page.getByText("Rahul Sharma (Demo)").first()).toBeVisible();
  75  | 
  76  |     // 2. Open assessments portal
  77  |     await page.goto("/assessments");
  78  |     await expect(page.getByRole("heading", { name: /Formal Skill Assessments/i })).toBeVisible();
  79  | 
  80  |     // Look for Start Assessment or Continue button on Assigned to Me tab
  81  |     const startBtns = page.getByRole("button", { name: /Start Assessment|Take Assessment|Continue Attempt/i });
  82  |     await expect(startBtns.first()).toBeVisible();
  83  |     await startBtns.first().click();
  84  | 
  85  |     // Verify navigating to exam session
  86  |     await expect(page).toHaveURL(/\/assessments\/[A-Z0-9_-]+/i);
  87  |     await expect(page.getByText(/Question \d+ of \d+/i)).toBeVisible();
  88  |     await expect(page.getByText(/Worth:/i)).toBeVisible();
  89  | 
  90  |     // Answer Question 1 (single choice)
  91  |     const havingOption = page.getByRole("button", { name: /HAVING/i });
  92  |     if (await havingOption.isVisible()) {
  93  |       await havingOption.click();
  94  |     }
  95  | 
  96  |     // Go to next question or review
  97  |     const nextBtn = page.getByRole("button", { name: "Next Question" });
  98  |     if (await nextBtn.isVisible()) {
  99  |       await nextBtn.click();
  100 | 
  101 |       // Answer Question 2 (multiple choice)
  102 |       const resampleOption = page.getByRole("button", { name: /resample/i });
  103 |       if (await resampleOption.isVisible()) {
  104 |         await resampleOption.click();
  105 |       }
  106 |     }
  107 | 
  108 |     // Click Review & Submit
  109 |     const reviewBtn = page.getByRole("button", { name: "Review & Submit" });
  110 |     await reviewBtn.click();
  111 | 
  112 |     // Click Confirm Submission in confirmation modal
  113 |     const confirmBtn = page.getByRole("button", { name: "Confirm Submission" });
  114 |     await expect(confirmBtn).toBeVisible();
  115 |     await confirmBtn.click();
  116 | 
```