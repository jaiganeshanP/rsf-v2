import { test, expect, type Page } from "@playwright/test";

const enabled = process.env.RSF_DISPOSABLE_UAT === "1";

async function login(page: Page, account: string) {
  await page.goto("/login");
  await page.getByLabel("Email address").fill(account);
  await page.getByLabel("Password", { exact: true }).fill("demo-password-123");
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await expect(page.getByRole("button", { name: "Sign out", exact: true })).toBeVisible();
  await page.goto("/skills");
}

async function findSkill(page: Page, name: string) {
  await page.getByLabel("Include Archived").check();
  await page.getByLabel("Search skills").fill(name);
  const row = page.getByRole("row").filter({ hasText: name });
  await expect(row).toHaveCount(1);
  return row;
}

test.describe("Skill Library disposable PostgreSQL UAT", () => {
  test.skip(!enabled, "Requires the dedicated disposable UAT frontend.");
  test.setTimeout(150_000);

  test("global and company create, edit, archive, restore and refresh", async ({ page }, info) => {
    const suffix = Date.now();
    const globalName = `UAT Browser Global ${suffix}`;
    const companyName = `UAT Browser Company ${suffix}`;
    const alias = `Browser Alias ${suffix}`;
    await login(page, "platform@rsf.local");
    await page.getByRole("button", { name: "Create skill", exact: true }).click();
    let editor = page.getByRole("region", { name: "Skill editor" });
    await editor.getByLabel("name", { exact: true }).fill(globalName);
    await editor.getByLabel("definition", { exact: true }).fill("Disposable global definition");
    await editor.getByRole("button", { name: "Save skill" }).click();
    await expect(page.getByRole("status").filter({ hasText: "Skill created." })).toBeVisible();
    await page.reload();
    await expect(await findSkill(page, globalName)).toContainText("Global");

    await page.getByRole("button", { name: "Create company skill", exact: true }).click();
    editor = page.getByRole("region", { name: "Skill editor" });
    await editor.getByLabel("Company", { exact: true }).selectOption("C001");
    await editor.getByLabel("name", { exact: true }).fill(companyName);
    await editor.getByLabel("definition", { exact: true }).fill("Disposable company definition");
    await editor.getByLabel("Add Alias").fill(alias);
    await editor.getByRole("button", { name: "Add alias", exact: true }).click();
    await editor.getByLabel("Add Evidence").fill("Perform the browser check");
    await editor.getByRole("button", { name: "Add evidence", exact: true }).click();
    await editor.getByLabel("Work sample").check();
    await editor.getByLabel("Add Measurable Outcome").fill("Completes the check without a material error");
    await editor.getByRole("button", { name: "Add outcome", exact: true }).click();
    for (const level of ["L1", "L2", "L3", "L4", "L5"]) {
      await editor.getByLabel(`${level} Definition`).fill(`${level} completes the browser check with observable evidence.`);
    }
    await editor.getByLabel("Review Date", { exact: true }).fill("2027-02-20");
    await editor.getByRole("button", { name: "Save skill" }).click();
    await expect(page.getByRole("status").filter({ hasText: "Skill created." })).toBeVisible();
    const row = await findSkill(page, companyName);
    await expect(row).toContainText("Company");
    await page.reload();
    await page.getByLabel("Include Archived").check();
    await page.getByLabel("Search skills").fill(alias);
    await page.getByLabel("Category", { exact: true }).selectOption("Technical");
    await page.getByLabel("Type", { exact: true }).selectOption("Technical");
    await expect(row).toBeVisible();
    await row.getByRole("button", { name: "Edit", exact: true }).click();
    await expect(editor.getByRole("button", { name: "Remove evidence Perform the browser check", exact: true })).toBeVisible();
    await expect(editor.getByLabel("L1 Definition")).toHaveValue("L1 completes the browser check with observable evidence.");
    await expect(editor.getByLabel("Review Date", { exact: true })).toHaveValue("2027-02-20");
    await editor.getByLabel("definition", { exact: true }).fill("Revised disposable company definition");
    await editor.getByRole("button", { name: "Save skill" }).click();
    await expect(editor).toHaveCount(0);
    await page.reload();
    await findSkill(page, companyName);
    await row.getByRole("button", { name: companyName }).click();
    await expect(page.getByTestId("skill-definition")).toHaveText("Revised disposable company definition");
    await page.screenshot({ path: info.outputPath("edited-after-refresh.png"), fullPage: true });

    page.once("dialog", dialog => dialog.accept());
    await row.getByRole("button", { name: "Archive", exact: true }).click();
    await expect(row.getByRole("button", { name: "Restore" })).toBeVisible();
    await page.reload();
    await findSkill(page, companyName);
    await expect(row.getByRole("button", { name: "Restore" })).toBeVisible();
    await page.screenshot({ path: info.outputPath("archived-after-refresh.png"), fullPage: true });
    await row.getByRole("button", { name: "Restore" }).click();
    await expect(row.getByRole("button", { name: "Archive", exact: true })).toBeVisible();
    await page.reload();
    await findSkill(page, companyName);
    await expect(row.getByRole("button", { name: "Archive", exact: true })).toBeVisible();

    const other = await page.context().browser()!.newPage();
    try {
      await login(other, "hr.medicore@rsf.local");
      await other.getByLabel("Include Archived").check();
      await other.getByLabel("Search skills").fill(companyName);
      await expect(other.getByText("No skills found.", { exact: true })).toBeVisible();
      await expect(await findSkill(other, globalName)).toBeVisible();
    } finally {
      await other.close();
    }
  });

  test("CSV and Excel import, refresh, download and CSV rollback", async ({ page }, info) => {
    await login(page, "hr.finedge@rsf.local");
    const csvName = `UAT Browser CSV ${Date.now()}`;
    const xlsxName = process.env.UAT_XLSX_SKILL;
    const xlsxPath = process.env.UAT_XLSX_PATH;
    if (!xlsxPath || !xlsxName) throw new Error("Set UAT_XLSX_PATH and UAT_XLSX_SKILL for a fresh Excel fixture.");
    for (const { name, file, format } of [
      { name: xlsxName, file: xlsxPath, format: "xlsx" },
      { name: csvName, file: { name: "uat.csv", mimeType: "text/csv",
        buffer: Buffer.from(`name,definition,category,skill_type\n${csvName},Disposable CSV import,Functional,Functional\nPython,Existing,Functional,Functional\n`) }, format: "csv" },
    ]) {
      await page.getByLabel("Import skills").setInputFiles(file);
      const preview = page.getByRole("region", { name: "Skill import preview" });
      await expect(preview).toContainText("1 new skills");
      await expect(preview).toContainText("1 duplicates");
      await preview.getByRole("button", { name: "Confirm import" }).click();
      await expect(page.getByRole("status").filter({ hasText: "1 skills imported" })).toBeVisible();
      await findSkill(page, name);
      if (format === "csv") {
        const reloaded = await page.context().newPage();
        try {
          // A transient session-check failure must not erase the shared login.
          const originalToken = await page.evaluate(() => localStorage.getItem("rsf_access_token"));
          await reloaded.route("**/api/v1/auth/me", route => route.abort());
          await reloaded.goto("/skills");
          await expect(reloaded.getByRole("alert").filter({hasText:"Sign in with an authorised"})).toBeVisible();
          expect(await reloaded.evaluate(() => localStorage.getItem("rsf_access_token"))).toBe(originalToken);
          await reloaded.unroute("**/api/v1/auth/me");
          await reloaded.reload();
          await expect(await findSkill(reloaded, name)).toBeVisible();
          await reloaded.screenshot({ path: info.outputPath("csv-imported-after-refresh.png"), fullPage: true });
        } finally {
          await reloaded.close();
        }
        await page.getByRole("button", { name: "Roll back last import" }).click();
        await expect(page.getByText("No skills found.", { exact: true })).toBeVisible();
      }
      await page.reload();
      if (format === "csv") {
        await page.getByLabel("Include Archived").check();
        await page.getByLabel("Search skills").fill(name);
        await expect(page.getByText("No skills found.", { exact: true })).toBeVisible();
      } else {
        await expect(await findSkill(page, name)).toBeVisible();
      }
    }
    await findSkill(page, xlsxName);
    for (const [label, extension] of [["Export CSV", "csv"], ["Export Excel", "xlsx"]]) {
      const [download] = await Promise.all([
        page.waitForEvent("download"),
        page.getByRole("button", { name: label, exact: true }).click(),
      ]);
      expect(download.suggestedFilename()).toBe(`skills.${extension}`);
      await download.saveAs(info.outputPath(`browser-export.${extension}`));
    }
    await page.screenshot({ path: info.outputPath("imported-after-refresh.png"), fullPage: true });
  });
});
