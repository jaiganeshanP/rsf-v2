# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: skill-id-resolution.spec.ts >> Skill ID resolution and duplicate prevention >> structured controls create a tenant skill without manual IDs and retain relationships
- Location: e2e/skill-id-resolution.spec.ts:48:3

# Error details

```
Test timeout of 60000ms exceeded.
```

```
Error: locator.fill: Test timeout of 60000ms exceeded.
Call log:
  - waiting for getByRole('region', { name: 'Skill editor' }).getByLabel('Skill Name', { exact: true })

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
              - button "Create company skill" [active] [ref=f1e146] [cursor=pointer]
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
                - option "Industry Knowledge"
                - option "Programming & Query Languages"
                - option "Software & Platforms"
                - option "Technical Methods"
                - option "Tools & Applications"
            - generic [ref=f1e156]:
              - text: Type
              - combobox "Type" [ref=f1e157]:
                - option "All types" [selected]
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
                  - textbox "name" [ref=f1e167]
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
                  - textbox "definition" [ref=f1e174]
              - region "Relationships" [ref=f1e175]:
                - heading "Relationships" [level=3] [ref=f1e176]
                - paragraph [ref=f1e177]: Select existing Skill IDs; parent and related skills are validated against your authorised tenant scope.
                - generic [ref=f1e178]:
                  - text: Search existing skills
                  - textbox "Search existing skills" [ref=f1e179]:
                    - /placeholder: Skill ID, name, or status
                - generic [ref=f1e180]:
                  - text: Parent Skill
                  - combobox "Parent Skill" [ref=f1e181]:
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
                - generic [ref=f1e182]:
                  - combobox "Add Related Skill" [ref=f1e183]:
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
                  - button "Add related skill" [disabled] [ref=f1e184]
              - region "Aliases" [ref=f1e185]:
                - heading "Approved aliases" [level=3] [ref=f1e186]
                - generic [ref=f1e187]:
                  - textbox "Add Alias" [ref=f1e188]
                  - button "Add alias" [disabled] [ref=f1e189]
              - region "Proficiency definitions" [ref=f1e190]:
                - heading "Proficiency definitions (approved L1–L5 scale)" [level=3] [ref=f1e191]
                - paragraph [ref=f1e192]: Describe observable performance for each level. If you define one level, define all five.
                - generic [ref=f1e193]:
                  - generic [ref=f1e194]:
                    - text: L1
                    - textbox "L1 Definition" [ref=f1e195]
                  - generic [ref=f1e196]:
                    - text: L2
                    - textbox "L2 Definition" [ref=f1e197]
                  - generic [ref=f1e198]:
                    - text: L3
                    - textbox "L3 Definition" [ref=f1e199]
                  - generic [ref=f1e200]:
                    - text: L4
                    - textbox "L4 Definition" [ref=f1e201]
                  - generic [ref=f1e202]:
                    - text: L5
                    - textbox "L5 Definition" [ref=f1e203]
              - region "Assessment criteria" [ref=f1e204]:
                - heading "Assessment criteria" [level=3] [ref=f1e205]
                - paragraph [ref=f1e206]: Capture evidence, approved methods and measurable outcomes.
                - group "Assessment methods" [ref=f1e207]:
                  - generic [ref=f1e209]:
                    - generic [ref=f1e210]:
                      - checkbox "Work sample" [ref=f1e211]
                      - text: Work sample
                    - generic [ref=f1e212]:
                      - checkbox "Practical demonstration" [ref=f1e213]
                      - text: Practical demonstration
                    - generic [ref=f1e214]:
                      - checkbox "Knowledge assessment" [ref=f1e215]
                      - text: Knowledge assessment
                    - generic [ref=f1e216]:
                      - checkbox "Manager observation" [ref=f1e217]
                      - text: Manager observation
                    - generic [ref=f1e218]:
                      - checkbox "Portfolio review" [ref=f1e219]
                      - text: Portfolio review
                    - generic [ref=f1e220]:
                      - checkbox "Credential verification" [ref=f1e221]
                      - text: Credential verification
                - generic [ref=f1e222]:
                  - textbox "Add Evidence" [ref=f1e223]
                  - button "Add evidence" [disabled] [ref=f1e224]
                - generic [ref=f1e225]:
                  - textbox "Add Measurable Outcome" [ref=f1e226]
                  - button "Add outcome" [disabled] [ref=f1e227]
              - region "Source evidence" [ref=f1e228]:
                - heading "Source evidence" [level=3] [ref=f1e229]
                - generic [ref=f1e230]:
                  - text: Source Type
                  - combobox "Source Type" [ref=f1e231]:
                    - option "Not recorded" [selected]
                    - option "Master Library"
                    - option "Organisation"
                    - option "Industry Framework"
                    - option "Licensed Dataset"
                    - option "Market Research"
                    - option "Job Analysis"
                - generic [ref=f1e232]:
                  - text: Reference URL or document
                  - textbox "Source Reference" [ref=f1e233]:
                    - /placeholder: https://… or document:…
                - generic [ref=f1e234]:
                  - text: Evidence
                  - textbox "Source Evidence" [ref=f1e235]
                - generic [ref=f1e236]:
                  - text: Review Date
                  - textbox "Review Date" [ref=f1e237]
              - region "Skill identity matches"
              - generic [ref=f1e238]:
                - button "Save skill" [ref=f1e239] [cursor=pointer]
                - button "Cancel" [ref=f1e240] [cursor=pointer]
          - paragraph [ref=f1e241]: 60 skills found
          - table [ref=f1e243]:
            - rowgroup [ref=f1e244]:
              - row [ref=f1e245]:
                - columnheader "Skill" [ref=f1e246]
                - columnheader "Category / type" [ref=f1e247]
                - columnheader "Status" [ref=f1e248]
                - columnheader "Roles mapped" [ref=f1e249]
                - columnheader "Archived mappings" [ref=f1e250]
                - columnheader "Actions" [ref=f1e251]
            - rowgroup [ref=f1e252]:
              - row [ref=f1e253]:
                - cell "AI Model Risk Management S064 · Global · v1" [ref=f1e254]:
                  - button "AI Model Risk Management" [ref=f1e255] [cursor=pointer]
                  - generic [ref=f1e256]: S064 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e257]:
                  - text: Industry Knowledge
                  - generic [ref=f1e258]: Technical / functional / industry
                - cell "Active" [ref=f1e259]
                - cell "3" [ref=f1e260]
                - cell "0" [ref=f1e261]
                - cell [ref=f1e262]
              - row [ref=f1e263]:
                - cell "AI-Assisted Clinical Documentation Review S065 · Global · v1" [ref=f1e264]:
                  - button "AI-Assisted Clinical Documentation Review" [ref=f1e265] [cursor=pointer]
                  - generic [ref=f1e266]: S065 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e267]:
                  - text: Industry Knowledge
                  - generic [ref=f1e268]: Technical / functional / industry
                - cell "Active" [ref=f1e269]
                - cell "3" [ref=f1e270]
                - cell "0" [ref=f1e271]
                - cell [ref=f1e272]
              - row [ref=f1e273]:
                - cell "AML Transaction Monitoring S011 · Global · v1" [ref=f1e274]:
                  - button "AML Transaction Monitoring" [ref=f1e275] [cursor=pointer]
                  - generic [ref=f1e276]: S011 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e277]:
                  - text: Industry Knowledge
                  - generic [ref=f1e278]: Technical / functional / industry
                - cell "Active" [ref=f1e279]
                - cell "1" [ref=f1e280]
                - cell "0" [ref=f1e281]
                - cell [ref=f1e282]
              - row [ref=f1e283]:
                - cell "API Integration S042 · Global · v1" [ref=f1e284]:
                  - button "API Integration" [ref=f1e285] [cursor=pointer]
                  - generic [ref=f1e286]: S042 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e287]:
                  - text: Technical Methods
                  - generic [ref=f1e288]: Technical / functional / industry
                - cell "Active" [ref=f1e289]
                - cell "3" [ref=f1e290]
                - cell "0" [ref=f1e291]
                - cell [ref=f1e292]
              - row [ref=f1e293]:
                - cell "AWS Cloud Services S023 · Global · v1" [ref=f1e294]:
                  - button "AWS Cloud Services" [ref=f1e295] [cursor=pointer]
                  - generic [ref=f1e296]: S023 · Global · v1
                - cell "Software & Platforms Technical / functional / industry" [ref=f1e297]:
                  - text: Software & Platforms
                  - generic [ref=f1e298]: Technical / functional / industry
                - cell "Active" [ref=f1e299]
                - cell "5" [ref=f1e300]
                - cell "0" [ref=f1e301]
                - cell [ref=f1e302]
              - row [ref=f1e303]:
                - cell "Agile Delivery S040 · Global · v1" [ref=f1e304]:
                  - button "Agile Delivery" [ref=f1e305] [cursor=pointer]
                  - generic [ref=f1e306]: S040 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e307]:
                  - text: Technical Methods
                  - generic [ref=f1e308]: Technical / functional / industry
                - cell "Active" [ref=f1e309]
                - cell "4" [ref=f1e310]
                - cell "0" [ref=f1e311]
                - cell [ref=f1e312]
              - row [ref=f1e313]:
                - cell "Apache Spark S036 · Global · v1" [ref=f1e314]:
                  - button "Apache Spark" [ref=f1e315] [cursor=pointer]
                  - generic [ref=f1e316]: S036 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e317]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e318]: Technical / functional / industry
                - cell "Active" [ref=f1e319]
                - cell "2" [ref=f1e320]
                - cell "0" [ref=f1e321]
                - cell [ref=f1e322]
              - row [ref=f1e323]:
                - cell "Automated Testing S019 · Global · v1" [ref=f1e324]:
                  - button "Automated Testing" [ref=f1e325] [cursor=pointer]
                  - generic [ref=f1e326]: S019 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e327]:
                  - text: Technical Methods
                  - generic [ref=f1e328]: Technical / functional / industry
                - cell "Active" [ref=f1e329]
                - cell "7" [ref=f1e330]
                - cell "0" [ref=f1e331]
                - cell [ref=f1e332]
              - row [ref=f1e333]:
                - cell "CI/CD S024 · Global · v1" [ref=f1e334]:
                  - button "CI/CD" [ref=f1e335] [cursor=pointer]
                  - generic [ref=f1e336]: S024 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e337]:
                  - text: Technical Methods
                  - generic [ref=f1e338]: Technical / functional / industry
                - cell "Active" [ref=f1e339]
                - cell "5" [ref=f1e340]
                - cell "0" [ref=f1e341]
                - cell [ref=f1e342]
              - row [ref=f1e343]:
                - cell "Clinical Data Quality S031 · Global · v1" [ref=f1e344]:
                  - button "Clinical Data Quality" [ref=f1e345] [cursor=pointer]
                  - generic [ref=f1e346]: S031 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e347]:
                  - text: Technical Methods
                  - generic [ref=f1e348]: Technical / functional / industry
                - cell "Active" [ref=f1e349]
                - cell "3" [ref=f1e350]
                - cell "0" [ref=f1e351]
                - cell [ref=f1e352]
              - row [ref=f1e353]:
                - cell "Clinical Data Standards S029 · Global · v1" [ref=f1e354]:
                  - button "Clinical Data Standards" [ref=f1e355] [cursor=pointer]
                  - generic [ref=f1e356]: S029 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e357]:
                  - text: Industry Knowledge
                  - generic [ref=f1e358]: Technical / functional / industry
                - cell "Active" [ref=f1e359]
                - cell "5" [ref=f1e360]
                - cell "0" [ref=f1e361]
                - cell [ref=f1e362]
              - row [ref=f1e363]:
                - cell "Clinical Workflow Analysis S034 · Global · v1" [ref=f1e364]:
                  - button "Clinical Workflow Analysis" [ref=f1e365] [cursor=pointer]
                  - generic [ref=f1e366]: S034 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e367]:
                  - text: Technical Methods
                  - generic [ref=f1e368]: Technical / functional / industry
                - cell "Active" [ref=f1e369]
                - cell "3" [ref=f1e370]
                - cell "0" [ref=f1e371]
                - cell [ref=f1e372]
              - row [ref=f1e373]:
                - cell "Cloud Cost Management (FinOps) S062 · Global · v1" [ref=f1e374]:
                  - button "Cloud Cost Management (FinOps)" [ref=f1e375] [cursor=pointer]
                  - generic [ref=f1e376]: S062 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e377]:
                  - text: Technical Methods
                  - generic [ref=f1e378]: Technical / functional / industry
                - cell "Active" [ref=f1e379]
                - cell "2" [ref=f1e380]
                - cell "0" [ref=f1e381]
                - cell [ref=f1e382]
              - row [ref=f1e383]:
                - cell "Cloud Data Warehousing S037 · Global · v1" [ref=f1e384]:
                  - button "Cloud Data Warehousing" [ref=f1e385] [cursor=pointer]
                  - generic [ref=f1e386]: S037 · Global · v1
                - cell "Software & Platforms Technical / functional / industry" [ref=f1e387]:
                  - text: Software & Platforms
                  - generic [ref=f1e388]: Technical / functional / industry
                - cell "Active" [ref=f1e389]
                - cell "3" [ref=f1e390]
                - cell "0" [ref=f1e391]
                - cell [ref=f1e392]
              - row [ref=f1e393]:
                - cell "Credit Risk Analysis S010 · Global · v1" [ref=f1e394]:
                  - button "Credit Risk Analysis" [ref=f1e395] [cursor=pointer]
                  - generic [ref=f1e396]: S010 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e397]:
                  - text: Industry Knowledge
                  - generic [ref=f1e398]: Technical / functional / industry
                - cell "Active" [ref=f1e399]
                - cell "2" [ref=f1e400]
                - cell "0" [ref=f1e401]
                - cell [ref=f1e402]
              - row [ref=f1e403]:
                - cell "Crystal Reports S048 · Global · v1" [ref=f1e404]:
                  - button "Crystal Reports" [ref=f1e405] [cursor=pointer]
                  - generic [ref=f1e406]: S048 · Global · v1
                - cell "Software & Platforms Technical / functional / industry" [ref=f1e407]:
                  - text: Software & Platforms
                  - generic [ref=f1e408]: Technical / functional / industry
                - cell "Active" [ref=f1e409]
                - cell "2" [ref=f1e410]
                - cell "0" [ref=f1e411]
                - cell [ref=f1e412]
              - row [ref=f1e413]:
                - cell "Data Governance S043 · Global · v1" [ref=f1e414]:
                  - button "Data Governance" [ref=f1e415] [cursor=pointer]
                  - generic [ref=f1e416]: S043 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e417]:
                  - text: Technical Methods
                  - generic [ref=f1e418]: Technical / functional / industry
                - cell "Active" [ref=f1e419]
                - cell "7" [ref=f1e420]
                - cell "0" [ref=f1e421]
                - cell [ref=f1e422]
              - row [ref=f1e423]:
                - cell "Data Lakehouse Table Formats (Iceberg / Delta Lake) S060 · Global · v1" [ref=f1e424]:
                  - button "Data Lakehouse Table Formats (Iceberg / Delta Lake)" [ref=f1e425] [cursor=pointer]
                  - generic [ref=f1e426]: S060 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e427]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e428]: Technical / functional / industry
                - cell "Active" [ref=f1e429]
                - cell "2" [ref=f1e430]
                - cell "0" [ref=f1e431]
                - cell [ref=f1e432]
              - row [ref=f1e433]:
                - cell "Data Modelling S007 · Global · v1" [ref=f1e434]:
                  - button "Data Modelling" [ref=f1e435] [cursor=pointer]
                  - generic [ref=f1e436]: S007 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e437]:
                  - text: Technical Methods
                  - generic [ref=f1e438]: Technical / functional / industry
                - cell "Active" [ref=f1e439]
                - cell "3" [ref=f1e440]
                - cell "0" [ref=f1e441]
                - cell [ref=f1e442]
              - row [ref=f1e443]:
                - cell "Docker S021 · Global · v1" [ref=f1e444]:
                  - button "Docker" [ref=f1e445] [cursor=pointer]
                  - generic [ref=f1e446]: S021 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e447]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e448]: Technical / functional / industry
                - cell "Active" [ref=f1e449]
                - cell "7" [ref=f1e450]
                - cell "0" [ref=f1e451]
                - cell [ref=f1e452]
              - row [ref=f1e453]:
                - cell "ETL Processes S008 · Global · v1" [ref=f1e454]:
                  - button "ETL Processes" [ref=f1e455] [cursor=pointer]
                  - generic [ref=f1e456]: S008 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e457]:
                  - text: Technical Methods
                  - generic [ref=f1e458]: Technical / functional / industry
                - cell "Active" [ref=f1e459]
                - cell "1" [ref=f1e460]
                - cell "0" [ref=f1e461]
                - cell [ref=f1e462]
              - row [ref=f1e463]:
                - cell "Electronic Health Records (EHR) S028 · Global · v1" [ref=f1e464]:
                  - button "Electronic Health Records (EHR)" [ref=f1e465] [cursor=pointer]
                  - generic [ref=f1e466]: S028 · Global · v1
                - cell "Software & Platforms Technical / functional / industry" [ref=f1e467]:
                  - text: Software & Platforms
                  - generic [ref=f1e468]: Technical / functional / industry
                - cell "Active" [ref=f1e469]
                - cell "7" [ref=f1e470]
                - cell "0" [ref=f1e471]
                - cell [ref=f1e472]
              - row [ref=f1e473]:
                - cell "Excel VBA Macros S046 · Global · v1" [ref=f1e474]:
                  - button "Excel VBA Macros" [ref=f1e475] [cursor=pointer]
                  - generic [ref=f1e476]: S046 · Global · v1
                - cell "Programming & Query Languages Technical / functional / industry" [ref=f1e477]:
                  - text: Programming & Query Languages
                  - generic [ref=f1e478]: Technical / functional / industry
                - cell "Active" [ref=f1e479]
                - cell "3" [ref=f1e480]
                - cell "0" [ref=f1e481]
                - cell [ref=f1e482]
              - row [ref=f1e483]:
                - cell "Generative AI for Data Analytics S009 · Global · v1" [ref=f1e484]:
                  - button "Generative AI for Data Analytics" [ref=f1e485] [cursor=pointer]
                  - generic [ref=f1e486]: S009 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e487]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e488]: Technical / functional / industry
                - cell "Active" [ref=f1e489]
                - cell "9" [ref=f1e490]
                - cell "0" [ref=f1e491]
                - cell [ref=f1e492]
              - row [ref=f1e493]:
                - cell "Git S020 · Global · v1" [ref=f1e494]:
                  - button "Git" [ref=f1e495] [cursor=pointer]
                  - generic [ref=f1e496]: S020 · Global · v1
                - cell "Tools & Applications Technical / functional / industry" [ref=f1e497]:
                  - text: Tools & Applications
                  - generic [ref=f1e498]: Technical / functional / industry
                - cell "Active" [ref=f1e499]
                - cell "9" [ref=f1e500]
                - cell "0" [ref=f1e501]
                - cell [ref=f1e502]
              - row [ref=f1e503]:
                - cell "HL7 FHIR S027 · Global · v1" [ref=f1e504]:
                  - button "HL7 FHIR" [ref=f1e505] [cursor=pointer]
                  - generic [ref=f1e506]: S027 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e507]:
                  - text: Industry Knowledge
                  - generic [ref=f1e508]: Technical / functional / industry
                - cell "Active" [ref=f1e509]
                - cell "2" [ref=f1e510]
                - cell "0" [ref=f1e511]
                - cell [ref=f1e512]
              - row [ref=f1e513]:
                - cell "Healthcare Data Privacy S030 · Global · v1" [ref=f1e514]:
                  - button "Healthcare Data Privacy" [ref=f1e515] [cursor=pointer]
                  - generic [ref=f1e516]: S030 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e517]:
                  - text: Industry Knowledge
                  - generic [ref=f1e518]: Technical / functional / industry
                - cell "Active" [ref=f1e519]
                - cell "9" [ref=f1e520]
                - cell "0" [ref=f1e521]
                - cell [ref=f1e522]
              - row [ref=f1e523]:
                - cell "Healthcare Interoperability S032 · Global · v1" [ref=f1e524]:
                  - button "Healthcare Interoperability" [ref=f1e525] [cursor=pointer]
                  - generic [ref=f1e526]: S032 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e527]:
                  - text: Technical Methods
                  - generic [ref=f1e528]: Technical / functional / industry
                - cell "Active" [ref=f1e529]
                - cell "3" [ref=f1e530]
                - cell "0" [ref=f1e531]
                - cell [ref=f1e532]
              - row [ref=f1e533]:
                - cell "ISO 20022 Payment Data S063 · Global · v1" [ref=f1e534]:
                  - button "ISO 20022 Payment Data" [ref=f1e535] [cursor=pointer]
                  - generic [ref=f1e536]: S063 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e537]:
                  - text: Industry Knowledge
                  - generic [ref=f1e538]: Technical / functional / industry
                - cell "Active" [ref=f1e539]
                - cell "3" [ref=f1e540]
                - cell "0" [ref=f1e541]
                - cell [ref=f1e542]
              - row [ref=f1e543]:
                - cell "Informatica PowerCenter S052 · Global · v1" [ref=f1e544]:
                  - button "Informatica PowerCenter" [ref=f1e545] [cursor=pointer]
                  - generic [ref=f1e546]: S052 · Global · v1
                - cell "Software & Platforms Technical / functional / industry" [ref=f1e547]:
                  - text: Software & Platforms
                  - generic [ref=f1e548]: Technical / functional / industry
                - cell "Active" [ref=f1e549]
                - cell "2" [ref=f1e550]
                - cell "0" [ref=f1e551]
                - cell [ref=f1e552]
              - row [ref=f1e553]:
                - cell "Information Security Fundamentals S044 · Global · v1" [ref=f1e554]:
                  - button "Information Security Fundamentals" [ref=f1e555] [cursor=pointer]
                  - generic [ref=f1e556]: S044 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e557]:
                  - text: Industry Knowledge
                  - generic [ref=f1e558]: Technical / functional / industry
                - cell "Active" [ref=f1e559]
                - cell "10" [ref=f1e560]
                - cell "0" [ref=f1e561]
                - cell [ref=f1e562]
              - row [ref=f1e563]:
                - cell "Java S013 · Global · v1" [ref=f1e564]:
                  - button "Java" [ref=f1e565] [cursor=pointer]
                  - generic [ref=f1e566]: S013 · Global · v1
                - cell "Programming & Query Languages Technical / functional / industry" [ref=f1e567]:
                  - text: Programming & Query Languages
                  - generic [ref=f1e568]: Technical / functional / industry
                - cell "Active" [ref=f1e569]
                - cell "5" [ref=f1e570]
                - cell "0" [ref=f1e571]
                - cell [ref=f1e572]
              - row [ref=f1e573]:
                - cell "JavaScript S014 · Global · v1" [ref=f1e574]:
                  - button "JavaScript" [ref=f1e575] [cursor=pointer]
                  - generic [ref=f1e576]: S014 · Global · v1
                - cell "Programming & Query Languages Technical / functional / industry" [ref=f1e577]:
                  - text: Programming & Query Languages
                  - generic [ref=f1e578]: Technical / functional / industry
                - cell "Active" [ref=f1e579]
                - cell "3" [ref=f1e580]
                - cell "0" [ref=f1e581]
                - cell [ref=f1e582]
              - row [ref=f1e583]:
                - cell "Kubernetes S022 · Global · v1" [ref=f1e584]:
                  - button "Kubernetes" [ref=f1e585] [cursor=pointer]
                  - generic [ref=f1e586]: S022 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e587]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e588]: Technical / functional / industry
                - cell "Active" [ref=f1e589]
                - cell "3" [ref=f1e590]
                - cell "0" [ref=f1e591]
                - cell [ref=f1e592]
              - row [ref=f1e593]:
                - cell "Linux Administration S025 · Global · v1" [ref=f1e594]:
                  - button "Linux Administration" [ref=f1e595] [cursor=pointer]
                  - generic [ref=f1e596]: S025 · Global · v1
                - cell "Tools & Applications Technical / functional / industry" [ref=f1e597]:
                  - text: Tools & Applications
                  - generic [ref=f1e598]: Technical / functional / industry
                - cell "Active" [ref=f1e599]
                - cell "4" [ref=f1e600]
                - cell "0" [ref=f1e601]
                - cell [ref=f1e602]
              - row [ref=f1e603]:
                - cell "Machine Learning S035 · Global · v1" [ref=f1e604]:
                  - button "Machine Learning" [ref=f1e605] [cursor=pointer]
                  - generic [ref=f1e606]: S035 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e607]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e608]: Technical / functional / industry
                - cell "Active" [ref=f1e609]
                - cell "1" [ref=f1e610]
                - cell "0" [ref=f1e611]
                - cell [ref=f1e612]
              - row [ref=f1e613]:
                - cell "Microsoft Excel S003 · Global · v1" [ref=f1e614]:
                  - button "Microsoft Excel" [ref=f1e615] [cursor=pointer]
                  - generic [ref=f1e616]: S003 · Global · v1
                - cell "Tools & Applications Technical / functional / industry" [ref=f1e617]:
                  - text: Tools & Applications
                  - generic [ref=f1e618]: Technical / functional / industry
                - cell "Active" [ref=f1e619]
                - cell "17" [ref=f1e620]
                - cell "0" [ref=f1e621]
                - cell [ref=f1e622]
              - row [ref=f1e623]:
                - cell "Monitoring & Observability S026 · Global · v1" [ref=f1e624]:
                  - button "Monitoring & Observability" [ref=f1e625] [cursor=pointer]
                  - generic [ref=f1e626]: S026 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e627]:
                  - text: Technical Methods
                  - generic [ref=f1e628]: Technical / functional / industry
                - cell "Active" [ref=f1e629]
                - cell "3" [ref=f1e630]
                - cell "0" [ref=f1e631]
                - cell [ref=f1e632]
              - row [ref=f1e633]:
                - cell "Node.js S017 · Global · v1" [ref=f1e634]:
                  - button "Node.js" [ref=f1e635] [cursor=pointer]
                  - generic [ref=f1e636]: S017 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e637]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e638]: Technical / functional / industry
                - cell "Active" [ref=f1e639]
                - cell "3" [ref=f1e640]
                - cell "0" [ref=f1e641]
                - cell [ref=f1e642]
              - row [ref=f1e643]:
                - cell "OpenTelemetry S061 · Global · v1" [ref=f1e644]:
                  - button "OpenTelemetry" [ref=f1e645] [cursor=pointer]
                  - generic [ref=f1e646]: S061 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e647]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e648]: Technical / functional / industry
                - cell "Active" [ref=f1e649]
                - cell "2" [ref=f1e650]
                - cell "0" [ref=f1e651]
                - cell [ref=f1e652]
              - row [ref=f1e653]:
                - cell "Power BI S004 · Global · v1" [ref=f1e654]:
                  - button "Power BI" [ref=f1e655] [cursor=pointer]
                  - generic [ref=f1e656]: S004 · Global · v1
                - cell "Software & Platforms Technical / functional / industry" [ref=f1e657]:
                  - text: Software & Platforms
                  - generic [ref=f1e658]: Technical / functional / industry
                - cell "Active" [ref=f1e659]
                - cell "4" [ref=f1e660]
                - cell "0" [ref=f1e661]
                - cell [ref=f1e662]
              - row [ref=f1e663]:
                - cell "Product Analytics S038 · Global · v1" [ref=f1e664]:
                  - button "Product Analytics" [ref=f1e665] [cursor=pointer]
                  - generic [ref=f1e666]: S038 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e667]:
                  - text: Technical Methods
                  - generic [ref=f1e668]: Technical / functional / industry
                - cell "Active" [ref=f1e669]
                - cell "5" [ref=f1e670]
                - cell "0" [ref=f1e671]
                - cell [ref=f1e672]
              - row [ref=f1e673]:
                - cell "Project Planning S041 · Global · v1" [ref=f1e674]:
                  - button "Project Planning" [ref=f1e675] [cursor=pointer]
                  - generic [ref=f1e676]: S041 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e677]:
                  - text: Technical Methods
                  - generic [ref=f1e678]: Technical / functional / industry
                - cell "Active" [ref=f1e679]
                - cell "5" [ref=f1e680]
                - cell "0" [ref=f1e681]
                - cell [ref=f1e682]
              - row [ref=f1e683]:
                - cell "Puppet Configuration Management S051 · Global · v1" [ref=f1e684]:
                  - button "Puppet Configuration Management" [ref=f1e685] [cursor=pointer]
                  - generic [ref=f1e686]: S051 · Global · v1
                - cell "Tools & Applications Technical / functional / industry" [ref=f1e687]:
                  - text: Tools & Applications
                  - generic [ref=f1e688]: Technical / functional / industry
                - cell "Active" [ref=f1e689]
                - cell "2" [ref=f1e690]
                - cell "0" [ref=f1e691]
                - cell [ref=f1e692]
              - row [ref=f1e693]:
                - cell "Python S002 · Global · v1" [ref=f1e694]:
                  - button "Python" [ref=f1e695] [cursor=pointer]
                  - generic [ref=f1e696]: S002 · Global · v1
                - cell "Programming & Query Languages Technical / functional / industry" [ref=f1e697]:
                  - text: Programming & Query Languages
                  - generic [ref=f1e698]: Technical / functional / industry
                - cell "Active" [ref=f1e699]
                - cell "7" [ref=f1e700]
                - cell "0" [ref=f1e701]
                - cell [ref=f1e702]
              - row [ref=f1e703]:
                - cell "QlikView S047 · Global · v1" [ref=f1e704]:
                  - button "QlikView" [ref=f1e705] [cursor=pointer]
                  - generic [ref=f1e706]: S047 · Global · v1
                - cell "Software & Platforms Technical / functional / industry" [ref=f1e707]:
                  - text: Software & Platforms
                  - generic [ref=f1e708]: Technical / functional / industry
                - cell "Active" [ref=f1e709]
                - cell "2" [ref=f1e710]
                - cell "0" [ref=f1e711]
                - cell [ref=f1e712]
              - row [ref=f1e713]:
                - cell "REST API Design S018 · Global · v1" [ref=f1e714]:
                  - button "REST API Design" [ref=f1e715] [cursor=pointer]
                  - generic [ref=f1e716]: S018 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e717]:
                  - text: Technical Methods
                  - generic [ref=f1e718]: Technical / functional / industry
                - cell "Active" [ref=f1e719]
                - cell "8" [ref=f1e720]
                - cell "0" [ref=f1e721]
                - cell [ref=f1e722]
              - row [ref=f1e723]:
                - cell "React S016 · Global · v1" [ref=f1e724]:
                  - button "React" [ref=f1e725] [cursor=pointer]
                  - generic [ref=f1e726]: S016 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e727]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e728]: Technical / functional / industry
                - cell "Active" [ref=f1e729]
                - cell "3" [ref=f1e730]
                - cell "0" [ref=f1e731]
                - cell [ref=f1e732]
              - row [ref=f1e733]:
                - cell "Regulatory Reporting S012 · Global · v1" [ref=f1e734]:
                  - button "Regulatory Reporting" [ref=f1e735] [cursor=pointer]
                  - generic [ref=f1e736]: S012 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e737]:
                  - text: Industry Knowledge
                  - generic [ref=f1e738]: Technical / functional / industry
                - cell "Active" [ref=f1e739]
                - cell "5" [ref=f1e740]
                - cell "0" [ref=f1e741]
                - cell [ref=f1e742]
              - row [ref=f1e743]:
                - cell "Requirements Analysis S039 · Global · v1" [ref=f1e744]:
                  - button "Requirements Analysis" [ref=f1e745] [cursor=pointer]
                  - generic [ref=f1e746]: S039 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e747]:
                  - text: Technical Methods
                  - generic [ref=f1e748]: Technical / functional / industry
                - cell "Active" [ref=f1e749]
                - cell "10" [ref=f1e750]
                - cell "0" [ref=f1e751]
                - cell [ref=f1e752]
              - row [ref=f1e753]:
                - cell "Retrieval-Augmented Generation Applications S059 · Global · v1" [ref=f1e754]:
                  - button "Retrieval-Augmented Generation Applications" [ref=f1e755] [cursor=pointer]
                  - generic [ref=f1e756]: S059 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e757]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e758]: Technical / functional / industry
                - cell "Active" [ref=f1e759]
                - cell "2" [ref=f1e760]
                - cell "0" [ref=f1e761]
                - cell [ref=f1e762]
              - row [ref=f1e763]:
                - cell "Revenue Cycle Management S033 · Global · v1" [ref=f1e764]:
                  - button "Revenue Cycle Management" [ref=f1e765] [cursor=pointer]
                  - generic [ref=f1e766]: S033 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e767]:
                  - text: Industry Knowledge
                  - generic [ref=f1e768]: Technical / functional / industry
                - cell "Active" [ref=f1e769]
                - cell "2" [ref=f1e770]
                - cell "0" [ref=f1e771]
                - cell [ref=f1e772]
              - row [ref=f1e773]:
                - cell "SAS (Base / Enterprise Guide) S045 · Global · v1" [ref=f1e774]:
                  - button "SAS (Base / Enterprise Guide)" [ref=f1e775] [cursor=pointer]
                  - generic [ref=f1e776]: S045 · Global · v1
                - cell "Programming & Query Languages Technical / functional / industry" [ref=f1e777]:
                  - text: Programming & Query Languages
                  - generic [ref=f1e778]: Technical / functional / industry
                - cell "Active" [ref=f1e779]
                - cell "3" [ref=f1e780]
                - cell "0" [ref=f1e781]
                - cell [ref=f1e782]
              - row [ref=f1e783]:
                - cell "SOAP Web Services S050 · Global · v1" [ref=f1e784]:
                  - button "SOAP Web Services" [ref=f1e785] [cursor=pointer]
                  - generic [ref=f1e786]: S050 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e787]:
                  - text: Technical Methods
                  - generic [ref=f1e788]: Technical / functional / industry
                - cell "Active" [ref=f1e789]
                - cell "3" [ref=f1e790]
                - cell "0" [ref=f1e791]
                - cell [ref=f1e792]
              - row [ref=f1e793]:
                - cell "SQL S001 · Global · v1" [ref=f1e794]:
                  - button "SQL" [ref=f1e795] [cursor=pointer]
                  - generic [ref=f1e796]: S001 · Global · v1
                - cell "Programming & Query Languages Technical / functional / industry" [ref=f1e797]:
                  - text: Programming & Query Languages
                  - generic [ref=f1e798]: Technical / functional / industry
                - cell "Active" [ref=f1e799]
                - cell "14" [ref=f1e800]
                - cell "0" [ref=f1e801]
                - cell [ref=f1e802]
              - row [ref=f1e803]:
                - cell "Statistical Analysis S006 · Global · v1" [ref=f1e804]:
                  - button "Statistical Analysis" [ref=f1e805] [cursor=pointer]
                  - generic [ref=f1e806]: S006 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e807]:
                  - text: Technical Methods
                  - generic [ref=f1e808]: Technical / functional / industry
                - cell "Active" [ref=f1e809]
                - cell "12" [ref=f1e810]
                - cell "0" [ref=f1e811]
                - cell [ref=f1e812]
              - row [ref=f1e813]:
                - cell "Tableau S005 · Global · v1" [ref=f1e814]:
                  - button "Tableau" [ref=f1e815] [cursor=pointer]
                  - generic [ref=f1e816]: S005 · Global · v1
                - cell "Software & Platforms Technical / functional / industry" [ref=f1e817]:
                  - text: Software & Platforms
                  - generic [ref=f1e818]: Technical / functional / industry
                - cell "Active" [ref=f1e819]
                - cell "1" [ref=f1e820]
                - cell "0" [ref=f1e821]
                - cell [ref=f1e822]
              - row [ref=f1e823]:
                - cell "TypeScript S015 · Global · v1" [ref=f1e824]:
                  - button "TypeScript" [ref=f1e825] [cursor=pointer]
                  - generic [ref=f1e826]: S015 · Global · v1
                - cell "Programming & Query Languages Technical / functional / industry" [ref=f1e827]:
                  - text: Programming & Query Languages
                  - generic [ref=f1e828]: Technical / functional / industry
                - cell "Active" [ref=f1e829]
                - cell "3" [ref=f1e830]
                - cell "0" [ref=f1e831]
                - cell [ref=f1e832]
              - row [ref=f1e833]:
                - cell "dbt (data build tool) S058 · Global · v1" [ref=f1e834]:
                  - button "dbt (data build tool)" [ref=f1e835] [cursor=pointer]
                  - generic [ref=f1e836]: S058 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e837]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e838]: Technical / functional / industry
                - cell "Active" [ref=f1e839]
                - cell "3" [ref=f1e840]
                - cell "0" [ref=f1e841]
                - cell [ref=f1e842]
              - row [ref=f1e843]:
                - cell "jQuery S049 · Global · v1" [ref=f1e844]:
                  - button "jQuery" [ref=f1e845] [cursor=pointer]
                  - generic [ref=f1e846]: S049 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e847]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e848]: Technical / functional / industry
                - cell "Active" [ref=f1e849]
                - cell "3" [ref=f1e850]
                - cell "0" [ref=f1e851]
                - cell [ref=f1e852]
  - alert [ref=f1e853]
```

# Test source

```ts
  1   | import { expect, test } from "@playwright/test";
  2   | 
  3   | const enabled = process.env.RSF_SKILL_ID_UAT === "1";
  4   | 
  5   | async function loginAsHr(page: import("@playwright/test").Page) {
  6   |   await page.goto("/login");
  7   |   await page.getByLabel("Email address").fill("hr.finedge@rsf.local");
  8   |   await page.getByLabel("Password", { exact: true }).fill("demo-password-123");
  9   |   await page.getByRole("button", { name: "Sign in", exact: true }).click();
  10  |   await expect(page.getByRole("button", { name: "Sign out", exact: true })).toBeVisible();
  11  | }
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
  44  |     await aliasReview.getByRole("button", { name: "Submit alias request" }).click();
  45  |     await expect(page.getByRole("status")).toContainText("Alias request saved for library review.");
  46  | 
  47  |     await enterDuplicate();
  48  |     await matches.getByRole("button", { name: "Request library update" }).click();
  49  |     await detail.getByLabel("Propose a library update").fill("UAT request to review SQL examples.");
  50  |     await detail.getByRole("button", { name: "Request library update" }).click();
  51  |     await expect(page.getByRole("status")).toContainText("Library update request saved for review.");
  52  |   });
  53  | 
  54  |   test("normalised and alias duplicates offer existing record; a similar name requires review", async ({ page }) => {
  55  |     await loginAsHr(page);
> 56  |     await page.goto("/skills");
      |                                                            ^ Error: locator.fill: Test timeout of 60000ms exceeded.
  57  |     const formOptionsResponse = page.waitForResponse(response => response.url().includes("/api/v1/skills/form-options"));
  58  |     await page.getByRole("button", { name: "Create company skill", exact: true }).click();
  59  |     expect((await formOptionsResponse).status()).toBe(200);
  60  | 
  61  |     const editor = page.getByRole("region", { name: "Skill editor" });
  62  |     await expect(editor.getByText("Loading approved form options…")).toBeHidden();
  63  |     await expect(editor.getByLabel("Category")).toContainText("Programming & Query Languages");
  64  |     await editor.getByRole("textbox", { name: "definition", exact: true }).fill("A separately governed curriculum skill with observable evidence.");
  65  |     await editor.getByRole("textbox", { name: "name", exact: true }).fill("  pY-thon  ");
  66  |     await expect(editor.getByRole("region", { name: "Skill identity matches" })).toContainText("Python");
  67  |     await expect(editor.getByRole("region", { name: "Skill identity matches" })).toContainText("Confirmed existing skill");
  68  |     await expect(editor.getByRole("button", { name: "Use Existing Skill" })).toBeVisible();
  69  |     await expect(editor.getByRole("button", { name: "Save skill" })).toBeDisabled();
  70  | 
  71  |     await editor.getByRole("textbox", { name: "name", exact: true }).fill("Structured Query Language");
  72  |     await expect(editor.getByRole("region", { name: "Skill identity matches" })).toContainText("SQL");
  73  |     await expect(editor.getByRole("region", { name: "Skill identity matches" })).toContainText("S001");
  74  | 
  75  |     await editor.getByRole("textbox", { name: "name", exact: true }).fill("Python Programming");
  76  |     await editor.getByLabel("Distinct Reason Category").selectOption({ label: "Different observable assessment evidence" });
  77  |     await editor.getByLabel("Distinct Reason", { exact: true }).fill("Separate curriculum with an independently approved assessment policy.");
  78  |     await expect(editor.getByRole("region", { name: "Skill identity matches" })).toContainText("Similar skill — review required");
  79  |     await expect(editor.getByRole("button", { name: "Request Distinct Skill" })).toBeEnabled();
  80  |     await editor.getByRole("button", { name: "Request Distinct Skill" }).click();
  81  |     await expect(page.getByRole("status")).toContainText("pending platform review");
  82  |     await expect(page.getByRole("status")).toContainText("No Skill ID has been created");
  83  |     await page.screenshot({ path: test.info().outputPath("duplicate-resolution.png"), fullPage: true });
  84  |   });
  85  | 
  86  |   test("structured controls create a tenant skill without manual IDs and retain relationships", async ({ page }) => {
  87  |     const unique = `Browser structured skill ${Date.now()}`;
  88  |     await loginAsHr(page);
  89  |     await page.goto("/skills");
  90  |     const formOptionsResponse = page.waitForResponse(response => response.url().includes("/api/v1/skills/form-options"));
  91  |     await page.getByRole("button", { name: "Create company skill", exact: true }).click();
  92  |     expect((await formOptionsResponse).status()).toBe(200);
  93  |     const editor = page.getByRole("region", { name: "Skill editor" });
  94  |     await editor.getByRole("textbox", { name: "name", exact: true }).fill(unique);
  95  |     await editor.getByRole("textbox", { name: "definition", exact: true }).fill("A browser-created structured skill with observable evidence.");
  96  |     await editor.getByLabel("Category").selectOption({ label: "Technical" });
  97  |     await editor.getByLabel("Skill Type").selectOption({ label: "Technical" });
  98  |     await editor.getByLabel("Parent Skill").selectOption("S001");
  99  |     await editor.getByLabel("Add Related Skill").selectOption("S002");
  100 |     await editor.getByRole("button", { name: "Add related skill" }).click();
  101 |     for (const level of ["L1", "L2", "L3", "L4", "L5"]) {
  102 |       await editor.getByLabel(`${level} Definition`).fill(`${level} performs the defined task with observable evidence.`);
  103 |     }
  104 |     await editor.getByLabel("Work sample").check();
  105 |     await editor.getByLabel("Add Evidence").fill("Reviewed work sample");
  106 |     await editor.getByRole("button", { name: "Add evidence" }).click();
  107 |     await editor.getByLabel("Add Measurable Outcome").fill("Completes the task with no material defects");
  108 |     await editor.getByRole("button", { name: "Add outcome" }).click();
  109 |     await editor.getByLabel("Source Type").selectOption({ label: "Job Analysis" });
  110 |     await editor.getByLabel("Source Reference").fill("document:browser-structured-skill");
  111 |     await editor.getByLabel("Source Evidence").fill("Approved browser evidence fixture");
  112 |     await editor.getByLabel("Review Date").fill("2027-01-15");
  113 |     await editor.getByRole("button", { name: "Save skill" }).click();
  114 |     await expect(page.getByRole("status")).toContainText("Skill created.");
  115 |     const detail = page.getByRole("region", { name: "Skill details" });
  116 |     await expect(detail).toContainText(unique);
  117 |     await expect(detail).toContainText("Parent skill: S001");
  118 |     await expect(detail).toContainText("Related skills: S002");
  119 |     await page.screenshot({ path: test.info().outputPath("structured-create.png"), fullPage: true });
  120 |   });
  121 | });
  122 | 
```