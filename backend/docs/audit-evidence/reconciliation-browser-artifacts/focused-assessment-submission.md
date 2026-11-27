# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: assessment-workflow.spec.ts >> RoleSkillMap v0.5.0 Assessment & Learning Browser Workflows >> End-to-end Assessment Attempt, auto-grading and results verification
- Location: e2e/assessment-workflow.spec.ts:65:3

# Error details

```
Error: expect(page).toHaveURL(expected) failed

Expected pattern: /\/assessments\/[A-Z0-9_-]+\/result/i
Received string:  "http://127.0.0.1:18384/assessments/ATT-C7AFD71D09"
Timeout: 15000ms

Call log:
  - Expect "toHaveURL" with timeout 15000ms
    33 × locator resolved to <html lang="en">…</html>
       - unexpected value "http://127.0.0.1:18384/assessments/ATT-C7AFD71D09"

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
    - button "Assessments"
  - button "Start tutorial tour": Tour
  - button "Switch to dark theme"
  - button "Customize theme"
  - link "0 day learning streak":
    - /url: /learning/streaks
    - text: 0 days
  - text: Rahul Sharma (Demo)
  - button "Sign out"
- alert
- complementary "Application sidebar":
  - button "Collapse sidebar" [expanded]: Navigation
  - navigation "Role navigation":
    - link "Assessments":
      - /url: /assessments
    - link "Skill evidence":
      - /url: /learning/validation
    - link "Learning tasks":
      - /url: /learning/tasks
    - link "Learning streaks":
      - /url: /learning/streaks
    - link "Career mobility":
      - /url: /mobility
- main:
  - link:
    - /url: /assessments
  - text: "UID: ATT-C7AFD71D09"
  - heading "Financial Data Analytics Certification Exam" [level=1]
  - text: "Time Left: 00:00"
  - button "Submit Assessment"
  - text: Questions Navigator 0 / 2 answered
  - button "1"
  - button "2"
  - text: "Current Question Answered Unanswered Question 2 of 2 MULTIPLE CHOICE Worth:"
  - strong: 5 points
  - paragraph: "Select all valid Pandas methods for aggregating financial timeseries data:"
  - paragraph: Select all correct answers
  - checkbox "A resample"
  - text: A resample
  - checkbox "B groupby"
  - text: B groupby
  - checkbox "C pivot_table"
  - text: C pivot_table
  - checkbox "D truncate_all"
  - text: D truncate_all
  - button "Previous"
  - button "Review & Submit"
```

# Test source

```ts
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
  117 |     // Verify redirect to results page
> 118 |     await expect(page).toHaveURL(/\/assessments\/[A-Z0-9_-]+\/result/i);
      |                        ^ Error: expect(page).toHaveURL(expected) failed
  119 |     await expect(page.getByText("Official Evaluation Transcript")).toBeVisible();
  120 |     await expect(page.getByText("Achieved Score")).toBeVisible();
  121 |     await expect(page.getByText("Anti-Degradation Active")).toBeVisible();
  122 |   });
  123 | });
  124 | 
```