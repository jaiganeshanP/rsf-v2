"use client";

import Link from "next/link";
import { Suspense, useEffect, useRef, useState, type FormEvent } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { PasswordStrengthIndicator } from "@/components/lightswind-pro/password-strength";
import { BrandLogo } from "@/components/BrandLogo";
import { api } from "@/lib/api";

const RESEND_COOLDOWN_SECONDS = 60;

function ForgotPasswordContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const urlToken = searchParams.get("token") ?? "";

  // Phase: "request" | "check-inbox" | "reset" | "done"
  const [phase, setPhase] = useState<"request" | "check-inbox" | "reset" | "done">(
    urlToken ? "reset" : "request"
  );

  const [email, setEmail] = useState("");
  const [token, setToken] = useState(urlToken);
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [infoMessage, setInfoMessage] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  // Resend cooldown
  const [cooldownSeconds, setCooldownSeconds] = useState(0);
  const cooldownRef = useRef<ReturnType<typeof setInterval> | null>(null);

  // Duplicate-click prevention
  const inflightRef = useRef(false);

  useEffect(() => {
    if (urlToken) {
      setToken(urlToken);
      setPhase("reset");
    }
  }, [urlToken]);

  const startCooldown = () => {
    setCooldownSeconds(RESEND_COOLDOWN_SECONDS);
    if (cooldownRef.current) clearInterval(cooldownRef.current);
    cooldownRef.current = setInterval(() => {
      setCooldownSeconds((s) => {
        if (s <= 1) {
          clearInterval(cooldownRef.current!);
          return 0;
        }
        return s - 1;
      });
    }, 1000);
  };

  useEffect(() => () => { if (cooldownRef.current) clearInterval(cooldownRef.current); }, []);

  const handleRequestReset = async (e: FormEvent) => {
    e.preventDefault();
    if (inflightRef.current) return;
    inflightRef.current = true;
    setErrorMessage(null);
    setInfoMessage(null);
    setSubmitting(true);
    try {
      await api.forgotPassword({ email: email.trim() });
      setPhase("check-inbox");
      startCooldown();
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Unable to send request";
      if (msg.toLowerCase().includes("429") || msg.toLowerCase().includes("many")) {
        setErrorMessage("Too many requests. Please wait before trying again.");
      } else {
        setErrorMessage("Something went wrong. Please check your connection and try again.");
      }
    } finally {
      setSubmitting(false);
      inflightRef.current = false;
    }
  };

  const handleResend = async () => {
    if (inflightRef.current || cooldownSeconds > 0) return;
    inflightRef.current = true;
    setErrorMessage(null);
    setSubmitting(true);
    try {
      await api.forgotPassword({ email: email.trim() });
      setInfoMessage("If an account exists for this email, instructions have been sent again.");
      startCooldown();
    } catch (err) {
      const msg = err instanceof Error ? err.message : "";
      if (msg.toLowerCase().includes("429") || msg.toLowerCase().includes("many")) {
        setErrorMessage("Too many requests. Please wait a minute before trying again.");
      } else {
        setErrorMessage("Unable to resend. Please try again shortly.");
      }
    } finally {
      setSubmitting(false);
      inflightRef.current = false;
    }
  };

  const handleResetPassword = async (e: FormEvent) => {
    e.preventDefault();
    if (inflightRef.current) return;
    setErrorMessage(null);
    setInfoMessage(null);

    if (newPassword.length < 8) {
      setErrorMessage("New password must be at least 8 characters long.");
      return;
    }
    if (newPassword !== confirmPassword) {
      setErrorMessage("Passwords do not match.");
      return;
    }

    inflightRef.current = true;
    setSubmitting(true);
    try {
      const activeToken = (token || urlToken).trim();
      if (!activeToken) {
        setErrorMessage("Reset token is required.");
        return;
      }
      const res = await api.resetPassword({
        token: activeToken,
        new_password: newPassword,
      });
      setPhase("done");
      setInfoMessage(res.message || "Password updated successfully.");
      setNewPassword("");
      setConfirmPassword("");
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Password reset failed";
      if (
        msg.toLowerCase().includes("expired") ||
        msg.toLowerCase().includes("invalid") ||
        msg.toLowerCase().includes("used")
      ) {
        setErrorMessage(
          "This reset link is invalid or has expired. Please request a new one."
        );
        setPhase("request");
        setToken("");
      } else {
        setErrorMessage(msg);
      }
    } finally {
      setSubmitting(false);
      inflightRef.current = false;
    }
  };

  return (
    <div className="mx-auto max-w-md py-8">
      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm space-y-5">
        <div className="flex justify-center">
          <BrandLogo variant="full" className="w-full max-w-[180px] rounded-xl px-3 py-2 shadow-xs" priority />
        </div>
        <div>
          <h1 className="text-xl font-bold text-slate-900 dark:text-white">
            {phase === "done" ? "Password Updated" : "Reset Your Password"}
          </h1>
          {phase === "request" && (
            <p className="mt-1 text-xs text-slate-600 dark:text-slate-300">
              Enter your account email address and we&apos;ll send reset instructions.
            </p>
          )}
          {phase === "check-inbox" && (
            <p className="mt-1 text-xs text-slate-600 dark:text-slate-300">
              Check your inbox and spam folder for the reset email.
            </p>
          )}
        </div>

        {infoMessage && (
          <div
            role="status"
            className="rounded-lg border border-teal-300 bg-teal-50 p-3 text-xs text-teal-950"
          >
            {infoMessage}
          </div>
        )}
        {errorMessage && (
          <div
            role="alert"
            className="rounded-lg border border-red-200 bg-red-50 p-3 text-xs text-red-800"
          >
            {errorMessage}
          </div>
        )}

        {/* Phase: done */}
        {phase === "done" && (
          <div className="space-y-3 text-xs">
            <p className="text-slate-700 dark:text-slate-200">
              Your password has been updated. You can now sign in with your new password.
            </p>
            <Link
              href="/login"
              role="button"
              className="block text-center w-full rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-600"
            >
              Return to Sign in
            </Link>
          </div>
        )}

        {/* Phase: request */}
        {phase === "request" && (
          <form onSubmit={handleRequestReset} className="space-y-4">
            <div>
              <label htmlFor="reset-email" className="block text-xs font-medium text-slate-700">
                Email address
              </label>
              <input
                id="reset-email"
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@example.com"
                autoComplete="email"
                className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-900 focus:border-indigo-600 focus:outline-none focus:ring-2 focus:ring-indigo-600/20"
              />
            </div>
            <button
              type="submit"
              disabled={submitting}
              className="w-full rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-600 disabled:opacity-60"
            >
              {submitting ? "Sending…" : "Send reset instructions"}
            </button>
          </form>
        )}

        {/* Phase: check-inbox */}
        {phase === "check-inbox" && (
          <div className="space-y-4 text-xs">
            <p className="text-slate-700">
              <strong>If an account exists for this email, you will receive password reset
              instructions.</strong> Please check your inbox and spam folder.
            </p>
            <p className="text-slate-500">
              Didn&apos;t receive it?
            </p>
            <div className="flex items-center gap-3">
              <button
                type="button"
                disabled={cooldownSeconds > 0 || submitting}
                onClick={handleResend}
                className="rounded-lg border border-indigo-300 px-4 py-2 text-xs font-medium text-indigo-700 hover:bg-indigo-50 disabled:opacity-50"
              >
                {cooldownSeconds > 0
                  ? `Resend in ${cooldownSeconds}s`
                  : submitting
                  ? "Sending…"
                  : "Resend instructions"}
              </button>
              <button
                type="button"
                onClick={() => { setPhase("reset"); setErrorMessage(null); setInfoMessage(null); }}
                className="text-slate-500 underline hover:text-slate-700"
              >
                I have a reset link
              </button>
            </div>
          </div>
        )}

        {/* Phase: reset (token entry + password) */}
        {phase === "reset" && (
          <form onSubmit={handleResetPassword} className="space-y-4">
            {!urlToken && (
              <div>
                <label htmlFor="reset-token" className="block text-xs font-medium text-slate-700">
                  Reset Token
                </label>
                <input
                  id="reset-token"
                  type="text"
                  required
                  value={token}
                  onChange={(e) => setToken(e.target.value)}
                  autoComplete="off"
                  className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 font-mono text-xs text-slate-900 focus:border-indigo-600 focus:outline-none"
                />
              </div>
            )}
            <PasswordStrengthIndicator
              value={newPassword}
              onChange={setNewPassword}
              label="New password (minimum 8 characters)"
              showScore={true}
              showScoreNumber={true}
              showVisibilityToggle={true}
              placeholder="Enter new password"
              inputProps={{
                id: "new-password",
                required: true,
                minLength: 8,
                autoComplete: "new-password",
              }}
            />
            <div>
              <label htmlFor="confirm-new-password" className="block text-xs font-medium text-slate-700">
                Confirm new password
              </label>
              <input
                id="confirm-new-password"
                type="password"
                required
                minLength={8}
                autoComplete="new-password"
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-900 focus:border-indigo-600 focus:outline-none"
              />
            </div>
            <button
              type="submit"
              disabled={submitting}
              className="w-full rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-600 disabled:opacity-60"
            >
              {submitting ? "Updating password…" : "Update password"}
            </button>
            <button
              type="button"
              onClick={() => { setPhase("request"); setToken(""); setErrorMessage(null); setInfoMessage(null); }}
              className="w-full text-center text-xs text-slate-500 hover:text-slate-700 underline"
            >
              Request a new reset link
            </button>
          </form>
        )}

        <p className="text-center text-xs text-slate-600">
          Remembered your password?{" "}
          <Link href="/login" className="font-semibold text-indigo-700 hover:underline">
            Back to Sign In
          </Link>
        </p>
      </section>
    </div>
  );
}

export default function ForgotPasswordPage() {
  return (
    <Suspense fallback={<div className="p-8 text-center text-xs text-slate-500">Loading…</div>}>
      <ForgotPasswordContent />
    </Suspense>
  );
}
