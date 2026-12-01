"use client";

import Link from "next/link";
import { useState, useEffect, type FormEvent } from "react";
import { useRouter } from "next/navigation";
import { ArrowRight, KeyRound } from "lucide-react";
import { PasswordStrengthIndicator } from "@/components/lightswind-pro/password-strength";
import { buildAuthRedirectUrl, isSafeAuthRedirect, useAuth } from "@/lib/auth-context";
import { apiFetch } from "@/lib/api";
import { AuthLayout } from "@/components/auth/AuthLayout";
import { Button } from "@/components/ui/Button";

interface DemoAccount {
  email: string;
  role: string;
  role_label: string;
  organisation?: string | null;
  department?: string | null;
  journey?: string | null;
}

function postLoginDestination(user: { role?: string; email?: string } | null | undefined) {
  if (user?.email?.endsWith("@rsf.local")) {
    if (user.role === "platform_admin" || user.role === "super_admin") return "/admin";
    if (user.role === "manager") return "/manager";
    if (user.role === "employee") return "/assessments";
    if (user.role === "hr_admin" || user.role === "org_admin") return "/org";
  }
  return "/welcome";
}

export default function LoginPage() {
  const router = useRouter();
  const { user, login, isLoading: authLoading } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [activeDemoEmail, setActiveDemoEmail] = useState<string | null>(null);
  const [demoAccounts, setDemoAccounts] = useState<DemoAccount[]>([]);
  const [redirectTo, setRedirectTo] = useState<string | null>(null);
  const [pendingRole, setPendingRole] = useState<string | null>(null);

  useEffect(() => {
    if (typeof window === "undefined") return;
    const params = new URLSearchParams(window.location.search);
    const from = params.get("from");
    setRedirectTo(isSafeAuthRedirect(from) ? from : null);
    setPendingRole(params.get("role"));
  }, []);

  useEffect(() => {
    if (!authLoading && user) {
      const params = typeof window !== "undefined" ? new URLSearchParams(window.location.search) : null;
      const from = params?.get("from") ?? null;
      if (isSafeAuthRedirect(from)) {
        router.replace(from);
        return;
      }
      router.replace("/welcome");
    }
  }, [user, authLoading, router]);

  useEffect(() => {
    let mounted = true;
    apiFetch<DemoAccount[]>("/api/v1/auth/demo-accounts")
      .then((data: DemoAccount[]) => {
        if (mounted && Array.isArray(data)) {
          setDemoAccounts(data);
        }
      })
      .catch(() => {
        // demo mode may be disabled or endpoint unavailable
      });
    return () => {
      mounted = false;
    };
  }, []);

  const performLogin = async (loginEmail: string, loginPassword: string) => {
    setError(null);
    setSubmitting(true);
    try {
      const loggedInUser = await login(loginEmail, loginPassword);
      if (typeof window !== "undefined") {
        const isFresherJourney = loginEmail.toLowerCase().includes("fresher");
        const isOrgEmployee = Boolean(loggedInUser?.company_id || loggedInUser?.employee_id || loggedInUser?.role === "employee");
        if (isFresherJourney) {
          localStorage.setItem("rsf_fresher_journey", "true");
        } else if (isOrgEmployee) {
          localStorage.removeItem("rsf_fresher_journey");
        } else {
          localStorage.removeItem("rsf_fresher_journey");
        }
      }
      const params = typeof window !== "undefined" ? new URLSearchParams(window.location.search) : null;
      const from = params?.get("from") ?? null;
      if (isSafeAuthRedirect(from)) {
        router.push(from);
        return;
      }
      router.push("/welcome");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Sign in failed");
    } finally {
      setSubmitting(false);
      setActiveDemoEmail(null);
    }
  };

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setActiveDemoEmail(null);
    await performLogin(email, password);
  };

  const handleDemoClick = async (acct: DemoAccount) => {
    if (acct.journey === "fresher") {
      if (typeof window !== "undefined") {
        localStorage.setItem("rsf_fresher_journey", "true");
      }
    } else {
      if (typeof window !== "undefined") {
        localStorage.removeItem("rsf_fresher_journey");
      }
    }
    setActiveDemoEmail(acct.email);
    setEmail(acct.email);
    setPassword("demo1234");
    await performLogin(acct.email, "demo1234");
  };

  return (
    <AuthLayout
      title="Sign in to RSF"
      subtitle="Access verified workforce frameworks, skill matrices and talent mobility."
    >
      {redirectTo && (
        <div
          role="status"
          className="rounded-xl border border-[var(--rsf-accent-border)]/70 bg-[var(--rsf-accent-soft)] px-3.5 py-2.5 text-xs text-[var(--rsf-text-primary)]"
        >
          <p className="font-semibold">
            {pendingRole
              ? `Sign in to view your framework for “${pendingRole}”.`
              : "Sign in to view your generated framework result."}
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

      <form onSubmit={handleSubmit} className="space-y-4">
        <div className="space-y-1.5">
          <label
            htmlFor="email"
            className="block text-xs font-semibold text-[var(--rsf-text-primary)]"
          >
            Email address
          </label>
          <input
            disabled={submitting}
            id="email"
            type="email"
            required
            autoComplete="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="alex@example.com"
            className="h-10 w-full rounded-[10px] border border-[var(--rsf-border)] bg-white/80 dark:bg-[var(--rsf-muted)] px-3.5 text-sm text-[var(--rsf-text-primary)] placeholder:text-[var(--rsf-text-muted)]/75 shadow-[inset_0_1px_2px_rgba(48,41,37,0.03)] transition-all duration-200 hover:border-[var(--rsf-accent-border)] focus:bg-white/95 dark:focus:bg-[var(--rsf-surface-elevated)] focus:border-[var(--rsf-accent-hover)] focus:outline-none focus:ring-[3px] focus:ring-[var(--rsf-accent-soft)] disabled:cursor-not-allowed disabled:opacity-50"
          />
        </div>

        <div className="space-y-1.5">
          <div className="flex items-center justify-between">
            <label
              htmlFor="login-password"
              className="block text-xs font-semibold text-[var(--rsf-text-primary)]"
            >
              Password
            </label>
            <Link
              href="/forgot-password"
              className="text-xs font-medium text-[var(--rsf-accent-text)] hover:text-[var(--rsf-text-primary)] transition-colors"
            >
              Forgot password?
            </Link>
          </div>
          <PasswordStrengthIndicator
            value={password}
            onChange={setPassword}
            label={null}
            showScore={false}
            showVisibilityToggle={true}
            placeholder="Enter your password"
            inputProps={{
              id: "login-password",
              disabled: submitting,
              required: true,
              autoComplete: "current-password",
            }}
          />
        </div>

        <Button
          type="submit"
          variant="primary"
          size="md"
          isLoading={submitting && !activeDemoEmail}
          aria-label="Sign in"
          className="w-full h-10 mt-1"
        >
          {submitting && !activeDemoEmail ? "Signing in…" : "Sign in"}
        </Button>
      </form>

      <p className="text-center text-xs text-[var(--rsf-text-secondary)] pt-1">
        New to Role Skill Framework?{" "}
        <Link
          href={
            redirectTo
              ? buildAuthRedirectUrl("/signup", redirectTo, pendingRole)
              : "/signup"
          }
          className="font-semibold text-[var(--rsf-accent-text)] hover:text-[var(--rsf-text-primary)] underline decoration-[var(--rsf-accent-border)] underline-offset-4 transition-colors"
        >
          Create an account
        </Link>
      </p>

      {demoAccounts.length > 0 && (
        <div className="mt-5 pt-4 border-t border-[var(--rsf-border)]/70 text-xs">
          <div className="flex items-center justify-between mb-2">
            <span className="inline-flex items-center gap-1.5 font-semibold text-[var(--rsf-text-primary)]">
              <KeyRound className="h-3.5 w-3.5 text-[var(--rsf-accent-text)]" />
              <span>Seeded Demo Personas</span>
            </span>
            <code className="rounded-md border border-[var(--rsf-border)] bg-[var(--rsf-surface-elevated)] px-2 py-0.5 font-mono text-[10px] font-medium text-[var(--rsf-text-secondary)]">
              demo1234
            </code>
          </div>
          <p className="text-[11px] text-[var(--rsf-text-muted)] mb-2.5">
            Select any persona below to sign in immediately.
          </p>
          <div className="max-h-[290px] overflow-y-auto grid grid-cols-2 gap-2 pr-0.5 no-scrollbar">
            {demoAccounts.map((acct) => {
              const displayLabel = acct.organisation
                ? `${acct.organisation} ${acct.role_label}`
                : acct.role_label;
              const isActive = submitting && activeDemoEmail === acct.email;
              return (
                <button
                  key={acct.email}
                  type="button"
                  disabled={submitting}
                  title={`${displayLabel} (${acct.email})`}
                  aria-label={`${displayLabel} ${acct.email} Demo access →`}
                  onClick={() => handleDemoClick(acct)}
                  className="group relative flex flex-col justify-between rounded-xl border border-[var(--rsf-border)]/80 bg-white/60 dark:bg-[var(--rsf-surface-elevated)]/70 px-3 py-2 text-left transition-all duration-200 hover:-translate-y-[1px] hover:border-[var(--rsf-accent-border)] hover:bg-white dark:hover:bg-[var(--rsf-surface-elevated)] hover:shadow-[0_6px_14px_-6px_rgba(48,41,37,0.12)] active:scale-[0.99] cursor-pointer disabled:opacity-50"
                >
                  <div className="flex items-center justify-between gap-1">
                    <span className="font-semibold text-[var(--rsf-text-primary)] group-hover:text-[var(--rsf-accent-text)] truncate text-[11px] leading-tight transition-colors">
                      {displayLabel}
                    </span>
                    <ArrowRight className="h-3 w-3 shrink-0 text-[var(--rsf-accent-text)] opacity-0 -translate-x-1 group-hover:opacity-100 group-hover:translate-x-0 transition-all duration-150" />
                  </div>
                  <div className="mt-0.5 font-mono text-[9.5px] text-[var(--rsf-text-muted)] truncate">
                    {isActive ? "Signing in…" : acct.email}
                  </div>
                </button>
              );
            })}
          </div>
        </div>
      )}
    </AuthLayout>
  );
}
