"use client";

import Link from "next/link";
import { useState, useEffect, type FormEvent } from "react";
import { useRouter } from "next/navigation";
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
    }
  };

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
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
    setEmail(acct.email);
    setPassword("demo1234");
    await performLogin(acct.email, "demo1234");
  };

  return (
    <AuthLayout
      title="Sign in to RSF"
      subtitle="Access verified workforce frameworks, skill matrices and talent mobility"
    >
      {redirectTo && (
        <div
          role="status"
          className="rounded-lg border border-indigo-500/30 bg-indigo-500/10 px-3.5 py-2.5 text-xs text-[#A5B4FC]"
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
          className="rounded-lg border border-red-500/30 bg-red-500/10 p-3 text-xs text-[#F87171] font-medium"
        >
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label htmlFor="email" className="block text-xs font-semibold text-[#F3F4F6] mb-1.5">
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
            className="w-full rounded-lg border border-white/15 bg-[#191D26] px-3.5 py-2 text-sm text-[#F3F4F6] placeholder:text-[#6B7280] focus:border-[#6366F1] focus:outline-none focus:ring-2 focus:ring-[#6366F1]/20 transition-colors"
          />
        </div>

        <div>
          <div className="flex items-center justify-between mb-1.5">
            <label htmlFor="login-password" className="block text-xs font-semibold text-[#F3F4F6]">
              Password
            </label>
            <Link
              href="/forgot-password"
              className="text-xs font-medium text-[#A5B4FC] hover:underline"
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
          isLoading={submitting}
          aria-label="Sign in"
          className="w-full mt-2"
        >
          {submitting ? "Signing in…" : "Sign in"}
        </Button>
      </form>

      <p className="text-center text-xs text-[#9CA3AF] pt-1">
        New to Role Skill Framework?{" "}
        <Link
          href={
            redirectTo
              ? buildAuthRedirectUrl("/signup", redirectTo, pendingRole)
              : "/signup"
          }
          className="font-semibold text-[#A5B4FC] hover:text-white underline underline-offset-2"
        >
          Create an account
        </Link>
      </p>

      {demoAccounts.length > 0 && (
        <div className="mt-5 rounded-xl border border-white/10 bg-white/[0.03] p-3 text-xs">
          <div className="flex items-center justify-between mb-2">
            <span className="font-semibold text-[#F3F4F6]">
              Seeded Demo Personas
            </span>
            <span className="text-[10px] font-bold text-[#A5B4FC] bg-[#6366F1]/15 border border-[#6366F1]/30 px-2 py-0.5 rounded-full">
              1-Click Auth
            </span>
          </div>
          <p className="text-[11px] text-[#9CA3AF] mb-2.5">
            Click any persona to log in instantly (password: <code className="font-mono text-[#F3F4F6] font-semibold">demo1234</code>):
          </p>
          <div className="max-h-48 overflow-y-auto grid grid-cols-2 gap-1.5 pr-0.5 no-scrollbar">
            {demoAccounts.map((acct) => (
              <button
                key={acct.email}
                type="button"
                disabled={submitting}
                onClick={() => handleDemoClick(acct)}
                className="group rounded-lg border border-white/10 bg-[#191D26] p-2 text-left hover:border-[#6366F1]/50 hover:bg-[#212631] transition-all cursor-pointer disabled:opacity-50"
              >
                <div className="font-semibold text-[#F3F4F6] group-hover:text-[#A5B4FC] truncate text-[11px]">
                  {acct.organisation ? `${acct.organisation} ${acct.role_label}` : acct.role_label}
                </div>
                <div className="font-mono text-[9px] text-[#9CA3AF] truncate">{acct.email}</div>
              </button>
            ))}
          </div>
        </div>
      )}
    </AuthLayout>
  );
}
