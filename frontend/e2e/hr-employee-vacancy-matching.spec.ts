import { test, expect, type Page } from "@playwright/test";

const SCREENSHOT_DIR = "../backend/docs/audit-evidence";

async function loginAs(page: Page, email: string, password: string) {
  await page.goto("/login");
  await page.locator("#email").fill(email);
  await page.locator('input[type="password"]').fill(password);
  await Promise.all([
    page.waitForURL((url) => !url.pathname.startsWith("/login"), { timeout: 20_000 }),
    page.locator('button[type="submit"]').click(),
  ]);
}

test.describe("HR Employee-to-Internal-Vacancy Matching Workflow", () => {
  test("HR Admin navigates from Employees & Skills through matching, explore, refresh, switch, cross-tenant rejection, and back navigation", async ({
    page,
  }) => {
    await page.setViewportSize({ width: 1440, height: 960 });

    // 1. Login as HR Admin
    await loginAs(page, "hr@finedge.demo", "demo1234");

    // 2. Navigate to Employees & Skills (/org) via sidebar navigation
    const sidebarOrgLink = page.locator('a[href="/org"]').first();
    await expect(sidebarOrgLink).toBeVisible();
    await sidebarOrgLink.click();
    await expect(page).toHaveURL(/\/org/);

    // 3. Search & select Gate Tester dd0629 (E_GATE_dd0629)
    const searchInput = page.locator('input[placeholder="Search employee by name, ID, or role…"]');
    await expect(searchInput).toBeVisible();
    await searchInput.fill("E_GATE_dd0629");

    const rowMatchLink = page.locator('a[aria-label="Match Internal Vacancies for Gate Tester dd0629"]');
    await expect(rowMatchLink).toBeVisible();
    await expect(rowMatchLink).toHaveAttribute(
      "href",
      "/mobility?tab=matching&employee_id=E_GATE_dd0629&return_to=%2Forg"
    );

    // First verify Employee Gap Analysis profile -> Match Internal Vacancies button
    const viewGapLink = page.locator('a[aria-label="View Gap Analysis"]').first();
    await expect(viewGapLink).toBeVisible();
    await viewGapLink.click();
    await expect(page).toHaveURL(/\/org\/gaps\/E_GATE_dd0629\//);

    const profileMatchBtn = page.getByRole("link", { name: "Match Internal Vacancies" });
    await expect(profileMatchBtn).toBeVisible();
    await profileMatchBtn.click();

    // 4. Verify navigation activates Internal Talent Matching tab for E_GATE_dd0629
    await expect(page).toHaveURL(/\/mobility\?tab=matching&employee_id=E_GATE_dd0629/);
    const matchingView = page.getByTestId("internal-talent-matching-view");
    await expect(matchingView).toBeVisible();

    // Verify HR Admin's personal career options / aspiration controls are NOT displayed
    await expect(page.getByText("My Career Options")).toHaveCount(0);
    await expect(page.getByRole("button", { name: /Set Aspiration/i })).toHaveCount(0);
    await expect(page.getByRole("button", { name: /Add Target Role/i })).toHaveCount(0);

    // 5. Verify Selected Employee Summary card (Name, Current Role, Department, Validated Skills)
    const summaryCard = page.getByTestId("selected-employee-summary");
    await expect(summaryCard).toBeVisible();
    await expect(summaryCard).toContainText("Gate Tester dd0629");
    await expect(summaryCard).toContainText("E_GATE_dd0629");
    await expect(summaryCard).toContainText("Financial Data Analyst");
    await expect(summaryCard).toContainText("Data & Analytics");
    await expect(summaryCard).toContainText("SQL");
    await expect(summaryCard).toContainText("L4");

    // 6. Verify >= 5 published internal vacancies and all required card details
    const vacanciesGrid = page.getByTestId("matched-vacancies-grid");
    await expect(vacanciesGrid).toBeVisible();
    const vacancyCards = page.locator('[data-testid^="vacancy-match-card-"]');
    const vacancyCount = await vacancyCards.count();
    expect(vacancyCount).toBeGreaterThanOrEqual(5);

    const eGateSummaryTexts: string[] = [];
    for (let i = 0; i < vacancyCount; i += 1) {
      const card = vacancyCards.nth(i);
      const cardText = (await card.innerText()).trim();
      eGateSummaryTexts.push(cardText);
      expect(cardText).toMatch(/\d+(\.\d+)?%/);
      await expect(card).toContainText("Required Skills");
      await expect(card).toContainText("Matched Skills");
      await expect(card).toContainText("Missing Skills");
      await expect(card).toContainText("Unassessed Skills");
      await expect(card.getByRole("button", { name: "Explore" })).toBeVisible();
    }

    await page.screenshot({
      path: `${SCREENSHOT_DIR}/hr-matching-after-fixed.png`,
      fullPage: true,
    });

    // 7. Click Explore on first vacancy and verify employee actual proficiency vs required proficiency
    await vacancyCards.first().getByRole("button", { name: "Explore" }).click();
    await expect(page.getByText("Vacancy Required Proficiency")).toBeVisible();
    await expect(page.getByText("Employee Actual Proficiency")).toBeVisible();
    await expect(page.getByText("Candidate: Gate Tester dd0629 (Financial Data Analyst)")).toBeVisible();
    await expect(page.getByText("SQL").first()).toBeVisible();
    await expect(page.getByText(/L4\s*\(Advanced/).first()).toBeVisible();

    await page.screenshot({
      path: `${SCREENSHOT_DIR}/hr-matching-explore-comparison.png`,
      fullPage: false,
    });

    // Close modal
    await page.getByRole("button", { name: "Close Comparison", exact: true }).click();
    await expect(page.getByText("Vacancy Required Proficiency")).toHaveCount(0);

    // 8. Browser refresh preserves tab=matching and selected employee E_GATE_dd0629
    await page.reload();
    await expect(page).toHaveURL(/\/mobility\?tab=matching&employee_id=E_GATE_dd0629/);
    await expect(page.getByTestId("selected-employee-summary")).toContainText("Gate Tester dd0629");
    await expect(page.getByText("My Career Options")).toHaveCount(0);
    expect(await page.locator('[data-testid^="vacancy-match-card-"]').count()).toBeGreaterThanOrEqual(5);

    // 9. Switch to another employee (E001 - Rahul Sharma) and verify matching results change
    const empSelect = page.locator("#matching-employee-select");
    await expect(empSelect).toBeVisible();
    await empSelect.selectOption("E001");
    await expect(page).toHaveURL(/employee_id=E001/);

    await expect(summaryCard).toContainText("Rahul Sharma (Demo)");
    await expect(summaryCard).toContainText("Financial Data Analyst");
    await expect(summaryCard).toContainText("Data & Analytics");
    await expect(summaryCard).toContainText("Microsoft Excel");
    await expect(summaryCard).toContainText("Python");

    const e001Cards = page.locator('[data-testid^="vacancy-match-card-"]');
    const e001CardCount = await e001Cards.count();
    expect(e001CardCount).toBeGreaterThanOrEqual(5);
    const e001SummaryTexts = await e001Cards.allInnerTexts();
    expect(e001SummaryTexts.join("\n")).not.toEqual(eGateSummaryTexts.join("\n"));
    await expect(vacanciesGrid).toContainText("33.3%");
    await expect(vacanciesGrid).toContainText("22.2%");

    await page.screenshot({
      path: `${SCREENSHOT_DIR}/hr-matching-switched-employee.png`,
      fullPage: true,
    });

    // 10. Cross-tenant employee ID (E003 in C002 MediCore) must be rejected cleanly
    await page.goto("/mobility?tab=matching&employee_id=E003");
    await expect(
      page.getByText("Access Rejected — Tenant Isolation / Authorization Policy")
    ).toBeVisible();
    await expect(page.getByTestId("matched-vacancies-grid")).toHaveCount(0);

    await page.screenshot({
      path: `${SCREENSHOT_DIR}/hr-matching-cross-tenant-rejected.png`,
      fullPage: true,
    });

    // 11. Missing / invalid employee ID handles error cleanly
    await page.goto("/mobility?tab=matching&employee_id=INVALID_EMP_999");
    await expect(page.getByText("Employee Profile Not Found")).toBeVisible();
    await expect(page.getByTestId("matched-vacancies-grid")).toHaveCount(0);

    // 12. Back to Employee Profile navigation restores the employee's profile route
    await page.goto(
      "/mobility?tab=matching&employee_id=E_GATE_dd0629&return_to=%2Forg%2Fgaps%2FE_GATE_dd0629%2FR001"
    );
    await expect(page.getByTestId("selected-employee-summary")).toContainText("Gate Tester dd0629");
    await page.getByRole("link", { name: "Back to Employee Profile" }).click();
    await expect(page).toHaveURL(/\/org\/gaps\/E_GATE_dd0629\/R001/);
  });

  test("Employee login preserves standard My Career Options and aspiration controls", async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 960 });
    await loginAs(page, "employee@finedge.demo", "demo1234");
    await page.goto("/mobility");
    await expect(page.getByRole("heading", { name: "Career Mobility Hub", exact: true })).toBeVisible();
    await expect(page.getByText("My Career Options")).toBeVisible();
    await expect(page.getByRole("button", { name: "Path Comparator" })).toBeVisible();
  });
});

