import { expect, test } from "@playwright/test";
import { mkdirSync } from "node:fs";
import path from "node:path";

const email = process.env.RSF_FRAMEWORK_E2E_EMAIL;
const password = process.env.RSF_FRAMEWORK_E2E_PASSWORD;

test("platform administrator imports and publishes a scoped framework in PostgreSQL", async ({ page }) => {
  test.skip(!email || !password, "Requires a seeded PostgreSQL test instance and platform administrator credentials.");
  await page.goto("/login");
  await page.getByLabel("Email address").fill(email!);
  await page.getByLabel("Password", { exact: true }).fill(password!);
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await page.getByRole("navigation").getByRole("link", { name: "Framework Management", exact: true }).click();
  await expect(page).toHaveURL(/\/framework-management$/);
  await expect(page.getByRole("heading", { name: "Framework Change Management", exact: true })).toBeVisible();
  await page.getByLabel("Import layout").selectOption("role_skill_mappings");
  await page.getByLabel("Organisation", { exact: true }).selectOption("C001");

  for (const [label, extension] of [["CSV template", "csv"], ["Excel template", "xlsx"]]) {
    const downloadPromise = page.waitForEvent("download");
    await page.getByRole("button", { name: label, exact: true }).click();
    const download = await downloadPromise;
    expect(download.suggestedFilename()).toMatch(new RegExp(`\\.${extension}$`));
    if (extension === "xlsx") {
      const template = test.info().outputPath(download.suggestedFilename());
      await download.saveAs(template);
      await page.getByLabel("Organisation", { exact: true }).selectOption("C002");
      await page.getByLabel("Framework file").setInputFiles(template);
      await page.getByRole("button", { name: "Upload and validate" }).click();
      await expect(page.getByText("Role is not registered in the selected organisation.", { exact: false })).toBeVisible();
      await page.getByLabel("Organisation", { exact: true }).selectOption("C001");
    }
  }

  await page.getByLabel("Framework file").setInputFiles({
    name: "invalid-framework.csv", mimeType: "text/csv", buffer: Buffer.from("incorrect\nvalue\n"),
  });
  await page.getByRole("button", { name: "Upload and validate" }).click();
  await expect(page.getByRole("alert").filter({ hasText: "Missing required column" })).toBeVisible();

  const roleDetail = async () => {
    const token = await page.evaluate(() => localStorage.getItem("rsf_access_token"));
    const response = await page.request.get("/api/v1/org/roles/R001", {
      headers: { Authorization: `Bearer ${token}` },
    });
    expect(response.ok()).toBeTruthy();
    const detail = await response.json();
    return detail.categories.flatMap((category: { skills: Array<{ skill_id: string; required_level: number }> }) => category.skills);
  };
  const before = await roleDetail();
  const mappingBefore = before.find((skill: { skill_id: string }) => skill.skill_id === "S008");
  const level = mappingBefore?.required_level === 3 ? 4 : 3;
  const filename = `framework-${Date.now()}.csv`;
  const row = `R001,S008,${level},Preferred,Medium`;
  await page.getByLabel("Include changes to existing mappings").check();
  await page.getByLabel("Framework file").setInputFiles({
    name: filename, mimeType: "text/csv",
    buffer: Buffer.from(`role_id,skill_id,required_proficiency,requirement_type,importance\n${row}\n${row}\nR001,S009,9,Mandatory,High\n`),
  });
  await page.getByRole("button", { name: "Upload and validate" }).click();
  await expect(page.getByRole("heading", { name: "Validation preview" })).toBeVisible();
  await expect(page.getByText("Duplicates skipped")).toBeVisible();
  await expect(page.getByText("Required proficiency must be an integer from 1 to 5.", { exact: false })).toBeVisible();
  await page.getByRole("button", { name: "Submit ready rows for review" }).click();
  await expect(page.getByText("1 mapping proposals submitted for review.")).toBeVisible();
  const historyRow = page.getByRole("listitem").filter({ hasText: filename });
  await expect(historyRow).toContainText("1 in review");
  const pending = await roleDetail();
  expect(pending.find((skill: { skill_id: string }) => skill.skill_id === "S008")).toEqual(mappingBefore);

  await historyRow.getByRole("link", { name: "View review" }).click();
  const queue = page.locator("#mapping-review");
  const proposal = queue.getByRole("article").filter({ hasText: "PX-R001-S008" });
  await proposal.getByLabel("Review reason").fill("Reviewed against organisation framework");
  await proposal.getByRole("button", { name: "Record decision" }).click();
  await expect(proposal).toContainText("Published");
  const published = await roleDetail();
  expect(published.find((skill: { skill_id: string }) => skill.skill_id === "S008")?.required_level).toBe(level);

  await page.getByRole("link", { name: "Back to import history", exact: true }).click();
  await expect(page.getByLabel("Organisation", { exact: true })).toHaveValue("C001");
  await expect(historyRow).toContainText("1 published");
  await page.getByLabel("Organisation", { exact: true }).selectOption("C002");
  await expect(historyRow).toHaveCount(0);
});

test("complete company framework persists across refresh and appears in role and skill views", async ({ page }) => {
  test.skip(!email || !password, "Requires a seeded PostgreSQL test instance and platform administrator credentials.");
  const evidence = process.env.RSF_FRAMEWORK_E2E_EVIDENCE;
  if (evidence) mkdirSync(evidence, { recursive: true });
  const screenshot = async (name: string) => page.screenshot({
    path: evidence ? path.join(evidence, name) : test.info().outputPath(name),
    fullPage: true,
    animations: "disabled",
  });
  await page.goto("/login");
  await page.getByLabel("Email address").fill(email!);
  await page.getByLabel("Password", { exact: true }).fill(password!);
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await page.getByRole("navigation").getByRole("link", { name: "Framework Management", exact: true }).click();
  await page.getByLabel("Organisation", { exact: true }).selectOption("C001");
  const template = page.waitForEvent("download");
  await page.getByRole("button", { name: "Excel template", exact: true }).click();
  expect((await template).suggestedFilename()).toBe("company_framework_template.xlsx");

  const suffix = Date.now();
  const roleName = `Acceptance Quality Analyst ${suffix}`;
  const skillName = `Acceptance Evidence Verification ${suffix}`;
  const filename = `company-framework-${suffix}.csv`;
  const responsibility = "Verify that closure evidence covers each corrective action.";
  const row = [
    "Acceptance Quality Operations", roleName, "", "Quality", "Intermediate", responsibility,
    skillName, "", "Technical Methods", "Technical", "Verify evidence of completed corrective action.",
    "3", "Preferred", "High", "", "Recognises simple corrective actions", "Checks closure evidence with guidance",
    "Verifies closure independently", "Handles complex findings", "Defines verification standards",
    "Identify the governing evidence; Compare outcomes with the expected closure",
  ].join(",");
  const header = "department,role_name,role_id,job_family,career_level,responsibility,skill_name,skill_id,skill_category,skill_type,skill_definition,required_proficiency,requirement_type,importance,pixel_id,level_1,level_2,level_3,level_4,level_5,assessment_criteria";
  const dataTransfer = await page.evaluateHandle(({ content, name }) => {
    const transfer = new DataTransfer();
    transfer.items.add(new File([content], name, { type: "text/csv" }));
    return transfer;
  }, { content: `${header}\n${row}\n${row}\n`, name: filename });
  await page.locator("label").filter({ has: page.getByLabel("Framework file") }).dispatchEvent("drop", { dataTransfer });
  await page.getByRole("button", { name: "Upload and validate" }).click();
  await expect(page.getByRole("heading", { name: "Validation preview" })).toBeVisible();
  await expect(page.getByRole("cell", { name: roleName })).toBeVisible();
  await screenshot("01-company-framework-preview.png");
  await page.getByRole("button", { name: "Submit ready rows for review" }).click();
  const history = page.getByRole("listitem").filter({ hasText: filename });
  await expect(history).toContainText("1 in review");
  await history.getByRole("link", { name: "View review" }).click();
  await expect(page).toHaveURL(/\/org\/manage\?.*batch_uid=/);
  await page.reload();
  const proposal = page.locator("#mapping-review").getByRole("article").filter({ hasText: "Company framework IMP-" });
  await expect(proposal).toContainText("1 new role");
  const details = page.waitForEvent("download");
  await proposal.getByRole("button", { name: "Download review details" }).click();
  expect((await details).suggestedFilename()).toMatch(/_review\.csv$/);
  await proposal.getByLabel("Review reason").fill("Verified workbook and role criteria");
  await proposal.getByRole("button", { name: "Record decision" }).click();
  await expect(proposal).toContainText("Published");
  await page.reload();
  await expect(proposal).toContainText("Published");
  await screenshot("02-review-published-after-refresh.png");

  const token = await page.evaluate(() => localStorage.getItem("rsf_access_token"));
  const headers = { Authorization: `Bearer ${token}` };
  const roles = await page.request.get(`/api/v1/org/roles?q=${encodeURIComponent(roleName)}`, { headers });
  expect(roles.ok()).toBeTruthy();
  const role = (await roles.json()).find((entry: { job_title: string }) => entry.job_title === roleName);
  expect(role).toBeTruthy();
  const skills = await page.request.get(`/api/v1/skills?q=${encodeURIComponent(skillName)}`, { headers });
  expect(skills.ok()).toBeTruthy();
  const skill = (await skills.json()).items.find((entry: { name: string }) => entry.name === skillName);
  expect(skill?.proficiency_levels.L3).toBe("Verifies closure independently");
  await page.goto(`/org/roles/${role.role_id}`);
  await expect(page.getByRole("heading", { name: roleName, exact: true })).toBeVisible();
  await expect(page.getByText(responsibility, { exact: true })).toBeVisible();
  await screenshot("03-published-role-framework.png");
});
