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
      - generic [ref=e11]:
        - button "Start tutorial tour" [ref=e12] [cursor=pointer]
        - button "Switch to dark theme" [ref=e16] [cursor=pointer]
        - button "Customize theme" [ref=e19] [cursor=pointer]
        - link "1 day learning streak" [ref=e26] [cursor=pointer]:
          - /url: /learning/streaks
          - generic [ref=e33]: "1"
        - generic "Rahul Sharma (Demo)" [ref=e34]:
          - generic [aria-hidden] [ref=e35]: RS
          - button "Sign out" [ref=e37] [cursor=pointer]
        - button "Open navigation menu" [ref=e41] [cursor=pointer]
  - alert [ref=e43]
  - generic [ref=e44]:
    - button "Open sidebar" [ref=e45] [cursor=pointer]
    - main [ref=e49]:
      - generic [ref=e50]:
        - generic [ref=e51]:
          - generic [ref=e52]:
            - generic [ref=e53]:
              - link "RoleSkill Framework" [ref=e54] [cursor=pointer]:
                - /url: /
              - generic [ref=e55]: /
              - generic [ref=e56]: Assessment Portal
            - heading "Formal Skill Assessments & Certifications" [level=1] [ref=e57]
            - paragraph [ref=e62]: Take official skill evaluations, complete assigned certifications, and earn verified proficiency badges.
          - link "Daily Learning Tasks" [ref=e64] [cursor=pointer]:
            - /url: /learning/tasks
        - generic [ref=e69]:
          - generic [ref=e70]:
            - text: Assigned Assessments
            - paragraph [ref=e71]: "1"
            - paragraph [ref=e72]: Awaiting your completion
          - generic [ref=e73]:
            - text: Available Catalog
            - paragraph [ref=e74]: "1"
            - paragraph [ref=e75]: Official org assessments
          - generic [ref=e76]:
            - text: Scheduled Sessions
            - paragraph [ref=e77]: "1"
            - paragraph [ref=e78]: Time-windowed exams
          - generic [ref=e79]:
            - text: Verified Rule
            - paragraph [ref=e80]:
              - generic [ref=e84]: Anti-Degradation
            - paragraph [ref=e85]: Verified levels never downgraded
        - generic [ref=e86]:
          - button "Assigned to Me (1)" [ref=e87] [cursor=pointer]
          - button "Assessment Catalog (1)" [ref=e91] [cursor=pointer]
          - button "Scheduled Windows (1)" [ref=e96] [cursor=pointer]
        - generic [ref=e102]:
          - generic [ref=e103]:
            - generic [ref=e104]:
              - generic [ref=e105]:
                - text: EXAM
                - heading "Financial Data Analytics Certification Exam" [level=3] [ref=e106]
              - generic [ref=e107]: Mandatory
            - generic [ref=e108]:
              - generic [ref=e113]:
                - text: "Duration:"
                - strong [ref=e114]: 30 mins
              - generic [ref=e119]:
                - text: "Passing:"
                - strong [ref=e120]: 70%
              - generic [ref=e125]:
                - text: "Attempts:"
                - strong [ref=e126]: 1 / 10
              - generic [ref=e130]:
                - text: "Due:"
                - strong [ref=e131]: 12/18/2026
            - generic [ref=e132]:
              - text: "Highest Score Achieved:"
              - strong [ref=e133]: 0%
          - generic [ref=e134]:
            - generic [ref=e135]: 9 attempt(s) remaining
            - button "Start Assessment" [ref=e136] [cursor=pointer]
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