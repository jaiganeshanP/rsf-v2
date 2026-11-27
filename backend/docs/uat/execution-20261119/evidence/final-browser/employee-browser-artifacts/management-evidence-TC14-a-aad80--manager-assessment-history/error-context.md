# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: management-evidence.spec.ts >> TC14: add an R001 employee and preserve self and manager assessment history
- Location: e2e/management-evidence.spec.ts:12:1

# Error details

```
Error: expect(locator).toBeVisible() failed

Locator: locator('section').filter({ has: getByRole('heading', { name: 'Assessment History (S001)' }) }).getByText('Self-assessed')
Expected: visible
Error: strict mode violation: locator('section').filter({ has: getByRole('heading', { name: 'Assessment History (S001)' }) }).getByText('Self-assessed') resolved to 2 elements:
    1) <p class="mt-1 text-slate-700 dark:text-slate-300 font-medium">…</p> aka getByText('Assessment Provenance: Self-')
    2) <span class="text-slate-600 font-normal">· Self-assessed</span> aka getByText('· Self-assessed')

Call log:
  - Expect "toBeVisible" locator('section').filter({ has: getByRole('heading', { name: 'Assessment History (S001)' }) }).getByText('Self-assessed') with timeout 15000ms
  - waiting for locator('section').filter({ has: getByRole('heading', { name: 'Assessment History (S001)' }) }).getByText('Self-assessed')

```

# Page snapshot

```yaml
- generic [ref=f5e1]:
  - generic [ref=f5e2]:
    - complementary "Application sidebar" [ref=f5e3]:
      - generic [ref=f5e4]:
        - link "Role Skill Framework" [ref=f5e5] [cursor=pointer]:
          - /url: /
        - button "Collapse sidebar" [expanded] [ref=f5e12] [cursor=pointer]
      - button "Search navigation" [ref=f5e17] [cursor=pointer]:
        - generic [ref=f5e21]: Search pages
      - navigation "Role navigation" [ref=f5e22]:
        - generic [ref=f5e23]:
          - paragraph [ref=f5e24]: Workspace
          - generic [ref=f5e25]:
            - link "Role frameworks" [ref=f5e26] [cursor=pointer]:
              - /url: /
            - link "Market data" [ref=f5e32] [cursor=pointer]:
              - /url: /market-data
            - link "Organisation" [ref=f5e36] [cursor=pointer]:
              - /url: /org
            - link "Career mobility" [ref=f5e44] [cursor=pointer]:
              - /url: /mobility
        - generic [ref=f5e49]:
          - paragraph [ref=f5e50]: Learning
          - generic [ref=f5e51]:
            - link "Assessments" [ref=f5e52] [cursor=pointer]:
              - /url: /assessments
            - link "Skill evidence" [ref=f5e57] [cursor=pointer]:
              - /url: /learning/validation
            - link "Learning tasks" [ref=f5e62] [cursor=pointer]:
              - /url: /learning/tasks
            - link "Learning streaks" [ref=f5e67] [cursor=pointer]:
              - /url: /learning/streaks
        - generic [ref=f5e71]:
          - paragraph [ref=f5e72]: Management
          - generic [ref=f5e73]:
            - link "Team validation" [ref=f5e74] [cursor=pointer]:
              - /url: /manager
            - link "Workforce intelligence" [ref=f5e81] [cursor=pointer]:
              - /url: /intelligence
            - link "Organisation setup & reviews" [ref=f5e86] [cursor=pointer]:
              - /url: /org/manage
      - generic [ref=f5e91]:
        - paragraph [ref=f5e92]: FinEdge Manager (Demo)
        - paragraph [ref=f5e93]: manager workspace
    - generic [ref=f5e94]:
      - banner [ref=f5e95]:
        - generic [ref=f5e96]:
          - generic [ref=f5e97]:
            - button "Toggle sidebar" [expanded] [ref=f5e98] [cursor=pointer]
            - generic [ref=f5e103]:
              - paragraph [ref=f5e104]: Organisation
              - paragraph [ref=f5e105]: Your skills. Your next step.
          - generic [ref=f5e106]:
            - button "Start tutorial tour" [ref=f5e107] [cursor=pointer]:
              - generic [ref=f5e111]: Tour
            - button "Switch to dark theme" [ref=f5e112] [cursor=pointer]
            - button "Customize theme" [ref=f5e115] [cursor=pointer]
            - link "0 day learning streak" [ref=f5e122] [cursor=pointer]:
              - /url: /learning/streaks
              - generic [ref=f5e126]: "0"
              - generic [ref=f5e127]: days
            - generic "FinEdge Manager (Demo)" [ref=f5e128]:
              - generic [aria-hidden] [ref=f5e129]: FM
              - button "Sign out" [ref=f5e131] [cursor=pointer]
      - main [ref=f5e135]:
        - generic [ref=f5e136]:
          - link "← Back to Organization Portal" [ref=f5e138] [cursor=pointer]:
            - /url: /org
          - generic [ref=f5e139]:
            - generic [ref=f5e140]:
              - generic [ref=f5e141]:
                - generic [ref=f5e142]:
                  - generic [ref=f5e143]: EBEBC722185DA4D4E989F6C7E
                  - generic [ref=f5e144]: 1 archived skill(s) excluded
                - heading "UAT R001 Employee vs Financial Data Analyst (R001)" [level=1] [ref=f5e145]
                - paragraph [ref=f5e146]: FinEdge Technologies · Data & Analytics
              - generic [ref=f5e147]: "Status: incomplete_assessment"
            - generic [ref=f5e148]:
              - generic [ref=f5e149]:
                - term [ref=f5e150]: Assessment Coverage
                - definition [ref=f5e151]: 8.3%
                - definition [ref=f5e152]: 1 / 12 assessed
              - generic [ref=f5e153]:
                - term [ref=f5e154]: Assessed Match Rate
                - definition [ref=f5e155]: 100%
                - definition [ref=f5e156]: 1 met
              - generic [ref=f5e157]:
                - term [ref=f5e158]: Demonstrated Coverage
                - definition [ref=f5e159]: 8.3%
                - definition [ref=f5e160]: Official meets / all required
              - generic [ref=f5e161]:
                - term [ref=f5e162]: Gaps / Not Assessed
                - definition [ref=f5e163]:
                  - text: 0 gaps ·
                  - generic [ref=f5e164]: 11 unassessed
            - generic [ref=f5e166]:
              - generic [ref=f5e167]:
                - generic [ref=f5e168]:
                  - generic [ref=f5e169]: Career Planning & Promotion Pathway
                  - generic [ref=f5e170]: Growth Horizon
                - paragraph [ref=f5e171]:
                  - text: To advance toward the next seniority milestone, prioritize closing the
                  - strong [ref=f5e172]: 0 active skill gaps
                  - text: and completing evaluations for
                  - strong [ref=f5e173]: 11 unassessed competencies
                  - text: .
              - generic [ref=f5e174]:
                - text: "Promotion Readiness:"
                - paragraph [ref=f5e175]: 8.3%
          - generic [ref=f5e176]:
            - generic [ref=f5e177]:
              - generic [ref=f5e178]:
                - generic [ref=f5e179]:
                  - generic [ref=f5e180]: Official Readiness Indicator
                  - generic [ref=f5e181]: Assessment Incomplete
                - paragraph [ref=f5e182]: Complete official assessments for 12 unassessed skill(s) to verify role readiness.
              - generic [ref=f5e183]:
                - text: "Mandatory Coverage:"
                - paragraph [ref=f5e184]: 0%
            - generic [ref=f5e185]: ⚠️ 12 skill(s) have not yet been evaluated. Missing assessments are not assumed to be zero.
          - table [ref=f5e187]:
            - rowgroup [ref=f5e188]:
              - row [ref=f5e189]:
                - columnheader "Skill" [ref=f5e190]
                - columnheader "Required" [ref=f5e191]
                - columnheader "Demonstrated Level" [ref=f5e192]
                - columnheader "Status & Adaptive Progression" [ref=f5e193]
                - columnheader "Unverified Assessment" [ref=f5e194]
                - columnheader "Competencies & Actions" [ref=f5e195]
            - rowgroup [ref=f5e196]:
              - row [ref=f5e197]:
                - cell [ref=f5e198]:
                  - paragraph [ref=f5e199]: SQL
                  - paragraph [ref=f5e200]: PX-R001-S001 · Mandatory
                - cell "L4 · Advanced" [ref=f5e201]:
                  - generic [ref=f5e203]:
                    - generic [ref=f5e204]: L4
                    - generic [ref=f5e205]: ·
                    - generic [ref=f5e206]: Advanced
                - cell "L4 (Advanced) Validated · 2026-11-19" [ref=f5e207]:
                  - generic [ref=f5e208]:
                    - generic [ref=f5e210]:
                      - generic [ref=f5e211]: L4
                      - generic [ref=f5e212]: (Advanced)
                    - paragraph [ref=f5e213]: Validated · 2026-11-19
                - cell "Requirement Met Compulsory beginner training skipped" [ref=f5e214]:
                  - generic [ref=f5e215]:
                    - generic [ref=f5e216]: Requirement Met
                    - paragraph [ref=f5e221]: Compulsory beginner training skipped
                - cell "Self-assessed L3, pending verification Pending verified assessment" [ref=f5e222]:
                  - generic [ref=f5e223]:
                    - generic [ref=f5e224]: Self-assessed L3, pending verification
                    - paragraph [ref=f5e225]: Pending verified assessment
                - cell [ref=f5e226]:
                  - generic [ref=f5e227]:
                    - button "Competencies" [ref=f5e228] [cursor=pointer]
                    - button "History" [active] [ref=f5e232] [cursor=pointer]
              - row [ref=f5e233]:
                - cell [ref=f5e234]:
                  - paragraph [ref=f5e235]: Python
                  - paragraph [ref=f5e236]: PX-R001-S002 · Mandatory
                - cell "L4 · Advanced" [ref=f5e237]:
                  - generic [ref=f5e239]:
                    - generic [ref=f5e240]: L4
                    - generic [ref=f5e241]: ·
                    - generic [ref=f5e242]: Advanced
                - cell "Not assessed (—) Never assumed L0" [ref=f5e243]:
                  - generic [ref=f5e244]:
                    - generic [ref=f5e245]: Not assessed (—)
                    - paragraph [ref=f5e246]: Never assumed L0
                - cell "Not Assessed Placement assessment recommended" [ref=f5e247]:
                  - generic [ref=f5e248]:
                    - generic [ref=f5e249]: Not Assessed
                    - paragraph [ref=f5e251]: Placement assessment recommended
                - cell "None" [ref=f5e252]
                - cell [ref=f5e253]:
                  - generic [ref=f5e254]:
                    - button "Competencies" [ref=f5e255] [cursor=pointer]
                    - link "Placement" [ref=f5e259] [cursor=pointer]:
                      - /url: /assessments
                    - button "History" [ref=f5e264] [cursor=pointer]
              - row [ref=f5e265]:
                - cell [ref=f5e266]:
                  - paragraph [ref=f5e267]: Microsoft Excel
                  - paragraph [ref=f5e268]: PX-R001-S003 · Mandatory
                - cell "L3 · Competent" [ref=f5e269]:
                  - generic [ref=f5e271]:
                    - generic [ref=f5e272]: L3
                    - generic [ref=f5e273]: ·
                    - generic [ref=f5e274]: Competent
                - cell "Not assessed (—) Never assumed L0" [ref=f5e275]:
                  - generic [ref=f5e276]:
                    - generic [ref=f5e277]: Not assessed (—)
                    - paragraph [ref=f5e278]: Never assumed L0
                - cell "Not Assessed Placement assessment recommended" [ref=f5e279]:
                  - generic [ref=f5e280]:
                    - generic [ref=f5e281]: Not Assessed
                    - paragraph [ref=f5e283]: Placement assessment recommended
                - cell "None" [ref=f5e284]
                - cell [ref=f5e285]:
                  - generic [ref=f5e286]:
                    - button "Competencies" [ref=f5e287] [cursor=pointer]
                    - link "Placement" [ref=f5e291] [cursor=pointer]:
                      - /url: /assessments
                    - button "History" [ref=f5e296] [cursor=pointer]
              - row [ref=f5e297]:
                - cell [ref=f5e298]:
                  - paragraph [ref=f5e299]: Power BI
                  - paragraph [ref=f5e300]: PX-R001-S004 · Mandatory
                - cell "L3 · Competent" [ref=f5e301]:
                  - generic [ref=f5e303]:
                    - generic [ref=f5e304]: L3
                    - generic [ref=f5e305]: ·
                    - generic [ref=f5e306]: Competent
                - cell "Not assessed (—) Never assumed L0" [ref=f5e307]:
                  - generic [ref=f5e308]:
                    - generic [ref=f5e309]: Not assessed (—)
                    - paragraph [ref=f5e310]: Never assumed L0
                - cell "Not Assessed Placement assessment recommended" [ref=f5e311]:
                  - generic [ref=f5e312]:
                    - generic [ref=f5e313]: Not Assessed
                    - paragraph [ref=f5e315]: Placement assessment recommended
                - cell "None" [ref=f5e316]
                - cell [ref=f5e317]:
                  - generic [ref=f5e318]:
                    - button "Competencies" [ref=f5e319] [cursor=pointer]
                    - link "Placement" [ref=f5e323] [cursor=pointer]:
                      - /url: /assessments
                    - button "History" [ref=f5e328] [cursor=pointer]
              - row [ref=f5e329]:
                - cell [ref=f5e330]:
                  - paragraph [ref=f5e331]: Statistical Analysis
                  - paragraph [ref=f5e332]: PX-R001-S006 · Mandatory
                - cell "L3 · Competent" [ref=f5e333]:
                  - generic [ref=f5e335]:
                    - generic [ref=f5e336]: L3
                    - generic [ref=f5e337]: ·
                    - generic [ref=f5e338]: Competent
                - cell "Not assessed (—) Never assumed L0" [ref=f5e339]:
                  - generic [ref=f5e340]:
                    - generic [ref=f5e341]: Not assessed (—)
                    - paragraph [ref=f5e342]: Never assumed L0
                - cell "Not Assessed Placement assessment recommended" [ref=f5e343]:
                  - generic [ref=f5e344]:
                    - generic [ref=f5e345]: Not Assessed
                    - paragraph [ref=f5e347]: Placement assessment recommended
                - cell "None" [ref=f5e348]
                - cell [ref=f5e349]:
                  - generic [ref=f5e350]:
                    - button "Competencies" [ref=f5e351] [cursor=pointer]
                    - link "Placement" [ref=f5e355] [cursor=pointer]:
                      - /url: /assessments
                    - button "History" [ref=f5e360] [cursor=pointer]
              - row [ref=f5e361]:
                - cell [ref=f5e362]:
                  - paragraph [ref=f5e363]: Data Modelling
                  - paragraph [ref=f5e364]: PX-R001-S007 · Optional
                - cell "L3 · Competent" [ref=f5e365]:
                  - generic [ref=f5e367]:
                    - generic [ref=f5e368]: L3
                    - generic [ref=f5e369]: ·
                    - generic [ref=f5e370]: Competent
                - cell "Not assessed (—) Never assumed L0" [ref=f5e371]:
                  - generic [ref=f5e372]:
                    - generic [ref=f5e373]: Not assessed (—)
                    - paragraph [ref=f5e374]: Never assumed L0
                - cell "Not Assessed Placement assessment recommended" [ref=f5e375]:
                  - generic [ref=f5e376]:
                    - generic [ref=f5e377]: Not Assessed
                    - paragraph [ref=f5e379]: Placement assessment recommended
                - cell "None" [ref=f5e380]
                - cell [ref=f5e381]:
                  - generic [ref=f5e382]:
                    - button "Competencies" [ref=f5e383] [cursor=pointer]
                    - link "Placement" [ref=f5e387] [cursor=pointer]:
                      - /url: /assessments
                    - button "History" [ref=f5e392] [cursor=pointer]
              - row [ref=f5e393]:
                - cell [ref=f5e394]:
                  - paragraph [ref=f5e395]: Generative AI for Data Analytics
                  - paragraph [ref=f5e396]: PX-R001-S009 · Optional
                - cell "L2 · Foundational" [ref=f5e397]:
                  - generic [ref=f5e399]:
                    - generic [ref=f5e400]: L2
                    - generic [ref=f5e401]: ·
                    - generic [ref=f5e402]: Foundational
                - cell "Not assessed (—) Never assumed L0" [ref=f5e403]:
                  - generic [ref=f5e404]:
                    - generic [ref=f5e405]: Not assessed (—)
                    - paragraph [ref=f5e406]: Never assumed L0
                - cell "Not Assessed Placement assessment recommended" [ref=f5e407]:
                  - generic [ref=f5e408]:
                    - generic [ref=f5e409]: Not Assessed
                    - paragraph [ref=f5e411]: Placement assessment recommended
                - cell "None" [ref=f5e412]
                - cell [ref=f5e413]:
                  - generic [ref=f5e414]:
                    - button "Competencies" [ref=f5e415] [cursor=pointer]
                    - link "Placement" [ref=f5e419] [cursor=pointer]:
                      - /url: /assessments
                    - button "History" [ref=f5e424] [cursor=pointer]
              - row [ref=f5e425]:
                - cell [ref=f5e426]:
                  - paragraph [ref=f5e427]: Credit Risk Analysis
                  - paragraph [ref=f5e428]: PX-R001-S010 · Optional
                - cell "L2 · Foundational" [ref=f5e429]:
                  - generic [ref=f5e431]:
                    - generic [ref=f5e432]: L2
                    - generic [ref=f5e433]: ·
                    - generic [ref=f5e434]: Foundational
                - cell "Not assessed (—) Never assumed L0" [ref=f5e435]:
                  - generic [ref=f5e436]:
                    - generic [ref=f5e437]: Not assessed (—)
                    - paragraph [ref=f5e438]: Never assumed L0
                - cell "Not Assessed Placement assessment recommended" [ref=f5e439]:
                  - generic [ref=f5e440]:
                    - generic [ref=f5e441]: Not Assessed
                    - paragraph [ref=f5e443]: Placement assessment recommended
                - cell "None" [ref=f5e444]
                - cell [ref=f5e445]:
                  - generic [ref=f5e446]:
                    - button "Competencies" [ref=f5e447] [cursor=pointer]
                    - link "Placement" [ref=f5e451] [cursor=pointer]:
                      - /url: /assessments
                    - button "History" [ref=f5e456] [cursor=pointer]
              - row [ref=f5e457]:
                - cell [ref=f5e458]:
                  - paragraph [ref=f5e459]: Regulatory Reporting
                  - paragraph [ref=f5e460]: PX-R001-S012 · Optional
                - cell "L2 · Foundational" [ref=f5e461]:
                  - generic [ref=f5e463]:
                    - generic [ref=f5e464]: L2
                    - generic [ref=f5e465]: ·
                    - generic [ref=f5e466]: Foundational
                - cell "Not assessed (—) Never assumed L0" [ref=f5e467]:
                  - generic [ref=f5e468]:
                    - generic [ref=f5e469]: Not assessed (—)
                    - paragraph [ref=f5e470]: Never assumed L0
                - cell "Not Assessed Placement assessment recommended" [ref=f5e471]:
                  - generic [ref=f5e472]:
                    - generic [ref=f5e473]: Not Assessed
                    - paragraph [ref=f5e475]: Placement assessment recommended
                - cell "None" [ref=f5e476]
                - cell [ref=f5e477]:
                  - generic [ref=f5e478]:
                    - button "Competencies" [ref=f5e479] [cursor=pointer]
                    - link "Placement" [ref=f5e483] [cursor=pointer]:
                      - /url: /assessments
                    - button "History" [ref=f5e488] [cursor=pointer]
              - row [ref=f5e489]:
                - cell [ref=f5e490]:
                  - paragraph [ref=f5e491]: SAS (Base / Enterprise Guide)
                  - paragraph [ref=f5e492]: PX-R001-S045 · Optional
                - cell "L2 · Foundational" [ref=f5e493]:
                  - generic [ref=f5e495]:
                    - generic [ref=f5e496]: L2
                    - generic [ref=f5e497]: ·
                    - generic [ref=f5e498]: Foundational
                - cell "Not assessed (—) Never assumed L0" [ref=f5e499]:
                  - generic [ref=f5e500]:
                    - generic [ref=f5e501]: Not assessed (—)
                    - paragraph [ref=f5e502]: Never assumed L0
                - cell "Not Assessed Placement assessment recommended" [ref=f5e503]:
                  - generic [ref=f5e504]:
                    - generic [ref=f5e505]: Not Assessed
                    - paragraph [ref=f5e507]: Placement assessment recommended
                - cell "None" [ref=f5e508]
                - cell [ref=f5e509]:
                  - generic [ref=f5e510]:
                    - button "Competencies" [ref=f5e511] [cursor=pointer]
                    - link "Placement" [ref=f5e515] [cursor=pointer]:
                      - /url: /assessments
                    - button "History" [ref=f5e520] [cursor=pointer]
              - row [ref=f5e521]:
                - cell [ref=f5e522]:
                  - paragraph [ref=f5e523]: Excel VBA Macros
                  - paragraph [ref=f5e524]: PX-R001-S046 · Optional
                - cell "L2 · Foundational" [ref=f5e525]:
                  - generic [ref=f5e527]:
                    - generic [ref=f5e528]: L2
                    - generic [ref=f5e529]: ·
                    - generic [ref=f5e530]: Foundational
                - cell "Not assessed (—) Never assumed L0" [ref=f5e531]:
                  - generic [ref=f5e532]:
                    - generic [ref=f5e533]: Not assessed (—)
                    - paragraph [ref=f5e534]: Never assumed L0
                - cell "Not Assessed Placement assessment recommended" [ref=f5e535]:
                  - generic [ref=f5e536]:
                    - generic [ref=f5e537]: Not Assessed
                    - paragraph [ref=f5e539]: Placement assessment recommended
                - cell "None" [ref=f5e540]
                - cell [ref=f5e541]:
                  - generic [ref=f5e542]:
                    - button "Competencies" [ref=f5e543] [cursor=pointer]
                    - link "Placement" [ref=f5e547] [cursor=pointer]:
                      - /url: /assessments
                    - button "History" [ref=f5e552] [cursor=pointer]
              - row [ref=f5e553]:
                - cell [ref=f5e554]:
                  - paragraph [ref=f5e555]: ISO 20022 Payment Data
                  - paragraph [ref=f5e556]: PX-R001-S063 · Optional
                - cell "L2 · Foundational" [ref=f5e557]:
                  - generic [ref=f5e559]:
                    - generic [ref=f5e560]: L2
                    - generic [ref=f5e561]: ·
                    - generic [ref=f5e562]: Foundational
                - cell "Not assessed (—) Never assumed L0" [ref=f5e563]:
                  - generic [ref=f5e564]:
                    - generic [ref=f5e565]: Not assessed (—)
                    - paragraph [ref=f5e566]: Never assumed L0
                - cell "Not Assessed Placement assessment recommended" [ref=f5e567]:
                  - generic [ref=f5e568]:
                    - generic [ref=f5e569]: Not Assessed
                    - paragraph [ref=f5e571]: Placement assessment recommended
                - cell "None" [ref=f5e572]
                - cell [ref=f5e573]:
                  - generic [ref=f5e574]:
                    - button "Competencies" [ref=f5e575] [cursor=pointer]
                    - link "Placement" [ref=f5e579] [cursor=pointer]:
                      - /url: /assessments
                    - button "History" [ref=f5e584] [cursor=pointer]
          - generic [ref=f5e586]:
            - generic [ref=f5e587]:
              - heading "Personalised Learning Roadmap" [level=2] [ref=f5e588]
              - paragraph [ref=f5e589]: Structured multi-stage study plan derived from transparent gap analysis
            - generic [ref=f5e590]:
              - generic [ref=f5e591]: "Daily Commitment:"
              - combobox [ref=f5e592]:
                - option "15 mins / day"
                - option "30 mins / day" [selected]
                - option "45 mins / day"
                - option "60 mins / day"
              - button "Generate Roadmap" [ref=f5e593] [cursor=pointer]
          - generic [ref=f5e594]:
            - generic [ref=f5e595]:
              - heading "Record New Assessment" [level=2] [ref=f5e596]
              - paragraph [ref=f5e597]: Assessment recorded.
              - generic [ref=f5e598]:
                - generic [ref=f5e599]:
                  - generic [ref=f5e600]: Skill
                  - combobox "Skill" [ref=f5e601]:
                    - option "SQL (S001)" [selected]
                    - option "Python (S002)"
                    - option "Microsoft Excel (S003)"
                    - option "Power BI (S004)"
                    - option "Statistical Analysis (S006)"
                    - option "Data Modelling (S007)"
                    - option "Generative AI for Data Analytics (S009)"
                    - option "Credit Risk Analysis (S010)"
                    - option "Regulatory Reporting (S012)"
                    - option "SAS (Base / Enterprise Guide) (S045)"
                    - option "Excel VBA Macros (S046)"
                    - option "ISO 20022 Payment Data (S063)"
                - generic [ref=f5e602]:
                  - generic [ref=f5e603]:
                    - generic [ref=f5e604]: Level (1–5)
                    - combobox "Level (1–5)" [ref=f5e605]:
                      - option "Level 1"
                      - option "Level 2"
                      - option "Level 3"
                      - option "Level 4" [selected]
                      - option "Level 5"
                  - generic [ref=f5e606]:
                    - generic [ref=f5e607]: Provenance (required)
                    - combobox "Provenance (required)" [ref=f5e608]:
                      - option "Validated" [selected]
                      - option "Manager assessed"
                      - option "Self-assessed"
                      - option "Unknown"
                - generic [ref=f5e609]:
                  - generic [ref=f5e610]: Assessor Name (optional)
                  - textbox "Assessor Name (optional)" [ref=f5e611]
                - generic [ref=f5e612]:
                  - generic [ref=f5e613]: Evidence / Note (optional)
                  - textbox "Evidence / Note (optional)" [ref=f5e614]
                - button "Submit Assessment" [ref=f5e615] [cursor=pointer]
            - generic [ref=f5e616]:
              - heading "Assessment History (S001)" [level=2] [ref=f5e617]
              - generic [ref=f5e618]:
                - generic [ref=f5e620]:
                  - generic [ref=f5e621]:
                    - generic [ref=f5e623]:
                      - generic [ref=f5e624]: L4
                      - generic [ref=f5e625]: ·
                      - generic [ref=f5e626]: Advanced
                    - generic [ref=f5e627]: · Validated
                  - generic [ref=f5e628]: 2026-11-19
                - generic [ref=f5e630]:
                  - generic [ref=f5e631]:
                    - generic [ref=f5e633]:
                      - generic [ref=f5e634]: L3
                      - generic [ref=f5e635]: ·
                      - generic [ref=f5e636]: Competent
                    - generic [ref=f5e637]: · Self-assessed
                  - generic [ref=f5e638]: 2026-11-19
  - alert [ref=f5e639]
```

# Test source

```ts
  1   | import {test,expect,type Page} from "@playwright/test";
  2   | import {readFile} from "node:fs/promises";
  3   | async function login(page:Page,email="hr.finedge@rsf.local"){await page.goto("/login");await page.getByLabel("Email address").fill(email);await page.getByLabel("Password",{exact:true}).fill("demo-password-123");await page.getByRole("button",{name:"Sign in",exact:true}).click();await expect(page.getByRole("button",{name:"Sign out"})).toBeVisible();}
  4   | async function headers(page:Page){return {Authorization:`Bearer ${await page.evaluate(()=>localStorage.getItem("rsf_access_token"))}`};}
  5   | 
  6   | test("TC12 extended: read approved SQL L4 descriptor in the actual mapping tooltip",async({page})=>{await login(page);await page.goto("/org/roles/R001");const row=page.getByText("PX-R001-S001",{exact:true}).locator("..").locator("..").locator("..");const badge=row.locator('[class*="group/prof"]').first();await badge.hover();await expect(badge).toContainText("Advanced");await expect(badge.getByText(/complex|optim|guid/i).first()).toBeVisible();await page.screenshot({path:"../docs/audit-evidence/tc12-sql-descriptor.png",fullPage:true});});
  7   | 
  8   | test("TC15 extended: retired competency remains in employee history",async({page})=>{await login(page,"mgr.finedge@rsf.local");const r=await page.request.post("/api/v1/org/assessments",{headers:await headers(page),data:{employee_id:"E001",skill_id:"S057",assessed_level:3,provenance:"Validated",evidence:"Historical LIBOR evidence retained for archive UAT"}});expect(r.status()).toBe(201);const history=await page.request.get("/api/v1/org/employees/E001/assessments",{headers:await headers(page)});expect((await history.json()).items.some((x:{skill_id:string;retired_for_current_role:boolean})=>x.skill_id==="S057"&&x.retired_for_current_role)).toBeTruthy();await page.goto("/org/preview/E001");await expect(page.getByText("Retired for current role").first()).toBeVisible();});
  9   | 
  10  | test("TC17 extended: browser Pixel/legacy search and active-only CSV download",async({page})=>{await login(page);await page.goto("/org");const search=page.getByLabel("Search Role (Title, ID, Family)");for(const id of ["PX-R001-S001","RS0001"]){await search.fill(id);await expect(page.getByRole("link",{name:/Financial Data Analyst/}).first()).toBeVisible();await expect(page.getByRole("link",{name:/Backend Developer/})).toHaveCount(0);}const r=await page.request.post("/api/v1/frameworks/generate",{headers:await headers(page),data:{job_role:"Financial Data Analyst",canonical_role_id:"OFFICIAL-R001"}});expect(r.ok()).toBeTruthy();const body=await r.json();await page.goto(`/frameworks/${body.framework_pixel_id}`);const download=page.waitForEvent("download");await page.getByRole("button",{name:"Export CSV",exact:true}).click();const file=await download;const text=await readFile((await file.path())!,"utf8");expect(text.split(/\r?\n/)[0].split(",")[0]).toBe("Pixel ID");expect(new Set(text.match(/PX-R001-S\d+/g)).size).toBe(12);expect(text).not.toContain("PX-R001-S057");await test.info().attach("active-framework.csv",{body:text,contentType:"text/csv"});});
  11  | 
  12  | test("TC14: add an R001 employee and preserve self and manager assessment history", async ({ page }, info) => {
  13  |   test.skip(process.env.RSF_EMPLOYEE_UAT !== "1", "Requires the disposable FinEdge organisation-admin fixture.");
  14  |   const email = `employee-uat-${Date.now()}@fixture.invalid`;
  15  |   const password = "UatFixturePassword123!";
  16  |   await login(page, "org-admin.uat@fixture.invalid");
  17  |   await page.goto("/org/manage");
  18  |   const account = page.locator("section").filter({ has: page.getByRole("heading", { name: "Create organisation account" }) });
  19  |   await account.getByLabel("Full name").fill("UAT R001 Employee");
  20  |   await account.getByLabel("Email", { exact: true }).fill(email);
  21  |   await account.getByLabel("Initial password").fill(password);
  22  |   await account.getByLabel("Account role").selectOption("employee");
  23  |   await account.getByLabel("Create a new employee profile").check();
  24  |   await account.getByRole("combobox", { name: "Job role", exact: true }).selectOption("R001");
  25  |   await expect(account.getByRole("option", { name: /\(R013\)/ })).toHaveCount(0);
  26  |   await account.getByLabel("Manager employee ID (optional)").fill("M001");
  27  |   const created = page.waitForResponse((response) => response.url().endsWith("/api/v1/org/members") && response.request().method() === "POST");
  28  |   await account.getByRole("button", { name: "Create account" }).click();
  29  |   const response = await created;
  30  |   expect(response.ok()).toBeTruthy();
  31  |   const { employee_id: employeeId } = await response.json();
  32  |   expect(employeeId).toMatch(/^E[A-F0-9]{24}$/);
  33  |   await expect(page.getByRole("status")).toContainText(employeeId);
  34  |   await page.screenshot({ path: info.outputPath("tc14-created-employee.png"), fullPage: true });
  35  | 
  36  |   await page.getByRole("button", { name: "Sign out" }).click();
  37  |   await page.goto("/login");
  38  |   await page.getByLabel("Email address").fill(email);
  39  |   await page.getByLabel("Password", { exact: true }).fill(password);
  40  |   await page.getByRole("button", { name: "Sign in", exact: true }).click();
  41  |   await expect(page.getByRole("button", { name: "Sign out" })).toBeVisible();
  42  |   await page.goto(`/org/gaps/${employeeId}/R001`);
  43  |   await page.getByLabel("Skill", { exact: true }).selectOption("S001");
  44  |   await page.getByLabel("Level (1–5)").selectOption("3");
  45  |   await expect(page.getByLabel("Provenance (required)")).toHaveValue("Self-assessed");
  46  |   await page.getByRole("button", { name: "Submit Assessment" }).click();
  47  |   await expect(page.getByText("Assessment recorded.")).toBeVisible();
  48  | 
  49  |   await page.getByRole("button", { name: "Sign out" }).click();
  50  |   await login(page, "mgr.finedge@rsf.local");
  51  |   await page.goto(`/org/gaps/${employeeId}/R001`);
  52  |   await page.getByLabel("Skill", { exact: true }).selectOption("S001");
  53  |   await page.getByLabel("Level (1–5)").selectOption("4");
  54  |   await page.getByLabel("Provenance (required)").selectOption("Validated");
  55  |   await page.getByRole("button", { name: "Submit Assessment" }).click();
  56  |   await expect(page.getByText("Assessment recorded.")).toBeVisible();
  57  | 
  58  |   const history = await page.request.get(`/api/v1/org/employees/${employeeId}/skills/S001/assessments`, {
  59  |     headers: await headers(page),
  60  |   });
  61  |   expect(history.ok()).toBeTruthy();
  62  |   const { items } = await history.json();
  63  |   expect(items).toHaveLength(2);
  64  |   const self = items.find((item: { provenance: string }) => item.provenance === "Self-assessed");
  65  |   const validated = items.find((item: { provenance: string }) => item.provenance === "Validated");
  66  |   expect(self).toMatchObject({ assessed_level: 3, assessor_id: expect.any(String), recorded_at: expect.any(String) });
  67  |   expect(validated).toMatchObject({ assessed_level: 4, assessor_id: expect.any(String), recorded_at: expect.any(String) });
  68  |   expect(self.assessor_id).not.toEqual(validated.assessor_id);
  69  |   await info.attach("tc14-assessment-history", { body: JSON.stringify(items, null, 2), contentType: "application/json" });
  70  |   const sql = page.getByRole("row").filter({ hasText: "PX-R001-S001" });
  71  |   await sql.getByRole("button", { name: "History", exact: true }).click();
  72  |   const historyPanel = page.locator("section").filter({ has: page.getByRole("heading", { name: "Assessment History (S001)" }) });
> 73  |   await expect(historyPanel.getByText("Self-assessed", { exact: false })).toBeVisible();
      |                                                                           ^ Error: expect(locator).toBeVisible() failed
  74  |   await expect(historyPanel.getByText("Validated", { exact: false })).toBeVisible();
  75  |   await page.screenshot({ path: info.outputPath("tc14-separate-history.png"), fullPage: true });
  76  | });
  77  | 
  78  | test("TC11: draft withdrawal leaves the published framework unchanged", async ({ page }, info) => {
  79  |   await login(page, "hr.medicore@rsf.local");
  80  |   const existing = await page.request.get("/api/v1/org/mapping-drafts", { headers: await headers(page) });
  81  |   expect(existing.ok()).toBeTruthy();
  82  |   const priorDraft = (await existing.json()).find((item: { pixel_id: string; status: string; reason: string }) =>
  83  |     item.pixel_id === "PX-R020-S001" && item.status === "Draft" && item.reason === "UAT candidate SQL mapping"
  84  |   );
  85  |   if (priorDraft) {
  86  |     const cancelled = await page.request.post(`/api/v1/org/mapping-drafts/${priorDraft.id}/withdraw`, {
  87  |       headers: await headers(page),
  88  |     });
  89  |     expect(cancelled.ok()).toBeTruthy();
  90  |   }
  91  |   await page.goto("/org/manage");
  92  |   const drafts = page.getByRole("region", { name: "Mapping drafts" });
  93  |   await drafts.getByLabel("Draft role ID").fill("R020");
  94  |   await drafts.getByLabel("Draft skill ID").fill("S001");
  95  |   await drafts.getByLabel("Draft reason").fill("UAT candidate SQL mapping");
  96  |   await drafts.getByRole("button", { name: "Save mapping draft" }).click();
  97  |   const draft = drafts.locator("article").filter({ hasText: "PX-R020-S001 · Draft" });
  98  |   await expect(draft).toBeVisible();
  99  |   await page.getByLabel("Lifecycle Pixel ID").fill("PX-R020-S001");
  100 |   await page.getByLabel("Lifecycle reason", { exact: true }).fill("Verify Draft archive is rejected");
  101 |   await page.getByRole("button", { name: "Apply lifecycle change" }).click();
  102 |   await expect(page.getByRole("alert").filter({ hasText: "Draft mappings can only be withdrawn" })).toBeVisible();
  103 |   await page.screenshot({ path: info.outputPath("tc11-draft-archive-denied.png"), fullPage: true });
  104 | 
  105 |   const foreign = await page.context().browser()!.newPage();
  106 |   try {
  107 |     await login(foreign, "hr.finedge@rsf.local");
  108 |     const response = await foreign.request.get("/api/v1/org/mapping-drafts", { headers: await headers(foreign) });
  109 |     expect(response.ok()).toBeTruthy();
  110 |     expect(await response.json()).toEqual([]);
  111 |   } finally {
  112 |     await foreign.close();
  113 |   }
  114 |   await draft.getByRole("button", { name: "Withdraw draft" }).click();
  115 |   await expect(drafts.getByRole("heading", { name: "PX-R020-S001 · Withdrawn" }).first()).toBeVisible();
  116 |   await expect(drafts.getByRole("button", { name: "Withdraw draft" })).toHaveCount(0);
  117 |   const published = await page.request.get("/api/v1/org/role-skill-mappings/PX-R020-S001", { headers: await headers(page) });
  118 |   expect(published.status()).toBe(404);
  119 |   await page.screenshot({ path: info.outputPath("tc11-withdrawn-history.png"), fullPage: true });
  120 | });
  121 | 
```