# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: skill-library-uat.spec.ts >> Skill Library disposable PostgreSQL UAT >> global and company create, edit, archive, restore and refresh
- Location: e2e/skill-library-uat.spec.ts:26:3

# Error details

```
Error: expect(locator).toBeVisible() failed

Locator: getByRole('region', { name: 'Skill editor' }).getByText('Perform the browser check', { exact: true })
Expected: visible
Timeout: 15000ms
Error: element(s) not found

Call log:
  - Expect "toBeVisible" getByRole('region', { name: 'Skill editor' }).getByText('Perform the browser check', { exact: true }) with timeout 15000ms
  - waiting for getByRole('region', { name: 'Skill editor' }).getByText('Perform the browser check', { exact: true })

```

```yaml
- complementary "Application sidebar":
  - link "Role Skill Framework":
    - /url: /
  - button "Collapse sidebar" [expanded]
  - button "Search navigation": Search pages
  - navigation "Role navigation":
    - paragraph: Workspace
    - link "Role frameworks":
      - /url: /
    - link "Market data":
      - /url: /market-data
    - link "Organisation":
      - /url: /org
    - link "Career mobility":
      - /url: /mobility
    - paragraph: Management
    - link "Team validation":
      - /url: /manager
    - link "Workforce intelligence":
      - /url: /intelligence
    - link "Workforce planning":
      - /url: /planning
    - link "Framework evolution":
      - /url: /evolution
    - link "Skill Library":
      - /url: /skills
    - link "Evidence sources":
      - /url: /sources
    - link "Organisation setup & reviews":
      - /url: /org/manage
    - link "Data management":
      - /url: /data-management
    - link "Governance":
      - /url: /admin
  - paragraph: Platform Admin (Demo)
  - paragraph: platform admin workspace
- banner:
  - button "Toggle sidebar" [expanded]
  - paragraph: Skill Library
  - paragraph: Your skills. Your next step.
  - button "More"
  - button "Start tutorial tour": Tour
  - button "Switch to dark theme"
  - button "Customize theme"
  - text: Platform Admin (Demo)
  - button "Sign out"
- main:
  - heading "Skill Library" [level=1]
  - paragraph: Master skill definitions, aliases and mapping history
  - button "Export CSV"
  - button "Export Excel"
  - text: Import CSV / Excel
  - button "Import skills"
  - button "Create company skill"
  - button "Create skill"
  - paragraph:
    - strong: 60 active skills
    - text: · The active count reflects role mappings in the selected library view. Include Archived shows archived and unmapped skills.
  - text: Library view
  - combobox "Library view":
    - option "Master library (all companies)" [selected]
    - option "My organisation"
  - text: Search skills
  - textbox "Search skills":
    - /placeholder: Name or synonym
    - text: Browser Alias 1795081890648
  - text: Category
  - combobox "Category":
    - option "All categories"
    - option "Frameworks & Technologies"
    - option "Industry Knowledge"
    - option "Programming & Query Languages"
    - option "Software & Platforms"
    - option "Technical" [selected]
    - option "Technical Methods"
    - option "Tools & Applications"
  - text: Type
  - combobox "Type":
    - option "All types"
    - option "Technical" [selected]
    - option "Technical / functional / industry"
  - checkbox "Include Archived" [checked]
  - text: Include Archived
  - region "Skill editor":
    - heading "Edit skill" [level=2]
    - paragraph: Fields use the authorised Skill Library taxonomy. IDs are assigned only after server-side identity checks pass.
    - text: Skill Name
    - textbox "name": UAT Browser Company 1795081890648
    - text: Searches canonical names, aliases, archives and permitted scopes after you pause typing. Category
    - combobox "Category":
      - option "Frameworks & Technologies"
      - option "Functional"
      - option "Industry Knowledge"
      - option "Programming & Query Languages"
      - option "Software & Platforms"
      - option "Technical" [selected]
      - option "Technical Methods"
      - option "Tools & Applications"
    - text: Skill Type
    - combobox "Skill Type":
      - option "Functional"
      - option "Technical" [selected]
      - option "Technical / functional / industry"
    - text: Definition
    - textbox "definition": Disposable company definition
    - region "Relationships":
      - heading "Relationships" [level=3]
      - paragraph: Select existing Skill IDs; parent and related skills are validated against your authorised tenant scope.
      - text: Search existing skills
      - textbox "Search existing skills":
        - /placeholder: Skill ID, name, or status
      - text: Parent Skill
      - combobox "Parent Skill":
        - option "No parent skill" [selected]
        - option "S064 · AI Model Risk Management · Active"
        - option "S065 · AI-Assisted Clinical Documentation Review · Active"
        - option "S011 · AML Transaction Monitoring · Active"
        - option "S042 · API Integration · Active"
        - option "S023 · AWS Cloud Services · Active"
        - option "S040 · Agile Delivery · Active"
        - option "S054 · AngularJS (1.x) · Archived (all roles)"
        - option "S036 · Apache Spark · Active"
        - option "S019 · Automated Testing · Active"
        - option "S024 · CI/CD · Active"
        - option "S031 · Clinical Data Quality · Active"
        - option "S029 · Clinical Data Standards · Active"
        - option "S034 · Clinical Workflow Analysis · Active"
        - option "S062 · Cloud Cost Management (FinOps) · Active"
        - option "S037 · Cloud Data Warehousing · Active"
        - option "S010 · Credit Risk Analysis · Active"
        - option "S048 · Crystal Reports · Active"
        - option "S043 · Data Governance · Active"
        - option "S060 · Data Lakehouse Table Formats (Iceberg / Delta Lake) · Active"
        - option "S007 · Data Modelling · Active"
        - option "S021 · Docker · Active"
        - option "S008 · ETL Processes · Active"
        - option "S028 · Electronic Health Records (EHR) · Active"
        - option "S046 · Excel VBA Macros · Active"
        - option "S009 · Generative AI for Data Analytics · Active"
        - option "S020 · Git · Active"
        - option "S027 · HL7 FHIR · Active"
        - option "S055 · Hadoop MapReduce · Archived (all roles)"
        - option "S030 · Healthcare Data Privacy · Active"
        - option "S032 · Healthcare Interoperability · Active"
        - option "S056 · ICD-9-CM Coding · Archived (all roles)"
        - option "S063 · ISO 20022 Payment Data · Active"
        - option "S052 · Informatica PowerCenter · Active"
        - option "S044 · Information Security Fundamentals · Active"
        - option "S013 · Java · Active"
        - option "S014 · JavaScript · Active"
        - option "S022 · Kubernetes · Active"
        - option "S057 · LIBOR Rate Reporting · Archived (all roles)"
        - option "S025 · Linux Administration · Active"
        - option "S035 · Machine Learning · Active"
        - option "S003 · Microsoft Excel · Active"
        - option "S026 · Monitoring & Observability · Active"
        - option "S017 · Node.js · Active"
        - option "S061 · OpenTelemetry · Active"
        - option "S004 · Power BI · Active"
        - option "S038 · Product Analytics · Active"
        - option "S041 · Project Planning · Active"
        - option "S051 · Puppet Configuration Management · Active"
        - option "S002 · Python · Active"
        - option "S053 · Python 2 · Archived (all roles)"
      - combobox "Add Related Skill":
        - option "Select related skill" [selected]
        - option "S064 · AI Model Risk Management · Active"
        - option "S065 · AI-Assisted Clinical Documentation Review · Active"
        - option "S011 · AML Transaction Monitoring · Active"
        - option "S042 · API Integration · Active"
        - option "S023 · AWS Cloud Services · Active"
        - option "S040 · Agile Delivery · Active"
        - option "S054 · AngularJS (1.x) · Archived (all roles)"
        - option "S036 · Apache Spark · Active"
        - option "S019 · Automated Testing · Active"
        - option "S024 · CI/CD · Active"
        - option "S031 · Clinical Data Quality · Active"
        - option "S029 · Clinical Data Standards · Active"
        - option "S034 · Clinical Workflow Analysis · Active"
        - option "S062 · Cloud Cost Management (FinOps) · Active"
        - option "S037 · Cloud Data Warehousing · Active"
        - option "S010 · Credit Risk Analysis · Active"
        - option "S048 · Crystal Reports · Active"
        - option "S043 · Data Governance · Active"
        - option "S060 · Data Lakehouse Table Formats (Iceberg / Delta Lake) · Active"
        - option "S007 · Data Modelling · Active"
        - option "S021 · Docker · Active"
        - option "S008 · ETL Processes · Active"
        - option "S028 · Electronic Health Records (EHR) · Active"
        - option "S046 · Excel VBA Macros · Active"
        - option "S009 · Generative AI for Data Analytics · Active"
        - option "S020 · Git · Active"
        - option "S027 · HL7 FHIR · Active"
        - option "S055 · Hadoop MapReduce · Archived (all roles)"
        - option "S030 · Healthcare Data Privacy · Active"
        - option "S032 · Healthcare Interoperability · Active"
        - option "S056 · ICD-9-CM Coding · Archived (all roles)"
        - option "S063 · ISO 20022 Payment Data · Active"
        - option "S052 · Informatica PowerCenter · Active"
        - option "S044 · Information Security Fundamentals · Active"
        - option "S013 · Java · Active"
        - option "S014 · JavaScript · Active"
        - option "S022 · Kubernetes · Active"
        - option "S057 · LIBOR Rate Reporting · Archived (all roles)"
        - option "S025 · Linux Administration · Active"
        - option "S035 · Machine Learning · Active"
        - option "S003 · Microsoft Excel · Active"
        - option "S026 · Monitoring & Observability · Active"
        - option "S017 · Node.js · Active"
        - option "S061 · OpenTelemetry · Active"
        - option "S004 · Power BI · Active"
        - option "S038 · Product Analytics · Active"
        - option "S041 · Project Planning · Active"
        - option "S051 · Puppet Configuration Management · Active"
        - option "S002 · Python · Active"
        - option "S053 · Python 2 · Archived (all roles)"
      - button "Add related skill" [disabled]
    - region "Aliases":
      - heading "Approved aliases" [level=3]
      - text: Browser Alias 1795081890648
      - button "Remove alias Browser Alias 1795081890648": ×
      - textbox "Add Alias"
      - button "Add alias" [disabled]
    - region "Proficiency definitions":
      - heading "Proficiency definitions (approved L1–L5 scale)" [level=3]
      - paragraph: Describe observable performance for each level. If you define one level, define all five.
      - text: L1
      - textbox "L1 Definition": L1 completes the browser check with observable evidence.
      - text: L2
      - textbox "L2 Definition": L2 completes the browser check with observable evidence.
      - text: L3
      - textbox "L3 Definition": L3 completes the browser check with observable evidence.
      - text: L4
      - textbox "L4 Definition": L4 completes the browser check with observable evidence.
      - text: L5
      - textbox "L5 Definition": L5 completes the browser check with observable evidence.
    - region "Assessment criteria":
      - heading "Assessment criteria" [level=3]
      - paragraph: Capture evidence, approved methods and measurable outcomes.
      - group "Assessment methods":
        - text: Assessment methods
        - checkbox "Work sample" [checked]
        - text: Work sample
        - checkbox "Practical demonstration"
        - text: Practical demonstration
        - checkbox "Knowledge assessment"
        - text: Knowledge assessment
        - checkbox "Manager observation"
        - text: Manager observation
        - checkbox "Portfolio review"
        - text: Portfolio review
        - checkbox "Credential verification"
        - text: Credential verification
      - text: Perform the browser check
      - button "Remove evidence Perform the browser check": ×
      - textbox "Add Evidence"
      - button "Add evidence" [disabled]
      - text: Completes the check without a material error
      - button "Remove outcome Completes the check without a material error": ×
      - textbox "Add Measurable Outcome"
      - button "Add outcome" [disabled]
    - region "Source evidence":
      - heading "Source evidence" [level=3]
      - text: Source Type
      - combobox "Source Type":
        - option "Not recorded" [selected]
        - option "Master Library"
        - option "Organisation"
        - option "Industry Framework"
        - option "Licensed Dataset"
        - option "Market Research"
        - option "Job Analysis"
      - text: Reference URL or document
      - textbox "Source Reference":
        - /placeholder: https://… or document:…
      - text: Evidence
      - textbox "Source Evidence"
      - text: Review Date
      - textbox "Review Date": 2027-02-20
    - region "Skill identity matches":
      - paragraph: No existing equivalent found. The backend checks again before assigning an ID.
    - button "Save skill"
    - button "Cancel"
  - paragraph: 1 skills found
  - table:
    - rowgroup:
      - row "Skill Category / type Status Roles mapped Archived mappings Actions":
        - columnheader "Skill"
        - columnheader "Category / type"
        - columnheader "Status"
        - columnheader "Roles mapped"
        - columnheader "Archived mappings"
        - columnheader "Actions"
    - rowgroup:
      - row "UAT Browser Company 1795081890648 CS8175171c96f544aea0ba5b59c9 · Company · v1 Technical Technical Archived (all roles) 0 0 Edit Archive":
        - cell "UAT Browser Company 1795081890648 CS8175171c96f544aea0ba5b59c9 · Company · v1":
          - button "UAT Browser Company 1795081890648"
          - text: CS8175171c96f544aea0ba5b59c9 · Company · v1
        - cell "Technical Technical"
        - cell "Archived (all roles)"
        - cell "0"
        - cell "0"
        - cell "Edit Archive":
          - button "Edit"
          - button "Archive"
- alert
```

# Test source

```ts
  1   | import { test, expect, type Page } from "@playwright/test";
  2   | 
  3   | const enabled = process.env.RSF_DISPOSABLE_UAT === "1";
  4   | 
  5   | async function login(page: Page, account: string) {
  6   |   await page.goto("/login");
  7   |   await page.getByLabel("Email address").fill(account);
  8   |   await page.getByLabel("Password", { exact: true }).fill("demo-password-123");
  9   |   await page.getByRole("button", { name: "Sign in", exact: true }).click();
  10  |   await expect(page.getByRole("button", { name: "Sign out", exact: true })).toBeVisible();
  11  |   await page.goto("/skills");
  12  | }
  13  | 
  14  | async function findSkill(page: Page, name: string) {
  15  |   await page.getByLabel("Include Archived").check();
  16  |   await page.getByLabel("Search skills").fill(name);
  17  |   const row = page.getByRole("row").filter({ hasText: name });
  18  |   await expect(row).toHaveCount(1);
  19  |   return row;
  20  | }
  21  | 
  22  | test.describe("Skill Library disposable PostgreSQL UAT", () => {
  23  |   test.skip(!enabled, "Requires the dedicated disposable UAT frontend.");
  24  |   test.setTimeout(150_000);
  25  | 
  26  |   test("global and company create, edit, archive, restore and refresh", async ({ page }, info) => {
  27  |     const suffix = Date.now();
  28  |     const globalName = `UAT Browser Global ${suffix}`;
  29  |     const companyName = `UAT Browser Company ${suffix}`;
  30  |     const alias = `Browser Alias ${suffix}`;
  31  |     await login(page, "platform@rsf.local");
  32  |     await page.getByRole("button", { name: "Create skill", exact: true }).click();
  33  |     let editor = page.getByRole("region", { name: "Skill editor" });
  34  |     await editor.getByLabel("name", { exact: true }).fill(globalName);
  35  |     await editor.getByLabel("definition", { exact: true }).fill("Disposable global definition");
  36  |     await editor.getByRole("button", { name: "Save skill" }).click();
  37  |     await expect(page.getByRole("status").filter({ hasText: "Skill created." })).toBeVisible();
  38  |     await page.reload();
  39  |     await expect(await findSkill(page, globalName)).toContainText("Global");
  40  | 
  41  |     await page.getByRole("button", { name: "Create company skill", exact: true }).click();
  42  |     editor = page.getByRole("region", { name: "Skill editor" });
  43  |     await editor.getByLabel("Company", { exact: true }).selectOption("C001");
  44  |     await editor.getByLabel("name", { exact: true }).fill(companyName);
  45  |     await editor.getByLabel("definition", { exact: true }).fill("Disposable company definition");
  46  |     await editor.getByLabel("Add Alias").fill(alias);
  47  |     await editor.getByRole("button", { name: "Add alias", exact: true }).click();
  48  |     await editor.getByLabel("Add Evidence").fill("Perform the browser check");
  49  |     await editor.getByRole("button", { name: "Add evidence", exact: true }).click();
  50  |     await editor.getByLabel("Work sample").check();
  51  |     await editor.getByLabel("Add Measurable Outcome").fill("Completes the check without a material error");
  52  |     await editor.getByRole("button", { name: "Add outcome", exact: true }).click();
  53  |     for (const level of ["L1", "L2", "L3", "L4", "L5"]) {
  54  |       await editor.getByLabel(`${level} Definition`).fill(`${level} completes the browser check with observable evidence.`);
  55  |     }
  56  |     await editor.getByLabel("Review Date", { exact: true }).fill("2027-02-20");
  57  |     await editor.getByRole("button", { name: "Save skill" }).click();
  58  |     await expect(page.getByRole("status").filter({ hasText: "Skill created." })).toBeVisible();
  59  |     const row = await findSkill(page, companyName);
  60  |     await expect(row).toContainText("Company");
  61  |     await page.reload();
  62  |     await page.getByLabel("Include Archived").check();
  63  |     await page.getByLabel("Search skills").fill(alias);
  64  |     await page.getByLabel("Category", { exact: true }).selectOption("Technical");
  65  |     await page.getByLabel("Type", { exact: true }).selectOption("Technical");
  66  |     await expect(row).toBeVisible();
  67  |     await row.getByRole("button", { name: "Edit", exact: true }).click();
> 68  |     await expect(editor.getByText("Perform the browser check", { exact: true })).toBeVisible();
      |                                                                                  ^ Error: expect(locator).toBeVisible() failed
  69  |     await expect(editor.getByLabel("L1 Definition")).toHaveValue("L1 completes the browser check with observable evidence.");
  70  |     await expect(editor.getByLabel("Review Date", { exact: true })).toHaveValue("2027-02-20");
  71  |     await editor.getByLabel("definition", { exact: true }).fill("Revised disposable company definition");
  72  |     await editor.getByRole("button", { name: "Save skill" }).click();
  73  |     await expect(editor).toHaveCount(0);
  74  |     await page.reload();
  75  |     await findSkill(page, companyName);
  76  |     await row.getByRole("button", { name: companyName }).click();
  77  |     await expect(page.getByTestId("skill-definition")).toHaveText("Revised disposable company definition");
  78  |     await page.screenshot({ path: info.outputPath("edited-after-refresh.png"), fullPage: true });
  79  | 
  80  |     page.once("dialog", dialog => dialog.accept());
  81  |     await row.getByRole("button", { name: "Archive", exact: true }).click();
  82  |     await expect(row.getByRole("button", { name: "Restore" })).toBeVisible();
  83  |     await page.reload();
  84  |     await findSkill(page, companyName);
  85  |     await expect(row.getByRole("button", { name: "Restore" })).toBeVisible();
  86  |     await page.screenshot({ path: info.outputPath("archived-after-refresh.png"), fullPage: true });
  87  |     await row.getByRole("button", { name: "Restore" }).click();
  88  |     await expect(row.getByRole("button", { name: "Archive", exact: true })).toBeVisible();
  89  |     await page.reload();
  90  |     await findSkill(page, companyName);
  91  |     await expect(row.getByRole("button", { name: "Archive", exact: true })).toBeVisible();
  92  | 
  93  |     const other = await page.context().browser()!.newPage();
  94  |     try {
  95  |       await login(other, "hr.medicore@rsf.local");
  96  |       await other.getByLabel("Include Archived").check();
  97  |       await other.getByLabel("Search skills").fill(companyName);
  98  |       await expect(other.getByText("No skills found.", { exact: true })).toBeVisible();
  99  |       await expect(await findSkill(other, globalName)).toBeVisible();
  100 |     } finally {
  101 |       await other.close();
  102 |     }
  103 |   });
  104 | 
  105 |   test("CSV and Excel import, refresh, download and CSV rollback", async ({ page }, info) => {
  106 |     await login(page, "hr.finedge@rsf.local");
  107 |     const csvName = `UAT Browser CSV ${Date.now()}`;
  108 |     const xlsxName = process.env.UAT_XLSX_SKILL;
  109 |     const xlsxPath = process.env.UAT_XLSX_PATH;
  110 |     if (!xlsxPath || !xlsxName) throw new Error("Set UAT_XLSX_PATH and UAT_XLSX_SKILL for a fresh Excel fixture.");
  111 |     for (const { name, file, format } of [
  112 |       { name: xlsxName, file: xlsxPath, format: "xlsx" },
  113 |       { name: csvName, file: { name: "uat.csv", mimeType: "text/csv",
  114 |         buffer: Buffer.from(`name,definition,category,skill_type\n${csvName},Disposable CSV import,Functional,Functional\nPython,Existing,Functional,Functional\n`) }, format: "csv" },
  115 |     ]) {
  116 |       await page.getByLabel("Import skills").setInputFiles(file);
  117 |       const preview = page.getByRole("region", { name: "Skill import preview" });
  118 |       await expect(preview).toContainText("1 new skills");
  119 |       await expect(preview).toContainText("1 duplicates");
  120 |       await preview.getByRole("button", { name: "Confirm import" }).click();
  121 |       await expect(page.getByRole("status").filter({ hasText: "1 skills imported" })).toBeVisible();
  122 |       await findSkill(page, name);
  123 |       if (format === "csv") {
  124 |         const reloaded = await page.context().newPage();
  125 |         try {
  126 |           // A transient session-check failure must not erase the shared login.
  127 |           const originalToken = await page.evaluate(() => localStorage.getItem("rsf_access_token"));
  128 |           await reloaded.route("**/api/v1/auth/me", route => route.abort());
  129 |           await reloaded.goto("/skills");
  130 |           await expect(reloaded.getByRole("alert").filter({hasText:"Sign in with an authorised"})).toBeVisible();
  131 |           expect(await reloaded.evaluate(() => localStorage.getItem("rsf_access_token"))).toBe(originalToken);
  132 |           await reloaded.unroute("**/api/v1/auth/me");
  133 |           await reloaded.reload();
  134 |           await expect(await findSkill(reloaded, name)).toBeVisible();
  135 |           await reloaded.screenshot({ path: info.outputPath("csv-imported-after-refresh.png"), fullPage: true });
  136 |         } finally {
  137 |           await reloaded.close();
  138 |         }
  139 |         await page.getByRole("button", { name: "Roll back last import" }).click();
  140 |         await expect(page.getByText("No skills found.", { exact: true })).toBeVisible();
  141 |       }
  142 |       await page.reload();
  143 |       if (format === "csv") {
  144 |         await page.getByLabel("Include Archived").check();
  145 |         await page.getByLabel("Search skills").fill(name);
  146 |         await expect(page.getByText("No skills found.", { exact: true })).toBeVisible();
  147 |       } else {
  148 |         await expect(await findSkill(page, name)).toBeVisible();
  149 |       }
  150 |     }
  151 |     await findSkill(page, xlsxName);
  152 |     for (const [label, extension] of [["Export CSV", "csv"], ["Export Excel", "xlsx"]]) {
  153 |       const [download] = await Promise.all([
  154 |         page.waitForEvent("download"),
  155 |         page.getByRole("button", { name: label, exact: true }).click(),
  156 |       ]);
  157 |       expect(download.suggestedFilename()).toBe(`skills.${extension}`);
  158 |       await download.saveAs(info.outputPath(`browser-export.${extension}`));
  159 |     }
  160 |     await page.screenshot({ path: info.outputPath("imported-after-refresh.png"), fullPage: true });
  161 |   });
  162 | });
  163 | 
```