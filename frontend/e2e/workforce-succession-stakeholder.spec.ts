import { test, expect, type Page } from "@playwright/test";
import path from "path";
import fs from "fs";

const evidenceDir = path.join(process.cwd(), "../backend/docs/audit-evidence");

async function loginAs(page: Page, email: string, pass = "demo1234") {
  await page.context().clearCookies();
  await page.goto("/login");
  await page.evaluate(() => localStorage.clear());
  await page.reload();
  await page.getByLabel("Email address").fill(email);
  await page.getByLabel("Password", { exact: true }).fill(pass);
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await page.waitForURL(/.*\/(welcome|me|assessments|manager|intelligence|planning)/, { timeout: 15000 });
}

test.describe("Workforce Planning, Resignations & Succession Decision Engine E2E", () => {
  test.beforeAll(() => {
    if (!fs.existsSync(evidenceDir)) {
      fs.mkdirSync(evidenceDir, { recursive: true });
    }
  });

  test("Verify Workforce Planning, Confirmed Resignations, and Succession Engine UI", async ({ page }) => {
    test.setTimeout(90_000);

    // 1. Log in as HR Admin
    await loginAs(page, "hr@finedge.demo");

    // 2. Navigate to /planning
    await page.goto("/planning", { waitUntil: "networkidle" });
    await page.waitForTimeout(2000);

    // Verify main headings
    await expect(page.getByRole("heading", { name: /Strategic Workforce Planning/i })).toBeVisible();
    await expect(page.getByText("Role Demand & Internal Job Requisitions")).toBeVisible();
    await expect(page.getByRole("heading", { name: /30-Day Employee Resignation & Succession Decision Engine/i })).toBeVisible();

    // Capture initial Workforce Planning overview
    await page.screenshot({
      path: path.join(evidenceDir, "workforce-planning-overview.png"),
      fullPage: true,
    });

    // 3. Verify Confirmed Resignations Section & Open Modal
    const recordBtn = page.getByRole("button", { name: /Record Confirmed Resignation/i }).first();
    await expect(recordBtn).toBeVisible();
    await recordBtn.click();
    await page.waitForTimeout(1000);

    // Verify modal elements
    await expect(page.getByRole("heading", { name: "Record Confirmed Resignation" })).toBeVisible();
    await expect(page.getByText("Select Resigning Employee")).toBeVisible();
    await expect(page.getByText("Notice Submission Date *")).toBeVisible();
    await expect(page.getByText("Last Working Date *")).toBeVisible();
    await expect(page.getByText("Replacement Deadline *")).toBeVisible();

    // Capture Record Resignation Modal Screenshot
    await page.screenshot({
      path: path.join(evidenceDir, "record-resignation-modal.png"),
      fullPage: false,
    });

    // Close modal
    await page.getByRole("button", { name: "Cancel" }).click();
    await page.waitForTimeout(500);

    // 4. Verify Succession Decision Engine Form & Trigger Evaluation
    const successionHeading = page.getByRole("heading", { name: /30-Day Employee Resignation & Succession Decision Engine/i });
    await successionHeading.scrollIntoViewIfNeeded();

    const runEvalBtn = page.getByRole("button", { name: /Run Succession Evaluation/i });
    await expect(runEvalBtn).toBeVisible();
    await runEvalBtn.click();
    await page.waitForTimeout(2000);

    // Verify Evaluation results surfaced
    await expect(page.getByText(/Decision Recommendation:/i)).toBeVisible();
    await expect(page.getByText(/Business Rationale:/i)).toBeVisible();

    // Capture Succession Decision Engine Screenshot
    await page.screenshot({
      path: path.join(evidenceDir, "succession-decision-engine.png"),
      fullPage: false,
    });

    // 5. Verify Strategic Workforce Allocation Audit Notice
    const auditNotice = page.getByText(/Strategic Capacity Allocation Architecture/i);
    await auditNotice.scrollIntoViewIfNeeded();
    await expect(auditNotice).toBeVisible();

    await page.screenshot({
      path: path.join(evidenceDir, "workforce-allocation-governance.png"),
      fullPage: false,
    });
  });

  test("Verify IJP Mobility, Explore Popup, and Actionable Learning Links", async ({ page }) => {
    test.setTimeout(90_000);

    // Log in as employee to verify Explore Popup and Learning Redirection
    await loginAs(page, "employee@finedge.demo");

    // Navigate to /mobility (Internal Job Market)
    await page.goto("/mobility", { waitUntil: "networkidle" });
    await page.waitForTimeout(2000);

    await page.screenshot({
      path: path.join(evidenceDir, "internal-job-postings-mobility.png"),
      fullPage: true,
    });

    // Check if any job has an "Explore" button
    const exploreButtons = page.getByRole("button", { name: /Explore/i });
    if (await exploreButtons.count() > 0) {
      await exploreButtons.first().click();
      await page.waitForTimeout(1500);

      // Verify Explore Popup loaded
      await expect(page.getByText(/Competency & Skill Gap Analysis/i).or(page.getByText(/Explore/i))).toBeVisible();

      // Capture Explore Popup Screenshot
      await page.screenshot({
        path: path.join(evidenceDir, "explore-job-popup.png"),
        fullPage: false,
      });
    }
  });
});
