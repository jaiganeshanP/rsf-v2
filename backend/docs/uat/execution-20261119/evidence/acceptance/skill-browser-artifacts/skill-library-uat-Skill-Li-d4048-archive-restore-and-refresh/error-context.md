# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: skill-library-uat.spec.ts >> Skill Library disposable PostgreSQL UAT >> global and company create, edit, archive, restore and refresh
- Location: e2e/skill-library-uat.spec.ts:26:3

# Error details

```
Error: expect(locator).toHaveCount(expected) failed

Locator:  getByRole('row').filter({ hasText: 'UAT Browser Company 1795068053901' })
Expected: 1
Received: 0
Timeout:  15000ms

Call log:
  - Expect "toHaveCount" getByRole('row').filter({ hasText: 'UAT Browser Company 1795068053901' }) with timeout 15000ms
  - waiting for getByRole('row').filter({ hasText: 'UAT Browser Company 1795068053901' })
    33 × locator resolved to 0 elements
       - unexpected value "0"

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
              - textbox "Search skills" [active] [ref=f2e164]:
                - /placeholder: Name or synonym
                - text: UAT Browser Company 1795068053901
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
          - alert [ref=f2e171]: "[{\"type\":\"value_error\",\"loc\":[\"body\"],\"msg\":\"Value error, Evidence, assessment method and measurable outcome are all required\",\"input\":{\"name\":\"UAT Browser Company 1795068053901\",\"definition\":\"Disposable company definition\",\"category\":\"Technical\",\"skill_type\":\"Technical\",\"aliases\":[\"Browser Alias 1795068053901\"],\"related_skills\":[],\"parent_skill_id\":null,\"assessment_criteria\":\"\",\"proficiency_definitions\":\"\",\"source\":\"\",\"source_type\":\"\",\"source_reference\":\"\",\"source_evidence\":\"\",\"review_date\":\"2027-02-20\",\"distinct_reason\":\"\",\"distinct_reason_category\":\"\",\"proficiency_levels\":{\"L1\":\"L1 completes the browser check with observable evidence.\",\"L2\":\"L2 completes the browser check with observable evidence.\",\"L3\":\"L3 completes the browser check with observable evidence.\",\"L4\":\"L4 completes the browser check with observable evidence.\",\"L5\":\"L5 completes the browser check with observable evidence.\"},\"assessment_evidence\":[\"Perform the browser check\"],\"assessment_methods\":[],\"assessment_outcomes\":[]},\"ctx\":{\"error\":\"Evidence, assessment method and measurable outcome are all required\"}}]"
          - region "Skill editor" [ref=f2e172]:
            - generic [ref=f2e173]:
              - heading "Create company skill" [level=2] [ref=f2e174]
              - paragraph [ref=f2e175]: Fields use the authorised Skill Library taxonomy. IDs are assigned only after server-side identity checks pass.
            - generic [ref=f2e176]:
              - generic [ref=f2e177]:
                - text: Company
                - combobox "Company" [ref=f2e178]:
                  - option "Select a company"
                  - option "FinEdge Technologies" [selected]
                  - option "MediCore Health Systems"
                  - option "CloudNova Solutions"
                  - option "UAT Independent 1795067851598"
              - generic [ref=f2e179]:
                - generic [ref=f2e180]:
                  - text: Skill Name
                  - textbox "name" [ref=f2e181]: UAT Browser Company 1795068053901
                  - generic [ref=f2e182]: Searches canonical names, aliases, archives and permitted scopes after you pause typing.
                - generic [ref=f2e183]:
                  - text: Category
                  - combobox "Category" [ref=f2e184]:
                    - option "Frameworks & Technologies"
                    - option "Functional"
                    - option "Industry Knowledge"
                    - option "Programming & Query Languages"
                    - option "Software & Platforms"
                    - option "Technical" [selected]
                    - option "Technical Methods"
                    - option "Tools & Applications"
                - generic [ref=f2e185]:
                  - text: Skill Type
                  - combobox "Skill Type" [ref=f2e186]:
                    - option "Functional"
                    - option "Technical" [selected]
                    - option "Technical / functional / industry"
                - generic [ref=f2e187]:
                  - text: Definition
                  - textbox "definition" [ref=f2e188]: Disposable company definition
              - region "Relationships" [ref=f2e189]:
                - heading "Relationships" [level=3] [ref=f2e190]
                - paragraph [ref=f2e191]: Select existing Skill IDs; parent and related skills are validated against your authorised tenant scope.
                - generic [ref=f2e192]:
                  - text: Search existing skills
                  - textbox "Search existing skills" [ref=f2e193]:
                    - /placeholder: Skill ID, name, or status
                - generic [ref=f2e194]:
                  - text: Parent Skill
                  - combobox "Parent Skill" [ref=f2e195]:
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
                - generic [ref=f2e196]:
                  - combobox "Add Related Skill" [ref=f2e197]:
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
                  - button "Add related skill" [disabled] [ref=f2e198]
              - region "Aliases" [ref=f2e199]:
                - heading "Approved aliases" [level=3] [ref=f2e200]
                - generic [ref=f2e202]:
                  - text: Browser Alias 1795068053901
                  - button "Remove alias Browser Alias 1795068053901" [ref=f2e203] [cursor=pointer]: ×
                - generic [ref=f2e204]:
                  - textbox "Add Alias" [ref=f2e205]
                  - button "Add alias" [disabled] [ref=f2e206]
              - region "Proficiency definitions" [ref=f2e207]:
                - heading "Proficiency definitions (approved L1–L5 scale)" [level=3] [ref=f2e208]
                - paragraph [ref=f2e209]: Describe observable performance for each level. If you define one level, define all five.
                - generic [ref=f2e210]:
                  - generic [ref=f2e211]:
                    - text: L1
                    - textbox "L1 Definition" [ref=f2e212]: L1 completes the browser check with observable evidence.
                  - generic [ref=f2e213]:
                    - text: L2
                    - textbox "L2 Definition" [ref=f2e214]: L2 completes the browser check with observable evidence.
                  - generic [ref=f2e215]:
                    - text: L3
                    - textbox "L3 Definition" [ref=f2e216]: L3 completes the browser check with observable evidence.
                  - generic [ref=f2e217]:
                    - text: L4
                    - textbox "L4 Definition" [ref=f2e218]: L4 completes the browser check with observable evidence.
                  - generic [ref=f2e219]:
                    - text: L5
                    - textbox "L5 Definition" [ref=f2e220]: L5 completes the browser check with observable evidence.
              - region "Assessment criteria" [ref=f2e221]:
                - heading "Assessment criteria" [level=3] [ref=f2e222]
                - paragraph [ref=f2e223]: Capture evidence, approved methods and measurable outcomes.
                - group "Assessment methods" [ref=f2e224]:
                  - generic [ref=f2e226]:
                    - generic [ref=f2e227]:
                      - checkbox "Work sample" [ref=f2e228]
                      - text: Work sample
                    - generic [ref=f2e229]:
                      - checkbox "Practical demonstration" [ref=f2e230]
                      - text: Practical demonstration
                    - generic [ref=f2e231]:
                      - checkbox "Knowledge assessment" [ref=f2e232]
                      - text: Knowledge assessment
                    - generic [ref=f2e233]:
                      - checkbox "Manager observation" [ref=f2e234]
                      - text: Manager observation
                    - generic [ref=f2e235]:
                      - checkbox "Portfolio review" [ref=f2e236]
                      - text: Portfolio review
                    - generic [ref=f2e237]:
                      - checkbox "Credential verification" [ref=f2e238]
                      - text: Credential verification
                - generic [ref=f2e240]:
                  - text: Perform the browser check
                  - button "Remove evidence Perform the browser check" [ref=f2e241] [cursor=pointer]: ×
                - generic [ref=f2e242]:
                  - textbox "Add Evidence" [ref=f2e243]
                  - button "Add evidence" [disabled] [ref=f2e244]
                - generic [ref=f2e245]:
                  - textbox "Add Measurable Outcome" [ref=f2e246]
                  - button "Add outcome" [disabled] [ref=f2e247]
              - region "Source evidence" [ref=f2e248]:
                - heading "Source evidence" [level=3] [ref=f2e249]
                - generic [ref=f2e250]:
                  - text: Source Type
                  - combobox "Source Type" [ref=f2e251]:
                    - option "Not recorded" [selected]
                    - option "Master Library"
                    - option "Organisation"
                    - option "Industry Framework"
                    - option "Licensed Dataset"
                    - option "Market Research"
                    - option "Job Analysis"
                - generic [ref=f2e252]:
                  - text: Reference URL or document
                  - textbox "Source Reference" [ref=f2e253]:
                    - /placeholder: https://… or document:…
                - generic [ref=f2e254]:
                  - text: Evidence
                  - textbox "Source Evidence" [ref=f2e255]
                - generic [ref=f2e256]:
                  - text: Review Date
                  - textbox "Review Date" [ref=f2e257]: 2027-02-20
              - region "Skill identity matches" [ref=f2e258]:
                - paragraph [ref=f2e259]: No existing equivalent found. The backend checks again before assigning an ID.
              - generic [ref=f2e260]:
                - button "Save skill" [ref=f2e261] [cursor=pointer]
                - button "Cancel" [ref=f2e262] [cursor=pointer]
          - paragraph [ref=f2e263]: 0 skills found
          - table [ref=f2e265]:
            - rowgroup [ref=f2e266]:
              - row [ref=f2e267]:
                - columnheader "Skill" [ref=f2e268]
                - columnheader "Category / type" [ref=f2e269]
                - columnheader "Status" [ref=f2e270]
                - columnheader "Roles mapped" [ref=f2e271]
                - columnheader "Archived mappings" [ref=f2e272]
                - columnheader "Actions" [ref=f2e273]
            - rowgroup
          - paragraph [ref=f2e274]: No skills found.
  - alert [ref=f2e275]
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
> 18  |   await expect(row).toHaveCount(1);
      |                     ^ Error: expect(locator).toHaveCount(expected) failed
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
  50  |     for (const level of ["L1", "L2", "L3", "L4", "L5"]) {
  51  |       await editor.getByLabel(`${level} Definition`).fill(`${level} completes the browser check with observable evidence.`);
  52  |     }
  53  |     await editor.getByLabel("Review Date", { exact: true }).fill("2027-02-20");
  54  |     await editor.getByRole("button", { name: "Save skill" }).click();
  55  |     const row = await findSkill(page, companyName);
  56  |     await expect(row).toContainText("Company");
  57  |     await page.reload();
  58  |     await page.getByLabel("Include Archived").check();
  59  |     await page.getByLabel("Search skills").fill(alias);
  60  |     await page.getByLabel("Category", { exact: true }).selectOption("Technical");
  61  |     await page.getByLabel("Type", { exact: true }).selectOption("Technical");
  62  |     await expect(row).toBeVisible();
  63  |     await row.getByRole("button", { name: "Edit", exact: true }).click();
  64  |     await expect(editor.getByText("Perform the browser check", { exact: true })).toBeVisible();
  65  |     await expect(editor.getByLabel("L1 Definition")).toHaveValue("L1 completes the browser check with observable evidence.");
  66  |     await expect(editor.getByLabel("Review Date", { exact: true })).toHaveValue("2027-02-20");
  67  |     await editor.getByLabel("definition", { exact: true }).fill("Revised disposable company definition");
  68  |     await editor.getByRole("button", { name: "Save skill" }).click();
  69  |     await expect(editor).toHaveCount(0);
  70  |     await page.reload();
  71  |     await findSkill(page, companyName);
  72  |     await row.getByRole("button", { name: companyName }).click();
  73  |     await expect(page.getByTestId("skill-definition")).toHaveText("Revised disposable company definition");
  74  |     await page.screenshot({ path: info.outputPath("edited-after-refresh.png"), fullPage: true });
  75  | 
  76  |     page.once("dialog", dialog => dialog.accept());
  77  |     await row.getByRole("button", { name: "Archive", exact: true }).click();
  78  |     await expect(row.getByRole("button", { name: "Restore" })).toBeVisible();
  79  |     await page.reload();
  80  |     await findSkill(page, companyName);
  81  |     await expect(row.getByRole("button", { name: "Restore" })).toBeVisible();
  82  |     await page.screenshot({ path: info.outputPath("archived-after-refresh.png"), fullPage: true });
  83  |     await row.getByRole("button", { name: "Restore" }).click();
  84  |     await expect(row.getByRole("button", { name: "Archive", exact: true })).toBeVisible();
  85  |     await page.reload();
  86  |     await findSkill(page, companyName);
  87  |     await expect(row.getByRole("button", { name: "Archive", exact: true })).toBeVisible();
  88  | 
  89  |     const other = await page.context().browser()!.newPage();
  90  |     try {
  91  |       await login(other, "hr.medicore@rsf.local");
  92  |       await other.getByLabel("Include Archived").check();
  93  |       await other.getByLabel("Search skills").fill(companyName);
  94  |       await expect(other.getByText("No skills found.", { exact: true })).toBeVisible();
  95  |       await expect(await findSkill(other, globalName)).toBeVisible();
  96  |     } finally {
  97  |       await other.close();
  98  |     }
  99  |   });
  100 | 
  101 |   test("CSV and Excel import, refresh, download and CSV rollback", async ({ page }, info) => {
  102 |     await login(page, "hr.finedge@rsf.local");
  103 |     const csvName = `UAT Browser CSV ${Date.now()}`;
  104 |     const xlsxName = process.env.UAT_XLSX_SKILL;
  105 |     const xlsxPath = process.env.UAT_XLSX_PATH;
  106 |     if (!xlsxPath || !xlsxName) throw new Error("Set UAT_XLSX_PATH and UAT_XLSX_SKILL for a fresh Excel fixture.");
  107 |     for (const { name, file, format } of [
  108 |       { name: xlsxName, file: xlsxPath, format: "xlsx" },
  109 |       { name: csvName, file: { name: "uat.csv", mimeType: "text/csv",
  110 |         buffer: Buffer.from(`name,definition,category,skill_type\n${csvName},Disposable CSV import,Functional,Functional\nPython,Existing,Functional,Functional\n`) }, format: "csv" },
  111 |     ]) {
  112 |       await page.getByLabel("Import skills").setInputFiles(file);
  113 |       const preview = page.getByRole("region", { name: "Skill import preview" });
  114 |       await expect(preview).toContainText("1 new skills");
  115 |       await expect(preview).toContainText("1 duplicates");
  116 |       await preview.getByRole("button", { name: "Confirm import" }).click();
  117 |       await expect(page.getByRole("status").filter({ hasText: "1 skills imported" })).toBeVisible();
  118 |       await findSkill(page, name);
```