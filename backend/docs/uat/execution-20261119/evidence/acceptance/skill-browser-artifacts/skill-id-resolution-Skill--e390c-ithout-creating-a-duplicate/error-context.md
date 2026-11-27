# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: skill-id-resolution.spec.ts >> Skill ID resolution and duplicate prevention >> TC06: SQL Querying offers all four choices without creating a duplicate
- Location: e2e/skill-id-resolution.spec.ts:16:3

# Error details

```
Test timeout of 60000ms exceeded.
```

```
Error: locator.click: Test timeout of 60000ms exceeded.
Call log:
  - waiting for getByRole('region', { name: 'Skill details' }).getByRole('region', { name: 'Alias confirmation' }).getByRole('button', { name: 'Submit alias request' })

```

# Page snapshot

```yaml
- generic [active] [ref=f1e1]:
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
          - region "Skill details" [ref=f1e160]:
            - button "Close details" [ref=f1e161] [cursor=pointer]
            - heading "SQL" [level=2] [ref=f1e162]
            - paragraph [ref=f1e163]: Active · S001 · Version 1 · Global
            - heading "Definition" [level=3] [ref=f1e164]
            - paragraph [ref=f1e165]: Query and manipulate structured data in relational databases.
            - paragraph [ref=f1e166]: "Aliases: database querying, sql querying, structured query language"
            - region "Alias confirmation" [ref=f1e167]:
              - heading "Add SQL Querying as an alias" [level=3] [ref=f1e168]
              - paragraph [ref=f1e169]: This name already identifies SQL.
              - button "Cancel alias" [ref=f1e170] [cursor=pointer]
            - paragraph [ref=f1e171]: "Parent skill: None · Related skills: None recorded"
            - paragraph [ref=f1e172]: "Assessment criteria: None recorded"
            - paragraph [ref=f1e173]: "Proficiency definitions: None recorded"
            - paragraph [ref=f1e174]: "Source: Master library · Review date: Not set"
            - paragraph [ref=f1e175]: "Roles mapped: 14 · Archived mappings: 0"
            - button "Request company-specific skill" [ref=f1e176] [cursor=pointer]
            - generic [ref=f1e177]:
              - generic [ref=f1e178]:
                - text: Propose a library update
                - textbox "Propose a library update" [ref=f1e179]
              - button "Request library update" [ref=f1e180] [cursor=pointer]
            - heading "History" [level=3] [ref=f1e181]
            - list [ref=f1e182]:
              - listitem [ref=f1e183]:
                - strong [ref=f1e184]: Skill created
                - text: · 2026-11-19 11:18:03.332852+05:30
                - paragraph [ref=f1e185]: Original definition retained
                - paragraph [ref=f1e186]: Query and manipulate structured data in relational databases.
              - listitem [ref=f1e187]:
                - strong [ref=f1e188]: Active
                - text: · 2026-11-19 11:18:03.332852+05:30
                - code [ref=f1e189]: PX-R001-S001
                - paragraph [ref=f1e190]: Mapping created
              - listitem [ref=f1e191]:
                - strong [ref=f1e192]: Active
                - text: · 2026-11-19 11:18:03.332852+05:30
                - code [ref=f1e193]: PX-R002-S001
                - paragraph [ref=f1e194]: Mapping created
              - listitem [ref=f1e195]:
                - strong [ref=f1e196]: Active
                - text: · 2026-11-19 11:18:03.332852+05:30
                - code [ref=f1e197]: PX-R003-S001
                - paragraph [ref=f1e198]: Mapping created
              - listitem [ref=f1e199]:
                - strong [ref=f1e200]: Active
                - text: · 2026-11-19 11:18:03.332852+05:30
                - code [ref=f1e201]: PX-R007-S001
                - paragraph [ref=f1e202]: Mapping created
              - listitem [ref=f1e203]:
                - strong [ref=f1e204]: Active
                - text: · 2026-11-19 11:18:03.332852+05:30
                - code [ref=f1e205]: PX-R008-S001
                - paragraph [ref=f1e206]: Mapping created
              - listitem [ref=f1e207]:
                - strong [ref=f1e208]: Active
                - text: · 2026-11-19 11:18:03.332852+05:30
                - code [ref=f1e209]: PX-R009-S001
                - paragraph [ref=f1e210]: Mapping created
              - listitem [ref=f1e211]:
                - strong [ref=f1e212]: Active
                - text: · 2026-11-19 11:18:03.332852+05:30
                - code [ref=f1e213]: PX-R010-S001
                - paragraph [ref=f1e214]: Mapping created
              - listitem [ref=f1e215]:
                - strong [ref=f1e216]: Active
                - text: · 2026-11-19 11:18:03.332852+05:30
                - code [ref=f1e217]: PX-R011-S001
                - paragraph [ref=f1e218]: Mapping created
          - paragraph [ref=f1e219]: 60 skills found
          - table [ref=f1e221]:
            - rowgroup [ref=f1e222]:
              - row [ref=f1e223]:
                - columnheader "Skill" [ref=f1e224]
                - columnheader "Category / type" [ref=f1e225]
                - columnheader "Status" [ref=f1e226]
                - columnheader "Roles mapped" [ref=f1e227]
                - columnheader "Archived mappings" [ref=f1e228]
                - columnheader "Actions" [ref=f1e229]
            - rowgroup [ref=f1e230]:
              - row [ref=f1e231]:
                - cell "AI Model Risk Management S064 · Global · v1" [ref=f1e232]:
                  - button "AI Model Risk Management" [ref=f1e233] [cursor=pointer]
                  - generic [ref=f1e234]: S064 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e235]:
                  - text: Industry Knowledge
                  - generic [ref=f1e236]: Technical / functional / industry
                - cell "Active" [ref=f1e237]
                - cell "3" [ref=f1e238]
                - cell "0" [ref=f1e239]
                - cell [ref=f1e240]
              - row [ref=f1e241]:
                - cell "AI-Assisted Clinical Documentation Review S065 · Global · v1" [ref=f1e242]:
                  - button "AI-Assisted Clinical Documentation Review" [ref=f1e243] [cursor=pointer]
                  - generic [ref=f1e244]: S065 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e245]:
                  - text: Industry Knowledge
                  - generic [ref=f1e246]: Technical / functional / industry
                - cell "Active" [ref=f1e247]
                - cell "3" [ref=f1e248]
                - cell "0" [ref=f1e249]
                - cell [ref=f1e250]
              - row [ref=f1e251]:
                - cell "AML Transaction Monitoring S011 · Global · v1" [ref=f1e252]:
                  - button "AML Transaction Monitoring" [ref=f1e253] [cursor=pointer]
                  - generic [ref=f1e254]: S011 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e255]:
                  - text: Industry Knowledge
                  - generic [ref=f1e256]: Technical / functional / industry
                - cell "Active" [ref=f1e257]
                - cell "1" [ref=f1e258]
                - cell "0" [ref=f1e259]
                - cell [ref=f1e260]
              - row [ref=f1e261]:
                - cell "API Integration S042 · Global · v1" [ref=f1e262]:
                  - button "API Integration" [ref=f1e263] [cursor=pointer]
                  - generic [ref=f1e264]: S042 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e265]:
                  - text: Technical Methods
                  - generic [ref=f1e266]: Technical / functional / industry
                - cell "Active" [ref=f1e267]
                - cell "3" [ref=f1e268]
                - cell "0" [ref=f1e269]
                - cell [ref=f1e270]
              - row [ref=f1e271]:
                - cell "AWS Cloud Services S023 · Global · v1" [ref=f1e272]:
                  - button "AWS Cloud Services" [ref=f1e273] [cursor=pointer]
                  - generic [ref=f1e274]: S023 · Global · v1
                - cell "Software & Platforms Technical / functional / industry" [ref=f1e275]:
                  - text: Software & Platforms
                  - generic [ref=f1e276]: Technical / functional / industry
                - cell "Active" [ref=f1e277]
                - cell "5" [ref=f1e278]
                - cell "0" [ref=f1e279]
                - cell [ref=f1e280]
              - row [ref=f1e281]:
                - cell "Agile Delivery S040 · Global · v1" [ref=f1e282]:
                  - button "Agile Delivery" [ref=f1e283] [cursor=pointer]
                  - generic [ref=f1e284]: S040 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e285]:
                  - text: Technical Methods
                  - generic [ref=f1e286]: Technical / functional / industry
                - cell "Active" [ref=f1e287]
                - cell "4" [ref=f1e288]
                - cell "0" [ref=f1e289]
                - cell [ref=f1e290]
              - row [ref=f1e291]:
                - cell "Apache Spark S036 · Global · v1" [ref=f1e292]:
                  - button "Apache Spark" [ref=f1e293] [cursor=pointer]
                  - generic [ref=f1e294]: S036 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e295]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e296]: Technical / functional / industry
                - cell "Active" [ref=f1e297]
                - cell "2" [ref=f1e298]
                - cell "0" [ref=f1e299]
                - cell [ref=f1e300]
              - row [ref=f1e301]:
                - cell "Automated Testing S019 · Global · v1" [ref=f1e302]:
                  - button "Automated Testing" [ref=f1e303] [cursor=pointer]
                  - generic [ref=f1e304]: S019 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e305]:
                  - text: Technical Methods
                  - generic [ref=f1e306]: Technical / functional / industry
                - cell "Active" [ref=f1e307]
                - cell "7" [ref=f1e308]
                - cell "0" [ref=f1e309]
                - cell [ref=f1e310]
              - row [ref=f1e311]:
                - cell "CI/CD S024 · Global · v1" [ref=f1e312]:
                  - button "CI/CD" [ref=f1e313] [cursor=pointer]
                  - generic [ref=f1e314]: S024 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e315]:
                  - text: Technical Methods
                  - generic [ref=f1e316]: Technical / functional / industry
                - cell "Active" [ref=f1e317]
                - cell "5" [ref=f1e318]
                - cell "0" [ref=f1e319]
                - cell [ref=f1e320]
              - row [ref=f1e321]:
                - cell "Clinical Data Quality S031 · Global · v1" [ref=f1e322]:
                  - button "Clinical Data Quality" [ref=f1e323] [cursor=pointer]
                  - generic [ref=f1e324]: S031 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e325]:
                  - text: Technical Methods
                  - generic [ref=f1e326]: Technical / functional / industry
                - cell "Active" [ref=f1e327]
                - cell "3" [ref=f1e328]
                - cell "0" [ref=f1e329]
                - cell [ref=f1e330]
              - row [ref=f1e331]:
                - cell "Clinical Data Standards S029 · Global · v1" [ref=f1e332]:
                  - button "Clinical Data Standards" [ref=f1e333] [cursor=pointer]
                  - generic [ref=f1e334]: S029 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e335]:
                  - text: Industry Knowledge
                  - generic [ref=f1e336]: Technical / functional / industry
                - cell "Active" [ref=f1e337]
                - cell "5" [ref=f1e338]
                - cell "0" [ref=f1e339]
                - cell [ref=f1e340]
              - row [ref=f1e341]:
                - cell "Clinical Workflow Analysis S034 · Global · v1" [ref=f1e342]:
                  - button "Clinical Workflow Analysis" [ref=f1e343] [cursor=pointer]
                  - generic [ref=f1e344]: S034 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e345]:
                  - text: Technical Methods
                  - generic [ref=f1e346]: Technical / functional / industry
                - cell "Active" [ref=f1e347]
                - cell "3" [ref=f1e348]
                - cell "0" [ref=f1e349]
                - cell [ref=f1e350]
              - row [ref=f1e351]:
                - cell "Cloud Cost Management (FinOps) S062 · Global · v1" [ref=f1e352]:
                  - button "Cloud Cost Management (FinOps)" [ref=f1e353] [cursor=pointer]
                  - generic [ref=f1e354]: S062 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e355]:
                  - text: Technical Methods
                  - generic [ref=f1e356]: Technical / functional / industry
                - cell "Active" [ref=f1e357]
                - cell "2" [ref=f1e358]
                - cell "0" [ref=f1e359]
                - cell [ref=f1e360]
              - row [ref=f1e361]:
                - cell "Cloud Data Warehousing S037 · Global · v1" [ref=f1e362]:
                  - button "Cloud Data Warehousing" [ref=f1e363] [cursor=pointer]
                  - generic [ref=f1e364]: S037 · Global · v1
                - cell "Software & Platforms Technical / functional / industry" [ref=f1e365]:
                  - text: Software & Platforms
                  - generic [ref=f1e366]: Technical / functional / industry
                - cell "Active" [ref=f1e367]
                - cell "3" [ref=f1e368]
                - cell "0" [ref=f1e369]
                - cell [ref=f1e370]
              - row [ref=f1e371]:
                - cell "Credit Risk Analysis S010 · Global · v1" [ref=f1e372]:
                  - button "Credit Risk Analysis" [ref=f1e373] [cursor=pointer]
                  - generic [ref=f1e374]: S010 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e375]:
                  - text: Industry Knowledge
                  - generic [ref=f1e376]: Technical / functional / industry
                - cell "Active" [ref=f1e377]
                - cell "2" [ref=f1e378]
                - cell "0" [ref=f1e379]
                - cell [ref=f1e380]
              - row [ref=f1e381]:
                - cell "Crystal Reports S048 · Global · v1" [ref=f1e382]:
                  - button "Crystal Reports" [ref=f1e383] [cursor=pointer]
                  - generic [ref=f1e384]: S048 · Global · v1
                - cell "Software & Platforms Technical / functional / industry" [ref=f1e385]:
                  - text: Software & Platforms
                  - generic [ref=f1e386]: Technical / functional / industry
                - cell "Active" [ref=f1e387]
                - cell "2" [ref=f1e388]
                - cell "0" [ref=f1e389]
                - cell [ref=f1e390]
              - row [ref=f1e391]:
                - cell "Data Governance S043 · Global · v1" [ref=f1e392]:
                  - button "Data Governance" [ref=f1e393] [cursor=pointer]
                  - generic [ref=f1e394]: S043 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e395]:
                  - text: Technical Methods
                  - generic [ref=f1e396]: Technical / functional / industry
                - cell "Active" [ref=f1e397]
                - cell "7" [ref=f1e398]
                - cell "0" [ref=f1e399]
                - cell [ref=f1e400]
              - row [ref=f1e401]:
                - cell "Data Lakehouse Table Formats (Iceberg / Delta Lake) S060 · Global · v1" [ref=f1e402]:
                  - button "Data Lakehouse Table Formats (Iceberg / Delta Lake)" [ref=f1e403] [cursor=pointer]
                  - generic [ref=f1e404]: S060 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e405]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e406]: Technical / functional / industry
                - cell "Active" [ref=f1e407]
                - cell "2" [ref=f1e408]
                - cell "0" [ref=f1e409]
                - cell [ref=f1e410]
              - row [ref=f1e411]:
                - cell "Data Modelling S007 · Global · v1" [ref=f1e412]:
                  - button "Data Modelling" [ref=f1e413] [cursor=pointer]
                  - generic [ref=f1e414]: S007 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e415]:
                  - text: Technical Methods
                  - generic [ref=f1e416]: Technical / functional / industry
                - cell "Active" [ref=f1e417]
                - cell "3" [ref=f1e418]
                - cell "0" [ref=f1e419]
                - cell [ref=f1e420]
              - row [ref=f1e421]:
                - cell "Docker S021 · Global · v1" [ref=f1e422]:
                  - button "Docker" [ref=f1e423] [cursor=pointer]
                  - generic [ref=f1e424]: S021 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e425]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e426]: Technical / functional / industry
                - cell "Active" [ref=f1e427]
                - cell "7" [ref=f1e428]
                - cell "0" [ref=f1e429]
                - cell [ref=f1e430]
              - row [ref=f1e431]:
                - cell "ETL Processes S008 · Global · v1" [ref=f1e432]:
                  - button "ETL Processes" [ref=f1e433] [cursor=pointer]
                  - generic [ref=f1e434]: S008 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e435]:
                  - text: Technical Methods
                  - generic [ref=f1e436]: Technical / functional / industry
                - cell "Active" [ref=f1e437]
                - cell "1" [ref=f1e438]
                - cell "0" [ref=f1e439]
                - cell [ref=f1e440]
              - row [ref=f1e441]:
                - cell "Electronic Health Records (EHR) S028 · Global · v1" [ref=f1e442]:
                  - button "Electronic Health Records (EHR)" [ref=f1e443] [cursor=pointer]
                  - generic [ref=f1e444]: S028 · Global · v1
                - cell "Software & Platforms Technical / functional / industry" [ref=f1e445]:
                  - text: Software & Platforms
                  - generic [ref=f1e446]: Technical / functional / industry
                - cell "Active" [ref=f1e447]
                - cell "7" [ref=f1e448]
                - cell "0" [ref=f1e449]
                - cell [ref=f1e450]
              - row [ref=f1e451]:
                - cell "Excel VBA Macros S046 · Global · v1" [ref=f1e452]:
                  - button "Excel VBA Macros" [ref=f1e453] [cursor=pointer]
                  - generic [ref=f1e454]: S046 · Global · v1
                - cell "Programming & Query Languages Technical / functional / industry" [ref=f1e455]:
                  - text: Programming & Query Languages
                  - generic [ref=f1e456]: Technical / functional / industry
                - cell "Active" [ref=f1e457]
                - cell "3" [ref=f1e458]
                - cell "0" [ref=f1e459]
                - cell [ref=f1e460]
              - row [ref=f1e461]:
                - cell "Generative AI for Data Analytics S009 · Global · v1" [ref=f1e462]:
                  - button "Generative AI for Data Analytics" [ref=f1e463] [cursor=pointer]
                  - generic [ref=f1e464]: S009 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e465]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e466]: Technical / functional / industry
                - cell "Active" [ref=f1e467]
                - cell "9" [ref=f1e468]
                - cell "0" [ref=f1e469]
                - cell [ref=f1e470]
              - row [ref=f1e471]:
                - cell "Git S020 · Global · v1" [ref=f1e472]:
                  - button "Git" [ref=f1e473] [cursor=pointer]
                  - generic [ref=f1e474]: S020 · Global · v1
                - cell "Tools & Applications Technical / functional / industry" [ref=f1e475]:
                  - text: Tools & Applications
                  - generic [ref=f1e476]: Technical / functional / industry
                - cell "Active" [ref=f1e477]
                - cell "9" [ref=f1e478]
                - cell "0" [ref=f1e479]
                - cell [ref=f1e480]
              - row [ref=f1e481]:
                - cell "HL7 FHIR S027 · Global · v1" [ref=f1e482]:
                  - button "HL7 FHIR" [ref=f1e483] [cursor=pointer]
                  - generic [ref=f1e484]: S027 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e485]:
                  - text: Industry Knowledge
                  - generic [ref=f1e486]: Technical / functional / industry
                - cell "Active" [ref=f1e487]
                - cell "2" [ref=f1e488]
                - cell "0" [ref=f1e489]
                - cell [ref=f1e490]
              - row [ref=f1e491]:
                - cell "Healthcare Data Privacy S030 · Global · v1" [ref=f1e492]:
                  - button "Healthcare Data Privacy" [ref=f1e493] [cursor=pointer]
                  - generic [ref=f1e494]: S030 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e495]:
                  - text: Industry Knowledge
                  - generic [ref=f1e496]: Technical / functional / industry
                - cell "Active" [ref=f1e497]
                - cell "9" [ref=f1e498]
                - cell "0" [ref=f1e499]
                - cell [ref=f1e500]
              - row [ref=f1e501]:
                - cell "Healthcare Interoperability S032 · Global · v1" [ref=f1e502]:
                  - button "Healthcare Interoperability" [ref=f1e503] [cursor=pointer]
                  - generic [ref=f1e504]: S032 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e505]:
                  - text: Technical Methods
                  - generic [ref=f1e506]: Technical / functional / industry
                - cell "Active" [ref=f1e507]
                - cell "3" [ref=f1e508]
                - cell "0" [ref=f1e509]
                - cell [ref=f1e510]
              - row [ref=f1e511]:
                - cell "ISO 20022 Payment Data S063 · Global · v1" [ref=f1e512]:
                  - button "ISO 20022 Payment Data" [ref=f1e513] [cursor=pointer]
                  - generic [ref=f1e514]: S063 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e515]:
                  - text: Industry Knowledge
                  - generic [ref=f1e516]: Technical / functional / industry
                - cell "Active" [ref=f1e517]
                - cell "3" [ref=f1e518]
                - cell "0" [ref=f1e519]
                - cell [ref=f1e520]
              - row [ref=f1e521]:
                - cell "Informatica PowerCenter S052 · Global · v1" [ref=f1e522]:
                  - button "Informatica PowerCenter" [ref=f1e523] [cursor=pointer]
                  - generic [ref=f1e524]: S052 · Global · v1
                - cell "Software & Platforms Technical / functional / industry" [ref=f1e525]:
                  - text: Software & Platforms
                  - generic [ref=f1e526]: Technical / functional / industry
                - cell "Active" [ref=f1e527]
                - cell "2" [ref=f1e528]
                - cell "0" [ref=f1e529]
                - cell [ref=f1e530]
              - row [ref=f1e531]:
                - cell "Information Security Fundamentals S044 · Global · v1" [ref=f1e532]:
                  - button "Information Security Fundamentals" [ref=f1e533] [cursor=pointer]
                  - generic [ref=f1e534]: S044 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e535]:
                  - text: Industry Knowledge
                  - generic [ref=f1e536]: Technical / functional / industry
                - cell "Active" [ref=f1e537]
                - cell "10" [ref=f1e538]
                - cell "0" [ref=f1e539]
                - cell [ref=f1e540]
              - row [ref=f1e541]:
                - cell "Java S013 · Global · v1" [ref=f1e542]:
                  - button "Java" [ref=f1e543] [cursor=pointer]
                  - generic [ref=f1e544]: S013 · Global · v1
                - cell "Programming & Query Languages Technical / functional / industry" [ref=f1e545]:
                  - text: Programming & Query Languages
                  - generic [ref=f1e546]: Technical / functional / industry
                - cell "Active" [ref=f1e547]
                - cell "5" [ref=f1e548]
                - cell "0" [ref=f1e549]
                - cell [ref=f1e550]
              - row [ref=f1e551]:
                - cell "JavaScript S014 · Global · v1" [ref=f1e552]:
                  - button "JavaScript" [ref=f1e553] [cursor=pointer]
                  - generic [ref=f1e554]: S014 · Global · v1
                - cell "Programming & Query Languages Technical / functional / industry" [ref=f1e555]:
                  - text: Programming & Query Languages
                  - generic [ref=f1e556]: Technical / functional / industry
                - cell "Active" [ref=f1e557]
                - cell "3" [ref=f1e558]
                - cell "0" [ref=f1e559]
                - cell [ref=f1e560]
              - row [ref=f1e561]:
                - cell "Kubernetes S022 · Global · v1" [ref=f1e562]:
                  - button "Kubernetes" [ref=f1e563] [cursor=pointer]
                  - generic [ref=f1e564]: S022 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e565]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e566]: Technical / functional / industry
                - cell "Active" [ref=f1e567]
                - cell "3" [ref=f1e568]
                - cell "0" [ref=f1e569]
                - cell [ref=f1e570]
              - row [ref=f1e571]:
                - cell "Linux Administration S025 · Global · v1" [ref=f1e572]:
                  - button "Linux Administration" [ref=f1e573] [cursor=pointer]
                  - generic [ref=f1e574]: S025 · Global · v1
                - cell "Tools & Applications Technical / functional / industry" [ref=f1e575]:
                  - text: Tools & Applications
                  - generic [ref=f1e576]: Technical / functional / industry
                - cell "Active" [ref=f1e577]
                - cell "4" [ref=f1e578]
                - cell "0" [ref=f1e579]
                - cell [ref=f1e580]
              - row [ref=f1e581]:
                - cell "Machine Learning S035 · Global · v1" [ref=f1e582]:
                  - button "Machine Learning" [ref=f1e583] [cursor=pointer]
                  - generic [ref=f1e584]: S035 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e585]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e586]: Technical / functional / industry
                - cell "Active" [ref=f1e587]
                - cell "1" [ref=f1e588]
                - cell "0" [ref=f1e589]
                - cell [ref=f1e590]
              - row [ref=f1e591]:
                - cell "Microsoft Excel S003 · Global · v1" [ref=f1e592]:
                  - button "Microsoft Excel" [ref=f1e593] [cursor=pointer]
                  - generic [ref=f1e594]: S003 · Global · v1
                - cell "Tools & Applications Technical / functional / industry" [ref=f1e595]:
                  - text: Tools & Applications
                  - generic [ref=f1e596]: Technical / functional / industry
                - cell "Active" [ref=f1e597]
                - cell "17" [ref=f1e598]
                - cell "0" [ref=f1e599]
                - cell [ref=f1e600]
              - row [ref=f1e601]:
                - cell "Monitoring & Observability S026 · Global · v1" [ref=f1e602]:
                  - button "Monitoring & Observability" [ref=f1e603] [cursor=pointer]
                  - generic [ref=f1e604]: S026 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e605]:
                  - text: Technical Methods
                  - generic [ref=f1e606]: Technical / functional / industry
                - cell "Active" [ref=f1e607]
                - cell "3" [ref=f1e608]
                - cell "0" [ref=f1e609]
                - cell [ref=f1e610]
              - row [ref=f1e611]:
                - cell "Node.js S017 · Global · v1" [ref=f1e612]:
                  - button "Node.js" [ref=f1e613] [cursor=pointer]
                  - generic [ref=f1e614]: S017 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e615]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e616]: Technical / functional / industry
                - cell "Active" [ref=f1e617]
                - cell "3" [ref=f1e618]
                - cell "0" [ref=f1e619]
                - cell [ref=f1e620]
              - row [ref=f1e621]:
                - cell "OpenTelemetry S061 · Global · v1" [ref=f1e622]:
                  - button "OpenTelemetry" [ref=f1e623] [cursor=pointer]
                  - generic [ref=f1e624]: S061 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e625]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e626]: Technical / functional / industry
                - cell "Active" [ref=f1e627]
                - cell "2" [ref=f1e628]
                - cell "0" [ref=f1e629]
                - cell [ref=f1e630]
              - row [ref=f1e631]:
                - cell "Power BI S004 · Global · v1" [ref=f1e632]:
                  - button "Power BI" [ref=f1e633] [cursor=pointer]
                  - generic [ref=f1e634]: S004 · Global · v1
                - cell "Software & Platforms Technical / functional / industry" [ref=f1e635]:
                  - text: Software & Platforms
                  - generic [ref=f1e636]: Technical / functional / industry
                - cell "Active" [ref=f1e637]
                - cell "4" [ref=f1e638]
                - cell "0" [ref=f1e639]
                - cell [ref=f1e640]
              - row [ref=f1e641]:
                - cell "Product Analytics S038 · Global · v1" [ref=f1e642]:
                  - button "Product Analytics" [ref=f1e643] [cursor=pointer]
                  - generic [ref=f1e644]: S038 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e645]:
                  - text: Technical Methods
                  - generic [ref=f1e646]: Technical / functional / industry
                - cell "Active" [ref=f1e647]
                - cell "5" [ref=f1e648]
                - cell "0" [ref=f1e649]
                - cell [ref=f1e650]
              - row [ref=f1e651]:
                - cell "Project Planning S041 · Global · v1" [ref=f1e652]:
                  - button "Project Planning" [ref=f1e653] [cursor=pointer]
                  - generic [ref=f1e654]: S041 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e655]:
                  - text: Technical Methods
                  - generic [ref=f1e656]: Technical / functional / industry
                - cell "Active" [ref=f1e657]
                - cell "5" [ref=f1e658]
                - cell "0" [ref=f1e659]
                - cell [ref=f1e660]
              - row [ref=f1e661]:
                - cell "Puppet Configuration Management S051 · Global · v1" [ref=f1e662]:
                  - button "Puppet Configuration Management" [ref=f1e663] [cursor=pointer]
                  - generic [ref=f1e664]: S051 · Global · v1
                - cell "Tools & Applications Technical / functional / industry" [ref=f1e665]:
                  - text: Tools & Applications
                  - generic [ref=f1e666]: Technical / functional / industry
                - cell "Active" [ref=f1e667]
                - cell "2" [ref=f1e668]
                - cell "0" [ref=f1e669]
                - cell [ref=f1e670]
              - row [ref=f1e671]:
                - cell "Python S002 · Global · v1" [ref=f1e672]:
                  - button "Python" [ref=f1e673] [cursor=pointer]
                  - generic [ref=f1e674]: S002 · Global · v1
                - cell "Programming & Query Languages Technical / functional / industry" [ref=f1e675]:
                  - text: Programming & Query Languages
                  - generic [ref=f1e676]: Technical / functional / industry
                - cell "Active" [ref=f1e677]
                - cell "7" [ref=f1e678]
                - cell "0" [ref=f1e679]
                - cell [ref=f1e680]
              - row [ref=f1e681]:
                - cell "QlikView S047 · Global · v1" [ref=f1e682]:
                  - button "QlikView" [ref=f1e683] [cursor=pointer]
                  - generic [ref=f1e684]: S047 · Global · v1
                - cell "Software & Platforms Technical / functional / industry" [ref=f1e685]:
                  - text: Software & Platforms
                  - generic [ref=f1e686]: Technical / functional / industry
                - cell "Active" [ref=f1e687]
                - cell "2" [ref=f1e688]
                - cell "0" [ref=f1e689]
                - cell [ref=f1e690]
              - row [ref=f1e691]:
                - cell "REST API Design S018 · Global · v1" [ref=f1e692]:
                  - button "REST API Design" [ref=f1e693] [cursor=pointer]
                  - generic [ref=f1e694]: S018 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e695]:
                  - text: Technical Methods
                  - generic [ref=f1e696]: Technical / functional / industry
                - cell "Active" [ref=f1e697]
                - cell "8" [ref=f1e698]
                - cell "0" [ref=f1e699]
                - cell [ref=f1e700]
              - row [ref=f1e701]:
                - cell "React S016 · Global · v1" [ref=f1e702]:
                  - button "React" [ref=f1e703] [cursor=pointer]
                  - generic [ref=f1e704]: S016 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e705]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e706]: Technical / functional / industry
                - cell "Active" [ref=f1e707]
                - cell "3" [ref=f1e708]
                - cell "0" [ref=f1e709]
                - cell [ref=f1e710]
              - row [ref=f1e711]:
                - cell "Regulatory Reporting S012 · Global · v1" [ref=f1e712]:
                  - button "Regulatory Reporting" [ref=f1e713] [cursor=pointer]
                  - generic [ref=f1e714]: S012 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e715]:
                  - text: Industry Knowledge
                  - generic [ref=f1e716]: Technical / functional / industry
                - cell "Active" [ref=f1e717]
                - cell "5" [ref=f1e718]
                - cell "0" [ref=f1e719]
                - cell [ref=f1e720]
              - row [ref=f1e721]:
                - cell "Requirements Analysis S039 · Global · v1" [ref=f1e722]:
                  - button "Requirements Analysis" [ref=f1e723] [cursor=pointer]
                  - generic [ref=f1e724]: S039 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e725]:
                  - text: Technical Methods
                  - generic [ref=f1e726]: Technical / functional / industry
                - cell "Active" [ref=f1e727]
                - cell "10" [ref=f1e728]
                - cell "0" [ref=f1e729]
                - cell [ref=f1e730]
              - row [ref=f1e731]:
                - cell "Retrieval-Augmented Generation Applications S059 · Global · v1" [ref=f1e732]:
                  - button "Retrieval-Augmented Generation Applications" [ref=f1e733] [cursor=pointer]
                  - generic [ref=f1e734]: S059 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e735]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e736]: Technical / functional / industry
                - cell "Active" [ref=f1e737]
                - cell "2" [ref=f1e738]
                - cell "0" [ref=f1e739]
                - cell [ref=f1e740]
              - row [ref=f1e741]:
                - cell "Revenue Cycle Management S033 · Global · v1" [ref=f1e742]:
                  - button "Revenue Cycle Management" [ref=f1e743] [cursor=pointer]
                  - generic [ref=f1e744]: S033 · Global · v1
                - cell "Industry Knowledge Technical / functional / industry" [ref=f1e745]:
                  - text: Industry Knowledge
                  - generic [ref=f1e746]: Technical / functional / industry
                - cell "Active" [ref=f1e747]
                - cell "2" [ref=f1e748]
                - cell "0" [ref=f1e749]
                - cell [ref=f1e750]
              - row [ref=f1e751]:
                - cell "SAS (Base / Enterprise Guide) S045 · Global · v1" [ref=f1e752]:
                  - button "SAS (Base / Enterprise Guide)" [ref=f1e753] [cursor=pointer]
                  - generic [ref=f1e754]: S045 · Global · v1
                - cell "Programming & Query Languages Technical / functional / industry" [ref=f1e755]:
                  - text: Programming & Query Languages
                  - generic [ref=f1e756]: Technical / functional / industry
                - cell "Active" [ref=f1e757]
                - cell "3" [ref=f1e758]
                - cell "0" [ref=f1e759]
                - cell [ref=f1e760]
              - row [ref=f1e761]:
                - cell "SOAP Web Services S050 · Global · v1" [ref=f1e762]:
                  - button "SOAP Web Services" [ref=f1e763] [cursor=pointer]
                  - generic [ref=f1e764]: S050 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e765]:
                  - text: Technical Methods
                  - generic [ref=f1e766]: Technical / functional / industry
                - cell "Active" [ref=f1e767]
                - cell "3" [ref=f1e768]
                - cell "0" [ref=f1e769]
                - cell [ref=f1e770]
              - row [ref=f1e771]:
                - cell "SQL S001 · Global · v1" [ref=f1e772]:
                  - button "SQL" [ref=f1e773] [cursor=pointer]
                  - generic [ref=f1e774]: S001 · Global · v1
                - cell "Programming & Query Languages Technical / functional / industry" [ref=f1e775]:
                  - text: Programming & Query Languages
                  - generic [ref=f1e776]: Technical / functional / industry
                - cell "Active" [ref=f1e777]
                - cell "14" [ref=f1e778]
                - cell "0" [ref=f1e779]
                - cell [ref=f1e780]
              - row [ref=f1e781]:
                - cell "Statistical Analysis S006 · Global · v1" [ref=f1e782]:
                  - button "Statistical Analysis" [ref=f1e783] [cursor=pointer]
                  - generic [ref=f1e784]: S006 · Global · v1
                - cell "Technical Methods Technical / functional / industry" [ref=f1e785]:
                  - text: Technical Methods
                  - generic [ref=f1e786]: Technical / functional / industry
                - cell "Active" [ref=f1e787]
                - cell "12" [ref=f1e788]
                - cell "0" [ref=f1e789]
                - cell [ref=f1e790]
              - row [ref=f1e791]:
                - cell "Tableau S005 · Global · v1" [ref=f1e792]:
                  - button "Tableau" [ref=f1e793] [cursor=pointer]
                  - generic [ref=f1e794]: S005 · Global · v1
                - cell "Software & Platforms Technical / functional / industry" [ref=f1e795]:
                  - text: Software & Platforms
                  - generic [ref=f1e796]: Technical / functional / industry
                - cell "Active" [ref=f1e797]
                - cell "1" [ref=f1e798]
                - cell "0" [ref=f1e799]
                - cell [ref=f1e800]
              - row [ref=f1e801]:
                - cell "TypeScript S015 · Global · v1" [ref=f1e802]:
                  - button "TypeScript" [ref=f1e803] [cursor=pointer]
                  - generic [ref=f1e804]: S015 · Global · v1
                - cell "Programming & Query Languages Technical / functional / industry" [ref=f1e805]:
                  - text: Programming & Query Languages
                  - generic [ref=f1e806]: Technical / functional / industry
                - cell "Active" [ref=f1e807]
                - cell "3" [ref=f1e808]
                - cell "0" [ref=f1e809]
                - cell [ref=f1e810]
              - row [ref=f1e811]:
                - cell "dbt (data build tool) S058 · Global · v1" [ref=f1e812]:
                  - button "dbt (data build tool)" [ref=f1e813] [cursor=pointer]
                  - generic [ref=f1e814]: S058 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e815]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e816]: Technical / functional / industry
                - cell "Active" [ref=f1e817]
                - cell "3" [ref=f1e818]
                - cell "0" [ref=f1e819]
                - cell [ref=f1e820]
              - row [ref=f1e821]:
                - cell "jQuery S049 · Global · v1" [ref=f1e822]:
                  - button "jQuery" [ref=f1e823] [cursor=pointer]
                  - generic [ref=f1e824]: S049 · Global · v1
                - cell "Frameworks & Technologies Technical / functional / industry" [ref=f1e825]:
                  - text: Frameworks & Technologies
                  - generic [ref=f1e826]: Technical / functional / industry
                - cell "Active" [ref=f1e827]
                - cell "3" [ref=f1e828]
                - cell "0" [ref=f1e829]
                - cell [ref=f1e830]
  - alert [ref=f1e831]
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
> 44  |     await aliasReview.getByRole("button", { name: "Submit alias request" }).click();
      |                                                                             ^ Error: locator.click: Test timeout of 60000ms exceeded.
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
  56  |     await page.goto("/skills");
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