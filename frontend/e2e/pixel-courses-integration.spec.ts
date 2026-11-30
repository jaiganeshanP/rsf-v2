import { test, expect, type Page } from "@playwright/test";

test.describe.configure({ timeout: 120_000 });

test.beforeEach(async ({ page }) => {
  page.on("pageerror", (error) => console.log("BROWSER ERROR", error.message));
});

async function login(page: Page, email = "hr.finedge@rsf.local") {
  await page.goto("/login");
  await page.getByLabel("Email address").fill(email);
  await page.getByLabel("Password", { exact: true }).fill("demo-password-123");
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await expect(page.getByRole("button", { name: "Sign out" })).toBeVisible({ timeout: 15_000 });
}

test("TC-PIXEL-01: Admin panel renders Pixel Courses integration, status, and history", async ({ page }) => {
  await login(page, "platform@rsf.local");
  await page.goto("/admin");

  const pixelSection = page.locator("#pixel-courses-integration");
  await expect(pixelSection).toBeVisible({ timeout: 15_000 });
  await expect(pixelSection.getByText("Pixel Courses API Integration")).toBeVisible();
  await expect(pixelSection.getByText("Connected & Active")).toBeVisible();

  // Verify action buttons
  await expect(pixelSection.getByRole("button", { name: /Export Skills Catalog/i })).toBeVisible();
  await expect(pixelSection.getByRole("button", { name: /Pull Educational Reels/i })).toBeVisible();

  // Verify history section
  await expect(pixelSection.getByText("Synchronization Audit History")).toBeVisible();

  // Capture screenshot evidence
  await page.screenshot({ path: "../backend/docs/audit-evidence/tc-pixel-01-admin.png", fullPage: false });
});

test("TC-PIXEL-02: Employee Learning page displays Educational Reels with category pills", async ({ page }) => {
  await login(page, "emp.finedge@rsf.local");
  await page.goto("/me/learning");

  // Verify Educational Reels card is present
  await expect(page.getByText("Educational Micro-Learning Reels").first()).toBeVisible({ timeout: 15_000 });
  await expect(page.getByText("Pixel Courses API").first()).toBeVisible();

  // Verify category filter buttons
  const codeTipsBtn = page.getByRole("button", { name: "Code tips", exact: true });
  await expect(codeTipsBtn).toBeVisible();
  await codeTipsBtn.click();

  // Verify reels or cards render
  await expect(page.getByText("Communication", { exact: true }).first()).toBeVisible();

  // Capture screenshot evidence
  await page.screenshot({ path: "../backend/docs/audit-evidence/tc-pixel-02-reels.png", fullPage: false });
});

test("TC-PIXEL-03: Skill Library displays Mapped Pixel Courses", async ({ page }) => {
  await login(page, "hr.finedge@rsf.local");
  await page.goto("/skills");

  // Click first skill row to open details drawer
  const firstSkillRow = page.locator("tbody tr").first();
  await expect(firstSkillRow).toBeVisible({ timeout: 15_000 });
  const coursesResponse = page.waitForResponse(response =>
    response.url().includes("/api/v1/pixel-courses/courses/by-skill/")
      && response.request().method() === "GET",
  );
  await firstSkillRow.getByRole("cell").first().getByRole("button").click();

  const details = page.getByRole("region", { name: "Skill details" });
  await expect(details.getByRole("heading", { name: "Mapped Pixel Courses & Learning Modules" })).toBeVisible();
  const response = await coursesResponse;
  expect(response.ok()).toBeTruthy();
  const courses = await response.json();
  expect(Array.isArray(courses)).toBeTruthy();
  await expect(details.getByText(`${courses.length} Available`, { exact: true })).toBeVisible();
  if (!courses.length) {
    await expect(details.getByText(/No external courses currently mapped/)).toBeVisible();
  }

  // Capture screenshot evidence
  await page.screenshot({ path: "../backend/docs/audit-evidence/tc-pixel-03-skill-courses.png", fullPage: false });
});
