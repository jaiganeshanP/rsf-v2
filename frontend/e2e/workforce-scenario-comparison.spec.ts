import { expect, test } from "@playwright/test";

test("HR compares workforce scenarios through the PostgreSQL-backed planning UI", async ({ page }) => {
  await page.goto("/login");
  await page.getByLabel("Email address").fill("hr@finedge.demo");
  await page.getByLabel("Password").fill("demo1234");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page).not.toHaveURL(/\/login/);
  await page.goto("/planning");

  const name = page.locator('input[name="name"]');
  const run = Date.now();
  await name.fill(`Comparison baseline ${run}`);
  await page.getByRole("button", { name: "Create Plan" }).click();
  await expect(page.getByText("Workforce plan saved.")).toBeVisible();
  await name.fill(`Comparison growth ${run}`);
  await page.getByRole("button", { name: "Create Plan" }).click();
  await expect(page.getByText("Workforce plan saved.")).toBeVisible();

  const comparison = page.getByLabel("Compare with");
  await comparison.selectOption({ label: `Comparison baseline ${run}` });
  await expect(page.getByText(`Comparison baseline ${run} compared with Comparison growth ${run}`)).toBeVisible();
  await expect(page.getByText("Planned headcount change 0", { exact: true })).toBeVisible();
});
