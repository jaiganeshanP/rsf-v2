import { expect, test } from "@playwright/test";

test.describe("Workforce Intelligence Dashboard (Module 13) Verification", () => {
  test("User visits /intelligence and verifies KPI cards, privacy suppression, heatmap, and pipeline", async ({
    page,
  }) => {
    // 1. Sign in as employee/manager
    await page.goto("/login");
    await page.getByLabel("Email address").fill("hr.finedge@rsf.local");
    await page.getByLabel("Password").fill("demo-password-123");
    await page.getByRole("button", { name: "Sign in" }).click();
    await expect(page).toHaveURL(/\/(org|welcome)/);

    // 2. Navigate to /intelligence
    await page.goto("/intelligence");
    await expect(page).toHaveURL("/intelligence");

    // 3. Verify Page Header
    await expect(page.getByRole("heading", { name: /Workforce Intelligence Dashboard/i })).toBeVisible();
    await expect(page.getByText(/Turn individual competency assessments into enterprise-level workforce insights/i)).toBeVisible();

    // 4. Verify Global KPI Cards
    await expect(page.getByText(/Total Headcount/i)).toBeVisible();
    await expect(page.getByText(/Active Roles/i)).toBeVisible();
    await expect(page.getByText(/Active Skills/i)).toBeVisible();
    await expect(page.getByText(/Assessed Staff/i)).toBeVisible();

    // 5. Verify Privacy Suppression Banner (Section 17.5 & 27)
    await expect(page.getByText(/Privacy Protection Active/i)).toBeVisible();
    await expect(page.getByText(/suppress groups smaller than/i)).toBeVisible();

    // 6. Verify Executive Overview Components
    await expect(page.getByText(/Workforce Skill Gap Distribution/i)).toBeVisible();
    await expect(page.getByText(/Top Skill Deficits Requiring Training Intervention/i)).toBeVisible();
    await expect(page.getByText(/Departmental Health & Assessment Coverage/i)).toBeVisible();

    // 7. Switch to Skill Coverage Heatmap Tab
    const heatmapTab = page.getByRole("button", { name: /Skill Coverage Heatmap/i });
    await expect(heatmapTab).toBeVisible();
    await heatmapTab.click();
    await expect(page.getByText(/Enterprise Skill Coverage Matrix/i)).toBeVisible();

    // 8. Switch to Mobility Pipeline Tab (Section 21.8)
    const pipelineTab = page.getByRole("button", { name: /Mobility Pipeline \(21.8\)/i });
    await expect(pipelineTab).toBeVisible();
    await pipelineTab.click();
    await expect(page.getByText(/Internal Talent Mobility & Succession Pipeline/i)).toBeVisible();
  });

  test("TC16: platform inventory filters industries and company analytics suppress small groups", async ({ page }, testInfo) => {
    await page.goto("/login");
    await page.getByLabel("Email address").fill("platform@rsf.local");
    await page.getByLabel("Password").fill("demo-password-123");
    await page.getByRole("button", { name: "Sign in" }).click();
    await expect(page).toHaveURL(/\/(admin|welcome)/);
    await page.goto("/intelligence");

    const inventory = page.getByRole("region", { name: "Role-skill mapping inventory" });
    await expect(inventory.getByText("Active Mappings")).toBeVisible();
    await expect(inventory.getByText("Total Repository")).toBeVisible();
    for (const value of [93, 78, 97]) {
      await expect(inventory.getByText(new RegExp(`· ${value} active ·`))).toBeVisible();
    }
    await page.screenshot({ path: testInfo.outputPath("tc16-mapping-inventory.png"), fullPage: true });

    await inventory.getByLabel("Industry").selectOption({ label: "Banking & Financial Services" });
    await expect(inventory.locator("li")).toHaveCount(1);
    await expect(inventory.locator("li")).toContainText(/FinEdge.*93 active/);
    await inventory.getByLabel("Organisation for workforce metrics").selectOption("C001");
    await expect(page.getByText(/Privacy Protection Active/i)).toBeVisible();
    const download = page.waitForEvent("download");
    await page.getByRole("button", { name: "Export Report" }).click();
    expect((await download).suggestedFilename()).toBe("workforce_intelligence_C001.csv");
    await page.screenshot({ path: testInfo.outputPath("tc16-filtered-and-suppressed.png"), fullPage: true });
  });
});
