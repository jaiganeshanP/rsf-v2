import { expect, test } from "@playwright/test";

test("signup, supported template, approved role framework and authenticated export", async ({ page }) => {
  test.setTimeout(120_000);
  const uniqueEmail = `e2e-${Date.now()}@example.com`;

  // 1. Signup flow
  await page.goto("/signup");
  await page.getByLabel("Full name").fill("E2E Tester");
  await page.getByLabel("Email address").fill(uniqueEmail);
  await page.getByLabel("Password (minimum 8 characters)").fill("strongpass123");
  await expect(page.locator("#signup-strength-status")).toHaveText(/Password strength: (fair|good|strong)/);
  await page.getByLabel("Confirm password").fill("strongpass123");
  await page.getByRole("button", { name: "Create account" }).click();

  await expect(page).toHaveURL("/");
  await expect(page.getByText("E2E Tester").first()).toBeVisible();
  await expect(page.getByRole("link", { name: "Role Skill Framework", exact: true })).toBeVisible();
  await expect(page.getByRole("navigation", { name: /navigation/i })).toBeVisible();
  await expect(page.locator("canvas")).toHaveCount(0);

  // 1b. Verify Dark mode neutral background, elevated dark cards, white input text, and theme customizer
  await page.getByRole("button", { name: /Switch to dark theme/i }).click();
  await expect(page.locator("html")).toHaveClass(/dark/);
  await expect(page.getByLabel("Job Role", { exact: true })).toHaveCSS("color", /rgb\((250, 250, 250|248, 243, 238)\)/);
  await expect(page.locator("body")).toHaveCSS("background-color", /rgb\((13, 22, 42|28, 24, 22|36, 31, 27)\)/);
  await expect(page.locator("#framework-builder")).toHaveCSS(
    "background-color",
    /rgb\((23, 33, 57|38, 33, 30|24, 24, 27|39, 39, 42|48, 41, 37|48, 41, 35)\)/,
  );

  const quickBtn = page.getByRole("button", { name: "Fresher Java Developer" });
  await quickBtn.hover();
  await expect(quickBtn).toHaveCSS("color", /rgb\((147, 197, 253|228, 228, 231|250, 250, 250|248, 243, 238)\)/);

  await page.getByRole("button", { name: /Switch to light theme/i }).click();
  await expect(page.locator("html")).not.toHaveClass(/dark/);

  await page.getByRole("button", { name: "Customize theme" }).click();
  const themeDialog = page.getByRole("dialog", { name: "Theme customizer" });
  await expect(themeDialog).toBeVisible();
  // Verify Surface Tone (obsidian, paper, mist, sand) and Corners (soft, crisp) buttons have zero bounding-box overlap
  const overlapCount = await themeDialog.evaluate((dlg) => {
    const labels = ["obsidian", "paper", "mist", "sand", "soft", "crisp"];
    const boxes = Array.from(dlg.querySelectorAll("button"))
      .filter((b) => labels.includes((b.textContent || "").trim().toLowerCase()))
      .map((b) => b.getBoundingClientRect());
    let overlaps = 0;
    for (let i = 0; i < boxes.length; i++) {
      for (let j = i + 1; j < boxes.length; j++) {
        const a = boxes[i];
        const b = boxes[j];
        if (a.left < b.right && a.right > b.left && a.top < b.bottom && a.bottom > b.top) {
          overlaps++;
        }
      }
    }
    return { count: boxes.length, overlaps };
  });
  expect(overlapCount.count).toBe(6);
  expect(overlapCount.overlaps).toBe(0);
  await page.getByRole("button", { name: "Royal Blue" }).click();
  await page.getByRole("button", { name: "Done" }).click();

  // 1c. Synonym/abbreviation search ("JR" -> Junior roles) & Quick Use Cases magnetic buttons
  await expect(page.getByRole("button", { name: "Career Planning: Full Stack → Lead Architect" })).toBeVisible();
  await expect(page.getByRole("button", { name: "Career Planning: Junior → Senior Data Scientist" })).toBeVisible();
  await expect(page.getByRole("button", { name: "Fresher Java Developer" })).toBeVisible();
  await expect(page.getByRole("button", { name: "Audit Org Gaps" })).toBeVisible();
  await page.getByLabel("Job Role", { exact: true }).fill("JR");
  await expect(page.locator('#kb-role-suggestions option[value="Junior Java Developer"]')).toBeAttached();
  await expect(page.locator('#kb-role-suggestions option[value="Jr Python Developer"]')).toBeAttached();

  // 1d. Non-IT role suggestions including typos & abbreviations
  const matchRegion = page.getByRole("region", { name: "Expanded keyword search matches" });
  await page.getByLabel("Job Role", { exact: true }).fill("wheel alaignment");
  await expect(matchRegion.getByText("Wheel Alignment Technician", { exact: true })).toBeVisible();
  await page.getByLabel("Job Role", { exact: true }).fill("managing dir");
  await expect(matchRegion.getByText("Managing Director", { exact: true })).toBeVisible();
  await page.getByLabel("Job Role", { exact: true }).fill("cnc");
  await expect(matchRegion.getByText("CNC Machine Operator", { exact: true }).first()).toBeVisible();
  await page.getByLabel("Job Role", { exact: true }).fill("video editor");
  await expect(matchRegion.getByText("Video Editor", { exact: true })).toBeVisible();

  // Supported templates produce reviewable role skills without automatic LSRW.
  await page.getByRole("button", { name: /Fresher Pathway/i }).click();
  await page.getByLabel("Job Role", { exact: true }).fill("SEO Analyst");
  const draftResponse = page.waitForResponse(response =>
    response.url().endsWith("/api/v1/frameworks/generate") && response.request().method() === "POST",
    { timeout: 90_000 },
  );
  await page.getByRole("button", { name: "Generate Framework", exact: true }).click();
  const draft = await draftResponse;
  expect(draft.ok(), await draft.text()).toBeTruthy();
  const draftBody = await draft.json();
  expect(draftBody.status).toBe("ok");
  expect(draftBody.framework_pixel_id).toMatch(/^TEMP-FW-/);
  expect(draftBody.provenance.inference_status).toBe("curated_catalog");
  await expect(page).toHaveURL(`/frameworks/${encodeURIComponent(draftBody.framework_pixel_id)}`);
  await expect(page.getByRole("heading",{name:"SEO Analyst",exact:true})).toBeVisible();
  await expect(page.locator("tbody").getByText("Common Foundational",{exact:true})).toHaveCount(0);
  await expect(page.getByRole("button",{name:"Export CSV",exact:true})).toBeVisible();
  await page.getByRole("button",{name:"Sign out",exact:true}).click();
  await page.goto("/login");
  await page.getByLabel("Email address").fill("hr.finedge@rsf.local");
  await page.getByLabel("Password",{exact:true}).fill("demo-password-123");
  await page.getByRole("button",{name:"Sign in",exact:true}).click();
  await expect(page).toHaveURL(/\/org$/);
  await page.goto("/");
  await page.getByLabel("Job Role",{exact:true}).fill("Financial Data Analyst");
  const approvedResponse = page.waitForResponse(response =>
    response.url().endsWith("/api/v1/frameworks/generate") && response.request().method() === "POST",
  );
  await page.getByRole("button", { name: "Generate Framework", exact: true }).click();
  const approved = await approvedResponse;
  expect(approved.ok(), await approved.text()).toBeTruthy();
  const approvedBody = await approved.json();
  expect(approvedBody.status).toBe("ok");
  expect(approvedBody.framework_pixel_id).toMatch(/^FW-/);
  expect(approvedBody.provenance.provider).toBe("knowledge_base");
  await expect(page).toHaveURL(`/frameworks/${encodeURIComponent(approvedBody.framework_pixel_id)}`);
  await expect(page.locator("tbody tr")).toHaveCount(12);
  await expect(page.locator("tbody").getByText("Common Foundational",{exact:true})).toHaveCount(0);
  const download=page.waitForEvent("download");
  await page.getByRole("button",{name:"Export CSV",exact:true}).click();
  expect((await download).suggestedFilename()).toMatch(/\.csv$/);
});

test("organization portal: skill trend filter, archived-on-request, and gap analysis", async ({
  page,
}) => {
  await page.goto("/login");
  await page.getByLabel("Email address").fill("hr.finedge@rsf.local");
  await page.getByLabel("Password").fill("demo-password-123");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page).toHaveURL("/org");

  // Filter roles by Skill Trend = Declining
  await page.getByLabel("Skill Trend Filter").selectOption("Declining");
  await expect(page.getByText("Financial Data Analyst").first()).toBeVisible();

  // Open R001 Financial Data Analyst and open Archived Skills panel
  await page.getByRole("link", { name: /Financial Data Analyst/i }).first().click();
  await expect(page).toHaveURL("/org/roles/R001");
  await page.getByRole("button", { name: /\+1 archived/i }).click();
  await expect(page.getByText(/PX-R001-S057/)).toBeVisible();

  // Go to Gap Analysis for E001
  await page.goto("/org");
  await expect(page).toHaveURL("/org");
  await page.getByRole("link", { name: "View Gap Analysis" }).first().click();
  await expect(page).toHaveURL(/\/org\/gaps\/[A-Za-z0-9_]+\/R001/);
  await expect(page.getByText(/Career Planning/i)).toBeVisible();
  await expect(page.getByText(/Promotion Readiness:/i)).toBeVisible();
});

test("forgot password flow updates user password and signs in cleanly", async ({ page }) => {
  const email = `reset-${Date.now()}@example.com`;
  await page.goto("/signup");
  await page.getByLabel("Full name").fill("Reset E2E User");
  await page.getByLabel("Email address").fill(email);
  await page.getByLabel("Password (minimum 8 characters)").fill("initialpass123");
  await page.getByLabel("Confirm password").fill("initialpass123");
  await page.getByRole("button", { name: "Create account" }).click();
  await expect(page).toHaveURL("/");

  await page.getByRole("button", { name: "Sign out" }).click();
  await page.goto("/login");
  await page.getByRole("link", { name: "Forgot password?" }).click();
  await expect(page).toHaveURL("/forgot-password");

  await page.getByLabel("Email address").fill(email);
  const resetResponse = page.waitForResponse(response => response.url().endsWith("/api/v1/auth/forgot-password") && response.request().method() === "POST");
  await page.getByRole("button", { name: "Send reset instructions", exact:true }).click();
  await expect(page.getByText(/If an account exists for this email/)).toBeVisible();
  const resetData = await (await resetResponse).json();
  // The isolated E2E server exposes test-delivery links; production keeps tokens out of responses.
  expect(resetData.reset_path).toMatch(/^\/forgot-password\?token=.+/);
  await page.goto(resetData.reset_path);

  await page.getByLabel("New password (minimum 8 characters)").fill("updatedpass789");
  await page.getByLabel("Confirm new password").fill("updatedpass789");
  await page.getByRole("button", { name: "Update password" }).click();
  await expect(page.getByRole("button", { name: "Return to Sign in" })).toBeVisible();

  await page.getByRole("button", { name: "Return to Sign in" }).click();
  await expect(page).toHaveURL("/login");
  await page.getByLabel("Email address").fill(email);
  await page.getByLabel("Password", { exact: true }).fill("initialpass123");
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await expect(page.getByRole("alert").filter({ hasText: /incorrect|invalid|failed/i })).toBeVisible();
  await expect(page).toHaveURL("/login");

  await page.getByLabel("Password", { exact: true }).fill("updatedpass789");
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await expect(page).toHaveURL("/welcome");
  await page.reload();
  await expect(page).toHaveURL("/welcome");
  await expect(page.getByText("Reset E2E User").first()).toBeVisible();
  await expect(page.getByRole("button", { name: "Sign out", exact: true })).toBeVisible();
});

test("interactive tutorial tour guides user through key functionalities with skip option", async ({
  page,
}) => {
  await page.goto("/");

  // Verify Tour button in header
  const tourBtn = page.getByRole("button", { name: /Start tutorial tour/i });
  await expect(tourBtn).toBeVisible();
  await tourBtn.click();

  // Dialog opens showing Step 1 of 8
  const tourDialog = page.getByRole("dialog", { name: /Tutorial Tour/i });
  await expect(tourDialog).toBeVisible();
  await expect(tourDialog.getByText(/Step 1 of 8/i)).toBeVisible();
  await expect(tourDialog.getByText("Welcome to Role Skill Framework (RSF)")).toBeVisible();

  // Advance to Step 2
  await tourDialog.getByRole("button", { name: "Next" }).click();
  await expect(tourDialog.getByText(/Step 2 of 8/i)).toBeVisible();
  await expect(tourDialog.getByText("Your Workspace Sidebar")).toBeVisible();

  // Test Back button returning to Step 1
  await tourDialog.getByRole("button", { name: "Back" }).click();
  await expect(tourDialog.getByText(/Step 1 of 8/i)).toBeVisible();

  // Test Skip button closing the tour cleanly
  await tourDialog.getByRole("button", { name: "Skip", exact: true }).click();
  await expect(tourDialog).not.toBeVisible();

  // Verify re-opening tour and using close (X) skip option
  await tourBtn.click();
  await expect(tourDialog).toBeVisible();
  await page.getByRole("button", { name: "Skip tutorial tour" }).click();
  await expect(tourDialog).not.toBeVisible();
});


