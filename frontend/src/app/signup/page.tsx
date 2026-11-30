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
      subtitle="Join Role Skill Framework to model and master enterprise skills"
    >
      {redirectTo && (
        <div
          role="status"
          className="rounded-lg border border-indigo-500/30 bg-indigo-500/10 px-3.5 py-2.5 text-xs text-[#A5B4FC]"
        >
          <p className="font-semibold">
            {pendingRole
              ? `Your framework for “${pendingRole}” is ready.`
              : "Your Role Skill Framework result is ready."}
          </p>
          <p className="mt-0.5 text-[11px] opacity-90">
            Sign up or{" "}
            <Link href={loginHref} className="font-semibold underline">
              sign in
            </Link>{" "}
            to view the full result screen immediately.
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

      <form onSubmit={handleSubmit} className="space-y-3.5">
        <label className="flex items-center gap-2 text-xs font-semibold text-[#F3F4F6] cursor-pointer select-none">
          <input
            aria-label="Register a new organisation"
            type="checkbox"
            checked={registerOrganisation}
            onChange={(e) => setRegisterOrganisation(e.target.checked)}
            className="rounded border-white/20 bg-[#191D26] text-[#6366F1] focus:ring-[#6366F1]"
          />
          <span>Register a new organisation</span>
          <span className="font-normal text-[#9CA3AF]">(as Administrator)</span>
        </label>

        {registerOrganisation && (
          <div className="space-y-3 rounded-xl border border-white/10 bg-white/[0.03] p-3 text-xs">
            <p className="text-[11px] text-[#9CA3AF]">
              Create your organisation and its initial administrator account.
            </p>
            {[
              { label: "Organisation name", value: companyName, set: setCompanyName },
              { label: "Industry", value: industry, set: setIndustry },
              { label: "Industry domain", value: industryDomain, set: setIndustryDomain },
            ].map((f) => (
              <label key={f.label} className="block text-xs font-medium text-[#F3F4F6]">
                {f.label} <span className="text-[#EF4444]">*</span>
                <input
                  aria-label={f.label}
                  required
                  minLength={2}
                  maxLength={255}
                  className="mt-1 block w-full rounded-lg border border-white/15 bg-[#191D26] p-2 text-sm text-[#F3F4F6] placeholder:text-[#6B7280] focus:border-[#6366F1] focus:outline-none focus:ring-2 focus:ring-[#6366F1]/20"
                  value={f.value}
                  onChange={(e) => f.set(e.target.value)}
                />
              </label>
            ))}
          </div>
        )}

        {!registerOrganisation && (
          <div className="rounded-xl border border-white/10 bg-white/[0.03] p-3 space-y-2">
            <span className="block text-xs font-semibold text-[#F3F4F6]">
              How will you use Role Skill Framework?
            </span>
            <div className="grid grid-cols-2 gap-2 text-xs">
              <button
                type="button"
                onClick={() => setAccountPurpose("fresher")}
                className={`rounded-lg border p-2 text-left transition font-medium cursor-pointer ${
                  accountPurpose === "fresher"
                    ? "border-[#6366F1] bg-[#6366F1]/15 text-[#F3F4F6] ring-1 ring-[#6366F1]"
                    : "border-white/10 bg-[#191D26] text-[#9CA3AF] hover:text-[#F3F4F6]"
                }`}
              >
                <div className="flex items-center gap-1.5 font-bold text-[#F3F4F6]">
                  <GraduationCap className="h-3.5 w-3.5 text-[#A5B4FC]" />
                  <span>Job Seeker</span>
                </div>
                <p className="mt-0.5 text-[10px] text-[#9CA3AF] leading-tight">
                  Entry roles &amp; roadmaps.
                </p>
              </button>
              <button
                type="button"
                onClick={() => setAccountPurpose("employee")}
                className={`rounded-lg border p-2 text-left transition font-medium cursor-pointer ${
                  accountPurpose === "employee"
                    ? "border-[#6366F1] bg-[#6366F1]/15 text-[#F3F4F6] ring-1 ring-[#6366F1]"
                    : "border-white/10 bg-[#191D26] text-[#9CA3AF] hover:text-[#F3F4F6]"
                }`}
              >
                <div className="flex items-center gap-1.5 font-bold text-[#F3F4F6]">
                  <Briefcase className="h-3.5 w-3.5 text-[#A5B4FC]" />
                  <span>Professional</span>
                </div>
                <p className="mt-0.5 text-[10px] text-[#9CA3AF] leading-tight">
                  Corporate competencies.
                </p>
              </button>
            </div>
          </div>
        )}

        <div>
          <label htmlFor="full-name" className="block text-xs font-semibold text-[#F3F4F6] mb-1">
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
            className="w-full rounded-lg border border-white/15 bg-[#191D26] px-3.5 py-2 text-sm text-[#F3F4F6] placeholder:text-[#6B7280] focus:border-[#6366F1] focus:outline-none focus:ring-2 focus:ring-[#6366F1]/20 transition-colors"
          />
        </div>

        <div>
          <label htmlFor="signup-email" className="block text-xs font-semibold text-[#F3F4F6] mb-1">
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
            className="w-full rounded-lg border border-white/15 bg-[#191D26] px-3.5 py-2 text-sm text-[#F3F4F6] placeholder:text-[#6B7280] focus:border-[#6366F1] focus:outline-none focus:ring-2 focus:ring-[#6366F1]/20 transition-colors"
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

        <div>
          <label htmlFor="confirm-password" className="block text-xs font-semibold text-[#F3F4F6] mb-1">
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
            className="w-full rounded-lg border border-white/15 bg-[#191D26] px-3.5 py-2 text-sm text-[#F3F4F6] placeholder:text-[#6B7280] focus:border-[#6366F1] focus:outline-none focus:ring-2 focus:ring-[#6366F1]/20 transition-colors"
          />
        </div>

        <Button
          type="submit"
          variant="primary"
          size="md"
          isLoading={submitting}
          className="w-full mt-3"
        >
          {submitting ? "Creating account…" : "Create account"}
        </Button>
      </form>

      <p className="text-center text-xs text-[#9CA3AF] pt-2">
        Already have an account?{" "}
        <Link href={loginHref} className="font-semibold text-[#A5B4FC] hover:text-white underline underline-offset-2">
          Sign in
        </Link>
      </p>
    </AuthLayout>
  );
}
