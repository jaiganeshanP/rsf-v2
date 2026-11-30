import { expect, test } from "@playwright/test";

test.describe("RoleSkillMap v0.5.0 Assessment & Learning Browser Workflows", () => {
  test("Employee signs in, views assessments portal, tasks queue, and streaks heatmap", async ({ page }) => {
    // 1. Sign in as employee Rahul Sharma
    await page.goto("/login");
    await page.getByLabel("Email address").fill("emp.finedge@rsf.local");
    await page.getByLabel("Password").fill("demo-password-123");
    await page.getByRole("button", { name: "Sign in" }).click();

    await expect(page).toHaveURL(/.*\/assessments/);
    await expect(page.getByText("Rahul Sharma (Demo)").first()).toBeVisible();

    // 2. Navigate to Assessment Portal
    await page.goto("/assessments");
    await expect(page.getByRole("heading", { name: /Formal Skill Assessments/i })).toBeVisible();
    await expect(page.getByRole("button", { name: /^Assigned to Me/i })).toBeVisible();
    await expect(page.getByRole("button", { name: /^Assessment Catalog/i })).toBeVisible();
    await expect(page.getByRole("button", { name: /^Scheduled Windows/i })).toBeVisible();

    // Switch to Assessment Catalog
    await page.getByRole("button", { name: /^Assessment Catalog/i }).click();
    await expect(page.getByText(/Showing \d+ official assessments/i)).toBeVisible();

    // 3. Navigate to Daily Learning Task Queue
    await page.goto("/learning/tasks");
    await expect(page.getByRole("heading", { name: "Daily Learning Tasks" })).toBeVisible();
    await expect(page.getByText("Actionable micro-learning tasks generated from your active career roadmap")).toBeVisible();
    await expect(page.getByRole("button", { name: "all", exact: true })).toBeVisible();
    await expect(page.getByRole("button", { name: "today" })).toBeVisible();
    await expect(page.getByRole("button", { name: "completed" })).toBeVisible();
    await expect(page.getByText("Scheduled Today")).toBeVisible();
    await expect(page.getByText("Study Time (Est / Done)")).toBeVisible();

    // 4. Verify no streak widget is in header
    await expect(page.locator("#tour-header-streak")).toHaveCount(0);
  });

  test("Manager signs in, views direct reports, career readiness and pending evaluations", async ({ page }) => {
    // 1. Sign in as manager FinEdge Manager
    await page.goto("/login");
    await page.getByLabel("Email address").fill("mgr.finedge@rsf.local");
    await page.getByLabel("Password").fill("demo-password-123");
    await page.getByRole("button", { name: "Sign in" }).click();

    await expect(page).toHaveURL(/.*\/manager/);
    await expect(page.getByText("FinEdge Manager (Demo)").first()).toBeVisible();

    // 2. Navigate to Manager Dashboard
    await page.goto("/manager");
    await expect(page.getByRole("heading", { name: /Team Management Workspace|Manager Workforce Dashboard/i })).toBeVisible();
    await expect(page.getByText("Direct Reports").first()).toBeVisible();
    await expect(page.getByText("Direct-Report Skill Matrix")).toBeVisible();
    await expect(page.getByText("Rahul Sharma (Demo)").first()).toBeVisible();
    await expect(page.getByText("Priya Nair (Demo)").first()).toBeVisible();
  });

  test("End-to-end Assessment Attempt, auto-grading and results verification", async ({ page }) => {
    test.slow();
    // 1. Sign in as employee
    await page.goto("/login");
    await page.getByLabel("Email address").fill("emp.finedge@rsf.local");
    await page.getByLabel("Password").fill("demo-password-123");
    await page.getByRole("button", { name: "Sign in" }).click();

    await expect(page).toHaveURL(/.*\/assessments/);
    await expect(page.getByText("Rahul Sharma (Demo)").first()).toBeVisible();

    // 2. Open assessments portal
    await page.goto("/assessments");
    await expect(page.getByRole("heading", { name: /Formal Skill Assessments/i })).toBeVisible();

    // Switch to Assessment Catalog where Financial Data Analytics Certification Exam is listed
    const catalogTab = page.getByRole("button", { name: /Assessment Catalog/i });
    if (await catalogTab.isVisible()) {
      await catalogTab.click();
    }
    const examHeading = page.getByRole("heading", { name: "Financial Data Analytics Certification Exam" });
    await expect(examHeading).toBeVisible();
    const startBtn = examHeading.locator("xpath=ancestor::div[contains(@class, 'p-5')][1]").getByRole("button", { name: "Start Attempt" });
    await expect(startBtn).toBeVisible();
    await startBtn.click();

    // Verify navigating to exam session
    await expect(page).toHaveURL(/\/assessments\/[A-Z0-9_-]+/i);
    await expect(page.getByText(/Question \d+ of \d+/i)).toBeVisible();
    await expect(page.getByText(/Worth:/i)).toBeVisible();

    // Answer Question 1 (single choice)
    const havingOption = page.locator("label", { hasText: /HAVING/i }).first();
    if (await havingOption.isVisible()) {
      await havingOption.click();
    }

    // Go to next question or review
    const nextBtn = page.getByRole("button", { name: "Next Question" });
    if (await nextBtn.isVisible()) {
      await nextBtn.click();

      // Answer Question 2 (multiple choice)
      const resampleOption = page.locator("label", { hasText: /resample/i }).first();
      if (await resampleOption.isVisible()) {
        await resampleOption.click();
      }
    }

    // Click Review & Submit or Submit Assessment
    const reviewBtn = page.getByRole("button", { name: /Submit Assessment|Review & Submit/i }).first();
    await reviewBtn.click();

    // Click Confirm Submission in confirmation modal
    const confirmBtn = page.getByRole("button", { name: /Confirm Submission/i });
    await expect(confirmBtn).toBeVisible();
    await confirmBtn.click();

    // Verify redirect to results page
    await expect(page).toHaveURL(/\/assessments\/[A-Z0-9_-]+\/result/i);
    await expect(page.getByText("Official Evaluation Transcript")).toBeVisible();
    await expect(page.getByText("Achieved Score")).toBeVisible();
    await expect(page.getByText("Anti-Degradation Active")).toBeVisible();
  });
});
