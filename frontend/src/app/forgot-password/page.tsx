"use client";

import Link from "next/link";
import { Suspense, useEffect, useRef, useState, type FormEvent } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { PasswordStrengthIndicator } from "@/components/lightswind-pro/password-strength";
import { api } from "@/lib/api";
import { AuthLayout } from "@/components/auth/AuthLayout";
import { Button } from "@/components/ui/Button";

const RESEND_COOLDOWN_SECONDS = 60;

function ForgotPasswordContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const urlToken = searchParams.get("token") ?? "";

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

  const [cooldownSeconds, setCooldownSeconds] = useState(0);
  const cooldownRef = useRef<ReturnType<typeof setInterval> | null>(null);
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

  const titles = {
    request: "Reset Your Password",
    "check-inbox": "Check your email",
    reset: "Set new password",
    done: "Password updated",
  };

  const subtitles = {
    request: "Enter your account email to receive recovery instructions",
    "check-inbox": "Instructions have been dispatched to your mailbox",
    reset: "Create a strong replacement password for your account",
    done: "Your account credentials have been securely updated",
  };

  return (
    <AuthLayout title={titles[phase]} subtitle={subtitles[phase]}>
      {infoMessage && (
        <div
          role="status"
          className="rounded-xl border border-[var(--rsf-success)]/35 bg-[var(--rsf-success-surface)] px-3.5 py-2.5 text-xs text-[var(--rsf-success-text)] font-medium"
        >
          {infoMessage}
        </div>
      )}
      {errorMessage && (
        <div
          role="alert"
          className="rounded-xl border border-[var(--rsf-danger)]/35 bg-[var(--rsf-danger-surface)] px-3.5 py-2.5 text-xs text-[var(--rsf-danger-text)] font-medium"
        >
          {errorMessage}
        </div>
      )}

      {/* Phase: done */}
      {phase === "done" && (
        <div className="space-y-4 text-xs">
          <p className="text-[var(--rsf-text-secondary)] leading-relaxed">
            Your password has been updated. You can now sign in with your new credentials.
          </p>
          <Button
            type="button"
            variant="primary"
            size="md"
            onClick={() => router.push("/login")}
            className="w-full h-10 text-center"
          >
            Return to Sign in
          </Button>
        </div>
      )}

      {/* Phase: request */}
      {phase === "request" && (
        <form onSubmit={handleRequestReset} className="space-y-4">
          <div className="space-y-1.5">
            <label htmlFor="reset-email" className="block text-xs font-semibold text-[var(--rsf-text-primary)]">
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
              className="h-10 w-full rounded-[10px] border border-[var(--rsf-border)] bg-white/80 dark:bg-[var(--rsf-muted)] px-3.5 text-sm text-[var(--rsf-text-primary)] placeholder:text-[var(--rsf-text-muted)]/75 shadow-[inset_0_1px_2px_rgba(48,41,37,0.03)] transition-all duration-200 hover:border-[var(--rsf-accent-border)] focus:bg-white/95 dark:focus:bg-[var(--rsf-surface-elevated)] focus:border-[var(--rsf-accent-hover)] focus:outline-none focus:ring-[3px] focus:ring-[var(--rsf-accent-soft)]"
            />
          </div>
          <Button
            type="submit"
            variant="primary"
            size="md"
            isLoading={submitting}
            className="w-full h-10"
          >
            {submitting ? "Sending…" : "Send reset instructions"}
          </Button>
          <div className="text-center pt-1">
            <Link href="/login" className="text-xs font-medium text-[var(--rsf-text-secondary)] hover:text-[var(--rsf-text-primary)] transition-colors">
              &larr; Back to Sign in
            </Link>
          </div>
        </form>
      )}

      {/* Phase: check-inbox */}
      {phase === "check-inbox" && (
        <div className="space-y-4 text-xs">
          <p className="text-[var(--rsf-text-secondary)] leading-relaxed">
            <strong className="text-[var(--rsf-text-primary)]">If an account exists for this email, you will receive password reset instructions.</strong> Please check your inbox and spam folder.
          </p>
          <div className="flex items-center gap-3">
            <Button
              type="button"
              variant="secondary"
              size="sm"
              disabled={cooldownSeconds > 0 || submitting}
              onClick={handleResend}
            >
              {cooldownSeconds > 0 ? `Resend in ${cooldownSeconds}s` : submitting ? "Sending…" : "Resend instructions"}
            </Button>
            <button
              type="button"
              onClick={() => {
                setPhase("request");
                setErrorMessage(null);
                setInfoMessage(null);
              }}
              className="text-xs font-medium text-[var(--rsf-accent-text)] hover:text-[var(--rsf-text-primary)] hover:underline cursor-pointer transition-colors"
            >
              Change email
            </button>
          </div>
          <div className="border-t border-[var(--rsf-border)]/70 pt-3 text-center">
            <Link href="/login" className="text-xs font-medium text-[var(--rsf-text-secondary)] hover:text-[var(--rsf-text-primary)] transition-colors">
              &larr; Back to Sign in
            </Link>
          </div>
        </div>
      )}

      {/* Phase: reset */}
      {phase === "reset" && (
        <form onSubmit={handleResetPassword} className="space-y-3.5">
          {!urlToken && (
            <div className="space-y-1.5">
              <label htmlFor="token" className="block text-xs font-semibold text-[var(--rsf-text-primary)]">
                Reset Token
              </label>
              <input
                id="token"
                type="text"
                required
                value={token}
                onChange={(e) => setToken(e.target.value)}
                placeholder="Paste token from email"
                className="h-10 w-full rounded-[10px] border border-[var(--rsf-border)] bg-white/80 dark:bg-[var(--rsf-muted)] px-3.5 text-sm font-mono text-[var(--rsf-text-primary)] placeholder:text-[var(--rsf-text-muted)]/75 shadow-[inset_0_1px_2px_rgba(48,41,37,0.03)] transition-all duration-200 hover:border-[var(--rsf-accent-border)] focus:bg-white/95 dark:focus:bg-[var(--rsf-surface-elevated)] focus:border-[var(--rsf-accent-hover)] focus:outline-none focus:ring-[3px] focus:ring-[var(--rsf-accent-soft)]"
              />
            </div>
          )}

          <div>
            <PasswordStrengthIndicator
              value={newPassword}
              onChange={setNewPassword}
              label="New password (minimum 8 characters)"
              showScore={true}
              showVisibilityToggle={true}
              placeholder="Enter new password (min. 8 chars)"
              inputProps={{
                id: "new-password",
                required: true,
                minLength: 8,
                autoComplete: "new-password",
              }}
            />
          </div>

          <div className="space-y-1.5">
            <label htmlFor="confirm-new-password" className="block text-xs font-semibold text-[var(--rsf-text-primary)]">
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
              className="h-10 w-full rounded-[10px] border border-[var(--rsf-border)] bg-white/80 dark:bg-[var(--rsf-muted)] px-3.5 text-sm text-[var(--rsf-text-primary)] placeholder:text-[var(--rsf-text-muted)]/75 shadow-[inset_0_1px_2px_rgba(48,41,37,0.03)] transition-all duration-200 hover:border-[var(--rsf-accent-border)] focus:bg-white/95 dark:focus:bg-[var(--rsf-surface-elevated)] focus:border-[var(--rsf-accent-hover)] focus:outline-none focus:ring-[3px] focus:ring-[var(--rsf-accent-soft)]"
            />
          </div>

          <Button
            type="submit"
            variant="primary"
            size="md"
            isLoading={submitting}
            className="w-full h-10 mt-2"
          >
            {submitting ? "Updating password…" : "Update password"}
          </Button>

          <div className="text-center pt-1">
            <Link href="/login" className="text-xs font-medium text-[var(--rsf-text-secondary)] hover:text-[var(--rsf-text-primary)] transition-colors">
              Cancel and return to Sign in
            </Link>
          </div>
        </form>
      )}
    </AuthLayout>
  );
}

export default function ForgotPasswordPage() {
  return (
    <Suspense
      fallback={
        <div className="mx-auto max-w-md py-12 text-center text-xs text-[#9CA3AF]">
          Loading password reset...
        </div>
      }
    >
      <ForgotPasswordContent />
    </Suspense>
  );
}
