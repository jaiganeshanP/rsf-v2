# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: auth-password-reset.spec.ts >> Forgot and Reset Password Flow >> 2. Reset Password UI: token in URL updates password successfully and allows sign in
- Location: e2e/auth-password-reset.spec.ts:47:3

# Error details

```
Test timeout of 60000ms exceeded.
```

```
Error: locator.click: Test timeout of 60000ms exceeded.
Call log:
  - waiting for getByRole('link', { name: 'Return to Sign In' })

```

# Page snapshot

```yaml
- generic [active] [ref=e1]:
  - generic [ref=e3]:
    - banner [ref=e4]:
      - generic [ref=e5]:
        - generic [ref=e6]:
          - link "Role Skill Framework" [ref=e7] [cursor=pointer]:
            - /url: /
          - generic [ref=e12]:
            - paragraph [ref=e13]: Role Skill Framework
            - paragraph [ref=e14]: Your skills. Your next step.
        - generic [ref=e15]:
          - button "Start tutorial tour" [ref=e16] [cursor=pointer]:
            - generic [ref=e20]: Tour
          - button "Switch to dark theme" [ref=e21] [cursor=pointer]
          - button "Customize theme" [ref=e24] [cursor=pointer]
          - link "Sign in" [ref=e31] [cursor=pointer]:
            - /url: /login
    - main [ref=e35]:
      - generic [ref=e37]:
        - heading "Password Updated" [level=1] [ref=e39]
        - status [ref=e40]: Password updated successfully. You can now sign in with your new password.
        - generic [ref=e41]:
          - paragraph [ref=e42]: Your password has been updated. You can now sign in with your new password.
          - button "Return to Sign in" [ref=e43] [cursor=pointer]
        - paragraph [ref=e44]:
          - text: Remembered your password?
          - link "Back to Sign In" [ref=e45] [cursor=pointer]:
            - /url: /login
  - alert [ref=e46]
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
  10  |     const res = await request.post("/api/v1/auth/signup", {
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
  49  |     const forgotRes = await request.post("/api/v1/auth/forgot-password", {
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
  72  |     await expect(page.getByText(/Your password has been updated/i)).toBeVisible({ timeout: 10_000 });
  73  | 
  74  |     // Click Return to Sign In link
> 75  |     await page.getByRole("link", { name: "Return to Sign In" }).click();
      |                                                                 ^ Error: locator.click: Test timeout of 60000ms exceeded.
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