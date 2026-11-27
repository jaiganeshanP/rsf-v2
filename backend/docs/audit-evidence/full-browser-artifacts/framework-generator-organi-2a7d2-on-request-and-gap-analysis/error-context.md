# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: framework-generator.spec.ts >> organization portal: skill trend filter, archived-on-request, and gap analysis
- Location: e2e/framework-generator.spec.ts:207:1

# Error details

```
Error: expect(page).toHaveURL(expected) failed

Expected: "http://127.0.0.1:3005/"
Received: "http://127.0.0.1:3005/org"
Timeout:  15000ms

Call log:
  - Expect "toHaveURL" with timeout 15000ms
    5 × locator resolved to <html lang="en">…</html>
      - unexpected value "http://127.0.0.1:3005/login"
    28 × locator resolved to <html lang="en">…</html>
       - unexpected value "http://127.0.0.1:3005/org"

```

```yaml
- banner:
  - link "Role Skill Framework":
    - /url: /
    - img
    - text: ROLESKILL FRAMEWORK Enterprise AI Competency & Market Intelligence
  - navigation "Primary navigation":
    - link "Role Generator":
      - /url: /
    - link "Market Data":
      - /url: /market-data
    - link "Organization Portal":
      - /url: /org
    - link "Career Mobility":
      - /url: /mobility
    - button "More"
  - button "Start tutorial tour": Tour
  - button "Switch to dark theme"
  - button "Customize theme"
  - link "0 day learning streak":
    - /url: /learning/streaks
    - text: 0 days
  - text: FinEdge HR Admin (Demo)
  - button "Sign out"
- alert
- complementary "Application sidebar":
  - button "Collapse sidebar" [expanded]: Navigation
  - navigation "Role navigation":
    - link "Role frameworks":
      - /url: /
    - link "Organisation":
      - /url: /org
    - link "Team validation":
      - /url: /manager
    - link "Workforce intelligence":
      - /url: /intelligence
    - link "Workforce planning (not built)":
      - /url: /planning
    - link "Framework evolution (not built)":
      - /url: /evolution
    - link "Organisation setup & reviews":
      - /url: /org/manage
    - link "Skill Library":
      - /url: /skills
    - link "Data management":
      - /url: /data-management
- main:
  - heading "Organization Portal — Role Architecture & Skill Gaps" [level=1]
  - paragraph: Scoped to C001 (hr_admin). Active role mappings only by default.
  - text: Search Role (Title, ID, Family)
  - searchbox "Search Role (Title, ID, Family)"
  - text: Department
  - combobox "Department":
    - option "All departments" [selected]
    - option "Data & Analytics"
    - option "Technology & Engineering"
    - option "Risk & Compliance"
    - option "Product & Operations"
  - text: Skill Trend Filter
  - combobox "Skill Trend Filter":
    - option "All active trends" [selected]
    - option "Current"
    - option "Emerging"
    - option "Declining"
  - heading "Organization Roles (12)" [level=2]
  - link "R001 Mid-level Financial Data Analyst FinEdge Technologies · Data & Analytics 12 active skills +1 archived":
    - /url: /org/roles/R001
    - text: R001 Mid-level
    - heading "Financial Data Analyst" [level=3]
    - paragraph: FinEdge Technologies · Data & Analytics
    - text: 12 active skills +1 archived
  - link "R002 Mid-level BI Analyst FinEdge Technologies · Data & Analytics 11 active skills":
    - /url: /org/roles/R002
    - text: R002 Mid-level
    - heading "BI Analyst" [level=3]
    - paragraph: FinEdge Technologies · Data & Analytics
    - text: 11 active skills
  - link "R003 Mid-level Credit Risk Analyst FinEdge Technologies · Data & Analytics 9 active skills +1 archived":
    - /url: /org/roles/R003
    - text: R003 Mid-level
    - heading "Credit Risk Analyst" [level=3]
    - paragraph: FinEdge Technologies · Data & Analytics
    - text: 9 active skills +1 archived
  - link "R004 Mid-level Backend Developer FinEdge Technologies · Technology & Engineering 10 active skills":
    - /url: /org/roles/R004
    - text: R004 Mid-level
    - heading "Backend Developer" [level=3]
    - paragraph: FinEdge Technologies · Technology & Engineering
    - text: 10 active skills
  - link "R005 Mid-level Frontend Developer FinEdge Technologies · Technology & Engineering 8 active skills +1 archived":
    - /url: /org/roles/R005
    - text: R005 Mid-level
    - heading "Frontend Developer" [level=3]
    - paragraph: FinEdge Technologies · Technology & Engineering
    - text: 8 active skills +1 archived
  - link "R006 Mid-level QA Automation Engineer FinEdge Technologies · Technology & Engineering 6 active skills":
    - /url: /org/roles/R006
    - text: R006 Mid-level
    - heading "QA Automation Engineer" [level=3]
    - paragraph: FinEdge Technologies · Technology & Engineering
    - text: 6 active skills
  - link "R007 Mid-level Compliance Analyst FinEdge Technologies · Risk & Compliance 6 active skills":
    - /url: /org/roles/R007
    - text: R007 Mid-level
    - heading "Compliance Analyst" [level=3]
    - paragraph: FinEdge Technologies · Risk & Compliance
    - text: 6 active skills
  - link "R008 Mid-level AML Analyst FinEdge Technologies · Risk & Compliance 6 active skills":
    - /url: /org/roles/R008
    - text: R008 Mid-level
    - heading "AML Analyst" [level=3]
    - paragraph: FinEdge Technologies · Risk & Compliance
    - text: 6 active skills
  - link "R009 Mid-level Operational Risk Analyst FinEdge Technologies · Risk & Compliance 6 active skills":
    - /url: /org/roles/R009
    - text: R009 Mid-level
    - heading "Operational Risk Analyst" [level=3]
    - paragraph: FinEdge Technologies · Risk & Compliance
    - text: 6 active skills
  - link "R010 Mid-level Product Analyst FinEdge Technologies · Product & Operations 7 active skills":
    - /url: /org/roles/R010
    - text: R010 Mid-level
    - heading "Product Analyst" [level=3]
    - paragraph: FinEdge Technologies · Product & Operations
    - text: 7 active skills
  - link "R011 Mid-level Business Operations Analyst FinEdge Technologies · Product & Operations 6 active skills":
    - /url: /org/roles/R011
    - text: R011 Mid-level
    - heading "Business Operations Analyst" [level=3]
    - paragraph: FinEdge Technologies · Product & Operations
    - text: 6 active skills
  - link "R012 Mid-level Product Manager FinEdge Technologies · Product & Operations 6 active skills":
    - /url: /org/roles/R012
    - text: R012 Mid-level
    - heading "Product Manager" [level=3]
    - paragraph: FinEdge Technologies · Product & Operations
    - text: 6 active skills
  - heading "Employee Skill Gaps & Assessments" [level=2]
  - table:
    - rowgroup:
      - row "Employee Assigned Role Data Label Action":
        - columnheader "Employee"
        - columnheader "Assigned Role"
        - columnheader "Data Label"
        - columnheader "Action"
    - rowgroup:
      - row "Rahul Sharma (Demo) (E001) Financial Data Analyst (R001) Demo data Preview Employee View View Gap Analysis":
        - cell "Rahul Sharma (Demo) (E001)"
        - cell "Financial Data Analyst (R001)"
        - cell "Demo data"
        - cell "Preview Employee View View Gap Analysis":
          - link "Preview Employee View":
            - /url: /org/preview/E001
          - link "View Gap Analysis":
            - /url: /org/gaps/E001/R001
      - row "Priya Nair (Demo) (E002) Backend Developer (R004) Demo data Preview Employee View View Gap Analysis":
        - cell "Priya Nair (Demo) (E002)"
        - cell "Backend Developer (R004)"
        - cell "Demo data"
        - cell "Preview Employee View View Gap Analysis":
          - link "Preview Employee View":
            - /url: /org/preview/E002
          - link "View Gap Analysis":
            - /url: /org/gaps/E002/R004
      - row "FinEdge Manager (Demo) (M001) Financial Data Analyst (R001) Demo data Preview Employee View View Gap Analysis":
        - cell "FinEdge Manager (Demo) (M001)"
        - cell "Financial Data Analyst (R001)"
        - cell "Demo data"
        - cell "Preview Employee View View Gap Analysis":
          - link "Preview Employee View":
            - /url: /org/preview/M001
          - link "View Gap Analysis":
            - /url: /org/gaps/M001/R001
```

# Test source

```ts
  114 |     "Pixel ID",
  115 |     "Role Name",
  116 |     "Domain",
  117 |     "Industry",
  118 |     "Approval ID",
  119 |     "Skill ID",
  120 |     "Skill Name",
  121 |     "Skill Nature",
  122 |     "Tools & Key Utilities",
  123 |     "Practice / Workflow",
  124 |     "Skill Category",
  125 |     "Skill Type",
  126 |     "Required Level",
  127 |     "Required Proficiency",
  128 |     "Importance",
  129 |     "Skill Trend",
  130 |     "Trend Ratio",
  131 |     "Market Frequency",
  132 |     "Confidence Score",
  133 |     "Validation",
  134 |   ]);
  135 |   await expect(page.locator("tbody").getByText("On-Page SEO", { exact: true })).toBeVisible();
  136 |   await expect(page.locator("tbody").getByText("Active Directory")).toHaveCount(0);
  137 |   await expect(page.locator("tbody").getByText("COM-001", { exact: true })).toBeVisible();
  138 |   await expect(page.locator("tbody").getByText("Common Foundational").first()).toBeVisible();
  139 |   await expect(page.locator("tbody").getByText("Role-Specific").first()).toBeVisible();
  140 |   await expect(page.locator("tbody").getByText("Pending approval").first()).toBeVisible();
  141 |   await expect(page.locator("tbody").getByText("Insufficient data")).toHaveCount(0);
  142 | 
  143 |   // Verify rich hover card on Required Level
  144 |   const firstRow = page.locator("tbody tr").first();
  145 |   await firstRow.locator(".group\\/req").hover();
  146 |   await expect(firstRow.getByText(/L1 · Foundation Required/i)).toBeVisible();
  147 |   await expect(firstRow.getByText("Supervision / Autonomy:")).toBeVisible();
  148 | 
  149 |   // Filter table by Skill Type = Common Foundational
  150 |   await page.getByLabel("Skill Type").selectOption("Common Foundational");
  151 |   await expect(page.getByText(/Showing 16 of /)).toBeVisible();
  152 |   await page.getByRole("button", { name: "Clear table filters" }).click();
  153 | 
  154 |   // 3. Navigate back and test ambiguity clarification for Backend Developer
  155 |   await page.getByRole("link", { name: /Search another role/i }).click();
  156 |   await expect(page).toHaveURL("/");
  157 |   await page.getByLabel("Job Role", { exact: true }).fill("Backend Developer");
  158 |   await page.getByRole("button", { name: "Generate Framework" }).click();
  159 | 
  160 |   await expect(page.getByText("Clarification needed")).toBeVisible();
  161 |   await page
  162 |     .getByRole("region", { name: "Role context clarification" })
  163 |     .getByRole("button", { name: /Information Technology Services/i })
  164 |     .click();
  165 | 
  166 |   await expect(page).toHaveURL(/\/frameworks\/FW-/);
  167 |   await expect(page.getByRole("heading", { name: "Backend Developer" })).toBeVisible();
  168 |   await expect(page.getByText("By Role Skill Framework")).toBeVisible();
  169 | 
  170 |   // 4. Filter the framework table by skill name
  171 |   await page.getByLabel("Filter Skill / Pixel ID").fill("REST API");
  172 |   await expect(page.getByText(/Showing 1 of /)).toBeVisible();
  173 |   await page.getByRole("button", { name: "Clear table filters" }).click();
  174 | 
  175 |   // 5. Verify Global Sources & Admin Portal are hidden for regular user and Market Data is read-only
  176 |   await expect(page.getByRole("link", { name: "Global Sources", exact: true })).toHaveCount(0);
  177 |   await expect(page.getByRole("link", { name: "Admin Portal", exact: true })).toHaveCount(0);
  178 | 
  179 |   await page.getByRole("link", { name: "Market Data", exact: true }).click();
  180 |   await expect(page).toHaveURL("/market-data");
  181 |   await expect(page.getByRole("heading", { name: "Market Job-Posting Datasets" })).toBeVisible();
  182 |   await expect(page.getByText(/restricted to Super Admin/i)).toBeVisible();
  183 | 
  184 |   // 6. Sign in as Super Admin and verify Global Sources + CSV upload access
  185 |   await page.getByRole("button", { name: "Sign out" }).click();
  186 |   await page.goto("/login");
  187 |   await page.getByLabel("Email address").fill("platform@rsf.local");
  188 |   await page.getByLabel("Password").fill("demo-password-123");
  189 |   await page.getByRole("button", { name: "Sign in" }).click();
  190 |   await expect(page).toHaveURL("/");
  191 |   await expect(page.getByRole("link", { name: "Global Sources", exact: true })).toBeVisible();
  192 |   await expect(page.getByRole("link", { name: "Admin Portal", exact: true })).toBeVisible();
  193 | 
  194 |   await page.getByRole("link", { name: "Market Data", exact: true }).click();
  195 |   await expect(page.getByRole("heading", { name: /Upload Job Postings CSV/i })).toBeVisible();
  196 | 
  197 |   await page.getByRole("link", { name: "Global Sources", exact: true }).click();
  198 |   await expect(page).toHaveURL("/sources");
  199 |   await expect(
  200 |     page.getByRole("heading", { name: /Global Source Management & Collection Engine/i })
  201 |   ).toBeVisible();
  202 |   await expect(page.getByText(/of 52\d+ registered websites/i)).toBeVisible();
  203 |   await page.getByLabel("Filter by Source Status").selectOption("BLOCKED");
  204 |   await expect(page.getByText("indeed.com").first()).toBeVisible();
  205 | });
  206 | 
  207 | test("organization portal: skill trend filter, archived-on-request, and gap analysis", async ({
  208 |   page,
  209 | }) => {
  210 |   await page.goto("/login");
  211 |   await page.getByLabel("Email address").fill("hr.finedge@rsf.local");
  212 |   await page.getByLabel("Password").fill("demo-password-123");
  213 |   await page.getByRole("button", { name: "Sign in" }).click();
> 214 |   await expect(page).toHaveURL("/");
      |                      ^ Error: expect(page).toHaveURL(expected) failed
  215 | 
  216 |   await page.getByRole("link", { name: "Organization Portal", exact: true }).click();
  217 |   await expect(page).toHaveURL("/org");
  218 | 
  219 |   // Filter roles by Skill Trend = Declining
  220 |   await page.getByLabel("Skill Trend Filter").selectOption("Declining");
  221 |   await expect(page.getByText("Financial Data Analyst").first()).toBeVisible();
  222 | 
  223 |   // Open R001 Financial Data Analyst and open Archived Skills panel
  224 |   await page.getByRole("link", { name: /Financial Data Analyst/i }).first().click();
  225 |   await expect(page).toHaveURL("/org/roles/R001");
  226 |   await page.getByRole("button", { name: /\+1 archived/i }).click();
  227 |   await expect(page.getByText(/PX-R001-S057/)).toBeVisible();
  228 | 
  229 |   // Go to Gap Analysis for E001
  230 |   await page.getByRole("link", { name: "Organization Portal", exact: true }).click();
  231 |   await expect(page).toHaveURL("/org");
  232 |   await page.getByRole("link", { name: "View Gap Analysis" }).first().click();
  233 |   await expect(page).toHaveURL(/\/org\/gaps\/E001\/R001/);
  234 |   await expect(page.getByText("Demo data").first()).toBeVisible();
  235 |   await expect(page.getByText("Not assessed (—)").first()).toBeVisible();
  236 |   await expect(page.getByText("Career Planning & Promotion Pathway")).toBeVisible();
  237 |   await expect(page.getByText("Promotion Readiness:")).toBeVisible();
  238 | });
  239 | 
  240 | test("forgot password flow updates user password and signs in cleanly", async ({ page }) => {
  241 |   const email = `reset-${Date.now()}@example.com`;
  242 |   await page.goto("/signup");
  243 |   await page.getByLabel("Full name").fill("Reset E2E User");
  244 |   await page.getByLabel("Email address").fill(email);
  245 |   await page.getByLabel("Password (minimum 8 characters)").fill("initialpass123");
  246 |   await page.getByLabel("Confirm password").fill("initialpass123");
  247 |   await page.getByRole("button", { name: "Create account" }).click();
  248 |   await expect(page).toHaveURL("/");
  249 | 
  250 |   await page.getByRole("button", { name: "Sign out" }).click();
  251 |   await page.goto("/login");
  252 |   await page.getByRole("link", { name: "Forgot password?" }).click();
  253 |   await expect(page).toHaveURL("/forgot-password");
  254 | 
  255 |   await page.getByLabel("Email address").fill(email);
  256 |   await page.getByRole("button", { name: "Send reset link" }).click();
  257 |   await expect(page.getByLabel("Reset Token")).toBeVisible();
  258 | 
  259 |   await page.getByLabel("New password (minimum 8 characters)").fill("updatedpass789");
  260 |   await page.getByLabel("Confirm new password").fill("updatedpass789");
  261 |   await page.getByRole("button", { name: "Update password" }).click();
  262 |   await expect(page.getByRole("button", { name: "Return to Sign in" })).toBeVisible();
  263 | 
  264 |   await page.getByRole("button", { name: "Return to Sign in" }).click();
  265 |   await expect(page).toHaveURL("/login");
  266 |   await page.getByLabel("Email address").fill(email);
  267 |   await page.getByLabel("Password").fill("updatedpass789");
  268 |   await page.getByRole("button", { name: "Sign in" }).click();
  269 |   await expect(page).toHaveURL("/");
  270 |   await expect(page.getByText("Reset E2E User")).toBeVisible();
  271 | });
  272 | 
  273 | test("interactive tutorial tour guides user through key functionalities with skip option", async ({
  274 |   page,
  275 | }) => {
  276 |   await page.goto("/");
  277 | 
  278 |   // Verify Tour button in header
  279 |   const tourBtn = page.getByRole("button", { name: /Start tutorial tour/i });
  280 |   await expect(tourBtn).toBeVisible();
  281 |   await tourBtn.click();
  282 | 
  283 |   // Dialog opens showing Step 1 of 8
  284 |   const tourDialog = page.getByRole("dialog", { name: /Tutorial Tour/i });
  285 |   await expect(tourDialog).toBeVisible();
  286 |   await expect(tourDialog.getByText(/Step 1 of 8/i)).toBeVisible();
  287 |   await expect(tourDialog.getByText("Welcome to Role Skill Framework (RSF)")).toBeVisible();
  288 | 
  289 |   // Advance to Step 2
  290 |   await tourDialog.getByRole("button", { name: "Next" }).click();
  291 |   await expect(tourDialog.getByText(/Step 2 of 8/i)).toBeVisible();
  292 |   await expect(tourDialog.getByText("macOS-Style Navigation Dock")).toBeVisible();
  293 | 
  294 |   // Test Back button returning to Step 1
  295 |   await tourDialog.getByRole("button", { name: "Back" }).click();
  296 |   await expect(tourDialog.getByText(/Step 1 of 8/i)).toBeVisible();
  297 | 
  298 |   // Test Skip button closing the tour cleanly
  299 |   await tourDialog.getByRole("button", { name: "Skip", exact: true }).click();
  300 |   await expect(tourDialog).not.toBeVisible();
  301 | 
  302 |   // Verify re-opening tour and using close (X) skip option
  303 |   await tourBtn.click();
  304 |   await expect(tourDialog).toBeVisible();
  305 |   await page.getByRole("button", { name: "Skip tutorial tour" }).click();
  306 |   await expect(tourDialog).not.toBeVisible();
  307 | });
  308 | 
  309 | 
  310 | 
```