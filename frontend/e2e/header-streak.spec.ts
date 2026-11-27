import { expect, test } from "@playwright/test";

async function loginAsEmployee(page: any) {
  await page.context().clearCookies();
  await page.goto("/login");
  await page.evaluate(() => localStorage.clear());
  await page.reload();
  await page.getByLabel("Email address").fill("employee@finedge.demo");
  await page.getByLabel("Password", { exact: true }).fill("demo1234");
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await expect(page).toHaveURL(/.*\/(welcome|assessments|me)/);
}

test.describe("Verify Streak UI is completely absent from product", () => {
  test("Streak pill is not rendered in header across routes", async ({ page }) => {
    await loginAsEmployee(page);

    const pagesToCheck = [
      "/assessments",
      "/learning/tasks",
      "/me",
      "/market-data",
    ];

    for (const route of pagesToCheck) {
      await page.goto(route);
      await expect(page.locator("#tour-header-streak")).toHaveCount(0);
    }
  });

  test("Skill Streaks link is absent from sidebar navigation", async ({ page }) => {
    await loginAsEmployee(page);
    await page.goto("/me");
    await expect(page.locator('a[href="/learning/streaks"]')).toHaveCount(0);
    await expect(page.getByText("Skill Streaks")).toHaveCount(0);
  });

  test("/learning/streaks redirects away to /learning/tasks", async ({ page }) => {
    await loginAsEmployee(page);
    await page.goto("/learning/streaks");
    await expect(page).toHaveURL(/.*\/learning\/tasks/);
  });
});
