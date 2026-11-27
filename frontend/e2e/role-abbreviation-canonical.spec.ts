import { expect, test } from "@playwright/test";
import { signIn } from "./fixtures/skillprint-auth";

test.describe("RoleSkillMap Smart Role Abbreviation & Canonical Title Resolution", () => {
  test("CFO expansion, PM ambiguity clarification, and Auditor specialization workflows", async ({
    page,
  }) => {
    test.slow();
    page.on("pageerror", (err) => console.log("CLIENT ERROR:", err));
    page.on("console", (msg) => {
      if (msg.type() === "error") console.log("BROWSER CONSOLE ERROR:", msg.text());
    });
    page.on("response", async (resp) => {
      if (resp.status() >= 400) {
        console.log("FAILED REQUEST:", resp.status(), resp.url());
        try {
          const body = await resp.text();
          console.log("FAILED BODY:", body);
        } catch {}
      }
    });

    // Dismiss tour modal permanently in this context
    await page.addInitScript(() => {
      try {
        localStorage.setItem("rsf_tour_dismissed", "true");
      } catch {}
    });

    await signIn(page, process.env.E2E_SKILLPRINT_HR ?? "hr@finedge.demo");
    await page.goto("/");
    await expect(page.locator("#job-role-input")).toBeVisible();

    // 2. Test CFO: Abbreviation Recognition & Confirmation
    const roleInput = page.locator("#job-role-input");
    await roleInput.fill("CFO");

    // Confirmation card should appear for unambiguous abbreviation
    await expect(page.getByText(/Recognized Abbreviation:.*CFO.*Chief Financial Officer/i)).toBeVisible({
      timeout: 10000,
    });
    await expect(page.getByText(/Classified under.*Finance & Accounting.*Executive/i)).toBeVisible();

    // Click confirm
    await page.getByRole("button", { name: /Confirm Chief Financial Officer/i }).click();

    // Generate framework
    await page.getByRole("button", { name: "Generate Framework" }).click();

    // Verify Framework Result Page
    await expect(page).toHaveURL(/\/frameworks\/(TEMP-)?FW-/, { timeout: 60000 });
    await expect(
      page.getByRole("heading", { name: /Chief Financial Officer/i })
    ).toBeVisible({ timeout: 15000 });
    await expect(page.getByText(/Taxonomy: CAN-FIN-CFO/i)).toBeVisible();
    await expect(page.getByText(/Domain: Finance & Accounting/i)).toBeVisible();
    await expect(page.getByText(/Seniority: Executive/i)).toBeVisible();
    await expect(page.getByText(/Search query:.*CFO/i)).toBeVisible();

    // Verify CSV & JSON export buttons
    await expect(page.getByRole("button", { name: "Export CSV" })).toBeVisible();
    await expect(page.getByRole("button", { name: "Export JSON" })).toBeVisible();

    // 3. Test PM: Ambiguity Clarification
    await page.goto("/");
    const roleInput2 = page.locator("#job-role-input");
    await roleInput2.fill("PM");

    // Clarification dialog should appear
    await expect(page.getByText(/Which role did you mean\?/i)).toBeVisible({ timeout: 10000 });
    await expect(page.getByRole("button", { name: /Project Manager \(PM\)/i }).first()).toBeVisible();
    await expect(page.getByRole("button", { name: /Product Manager \(PM\)/i }).first()).toBeVisible();
    await expect(page.getByRole("button", { name: /Program Manager \(PM\)/i }).first()).toBeVisible();

    // Click Project Manager candidate
    await page.getByRole("button", { name: /Project Manager \(PM\)/i }).first().click();

    // Generate framework for Project Manager
    const genBtn = page.getByRole("button", { name: "Generate Framework" });
    await expect(genBtn).toBeEnabled({ timeout: 10000 });
    await genBtn.click();
    await expect(page).toHaveURL(/\/frameworks\/(TEMP-)?FW-/, { timeout: 45000 });
    await expect(
      page.getByRole("heading", { name: /Project Manager/i })
    ).toBeVisible({ timeout: 15000 });
    await expect(page.getByText(/Taxonomy: CAN-PM-PROJ/i)).toBeVisible();

    // 4. Test Auditor: Specialization Selection
    await page.goto("/");
    const roleInput3 = page.locator("#job-role-input");
    await roleInput3.fill("Auditor");

    // Clarification for Auditor
    await expect(page.getByText(/Which role did you mean\?/i)).toBeVisible({ timeout: 10000 });
    await expect(page.getByRole("button", { name: /Internal Auditor/i }).first()).toBeVisible();
    await expect(page.getByRole("button", { name: /External Auditor/i }).first()).toBeVisible();
    await expect(page.getByRole("button", { name: /Financial Auditor/i }).first()).toBeVisible();
    await expect(page.getByRole("button", { name: /IT Auditor/i }).first()).toBeVisible();

    // Select IT Auditor candidate
    await page.getByRole("button", { name: /IT Auditor/i }).first().click();

    // Generate framework for IT Auditor
    await page.getByRole("button", { name: "Generate Framework" }).click();
    await expect(page).toHaveURL(/\/frameworks\/(TEMP-)?FW-/, { timeout: 30000 });
    await expect(
      page.getByRole("heading", { name: /IT Auditor/i })
    ).toBeVisible({ timeout: 15000 });
    await expect(page.getByText(/Taxonomy: CAN-AUD-IT/i)).toBeVisible();
    await expect(page.getByText(/Domain: Information Security & Risk Management/i)).toBeVisible();

    // 5. Test Typo tolerance: 'it audtor'
    await page.goto("/");
    const roleInput4 = page.locator("#job-role-input");
    await roleInput4.fill("it audtor");
    await expect(page.getByRole("button", { name: /Confirm IT Auditor/i }).first()).toBeVisible({
      timeout: 10000,
    });
  });
});
