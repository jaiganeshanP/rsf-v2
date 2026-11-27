"use client";

import { Suspense, useEffect, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import Link from "next/link";
import {
  ArrowRight,
  Search,
  BookOpen,
} from "lucide-react";
import { BrandLogo } from "@/components/BrandLogo";
import { useAuth } from "@/lib/auth-context";
import { GreetingBanner } from "@/components/welcome/GreetingBanner";
import { PersonaMetricsGrid } from "@/components/welcome/PersonaMetricsGrid";
import { PersonaQuickActions } from "@/components/welcome/PersonaQuickActions";
import { FresherJourneyView } from "@/components/welcome/FresherJourneyView";
import { PersonaRoleSelector } from "@/components/welcome/PersonaRoleSelector";
import { PersonaHeroVisualizer } from "@/components/welcome/PersonaHeroVisualizer";
import { PersonaSupportingCharts } from "@/components/welcome/PersonaSupportingCharts";
import { PersonaAIInsights } from "@/components/welcome/PersonaAIInsights";
import { PersonaDrilldownGrid } from "@/components/welcome/PersonaDrilldownGrid";
import { useWelcomeMetrics } from "@/components/welcome/useWelcomeMetrics";
import type { PersonaKey } from "@/components/welcome/types";

function WelcomeDashboardContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const { user, isLoading: authLoading } = useAuth();

  // Resolve base persona from database user role
  const getBasePersonaFromRole = (role?: string): PersonaKey => {
    switch (role) {
      case "super_admin":
      case "platform_admin":
      case "admin":
        return "super_admin";
      case "org_admin":
        return "org_admin";
      case "hr_admin":
        return "hr_admin";
      case "dept_head":
        return "dept_head";
      case "manager":
        return "manager";
      case "expert":
        return "expert";
      case "executive":
      case "analyst":
        return "executive";
      case "employee":
      default:
        return "employee";
    }
  };

  const initialRole = getBasePersonaFromRole(user?.role);
  const [activePersona, setActivePersona] = useState<PersonaKey>(initialRole);
  const [isFresherJourney, setIsFresherJourney] = useState(false);

  // Sync with user role when loaded or URL params
  useEffect(() => {
    if (!authLoading && user) {
      // Organization employee check: any user attached to an organization or employee record
      // must NEVER enter the fresher journey under any circumstances.
      const isOrgEmployee = Boolean(user.company_id || user.employee_id || user.role === "employee");

      const paramPersona = searchParams.get("persona") as PersonaKey | null;
      const paramJourney = searchParams.get("journey");

      if (isOrgEmployee) {
        // Enforce employee persona: clear any stale fresher flags immediately
        if (typeof window !== "undefined") {
          localStorage.removeItem("rsf_fresher_journey");
        }
        setIsFresherJourney(false);

        // If explicitly requesting another valid non-fresher persona
        if (paramPersona && paramPersona !== "fresher") {
          setActivePersona(paramPersona);
          return;
        }

        const base = getBasePersonaFromRole(user.role);
        setActivePersona(base);
        return;
      }

      // Non-org fresher journey detection (public fresher accounts only)
      if (paramPersona) {
        setActivePersona(paramPersona);
        setIsFresherJourney(paramPersona === "fresher");
        return;
      }

      if (paramJourney === "fresher") {
        setActivePersona("fresher");
        setIsFresherJourney(true);
        return;
      }

      const storedFresher = typeof window !== "undefined" && localStorage.getItem("rsf_fresher_journey") === "true";
      const isFresherUser =
        user.email?.toLowerCase().includes("fresher") ||
        user.full_name?.toLowerCase().includes("fresher");

      if (storedFresher || isFresherUser) {
        setActivePersona("fresher");
        setIsFresherJourney(true);
      } else {
        const base = getBasePersonaFromRole(user.role);
        setActivePersona(base);
        setIsFresherJourney(false);
      }
    }
  }, [user, authLoading, searchParams]);

  const handleToggleFresherJourney = (enabled: boolean) => {
    // If the user is an organization employee, disallow toggling to fresher journey
    const isOrgEmployee = Boolean(user?.company_id || user?.employee_id || user?.role === "employee");
    if (isOrgEmployee && enabled) {
      setIsFresherJourney(false);
      setActivePersona("employee");
      if (typeof window !== "undefined") {
        localStorage.removeItem("rsf_fresher_journey");
      }
      return;
    }

    setIsFresherJourney(enabled);
    if (enabled) {
      setActivePersona("fresher");
      if (typeof window !== "undefined") {
        localStorage.setItem("rsf_fresher_journey", "true");
      }
    } else {
      setActivePersona("employee");
      if (typeof window !== "undefined") {
        localStorage.removeItem("rsf_fresher_journey");
      }
    }
  };

  const handleSelectPersona = (persona: PersonaKey) => {
    const isOrgEmployee = Boolean(user?.company_id || user?.employee_id || user?.role === "employee");
    if (isOrgEmployee && persona === "fresher") {
      setActivePersona("employee");
      setIsFresherJourney(false);
      return;
    }
    setActivePersona(persona);
    setIsFresherJourney(persona === "fresher");
  };

  const {
    metrics,
    quickActions,
    fresherMilestones,
    heroConfig,
    supportingCharts,
    aiInsights,
    drilldownItems,
    isLoading: metricsLoading,
    isError,
    error,
    isEmpty,
    refetch,
  } = useWelcomeMetrics(activePersona, user);

  // Loading skeleton while resolving auth
  if (authLoading) {
    return (
      <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8 space-y-6">
        <div className="animate-pulse rounded-2xl border border-[#D8C9BE] bg-[#F8F3EE] p-8 dark:border-[#423a35] dark:bg-[#26211e]">
          <div className="h-4 w-32 rounded bg-[#EAE1D9] mb-4 dark:bg-[#302a26]" />
          <div className="h-8 w-64 rounded bg-[#EAE1D9] mb-2 dark:bg-[#302a26]" />
          <div className="h-4 w-96 rounded bg-[#EAE1D9] dark:bg-[#302a26]" />
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="animate-pulse h-32 rounded-2xl bg-[#F8F3EE] border border-[#D8C9BE] dark:bg-[#26211e] dark:border-[#423a35]" />
          ))}
        </div>
      </div>
    );
  }

  // Unauthenticated fallback view
  if (!user) {
    return (
      <div className="mx-auto max-w-4xl px-4 py-12 sm:px-6 text-center">
        <div className="rounded-3xl border border-[#D8C9BE] bg-[#F8F3EE] p-8 sm:p-12 shadow-sm dark:border-[#423a35] dark:bg-[#26211e]">
          <div className="flex justify-center">
            <BrandLogo variant="full" className="w-full max-w-[200px] rounded-xl px-3 py-2 shadow-xs" priority />
          </div>
          <h1 className="mt-5 text-2xl sm:text-3xl font-black text-[#332C2A] dark:text-[#F8F3EE]">
            Role Skill Framework Welcome Hub
          </h1>
          <p className="mt-2 text-sm text-[#665851] dark:text-[#C4B5AA] max-w-lg mx-auto leading-relaxed">
            Please sign in to access your personalized role-specific dashboard, live tenant metrics, and verified skill frameworks.
          </p>

          <div className="mt-6 flex flex-wrap items-center justify-center gap-3">
            <Link
              href="/login"
              className="inline-flex items-center gap-2 rounded-xl bg-[#E6BE8A] hover:bg-[#D4A76C] px-5 py-2.5 text-sm font-bold text-[#302925] shadow-sm transition hover:scale-[1.02] active:scale-[0.98] cursor-pointer"
            >
              <span>Sign In to Dashboard</span>
              <ArrowRight className="h-4 w-4" />
            </Link>
            <Link
              href="/"
              className="inline-flex items-center gap-2 rounded-xl border border-[#D8C9BE] bg-white px-5 py-2.5 text-sm font-semibold text-[#332C2A] hover:bg-[#EAE1D9]/40 dark:bg-[#1c1816] dark:border-[#423a35] dark:text-[#F8F3EE] transition"
            >
              <Search className="h-4 w-4 text-[#C77D57]" />
              <span>Explore Public Roles</span>
            </Link>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-7xl px-4 py-6 sm:px-6 lg:px-8 space-y-7">
      {/* 1. Dynamic Greeting Banner with Real Local Time & Persona Description */}
      <GreetingBanner
        user={user}
        activePersona={activePersona}
        isFresherJourney={isFresherJourney}
        onToggleFresherJourney={handleToggleFresherJourney}
      />

      {/* 2. Persona Switcher / Preview Pill Bar - Only visible to platform super admins */}
      {(user.role === "super_admin" || user.role === "platform_admin") && (
        <PersonaRoleSelector
          currentRole={user.role}
          activePersona={activePersona}
          onSelectPersona={handleSelectPersona}
        />
      )}

      {/* 3. Real Tenant-Scoped Key Metrics (KPIs) */}
      <section aria-label="Tenant Performance Metrics">
        <div className="flex items-center justify-between mb-3 px-1">
          <h2 className="text-base font-bold text-[#332C2A] dark:text-[#F8F3EE]">
            Operational Key Metrics &amp; Benchmarks
          </h2>
          <span className="text-[11px] font-semibold text-[#665851] dark:text-[#C4B5AA]">
            Real-time tenant telemetry
          </span>
        </div>

        <PersonaMetricsGrid
          metrics={metrics}
          isLoading={metricsLoading}
          isError={isError}
          onRetry={refetch}
        />
      </section>

      {/* 4. Prominent Interactive Hero Visualization */}
      {heroConfig && (
        <section aria-label="Hero Capability Visualizer">
          <PersonaHeroVisualizer config={heroConfig} isLoading={metricsLoading} />
        </section>
      )}

      {/* 5. Supporting Analytics & Distribution Charts */}
      {supportingCharts && (
        <section aria-label="Supporting Analytics">
          <PersonaSupportingCharts config={supportingCharts} isLoading={metricsLoading} />
        </section>
      )}

      {/* 6. Fresher Specialized Launchpad (shown when Fresher persona is active) */}
      {activePersona === "fresher" && (
        <section aria-label="Fresher Onboarding Milestones">
          <FresherJourneyView milestones={fresherMilestones} />
        </section>
      )}

      {/* 7. AI Signals, Verified Provenance & Contextual Recommendations */}
      {aiInsights && aiInsights.length > 0 && (
        <section aria-label="AI Signals and Recommendations">
          <PersonaAIInsights insights={aiInsights} isLoading={metricsLoading} />
        </section>
      )}

      {/* 8. Connected Deep-Dive Workspaces & Drill-Downs */}
      {drilldownItems && drilldownItems.length > 0 && (
        <section aria-label="Deep-Dive Workspaces">
          <PersonaDrilldownGrid items={drilldownItems} isLoading={metricsLoading} />
        </section>
      )}

      {/* 9. Role-Specific Direct Workspaces & Actions */}
      <section aria-label="Quick Actions & Workspaces">
        <PersonaQuickActions actions={quickActions} />
      </section>

      {/* 10. Empty State Banner (if tenant has no mapped data) */}
      {isEmpty && !metricsLoading && !isError && (
        <div className="rounded-2xl border border-[#D8C9BE] bg-[#F8F3EE] p-6 text-center dark:border-[#423a35] dark:bg-[#26211e]">
          <div className="mx-auto flex h-10 w-10 items-center justify-center rounded-xl bg-[#EAE1D9] text-[#665851] dark:bg-[#1c1816] dark:text-[#C4B5AA]">
            <BookOpen className="h-5 w-5" />
          </div>
          <h3 className="mt-2 text-sm font-bold text-[#332C2A] dark:text-[#F8F3EE]">
            Welcome to Your New Workspace
          </h3>
          <p className="mt-1 text-xs text-[#665851] dark:text-[#C4B5AA] max-w-md mx-auto">
            Your organization setup is ready. Begin by exploring published job frameworks or importing department job descriptions.
          </p>
          <div className="mt-4 flex items-center justify-center gap-2">
            <Link
              href="/roles"
              className="inline-flex items-center gap-1.5 rounded-xl bg-[#E6BE8A] hover:bg-[#D4A76C] px-3.5 py-1.5 text-xs font-bold text-[#302925] shadow-xs transition"
            >
              <span>Explore Roles</span>
              <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          </div>
        </div>
      )}
    </div>
  );
}

export default function WelcomePage() {
  return (
    <Suspense
      fallback={
        <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
          <div className="animate-pulse rounded-2xl border border-[#D8C9BE] bg-[#F8F3EE] p-8 dark:border-[#423a35] dark:bg-[#26211e]" />
        </div>
      }
    >
      <WelcomeDashboardContent />
    </Suspense>
  );
}
