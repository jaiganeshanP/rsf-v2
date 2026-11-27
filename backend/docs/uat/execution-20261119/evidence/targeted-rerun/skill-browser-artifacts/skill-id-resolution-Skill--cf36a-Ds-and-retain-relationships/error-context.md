# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: skill-id-resolution.spec.ts >> Skill ID resolution and duplicate prevention >> structured controls create a tenant skill without manual IDs and retain relationships
- Location: e2e/skill-id-resolution.spec.ts:85:3

# Error details

```
Error: locator.fill: Error: strict mode violation: getByRole('region', { name: 'Skill editor' }).getByLabel('Source Evidence') resolved to 2 elements:
    1) <section aria-label="Source evidence" class="grid gap-3 rounded border p-3 sm:grid-cols-2">…</section> aka getByRole('region', { name: 'Source evidence' })
    2) <textarea aria-label="Source Evidence" class="rounded border border-slate-300 bg-transparent p-2 dark:border-slate-600"></textarea> aka getByRole('textbox', { name: 'Source Evidence' })

Call log:
  - waiting for getByRole('region', { name: 'Skill editor' }).getByLabel('Source Evidence')

```

# Page snapshot

```yaml
- generic [ref=f1e1]:
  - generic [ref=f1e2]:
    - complementary "Application sidebar" [ref=f1e3]:
      - generic [ref=f1e4]:
        - link "Role Skill Framework" [ref=f1e5] [cursor=pointer]:
          - /url: /
        - button "Collapse sidebar" [expanded] [ref=f1e12] [cursor=pointer]
      - button "Search navigation" [ref=f1e17] [cursor=pointer]:
        - generic [ref=f1e21]: Search pages
      - navigation "Role navigation" [ref=f1e22]:
        - generic [ref=f1e23]:
          - paragraph [ref=f1e24]: Workspace
          - generic [ref=f1e25]:
            - link "Role frameworks" [ref=f1e26] [cursor=pointer]:
              - /url: /
            - link "Market data" [ref=f1e32] [cursor=pointer]:
              - /url: /market-data
            - link "Organisation" [ref=f1e36] [cursor=pointer]:
              - /url: /org
            - link "Career mobility" [ref=f1e42] [cursor=pointer]:
              - /url: /mobility
        - generic [ref=f1e47]:
          - paragraph [ref=f1e48]: Management
          - generic [ref=f1e49]:
            - link "Team validation" [ref=f1e50] [cursor=pointer]:
              - /url: /manager
            - link "Workforce intelligence" [ref=f1e57] [cursor=pointer]:
              - /url: /intelligence
            - link "Workforce planning" [ref=f1e62] [cursor=pointer]:
              - /url: /planning
            - link "Framework evolution" [ref=f1e68] [cursor=pointer]:
              - /url: /evolution
            - link "Skill Library" [ref=f1e74] [cursor=pointer]:
              - /url: /skills
            - link "Organisation setup & reviews" [ref=f1e80] [cursor=pointer]:
              - /url: /org/manage
            - link "Data management" [ref=f1e85] [cursor=pointer]:
              - /url: /data-management
      - generic [ref=f1e91]:
        - paragraph [ref=f1e92]: FinEdge HR Admin (Demo)
        - paragraph [ref=f1e93]: hr admin workspace
    - generic [ref=f1e94]:
      - banner [ref=f1e95]:
        - generic [ref=f1e96]:
          - generic [ref=f1e97]:
            - button "Toggle sidebar" [expanded] [ref=f1e98] [cursor=pointer]
            - generic [ref=f1e103]:
              - paragraph [ref=f1e104]: Skill Library
              - paragraph [ref=f1e105]: Your skills. Your next step.
          - generic [ref=f1e106]:
            - button "More" [ref=f1e108] [cursor=pointer]
            - button "Start tutorial tour" [ref=f1e113] [cursor=pointer]:
              - generic [ref=f1e117]: Tour
            - button "Switch to dark theme" [ref=f1e118] [cursor=pointer]
            - button "Customize theme" [ref=f1e121] [cursor=pointer]
            - generic "FinEdge HR Admin (Demo)" [ref=f1e128]:
              - generic [aria-hidden] [ref=f1e129]: FH
              - button "Sign out" [ref=f1e131] [cursor=pointer]
      - main [ref=f1e135]:
        - generic [ref=f1e136]:
          - generic [ref=f1e137]:
            - generic [ref=f1e138]:
              - heading "Skill Library" [level=1] [ref=f1e139]
              - paragraph [ref=f1e140]: Master skill definitions, aliases and mapping history
            - generic [ref=f1e141]:
              - button "Export CSV" [ref=f1e142] [cursor=pointer]
              - button "Export Excel" [ref=f1e143] [cursor=pointer]
              - generic [ref=f1e144] [cursor=pointer]:
                - text: Import CSV / Excel
                - button "Import skills" [ref=f1e145]
              - button "Create company skill" [ref=f1e146] [cursor=pointer]
          - paragraph [ref=f1e147]:
            - strong [ref=f1e148]: 60 active skills
            - text: · The active count reflects role mappings in the selected library view. Include Archived shows archived and unmapped skills.
          - generic [ref=f1e149]:
            - generic [ref=f1e150]:
              - text: Library view
              - combobox "Library view" [ref=f1e151]:
                - option "Master library (all companies)" [selected]
                - option "My organisation"
            - generic [ref=f1e152]:
              - text: Search skills
              - textbox "Search skills" [ref=f1e153]:
                - /placeholder: Name or synonym
            - generic [ref=f1e154]:
              - text: Category
              - combobox "Category" [ref=f1e155]:
                - option "All categories" [selected]
                - option "Frameworks & Technologies"
                - option "Functional"
                - option "Industry Knowledge"
                - option "Programming & Query Languages"
                - option "Software & Platforms"
                - option "Technical"
                - option "Technical Methods"
                - option "Tools & Applications"
            - generic [ref=f1e156]:
              - text: Type
              - combobox "Type" [ref=f1e157]:
                - option "All types" [selected]
                - option "Functional"
                - option "Technical"
                - option "Technical / functional / industry"
            - generic [ref=f1e158]:
              - checkbox "Include Archived" [ref=f1e159]
              - text: Include Archived
          - region "Skill editor" [ref=f1e160]:
            - generic [ref=f1e161]:
              - heading "Create company skill" [level=2] [ref=f1e162]
              - paragraph [ref=f1e163]: Fields use the authorised Skill Library taxonomy. IDs are assigned only after server-side identity checks pass.
            - generic [ref=f1e164]:
              - generic [ref=f1e165]:
                - generic [ref=f1e166]:
                  - text: Skill Name
                  - textbox "name" [ref=f1e167]: Browser structured skill 1795082141091
                  - generic [ref=f1e168]: Searches canonical names, aliases, archives and permitted scopes after you pause typing.
                - generic [ref=f1e169]:
                  - text: Category
                  - combobox "Category" [ref=f1e170]:
                    - option "Frameworks & Technologies"
                    - option "Functional"
                    - option "Industry Knowledge"
                    - option "Programming & Query Languages"
                    - option "Software & Platforms"
                    - option "Technical" [selected]
                    - option "Technical Methods"
                    - option "Tools & Applications"
                - generic [ref=f1e171]:
                  - text: Skill Type
                  - combobox "Skill Type" [ref=f1e172]:
                    - option "Functional"
                    - option "Technical" [selected]
                    - option "Technical / functional / industry"
                - generic [ref=f1e173]:
                  - text: Definition
                  - textbox "definition" [ref=f1e174]: A browser-created structured skill with observable evidence.
              - region "Relationships" [ref=f1e175]:
                - heading "Relationships" [level=3] [ref=f1e176]
                - paragraph [ref=f1e177]: Select existing Skill IDs; parent and related skills are validated against your authorised tenant scope.
                - generic [ref=f1e178]:
                  - text: Search existing skills
                  - textbox "Search existing skills" [ref=f1e179]:
                    - /placeholder: Skill ID or name
                    - text: S002
                - generic [ref=f1e180]:
                  - text: Parent Skill
                  - combobox "Parent Skill" [ref=f1e181]:
                    - option "No parent skill"
                    - option "S001" [selected]
                    - option "S002 · Python · Active"
                - generic [ref=f1e183]:
                  - text: S002
                  - button "Remove related S002" [ref=f1e184] [cursor=pointer]: ×
                - generic [ref=f1e185]:
                  - combobox "Add Related Skill" [ref=f1e186]:
                    - option "Select related skill" [selected]
                  - button "Add related skill" [disabled] [ref=f1e187]
              - region "Aliases" [ref=f1e188]:
                - heading "Approved aliases" [level=3] [ref=f1e189]
                - generic [ref=f1e190]:
                  - textbox "Add Alias" [ref=f1e191]
                  - button "Add alias" [disabled] [ref=f1e192]
              - region "Proficiency definitions" [ref=f1e193]:
                - heading "Proficiency definitions (approved L1–L5 scale)" [level=3] [ref=f1e194]
                - paragraph [ref=f1e195]: Describe observable performance for each level. If you define one level, define all five.
                - generic [ref=f1e196]:
                  - generic [ref=f1e197]:
                    - text: L1
                    - textbox "L1 Definition" [ref=f1e198]: L1 performs the defined task with observable evidence.
                  - generic [ref=f1e199]:
                    - text: L2
                    - textbox "L2 Definition" [ref=f1e200]: L2 performs the defined task with observable evidence.
                  - generic [ref=f1e201]:
                    - text: L3
                    - textbox "L3 Definition" [ref=f1e202]: L3 performs the defined task with observable evidence.
                  - generic [ref=f1e203]:
                    - text: L4
                    - textbox "L4 Definition" [ref=f1e204]: L4 performs the defined task with observable evidence.
                  - generic [ref=f1e205]:
                    - text: L5
                    - textbox "L5 Definition" [ref=f1e206]: L5 performs the defined task with observable evidence.
              - region "Assessment criteria" [ref=f1e207]:
                - heading "Assessment criteria" [level=3] [ref=f1e208]
                - paragraph [ref=f1e209]: Capture evidence, approved methods and measurable outcomes.
                - group "Assessment methods" [ref=f1e210]:
                  - generic [ref=f1e212]:
                    - generic [ref=f1e213]:
                      - checkbox "Work sample" [checked] [ref=f1e214]
                      - text: Work sample
                    - generic [ref=f1e215]:
                      - checkbox "Practical demonstration" [ref=f1e216]
                      - text: Practical demonstration
                    - generic [ref=f1e217]:
                      - checkbox "Knowledge assessment" [ref=f1e218]
                      - text: Knowledge assessment
                    - generic [ref=f1e219]:
                      - checkbox "Manager observation" [ref=f1e220]
                      - text: Manager observation
                    - generic [ref=f1e221]:
                      - checkbox "Portfolio review" [ref=f1e222]
                      - text: Portfolio review
                    - generic [ref=f1e223]:
                      - checkbox "Credential verification" [ref=f1e224]
                      - text: Credential verification
                - generic [ref=f1e226]:
                  - text: Reviewed work sample
                  - button "Remove evidence Reviewed work sample" [ref=f1e227] [cursor=pointer]: ×
                - generic [ref=f1e228]:
                  - textbox "Add Evidence" [ref=f1e229]
                  - button "Add evidence" [disabled] [ref=f1e230]
                - generic [ref=f1e232]:
                  - text: Completes the task with no material defects
                  - button "Remove outcome Completes the task with no material defects" [ref=f1e233] [cursor=pointer]: ×
                - generic [ref=f1e234]:
                  - textbox "Add Measurable Outcome" [ref=f1e235]
                  - button "Add outcome" [disabled] [ref=f1e236]
              - region "Source evidence" [ref=f1e237]:
                - heading "Source evidence" [level=3] [ref=f1e238]
                - generic [ref=f1e239]:
                  - text: Source Type
                  - combobox "Source Type" [ref=f1e240]:
                    - option "Not recorded"
                    - option "Master Library"
                    - option "Organisation"
                    - option "Industry Framework"
                    - option "Licensed Dataset"
                    - option "Market Research"
                    - option "Job Analysis" [selected]
                - generic [ref=f1e241]:
                  - text: Reference URL or document
                  - textbox "Source Reference" [active] [ref=f1e242]:
                    - /placeholder: https://… or document:…
                    - text: document:browser-structured-skill
                - generic [ref=f1e243]:
                  - text: Evidence
                  - textbox "Source Evidence" [ref=f1e244]
                - generic [ref=f1e245]:
                  - text: Review Date
                  - textbox "Review Date" [ref=f1e246]
              - region "Skill identity matches" [ref=f1e247]:
                - paragraph [ref=f1e248]: No existing equivalent found. The backend checks again before assigning an ID.
              - generic [ref=f1e249]:
                - button "Save skill" [ref=f1e250] [cursor=pointer]
                - button "Cancel" [ref=f1e251] [cursor=pointer]
          - paragraph [ref=f1e252]: 60 skills found
          - table [ref=f1e254]:
            - rowgroup [ref=f1e255]:
              - row [ref=f1e256]:
                - columnheader "Skill" [ref=f1e257]
                - columnheader "Category / type" [ref=f1e258]
                - columnheader "Status" [ref=f1e259]
                - columnheader "Roles mapped" [ref=f1e260]
                - columnheader "Archived mappings" [ref=f1e261]
                - columnheader "Actions" [ref=f1e262]
            - rowgroup [ref=f1e263]:
              - row [ref=f1e264]:
                - cell "AI Model Risk Management S064 · Global · v1" [ref=f1e265]:
                  - button "AI Model Risk Management" [ref=f1e266] [cursor=pointer]
                  - generic [ref=f1e267]: S064 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e268]:
                  - text: Industry Knowledge
                  - generic [ref=f1e269]: Technical / functional / industry
                - cell "Active" [ref=f1e270]
                - cell "3" [ref=f1e271]
                - cell "0" [ref=f1e272]
                - cell [ref=f1e273]
              - row [ref=f1e274]:
                - cell "AI-Assisted Clinical Documentation Review S065 · Global · v1" [ref=f1e275]:
                  - button "AI-Assisted Clinical Documentation Review" [ref=f1e276] [cursor=pointer]
                  - generic [ref=f1e277]: S065 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e278]:
                  - text: Industry Knowledge
                  - generic [ref=f1e279]: Technical / functional / industry
                - cell "Active" [ref=f1e280]
                - cell "3" [ref=f1e281]
                - cell "0" [ref=f1e282]
                - cell [ref=f1e283]
              - row [ref=f1e284]:
                - cell "AML Transaction Monitoring S011 · Global · v1" [ref=f1e285]:
                  - button "AML Transaction Monitoring" [ref=f1e286] [cursor=pointer]
                  - generic [ref=f1e287]: S011 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e288]:
                  - text: Industry Knowledge
                  - generic [ref=f1e289]: Technical / functional / industry
                - cell "Active" [ref=f1e290]
                - cell "1" [ref=f1e291]
                - cell "0" [ref=f1e292]
                - cell [ref=f1e293]
              - row [ref=f1e294]:
                - cell "API Integration S042 · Global · v1" [ref=f1e295]:
                  - button "API Integration" [ref=f1e296] [cursor=pointer]
                  - generic [ref=f1e297]: S042 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e298]:
                  - text: Technical Methods
                  - generic [ref=f1e299]: Technical / functional / industry
                - cell "Active" [ref=f1e300]
                - cell "3" [ref=f1e301]
                - cell "0" [ref=f1e302]
                - cell [ref=f1e303]
              - row [ref=f1e304]:
                - cell "AWS Cloud Services S023 · Global · v1" [ref=f1e305]:
                  - button "AWS Cloud Services" [ref=f1e306] [cursor=pointer]
                  - generic [ref=f1e307]: S023 · Global · v1
                - cell "Software & Platforms Technical / functional / industry" [ref=f1e308]:
                  - text: Software & Platforms
                  - generic [ref=f1e309]: Technical / functional / industry
                - cell "Active" [ref=f1e310]
                - cell "5" [ref=f1e311]
                - cell "0" [ref=f1e312]
                - cell [ref=f1e313]
              - row [ref=f1e314]:
                - cell "Agile Delivery S040 · Global · v1" [ref=f1e315]:
                  - button "Agile Delivery" [ref=f1e316] [cursor=pointer]
                  - generic [ref=f1e317]: S040 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e318]:
                  - text: Technical Methods
                  - generic [ref=f1e319]: Technical / functional / industry
                - cell "Active" [ref=f1e320]
                - cell "4" [ref=f1e321]
                - cell "0" [ref=f1e322]
                - cell [ref=f1e323]
              - row [ref=f1e324]:
                - cell "Apache Spark S036 · Global · v1" [ref=f1e325]:
                  - button "Apache Spark" [ref=f1e326] [cursor=pointer]
                  - generic [ref=f1e327]: S036 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e328]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e329]: Technical / functional / industry
                - cell "Active" [ref=f1e330]
                - cell "2" [ref=f1e331]
                - cell "0" [ref=f1e332]
                - cell [ref=f1e333]
              - row [ref=f1e334]:
                - cell "Automated Testing S019 · Global · v1" [ref=f1e335]:
                  - button "Automated Testing" [ref=f1e336] [cursor=pointer]
                  - generic [ref=f1e337]: S019 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e338]:
                  - text: Technical Methods
                  - generic [ref=f1e339]: Technical / functional / industry
                - cell "Active" [ref=f1e340]
                - cell "7" [ref=f1e341]
                - cell "0" [ref=f1e342]
                - cell [ref=f1e343]
              - row [ref=f1e344]:
                - cell "CI/CD S024 · Global · v1" [ref=f1e345]:
                  - button "CI/CD" [ref=f1e346] [cursor=pointer]
                  - generic [ref=f1e347]: S024 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e348]:
                  - text: Technical Methods
                  - generic [ref=f1e349]: Technical / functional / industry
                - cell "Active" [ref=f1e350]
                - cell "5" [ref=f1e351]
                - cell "0" [ref=f1e352]
                - cell [ref=f1e353]
              - row [ref=f1e354]:
                - cell "Clinical Data Quality S031 · Global · v1" [ref=f1e355]:
                  - button "Clinical Data Quality" [ref=f1e356] [cursor=pointer]
                  - generic [ref=f1e357]: S031 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e358]:
                  - text: Technical Methods
                  - generic [ref=f1e359]: Technical / functional / industry
                - cell "Active" [ref=f1e360]
                - cell "3" [ref=f1e361]
                - cell "0" [ref=f1e362]
                - cell [ref=f1e363]
              - row [ref=f1e364]:
                - cell "Clinical Data Standards S029 · Global · v1" [ref=f1e365]:
                  - button "Clinical Data Standards" [ref=f1e366] [cursor=pointer]
                  - generic [ref=f1e367]: S029 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e368]:
                  - text: Industry Knowledge
                  - generic [ref=f1e369]: Technical / functional / industry
                - cell "Active" [ref=f1e370]
                - cell "5" [ref=f1e371]
                - cell "0" [ref=f1e372]
                - cell [ref=f1e373]
              - row [ref=f1e374]:
                - cell "Clinical Workflow Analysis S034 · Global · v1" [ref=f1e375]:
                  - button "Clinical Workflow Analysis" [ref=f1e376] [cursor=pointer]
                  - generic [ref=f1e377]: S034 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e378]:
                  - text: Technical Methods
                  - generic [ref=f1e379]: Technical / functional / industry
                - cell "Active" [ref=f1e380]
                - cell "3" [ref=f1e381]
                - cell "0" [ref=f1e382]
                - cell [ref=f1e383]
              - row [ref=f1e384]:
                - cell "Cloud Cost Management (FinOps) S062 · Global · v1" [ref=f1e385]:
                  - button "Cloud Cost Management (FinOps)" [ref=f1e386] [cursor=pointer]
                  - generic [ref=f1e387]: S062 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e388]:
                  - text: Technical Methods
                  - generic [ref=f1e389]: Technical / functional / industry
                - cell "Active" [ref=f1e390]
                - cell "2" [ref=f1e391]
                - cell "0" [ref=f1e392]
                - cell [ref=f1e393]
              - row [ref=f1e394]:
                - cell "Cloud Data Warehousing S037 · Global · v1" [ref=f1e395]:
                  - button "Cloud Data Warehousing" [ref=f1e396] [cursor=pointer]
                  - generic [ref=f1e397]: S037 · Global · v1
                - cell "Software & Platforms Technical / functional / industry" [ref=f1e398]:
                  - text: Software & Platforms
                  - generic [ref=f1e399]: Technical / functional / industry
                - cell "Active" [ref=f1e400]
                - cell "3" [ref=f1e401]
                - cell "0" [ref=f1e402]
                - cell [ref=f1e403]
              - row [ref=f1e404]:
                - cell "Credit Risk Analysis S010 · Global · v1" [ref=f1e405]:
                  - button "Credit Risk Analysis" [ref=f1e406] [cursor=pointer]
                  - generic [ref=f1e407]: S010 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e408]:
                  - text: Industry Knowledge
                  - generic [ref=f1e409]: Technical / functional / industry
                - cell "Active" [ref=f1e410]
                - cell "2" [ref=f1e411]
                - cell "0" [ref=f1e412]
                - cell [ref=f1e413]
              - row [ref=f1e414]:
                - cell "Crystal Reports S048 · Global · v1" [ref=f1e415]:
                  - button "Crystal Reports" [ref=f1e416] [cursor=pointer]
                  - generic [ref=f1e417]: S048 · Global · v1
                - cell "Software & Platforms Technical / functional / industry" [ref=f1e418]:
                  - text: Software & Platforms
                  - generic [ref=f1e419]: Technical / functional / industry
                - cell "Active" [ref=f1e420]
                - cell "2" [ref=f1e421]
                - cell "0" [ref=f1e422]
                - cell [ref=f1e423]
              - row [ref=f1e424]:
                - cell "Data Governance S043 · Global · v1" [ref=f1e425]:
                  - button "Data Governance" [ref=f1e426] [cursor=pointer]
                  - generic [ref=f1e427]: S043 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e428]:
                  - text: Technical Methods
                  - generic [ref=f1e429]: Technical / functional / industry
                - cell "Active" [ref=f1e430]
                - cell "7" [ref=f1e431]
                - cell "0" [ref=f1e432]
                - cell [ref=f1e433]
              - row [ref=f1e434]:
                - cell "Data Lakehouse Table Formats (Iceberg / Delta Lake) S060 · Global · v1" [ref=f1e435]:
                  - button "Data Lakehouse Table Formats (Iceberg / Delta Lake)" [ref=f1e436] [cursor=pointer]
                  - generic [ref=f1e437]: S060 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e438]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e439]: Technical / functional / industry
                - cell "Active" [ref=f1e440]
                - cell "2" [ref=f1e441]
                - cell "0" [ref=f1e442]
                - cell [ref=f1e443]
              - row [ref=f1e444]:
                - cell "Data Modelling S007 · Global · v1" [ref=f1e445]:
                  - button "Data Modelling" [ref=f1e446] [cursor=pointer]
                  - generic [ref=f1e447]: S007 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e448]:
                  - text: Technical Methods
                  - generic [ref=f1e449]: Technical / functional / industry
                - cell "Active" [ref=f1e450]
                - cell "3" [ref=f1e451]
                - cell "0" [ref=f1e452]
                - cell [ref=f1e453]
              - row [ref=f1e454]:
                - cell "Docker S021 · Global · v1" [ref=f1e455]:
                  - button "Docker" [ref=f1e456] [cursor=pointer]
                  - generic [ref=f1e457]: S021 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e458]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e459]: Technical / functional / industry
                - cell "Active" [ref=f1e460]
                - cell "7" [ref=f1e461]
                - cell "0" [ref=f1e462]
                - cell [ref=f1e463]
              - row [ref=f1e464]:
                - cell "ETL Processes S008 · Global · v1" [ref=f1e465]:
                  - button "ETL Processes" [ref=f1e466] [cursor=pointer]
                  - generic [ref=f1e467]: S008 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e468]:
                  - text: Technical Methods
                  - generic [ref=f1e469]: Technical / functional / industry
                - cell "Active" [ref=f1e470]
                - cell "1" [ref=f1e471]
                - cell "0" [ref=f1e472]
                - cell [ref=f1e473]
              - row [ref=f1e474]:
                - cell "Electronic Health Records (EHR) S028 · Global · v1" [ref=f1e475]:
                  - button "Electronic Health Records (EHR)" [ref=f1e476] [cursor=pointer]
                  - generic [ref=f1e477]: S028 · Global · v1
                - cell "Software & Platforms Technical / functional / industry" [ref=f1e478]:
                  - text: Software & Platforms
                  - generic [ref=f1e479]: Technical / functional / industry
                - cell "Active" [ref=f1e480]
                - cell "7" [ref=f1e481]
                - cell "0" [ref=f1e482]
                - cell [ref=f1e483]
              - row [ref=f1e484]:
                - cell "Excel VBA Macros S046 · Global · v1" [ref=f1e485]:
                  - button "Excel VBA Macros" [ref=f1e486] [cursor=pointer]
                  - generic [ref=f1e487]: S046 · Global · v1
                - cell "Programming & Query Languages Technical / functional / industry" [ref=f1e488]:
                  - text: Programming & Query Languages
                  - generic [ref=f1e489]: Technical / functional / industry
                - cell "Active" [ref=f1e490]
                - cell "3" [ref=f1e491]
                - cell "0" [ref=f1e492]
                - cell [ref=f1e493]
              - row [ref=f1e494]:
                - cell "Generative AI for Data Analytics S009 · Global · v1" [ref=f1e495]:
                  - button "Generative AI for Data Analytics" [ref=f1e496] [cursor=pointer]
                  - generic [ref=f1e497]: S009 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e498]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e499]: Technical / functional / industry
                - cell "Active" [ref=f1e500]
                - cell "9" [ref=f1e501]
                - cell "0" [ref=f1e502]
                - cell [ref=f1e503]
              - row [ref=f1e504]:
                - cell "Git S020 · Global · v1" [ref=f1e505]:
                  - button "Git" [ref=f1e506] [cursor=pointer]
                  - generic [ref=f1e507]: S020 · Global · v1
                - cell "Tools & Applications Technical / functional / industry" [ref=f1e508]:
                  - text: Tools & Applications
                  - generic [ref=f1e509]: Technical / functional / industry
                - cell "Active" [ref=f1e510]
                - cell "9" [ref=f1e511]
                - cell "0" [ref=f1e512]
                - cell [ref=f1e513]
              - row [ref=f1e514]:
                - cell "HL7 FHIR S027 · Global · v1" [ref=f1e515]:
                  - button "HL7 FHIR" [ref=f1e516] [cursor=pointer]
                  - generic [ref=f1e517]: S027 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e518]:
                  - text: Industry Knowledge
                  - generic [ref=f1e519]: Technical / functional / industry
                - cell "Active" [ref=f1e520]
                - cell "2" [ref=f1e521]
                - cell "0" [ref=f1e522]
                - cell [ref=f1e523]
              - row [ref=f1e524]:
                - cell "Healthcare Data Privacy S030 · Global · v1" [ref=f1e525]:
                  - button "Healthcare Data Privacy" [ref=f1e526] [cursor=pointer]
                  - generic [ref=f1e527]: S030 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e528]:
                  - text: Industry Knowledge
                  - generic [ref=f1e529]: Technical / functional / industry
                - cell "Active" [ref=f1e530]
                - cell "9" [ref=f1e531]
                - cell "0" [ref=f1e532]
                - cell [ref=f1e533]
              - row [ref=f1e534]:
                - cell "Healthcare Interoperability S032 · Global · v1" [ref=f1e535]:
                  - button "Healthcare Interoperability" [ref=f1e536] [cursor=pointer]
                  - generic [ref=f1e537]: S032 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e538]:
                  - text: Technical Methods
                  - generic [ref=f1e539]: Technical / functional / industry
                - cell "Active" [ref=f1e540]
                - cell "3" [ref=f1e541]
                - cell "0" [ref=f1e542]
                - cell [ref=f1e543]
              - row [ref=f1e544]:
                - cell "ISO 20022 Payment Data S063 · Global · v1" [ref=f1e545]:
                  - button "ISO 20022 Payment Data" [ref=f1e546] [cursor=pointer]
                  - generic [ref=f1e547]: S063 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e548]:
                  - text: Industry Knowledge
                  - generic [ref=f1e549]: Technical / functional / industry
                - cell "Active" [ref=f1e550]
                - cell "3" [ref=f1e551]
                - cell "0" [ref=f1e552]
                - cell [ref=f1e553]
              - row [ref=f1e554]:
                - cell "Informatica PowerCenter S052 · Global · v1" [ref=f1e555]:
                  - button "Informatica PowerCenter" [ref=f1e556] [cursor=pointer]
                  - generic [ref=f1e557]: S052 · Global · v1
                - cell "Software & Platforms Technical / functional / industry" [ref=f1e558]:
                  - text: Software & Platforms
                  - generic [ref=f1e559]: Technical / functional / industry
                - cell "Active" [ref=f1e560]
                - cell "2" [ref=f1e561]
                - cell "0" [ref=f1e562]
                - cell [ref=f1e563]
              - row [ref=f1e564]:
                - cell "Information Security Fundamentals S044 · Global · v1" [ref=f1e565]:
                  - button "Information Security Fundamentals" [ref=f1e566] [cursor=pointer]
                  - generic [ref=f1e567]: S044 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e568]:
                  - text: Industry Knowledge
                  - generic [ref=f1e569]: Technical / functional / industry
                - cell "Active" [ref=f1e570]
                - cell "10" [ref=f1e571]
                - cell "0" [ref=f1e572]
                - cell [ref=f1e573]
              - row [ref=f1e574]:
                - cell "Java S013 · Global · v1" [ref=f1e575]:
                  - button "Java" [ref=f1e576] [cursor=pointer]
                  - generic [ref=f1e577]: S013 · Global · v1
                - cell "Programming & Query Languages Technical / functional / industry" [ref=f1e578]:
                  - text: Programming & Query Languages
                  - generic [ref=f1e579]: Technical / functional / industry
                - cell "Active" [ref=f1e580]
                - cell "5" [ref=f1e581]
                - cell "0" [ref=f1e582]
                - cell [ref=f1e583]
              - row [ref=f1e584]:
                - cell "JavaScript S014 · Global · v1" [ref=f1e585]:
                  - button "JavaScript" [ref=f1e586] [cursor=pointer]
                  - generic [ref=f1e587]: S014 · Global · v1
                - cell "Programming & Query Languages Technical / functional / industry" [ref=f1e588]:
                  - text: Programming & Query Languages
                  - generic [ref=f1e589]: Technical / functional / industry
                - cell "Active" [ref=f1e590]
                - cell "3" [ref=f1e591]
                - cell "0" [ref=f1e592]
                - cell [ref=f1e593]
              - row [ref=f1e594]:
                - cell "Kubernetes S022 · Global · v1" [ref=f1e595]:
                  - button "Kubernetes" [ref=f1e596] [cursor=pointer]
                  - generic [ref=f1e597]: S022 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e598]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e599]: Technical / functional / industry
                - cell "Active" [ref=f1e600]
                - cell "3" [ref=f1e601]
                - cell "0" [ref=f1e602]
                - cell [ref=f1e603]
              - row [ref=f1e604]:
                - cell "Linux Administration S025 · Global · v1" [ref=f1e605]:
                  - button "Linux Administration" [ref=f1e606] [cursor=pointer]
                  - generic [ref=f1e607]: S025 · Global · v1
                - cell "Tools & Applications Technical / functional / industry" [ref=f1e608]:
                  - text: Tools & Applications
                  - generic [ref=f1e609]: Technical / functional / industry
                - cell "Active" [ref=f1e610]
                - cell "4" [ref=f1e611]
                - cell "0" [ref=f1e612]
                - cell [ref=f1e613]
              - row [ref=f1e614]:
                - cell "Machine Learning S035 · Global · v1" [ref=f1e615]:
                  - button "Machine Learning" [ref=f1e616] [cursor=pointer]
                  - generic [ref=f1e617]: S035 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e618]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e619]: Technical / functional / industry
                - cell "Active" [ref=f1e620]
                - cell "1" [ref=f1e621]
                - cell "0" [ref=f1e622]
                - cell [ref=f1e623]
              - row [ref=f1e624]:
                - cell "Microsoft Excel S003 · Global · v1" [ref=f1e625]:
                  - button "Microsoft Excel" [ref=f1e626] [cursor=pointer]
                  - generic [ref=f1e627]: S003 · Global · v1
                - cell "Tools & Applications Technical / functional / industry" [ref=f1e628]:
                  - text: Tools & Applications
                  - generic [ref=f1e629]: Technical / functional / industry
                - cell "Active" [ref=f1e630]
                - cell "17" [ref=f1e631]
                - cell "0" [ref=f1e632]
                - cell [ref=f1e633]
              - row [ref=f1e634]:
                - cell "Monitoring & Observability S026 · Global · v1" [ref=f1e635]:
                  - button "Monitoring & Observability" [ref=f1e636] [cursor=pointer]
                  - generic [ref=f1e637]: S026 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e638]:
                  - text: Technical Methods
                  - generic [ref=f1e639]: Technical / functional / industry
                - cell "Active" [ref=f1e640]
                - cell "3" [ref=f1e641]
                - cell "0" [ref=f1e642]
                - cell [ref=f1e643]
              - row [ref=f1e644]:
                - cell "Node.js S017 · Global · v1" [ref=f1e645]:
                  - button "Node.js" [ref=f1e646] [cursor=pointer]
                  - generic [ref=f1e647]: S017 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e648]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e649]: Technical / functional / industry
                - cell "Active" [ref=f1e650]
                - cell "3" [ref=f1e651]
                - cell "0" [ref=f1e652]
                - cell [ref=f1e653]
              - row [ref=f1e654]:
                - cell "OpenTelemetry S061 · Global · v1" [ref=f1e655]:
                  - button "OpenTelemetry" [ref=f1e656] [cursor=pointer]
                  - generic [ref=f1e657]: S061 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e658]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e659]: Technical / functional / industry
                - cell "Active" [ref=f1e660]
                - cell "2" [ref=f1e661]
                - cell "0" [ref=f1e662]
                - cell [ref=f1e663]
              - row [ref=f1e664]:
                - cell "Power BI S004 · Global · v1" [ref=f1e665]:
                  - button "Power BI" [ref=f1e666] [cursor=pointer]
                  - generic [ref=f1e667]: S004 · Global · v1
                - cell "Software & Platforms Technical / functional / industry" [ref=f1e668]:
                  - text: Software & Platforms
                  - generic [ref=f1e669]: Technical / functional / industry
                - cell "Active" [ref=f1e670]
                - cell "4" [ref=f1e671]
                - cell "0" [ref=f1e672]
                - cell [ref=f1e673]
              - row [ref=f1e674]:
                - cell "Product Analytics S038 · Global · v1" [ref=f1e675]:
                  - button "Product Analytics" [ref=f1e676] [cursor=pointer]
                  - generic [ref=f1e677]: S038 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e678]:
                  - text: Technical Methods
                  - generic [ref=f1e679]: Technical / functional / industry
                - cell "Active" [ref=f1e680]
                - cell "5" [ref=f1e681]
                - cell "0" [ref=f1e682]
                - cell [ref=f1e683]
              - row [ref=f1e684]:
                - cell "Project Planning S041 · Global · v1" [ref=f1e685]:
                  - button "Project Planning" [ref=f1e686] [cursor=pointer]
                  - generic [ref=f1e687]: S041 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e688]:
                  - text: Technical Methods
                  - generic [ref=f1e689]: Technical / functional / industry
                - cell "Active" [ref=f1e690]
                - cell "5" [ref=f1e691]
                - cell "0" [ref=f1e692]
                - cell [ref=f1e693]
              - row [ref=f1e694]:
                - cell "Puppet Configuration Management S051 · Global · v1" [ref=f1e695]:
                  - button "Puppet Configuration Management" [ref=f1e696] [cursor=pointer]
                  - generic [ref=f1e697]: S051 · Global · v1
                - cell "Tools & Applications Technical / functional / industry" [ref=f1e698]:
                  - text: Tools & Applications
                  - generic [ref=f1e699]: Technical / functional / industry
                - cell "Active" [ref=f1e700]
                - cell "2" [ref=f1e701]
                - cell "0" [ref=f1e702]
                - cell [ref=f1e703]
              - row [ref=f1e704]:
                - cell "Python S002 · Global · v1" [ref=f1e705]:
                  - button "Python" [ref=f1e706] [cursor=pointer]
                  - generic [ref=f1e707]: S002 · Global · v1
                - cell "Programming & Query Languages Technical / functional / industry" [ref=f1e708]:
                  - text: Programming & Query Languages
                  - generic [ref=f1e709]: Technical / functional / industry
                - cell "Active" [ref=f1e710]
                - cell "7" [ref=f1e711]
                - cell "0" [ref=f1e712]
                - cell [ref=f1e713]
              - row [ref=f1e714]:
                - cell "QlikView S047 · Global · v1" [ref=f1e715]:
                  - button "QlikView" [ref=f1e716] [cursor=pointer]
                  - generic [ref=f1e717]: S047 · Global · v1
                - cell "Software & Platforms Technical / functional / industry" [ref=f1e718]:
                  - text: Software & Platforms
                  - generic [ref=f1e719]: Technical / functional / industry
                - cell "Active" [ref=f1e720]
                - cell "2" [ref=f1e721]
                - cell "0" [ref=f1e722]
                - cell [ref=f1e723]
              - row [ref=f1e724]:
                - cell "REST API Design S018 · Global · v1" [ref=f1e725]:
                  - button "REST API Design" [ref=f1e726] [cursor=pointer]
                  - generic [ref=f1e727]: S018 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e728]:
                  - text: Technical Methods
                  - generic [ref=f1e729]: Technical / functional / industry
                - cell "Active" [ref=f1e730]
                - cell "8" [ref=f1e731]
                - cell "0" [ref=f1e732]
                - cell [ref=f1e733]
              - row [ref=f1e734]:
                - cell "React S016 · Global · v1" [ref=f1e735]:
                  - button "React" [ref=f1e736] [cursor=pointer]
                  - generic [ref=f1e737]: S016 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e738]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e739]: Technical / functional / industry
                - cell "Active" [ref=f1e740]
                - cell "3" [ref=f1e741]
                - cell "0" [ref=f1e742]
                - cell [ref=f1e743]
              - row [ref=f1e744]:
                - cell "Regulatory Reporting S012 · Global · v1" [ref=f1e745]:
                  - button "Regulatory Reporting" [ref=f1e746] [cursor=pointer]
                  - generic [ref=f1e747]: S012 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e748]:
                  - text: Industry Knowledge
                  - generic [ref=f1e749]: Technical / functional / industry
                - cell "Active" [ref=f1e750]
                - cell "5" [ref=f1e751]
                - cell "0" [ref=f1e752]
                - cell [ref=f1e753]
              - row [ref=f1e754]:
                - cell "Requirements Analysis S039 · Global · v1" [ref=f1e755]:
                  - button "Requirements Analysis" [ref=f1e756] [cursor=pointer]
                  - generic [ref=f1e757]: S039 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e758]:
                  - text: Technical Methods
                  - generic [ref=f1e759]: Technical / functional / industry
                - cell "Active" [ref=f1e760]
                - cell "10" [ref=f1e761]
                - cell "0" [ref=f1e762]
                - cell [ref=f1e763]
              - row [ref=f1e764]:
                - cell "Retrieval-Augmented Generation Applications S059 · Global · v1" [ref=f1e765]:
                  - button "Retrieval-Augmented Generation Applications" [ref=f1e766] [cursor=pointer]
                  - generic [ref=f1e767]: S059 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e768]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e769]: Technical / functional / industry
                - cell "Active" [ref=f1e770]
                - cell "2" [ref=f1e771]
                - cell "0" [ref=f1e772]
                - cell [ref=f1e773]
              - row [ref=f1e774]:
                - cell "Revenue Cycle Management S033 · Global · v1" [ref=f1e775]:
                  - button "Revenue Cycle Management" [ref=f1e776] [cursor=pointer]
                  - generic [ref=f1e777]: S033 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e778]:
                  - text: Industry Knowledge
                  - generic [ref=f1e779]: Technical / functional / industry
                - cell "Active" [ref=f1e780]
                - cell "2" [ref=f1e781]
                - cell "0" [ref=f1e782]
                - cell [ref=f1e783]
              - row [ref=f1e784]:
                - cell "SAS (Base / Enterprise Guide) S045 · Global · v1" [ref=f1e785]:
                  - button "SAS (Base / Enterprise Guide)" [ref=f1e786] [cursor=pointer]
                  - generic [ref=f1e787]: S045 · Global · v1
                - cell "Programming & Query Languages Technical / functional / industry" [ref=f1e788]:
                  - text: Programming & Query Languages
                  - generic [ref=f1e789]: Technical / functional / industry
                - cell "Active" [ref=f1e790]
                - cell "3" [ref=f1e791]
                - cell "0" [ref=f1e792]
                - cell [ref=f1e793]
              - row [ref=f1e794]:
                - cell "SOAP Web Services S050 · Global · v1" [ref=f1e795]:
                  - button "SOAP Web Services" [ref=f1e796] [cursor=pointer]
                  - generic [ref=f1e797]: S050 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e798]:
                  - text: Technical Methods
                  - generic [ref=f1e799]: Technical / functional / industry
                - cell "Active" [ref=f1e800]
                - cell "3" [ref=f1e801]
                - cell "0" [ref=f1e802]
                - cell [ref=f1e803]
              - row [ref=f1e804]:
                - cell "SQL S001 · Global · v1" [ref=f1e805]:
                  - button "SQL" [ref=f1e806] [cursor=pointer]
                  - generic [ref=f1e807]: S001 · Global · v1
                - cell "Programming & Query Languages Technical / functional / industry" [ref=f1e808]:
                  - text: Programming & Query Languages
                  - generic [ref=f1e809]: Technical / functional / industry
                - cell "Active" [ref=f1e810]
                - cell "14" [ref=f1e811]
                - cell "0" [ref=f1e812]
                - cell [ref=f1e813]
              - row [ref=f1e814]:
                - cell "Statistical Analysis S006 · Global · v1" [ref=f1e815]:
                  - button "Statistical Analysis" [ref=f1e816] [cursor=pointer]
                  - generic [ref=f1e817]: S006 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e818]:
                  - text: Technical Methods
                  - generic [ref=f1e819]: Technical / functional / industry
                - cell "Active" [ref=f1e820]
                - cell "12" [ref=f1e821]
                - cell "0" [ref=f1e822]
                - cell [ref=f1e823]
              - row [ref=f1e824]:
                - cell "Tableau S005 · Global · v1" [ref=f1e825]:
                  - button "Tableau" [ref=f1e826] [cursor=pointer]
                  - generic [ref=f1e827]: S005 · Global · v1
                - cell "Software & Platforms Technical / functional / industry" [ref=f1e828]:
                  - text: Software & Platforms
                  - generic [ref=f1e829]: Technical / functional / industry
                - cell "Active" [ref=f1e830]
                - cell "1" [ref=f1e831]
                - cell "0" [ref=f1e832]
                - cell [ref=f1e833]
              - row [ref=f1e834]:
                - cell "TypeScript S015 · Global · v1" [ref=f1e835]:
                  - button "TypeScript" [ref=f1e836] [cursor=pointer]
                  - generic [ref=f1e837]: S015 · Global · v1
                - cell "Programming & Query Languages Technical / functional / industry" [ref=f1e838]:
                  - text: Programming & Query Languages
                  - generic [ref=f1e839]: Technical / functional / industry
                - cell "Active" [ref=f1e840]
                - cell "3" [ref=f1e841]
                - cell "0" [ref=f1e842]
                - cell [ref=f1e843]
              - row [ref=f1e844]:
                - cell "dbt (data build tool) S058 · Global · v1" [ref=f1e845]:
                  - button "dbt (data build tool)" [ref=f1e846] [cursor=pointer]
                  - generic [ref=f1e847]: S058 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e848]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e849]: Technical / functional / industry
                - cell "Active" [ref=f1e850]
                - cell "3" [ref=f1e851]
                - cell "0" [ref=f1e852]
                - cell [ref=f1e853]
              - row [ref=f1e854]:
                - cell "jQuery S049 · Global · v1" [ref=f1e855]:
                  - button "jQuery" [ref=f1e856] [cursor=pointer]
                  - generic [ref=f1e857]: S049 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e858]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e859]: Technical / functional / industry
                - cell "Active" [ref=f1e860]
                - cell "3" [ref=f1e861]
                - cell "0" [ref=f1e862]
                - cell [ref=f1e863]
  - alert [ref=f1e864]
```

# Test source

```ts
  12  | 
  13  | test.describe("Skill ID resolution and duplicate prevention", () => {
  14  |   test.skip(!enabled, "Requires a migrated isolated PostgreSQL browser environment.");
  15  | 
  16  |   test("TC06: SQL Querying offers all four choices without creating a duplicate", async ({ page }, info) => {
  17  |     await loginAsHr(page);
  18  |     await page.goto("/skills");
  19  |     const editor = page.getByRole("region", { name: "Skill editor" });
  20  |     const matches = editor.getByRole("region", { name: "Skill identity matches" });
  21  |     const name = editor.getByRole("textbox", { name: "name", exact: true });
  22  |     async function enterDuplicate() {
  23  |       await page.getByRole("button", { name: "Create company skill", exact: true }).click();
  24  |       await name.fill("SQL Querying");
  25  |       await expect(matches).toContainText("S001");
  26  |     }
  27  |     await enterDuplicate();
  28  |     for (const choice of ["Use Existing Skill", "Add as alias", "Create a genuinely different skill", "Request library update"]) {
  29  |       await expect(matches.getByRole("button", { name: choice, exact: true })).toBeVisible();
  30  |     }
  31  |     await expect(editor.getByRole("button", { name: "Save skill" })).toBeDisabled();
  32  |     await page.screenshot({ path: info.outputPath("tc06-duplicate-choices.png"), fullPage: true });
  33  | 
  34  |     await matches.getByRole("button", { name: "Create a genuinely different skill" }).click();
  35  |     await expect(name).toHaveValue("");
  36  |     await name.fill("SQL Querying");
  37  |     await matches.getByRole("button", { name: "Use Existing Skill" }).click();
  38  |     const detail = page.getByRole("region", { name: "Skill details" });
  39  |     await expect(detail).toContainText("S001");
  40  | 
  41  |     await enterDuplicate();
  42  |     await matches.getByRole("button", { name: "Add as alias" }).click();
  43  |     const aliasReview = detail.getByRole("region", { name: "Alias confirmation" });
  44  |     await expect(aliasReview.getByText("This name already identifies SQL.")).toBeVisible();
  45  | 
  46  |     await enterDuplicate();
  47  |     await matches.getByRole("button", { name: "Request library update" }).click();
  48  |     await detail.getByLabel("Propose a library update").fill("UAT request to review SQL examples.");
  49  |     await detail.getByRole("button", { name: "Request library update" }).click();
  50  |     await expect(page.getByRole("status")).toContainText("Library update request saved for review.");
  51  |   });
  52  | 
  53  |   test("normalised and alias duplicates offer existing record; a similar name requires review", async ({ page }) => {
  54  |     await loginAsHr(page);
  55  |     await page.goto("/skills");
  56  |     const formOptionsResponse = page.waitForResponse(response => response.url().includes("/api/v1/skills/form-options"));
  57  |     await page.getByRole("button", { name: "Create company skill", exact: true }).click();
  58  |     expect((await formOptionsResponse).status()).toBe(200);
  59  | 
  60  |     const editor = page.getByRole("region", { name: "Skill editor" });
  61  |     await expect(editor.getByText("Loading approved form options…")).toBeHidden();
  62  |     await expect(editor.getByLabel("Category")).toContainText("Programming & Query Languages");
  63  |     await editor.getByRole("textbox", { name: "definition", exact: true }).fill("A separately governed curriculum skill with observable evidence.");
  64  |     await editor.getByRole("textbox", { name: "name", exact: true }).fill("  pY-thon  ");
  65  |     await expect(editor.getByRole("region", { name: "Skill identity matches" })).toContainText("Python");
  66  |     await expect(editor.getByRole("region", { name: "Skill identity matches" })).toContainText("Confirmed existing skill");
  67  |     await expect(editor.getByRole("button", { name: "Use Existing Skill" })).toBeVisible();
  68  |     await expect(editor.getByRole("button", { name: "Save skill" })).toBeDisabled();
  69  | 
  70  |     await editor.getByRole("textbox", { name: "name", exact: true }).fill("Structured Query Language");
  71  |     await expect(editor.getByRole("region", { name: "Skill identity matches" })).toContainText("SQL");
  72  |     await expect(editor.getByRole("region", { name: "Skill identity matches" })).toContainText("S001");
  73  | 
  74  |     await editor.getByRole("textbox", { name: "name", exact: true }).fill("Python Programming");
  75  |     await editor.getByLabel("Distinct Reason Category").selectOption({ label: "Different observable assessment evidence" });
  76  |     await editor.getByLabel("Distinct Reason", { exact: true }).fill("Separate curriculum with an independently approved assessment policy.");
  77  |     await expect(editor.getByRole("region", { name: "Skill identity matches" })).toContainText("Similar skill — review required");
  78  |     await expect(editor.getByRole("button", { name: "Request Distinct Skill" })).toBeEnabled();
  79  |     await editor.getByRole("button", { name: "Request Distinct Skill" }).click();
  80  |     await expect(page.getByRole("status")).toContainText("pending platform review");
  81  |     await expect(page.getByRole("status")).toContainText("No Skill ID has been created");
  82  |     await page.screenshot({ path: test.info().outputPath("duplicate-resolution.png"), fullPage: true });
  83  |   });
  84  | 
  85  |   test("structured controls create a tenant skill without manual IDs and retain relationships", async ({ page }) => {
  86  |     const unique = `Browser structured skill ${Date.now()}`;
  87  |     await loginAsHr(page);
  88  |     await page.goto("/skills");
  89  |     const formOptionsResponse = page.waitForResponse(response => response.url().includes("/api/v1/skills/form-options"));
  90  |     await page.getByRole("button", { name: "Create company skill", exact: true }).click();
  91  |     expect((await formOptionsResponse).status()).toBe(200);
  92  |     const editor = page.getByRole("region", { name: "Skill editor" });
  93  |     await editor.getByRole("textbox", { name: "name", exact: true }).fill(unique);
  94  |     await editor.getByRole("textbox", { name: "definition", exact: true }).fill("A browser-created structured skill with observable evidence.");
  95  |     await editor.getByLabel("Category").selectOption({ label: "Technical" });
  96  |     await editor.getByLabel("Skill Type").selectOption({ label: "Technical" });
  97  |     await editor.getByLabel("Search existing skills").fill("S001");
  98  |     await editor.getByLabel("Parent Skill").selectOption("S001");
  99  |     await editor.getByLabel("Search existing skills").fill("S002");
  100 |     await editor.getByLabel("Add Related Skill").selectOption("S002");
  101 |     await editor.getByRole("button", { name: "Add related skill" }).click();
  102 |     for (const level of ["L1", "L2", "L3", "L4", "L5"]) {
  103 |       await editor.getByLabel(`${level} Definition`).fill(`${level} performs the defined task with observable evidence.`);
  104 |     }
  105 |     await editor.getByLabel("Work sample").check();
  106 |     await editor.getByLabel("Add Evidence").fill("Reviewed work sample");
  107 |     await editor.getByRole("button", { name: "Add evidence" }).click();
  108 |     await editor.getByLabel("Add Measurable Outcome").fill("Completes the task with no material defects");
  109 |     await editor.getByRole("button", { name: "Add outcome" }).click();
  110 |     await editor.getByLabel("Source Type").selectOption({ label: "Job Analysis" });
  111 |     await editor.getByLabel("Source Reference").fill("document:browser-structured-skill");
> 112 |     await editor.getByLabel("Source Evidence").fill("Approved browser evidence fixture");
      |                                                ^ Error: locator.fill: Error: strict mode violation: getByRole('region', { name: 'Skill editor' }).getByLabel('Source Evidence') resolved to 2 elements:
  113 |     await editor.getByLabel("Review Date").fill("2027-01-15");
  114 |     await editor.getByRole("button", { name: "Save skill" }).click();
  115 |     await expect(page.getByRole("status")).toContainText("Skill created.");
  116 |     const detail = page.getByRole("region", { name: "Skill details" });
  117 |     await expect(detail).toContainText(unique);
  118 |     await expect(detail).toContainText("Parent skill: S001");
  119 |     await expect(detail).toContainText("Related skills: S002");
  120 |     await page.screenshot({ path: test.info().outputPath("structured-create.png"), fullPage: true });
  121 |   });
  122 | });
  123 | 
```