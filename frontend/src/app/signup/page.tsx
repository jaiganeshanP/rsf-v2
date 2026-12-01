"use client";

import Link from "next/link";
import { useEffect, useState, type FormEvent } from "react";
import { useRouter } from "next/navigation";
import {
  PasswordStrengthIndicator,
  type StrengthLevel,
} from "@/components/lightswind-pro/password-strength";
import { GraduationCap, Briefcase, Building2 } from "lucide-react";
import { buildAuthRedirectUrl, isSafeAuthRedirect, useAuth } from "@/lib/auth-context";
import { AuthLayout } from "@/components/auth/AuthLayout";
import { Button } from "@/components/ui/Button";

export default function SignupPage() {
  const router = useRouter();
  const { user, isLoading: authLoading, signup } = useAuth();
  const [redirectTo, setRedirectTo] = useState<string | null>(null);
  const [pendingRole, setPendingRole] = useState<string | null>(null);
  const [accountPurpose, setAccountPurpose] = useState<"fresher" | "employee">("fresher");
  const [registerOrganisation, setRegisterOrganisation] = useState(false);
  const [companyName, setCompanyName] = useState("");
  const [industry, setIndustry] = useState("");
  const [industryDomain, setIndustryDomain] = useState("");
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [passwordStrength, setPasswordStrength] = useState<StrengthLevel>("empty");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    if (typeof window === "undefined") return;
    const params = new URLSearchParams(window.location.search);
    const from = params.get("from");
    setRedirectTo(isSafeAuthRedirect(from) ? from : null);
    setPendingRole(params.get("role"));
  }, []);

  useEffect(() => {
    if (!authLoading && user && redirectTo && !submitting) {
      router.replace(redirectTo);
    }
  }, [authLoading, user, redirectTo, submitting, router]);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    if (password.length < 8) {
      setError("Password must be at least 8 characters long.");
      return;
    }
    if (password !== confirmPassword) {
      setError("Passwords do not match.");
      return;
    }
    setSubmitting(true);
    try {
      await signup(
        email,
        fullName,
        password,
        registerOrganisation ? { company_name: companyName, industry, industry_domain: industryDomain } : undefined
      );
      const params = typeof window !== "undefined" ? new URLSearchParams(window.location.search) : null;
      const from = params?.get("from") ?? null;
      const target = isSafeAuthRedirect(from) ? from : redirectTo;
      if (target) {
        router.push(target);
      } else if (registerOrganisation) {
        router.push("/org/manage");
      } else {
        router.push("/");
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Sign up failed");
    } finally {
      setSubmitting(false);
    }
  };

  const loginHref = redirectTo
    ? buildAuthRedirectUrl("/login", redirectTo, pendingRole)
    : "/login";

  return (
    <AuthLayout
      title="Create account"
      subtitle="Join Role Skill Framework to model and govern enterprise skills."
    >
      {redirectTo && (
        <div
          role="status"
          className="rounded-xl border border-[var(--rsf-accent-border)]/70 bg-[var(--rsf-accent-soft)] px-3.5 py-2.5 text-xs text-[var(--rsf-text-primary)]"
        >
          <p className="font-semibold">
            {pendingRole
              ? `Your framework for “${pendingRole}” is ready.`
              : "Your Role Skill Framework result is ready."}
          </p>
          <p className="mt-0.5 text-[11px] text-[var(--rsf-text-secondary)]">
            Sign up or{" "}
            <Link href={loginHref} className="font-semibold text-[var(--rsf-accent-text)] underline underline-offset-2">
              sign in
            </Link>{" "}
            to view the full result screen immediately.
          </p>
        </div>
      )}

      {error && (
        <div
          role="alert"
          className="rounded-xl border border-[var(--rsf-danger)]/35 bg-[var(--rsf-danger-surface)] px-3.5 py-2.5 text-xs text-[var(--rsf-danger-text)] font-medium"
        >
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-3.5">
        <label className="flex items-center gap-2.5 rounded-xl border border-[var(--rsf-border)]/80 bg-[var(--rsf-surface-overlay)]/70 px-3 py-2 text-xs font-semibold text-[var(--rsf-text-primary)] cursor-pointer select-none transition-colors hover:border-[var(--rsf-accent-border)]">
          <input
            aria-label="Register a new organisation"
            type="checkbox"
            checked={registerOrganisation}
            onChange={(e) => setRegisterOrganisation(e.target.checked)}
            className="h-4 w-4 rounded border-[var(--rsf-border)] accent-[var(--rsf-accent-hover)]"
          />
          <Building2 className="h-3.5 w-3.5 text-[var(--rsf-accent-text)] shrink-0" />
          <span>Register a new organisation</span>
          <span className="font-normal text-[var(--rsf-text-muted)]">(as Administrator)</span>
        </label>

        {registerOrganisation && (
          <div className="space-y-3 rounded-xl border border-[var(--rsf-border)]/80 bg-[var(--rsf-surface-overlay)]/60 p-3.5 text-xs">
            <p className="text-[11px] text-[var(--rsf-text-secondary)]">
              Create your organisation and its initial administrator account.
            </p>
            {[
              { label: "Organisation name", value: companyName, set: setCompanyName },
              { label: "Industry", value: industry, set: setIndustry },
              { label: "Industry domain", value: industryDomain, set: setIndustryDomain },
            ].map((f) => (
              <label key={f.label} className="block text-xs font-semibold text-[var(--rsf-text-primary)] space-y-1">
                <span>
                  {f.label} <span className="text-[var(--rsf-danger)]">*</span>
                </span>
                <input
                  aria-label={f.label}
                  required
                  minLength={2}
                  maxLength={255}
                  className="h-10 w-full rounded-[10px] border border-[var(--rsf-border)] bg-white/80 dark:bg-[var(--rsf-muted)] px-3.5 text-sm font-normal text-[var(--rsf-text-primary)] placeholder:text-[var(--rsf-text-muted)]/75 shadow-[inset_0_1px_2px_rgba(48,41,37,0.03)] transition-all duration-200 hover:border-[var(--rsf-accent-border)] focus:bg-white/95 dark:focus:bg-[var(--rsf-surface-elevated)] focus:border-[var(--rsf-accent-hover)] focus:outline-none focus:ring-[3px] focus:ring-[var(--rsf-accent-soft)]"
                  value={f.value}
                  onChange={(e) => f.set(e.target.value)}
                />
              </label>
            ))}
          </div>
        )}

        {!registerOrganisation && (
          <div className="space-y-2">
            <span className="block text-xs font-semibold text-[var(--rsf-text-primary)]">
              How will you use Role Skill Framework?
            </span>
            <div className="grid grid-cols-2 gap-2.5 text-xs">
              <button
                type="button"
                onClick={() => setAccountPurpose("fresher")}
                className={`rounded-xl border p-2.5 text-left transition-all duration-200 cursor-pointer ${
                  accountPurpose === "fresher"
                    ? "border-[var(--rsf-accent-border)] bg-[var(--rsf-accent-soft)] text-[var(--rsf-text-primary)] shadow-[0_2px_8px_-2px_rgba(140,94,53,0.16)]"
                    : "border-[var(--rsf-border)]/80 bg-white/60 dark:bg-[var(--rsf-surface-elevated)]/60 text-[var(--rsf-text-secondary)] hover:border-[var(--rsf-accent-border)] hover:bg-white dark:hover:bg-[var(--rsf-surface-elevated)]"
                }`}
              >
                <div className="flex items-center gap-1.5 font-semibold text-[var(--rsf-text-primary)]">
                  <GraduationCap className="h-3.5 w-3.5 text-[var(--rsf-accent-text)]" />
                  <span>Job Seeker</span>
                </div>
                <p className="mt-0.5 text-[10.5px] text-[var(--rsf-text-muted)] leading-tight">
                  Entry roles &amp; roadmaps.
                </p>
              </button>
              <button
                type="button"
                onClick={() => setAccountPurpose("employee")}
                className={`rounded-xl border p-2.5 text-left transition-all duration-200 cursor-pointer ${
                  accountPurpose === "employee"
                    ? "border-[var(--rsf-accent-border)] bg-[var(--rsf-accent-soft)] text-[var(--rsf-text-primary)] shadow-[0_2px_8px_-2px_rgba(140,94,53,0.16)]"
                    : "border-[var(--rsf-border)]/80 bg-white/60 dark:bg-[var(--rsf-surface-elevated)]/60 text-[var(--rsf-text-secondary)] hover:border-[var(--rsf-accent-border)] hover:bg-white dark:hover:bg-[var(--rsf-surface-elevated)]"
                }`}
              >
                <div className="flex items-center gap-1.5 font-semibold text-[var(--rsf-text-primary)]">
                  <Briefcase className="h-3.5 w-3.5 text-[var(--rsf-accent-text)]" />
                  <span>Professional</span>
                </div>
                <p className="mt-0.5 text-[10.5px] text-[var(--rsf-text-muted)] leading-tight">
                  Corporate competencies.
                </p>
              </button>
            </div>
          </div>
        )}

        <div className="space-y-1.5">
          <label htmlFor="full-name" className="block text-xs font-semibold text-[var(--rsf-text-primary)]">
            Full name
          </label>
          <input
            id="full-name"
            type="text"
            required
            minLength={2}
            autoComplete="name"
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
            placeholder="Alex Doe"
            className="h-10 w-full rounded-[10px] border border-[var(--rsf-border)] bg-white/80 dark:bg-[var(--rsf-muted)] px-3.5 text-sm text-[var(--rsf-text-primary)] placeholder:text-[var(--rsf-text-muted)]/75 shadow-[inset_0_1px_2px_rgba(48,41,37,0.03)] transition-all duration-200 hover:border-[var(--rsf-accent-border)] focus:bg-white/95 dark:focus:bg-[var(--rsf-surface-elevated)] focus:border-[var(--rsf-accent-hover)] focus:outline-none focus:ring-[3px] focus:ring-[var(--rsf-accent-soft)]"
          />
        </div>

        <div className="space-y-1.5">
          <label htmlFor="signup-email" className="block text-xs font-semibold text-[var(--rsf-text-primary)]">
            Email address
          </label>
          <input
            id="signup-email"
            type="email"
            required
            autoComplete="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="alex@example.com"
            className="h-10 w-full rounded-[10px] border border-[var(--rsf-border)] bg-white/80 dark:bg-[var(--rsf-muted)] px-3.5 text-sm text-[var(--rsf-text-primary)] placeholder:text-[var(--rsf-text-muted)]/75 shadow-[inset_0_1px_2px_rgba(48,41,37,0.03)] transition-all duration-200 hover:border-[var(--rsf-accent-border)] focus:bg-white/95 dark:focus:bg-[var(--rsf-surface-elevated)] focus:border-[var(--rsf-accent-hover)] focus:outline-none focus:ring-[3px] focus:ring-[var(--rsf-accent-soft)]"
          />
        </div>

        <PasswordStrengthIndicator
          value={password}
          onChange={setPassword}
          onStrengthChange={setPasswordStrength}
          label="Password (min. 8 characters)"
          showScore={true}
          showScoreNumber={true}
          showVisibilityToggle={true}
          placeholder="Create a strong password"
          inputProps={{
            id: "signup-password",
            required: true,
            minLength: 8,
            autoComplete: "new-password",
            "aria-describedby": "signup-strength-status",
          }}
        />
        <span id="signup-strength-status" className="sr-only">
          Password strength: {passwordStrength}
        </span>

        <div className="space-y-1.5">
          <label htmlFor="confirm-password" className="block text-xs font-semibold text-[var(--rsf-text-primary)]">
            Confirm password
          </label>
          <input
            id="confirm-password"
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
          {submitting ? "Creating account…" : "Create account"}
        </Button>
      </form>

      <p className="text-center text-xs text-[var(--rsf-text-secondary)] pt-1">
        Already have an account?{" "}
        <Link
          href={loginHref}
          className="font-semibold text-[var(--rsf-accent-text)] hover:text-[var(--rsf-text-primary)] underline decoration-[var(--rsf-accent-border)] underline-offset-4 transition-colors"
        >
          Sign in
        </Link>
      </p>
    </AuthLayout>
  );
}
