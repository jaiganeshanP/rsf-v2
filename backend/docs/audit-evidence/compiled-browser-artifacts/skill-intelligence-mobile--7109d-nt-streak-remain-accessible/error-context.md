# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: skill-intelligence.spec.ts >> mobile sidebar and current streak remain accessible
- Location: e2e/skill-intelligence.spec.ts:32:1

# Error details

```
Error: expect(received).toBe(expected) // Object.is equality

Expected: true
Received: false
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
  - alert [ref=e42]
  - generic [ref=e43]:
    - button "Open sidebar" [ref=e44] [cursor=pointer]
    - main [ref=e48]:
      - generic [ref=e49]:
        - generic [ref=e50]:
          - generic [ref=e51]:
            - generic [ref=e52]:
              - link "RoleSkill Framework" [ref=e53] [cursor=pointer]:
                - /url: /
              - generic [ref=e54]: /
              - generic [ref=e55]: Assessment Portal
            - heading "Formal Skill Assessments & Certifications" [level=1] [ref=e56]
            - paragraph [ref=e61]: Take official skill evaluations, complete assigned certifications, and earn verified proficiency badges.
          - link "Daily Learning Tasks" [ref=e63] [cursor=pointer]:
            - /url: /learning/tasks
        - generic [ref=e68]:
          - generic [ref=e69]:
            - text: Assigned Assessments
            - paragraph [ref=e70]: "1"
            - paragraph [ref=e71]: Awaiting your completion
          - generic [ref=e72]:
            - text: Available Catalog
            - paragraph [ref=e73]: "1"
            - paragraph [ref=e74]: Official org assessments
          - generic [ref=e75]:
            - text: Scheduled Sessions
            - paragraph [ref=e76]: "1"
            - paragraph [ref=e77]: Time-windowed exams
          - generic [ref=e78]:
            - text: Verified Rule
            - paragraph [ref=e79]:
              - generic [ref=e83]: Anti-Degradation
            - paragraph [ref=e84]: Verified levels never downgraded
        - generic [ref=e85]:
          - button "Assigned to Me (1)" [ref=e86] [cursor=pointer]
          - button "Assessment Catalog (1)" [ref=e90] [cursor=pointer]
          - button "Scheduled Windows (1)" [ref=e95] [cursor=pointer]
        - generic [ref=e101]:
          - generic [ref=e102]:
            - generic [ref=e103]:
              - generic [ref=e104]:
                - text: EXAM
                - heading "Financial Data Analytics Certification Exam" [level=3] [ref=e105]
              - generic [ref=e106]: Mandatory
            - generic [ref=e107]:
              - generic [ref=e112]:
                - text: "Duration:"
                - strong [ref=e113]: 30 mins
              - generic [ref=e118]:
                - text: "Passing:"
                - strong [ref=e119]: 70%
              - generic [ref=e124]:
                - text: "Attempts:"
                - strong [ref=e125]: 1 / 10
              - generic [ref=e129]:
                - text: "Due:"
                - strong [ref=e130]: 12/18/2026
          - generic [ref=e131]:
            - generic [ref=e132]: 9 attempt(s) remaining
            - button "Start Assessment" [ref=e133] [cursor=pointer]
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
  36 |   await page.getByRole("button", {name: "Open sidebar", exact: true}).click();
  37 |   await expect(page.getByRole("navigation", {name: "Role navigation"})).toBeVisible();
  38 |   await page.getByRole("button", {name: "Close sidebar", exact: true}).click();
  39 |   await expect(page.getByRole("navigation", {name: "Role navigation"})).toBeHidden();
> 40 |   expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
     |                                                                                                ^ Error: expect(received).toBe(expected) // Object.is equality
  41 | });
  42 | 
```