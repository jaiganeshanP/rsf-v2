import { expect, test, type Page } from "@playwright/test";

const password = "Acme-demo-only-2026!";
const api = "/api/v1";
const pixel = "PX-ACME-ANALYST-ACME-CONTROLS";
const readinessPath = `${api}/mobility/readiness/ACME-MAYA/ACME-SENIOR`;

async function signIn(page: Page, key: string, destination: string, navLabel: string) {
  await page.goto(`/login?from=${encodeURIComponent(destination)}`);
  await page.getByLabel("Email address").fill(`${key}@acme-demo.rsf.local`);
  await page.getByLabel("Password").fill(password);
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page).toHaveURL(url => url.pathname === destination);
  await expect(page.getByRole("link", { name: navLabel, exact: true }).first()).toBeVisible();
}

function requestAs(page: Page) {
  async function headers() {
    const token = await page.evaluate(() => localStorage.getItem("rsf_access_token"));
    expect(token).toBeTruthy();
    return { Authorization: `Bearer ${token}` };
  }

  return {
    async get(path: string) {
      return page.request.get(path, { headers: await headers() });
    },
    async post(path: string, options: { data: object }) {
      return page.request.post(path, { ...options, headers: await headers() });
    },
  };
}

async function json(response: { status(): number; text(): Promise<string>; json(): Promise<any> }, status = 200): Promise<any> {
  expect(response.status(), await response.text()).toBe(status);
  return response.json();
}

test("From Taxonomy to Talent Mobility on a fresh Acme database", async ({ browser, baseURL }) => {
  test.skip(process.env.RSF_ACME_DEMO_E2E !== "1", "Requires a disposable, freshly seeded Acme database");
  test.setTimeout(120_000);

  const hr = await browser.newPage({ baseURL });
  const manager = await browser.newPage({ baseURL });
  const employee = await browser.newPage({ baseURL });
  const expert = await browser.newPage({ baseURL });
  const executive = await browser.newPage({ baseURL });
  for (const page of [hr, manager, employee, expert, executive]) page.setDefaultTimeout(12_000);

  try {
    await test.step("1. Generate and retrieve a framework from the published role and skill catalog", async () => {
      await signIn(hr, "priya", "/org/roles/ACME-SENIOR", "Skill Library");
      await expect(hr.getByRole("heading", { name: "Senior Risk Data Analyst" })).toBeVisible();
      await hr.goto("/");
      await hr.getByLabel("Job Role", { exact: true }).fill("Senior Risk Data Analyst");
      const generation = hr.waitForResponse(res => res.url().endsWith("/frameworks/generate"));
      await hr.getByRole("button", { name: "Generate Framework", exact: true }).click();
      const framework = await json(await generation);
      expect(framework.status).toBe("ok");
      expect(framework.source_mode).toBe("kb_only");
      expect(framework.framework.map((row: { skill_name: string }) => row.skill_name)).toContain("SQL");
      const saved = await json(await requestAs(hr).get(`${api}/frameworks/${framework.framework_pixel_id}`));
      expect(saved.framework_pixel_id).toBe(framework.framework_pixel_id);
    });

    await test.step("2. Manager proposes a change and HR independently publishes it", async () => {
      await signIn(manager, "daniel", "/org/manage", "Approvals & Proposals");
      const proposalForm = manager.locator("form").filter({ has: manager.getByRole("button", { name: "Submit for review" }) });
      await proposalForm.getByLabel("Mapping Pixel ID").fill(pixel);
      await proposalForm.locator('select[name="required_level"]').selectOption("3");
      await proposalForm.locator('select[name="importance"]').selectOption("High");
      await proposalForm.locator('textarea[name="reason"]').fill("Add a control walkthrough requirement.");
      const request = manager.waitForResponse(res => res.url().endsWith("/proposals") && res.request().method() === "POST");
      await manager.getByRole("button", { name: "Submit for review" }).click();
      const proposal = await (await request).json();
      expect(proposal.status).toBe("In Review");
      expect(proposal.before.required_level).toBe(2);
      const reviewPath = `${api}/org/mapping-proposals/${proposal.id}/review`;
      expect((await requestAs(manager).post(reviewPath, { data: { approve: true, reason: "Unauthorized self-review" } })).status()).toBe(403);
      await hr.goto("/org/manage");
      const row = hr.locator("article").filter({ hasText: `${pixel} · In Review` });
      await row.getByLabel("Review reason").fill("Walkthrough requirement verified.");
      await row.getByRole("button", { name: "Record decision" }).click();
      await expect(hr.getByText(`${pixel} · Published`, { exact: true })).toBeVisible();
      const mapping = await json(await requestAs(manager).get(`${api}/org/role-skill-mappings/${pixel}`));
      expect(mapping.required_level).toBe(3);
    });

    await test.step("3. Employee sees validated proficiency and destination gaps", async () => {
      await signIn(employee, "maya", "/org/gaps/ACME-MAYA/ACME-SENIOR", "My Skills & Gaps");
      await expect(employee.getByRole("heading", { name: /Maya Chen vs Senior Risk Data Analyst/ })).toBeVisible();
      const readiness = await json(await requestAs(employee).get(readinessPath));
      expect(readiness.gap_points).toBe(3);
      expect((await requestAs(employee).get(`${api}/org/employees/ACME-DANIEL/gaps/ACME-SENIOR`)).status()).toBe(403);
      expect(readiness.skills).toEqual(expect.arrayContaining([
        expect.objectContaining({ skill_name: "SQL", employee_level: 3, is_met: true }),
        expect.objectContaining({ skill_name: "Model Validation", employee_level: 2, provenance: "Validated", gap: 2 }),
      ]));
    });

    await test.step("4. Complete the assessment, then independently validate evidence", async () => {
      await employee.goto("/assessments");
      await expect(employee.getByText("Model Validation Fundamentals", { exact: true }).first()).toBeVisible();
      await employee.getByRole("button", { name: "Start Assessment" }).click();
      await employee.getByLabel(/An untouched holdout set/).check();
      await employee.getByRole("button", { name: /Submit Assessment|Review & Submit/i }).first().click();
      const submission = employee.waitForResponse(res => res.url().endsWith("/submit") && res.request().method() === "POST");
      await employee.getByRole("button", { name: /Confirm Submission/i }).click();
      expect(await json(await submission)).toMatchObject({ status: "PASSED", passed: true });
      await expect(employee).toHaveURL(/\/assessments\/[^/]+\/result/);
      await expect(employee.getByText("Official Evaluation Transcript")).toBeVisible();

      const claimPath = `${api}/validation/claims/ACME-MODEL-CLAIM/validate`;
      expect((await requestAs(employee).post(claimPath, { data: { assessed_level: 4, evidence: "Independent evidence required." } })).status()).toBe(403);
      await signIn(expert, "aisha", "/learning/validation", "Evidence Reviews");
      await expert.getByLabel("Assessed level").selectOption("4");
      await expert.getByLabel("Assessment evidence").fill("Verified holdout methodology and reviewed the back-test and drift thresholds.");
      const validation = expert.waitForResponse(res => res.url().endsWith("/validate") && res.request().method() === "POST");
      await expert.getByRole("button", { name: "Record validated proficiency" }).click();
      expect(await json(await validation)).toMatchObject({ status: "verified", assessed_level: 4 });
      await expect(expert.getByRole("status").filter({ hasText: "Validation recorded" })).toBeVisible();
      const readiness = await json(await requestAs(employee).get(readinessPath));
      expect(readiness.gap_points).toBe(1);
      expect(readiness.skills_met_count).toBe(2);
    });

    await test.step("5. Generate and verify the saved development plan against the remaining gap", async () => {
      await employee.goto("/mobility");
      const created = employee.waitForResponse(res => res.url().endsWith("/create-learning-plan") && res.request().method() === "POST");
      await employee.getByRole("button", { name: "Create 3-Stage Development Plan from Gaps" }).click();
      const plan = await json(await created);
      expect(plan.total_estimated_hours).toBe(20);
      await employee.reload();
      const plans = await json(await requestAs(employee).get(`${api}/learning/roadmaps`));
      const saved = plans.find((row: { plan_uid: string }) => row.plan_uid === plan.plan_uid);
      const details = await json(await requestAs(employee).get(`${api}/learning/roadmaps/${saved.id}`));
      const items = Object.values(details.stages as Record<string, { gap: number; status: string }[]>).flat();
      expect(items.filter(item => item.gap > 0)).toEqual([
        expect.objectContaining({ skill_name: "Risk Control Testing", current_level: 3, target_level: 4, gap: 1 }),
      ]);
      expect(items.filter(item => item.gap === 0)).toEqual([
        expect.objectContaining({ skill_name: "Model Validation", status: "completed", gap: 0 }),
      ]);
      await employee.goto("/learning/tasks");
      await expect(employee.getByText("Test a synthetic approval control", { exact: true }).first()).toBeVisible();
    });

    await test.step("6. Executive reviews intelligence and saved workforce scenarios", async () => {
      await signIn(executive, "sofia", "/intelligence", "Workforce Planning");
      await expect(executive.getByRole("heading", { name: "Workforce Intelligence Dashboard" })).toBeVisible();
      const intelligence = await json(await requestAs(executive).get(`${api}/intelligence/summary`));
      expect(intelligence).toMatchObject({ metrics_suppressed: true, privacy_threshold: 5 });
      for (const path of ["/intelligence/summary", "/planning/plans"]) {
        expect((await requestAs(executive).get(`${api}${path}?company_id=OTHER-TENANT`)).status()).toBe(403);
      }
      expect((await requestAs(executive).post(`${api}/org/mappings/${pixel}/proposals`, { data: {
        required_level: 4, requirement_type: "Mandatory", importance: "High", reason: "Executive is not a maker",
      } })).status()).toBe(403);
      await executive.getByRole("link", { name: "Workforce Planning", exact: true }).first().click();
      await expect(executive.getByRole("heading", { name: "Workforce Planning" })).toBeVisible();
      const scenarios = await json(await requestAs(executive).get(`${api}/planning/scenarios`));
      for (const [name, count] of [["Baseline", 1], ["Expansion", 3]] as const) {
        const scenario = scenarios.find((row: { name: string }) => row.name.endsWith(name));
        await executive.locator("select").filter({ has: executive.getByRole("option", { name: /Risk Modernisation Baseline/ }) }).selectOption(scenario.id);
        expect((await requestAs(executive).post(`${api}/planning/plans/${scenario.id}/approve`, { data: {} })).status()).toBe(403);
        await expect(executive.getByRole("heading", { name: scenario.name, exact: true })).toBeVisible();
        await expect(executive.getByRole("button", { name: "Approve plan", exact: true })).toHaveCount(0);
        const detail = await json(await requestAs(executive).get(`${api}/planning/plans/${scenario.id}`));
        expect(detail.roles).toEqual(expect.arrayContaining([
          expect.objectContaining({ role_id: "ACME-SENIOR", planned_headcount: count }),
        ]));
      }
      const recalculation = executive.waitForResponse(res => res.url().endsWith("/calculate") && res.request().method() === "POST");
      await executive.getByRole("button", { name: "Recalculate Capacity", exact: true }).click();
      const projection = await json(await recalculation);
      expect(projection.roles).toEqual(expect.arrayContaining([
        expect.objectContaining({ role_id: "ACME-SENIOR", current_headcount: 0, planned_headcount: 3 }),
      ]));
    });
  } finally {
    await Promise.all([hr, manager, employee, expert, executive].map(page => page.close()));
  }
});
