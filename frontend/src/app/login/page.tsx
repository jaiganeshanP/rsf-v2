"use client";

import Link from "next/link";
import { useState, useEffect, type FormEvent } from "react";
import { useRouter } from "next/navigation";
import { PasswordStrengthIndicator } from "@/components/lightswind-pro/password-strength";
import { BrandLogo } from "@/components/BrandLogo";
import { buildAuthRedirectUrl, isSafeAuthRedirect, useAuth } from "@/lib/auth-context";
import { apiFetch } from "@/lib/api";

interface DemoAccount {
  email: string;
  role: string;
  role_label: string;
  organisation?: string | null;
  department?: string | null;
  journey?: string | null;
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

  // Automatically redirect authenticated users to their requested result or welcome dashboard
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
        const isOrgEmployee = Boolean(loggedInUser?.company_id || loggedInUser?.employee_id || loggedInUser?.role === "employee");
        if (isOrgEmployee) {
          localStorage.removeItem("rsf_fresher_journey");
        } else if (loginEmail.toLowerCase().includes("fresher")) {
          localStorage.setItem("rsf_fresher_journey", "true");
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
      // Lands on personalized post-login welcome dashboard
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
    <div className="mx-auto max-w-md py-10">
      <section className="rounded-2xl border border-slate-200/90 bg-white p-7 shadow-xl shadow-slate-200/50 dark:border-zinc-800 dark:bg-zinc-900 dark:shadow-none">
        <div className="mb-4 flex justify-center">
          <BrandLogo variant="full" className="w-full max-w-[190px] rounded-xl px-3 py-2 shadow-xs" priority />
        </div>
        <div className="mb-4 text-center">
          <h1 className="text-xl font-black tracking-tight text-slate-900 dark:text-white">Sign in to Role Skill</h1>
          <p className="mt-0.5 text-xs text-slate-500 dark:text-zinc-400">
            Access your verified workforce frameworks &amp; skills
          </p>
        </div>

        {redirectTo && (
          <div
            role="status"
            className="mb-4 rounded-xl border border-indigo-200 bg-indigo-50 px-3.5 py-2.5 text-xs text-indigo-950 dark:border-indigo-800 dark:bg-indigo-950/50 dark:text-indigo-200"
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
            className="mt-4 rounded-xl border border-red-200 bg-red-50 p-3 text-xs text-red-800 font-medium"
          >
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="mt-5 space-y-4">
          <div>
            <label htmlFor="email" className="block text-xs font-bold text-slate-700 dark:text-zinc-300">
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
              className="mt-1 w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 placeholder:text-slate-400 focus:border-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-600/20 dark:border-zinc-700 dark:bg-zinc-800 dark:text-white shadow-2xs"
            />
          </div>

          <div>
            <div className="flex items-center justify-between mb-1">
              <label htmlFor="login-password" className="block text-xs font-bold text-slate-700 dark:text-zinc-300">
                Password
              </label>
              <Link
                href="/forgot-password"
                className="text-xs font-semibold text-blue-600 hover:underline dark:text-blue-400"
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

          <button
            type="submit"
            aria-label="Sign in"
            disabled={submitting}
            className="w-full rounded-xl bg-[#E6BE8A] hover:bg-[#D4A76C] px-4 py-2.5 text-sm font-bold text-[#302925] shadow-md shadow-[#E6BE8A]/30 transition-all hover:scale-[1.01] active:scale-[0.99] focus:outline-none focus-visible:ring-2 focus-visible:ring-[#E6BE8A] disabled:opacity-60 cursor-pointer"
          >
            {submitting ? "Signing in..." : "Sign in"}
          </button>
        </form>

        <p className="mt-4 text-center text-xs text-slate-600 dark:text-zinc-400">
          New to Role Skill Framework?{" "}
          <Link
            href={
              redirectTo
                ? buildAuthRedirectUrl("/signup", redirectTo, pendingRole)
                : "/signup"
            }
            className="font-bold text-[#665851] hover:text-[#302925] underline"
          >
            Create an account
          </Link>
        </p>

        {demoAccounts.length > 0 && (
          <div className="mt-5 rounded-2xl border border-[#D8C9BE] bg-[#F8F3EE] p-4 text-xs dark:border-[#423a35] dark:bg-[#26211e]">
            <div className="flex items-center justify-between mb-1">
              <span className="font-bold text-[#302925] dark:text-[#F8F3EE]">
                Seeded Demo Accounts
              </span>
              <span className="text-[10px] font-bold text-[#302925] bg-[#E6BE8A] border border-[#D4A76C] px-2 py-0.5 rounded-full shadow-2xs">
                1-Click Sign In
              </span>
            </div>
            <p className="text-[11px] text-[#665851] dark:text-[#C4B5AA]">
              Click any role to test instant authentication (password: <code className="font-mono text-[#302925] dark:text-[#E6BE8A] font-bold">demo1234</code>).
            </p>
            <div className="mt-3 max-h-60 overflow-y-auto grid grid-cols-2 gap-2 pr-1">
              {demoAccounts.map((acct) => (
                <button
                  key={acct.email}
                  type="button"
                  disabled={submitting}
                  onClick={() => handleDemoClick(acct)}
                  className="group rounded-xl border border-[#D8C9BE] bg-white p-2.5 text-left shadow-2xs hover:border-[#D4A76C] hover:bg-[#E6BE8A]/15 dark:border-[#423a35] dark:bg-[#1c1816] dark:hover:border-[#E6BE8A] dark:hover:bg-[#E6BE8A]/10 transition-all cursor-pointer disabled:opacity-50"
                >
                  <div className="font-bold text-[#302925] dark:text-[#F8F3EE] group-hover:text-[#302925] dark:group-hover:text-[#E6BE8A] truncate">
                    {acct.organisation ? `${acct.organisation} ${acct.role_label}` : acct.role_label}
                  </div>
                  <div className="font-mono text-[10px] text-[#665851] truncate mt-0.5">{acct.email}</div>
                  <div className="mt-1 text-[10px] font-semibold text-[#302925] dark:text-[#E6BE8A] opacity-0 group-hover:opacity-100 transition-opacity flex items-center gap-1">
                    Demo access &rarr;
                  </div>
                </button>
              ))}
            </div>
          </div>
        )}
      </section>
    </div>
  );
}

