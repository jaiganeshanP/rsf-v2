import { expect, test, type APIRequestContext } from "@playwright/test";

const password = "demo1234";

async function identity(request: APIRequestContext, email: string, secret = password) {
  const response = await request.post("/api/v1/auth/login", { data: { email, password: secret } });
  expect(response.ok()).toBeTruthy();
  return { Authorization: `Bearer ${(await response.json()).access_token}` };
}

test("an approved workforce vacancy reaches the employee through a governed internal transfer", async ({ page, request }) => {
  const admin = await identity(request, "orgadmin@finedge.demo");
  const hr = await identity(request, "hr@finedge.demo");
  const platform = await identity(request, "admin@platform.demo");
  const run = Date.now();
  const email = `browser-transfer-${run}@example.test`;
  const fullName = `Internal Transfer ${run}`;
  const rolesResponse = await request.get("/api/v1/org/roles", { headers: hr });
  expect(rolesResponse.ok()).toBeTruthy();
  const roles = await rolesResponse.json();
  const source = roles.find((role: { role_id: string }) => role.role_id === "R004");
  const onboarding = await request.post("/api/v1/org/employees", {
    headers: admin,
    data: { full_name: fullName, email, role_id: source.role_id, department_id: source.department_id,
      create_account: true, initial_password: password },
  });
  expect(onboarding.status()).toBe(201);
  const employee = await identity(request, email);

  const created = await request.post("/api/v1/planning/plans", { headers: hr, data: { name: `Transfer scenario ${run}` } });
  expect(created.status()).toBe(201);
  const plan = await created.json();
  const target = plan.roles.find((role: { role_id: string }) => role.role_id === "R005");
  const demand = await request.put(`/api/v1/planning/plans/${plan.id}/roles`, {
    headers: hr, data: { roles: [{ role_id: target.role_id, planned_headcount: target.current_headcount + 1, annual_attrition_rate: 0 }] },
  });
  expect(demand.ok()).toBeTruthy();
  expect((await request.post(`/api/v1/planning/plans/${plan.id}/approve`, { headers: hr })).ok()).toBeTruthy();
  const vacancy = await request.post("/api/v1/internal-jobs/from-plan", {
    headers: hr, data: { plan_id: plan.id, role_id: target.role_id, hiring_justification: "Approved internal mobility demand" },
  });
  expect(vacancy.status()).toBe(201);
  const posting = { id: (await vacancy.json()).posting_id };
  expect((await request.get(`/api/v1/internal-jobs/${posting.id}/explore`, { headers: employee })).status()).toBe(404);
  expect((await request.post(`/api/v1/internal-jobs/${posting.id}/approve`, { headers: platform })).ok()).toBeTruthy();
  expect((await request.post(`/api/v1/internal-jobs/${posting.id}/apply`, { headers: employee, data: {} })).ok()).toBeTruthy();

  await page.goto("/login");
  await page.getByLabel("Email address").fill("hr@finedge.demo");
  await page.getByLabel("Password").fill(password);
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page).not.toHaveURL(/\/login/);
  await page.goto("/mobility?tab=matching");
  await page.getByLabel("Published vacancy").selectOption(String(posting.id));
  const application = page.getByRole("article").filter({ hasText: fullName });
  await application.getByLabel("Decision").selectOption("Selected");
  await application.getByRole("button", { name: "Save decision" }).click();
  await expect(application.getByText("Career move proposed")).toBeVisible();

  const preApprovalProfile = await request.get("/api/v1/me/skills/summary", { headers: employee });
  expect((await preApprovalProfile.json()).employee.role_id).toBe(source.role_id);
  await application.getByRole("link", { name: "Open governance queue" }).click();
  const move = page.getByRole("button", { name: "Approve Move" }).first();
  await move.click();
  await expect(page.getByText(/Decision updated: APPROVE/i)).toBeVisible();

  const profile = await request.get("/api/v1/me/skills/summary", { headers: employee });
  expect((await profile.json()).employee.role_id).toBe(target.role_id);
});
