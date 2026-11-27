import { test, expect } from "@playwright/test";

test("verify proficiency hover tooltip has dev card and no black native tooltip", async ({ page }) => {
  test.slow();
  // Create a fresh public approved-template framework; no saved development ID dependency.
  const response = await page.request.post("/api/v1/frameworks/generate", {
    data: { job_role: "Python Developer" },
    timeout: 60_000,
  });
  expect(response.ok()).toBeTruthy();
  const framework=await response.json();
  await page.goto(`/frameworks/${framework.framework_pixel_id}`);
  
  // Dismiss tour modal if visible
  const skipTour = page.getByRole("button", { name: "Skip" });
  if (await skipTour.isVisible({ timeout: 2000 }).catch(() => false)) {
    await skipTour.click();
  }

  // Wait for table to load
  const table = page.locator("table");
  await expect(table).toBeVisible({ timeout: 15000 });

  // Locate the Required Level badge with group/prof
  const profBadge = page.locator(".group\\/prof").first();
  await expect(profBadge).toBeVisible();

  // Verify that neither the outer trigger nor the inner badge has a native title attribute (which causes the black tooltip)
  const outerTitle = await profBadge.getAttribute("title");
  expect(outerTitle).toBeNull();

  const innerSpan = profBadge.locator("> span");
  const innerTitle = await innerSpan.getAttribute("title");
  expect(innerTitle).toBeNull();

  // Hover over the badge
  await profBadge.hover();

  // Verify the rich dev hover card appears
  const devCard = profBadge.locator(".group-hover\\/prof\\:block");
  await expect(devCard).toBeVisible();

  // Verify key fields in the dev hover card
  await expect(devCard.getByText(/Supervision \/ Autonomy:/i)).toBeVisible();

  // Take screenshot for visual inspection
  await page.screenshot({ path: "dev_tooltip_verified.png" });
});
