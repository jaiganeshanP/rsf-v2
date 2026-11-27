import { test, expect, type Page } from "@playwright/test";
import path from "path";

async function loginAs(page: Page, email: string, pass = "demo1234") {
  await page.context().clearCookies();
  await page.goto("/login");
  await page.evaluate(() => localStorage.clear());
  await page.reload();
  await page.getByLabel("Email address").fill(email);
  await page.getByLabel("Password", { exact: true }).fill(pass);
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await page.waitForURL(/.*\/(welcome|me|assessments|manager|intelligence)/, { timeout: 35000 });
}

test.describe("Final Connected Business Journey Acceptance Suite", () => {
  test.setTimeout(120_000);

  test("1. HR Normal Entry: Welcome Dashboard -> Role Explorer -> Action Hub -> Governed IJP Demand Check", async ({ page }) => {
    // 1. HR logs in via normal login page
    await loginAs(page, "hr@finedge.demo");
    await expect(page).toHaveURL(/.*\/welcome/);

    // 2. Navigate to Job Architecture / Roles
    await page.goto("/org/roles/R002");
    await page.waitForTimeout(1000);

    // Verify Strategic HR Action Buttons
    const findTalentBtn = page.getByRole("link", { name: /Find Talent/i });
    const addToPlanBtn = page.getByRole("link", { name: /Add to Plan/i });
    const createIjpBtn = page.getByRole("link", { name: /Create IJP/i });

    await expect(findTalentBtn).toBeVisible();
    await expect(addToPlanBtn).toBeVisible();
    await expect(createIjpBtn).toBeVisible();

    // Verify Create IJP links to Planning with demand parameters
    const ijpLinkHref = await createIjpBtn.getAttribute("href");
    expect(ijpLinkHref).toContain("/planning?");
    expect(ijpLinkHref).toContain("action=create_ijp");
    expect(ijpLinkHref).toContain("role_id=R002");

    // Click Create IJP to test Governed Demand flow
    await createIjpBtn.click();
    await page.waitForURL(/.*\/planning.*/);
    await page.waitForTimeout(1500);

    // Verify planning page rendered and either opened modal or displayed governed advisory notice
    const pageText = await page.textContent("body") || "";
    const hasModal = pageText.includes("Create Internal Job Posting (IJP)");
    const hasNotice = pageText.includes("Workforce Demand Notice") || pageText.includes("No unfulfilled workforce demand");
    expect(hasModal || hasNotice).toBe(true);

    // Capture Screenshot: HR Entry & Demand Check
    await page.screenshot({
      path: path.join(process.cwd(), "../backend/docs/audit-evidence/hr-entry-action-hub-ijp-demand.png"),
      fullPage: true,
    });
  });

  test("2. Budget Conflict Preset Synchronization & Mathematical Proof", async ({ page }) => {
    await loginAs(page, "hr@finedge.demo");
    await page.goto("/planning");
    await page.waitForTimeout(1500);

    // Click "Preset: Budget Conflict"
    const budgetPresetBtn = page.getByRole("button", { name: /Preset: Budget Conflict/i });
    await expect(budgetPresetBtn).toBeVisible();
    await budgetPresetBtn.click();
    await page.waitForTimeout(1500);

    // Verify Target Headcount input field is synchronized to 20
    const targetHeadcountInput = page.locator("input[type='number']").first();
    await expect(targetHeadcountInput).toHaveValue("20");

    // Verify Budget Conflict Alert Banner with target 20
    const pageText = await page.textContent("body") || "";
    expect(pageText).toContain("BUDGET CONFLICT");
    expect(pageText).toContain("Target of 20 headcount requires");
    expect(pageText).toContain("budget cap of $800,000");

    // Verify Mathematical Proof Card rendered
    expect(pageText).toContain("Mathematical Proof");
    expect(pageText).toContain("Net Growth");
    expect(pageText).toContain("Positions to Fill");
    expect(pageText).toContain("External Hiring Requisitions");

    // Test custom target (25): Change target headcount to 25 and click Generate Strategic Allocation
    await targetHeadcountInput.fill("25");
    const generateBtn = page.getByRole("button", { name: /Generate Strategic Allocation/i });
    await generateBtn.click();
    await page.waitForTimeout(2000);

    const updatedText = await page.textContent("body") || "";
    expect(updatedText).toContain("BUDGET CONFLICT");
    expect(updatedText).toContain("Target of 25 headcount requires $2,500,000");

    // Capture Screenshot: Budget Conflict Synchronized State
    await page.screenshot({
      path: path.join(process.cwd(), "../backend/docs/audit-evidence/allocation-budget-conflict-target-sync.png"),
      fullPage: true,
    });
  });

  test("3. Employee Mobility: View Tasks vs Verified Learning Suggestions", async ({ page }) => {
    await loginAs(page, "employee@finedge.demo");
    await page.goto("/mobility");
    await page.waitForTimeout(1500);

    // If IJP vacancies exist, click Explore on first vacancy
    const exploreBtn = page.getByRole("button", { name: /Explore Role & Gaps/i }).first();
    if (await exploreBtn.count() > 0) {
      await exploreBtn.click();
      await page.waitForTimeout(1500);

      const modalText = await page.textContent("body") || "";
      expect(modalText).toContain("Actionable Skill Gaps");

      // Verify View Tasks link is present for gap skills
      const viewTasksLink = page.getByRole("link", { name: /View Tasks →/i }).first();
      if (await viewTasksLink.count() > 0) {
        await expect(viewTasksLink).toBeVisible();
        const tasksHref = await viewTasksLink.getAttribute("href");
        expect(tasksHref).toContain("/learning/tasks?skill_id=");
      }

      // Verify authentic learning suggestion or cataloged curriculum exists
      expect(modalText).toContain("Learning");
    }

    // Capture Screenshot: Mobility Learning Gaps
    await page.screenshot({
      path: path.join(process.cwd(), "../backend/docs/audit-evidence/employee-mobility-learning-gaps.png"),
      fullPage: true,
    });
  });

  test("4. Analytical Screens Scope Containment (No Learning Redirection)", async ({ page }) => {
    // Manager Screen Audit
    await loginAs(page, "manager.dataanalytics@finedge.demo");
    await page.goto("/manager");
    await page.waitForTimeout(1000);

    const managerText = await page.textContent("body") || "";
    expect(managerText).not.toContain("View Tasks →");

    // Dept Head Screen Audit
    await loginAs(page, "head.dataanalytics@finedge.demo");
    await page.goto("/evolution");
    await page.waitForTimeout(1000);

    const deptText = await page.textContent("body") || "";
    expect(deptText).not.toContain("View Tasks →");
    expect(deptText).toContain("Framework Evolution & Trends");
  });
});
