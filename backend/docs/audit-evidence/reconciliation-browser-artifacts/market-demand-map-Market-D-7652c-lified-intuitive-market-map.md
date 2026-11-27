# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: market-demand-map.spec.ts >> Market Demand & Role Intelligence Map Verification >> User visits /market-data and interacts with simplified, intuitive market map
- Location: e2e/market-demand-map.spec.ts:4:3

# Error details

```
Error: expect(locator).toBeVisible() failed

Locator: getByRole('heading', { name: 'Market Demand & Role Intelligence Map' })
Expected: visible
Timeout: 15000ms
Error: element(s) not found

Call log:
  - Expect "toBeVisible" getByRole('heading', { name: 'Market Demand & Role Intelligence Map' }) with timeout 15000ms
  - waiting for getByRole('heading', { name: 'Market Demand & Role Intelligence Map' })

```

```yaml
- banner:
  - link "Role Skill Framework":
    - /url: /
    - img
    - text: ROLESKILL FRAMEWORK Enterprise AI Competency & Market Intelligence
  - navigation "Primary navigation":
    - link "Career Mobility":
      - /url: /mobility
    - button "More"
  - button "Start tutorial tour": Tour
  - button "Switch to dark theme"
  - button "Customize theme"
  - link "0 day learning streak":
    - /url: /learning/streaks
    - text: 0 days
  - text: Rahul Sharma (Demo)
  - button "Sign out"
- alert
- complementary "Application sidebar":
  - button "Collapse sidebar" [expanded]: Navigation
  - navigation "Role navigation":
    - link "Assessments":
      - /url: /assessments
    - link "Skill evidence":
      - /url: /learning/validation
    - link "Learning tasks":
      - /url: /learning/tasks
    - link "Learning streaks":
      - /url: /learning/streaks
    - link "Career mobility":
      - /url: /mobility
- main:
  - heading "Market Job-Posting Datasets" [level=1]
  - paragraph: Ingest deduplicated job-posting datasets used to calculate verified Trend Ratios and period-over-period Skill Trends.
  - link "← Back to Role Generator":
    - /url: /
  - heading "Collected Dataset Summary" [level=2]
  - text: Total unique postings 0 Registered sources 0
  - paragraph:
    - text: No job-posting records collected yet. Frameworks currently report
    - strong: Insufficient data
    - text: for Skill Trend and
    - strong: Insufficient data
    - text: for Trend Ratio rather than fabricating percentages.
  - text: Viewing approved market evidence summary. CSV dataset upload and dataset management are restricted to Super Admin accounts.
```

# Test source

```ts
  1  | import { expect, test } from "@playwright/test";
  2  | 
  3  | test.describe("Market Demand & Role Intelligence Map Verification", () => {
  4  |   test("User visits /market-data and interacts with simplified, intuitive market map", async ({
  5  |     page,
  6  |   }) => {
  7  |     // 1. Sign in as Rahul Sharma
  8  |     await page.goto("/login");
  9  |     await page.getByLabel("Email address").fill("emp.finedge@rsf.local");
  10 |     await page.getByLabel("Password").fill("demo-password-123");
  11 |     await page.getByRole("button", { name: "Sign in" }).click();
  12 |     await expect(page).toHaveURL(/\/(assessments)?/);
  13 | 
  14 |     // 2. Navigate to /market-data
  15 |     await page.goto("/market-data");
  16 |     await expect(page).toHaveURL("/market-data");
  17 | 
  18 |     // 3. Verify Market Demand & Role Intelligence Map is visible
  19 |     const mapHeading = page.getByRole("heading", { name: "Market Demand & Role Intelligence Map" });
> 20 |     await expect(mapHeading).toBeVisible();
     |                              ^ Error: expect(locator).toBeVisible() failed
  21 | 
  22 |     // Verify Live Market Map badge and KPI summary chips
  23 |     await expect(page.getByText(/Live Market Map/i)).toBeVisible();
  24 |     await expect(page.getByText(/Total Corpus:/i)).toBeVisible();
  25 | 
  26 |     // 4. Verify View 1: Demand Ranking (Default View)
  27 |     await expect(page.getByRole("button", { name: /Demand Ranking/i })).toBeVisible();
  28 |     await expect(page.getByText(/Role \/ Skill Demand Ranking/i)).toBeVisible();
  29 |     await expect(page.getByText(/General Professional/i).first()).toBeVisible();
  30 | 
  31 |     // Capture screenshot of the simplified Demand Ranking view
  32 |     await page.screenshot({
  33 |       path: "test-results/market_demand_map_ranking_verified.png",
  34 |       fullPage: true,
  35 |     });
  36 | 
  37 |     // 5. Test View 2: Market Map (2×2 Quadrants)
  38 |     const map2x2Btn = page.getByRole("button", { name: /Market Map \(2×2\)/i });
  39 |     await map2x2Btn.click();
  40 |     await expect(page.getByText(/Interactive 2×2 Market Map/i)).toBeVisible();
  41 |     await expect(page.getByText(/High Demand & High Growth/i)).toBeVisible();
  42 |     await expect(page.getByText(/Core Pillars/i)).toBeVisible();
  43 | 
  44 |     await page.screenshot({
  45 |       path: "test-results/market_demand_map_2x2_verified.png",
  46 |       fullPage: true,
  47 |     });
  48 | 
  49 |     // 6. Test View 3: Growth Momentum
  50 |     const momentumBtn = page.getByRole("button", { name: /Growth Momentum/i });
  51 |     await momentumBtn.click();
  52 |     await expect(page.getByText(/Baseline \(P1\) → Recent \(P2\)/i)).toBeVisible();
  53 | 
  54 |     await page.screenshot({
  55 |       path: "test-results/market_demand_map_comparison_verified.png",
  56 |       fullPage: true,
  57 |     });
  58 | 
  59 |     // 7. Test View 4: Detailed Trend (Cleaned Candlestick)
  60 |     const detailedBtn = page.getByRole("button", { name: /Detailed Trend/i });
  61 |     await detailedBtn.click();
  62 |     await expect(page.getByText(/Detailed Trend & Spread/i)).toBeVisible();
  63 | 
  64 |     await page.screenshot({
  65 |       path: "test-results/market_demand_map_candlestick_verified.png",
  66 |       fullPage: true,
  67 |     });
  68 | 
  69 |     // 8. Verify Paginated Breakdown Table at bottom
  70 |     await expect(page.getByRole("heading", { name: /Market Role Segment Breakdown/i })).toBeVisible();
  71 |     const tableSearch = page.getByPlaceholder("Search role or industry…");
  72 |     await expect(tableSearch).toBeVisible();
  73 |     await tableSearch.fill("AI Engineer");
  74 |     await expect(page.getByRole("cell", { name: "AI Engineer", exact: false }).first()).toBeVisible();
  75 |   });
  76 | });
  77 | 
```