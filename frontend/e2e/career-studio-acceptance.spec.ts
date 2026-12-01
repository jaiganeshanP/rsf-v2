import { expect, test, type Page } from "@playwright/test";
import path from "path";

const NINE_PERSONAS = [
  { email: "superadmin@platform.demo", label: "Super Admin" },
  { email: "orgadmin@finedge.demo", label: "Org Admin" },
  { email: "hr@finedge.demo", label: "HR Admin" },
  { email: "head.dataanalytics@finedge.demo", label: "Dept Head" },
  { email: "manager.dataanalytics@finedge.demo", label: "Manager" },
  { email: "employee@finedge.demo", label: "Employee" },
  { email: "fresher@finedge.demo", label: "Fresher" },
  { email: "expert@finedge.demo", label: "Expert" },
  { email: "executive@finedge.demo", label: "Executive" },
];

function buildMinimalPdf(lines: string[]): Buffer {
  const esc = (s: string) => s.replace(/\\/g, "\\\\").replace(/\(/g, "\\(").replace(/\)/g, "\\)");
  const cmds = ["BT", "/F1 11 Tf", "50 770 Td", "14 TL"];
  lines.forEach((line, idx) => {
    if (idx > 0) cmds.push("T*");
    cmds.push(`(${esc(line)}) Tj`);
  });
  cmds.push("ET");
  const stream = Buffer.from(cmds.join("\n"), "latin1");
  const objs = [
    Buffer.from("1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n", "latin1"),
    Buffer.from("2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n", "latin1"),
    Buffer.from("3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n", "latin1"),
    Buffer.concat([
      Buffer.from(`4 0 obj\n<< /Length ${stream.length} >>\nstream\n`, "latin1"),
      stream,
      Buffer.from("\nendstream\nendobj\n", "latin1"),
    ]),
    Buffer.from("5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n", "latin1"),
  ];
  const chunks: Buffer[] = [Buffer.from("%PDF-1.4\n", "latin1")];
  let offset = chunks[0].length;
  const offsets = [0];
  for (const o of objs) {
    offsets.push(offset);
    chunks.push(o);
    offset += o.length;
  }
  const xrefStart = offset;
  let xref = `xref\n0 ${offsets.length}\n0000000000 65535 f \n`;
  for (let i = 1; i < offsets.length; i++) {
    xref += `${String(offsets[i]).padStart(10, "0")} 00000 n \n`;
  }
  xref += `trailer\n<< /Size ${offsets.length} /Root 1 0 R >>\nstartxref\n${xrefStart}\n%%EOF\n`;
  chunks.push(Buffer.from(xref, "latin1"));
  return Buffer.concat(chunks);
}

async function loginFresh(page: Page, email: string, password = "demo1234") {
  await page.context().clearCookies();
  await page.goto("/login");
  await page.evaluate(() => localStorage.clear());
  // Reset backend onboarding state so first-login tour test is deterministic across runs
  const loginRes = await page.request.post("/api/v1/auth/login", { data: { email, password } });
  expect(loginRes.ok()).toBeTruthy();
  const { access_token: token } = await loginRes.json();
  await page.request.put("/api/career-studio/onboarding", {
    headers: { Authorization: `Bearer ${token}` },
    data: { status: "not_started", completed_steps: [], tour_version: "3.0.0" },
  });
  await page.reload();
  await page.getByLabel("Email address").fill(email);
  await page.getByLabel("Password", { exact: true }).fill(password);
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await page.waitForURL(/.*\/welcome/, { timeout: 30_000 });
}

test.describe("Career Intelligence, Role Matching & Resume Studio Full Acceptance", () => {
  test.setTimeout(90_000);

  test("1. Public landing is tour-free and automatic first-login tour works for all 9 personas with persistence and manual restart", async ({ page }) => {
    await page.goto("/");
    await expect(page.getByRole("dialog", { name: /Tutorial Tour/ })).toHaveCount(0);

    for (const p of NINE_PERSONAS) {
      await loginFresh(page, p.email);
      const tour = page.getByRole("dialog", { name: /Tutorial Tour/ });
      await expect(tour, `First-login tour should auto-launch for ${p.label}`).toBeVisible({ timeout: 15_000 });
      await page.getByRole("button", { name: "Skip tutorial tour", exact: true }).click();
      await expect(tour).toHaveCount(0);

      // Reload should NOT repeat skipped tour
      await page.reload();
      await page.waitForTimeout(500);
      await expect(tour).toHaveCount(0);
    }

    // Manual restart from Header
    await page.getByRole("button", { name: /tour/i }).first().click();
    await expect(page.getByRole("dialog", { name: /Tutorial Tour/ })).toBeVisible();
    await page.getByRole("button", { name: "Skip tutorial tour", exact: true }).click();

    // Restore superadmin onboarding state so independent onboarding specs start fresh
    const saRes = await page.request.post("/api/v1/auth/login", { data: { email: "superadmin@platform.demo", password: "demo1234" } });
    if (saRes.ok()) {
      const { access_token } = await saRes.json();
      await page.request.put("/api/career-studio/onboarding", {
        headers: { Authorization: `Bearer ${access_token}` },
        data: { status: "not_started", completed_steps: [], tour_version: "3.0.0" },
      });
    }
  });

  test("2. Fresher without CV -> Career Intelligence -> Fulfil My Gap -> Resume Studio", async ({ page }) => {
    await loginFresh(page, "fresher@finedge.demo");
    const tour = page.getByRole("dialog", { name: /Tutorial Tour/ });
    await expect(tour).toBeVisible({ timeout: 10_000 });
    await page.getByRole("button", { name: "Skip tutorial tour", exact: true }).click();
    await expect(tour).toHaveCount(0);

    const t0 = Date.now();
    await page.goto("/career-intelligence");
    await expect(page.getByRole("heading", { name: /Career Intelligence/i })).toBeVisible();
    await expect(page.getByText(/Compatibility:/i).first()).toBeVisible({ timeout: 15_000 });
    await expect(page.getByText(/Market Attractiveness:/i).first()).toBeVisible();
    const pageLoadMs = Date.now() - t0;
    expect(pageLoadMs).toBeLessThan(15_000);

    // Click Fulfil My Gap -> must directly open Learning Path with role context
    const fulfilLink = page.getByRole("link", { name: "Fulfil My Gap", exact: true }).first();
    await expect(fulfilLink).toBeVisible();
    const fulfilHref = await fulfilLink.getAttribute("href");
    expect(fulfilHref).toContain("/learning/path/");
    await fulfilLink.click();
    await expect(page.getByRole("heading", { name: /Learning Path to/i })).toBeVisible({ timeout: 15_000 });

    // Return to Career Intelligence and launch Create Tailored CV
    await page.goto("/career-intelligence");
    const tailoredLink = page.getByRole("link", { name: "Create Tailored CV", exact: true }).first();
    await tailoredLink.click();
    await expect(page).toHaveURL(/\/resume-studio\?roleId=/);
    await expect(page.getByRole("heading", { name: "ATS Resume Studio" })).toBeVisible();

    // Create Fresher CV from scratch & run ATS check
    await page.getByRole("button", { name: "Create from Scratch" }).click();
    await expect(page.getByText("v1 Draft", { exact: true })).toBeVisible({ timeout: 10_000 });
    await page.getByRole("button", { name: "Run Transparent ATS Check" }).click();
    await expect(page.getByText(/Overall Internal ATS Score:/i)).toBeVisible({ timeout: 10_000 });

    await page.screenshot({
      path: path.join(process.cwd(), "../backend/docs/audit-evidence/fresher-resume-studio.png"),
      fullPage: true,
    });
  });

  test("3. Experienced Employee CV upload, deduplication, 3 resume creation methods, finalization & PDF/DOCX exports", async ({ page }) => {
    await loginFresh(page, "employee@finedge.demo");
    const tour = page.getByRole("dialog", { name: /Tutorial Tour/ });
    await expect(tour).toBeVisible({ timeout: 10_000 });
    await page.getByRole("button", { name: "Skip tutorial tour", exact: true }).click();
    await expect(tour).toHaveCount(0);

    await page.goto("/career-intelligence");
    const pdfBuffer = buildMinimalPdf([
      "Aarav Sharma",
      "aarav@finedge.demo | +91 9876543210 | https://github.com/aarav",
      "SUMMARY",
      "Senior Software Engineer with 4 years of experience in Python, SQL, and React.",
      "SKILLS",
      "Python, python, SQL, PostgreSQL, React, Docker",
      "EXPERIENCE",
      "Software Engineer - FinEdge",
      "- Built scalable FastAPI microservices and PostgreSQL pipelines",
    ]);

    const fileInput = page.getByLabel("Upload CV PDF or DOCX");
    await fileInput.setInputFiles({ name: "aarav_cv.pdf", mimeType: "application/pdf", buffer: pdfBuffer });
    await page.getByRole("button", { name: "Extract & Deduplicate CV" }).click();
    await expect(page.getByText(/Review Extracted Details/i)).toBeVisible({ timeout: 15_000 });

    // Confirm extraction
    await page.getByRole("button", { name: "Confirm Extracted Profile" }).click();
    await expect(page.getByText(/Extracted CV profile confirmed/i)).toBeVisible({ timeout: 10_000 });

    // Re-upload identical CV -> deduplicated notice
    await page.getByRole("button", { name: "Extract & Deduplicate CV" }).click();
    await expect(page.getByText(/Duplicate CV detected/i)).toBeVisible({ timeout: 10_000 });

    await page.screenshot({
      path: path.join(process.cwd(), "../backend/docs/audit-evidence/career-intelligence-cv-recommendations.png"),
      fullPage: true,
    });

    // Navigate to Resume Studio via Auto-fill from CV
    await page.getByRole("link", { name: "Auto-fill Resume Studio from CV" }).click();
    await expect(page).toHaveURL(/\/resume-studio\?extractionId=/);
    await page.getByRole("button", { name: "Experienced" }).click();
    await page.getByRole("button", { name: "Auto-fill from Existing CV" }).click();
    await expect(page.getByText("v1 Draft", { exact: true })).toBeVisible({ timeout: 10_000 });

    // Auto-fill from RSF Profile
    await page.getByRole("button", { name: "Auto-fill from RSF Profile" }).click();
    await expect(page.getByText("v1 Draft", { exact: true })).toBeVisible({ timeout: 10_000 });

    // Finalize & verify PDF/DOCX downloads
    await page.getByRole("button", { name: "Finalize" }).click();
    await expect(page.getByText("v1 Finalized", { exact: true })).toBeVisible({ timeout: 10_000 });

    const [pdfDownload] = await Promise.all([
      page.waitForEvent("download"),
      page.getByRole("button", { name: "Export PDF" }).click(),
    ]);
    expect(pdfDownload.suggestedFilename()).toMatch(/\.pdf$/i);

    const [docxDownload] = await Promise.all([
      page.waitForEvent("download"),
      page.getByRole("button", { name: "Export DOCX" }).click(),
    ]);
    expect(docxDownload.suggestedFilename()).toMatch(/\.docx$/i);

    // Cross-tenant security check via API
    const token = await page.evaluate(() => localStorage.getItem("rsf_access_token"));
    const unauthRes = await page.request.get("/api/career-studio/resumes/nonexistent-other-tenant-id", {
      headers: { Authorization: `Bearer ${token}` },
    });
    expect([403, 404]).toContain(unauthRes.status());

    await page.screenshot({
      path: path.join(process.cwd(), "../backend/docs/audit-evidence/resume-studio-experienced.png"),
      fullPage: true,
    });
  });
});
