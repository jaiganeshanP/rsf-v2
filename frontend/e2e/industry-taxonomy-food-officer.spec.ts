import { test, expect } from "@playwright/test";

test.describe("Industry Taxonomy & Food Officer Intelligent Role Clarification", () => {
  test.beforeEach(async ({ page }) => {
    page.on("console", (msg) => console.log("BROWSER CONSOLE:", msg.type(), msg.text()));
    page.on("pageerror", (err) => console.log("BROWSER ERROR:", err.message));
    page.on("response", (res) => {
      if (res.status() >= 400) console.log("HTTP ERROR:", res.status(), res.url());
    });
  });

  test("searching 'Food Officer' displays all 5 specialization choices and selection populates verified context", async ({
    page,
  }) => {
    await page.goto("/");

    const searchInput = page.locator("#job-role-input");
    await expect(searchInput).toBeVisible();

    // Type "Food Officer" and wait for backend response
    await Promise.all([
      page.waitForResponse((res) => res.url().includes("/api/v1/roles/search")),
      searchInput.fill("Food Officer"),
    ]);

    // Wait for ambiguity dialog to appear
    const disambiguationBox = page.locator('div[role="dialog"][aria-label="Role Ambiguity Disambiguation"]');
    await expect(disambiguationBox).toBeVisible({ timeout: 10000 });

    // Verify all 5 Food Officer specialization candidates are rendered
    const candidates = disambiguationBox.locator("button");
    await expect(candidates).toHaveCount(5);

    await expect(disambiguationBox).toContainText("Food Safety Officer");
    await expect(disambiguationBox).toContainText("Food Quality Control Officer");
    await expect(disambiguationBox).toContainText("Food Production Officer");
    await expect(disambiguationBox).toContainText("Food Technology Officer");
    await expect(disambiguationBox).toContainText("Food Procurement Officer");

    // Click "Food Safety Officer"
    const fsoButton = disambiguationBox.locator("button", { hasText: "Food Safety Officer" });
    await fsoButton.click();

    // Verify role and domain/industry updated in form
    await expect(searchInput).toHaveValue("Food Safety Officer");
    await page.getByText("Advanced Framework Parameters", { exact: false }).click();
    const domainInput = page.getByLabel("Functional / IT Domain");
    const industryInput = page.getByLabel("Industry Context");
    await expect(domainInput).toHaveValue("Food Regulatory & Compliance");
    await expect(industryInput).toHaveValue("Food Safety & Quality Assurance");
  });

  test("searching an unknown role shows the authorized review request empty state and allows submission", async ({
    page,
  }) => {
    await page.goto("/");

    const searchInput = page.locator("#job-role-input");
    await Promise.all([
      page.waitForResponse((res) => res.url().includes("/api/v1/roles/search")),
      searchInput.fill("Astral Quantum Holographer"),
    ]);

    // Verify clear empty state is rendered
    const emptyStateHeading = page.locator(
      "text=Generate a draft for “Astral Quantum Holographer”"
    );
    await expect(emptyStateHeading).toBeVisible({ timeout: 10000 });

    // Verify presence of Request Role Addition CTA
    const requestBtn = page.locator(
      "button:has-text('+ Request Role Addition (Authorized Review)')"
    );
    await expect(requestBtn).toBeVisible();

    // Click request button to open submission form
    await requestBtn.click();

    const formHeading = page.locator("text=Submit Role for Taxonomy Review");
    await expect(formHeading).toBeVisible();

    // Fill notes and submit
    const rationaleInput = page.locator(
      'textarea[placeholder*="Describe the operational scope"]'
    );
    await rationaleInput.fill("Holographic interface specialist for quantum communications.");

    const submitBtn = page.locator("button:has-text('Submit for Taxonomy Review')");
    await submitBtn.click();

    // Verify submission confirmation banner
    const confirmation = page.locator("text=submitted!");
    await expect(confirmation).toBeVisible({ timeout: 10000 });
  });

  test("context filters include pathway and dynamic specialization filters", async ({ page }) => {
    await page.goto("/");

    const pathwaySelect = page.locator("#pathway-filter");
    await expect(pathwaySelect).toBeVisible();
    await expect(pathwaySelect.locator("option")).toHaveCount(5);

    const specFilter = page.locator("#specialization-filter");
    await expect(specFilter).toBeVisible();
  });
});
