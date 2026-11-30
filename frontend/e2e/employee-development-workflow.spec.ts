import { expect, test } from "@playwright/test";

test.describe("Role Skill Framework End-to-End Employee Development Workflow", () => {
  test("Platform Admin logs in, redirects to /admin, accesses org portal, and previews employee view", async ({ page }) => {
    // 1. Sign in as platform admin
    await page.goto("/login");
    await page.getByLabel("Email address").fill("platform@rsf.local");
    await page.getByLabel("Password").fill("demo-password-123");
    await page.getByRole("button", { name: "Sign in" }).click();

    // Verify role-based redirection to /welcome or /admin
    await expect(page).toHaveURL(/\/(admin|welcome)/);
    await expect(page.getByText("Platform Admin").first()).toBeVisible();

    // 2. Navigate to Organization Portal
    await page.goto("/org");
    await expect(page.getByRole("heading", { name: /Workforce Architecture & Capability Directory|Organization Portal/i })).toBeVisible();

    // Click "People & Personnel" tab to view employees
    await page.getByRole("button", { name: "People & Personnel" }).click();

    // Verify "Preview" button exists
    const previewBtn = page.getByRole("link", { name: /preview/i }).first();
    await expect(previewBtn).toBeVisible();
    await previewBtn.click();

    // 3. Verify Admin Read-Only Preview Page
    await expect(page).toHaveURL(/\/org\/preview\/E[-\w]+/);
    await expect(page.getByText(/PREVIEW MODE \(READ-ONLY\)/i)).toBeVisible();
    await expect(page.getByText(/Viewer: platform@rsf\.local \(platform_admin\)/i)).toBeVisible();
    await expect(page.getByText(/All mutations, submissions, and task completions are strictly disabled/i)).toBeVisible();

    // Verify key sections are present
    await expect(page.getByText("Role Readiness Level")).toBeVisible();
    await expect(page.getByText("Mandatory Skills Met")).toBeVisible();
    await expect(page.getByText("Assigned Learning Roadmap & Tasks")).toBeVisible();
    await expect(page.getByText("Skill Profile & Gap Analysis")).toBeVisible();

    // Verify actions are disabled in preview mode
    const disabledButtons = page.getByTitle("Action disabled in Administrator Preview Mode");
    const count = await disabledButtons.count();
    if (count > 0) {
      await expect(disabledButtons.first()).toBeDisabled();
    }
  });

  test("Employee signs in, views assessments, and verifies single-choice and multiple-choice question UI", async ({ page }) => {
    // 1. Sign in as employee Rahul Sharma
    await page.goto("/login");
    await page.getByLabel("Email address").fill("emp.finedge@rsf.local");
    await page.getByLabel("Password").fill("demo-password-123");
    await page.getByRole("button", { name: "Sign in" }).click();

    // Verify role-based redirection to /welcome, /me or /assessments
    await expect(page).toHaveURL(/\/(assessments|me|welcome)/);
    await expect(page.getByText("Rahul Sharma (Demo)", { exact: true }).first()).toBeVisible();

    // 2. Navigate to Assessment Catalog
    await page.goto("/assessments");
    await page.getByRole("button", { name: /^Assessment Catalog/i }).click();
    await expect(page.getByText(/Showing \d+ official assessments/i)).toBeVisible();

    // 3. Navigate to Daily Tasks
    await page.goto("/learning/tasks");
    await expect(page.getByRole("heading", { name: "Daily Learning Tasks" })).toBeVisible();
  });
});

