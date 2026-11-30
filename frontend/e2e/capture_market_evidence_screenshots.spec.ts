import { expect, test } from "@playwright/test";
import path from "path";

test("Capture market evidence integrity screenshots for AI Engineer and Zero Posting role", async ({ page }) => {
  test.setTimeout(120_000);
  const uniqueEmail = `evidence-tester-${Date.now()}@example.com`;
  // Keep acceptance artifacts in the repository rather than a developer-local
  // external directory that is absent in isolated CI environments.
  const artifactDir = path.resolve(process.cwd(), "../backend/docs/audit-evidence");

  // 1. Signup flow
  await page.goto("/signup");
  await page.getByLabel("Full name").fill("Market Evidence Verifier");
  await page.getByLabel("Email address").fill(uniqueEmail);
  await page.getByLabel("Password (minimum 8 characters)").fill("strongpass123");
  await page.getByLabel("Confirm password").fill("strongpass123");
  await page.getByRole("button", { name: "Create account" }).click();

  await expect(page).toHaveURL("/", { timeout: 15_000 });

  // 2. Visit AI Engineer framework with 816 real verified postings
  console.log("Navigating to AI Engineer framework TEMP-FW-4313E6...");
  await page.goto("/frameworks/TEMP-FW-4313E6");
  await page.waitForLoadState("networkidle");
  await page.waitForTimeout(2000);

  // Take screenshot of AI Engineer framework
  await page.screenshot({
    path: path.join(artifactDir, "evidence_ai_engineer_verified.png"),
    fullPage: true,
  });
  console.log("Captured evidence_ai_engineer_verified.png");

  // 3. Visit Zero Posting role (Junior Python Developer) TEMP-FW-3C5917
  console.log("Navigating to Zero-posting framework TEMP-FW-3C5917...");
  await page.goto("/frameworks/TEMP-FW-3C5917");
  await page.waitForLoadState("networkidle");
  await page.waitForTimeout(2000);

  // Take screenshot of Zero Posting framework
  await page.screenshot({
    path: path.join(artifactDir, "evidence_zero_postings_insufficient_data.png"),
    fullPage: true,
  });
  console.log("Captured evidence_zero_postings_insufficient_data.png");
});
