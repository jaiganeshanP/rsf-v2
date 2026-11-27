# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: auth-password-reset.spec.ts >> Forgot and Reset Password Flow >> 2. Reset Password UI: token in URL updates password successfully and allows sign in
- Location: e2e/auth-password-reset.spec.ts:47:3

# Error details

```
Error: expect(locator).toBeVisible() failed

Locator: getByText(/Your password has been updated/i)
Expected: visible
Timeout: 10000ms
Error: element(s) not found

Call log:
  - Expect "toBeVisible" getByText(/Your password has been updated/i) with timeout 10000ms
  - waiting for getByText(/Your password has been updated/i)

```

```yaml
- banner:
  - link "Role Skill Framework":
    - /url: /
  - paragraph: Role Skill Framework
  - paragraph: Your skills. Your next step.
  - button "Start tutorial tour": Tour
  - button "Switch to dark theme"
  - button "Customize theme"
  - link "Sign in":
    - /url: /login
- main:
  - heading "Reset Your Password" [level=1]
  - paragraph: Enter your account email address and we'll send reset instructions.
  - alert: This reset link is invalid or has expired. Please request a new one.
  - text: Email address
  - textbox "Email address":
    - /placeholder: you@example.com
  - button "Send reset instructions"
  - paragraph:
    - text: Remembered your password?
    - link "Back to Sign In":
      - /url: /login
- alert
```

# Test source

```ts
  1   | import { test, expect, type Page } from "@playwright/test";
  2   | 
  3   | test.describe("Forgot and Reset Password Flow", () => {
  4   |   const testEmail = `reset.pw.${Date.now()}@rsf.local`;
  5   |   const initialPassword = "InitialPass123!";
  6   |   const newPassword = "UpdatedSecure456!";
  7   | 
  8   |   test.beforeAll(async ({ request }) => {
  9   |     // 1. Sign up a test user
  10  |     const res = await request.post("http://127.0.0.1:8000/api/v1/auth/signup", {
  11  |       data: {
  12  |         email: testEmail,
  13  |         full_name: "Playwright Password Tester",
  14  |         password: initialPassword,
  15  |       },
  16  |     });
  17  |     expect(res.ok()).toBeTruthy();
  18  |   });
  19  | 
  20  |   test("1. Forgot Password UI: validation, loading state, and generic acknowledgement", async ({ page }) => {
  21  |     await page.goto("/forgot-password");
  22  | 
  23  |     // Heading verification
  24  |     await expect(page.getByRole("heading", { name: "Reset Your Password" })).toBeVisible();
  25  | 
  26  |     // Input email
  27  |     const emailInput = page.getByLabel("Email address");
  28  |     await emailInput.fill(testEmail);
  29  | 
  30  |     // Submit request
  31  |     const submitBtn = page.getByRole("button", { name: "Send reset instructions" });
  32  |     await submitBtn.click();
  33  | 
  34  |     // Acknowledgement message must appear with generic wording
  35  |     const ack = page.getByText(/If an account exists for this email, you will receive password reset instructions/i);
  36  |     await expect(ack).toBeVisible({ timeout: 10_000 });
  37  | 
  38  |     // Must clearly instruct to check inbox and spam
  39  |     await expect(page.getByText(/check your inbox and spam folder/i).first()).toBeVisible();
  40  | 
  41  |     // Must show resend cooldown button
  42  |     const resendBtn = page.getByRole("button", { name: /Resend/i });
  43  |     await expect(resendBtn).toBeVisible();
  44  |     await expect(resendBtn).toBeDisabled(); // initially in cooldown
  45  |   });
  46  | 
  47  |   test("2. Reset Password UI: token in URL updates password successfully and allows sign in", async ({ page, request }) => {
  48  |     // Generate a reset token directly via API
  49  |     const forgotRes = await request.post("http://127.0.0.1:8000/api/v1/auth/forgot-password", {
  50  |       data: { email: testEmail },
  51  |     });
  52  |     expect(forgotRes.ok()).toBeTruthy();
  53  |     const forgotData = await forgotRes.json();
  54  |     const token = forgotData.reset_token;
  55  |     expect(token).toBeTruthy();
  56  | 
  57  |     // Open reset link with token in URL
  58  |     await page.goto(`/forgot-password?token=${token}`);
  59  | 
  60  |     // Displays token-reset form
  61  |     await expect(page.getByLabel("New password (minimum 8 characters)")).toBeVisible();
  62  |     await expect(page.getByLabel("Confirm new password")).toBeVisible();
  63  | 
  64  |     // Fill new password
  65  |     await page.getByLabel("New password (minimum 8 characters)").fill(newPassword);
  66  |     await page.getByLabel("Confirm new password").fill(newPassword);
  67  | 
  68  |     // Submit update
  69  |     await page.getByRole("button", { name: "Update password" }).click();
  70  | 
  71  |     // Shows success confirmation
> 72  |     await expect(page.getByText(/Your password has been updated/i)).toBeVisible({ timeout: 10_000 });
      |                                                                     ^ Error: expect(locator).toBeVisible() failed
  73  | 
  74  |     // Click Return to Sign In link
  75  |     await page.getByRole("link", { name: "Return to Sign In" }).click();
  76  |     await expect(page).toHaveURL(/\/login/);
  77  | 
  78  |     // Old password fails at login
  79  |     await page.getByLabel("Email address").fill(testEmail);
  80  |     await page.getByLabel("Password", { exact: true }).fill(initialPassword);
  81  |     await page.getByRole("button", { name: "Sign in", exact: true }).click();
  82  |     await expect(page.getByRole("alert").filter({ hasText: /incorrect|invalid|failed/i })).toBeVisible();
  83  | 
  84  |     // New password succeeds at login
  85  |     await page.getByLabel("Password", { exact: true }).fill(newPassword);
  86  |     await page.getByRole("button", { name: "Sign in", exact: true }).click();
  87  |     await expect(page.getByRole("button", { name: "Sign out" })).toBeVisible({ timeout: 10_000 });
  88  |   });
  89  | 
  90  |   test("3. Expired or Invalid Token displays error and option to request new link", async ({ page }) => {
  91  |     // Navigate with a bogus token
  92  |     await page.goto("/forgot-password?token=invalid_bogus_token_12345");
  93  | 
  94  |     await page.getByLabel("New password (minimum 8 characters)").fill("ValidPass789!");
  95  |     await page.getByLabel("Confirm new password").fill("ValidPass789!");
  96  |     await page.getByRole("button", { name: "Update password" }).click();
  97  | 
  98  |     // Error alert displayed
  99  |     await expect(page.getByRole("alert").filter({ hasText: /invalid or has expired/i })).toBeVisible();
  100 | 
  101 |     // Can return to requesting a new link
  102 |     const requestNewBtn = page.getByRole("button", { name: "Send reset instructions" });
  103 |     await expect(requestNewBtn).toBeVisible();
  104 |   });
  105 | });
  106 | 
```