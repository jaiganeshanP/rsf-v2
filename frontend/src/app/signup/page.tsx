"use client";

import Link from "next/link";
import { useEffect, useState, type FormEvent } from "react";
import { useRouter } from "next/navigation";
import {
  PasswordStrengthIndicator,
  type StrengthLevel,
} from "@/components/lightswind-pro/password-strength";
import { BrandLogo } from "@/components/BrandLogo";
import { buildAuthRedirectUrl, isSafeAuthRedirect, useAuth } from "@/lib/auth-context";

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
  const [workJobTitle, setWorkJobTitle] = useState("");
  const [fresherEducation, setFresherEducation] = useState("Recent graduate");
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
    <div className="mx-auto max-w-md py-8">
      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="mb-4 flex justify-center">
          <BrandLogo variant="full" className="w-full max-w-[185px] rounded-xl px-3 py-2 shadow-xs" priority />
        </div>
        <h1 className="text-xl font-bold text-slate-900 dark:text-white">Create your Role Skill Framework account</h1>
        {redirectTo && (
          <div
            role="status"
            className="mt-3 rounded-lg border border-indigo-200 bg-indigo-50 px-3.5 py-2.5 text-xs text-indigo-950 dark:border-indigo-800 dark:bg-indigo-950/50 dark:text-indigo-200"
          >
            <p className="font-semibold">
              {pendingRole
                ? `Your framework for “${pendingRole}” is ready.`
                : "Your Role Skill Framework result is ready."}
            </p>
            <p className="mt-0.5 text-[11px] opacity-90">
              Sign up or{" "}
              <Link href={loginHref} className="font-bold underline">
                sign in
              </Link>{" "}
              to view the full result screen immediately.
            </p>
          </div>
        )}
        <div className="mt-2 rounded-lg border border-slate-200 bg-slate-50 p-2.5 text-[11px] text-slate-600 dark:border-zinc-800 dark:bg-zinc-800/60 dark:text-zinc-300">
          <p className="font-semibold text-slate-800 dark:text-zinc-200">Public Signup Policy:</p>
          <p className="mt-0.5">
            Public signups create individual user accounts (Fresher, Job Seeker, or Employee). Multi-tenant enterprise organizations are provisioned by Platform Administrators or via verified organization registration below.
          </p>
        </div>

        {error && (
          <div
            role="alert"
            className="mt-4 rounded-lg border border-red-200 bg-red-50 p-3 text-xs text-red-800"
          >
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="mt-5 space-y-4">
          <label className="flex items-center gap-2 text-xs font-semibold text-slate-700 dark:text-zinc-300 cursor-pointer">
            <input aria-label="Register a new organisation" type="checkbox" checked={registerOrganisation} onChange={e => setRegisterOrganisation(e.target.checked)}/>
            <span>Register a new organisation</span>
            <span className="font-normal text-slate-500">(as Administrator)</span>
          </label>
          {registerOrganisation && (
            <div className="space-y-3 rounded-xl border border-slate-200 bg-slate-50 p-3.5 dark:border-zinc-800 dark:bg-zinc-850">
              <p className="text-xs text-slate-600 dark:text-zinc-400">
                Create your organisation and its administrator account. Existing organisations use accounts assigned by their administrator.
              </p>
              {[{ label: "Organisation name", value: companyName, set: setCompanyName }, { label: "Industry", value: industry, set: setIndustry }, { label: "Industry domain", value: industryDomain, set: setIndustryDomain }].map(f => (
                <label key={f.label} className="block text-xs font-medium text-slate-700 dark:text-zinc-300">
                  {f.label} <span className="text-rose-500">*</span>
                  <input aria-label={f.label} required minLength={2} maxLength={255} className="mt-1 block w-full rounded-lg border border-slate-300 bg-white p-2 text-slate-900 dark:border-zinc-700 dark:bg-zinc-800 dark:text-white" value={f.value} onChange={e => f.set(e.target.value)} />
                </label>
              ))}
            </div>
          )}

          {!registerOrganisation && (
            <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-3.5 space-y-2 dark:border-zinc-800 dark:bg-zinc-850/50">
              <label className="block text-xs font-bold text-slate-800 dark:text-zinc-200">
                How will you use Role Skill Framework?
              </label>
              <div className="grid grid-cols-2 gap-2 text-xs">
                <button
                  type="button"
                  onClick={() => setAccountPurpose("fresher")}
                  className={`rounded-lg border p-2.5 text-left transition font-semibold cursor-pointer ${
                    accountPurpose === "fresher"
                      ? "border-indigo-600 bg-indigo-50 text-indigo-900 ring-1 ring-indigo-600 dark:bg-indigo-950/50 dark:text-indigo-200"
                      : "border-slate-200 bg-white text-slate-700 hover:border-slate-300 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-300"
                  }`}
                >
                  <div>🎓 Fresher / Job seeker</div>
                  <p className="mt-0.5 text-[10px] font-normal text-slate-500 dark:text-zinc-400 leading-tight">
                    Explore entry roles, self-assess skills, and build learning roadmaps.
                  </p>
                </button>
                <button
                  type="button"
                  onClick={() => setAccountPurpose("employee")}
                  className={`rounded-lg border p-2.5 text-left transition font-semibold cursor-pointer ${
                    accountPurpose === "employee"
                      ? "border-blue-600 bg-blue-50 text-blue-900 ring-1 ring-blue-600 dark:bg-blue-950/50 dark:text-blue-200"
                      : "border-slate-200 bg-white text-slate-700 hover:border-slate-300 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-300"
                  }`}
                >
                  <div>💼 Working Professional</div>
                  <p className="mt-0.5 text-[10px] font-normal text-slate-500 dark:text-zinc-400 leading-tight">
                    Connect your workplace or track verified corporate competencies.
                  </p>
                </button>
              </div>

              {accountPurpose === "employee" && (
                <div className="mt-2 rounded-lg border border-blue-200 bg-blue-50/80 p-2 text-[11px] text-blue-900 dark:border-blue-900/60 dark:bg-blue-950/40 dark:text-blue-300">
                  <strong>Notice:</strong> Selecting Employee indicates intent and does not automatically grant corporate access. Your employer must verify or invite your account.
                </div>
              )}
            </div>
          )}

          <div>
            <label htmlFor="full-name" className="block text-xs font-medium text-slate-700">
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
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-900 focus:border-indigo-600 focus:outline-none focus:ring-2 focus:ring-indigo-600/20"
            />
          </div>

          <div>
            <label htmlFor="signup-email" className="block text-xs font-medium text-slate-700">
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
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-900 focus:border-indigo-600 focus:outline-none focus:ring-2 focus:ring-indigo-600/20"
            />
          </div>

          <PasswordStrengthIndicator
            value={password}
            onChange={setPassword}
            onStrengthChange={setPasswordStrength}
            label="Password (minimum 8 characters)"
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

          <div>
            <label htmlFor="confirm-password" className="block text-xs font-medium text-slate-700">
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
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-900 focus:border-indigo-600 focus:outline-none focus:ring-2 focus:ring-indigo-600/20"
            />
          </div>

          <button
            type="submit"
            disabled={submitting}
            className="w-full rounded-xl bg-[#E6BE8A] hover:bg-[#D4A76C] px-4 py-2.5 text-sm font-bold text-[#302925] shadow-md shadow-[#E6BE8A]/30 transition-all hover:scale-[1.01] active:scale-[0.99] focus:outline-none focus-visible:ring-2 focus-visible:ring-[#E6BE8A] disabled:opacity-60 cursor-pointer"
          >
            {submitting ? "Creating account..." : "Create account"}
          </button>
        </form>

        <p className="mt-4 text-center text-xs text-slate-600">
          Already have an account?{" "}
          <Link href={loginHref} className="font-bold text-[#302925] hover:underline">
            Sign in
          </Link>
        </p>
      </section>
    </div>
  );
}

