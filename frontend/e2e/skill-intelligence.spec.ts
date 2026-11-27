import { expect, test } from "@playwright/test";
import path from "node:path";

async function login(page: import("@playwright/test").Page) {
  await page.goto("/login");
  await page.getByLabel("Email address").fill("emp.finedge@rsf.local");
  await page.getByLabel("Password").fill("demo-password-123");
  await page.getByRole("button", {name: "Sign in"}).click();
  await expect(page).toHaveURL(/\/assessments/);
}

test("CV upload requires consent and exposes claims for review", async ({page}) => {
  await login(page);
  await page.goto("/learning/validation");
  const file = page.locator('input[type="file"]');
  await expect(file).toBeDisabled();
  await page.getByLabel(/I consent to local CV processing/).check();
  await expect(file).toBeEnabled();
  const response = page.waitForResponse(response => response.url().includes("/validation/cv/preview"));
  await file.setInputFiles(path.join(__dirname, "fixtures/skill-claims.docx"));
  const preview = await response;
  expect(preview.status()).toBe(200);
  expect((await preview.json()).verified).toBe(false);
  await expect(page.getByText(/Review extracted skills and confirm each claimed level/)).toBeVisible();
  await expect(page.getByRole("button", {name: /Submit & Extract Skills/})).toBeVisible();
  const navigation = page.getByRole("navigation", {name: "Role navigation"});
  await expect(navigation.getByRole("link", {name: "Governance"})).toHaveCount(0);
  await page.getByRole("button", {name: "Collapse sidebar"}).click();
  await expect(page.getByRole("button", {name: "Expand sidebar"})).toBeVisible();
});

test("mobile sidebar and navigation remain accessible", async ({page}) => {
  await page.setViewportSize({width: 390, height: 844});
  await login(page);
  await expect(page.locator("#tour-header-streak")).toHaveCount(0);
  await page.getByRole("button", {name: /Toggle sidebar|Open sidebar/i}).first().click();
  await expect(page.getByRole("navigation", {name: "Role navigation"})).toBeVisible();
  await page.getByRole("button", {name: "Close sidebar", exact: true}).click();
  await expect(page.getByRole("navigation", {name: "Role navigation"})).toBeHidden();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
});
