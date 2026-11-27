# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: skill-library-uat.spec.ts >> Skill Library disposable PostgreSQL UAT >> global and company create, edit, archive, restore and refresh
- Location: e2e/skill-library-uat.spec.ts:26:3

# Error details

```
Test timeout of 150000ms exceeded.
```

```
Error: locator.fill: Test timeout of 150000ms exceeded.
Call log:
  - waiting for getByRole('region', { name: 'Skill editor' }).getByLabel('Aliases (comma separated)')

```

# Page snapshot

```yaml
- generic [ref=f2e1]:
  - generic [ref=f2e2]:
    - complementary "Application sidebar" [ref=f2e3]:
      - generic [ref=f2e4]:
        - link "Role Skill Framework" [ref=f2e5] [cursor=pointer]:
          - /url: /
        - button "Collapse sidebar" [expanded] [ref=f2e12] [cursor=pointer]
      - button "Search navigation" [ref=f2e17] [cursor=pointer]:
        - generic [ref=f2e21]: Search pages
      - navigation "Role navigation" [ref=f2e22]:
        - generic [ref=f2e23]:
          - paragraph [ref=f2e24]: Workspace
          - generic [ref=f2e25]:
            - link "Role frameworks" [ref=f2e26] [cursor=pointer]:
              - /url: /
            - link "Market data" [ref=f2e32] [cursor=pointer]:
              - /url: /market-data
            - link "Organisation" [ref=f2e36] [cursor=pointer]:
              - /url: /org
            - link "Career mobility" [ref=f2e42] [cursor=pointer]:
              - /url: /mobility
        - generic [ref=f2e47]:
          - paragraph [ref=f2e48]: Management
          - generic [ref=f2e49]:
            - link "Team validation" [ref=f2e50] [cursor=pointer]:
              - /url: /manager
            - link "Workforce intelligence" [ref=f2e57] [cursor=pointer]:
              - /url: /intelligence
            - link "Workforce planning" [ref=f2e62] [cursor=pointer]:
              - /url: /planning
            - link "Framework evolution" [ref=f2e68] [cursor=pointer]:
              - /url: /evolution
            - link "Skill Library" [ref=f2e74] [cursor=pointer]:
              - /url: /skills
            - link "Evidence sources" [ref=f2e80] [cursor=pointer]:
              - /url: /sources
            - link "Organisation setup & reviews" [ref=f2e85] [cursor=pointer]:
              - /url: /org/manage
            - link "Data management" [ref=f2e90] [cursor=pointer]:
              - /url: /data-management
            - link "Governance" [ref=f2e96] [cursor=pointer]:
              - /url: /admin
      - generic [ref=f2e101]:
        - paragraph [ref=f2e102]: Platform Admin (Demo)
        - paragraph [ref=f2e103]: platform admin workspace
    - generic [ref=f2e104]:
      - banner [ref=f2e105]:
        - generic [ref=f2e106]:
          - generic [ref=f2e107]:
            - button "Toggle sidebar" [expanded] [ref=f2e108] [cursor=pointer]
            - generic [ref=f2e113]:
              - paragraph [ref=f2e114]: Skill Library
              - paragraph [ref=f2e115]: Your skills. Your next step.
          - generic [ref=f2e116]:
            - button "More" [ref=f2e118] [cursor=pointer]
            - button "Start tutorial tour" [ref=f2e123] [cursor=pointer]:
              - generic [ref=f2e127]: Tour
            - button "Switch to dark theme" [ref=f2e128] [cursor=pointer]
            - button "Customize theme" [ref=f2e131] [cursor=pointer]
            - generic "Platform Admin (Demo)" [ref=f2e138]:
              - generic [aria-hidden] [ref=f2e139]: PA
              - button "Sign out" [ref=f2e141] [cursor=pointer]
      - main [ref=f2e145]:
        - generic [ref=f2e146]:
          - generic [ref=f2e147]:
            - generic [ref=f2e148]:
              - heading "Skill Library" [level=1] [ref=f2e149]
              - paragraph [ref=f2e150]: Master skill definitions, aliases and mapping history
            - generic [ref=f2e151]:
              - button "Export CSV" [ref=f2e152] [cursor=pointer]
              - button "Export Excel" [ref=f2e153] [cursor=pointer]
              - generic [ref=f2e154] [cursor=pointer]:
                - text: Import CSV / Excel
                - button "Import skills" [ref=f2e155]
              - button "Create company skill" [ref=f2e156] [cursor=pointer]
              - button "Create skill" [ref=f2e157] [cursor=pointer]
          - paragraph [ref=f2e158]:
            - strong [ref=f2e159]: 60 active skills
            - text: · The active count reflects role mappings in the selected library view. Include Archived shows archived and unmapped skills.
          - generic [ref=f2e160]:
            - generic [ref=f2e161]:
              - text: Library view
              - combobox "Library view" [ref=f2e162]:
                - option "Master library (all companies)" [selected]
                - option "My organisation"
            - generic [ref=f2e163]:
              - text: Search skills
              - textbox "Search skills" [ref=f2e164]:
                - /placeholder: Name or synonym
                - text: UAT Browser Global 1795067148095
            - generic [ref=f2e165]:
              - text: Category
              - combobox "Category" [ref=f2e166]:
                - option "All categories" [selected]
                - option "Frameworks & Technologies"
                - option "Industry Knowledge"
                - option "Programming & Query Languages"
                - option "Software & Platforms"
                - option "Technical"
                - option "Technical Methods"
                - option "Tools & Applications"
            - generic [ref=f2e167]:
              - text: Type
              - combobox "Type" [ref=f2e168]:
                - option "All types" [selected]
                - option "Technical"
                - option "Technical / functional / industry"
            - generic [ref=f2e169]:
              - checkbox "Include Archived" [checked] [ref=f2e170]
              - text: Include Archived
          - region "Skill editor" [ref=f2e171]:
            - generic [ref=f2e172]:
              - heading "Create company skill" [level=2] [ref=f2e173]
              - paragraph [ref=f2e174]: Fields use the authorised Skill Library taxonomy. IDs are assigned only after server-side identity checks pass.
            - generic [ref=f2e175]:
              - generic [ref=f2e176]:
                - text: Company
                - combobox "Company" [ref=f2e177]:
                  - option "Select a company"
                  - option "FinEdge Technologies" [selected]
                  - option "MediCore Health Systems"
                  - option "CloudNova Solutions"
                  - option "UAT Independent 1795066913884"
              - generic [ref=f2e178]:
                - generic [ref=f2e179]:
                  - text: Skill Name
                  - textbox "name" [ref=f2e180]: UAT Browser Company 1795067148095
                  - generic [ref=f2e181]: Searches canonical names, aliases, archives and permitted scopes after you pause typing.
                - generic [ref=f2e182]:
                  - text: Category
                  - combobox "Category" [ref=f2e183]:
                    - option "Frameworks & Technologies"
                    - option "Functional"
                    - option "Industry Knowledge"
                    - option "Programming & Query Languages"
                    - option "Software & Platforms"
                    - option "Technical" [selected]
                    - option "Technical Methods"
                    - option "Tools & Applications"
                - generic [ref=f2e184]:
                  - text: Skill Type
                  - combobox "Skill Type" [ref=f2e185]:
                    - option "Functional"
                    - option "Technical" [selected]
                    - option "Technical / functional / industry"
                - generic [ref=f2e186]:
                  - text: Definition
                  - textbox "definition" [active] [ref=f2e187]: Disposable company definition
              - region "Relationships" [ref=f2e188]:
                - heading "Relationships" [level=3] [ref=f2e189]
                - paragraph [ref=f2e190]: Select existing Skill IDs; parent and related skills are validated against your authorised tenant scope.
                - generic [ref=f2e191]:
                  - text: Search existing skills
                  - textbox "Search existing skills" [ref=f2e192]:
                    - /placeholder: Skill ID, name, or status
                - generic [ref=f2e193]:
                  - text: Parent Skill
                  - combobox "Parent Skill" [ref=f2e194]:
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
                - generic [ref=f2e195]:
                  - combobox "Add Related Skill" [ref=f2e196]:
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
                  - button "Add related skill" [disabled] [ref=f2e197]
              - region "Aliases" [ref=f2e198]:
                - heading "Approved aliases" [level=3] [ref=f2e199]
                - generic [ref=f2e200]:
                  - textbox "Add Alias" [ref=f2e201]
                  - button "Add alias" [disabled] [ref=f2e202]
              - region "Proficiency definitions" [ref=f2e203]:
                - heading "Proficiency definitions (approved L1–L5 scale)" [level=3] [ref=f2e204]
                - paragraph [ref=f2e205]: Describe observable performance for each level. If you define one level, define all five.
                - generic [ref=f2e206]:
                  - generic [ref=f2e207]:
                    - text: L1
                    - textbox "L1 Definition" [ref=f2e208]
                  - generic [ref=f2e209]:
                    - text: L2
                    - textbox "L2 Definition" [ref=f2e210]
                  - generic [ref=f2e211]:
                    - text: L3
                    - textbox "L3 Definition" [ref=f2e212]
                  - generic [ref=f2e213]:
                    - text: L4
                    - textbox "L4 Definition" [ref=f2e214]
                  - generic [ref=f2e215]:
                    - text: L5
                    - textbox "L5 Definition" [ref=f2e216]
              - region "Assessment criteria" [ref=f2e217]:
                - heading "Assessment criteria" [level=3] [ref=f2e218]
                - paragraph [ref=f2e219]: Capture evidence, approved methods and measurable outcomes.
                - group "Assessment methods" [ref=f2e220]:
                  - generic [ref=f2e222]:
                    - generic [ref=f2e223]:
                      - checkbox "Work sample" [ref=f2e224]
                      - text: Work sample
                    - generic [ref=f2e225]:
                      - checkbox "Practical demonstration" [ref=f2e226]
                      - text: Practical demonstration
                    - generic [ref=f2e227]:
                      - checkbox "Knowledge assessment" [ref=f2e228]
                      - text: Knowledge assessment
                    - generic [ref=f2e229]:
                      - checkbox "Manager observation" [ref=f2e230]
                      - text: Manager observation
                    - generic [ref=f2e231]:
                      - checkbox "Portfolio review" [ref=f2e232]
                      - text: Portfolio review
                    - generic [ref=f2e233]:
                      - checkbox "Credential verification" [ref=f2e234]
                      - text: Credential verification
                - generic [ref=f2e235]:
                  - textbox "Add Evidence" [ref=f2e236]
                  - button "Add evidence" [disabled] [ref=f2e237]
                - generic [ref=f2e238]:
                  - textbox "Add Measurable Outcome" [ref=f2e239]
                  - button "Add outcome" [disabled] [ref=f2e240]
              - region "Source evidence" [ref=f2e241]:
                - heading "Source evidence" [level=3] [ref=f2e242]
                - generic [ref=f2e243]:
                  - text: Source Type
                  - combobox "Source Type" [ref=f2e244]:
                    - option "Not recorded" [selected]
                    - option "Master Library"
                    - option "Organisation"
                    - option "Industry Framework"
                    - option "Licensed Dataset"
                    - option "Market Research"
                    - option "Job Analysis"
                - generic [ref=f2e245]:
                  - text: Reference URL or document
                  - textbox "Source Reference" [ref=f2e246]:
                    - /placeholder: https://… or document:…
                - generic [ref=f2e247]:
                  - text: Evidence
                  - textbox "Source Evidence" [ref=f2e248]
                - generic [ref=f2e249]:
                  - text: Review Date
                  - textbox "Review Date" [ref=f2e250]
              - region "Skill identity matches" [ref=f2e251]:
                - paragraph [ref=f2e252]: No existing equivalent found. The backend checks again before assigning an ID.
              - generic [ref=f2e253]:
                - button "Save skill" [ref=f2e254] [cursor=pointer]
                - button "Cancel" [ref=f2e255] [cursor=pointer]
          - paragraph [ref=f2e256]: 1 skills found
          - table [ref=f2e258]:
            - rowgroup [ref=f2e259]:
              - row [ref=f2e260]:
                - columnheader "Skill" [ref=f2e261]
                - columnheader "Category / type" [ref=f2e262]
                - columnheader "Status" [ref=f2e263]
                - columnheader "Roles mapped" [ref=f2e264]
                - columnheader "Archived mappings" [ref=f2e265]
                - columnheader "Actions" [ref=f2e266]
            - rowgroup [ref=f2e267]:
              - row [ref=f2e268]:
                - cell "UAT Browser Global 1795067148095 CS8becd0affc0d443e87e1378bd6 · Global · v1" [ref=f2e269]:
                  - button "UAT Browser Global 1795067148095" [ref=f2e270] [cursor=pointer]
                  - generic [ref=f2e271]: CS8becd0affc0d443e87e1378bd6 · Global · v1
                - cell "Technical Technical" [ref=f2e272]:
                  - text: Technical
                  - generic [ref=f2e273]: Technical
                - cell "Archived (all roles)" [ref=f2e274]
                - cell "0" [ref=f2e275]
                - cell "0" [ref=f2e276]
                - cell [ref=f2e277]:
                  - generic [ref=f2e278]:
                    - button "Edit" [ref=f2e279] [cursor=pointer]
                    - button "Archive" [ref=f2e280] [cursor=pointer]
  - alert [ref=f2e281]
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
> 46  |     await editor.getByLabel("Aliases (comma separated)").fill(alias);
      |                                                          ^ Error: locator.fill: Test timeout of 150000ms exceeded.
  47  |     await editor.getByLabel("assessment criteria", { exact: true }).fill("Perform the browser check");
  48  |     await editor.getByLabel("proficiency definitions", { exact: true }).fill("L1 completes the check");
  49  |     await editor.getByLabel("review date", { exact: true }).fill("2027-02-20");
  50  |     await editor.getByRole("button", { name: "Save skill" }).click();
  51  |     const row = await findSkill(page, companyName);
  52  |     await expect(row).toContainText("Company");
  53  |     await page.reload();
  54  |     await page.getByLabel("Include Archived").check();
  55  |     await page.getByLabel("Search skills").fill(alias);
  56  |     await page.getByLabel("Category", { exact: true }).selectOption("Technical");
  57  |     await page.getByLabel("Type", { exact: true }).selectOption("Technical");
  58  |     await expect(row).toBeVisible();
  59  |     await row.getByRole("button", { name: "Edit", exact: true }).click();
  60  |     await expect(editor.getByLabel("assessment criteria", { exact: true })).toHaveValue("Perform the browser check");
  61  |     await expect(editor.getByLabel("proficiency definitions", { exact: true })).toHaveValue("L1 completes the check");
  62  |     await expect(editor.getByLabel("review date", { exact: true })).toHaveValue("2027-02-20");
  63  |     await editor.getByLabel("definition", { exact: true }).fill("Revised disposable company definition");
  64  |     await editor.getByRole("button", { name: "Save skill" }).click();
  65  |     await expect(editor).toHaveCount(0);
  66  |     await page.reload();
  67  |     await findSkill(page, companyName);
  68  |     await row.getByRole("button", { name: companyName }).click();
  69  |     await expect(page.getByTestId("skill-definition")).toHaveText("Revised disposable company definition");
  70  |     await page.screenshot({ path: info.outputPath("edited-after-refresh.png"), fullPage: true });
  71  | 
  72  |     page.once("dialog", dialog => dialog.accept());
  73  |     await row.getByRole("button", { name: "Archive", exact: true }).click();
  74  |     await expect(row.getByRole("button", { name: "Restore" })).toBeVisible();
  75  |     await page.reload();
  76  |     await findSkill(page, companyName);
  77  |     await expect(row.getByRole("button", { name: "Restore" })).toBeVisible();
  78  |     await page.screenshot({ path: info.outputPath("archived-after-refresh.png"), fullPage: true });
  79  |     await row.getByRole("button", { name: "Restore" }).click();
  80  |     await expect(row.getByRole("button", { name: "Archive", exact: true })).toBeVisible();
  81  |     await page.reload();
  82  |     await findSkill(page, companyName);
  83  |     await expect(row.getByRole("button", { name: "Archive", exact: true })).toBeVisible();
  84  | 
  85  |     const other = await page.context().browser()!.newPage();
  86  |     try {
  87  |       await login(other, "hr.medicore@rsf.local");
  88  |       await other.getByLabel("Include Archived").check();
  89  |       await other.getByLabel("Search skills").fill(companyName);
  90  |       await expect(other.getByText("No skills found.", { exact: true })).toBeVisible();
  91  |       await expect(await findSkill(other, globalName)).toBeVisible();
  92  |     } finally {
  93  |       await other.close();
  94  |     }
  95  |   });
  96  | 
  97  |   test("CSV and Excel import, refresh, download and CSV rollback", async ({ page }, info) => {
  98  |     await login(page, "hr.finedge@rsf.local");
  99  |     const csvName = `UAT Browser CSV ${Date.now()}`;
  100 |     const xlsxName = process.env.UAT_XLSX_SKILL;
  101 |     const xlsxPath = process.env.UAT_XLSX_PATH;
  102 |     if (!xlsxPath || !xlsxName) throw new Error("Set UAT_XLSX_PATH and UAT_XLSX_SKILL for a fresh Excel fixture.");
  103 |     for (const { name, file, format } of [
  104 |       { name: xlsxName, file: xlsxPath, format: "xlsx" },
  105 |       { name: csvName, file: { name: "uat.csv", mimeType: "text/csv",
  106 |         buffer: Buffer.from(`name,definition,category,skill_type\n${csvName},Disposable CSV import,Functional,Functional\nPython,Existing,Functional,Functional\n`) }, format: "csv" },
  107 |     ]) {
  108 |       await page.getByLabel("Import skills").setInputFiles(file);
  109 |       const preview = page.getByRole("region", { name: "Skill import preview" });
  110 |       await expect(preview).toContainText("1 new skills");
  111 |       await expect(preview).toContainText("1 duplicates");
  112 |       await preview.getByRole("button", { name: "Confirm import" }).click();
  113 |       await expect(page.getByRole("status").filter({ hasText: "1 skills imported" })).toBeVisible();
  114 |       await findSkill(page, name);
  115 |       if (format === "csv") {
  116 |         const reloaded = await page.context().newPage();
  117 |         try {
  118 |           // A transient session-check failure must not erase the shared login.
  119 |           const originalToken = await page.evaluate(() => localStorage.getItem("rsf_access_token"));
  120 |           await reloaded.route("**/api/v1/auth/me", route => route.abort());
  121 |           await reloaded.goto("/skills");
  122 |           await expect(reloaded.getByRole("alert").filter({hasText:"Sign in with an authorised"})).toBeVisible();
  123 |           expect(await reloaded.evaluate(() => localStorage.getItem("rsf_access_token"))).toBe(originalToken);
  124 |           await reloaded.unroute("**/api/v1/auth/me");
  125 |           await reloaded.reload();
  126 |           await expect(await findSkill(reloaded, name)).toBeVisible();
  127 |           await reloaded.screenshot({ path: info.outputPath("csv-imported-after-refresh.png"), fullPage: true });
  128 |         } finally {
  129 |           await reloaded.close();
  130 |         }
  131 |         await page.getByRole("button", { name: "Roll back last import" }).click();
  132 |         await expect(page.getByText("No skills found.", { exact: true })).toBeVisible();
  133 |       }
  134 |       await page.reload();
  135 |       if (format === "csv") {
  136 |         await page.getByLabel("Include Archived").check();
  137 |         await page.getByLabel("Search skills").fill(name);
  138 |         await expect(page.getByText("No skills found.", { exact: true })).toBeVisible();
  139 |       } else {
  140 |         await expect(await findSkill(page, name)).toBeVisible();
  141 |       }
  142 |     }
  143 |     await findSkill(page, xlsxName);
  144 |     for (const [label, extension] of [["Export CSV", "csv"], ["Export Excel", "xlsx"]]) {
  145 |       const [download] = await Promise.all([
  146 |         page.waitForEvent("download"),
```