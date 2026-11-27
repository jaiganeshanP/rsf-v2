import { test, expect, type Page } from "@playwright/test";

test.describe("Forgot and Reset Password Flow", () => {
  const testEmail = `reset.pw.${Date.now()}@rsf.local`;
  const initialPassword = "InitialPass123!";
  const newPassword = "UpdatedSecure456!";

  test.beforeAll(async ({ request }) => {
    // 1. Sign up a test user
    const res = await request.post("/api/v1/auth/signup", {
      data: {
        email: testEmail,
        full_name: "Playwright Password Tester",
        password: initialPassword,
      },
    });
    expect(res.ok()).toBeTruthy();
  });

  test("1. Forgot Password UI: validation, loading state, and generic acknowledgement", async ({ page }) => {
    await page.goto("/forgot-password");

    // Heading verification
    await expect(page.getByRole("heading", { name: "Reset Your Password" })).toBeVisible();

    // Input email
    const emailInput = page.getByLabel("Email address");
    await emailInput.fill(testEmail);

    // Submit request
    const submitBtn = page.getByRole("button", { name: "Send reset instructions" });
    await submitBtn.click();

    // Acknowledgement message must appear with generic wording
    const ack = page.getByText(/If an account exists for this email, you will receive password reset instructions/i);
    await expect(ack).toBeVisible({ timeout: 10_000 });

    // Must clearly instruct to check inbox and spam
    await expect(page.getByText(/check your inbox and spam folder/i).first()).toBeVisible();

    // Must show resend cooldown button
    const resendBtn = page.getByRole("button", { name: /Resend/i });
    await expect(resendBtn).toBeVisible();
    await expect(resendBtn).toBeDisabled(); // initially in cooldown
  });

  test("2. Reset Password UI: token in URL updates password successfully and allows sign in", async ({ page, request }) => {
    // Generate a reset token directly via API
    const forgotRes = await request.post("/api/v1/auth/forgot-password", {
      data: { email: testEmail },
    });
    expect(forgotRes.ok()).toBeTruthy();
    const forgotData = await forgotRes.json();
    const token = forgotData.reset_token;
    expect(token).toBeTruthy();

    // Open reset link with token in URL
    await page.goto(`/forgot-password?token=${token}`);

    // Displays token-reset form
    await expect(page.getByLabel("New password (minimum 8 characters)")).toBeVisible();
    await expect(page.getByLabel("Confirm new password")).toBeVisible();

    // Fill new password
    await page.getByLabel("New password (minimum 8 characters)").fill(newPassword);
    await page.getByLabel("Confirm new password").fill(newPassword);

    // Submit update
    await page.getByRole("button", { name: "Update password" }).click();

    // Shows success confirmation
    await expect(page.getByText(/Your password has been updated/i)).toBeVisible({ timeout: 10_000 });

    await page.getByRole("button", { name: "Return to Sign in" }).click();
    await expect(page).toHaveURL(/\/login/);

    // Old password fails at login
    await page.getByLabel("Email address").fill(testEmail);
    await page.getByLabel("Password", { exact: true }).fill(initialPassword);
    await page.getByRole("button", { name: "Sign in", exact: true }).click();
    await expect(page.getByRole("alert").filter({ hasText: /incorrect|invalid|failed/i })).toBeVisible();

    // New password succeeds at login
    await page.getByLabel("Password", { exact: true }).fill(newPassword);
    await page.getByRole("button", { name: "Sign in", exact: true }).click();
    await expect(page.getByRole("button", { name: "Sign out" })).toBeVisible({ timeout: 10_000 });
  });

  test("3. Expired or Invalid Token displays error and option to request new link", async ({ page }) => {
    // Navigate with a bogus token
    await page.goto("/forgot-password?token=invalid_bogus_token_12345");

    await page.getByLabel("New password (minimum 8 characters)").fill("ValidPass789!");
    await page.getByLabel("Confirm new password").fill("ValidPass789!");
    await page.getByRole("button", { name: "Update password" }).click();

    // Error alert displayed
    await expect(page.getByRole("alert").filter({ hasText: /invalid or has expired/i })).toBeVisible();

    // Can return to requesting a new link
    const requestNewBtn = page.getByRole("button", { name: "Send reset instructions" });
    await expect(requestNewBtn).toBeVisible();
  });
});
