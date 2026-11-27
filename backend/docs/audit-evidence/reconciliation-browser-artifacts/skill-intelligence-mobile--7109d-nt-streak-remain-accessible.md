# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: skill-intelligence.spec.ts >> mobile sidebar and current streak remain accessible
- Location: e2e/skill-intelligence.spec.ts:32:1

# Error details

```
Test timeout of 60000ms exceeded.
```

```
Error: locator.click: Test timeout of 60000ms exceeded.
Call log:
  - waiting for getByRole('button', { name: 'Open sidebar', exact: true })
    - locator resolved to <button type="button" aria-expanded="false" aria-label="Open sidebar" aria-controls="application-sidebar" class="fixed bottom-4 left-4 z-40 rounded-lg bg-slate-900 p-3 text-white md:hidden">…</button>
  - attempting click action
    2 × waiting for element to be visible, enabled and stable
      - element is visible, enabled and stable
      - scrolling into view if needed
      - done scrolling
      - <nextjs-portal></nextjs-portal> from <script data-nextjs-dev-overlay="true">…</script> subtree intercepts pointer events
    - retrying click action
    - waiting 20ms
    2 × waiting for element to be visible, enabled and stable
      - element is visible, enabled and stable
      - scrolling into view if needed
      - done scrolling
      - <nextjs-portal></nextjs-portal> from <script data-nextjs-dev-overlay="true">…</script> subtree intercepts pointer events
    - retrying click action
      - waiting 100ms
    101 × waiting for element to be visible, enabled and stable
        - element is visible, enabled and stable
        - scrolling into view if needed
        - done scrolling
        - <nextjs-portal></nextjs-portal> from <script data-nextjs-dev-overlay="true">…</script> subtree intercepts pointer events
      - retrying click action
        - waiting 500ms
    - waiting for element to be visible, enabled and stable

```

# Page snapshot

```yaml
- generic [active] [ref=e1]:
  - banner [ref=e2]:
    - generic [ref=e3]:
      - link "Role Skill Framework" [ref=e4] [cursor=pointer]:
        - /url: /
        - generic [ref=e11]: ROLESKILL FRAMEWORK
      - generic [ref=e13]:
        - button "Start tutorial tour" [ref=e14] [cursor=pointer]
        - button "Switch to dark theme" [ref=e18] [cursor=pointer]
        - button "Customize theme" [ref=e21] [cursor=pointer]
        - link "0 day learning streak" [ref=e28] [cursor=pointer]:
          - /url: /learning/streaks
          - generic [ref=e32]: "0"
        - generic "Rahul Sharma (Demo)" [ref=e33]:
          - generic [aria-hidden] [ref=e34]: RS
          - button "Sign out" [ref=e36] [cursor=pointer]
        - button "Open navigation menu" [ref=e40] [cursor=pointer]
  - button "Open Next.js Dev Tools" [ref=e47] [cursor=pointer]
  - alert [ref=e51]
  - generic [ref=e52]:
    - button "Open sidebar" [ref=e53] [cursor=pointer]
    - main [ref=e57]:
      - generic [ref=e58]:
        - generic [ref=e59]:
          - generic [ref=e60]:
            - generic [ref=e61]:
              - link "RoleSkill Framework" [ref=e62] [cursor=pointer]:
                - /url: /
              - generic [ref=e63]: /
              - generic [ref=e64]: Assessment Portal
            - heading "Formal Skill Assessments & Certifications" [level=1] [ref=e65]
            - paragraph [ref=e70]: Take official skill evaluations, complete assigned certifications, and earn verified proficiency badges.
          - link "Daily Learning Tasks" [ref=e72] [cursor=pointer]:
            - /url: /learning/tasks
        - generic [ref=e77]:
          - generic [ref=e78]:
            - text: Assigned Assessments
            - paragraph [ref=e79]: "1"
            - paragraph [ref=e80]: Awaiting your completion
          - generic [ref=e81]:
            - text: Available Catalog
            - paragraph [ref=e82]: "1"
            - paragraph [ref=e83]: Official org assessments
          - generic [ref=e84]:
            - text: Scheduled Sessions
            - paragraph [ref=e85]: "1"
            - paragraph [ref=e86]: Time-windowed exams
          - generic [ref=e87]:
            - text: Verified Rule
            - paragraph [ref=e88]:
              - generic [ref=e92]: Anti-Degradation
            - paragraph [ref=e93]: Verified levels never downgraded
        - generic [ref=e94]:
          - button "Assigned to Me (1)" [ref=e95] [cursor=pointer]
          - button "Assessment Catalog (1)" [ref=e99] [cursor=pointer]
          - button "Scheduled Windows (1)" [ref=e104] [cursor=pointer]
        - generic [ref=e110]:
          - generic [ref=e111]:
            - generic [ref=e112]:
              - generic [ref=e113]:
                - text: EXAM
                - heading "Financial Data Analytics Certification Exam" [level=3] [ref=e114]
              - generic [ref=e115]: Mandatory
            - generic [ref=e116]:
              - generic [ref=e121]:
                - text: "Duration:"
                - strong [ref=e122]: 30 mins
              - generic [ref=e127]:
                - text: "Passing:"
                - strong [ref=e128]: 70%
              - generic [ref=e133]:
                - text: "Attempts:"
                - strong [ref=e134]: 0 / 10
              - generic [ref=e138]:
                - text: "Due:"
                - strong [ref=e139]: 12/18/2026
          - generic [ref=e140]:
            - generic [ref=e141]: 10 attempt(s) remaining
            - button "Start Assessment" [ref=e142] [cursor=pointer]
```

# Test source

```ts
  1  | import { expect, test } from "@playwright/test";
  2  | import path from "node:path";
  3  | 
  4  | async function login(page: import("@playwright/test").Page) {
  5  |   await page.goto("/login");
  6  |   await page.getByLabel("Email address").fill("emp.finedge@rsf.local");
  7  |   await page.getByLabel("Password").fill("demo-password-123");
  8  |   await page.getByRole("button", {name: "Sign in"}).click();
  9  |   await expect(page).toHaveURL(/\/assessments/);
  10 | }
  11 | 
  12 | test("CV upload requires consent and exposes claims for review", async ({page}) => {
  13 |   await login(page);
  14 |   await page.goto("/learning/validation");
  15 |   const file = page.locator('input[type="file"]');
  16 |   await expect(file).toBeDisabled();
  17 |   await page.getByLabel(/I consent to local CV processing/).check();
  18 |   await expect(file).toBeEnabled();
  19 |   const response = page.waitForResponse(response => response.url().includes("/validation/cv/preview"));
  20 |   await file.setInputFiles(path.join(__dirname, "fixtures/skill-claims.docx"));
  21 |   const preview = await response;
  22 |   expect(preview.status()).toBe(200);
  23 |   expect((await preview.json()).verified).toBe(false);
  24 |   await expect(page.getByText(/Review extracted skills and confirm each claimed level/)).toBeVisible();
  25 |   await expect(page.getByRole("button", {name: /Submit & Extract Skills/})).toBeVisible();
  26 |   const navigation = page.getByRole("navigation", {name: "Role navigation"});
  27 |   await expect(navigation.getByRole("link", {name: "Governance"})).toHaveCount(0);
  28 |   await page.getByRole("button", {name: "Collapse sidebar"}).click();
  29 |   await expect(page.getByRole("button", {name: "Expand sidebar"})).toBeVisible();
  30 | });
  31 | 
  32 | test("mobile sidebar and current streak remain accessible", async ({page}) => {
  33 |   await page.setViewportSize({width: 390, height: 844});
  34 |   await login(page);
  35 |   await expect(page.locator("#tour-header-streak")).toBeVisible();
> 36 |   await page.getByRole("button", {name: "Open sidebar", exact: true}).click();
     |                                                                       ^ Error: locator.click: Test timeout of 60000ms exceeded.
  37 |   await expect(page.getByRole("navigation", {name: "Role navigation"})).toBeVisible();
  38 |   await page.getByRole("button", {name: "Close sidebar", exact: true}).click();
  39 |   await expect(page.getByRole("navigation", {name: "Role navigation"})).toBeHidden();
  40 |   expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
  41 | });
  42 | 
```