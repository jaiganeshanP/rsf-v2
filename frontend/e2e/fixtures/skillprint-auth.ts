import { expect, type Page } from "@playwright/test";

export async function signIn(page: Page, email: string) {
  await page.goto("/login", { waitUntil: "networkidle" });
  await page.getByLabel("Email address").fill(email);
  await page.getByLabel("Password", { exact: true }).fill(process.env.E2E_SKILLPRINT_PASSWORD ?? "demo1234");
  const response = page.waitForResponse((res) => res.url().endsWith("/api/v1/auth/login"));
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  expect((await response).status()).toBe(200);
  await expect(page).toHaveURL(/\/welcome/, { timeout: 15_000 });
}
