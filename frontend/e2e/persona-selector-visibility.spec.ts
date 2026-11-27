import { test, expect } from "@playwright/test";

test.describe("Persona Role Selector Visibility", () => {
  test("Super admin CAN see persona preview switcher", async ({ page }) => {
    await page.goto("http://localhost:3000/login");
    await page.getByLabel("Email address").fill("superadmin@platform.demo");
    await page.getByLabel("Password").fill("demo1234");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();
    await page.waitForURL("**/welcome");
    await expect(page.getByText("Persona Dashboard Views")).toBeVisible();
  });

  test("Employee CANNOT see persona preview switcher", async ({ page }) => {
    await page.goto("http://localhost:3000/login");
    await page.getByLabel("Email address").fill("employee@finedge.demo");
    await page.getByLabel("Password").fill("demo1234");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();
    await page.waitForURL("**/welcome");
    await expect(page.getByText("Persona Dashboard Views")).toHaveCount(0);
  });

  test("Manager CANNOT see persona preview switcher", async ({ page }) => {
    await page.goto("http://localhost:3000/login");
    await page.getByLabel("Email address").fill("manager.dataanalytics@finedge.demo");
    await page.getByLabel("Password").fill("demo1234");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();
    await page.waitForURL("**/welcome");
    await expect(page.getByText("Persona Dashboard Views")).toHaveCount(0);
  });

  test("HR Admin CANNOT see persona preview switcher", async ({ page }) => {
    await page.goto("http://localhost:3000/login");
    await page.getByLabel("Email address").fill("hr@finedge.demo");
    await page.getByLabel("Password").fill("demo1234");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();
    await page.waitForURL("**/welcome");
    await expect(page.getByText("Persona Dashboard Views")).toHaveCount(0);
  });
});
