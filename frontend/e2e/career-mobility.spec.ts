import { expect, test } from "@playwright/test";

test.describe("Career Mobility Hub (CM-01 through CM-16) Verification", () => {
  test("User visits /mobility and verifies navigation, tabs, comparator, and governance queue", async ({
    page,
  }) => {
    // 1. Sign in as HR Admin to verify all Career Mobility Hub tabs & governance
    await page.goto("/login");
    await page.getByLabel("Email address").fill("hr@finedge.demo");
    await page.getByLabel("Password").fill("demo1234");
    await page.getByRole("button", { name: "Sign in" }).click();
    await expect(page).toHaveURL(/\/(org|welcome)/);

    // 2. Navigate to /mobility
    await page.goto("/mobility");
    await expect(page).toHaveURL("/mobility");

    // 3. Verify Page Header & Branding
    await expect(page.getByRole("heading", { name: /Career Mobility Hub/i })).toBeVisible();
    await expect(page.getByText(/Transparent, competency-based career pathing/i)).toBeVisible();

    // 4. Verify Tabs
    const myOptionsTab = page.getByRole("button", { name: /My Career Options/i });
    const comparatorTab = page.getByRole("button", { name: /Path Comparator/i });
    const teamMobilityTab = page.getByRole("button", { name: /Team Mobility/i });
    const governanceTab = page.getByRole("button", { name: /Governance Queue/i });

    await expect(myOptionsTab).toBeVisible();
    await expect(comparatorTab).toBeVisible();
    await expect(teamMobilityTab).toBeVisible();
    await expect(governanceTab).toBeVisible();

    // 5. Switch to Path Comparator tab (CM-05/06)
    await comparatorTab.click();
    await expect(page.getByText(/Role-to-Role Skill Comparator/i)).toBeVisible();

    // Verify Comparator Controls
    await expect(page.getByText(/Source Role \(From\)/i)).toBeVisible();
    await expect(page.getByText(/Target Role \(To\)/i)).toBeVisible();

    // 6. Switch to Governance Queue tab (CM-16)
    await governanceTab.click();
    await expect(page.getByText(/Official Career Move Decision Queue/i)).toBeVisible();

    // 7. Switch to Team Mobility tab
    await teamMobilityTab.click();
    await expect(page.getByText(/Team Career Mobility & Shared Aspirations/i)).toBeVisible();

    // 8. Return to My Career Options
    await myOptionsTab.click();
    await expect(page.getByText(/Recorded Career Aspirations/i)).toBeVisible();
  });
});
