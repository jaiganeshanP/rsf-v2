import { test, expect } from "@playwright/test";
import { signIn } from "./fixtures/skillprint-auth";

test.describe("Skillprint Integration & Local Qwen2.5 Verification", () => {
  test.setTimeout(120_000);

  test("1. Role resolution & local Qwen generation across acceptance queries and invalid input", async ({ page }) => {
    await signIn(page, process.env.E2E_SKILLPRINT_HR ?? "hr@finedge.demo");

    await page.goto("/");
    const roleInput = page.locator('#job-role-input, input[placeholder*="Senior Data Analyst"], input[placeholder*="job title"]').first();
    await expect(roleInput).toBeVisible();

    const exactAssertions: Array<[string, string]> = [
      ["Credit Risk Analyst", "Credit Risk Analyst"],
      ["BI Analyst", "Business Intelligence Analyst"],
      ["Backend Developer", "Backend Developer"],
      ["ML Engineer", "Machine Learning Engineer"],
      [".NET Developer", ".NET Developer"],
    ];

    for (const [query, expectedTitle] of exactAssertions) {
      await roleInput.fill(query);
      const matchesRegion = page.getByRole("region", { name: "Expanded keyword search matches" });
      await expect(matchesRegion).toBeVisible({ timeout: 15_000 });
      await expect(matchesRegion.getByText("Matching roles (1)")).toBeVisible({ timeout: 10_000 });
      await expect(matchesRegion.locator("button").filter({ hasText: expectedTitle }).first()).toBeVisible();
    }

    // Ambiguous abbreviation requires clarification
    await roleInput.fill("PM");
    const ambigDialog = page.getByRole("dialog", { name: "Role Ambiguity Disambiguation" });
    await expect(ambigDialog).toBeVisible({ timeout: 15_000 });
    await expect(ambigDialog.getByText("Project Manager").first()).toBeVisible();
    await expect(ambigDialog.getByText("Product Manager").first()).toBeVisible();
    await expect(ambigDialog.getByText("Program Manager").first()).toBeVisible();

    // Invalid role must NOT offer or fabricate framework
    await roleInput.fill("Invalid Role Xyz123");
    const matchesRegion = page.getByRole("region", { name: "Expanded keyword search matches" });
    await expect(matchesRegion.getByText(/Invalid or unrecognized occupation title/i)).toBeVisible({ timeout: 10_000 });
    await expect(matchesRegion.getByRole("button", { name: "Generate AI Draft" })).toHaveCount(0);

    // Unknown valid role triggers local Qwen2.5 1.5B generation
    const uniqueUnknownRole = process.env.E2E_SKILLPRINT_UNKNOWN_ROLE ?? "Cryogenic Turbine Diagnostics Engineer";
    await roleInput.fill(uniqueUnknownRole);
    await expect(matchesRegion.getByText("Matching roles (0)")).toBeVisible({ timeout: 10_000 });
    const draftBtn = matchesRegion.getByRole("button", { name: "Generate AI Draft" });
    await expect(draftBtn).toBeVisible();
    await draftBtn.click();

    await page.waitForURL(/\/frameworks\//, { timeout: 90_000 });
    await expect(page.locator("table")).toBeVisible({ timeout: 20_000 });
    await expect(page.getByText(uniqueUnknownRole).first()).toBeVisible();
  });

  test("2. Posting skill candidate extraction, DB persistence & two-step admin approval", async ({ page }) => {
    const suffix = Date.now().toString(36).slice(-5).toUpperCase();
    const candidateName = `KubeMesh${suffix}`;

    // Sign in as the proposing administrator
    await signIn(page, process.env.E2E_SKILLPRINT_MAKER ?? "platform@rsf.local");

    await page.goto("/data/growth");
    await expect(page.getByText("PostgreSQL Staged Candidates")).toBeVisible({ timeout: 15_000 });

    // Extract & stage from posting
    await page.getByRole("button", { name: /Extract from Job Posting/i }).click();
    await page.getByPlaceholder(/Job Posting Title/i).fill("Staff Infrastructure Engineer");
    await page.getByPlaceholder(/Paste job description text/i).fill(
      `Senior Infrastructure Engineer requiring experience with k8s, postgres, Python, and experience with ${candidateName} fabric.`
    );
    await page.getByRole("button", { name: /Extract & Stage New Candidates in DB/i }).click();
    await expect(page.getByText(/Matched Authoritative Skills/i)).toBeVisible({ timeout: 15_000 });
    await expect(page.getByText(candidateName).first()).toBeVisible({ timeout: 15_000 });

    // Confirm PostgreSQL persistence after browser refresh
    await page.reload();
    await expect(page.getByText(candidateName).first()).toBeVisible({ timeout: 15_000 });

    // Propose candidate for 2-step approval
    const candRow = page.locator("tr", { hasText: candidateName }).first();
    await candRow.getByRole("button", { name: "Propose Skill" }).click();
    await expect(candRow.getByText("Proposed")).toBeVisible({ timeout: 15_000 });

    // Same admin attempts approval -> must be blocked by 4-eyes two-step governance
    await page.goto("/library/approvals");
    const card = page.locator("div.rounded-xl", { hasText: candidateName }).first();
    await expect(card).toBeVisible({ timeout: 15_000 });
    await card.getByRole("button", { name: /Approve to Library/i }).click();
    await expect(page.getByText(/Two-step approval violation/i)).toBeVisible({ timeout: 10_000 });

    // Approve as an independent administrator in a fresh session.
    await page.context().clearCookies();
    await page.evaluate(() => localStorage.clear());
    await signIn(page, process.env.E2E_SKILLPRINT_CHECKER ?? "admin@platform.demo");

    await page.goto("/library/approvals");
    const card2 = page.locator("div.rounded-xl", { hasText: candidateName }).first();
    await expect(card2).toBeVisible({ timeout: 15_000 });
    await card2.getByRole("button", { name: /Approve to Library/i }).click();
    await expect(page.getByText(new RegExp(`'${candidateName}' approved`, "i"))).toBeVisible({ timeout: 15_000 });

    // Reload to verify Approved persisted in PostgreSQL
    await page.reload();
    await expect(page.locator("div.rounded-xl", { hasText: candidateName }).getByText("Approved").first()).toBeVisible({
      timeout: 15_000,
    });
  });
});

