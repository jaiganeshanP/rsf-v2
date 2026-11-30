import { expect, test } from "@playwright/test";

test("unavailable generation offers a manual framework with supporting references", async ({ page }) => {
  let releaseGeneration!: () => void;
  const generationPending = new Promise<void>(resolve => { releaseGeneration = resolve; });
  await page.route("**/api/v1/frameworks/generate", async route => {
    await generationPending;
    await route.fulfill({
      status: 503, contentType: "application/json",
      body: JSON.stringify({detail: "AI provider payment required: submit a framework for manual HR/Admin review."}),
    });
  });
  let submitted: Record<string, unknown> | undefined;
  await page.route("**/api/v1/frameworks/manual-review", route => {
    submitted = route.request().postDataJSON();
    return route.fulfill({status: 201, contentType: "application/json", body: JSON.stringify({
      status: "submitted", framework_pixel_id: "TEMP-FW-MANUAL-UI-TEST", approval_status: "Pending Review",
    })});
  });
  await page.goto("/");
  await page.getByLabel("Job Role", {exact: true}).fill("Pressure Vessel Inspector");
  await page.getByRole("button", {name: "Generate Framework", exact: true}).click();
  const loading = page.getByText("Loading Validated Framework", { exact: true });
  try {
    await expect(loading).toBeVisible();
  } finally {
    releaseGeneration();
  }
  await expect(page.getByRole("alert").filter({hasText: "AI provider payment required"})).toContainText("AI provider payment required");
  await expect(loading).toBeHidden();
  await expect(page).toHaveURL("/");
  await page.getByText("Submit your framework for HR/Admin review", {exact: true}).click();
  await page.getByLabel("Manual framework competencies").fill("Vessel Inspection | 3 | Inspect vessel integrity against supplied standards. | Employer inspection standard section 3");
  await page.getByRole("button", {name: "Submit Framework for Review", exact: true}).click();
  await expect(page.getByRole("status").filter({hasText: "Pending Review"})).toContainText("Pending Review");
  expect(submitted).toMatchObject({job_role: "Pressure Vessel Inspector", skills: [{
    skill_name: "Vessel Inspection", required_proficiency: 3,
    evidence_reference: "Employer inspection standard section 3",
  }]});
});
