import { expect, type Page } from "@playwright/test";

export async function signIn(page: Page, email: string) {
  await page.goto("/login", { waitUntil: "networkidle" });
  await page.getByLabel("Email address").fill(email);
  // The operational demo seed predates the current persona seed.  Select its
  // explicit fixture credential rather than widening authentication behaviour.
  const fixturePassword = process.env.E2E_SKILLPRINT_PASSWORD ??
    (email.toLowerCase().endsWith("@rsf.local") ? "demo-password-123" : "demo1234");
  await page.getByLabel("Password", { exact: true }).fill(fixturePassword);
  const response = page.waitForResponse((res) => res.url().endsWith("/api/v1/auth/login"));
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  expect((await response).status()).toBe(200);
  // Legacy operational accounts intentionally retain their established landing
  // pages; current persona fixtures use the Welcome Hub.
  const expectedDestination = email.toLowerCase().endsWith("@rsf.local")
    ? /\/(admin|org|manager|assessments)/
    : /\/welcome/;
  await expect(page).toHaveURL(expectedDestination, { timeout: 15_000 });
}
