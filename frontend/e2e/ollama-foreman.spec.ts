import { expect, test } from "@playwright/test";

import { signIn } from "./fixtures/skillprint-auth";

test("foreman clarifies before real local inference and displays the unverified draft", async ({page}) => {
  test.setTimeout(150_000);
  await signIn(page, process.env.E2E_SKILLPRINT_MAKER ?? "platform@rsf.local");
  await page.goto("/");
  await page.getByLabel("Job Role", {exact:true}).fill("foreman");
  const clarification=page.getByRole("dialog", {name:"Role Ambiguity Disambiguation"});
  await expect(clarification).toBeVisible();
  await expect(clarification.getByRole("button")).toHaveCount(4);
  await clarification.getByRole("button", {name:/Manufacturing Production Foreman/}).click();
  await page.getByRole("button", {name:"Generate Framework",exact:true}).click();
  await expect(page).toHaveURL(/\/frameworks\/TEMP-FW-/, {timeout:130_000});
  await expect(page.getByRole("heading", {name:"Manufacturing Production Foreman",exact:true})).toBeVisible();
  // The controlled local provider persists the required competency rows
  // returned for this reviewed foreman framework (at least 5 distinct competencies).
  await expect(page.locator("tbody tr").first()).toBeVisible();
  const trCount = await page.locator("tbody tr").count();
  expect(trCount).toBeGreaterThanOrEqual(5);
  await expect(page.getByText(/No verified role-specific market evidence was found|unverified proposals/i).first()).toBeVisible();
});

test("admin reviews route exposes all decisions and rejection keeps a fixture unpublished", async ({page}) => {
  await signIn(page, process.env.E2E_SKILLPRINT_MAKER ?? "platform@rsf.local");
  const token=await page.evaluate(()=>localStorage.getItem("rsf_access_token"));
  const response=await page.request.post("/api/v1/frameworks/manual-review", {
    headers:{Authorization:`Bearer ${token}`}, data:{job_role:`Review fixture ${Date.now()}`,domain:"Manufacturing",industry:"Industrial Manufacturing",skills:[{
      skill_name:"Machine Inspection",definition:"Inspect machines against the supplied maintenance standard.",required_proficiency:3,evidence_reference:"Controlled browser fixture inspection standard section 3",
    }]},
  });
  expect(response.status()).toBe(201);
  const fixture=await response.json();
  await page.goto("/admin/reviews");
  const row=page.getByRole("row").filter({hasText:fixture.framework_pixel_id});
  await expect(row).toContainText("Pending");
  await expect(row.getByRole("button",{name:"Approve",exact:true})).toBeVisible();
  await expect(row.getByRole("button",{name:"Request Changes",exact:true})).toBeVisible();
  await row.getByRole("button",{name:"Reject",exact:true}).click();
  await expect(row).toContainText("Rejected");
});
