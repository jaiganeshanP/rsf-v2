import { expect, test } from "@playwright/test";

const enabled = process.env.RSF_SKILL_ID_UAT === "1";

async function loginAsHr(page: import("@playwright/test").Page) {
  await page.goto("/login");
  await page.getByLabel("Email address").fill("hr.finedge@rsf.local");
  await page.getByLabel("Password", { exact: true }).fill("demo-password-123");
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await expect(page.getByRole("button", { name: "Sign out", exact: true })).toBeVisible();
}

test.describe("Skill ID resolution and duplicate prevention", () => {
  test.skip(!enabled, "Requires a migrated isolated PostgreSQL browser environment.");

  test("TC06: SQL Querying offers all four choices without creating a duplicate", async ({ page }, info) => {
    await loginAsHr(page);
    await page.goto("/skills");
    const editor = page.getByRole("region", { name: "Skill editor" });
    const matches = editor.getByRole("region", { name: "Skill identity matches" });
    const name = editor.getByRole("textbox", { name: "name", exact: true });
    async function enterDuplicate() {
      await page.getByRole("button", { name: "Create company skill", exact: true }).click();
      await name.fill("SQL Querying");
      await expect(matches).toContainText("S001");
    }
    await enterDuplicate();
    for (const choice of ["Use Existing Skill", "Add as alias", "Create a genuinely different skill", "Request library update"]) {
      await expect(matches.getByRole("button", { name: choice, exact: true })).toBeVisible();
    }
    await expect(editor.getByRole("button", { name: "Save skill" })).toBeDisabled();
    await page.screenshot({ path: info.outputPath("tc06-duplicate-choices.png"), fullPage: true });

    await matches.getByRole("button", { name: "Create a genuinely different skill" }).click();
    await expect(name).toHaveValue("");
    await name.fill("SQL Querying");
    await matches.getByRole("button", { name: "Use Existing Skill" }).click();
    const detail = page.getByRole("region", { name: "Skill details" });
    await expect(detail).toContainText("S001");

    await enterDuplicate();
    await matches.getByRole("button", { name: "Add as alias" }).click();
    const aliasReview = detail.getByRole("region", { name: "Alias confirmation" });
    await expect(aliasReview.getByText("This name already identifies SQL.")).toBeVisible();

    await enterDuplicate();
    await matches.getByRole("button", { name: "Request library update" }).click();
    await detail.getByLabel("Propose a library update").fill("UAT request to review SQL examples.");
    await detail.getByRole("button", { name: "Request library update" }).click();
    await expect(page.getByRole("status")).toContainText("Library update request saved for review.");
  });

  test("normalised and alias duplicates offer existing record; a similar name requires review", async ({ page }) => {
    await loginAsHr(page);
    await page.goto("/skills");
    const formOptionsResponse = page.waitForResponse(response => response.url().includes("/api/v1/skills/form-options"));
    await page.getByRole("button", { name: "Create company skill", exact: true }).click();
    expect((await formOptionsResponse).status()).toBe(200);

    const editor = page.getByRole("region", { name: "Skill editor" });
    await expect(editor.getByText("Loading approved form options…")).toBeHidden();
    await expect(editor.getByLabel("Category")).toContainText("Programming & Query Languages");
    await editor.getByRole("textbox", { name: "definition", exact: true }).fill("A separately governed curriculum skill with observable evidence.");
    await editor.getByRole("textbox", { name: "name", exact: true }).fill("  pY-thon  ");
    await expect(editor.getByRole("region", { name: "Skill identity matches" })).toContainText("Python");
    await expect(editor.getByRole("region", { name: "Skill identity matches" })).toContainText("Confirmed existing skill");
    await expect(editor.getByRole("button", { name: "Use Existing Skill" })).toBeVisible();
    await expect(editor.getByRole("button", { name: "Save skill" })).toBeDisabled();

    await editor.getByRole("textbox", { name: "name", exact: true }).fill("Structured Query Language");
    await expect(editor.getByRole("region", { name: "Skill identity matches" })).toContainText("SQL");
    await expect(editor.getByRole("region", { name: "Skill identity matches" })).toContainText("S001");

    await editor.getByRole("textbox", { name: "name", exact: true }).fill("Python Programming");
    await editor.getByLabel("Distinct Reason Category").selectOption({ label: "Different observable assessment evidence" });
    await editor.getByLabel("Distinct Reason", { exact: true }).fill("Separate curriculum with an independently approved assessment policy.");
    await expect(editor.getByRole("region", { name: "Skill identity matches" })).toContainText("Similar skill — review required");
    await expect(editor.getByRole("button", { name: "Request Distinct Skill" })).toBeEnabled();
    await editor.getByRole("button", { name: "Request Distinct Skill" }).click();
    await expect(page.getByRole("status")).toContainText("pending platform review");
    await expect(page.getByRole("status")).toContainText("No Skill ID has been created");
    await page.screenshot({ path: test.info().outputPath("duplicate-resolution.png"), fullPage: true });
  });

  test("structured controls create a tenant skill without manual IDs and retain relationships", async ({ page }) => {
    const unique = `Browser structured skill ${Date.now()}`;
    await loginAsHr(page);
    await page.goto("/skills");
    const formOptionsResponse = page.waitForResponse(response => response.url().includes("/api/v1/skills/form-options"));
    await page.getByRole("button", { name: "Create company skill", exact: true }).click();
    expect((await formOptionsResponse).status()).toBe(200);
    const editor = page.getByRole("region", { name: "Skill editor" });
    await editor.getByRole("textbox", { name: "name", exact: true }).fill(unique);
    await editor.getByRole("textbox", { name: "definition", exact: true }).fill("A browser-created structured skill with observable evidence.");
    await editor.getByLabel("Category").selectOption({ label: "Technical" });
    await editor.getByLabel("Skill Type").selectOption({ label: "Technical" });
    await editor.getByLabel("Search existing skills").fill("S001");
    await editor.getByLabel("Parent Skill").selectOption("S001");
    await editor.getByLabel("Search existing skills").fill("S002");
    await editor.getByLabel("Add Related Skill").selectOption("S002");
    await editor.getByRole("button", { name: "Add related skill" }).click();
    for (const level of ["L1", "L2", "L3", "L4", "L5"]) {
      await editor.getByLabel(`${level} Definition`).fill(`${level} performs the defined task with observable evidence.`);
    }
    await editor.getByLabel("Work sample").check();
    await editor.getByLabel("Add Evidence").fill("Reviewed work sample");
    await editor.getByRole("button", { name: "Add evidence" }).click();
    await editor.getByLabel("Add Measurable Outcome").fill("Completes the task with no material defects");
    await editor.getByRole("button", { name: "Add outcome" }).click();
    await editor.getByLabel("Source Type").selectOption({ label: "Job Analysis" });
    await editor.getByLabel("Source Reference").fill("document:browser-structured-skill");
    await editor.getByRole("textbox", { name: "Source Evidence" }).fill("Approved browser evidence fixture");
    await editor.getByLabel("Review Date").fill("2027-01-15");
    await editor.getByRole("button", { name: "Save skill" }).click();
    await expect(page.getByRole("status")).toContainText("Skill created.");
    const detail = page.getByRole("region", { name: "Skill details" });
    await expect(detail).toContainText(unique);
    await expect(detail).toContainText("Parent skill: S001");
    await expect(detail).toContainText("Related skills: S002");
    await page.screenshot({ path: test.info().outputPath("structured-create.png"), fullPage: true });
  });
});
