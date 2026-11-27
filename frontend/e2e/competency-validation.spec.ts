import { expect, test } from "@playwright/test";

test.describe("RoleSkillMap v0.6.0 Prior Skill Recognition & Competency Validation", () => {
  test("Employee submits evidence, views normalized claims, launches diagnostic, and inspects experience gaps", async ({
    page,
  }) => {
    page.on("pageerror", (err) => console.log("CLIENT ERROR:", err));
    page.on("console", (msg) => {
      if (msg.type() === "error") console.log("BROWSER CONSOLE ERROR:", msg.text());
    });

    // 1. Sign in as employee Rahul Sharma
    await page.goto("/login");
    await page.getByLabel("Email address").fill("emp.finedge@rsf.local");
    await page.getByLabel("Password").fill("demo-password-123");
    await page.getByRole("button", { name: "Sign in" }).click();

    await expect(page).toHaveURL(/\/(assessments)?/);
    await expect(page.getByText("Rahul Sharma (Demo)", { exact: true }).first()).toBeVisible();

    // 2. Navigate to Skill Validation page
    await page.goto("/learning/validation");
    await expect(
      page.getByRole("heading", { name: /Prior Skill Recognition & Competency Validation/i })
    ).toBeVisible();
    await expect(page.getByText(/Official ABC Taxonomy \(65 Skills\)/i)).toBeVisible();
    await expect(page.getByText(/Strict Anti-Degradation:/i)).toBeVisible();
    await expect(page.getByText(/Tenure vs Skill Rule:/i)).toBeVisible();

    // 3. Inspect Evidence Submission Tab
    await expect(page.getByRole("button", { name: /1\. Submit Evidence/i })).toBeVisible();
    await expect(page.getByText(/Curriculum Vitae \/ Resume Text/i)).toBeVisible();
    await expect(page.getByText(/Explicit AI Processing & Cloud Inference Consent/i)).toBeVisible();
    await expect(page.getByRole("button", { name: /Submit & Extract Skills/i })).toBeVisible();

    // 4. Switch to Claims Tab
    await page.getByRole("button", { name: /2\. Declared & Extracted Claims/i }).click();
    await expect(page.getByText(/Normalized Skill Claims for Employee/i)).toBeVisible();

    // 5. Switch to Diagnostic Tab
    await page.getByRole("button", { name: /3\. Adaptive Diagnostic/i }).click();
    await expect(page.getByRole("heading", { name: /Adaptive Diagnostic Runner/i })).toBeVisible();
    await expect(page.getByText(/Calibrated diagnostic test with 10 questions per declared skill/i)).toBeVisible();

    // 6. Switch to Experience Gaps Tab
    await page.getByRole("button", { name: /4\. Experience Gaps & Roadmap/i }).click();
    await expect(page.getByRole("heading", { name: /Experience-Aware Role Gap Analysis/i })).toBeVisible();
    const targetRole = page.getByLabel("Target role and seniority");
    await expect(targetRole.locator("option")).not.toHaveCount(1);
    await targetRole.selectOption({ index: 1 });
    await expect(page.getByText(/Demonstrated \(Skipped in Roadmap\)/i)).toBeVisible();
    await expect(page.getByText(/Claimed \(Needs Diagnostic\)/i)).toBeVisible();
    await expect(page.getByText(/Missing Foundation \(Targeted Study\)/i)).toBeVisible();
  });
});
