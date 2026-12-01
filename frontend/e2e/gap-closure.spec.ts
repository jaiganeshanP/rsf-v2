import { expect, test, type Page } from "@playwright/test";

async function signIn(page: Page, email: string, password: string, destination: string) {
  const response = await page.request.post("/api/v1/auth/login", { data: { email, password } });
  expect(response.ok()).toBeTruthy();
  const { access_token: token } = await response.json();
  await page.goto("/login");
  await page.evaluate(value => {
    localStorage.setItem("rsf_access_token", value);
    document.cookie = `rsf_session=${encodeURIComponent(value)}; path=/; SameSite=Lax`;
  }, token);
  await page.goto(destination);
  const tutorial = page.getByRole("button", { name: "Skip tutorial tour" });
  if (await tutorial.waitFor({ state: "visible", timeout: 3000 }).then(() => true, () => false)) {
    await tutorial.click();
  }
}

test("employee watches a matched Flix reel without leaving the gap", async ({ page }) => {
  await page.route("https://www.youtube-nocookie.com/embed/**", route => route.fulfill({ body: "Embedded player" }));
  await page.route("**/api/v1/pixel-courses/reels?**", route => route.fulfill({ json: [{
    id: 2, reel_id: "RSFCatalog1", category: "Career tips",
    reel_url: "https://www.youtube.com/watch?v=RSFCatalog1",
    description: "General Pixel lesson",
  }] }));
  await page.route("**/api/v1/learning/gap-path/E001/R001", async route => {
    const response = await route.fetch();
    const path = await response.json();
    if (response.ok()) {
      path.items.forEach((item: { skill_name: string; reel?: unknown }, index: number) => {
        item.reel = index === 0 ? {
          id: 1, reel_id: "RSFGapTest1", category: item.skill_name,
          reel_url: "https://www.youtube.com/watch?v=RSFGapTest1",
          description: "Skill-specific Flix lesson",
        } : null;
      });
    }
    await route.fulfill({ response, json: path });
  });
  await signIn(page, "emp.finedge@rsf.local", "demo-password-123", "/learning/path/E001/R001");
  const pathUrl = page.url();
  const watch = page.getByRole("button", { name: "Watch Flix Video" });
  await expect(watch).toHaveCount(1);
  await watch.click();
  await expect(page.getByRole("dialog")).toBeVisible();
  await expect(page.locator("iframe[title='Skill-specific Flix lesson']")).toHaveAttribute("src", /embed\/RSFGapTest1/);
  await page.keyboard.press("Escape");
  await expect(page.getByRole("dialog")).toHaveCount(0);
  await expect(page).toHaveURL(pathUrl);
  const fallback = page.getByRole("button", { name: /Watch catalog video/ });
  await expect(fallback).toHaveCount(await page.locator("main article").count() - 1);
  await fallback.first().click();
  await expect(page.locator("iframe[title='General Pixel lesson']")).toHaveAttribute("src", /embed\/RSFCatalog1/);
  await page.keyboard.press("Escape");
  await page.getByRole("link", { name: "Browse Pixel videos" }).first().click();
  await expect(page.getByRole("heading", { name: "Pixel video catalog", exact: true })).toBeVisible();
});

for (const learner of [
  { email: "emp.finedge@rsf.local", password: "demo-password-123", employee: "E001", role: "R001", name: "experienced" },
  { email: "fresher@finedge.demo", password: "demo1234", employee: "E002", role: "R001", name: "fresher" },
]) {
  test(`${learner.name} gap handoff preserves context through refresh`, async ({ page }, testInfo) => {
    await signIn(page, learner.email, learner.password, "/roles");
    await expect(page.getByRole("button", { name: "Sign out" })).toBeVisible();
    const gapsUrl = `/org/gaps/${learner.employee}/${learner.role}`;
    await page.locator(`a[href="${gapsUrl}"]`).click();
    await expect(page).toHaveURL(gapsUrl);
    const allGaps = page.getByRole("link", { name: "Fulfil All My Gaps", exact: true });
    const gap = page.getByRole("link", { name: "Fulfil My Gap", exact: true }).first();
    await expect(gap).toBeVisible();
    await expect(allGaps).toBeVisible();
    const gapHref = await gap.getAttribute("href");
    expect(gapHref).toContain("pixel=");
    expect(gapHref).toContain("skill=");
    await gap.evaluate(link => {
      link.addEventListener("click", () => {
        performance.mark("gap-click");
        const observer = new MutationObserver(() => {
          if (link.getAttribute("aria-busy") === "true") {
            performance.mark("gap-feedback");
            observer.disconnect();
          }
        });
        observer.observe(link, { attributes: true });
      }, { once: true });
    });
    await gap.click();
    await expect(page.getByRole("heading", { name: /Learning Path to/ })).toBeVisible();
    await expect(page.locator("main article")).toHaveCount(1);
    const feedback = await page.evaluate(() => {
      const start = performance.getEntriesByName("gap-click")[0];
      const end = performance.getEntriesByName("gap-feedback")[0];
      return end && start ? end.startTime - start.startTime : null;
    });
    await testInfo.attach("handoff-metrics", {
      body: JSON.stringify({ clickCount: 1, feedbackMs: feedback }),
      contentType: "application/json",
    });
    expect(feedback).not.toBeNull();
    expect(feedback!).toBeLessThan(100);
    await page.screenshot({ path: testInfo.outputPath("individual-gap.png"), fullPage: true });
    await page.reload();
    await expect(page.locator("main article")).toHaveCount(1);
    await page.getByRole("link", { name: "View gaps and readiness" }).click();
    await page.getByRole("link", { name: "Fulfil All My Gaps", exact: true }).click();
    await expect(page.getByRole("heading", { name: /^Stage [123]$/ }).first()).toBeVisible();
    expect(await page.locator("main article").count()).toBeGreaterThan(1);
    await page.screenshot({ path: testInfo.outputPath("consolidated-gaps.png"), fullPage: true });
  });

  test(`${learner.name} closes a gap through reviewer approval`, async ({ page, browser }, testInfo) => {
    test.skip(process.env.RSF_BROWSER_WRITE_DEMO !== "1", "Requires a writable demo database");
    const gapsUrl = `/org/gaps/${learner.employee}/${learner.role}`;
    await signIn(page, learner.email, learner.password, "/roles");
    await page.locator(`a[href="${gapsUrl}"]`).click();
    const gap = page.getByRole("link", { name: "Fulfil My Gap", exact: true }).first();
    await gap.click();
    await page.getByRole("button", { name: "Mark learning complete" }).click();
    await page.getByRole("button", { name: "Open assessment" }).click();
    await page.getByPlaceholder("Type your explanation", { exact: false }).fill("Demo exercise submitted for the gap closure browser acceptance test.");
    await page.getByRole("button", { name: "Submit Assessment", exact: true }).click();
    await page.getByRole("button", { name: "Confirm Submission" }).click();
    await expect(page.getByRole("heading", { name: /Submitted for Manager/ })).toBeVisible();
    const uid = new URL(page.url()).pathname.split("/")[2];
    await page.screenshot({ path: testInfo.outputPath("submitted.png") });

    const baseURL = new URL(page.url()).origin;
    const context = await browser.newContext({ baseURL });
    try {
      const reviewer = await context.newPage();
      if (learner.name === "experienced") {
        await signIn(reviewer, "mgr.finedge@rsf.local", "demo-password-123", "/manager");
        await reviewer.getByRole("button", { name: "Assessment Rubrics" }).click();
      } else {
        await signIn(reviewer, "expert@finedge.demo", "demo1234", "/manager");
      }
      const candidate = reviewer.getByText(uid, { exact: true }).locator("../../..");
      await candidate.getByRole("button", { name: "Evaluate Candidate Submission" }).click();
      await reviewer.getByRole("spinbutton", { name: "Score for question 1" }).fill("100");
      await reviewer.getByPlaceholder("Provide constructive feedback", { exact: false }).fill("Approved in seeded browser acceptance.");
      await reviewer.screenshot({ path: testInfo.outputPath("review.png") });
      await reviewer.getByRole("button", { name: "Submit Rubric Evaluation" }).click();
      await expect(reviewer.getByText("Assessment evaluation saved.")).toBeVisible();
    } finally {
      await context.close();
    }
    await page.reload();
    await expect(page.getByRole("heading", { name: "Assessment Passed!" })).toBeVisible();
    await page.getByRole("link", { name: "Return to this learning path" }).click();
    await expect(page.getByText("No outstanding learning for this selection.")).toBeVisible();
    await page.screenshot({ path: testInfo.outputPath("closed-gap.png") });
  });
}
