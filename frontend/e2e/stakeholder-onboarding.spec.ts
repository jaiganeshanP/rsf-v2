import { expect, test } from "@playwright/test";

test("public landing is tour-free and first login resumes the selected framework", async ({ page }) => {
  const marketData = page.waitForResponse(response =>
    response.url().endsWith("/api/v1/market-datasets/summary") && response.ok(),
  );
  await page.goto("/");
  const market = await (await marketData).json();
  const trending = page.getByRole("region", { name: "Trending Roles" });
  await expect(trending).toContainText(`${market.total_unique_postings.toLocaleString()} recorded postings`);
  await expect(page.getByRole("link", { name: "Explore Career Path", exact: true })).toBeVisible();
  await expect(page.getByRole("dialog", { name: /Tutorial Tour/ })).toHaveCount(0);

  const draft = await page.request.post("/api/v1/frameworks/generate", {
    data: { job_role: "SEO Analyst", experience_level: "Fresher" },
  });
  expect(draft.ok(), await draft.text()).toBeTruthy();
  const { framework_pixel_id: id } = await draft.json();
  expect(id).toMatch(/^TEMP-FW-/);
  const target = `/frameworks/${encodeURIComponent(id)}`;
  await page.goto(`/login?from=${encodeURIComponent(target)}&role=SEO+Analyst`);
  await page.getByLabel("Email address").fill("superadmin@platform.demo");
  await page.getByLabel("Password", { exact: true }).fill("demo1234");
  await page.getByRole("button", { name: "Sign in", exact: true }).click();

  await expect(page).toHaveURL(target);
  const tour = page.getByRole("dialog", { name: /Tutorial Tour/ });
  await expect(tour).toBeVisible();
  await page.getByRole("button", { name: "Skip tutorial tour", exact: true }).click();
  await expect(page.getByRole("heading", { name: "SEO Analyst", exact: true })).toBeVisible();
  const body = page.locator("tbody");
  const requirements = await body.locator("tr").evaluateAll(rows => rows.flatMap(row => {
    const requirement = Array.from(row.querySelectorAll("td")).map(cell => cell.textContent?.trim())
      .find(value => value === "Mandatory" || value === "Preferred");
    return requirement ? [requirement] : [];
  }));
  expect(requirements).toContain("Mandatory");
  expect(requirements).toContain("Preferred");
  expect(requirements).toEqual([...requirements].sort());
  await expect(page.getByText(/\d+ mandatory · \d+ preferred/)).toBeVisible();
  await page.screenshot({ path: test.info().outputPath("onboarding-framework.png") });

  await page.reload();
  await expect(page.getByRole("heading", { name: "SEO Analyst", exact: true })).toBeVisible();
  await expect(tour).toHaveCount(0);
});
