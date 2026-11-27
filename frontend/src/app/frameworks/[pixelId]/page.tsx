"use client";

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useEffect, useMemo, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { api, getAuthToken } from "@/lib/api";
import { expandSearchTerms, matchesExpandedTerms } from "@/lib/search-synonyms";
import { classifySkillNature } from "@/lib/skill-classification";
import { BookOpen, GitCompare, Info, Lock, Users, BarChart3, Building2, Briefcase, TrendingUp, Sparkles, GitBranch, ArrowUpRight, ShieldCheck } from "lucide-react";
import { CareerPlanningRoadmap } from "@/components/CareerPlanningRoadmap";
import { ProficiencyBadgeTooltip } from "@/components/ProficiencyBadgeTooltip";
import { buildAuthRedirectUrl, useAuth } from "@/lib/auth-context";
import { MarketCandlestickTerminal, type CandlestickItem } from "@/components/MarketCandlestickTerminal";

interface ProficiencyDetail {
  level: number;
  name: string;
  tagline: string;
  autonomy: string;
  description: string;
  pillClasses: string;
  activeRing: string;
  accentBg: string;
  accentText: string;
}

const PROFICIENCY_LEVELS_MAP: Record<number, ProficiencyDetail> = {
  1: {
    level: 1,
    name: "Awareness",
    tagline: "Basic Conceptual Knowledge",
    autonomy: "Guided / Supervised",
    description: "Knows definitions, fundamental syntax, and purpose. Works under direct supervision following step-by-step guidance.",
    pillClasses: "border-slate-300 bg-slate-100 text-slate-800 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200",
    activeRing: "ring-2 ring-slate-500",
    accentBg: "bg-slate-600",
    accentText: "text-slate-700 dark:text-slate-300",
  },
  2: {
    level: 2,
    name: "Foundational",
    tagline: "Working Operational Knowledge",
    autonomy: "Guided Routine Tasks",
    description: "Performs simple tasks and standard procedures with guidance; recognises when assistance is required.",
    pillClasses: "border-blue-300 bg-blue-100 text-blue-900 dark:border-blue-800 dark:bg-blue-950/80 dark:text-blue-300",
    activeRing: "ring-2 ring-blue-500",
    accentBg: "bg-blue-600",
    accentText: "text-blue-700 dark:text-blue-300",
  },
  3: {
    level: 3,
    name: "Competent",
    tagline: "Full Applied Mastery (Core Standard)",
    autonomy: "Fully Autonomous",
    description: "Thorough end-to-end task execution. Adapts methods to non-standard scenarios, conducts root cause diagnostics autonomously.",
    pillClasses: "border-emerald-300 bg-emerald-100 text-emerald-900 dark:border-emerald-800 dark:bg-emerald-950/80 dark:text-emerald-300",
    activeRing: "ring-2 ring-emerald-500",
    accentBg: "bg-emerald-600",
    accentText: "text-emerald-700 dark:text-emerald-300",
  },
  4: {
    level: 4,
    name: "Advanced",
    tagline: "Deep Technical & Design Mastery",
    autonomy: "Technical Lead / Specialist",
    description: "Handles multi-system complexity, designs architectures, mentors junior colleagues, and optimizes workflow pipelines.",
    pillClasses: "border-indigo-300 bg-indigo-100 text-indigo-900 dark:border-indigo-800 dark:bg-indigo-950/80 dark:text-indigo-300",
    activeRing: "ring-2 ring-indigo-500",
    accentBg: "bg-indigo-600",
    accentText: "text-indigo-700 dark:text-indigo-300",
  },
  5: {
    level: 5,
    name: "Expert",
    tagline: "Authoritative Industry Expert",
    autonomy: "Strategic Authority",
    description: "Sets organizational standards, guides enterprise technology decisions, and drives industry-level innovation.",
    pillClasses: "border-purple-300 bg-purple-100 text-purple-900 dark:border-purple-800 dark:bg-purple-950/80 dark:text-purple-300",
    activeRing: "ring-2 ring-purple-500",
    accentBg: "bg-purple-600",
    accentText: "text-purple-700 dark:text-purple-300",
  },
};

const STANDARD_PROFICIENCY_LEVELS = [
  { level: 1, name: "Awareness" },
  { level: 2, name: "Foundational" },
  { level: 3, name: "Competent" },
  { level: 4, name: "Advanced" },
  { level: 5, name: "Expert" },
];

function getRowProficiency(row: { required_proficiency?: number | null; required_level?: string | null }): {
  level: number;
  name: string;
} {
  let lvl = 2;
  if (typeof row.required_proficiency === "number" && !isNaN(row.required_proficiency)) {
    lvl = row.required_proficiency;
  } else if (row.required_level) {
    const raw = String(row.required_level).trim().toLowerCase();
    if (raw === "foundation" || raw === "foundational" || raw === "awareness" || raw === "basic" || raw === "1" || raw === "l1") {
      lvl = 1;
    } else if (raw === "foundational" ||
    raw === "proficiency" || raw === "proficient" || raw === "working" || raw === "operational" || raw === "2" || raw === "l2") {
      lvl = 2;
    } else if (raw === "competent" || raw === "competence" || raw === "3" || raw === "l3") {
      lvl = 3;
    } else if (raw === "advance" || raw === "advanced" || raw === "4" || raw === "l4") {
      lvl = 4;
    } else if (raw === "expert" || raw === "mastery" || raw === "5" || raw === "l5") {
      lvl = 5;
    }
  }
  const clamped = Math.max(1, Math.min(5, lvl));
  const name = PROFICIENCY_LEVELS_MAP[clamped]?.name ?? "Proficiency";
  return { level: clamped, name };
}

export default function FrameworkResultPage() {
  const [exportError,setExportError] = useState("");
  async function downloadFramework(id:string,format:"csv"|"json") {
    try {const r=await fetch(api.exportUrl(id,format),{headers:{Authorization:`Bearer ${getAuthToken()}`}});if(!r.ok)throw new Error("Export denied or unavailable");const url=URL.createObjectURL(await r.blob());const link=document.createElement("a");link.href=url;link.download=`${id}.${format}`;link.click();URL.revokeObjectURL(url);}catch(e){setExportError((e as Error).message);}
  }

  const params = useParams<{ pixelId: string }>();
  const pixelId = params?.pixelId || "";
  const router = useRouter();
  const { user, hasPermission, isLoading: authLoading } = useAuth();

  const canPublish = Boolean(user && (user.role === "hr_admin" || user.role === "super_admin" || hasPermission("mapping:approve")));
  const canPropose = Boolean(user && (user.role === "hr_admin" || user.role === "expert" || hasPermission("mapping:propose")));
  const isSupportReadOnly = Boolean(hasPermission("support:framework_read") || hasPermission("support:read"));
  const canAccessWorkspace = Boolean(!user || canPublish || canPropose || isSupportReadOnly);



  const isEmployeeRole = user?.role === "employee";
  const [viewPerspective, setViewPerspective] = useState<"admin" | "employee">("employee");

  useEffect(() => {
    if (isEmployeeRole) {
      setViewPerspective("employee");
    }
  }, [isEmployeeRole]);

  const isEmployeeView = viewPerspective === "employee";

  const [skillQuery, setSkillQuery] = useState("");
  const [skillTypeFilter, setSkillTypeFilter] = useState("");
  const [categoryFilter, setCategoryFilter] = useState("");
  const [levelFilter, setLevelFilter] = useState("");
  const [trendFilter, setTrendFilter] = useState("");
  const [originFilter, setOriginFilter] = useState("");
  const [natureFilter, setNatureFilter] = useState<string>("");
  const [showProficiencyGuide, setShowProficiencyGuide] = useState(false);
  const [careerPlanningSkillIds, setCareerPlanningSkillIds] = useState<string[]>([]);
  const [showDiffModal, setShowDiffModal] = useState(false);
  const [showDraftModal, setShowDraftModal] = useState(false);
  const [isPublishing, setIsPublishing] = useState(false);
  const [draftSkillName, setDraftSkillName] = useState("");
  const [draftProficiency, setDraftProficiency] = useState(3);
  const [draftAction, setDraftAction] = useState<"add" | "remove" | "modify">("add");

  const [pendingRole, setPendingRole] = useState<string | null>(null);

  useEffect(() => {
    if (typeof window === "undefined") return;
    setPendingRole(new URLSearchParams(window.location.search).get("role"));
  }, []);

  const query = useQuery({
    queryKey: ["generated-framework", pixelId],
    queryFn: () => api.getFramework(pixelId),
    enabled: Boolean(pixelId && !authLoading && user),
    staleTime: 5 * 60 * 1000,
  });

  const diffQuery = useQuery({
    queryKey: ["framework-diff", pixelId],
    queryFn: () => api.getFrameworkDiff(pixelId),
    enabled: Boolean(pixelId && !authLoading && user),
    staleTime: 5 * 60 * 1000,
  });

  const categories = useMemo(() => {
    const rows = query.data?.framework ?? [];
    return Array.from(new Set(rows.map((r) => r.skill_category))).sort();
  }, [query.data?.framework]);

  const levels = useMemo(() => STANDARD_PROFICIENCY_LEVELS, []);

  const trends = useMemo(() => {
    const rows = query.data?.framework ?? [];
    const base = ["Current", "Emerging", "Declining"];
    const merged = new Set([...base, ...rows.map((r) => r.skill_trend)]);
    return Array.from(merged);
  }, [query.data?.framework]);

  const filteredRows = useMemo(() => {
    const rows = query.data?.framework ?? [];
    const termGroups = expandSearchTerms(skillQuery);
    return rows.filter((row) => {
      if (
        termGroups.length > 0 &&
        !matchesExpandedTerms(
          [row.skill_name, row.skill_category, row.pixel_id, row.skill_id, row.role_name, row.domain, row.industry],
          termGroups,
        )
      ) {
        return false;
      }
      if (skillTypeFilter && row.skill_type !== skillTypeFilter) return false;
      if (categoryFilter && row.skill_category !== categoryFilter) return false;
      if (levelFilter) {
        const { level: rowLvl, name: rowLevelName } = getRowProficiency(row);
        const target = levelFilter.toLowerCase().trim();
        const cleanedTarget = target.replace(/\s*\(\d+\)\s*$/, "").trim();
        const numMatch = cleanedTarget.match(/\b(?:l)?([1-5])\b/);
        const targetLvl = numMatch ? parseInt(numMatch[1], 10) : null;

        const matchesName =
          rowLevelName.toLowerCase() === cleanedTarget ||
          cleanedTarget.includes(rowLevelName.toLowerCase()) ||
          rowLevelName.toLowerCase().includes(cleanedTarget);
        const matchesNum =
          targetLvl !== null
            ? rowLvl === targetLvl
            : String(rowLvl) === cleanedTarget || `l${rowLvl}` === cleanedTarget;
        const rawLower = (row.required_level || "").toLowerCase().trim();
        const matchesRaw =
          rawLower === cleanedTarget ||
          (rawLower ? cleanedTarget.includes(rawLower) || rawLower.includes(cleanedTarget) : false);

        if (!matchesName && !matchesNum && !matchesRaw) return false;
      }
      if (trendFilter && row.skill_trend !== trendFilter) return false;
      if (originFilter && row.origin !== originFilter) return false;
      if (natureFilter) {
        const c = classifySkillNature(row.skill_name, row.skill_category, row.definition || "", row.skill_type || "");
        if (c.nature !== natureFilter) return false;
      }
      if (
        careerPlanningSkillIds.length > 0 &&
        !careerPlanningSkillIds.includes(row.skill_id)
      ) {
        return false;
      }
      return true;
    });
  }, [
    query.data?.framework,
    skillQuery,
    skillTypeFilter,
    categoryFilter,
    levelFilter,
    trendFilter,
    originFilter,
    natureFilter,
    careerPlanningSkillIds,
  ]);

  const natureCounts = useMemo(() => {
    const rows = query.data?.framework ?? [];
    let practices = 0;
    let tools = 0;
    let found = 0;
    for (const r of rows) {
      const nat = classifySkillNature(r.skill_name, r.skill_category, r.definition || "", r.skill_type || "").nature;
      if (nat === "Practice") practices++;
      else if (nat === "Tool") tools++;
      else found++;
    }
    return { practices, tools, found, total: rows.length };
  }, [query.data?.framework]);

  const allSkillsCandlestickData = useMemo<CandlestickItem[]>(() => {
    const rows = query.data?.framework ?? [];
    const totalJDs = query.data?.evidence?.unique_postings ?? 0;
    // Only construct candlestick visualization if there is sufficient verified market evidence
    if (!totalJDs || totalJDs < 30) {
      return [];
    }

    const validRows = rows.filter(
      (r) =>
        r.period_one_share != null &&
        r.period_two_share != null &&
        r.skill_trend &&
        r.skill_trend !== "Insufficient data"
    );

    return validRows.map((r, idx) => {
      const p1 = r.period_one_share!;
      const p2 = r.period_two_share!;
      const freq = r.market_frequency ?? r.trend_ratio ?? p2;

      const delta = Math.round((p2 - p1) * 10) / 10;
      const isBull = delta >= 0;

      const high = Math.max(p1, p2, freq);
      const low = Math.min(p1, p2, freq);
      const volume = r.mentions ?? 0;

      const validTrend = r.skill_trend as "Growing" | "Emerging" | "Stable" | "Declining";

      return {
        id: r.pixel_id || `${r.skill_id}-${idx}`,
        name: r.skill_name,
        category: r.skill_category,
        type: r.skill_type ?? "Role-Specific",
        open: p1,
        high,
        low,
        close: p2,
        volume,
        trend: validTrend,
        isBullish: isBull,
        delta,
        confidence: r.confidence_score ?? undefined,
      };
    });
  }, [query.data?.framework, query.data?.evidence?.unique_postings]);

  if (authLoading || (user && query.isLoading)) {
    return (
      <div
        role="status"
        className="rounded-xl border border-slate-200 bg-white p-8 text-center text-sm text-slate-600"
      >
        Loading generated role skill framework…
      </div>
    );
  }

  if (!authLoading && !user) {
    const currentPath = `/frameworks/${encodeURIComponent(pixelId)}`;
    const signupHref = buildAuthRedirectUrl("/signup", currentPath, pendingRole);
    const loginHref = buildAuthRedirectUrl("/login", currentPath, pendingRole);

    return (
      <div className="mx-auto max-w-xl py-10">
        <section
          role="region"
          aria-label="Sign up required to view framework"
          className="rounded-2xl border border-slate-200/90 bg-white p-8 shadow-xl dark:border-zinc-800 dark:bg-zinc-900 text-center space-y-5"
        >
          <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-indigo-50 text-indigo-600 dark:bg-indigo-950/60 dark:text-indigo-300">
            <Lock className="h-5 w-5" />
          </div>
          <div className="space-y-2">
            <h1 className="text-xl font-bold text-slate-900 dark:text-white">
              {pendingRole
                ? `Sign up to view the “${pendingRole}” framework`
                : "Sign up to view your Role Skill Framework"}
            </h1>
            <p className="text-xs text-slate-600 dark:text-zinc-400 leading-relaxed">
              Create a free account or sign in to view the generated competency matrix, required proficiency levels, market signals, and export tools.
            </p>
          </div>
          <div className="flex flex-wrap items-center justify-center gap-3 pt-1">
            <Link
              href={signupHref}
              className="inline-flex items-center justify-center rounded-xl bg-[#E6BE8A] hover:bg-[#D4A76C] px-5 py-2.5 text-sm font-bold text-[#302925] shadow-md shadow-[#E6BE8A]/30 transition-all hover:scale-[1.02] active:scale-[0.98]"
            >
              Create account to view result
            </Link>
            <Link
              href={loginHref}
              className="inline-flex items-center justify-center rounded-xl border border-slate-300 bg-white px-5 py-2.5 text-sm font-semibold text-slate-800 hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 dark:hover:bg-zinc-700 transition"
            >
              Sign in
            </Link>
          </div>
          <div>
            <Link
              href="/"
              className="text-xs font-medium text-indigo-700 hover:underline dark:text-indigo-400"
            >
              ← Back to Role Search
            </Link>
          </div>
        </section>
      </div>
    );
  }

  if (query.isError || !query.data || !query.data.role_summary) {
    return (
      <div role="alert" className="rounded-xl border border-red-200 bg-red-50 p-6 text-sm text-red-900">
        <p className="font-semibold">Unable to load framework {pixelId}</p>
        <p className="mt-1 text-xs">
          {query.error instanceof Error ? query.error.message : "Framework record not found."}
        </p>
        <Link
          href="/"
          className="mt-3 inline-block rounded-md bg-indigo-600 px-3 py-1.5 text-xs font-medium text-white hover:bg-indigo-700"
        >
          Back to Role Search
        </Link>
      </div>
    );
  }

  const { role_summary: summary, framework, evidence, validation, framework_pixel_id } =
    query.data;

  const hasTableFilters = Boolean(
    skillQuery ||
      skillTypeFilter ||
      categoryFilter ||
      levelFilter ||
      trendFilter ||
      originFilter ||
      natureFilter ||
      careerPlanningSkillIds.length > 0,
  );
  const hasEvidenceMetrics = framework.some(
    (r) =>
      (r.confidence_score !== null && r.confidence_score !== undefined) ||
      (r.market_frequency !== null && r.market_frequency !== undefined),
  );



  return (
    <div className="space-y-6">
      {isSupportReadOnly && (
        <div className="rounded-xl border border-sky-300 bg-sky-50 p-4 text-xs font-medium text-sky-900 dark:border-sky-800 dark:bg-sky-950/60 dark:text-sky-200">
          <strong>Support Read-Only Mode:</strong> Framework inspection enabled. Draft proposals and publication are restricted.
        </div>
      )}
      {(query.data.source_mode === "llm_fallback" || query.data.source_mode === "hybrid") && (
        <div role="status" className="rounded-lg border border-amber-300 bg-amber-50 p-4 text-sm text-amber-950 dark:border-amber-700 dark:bg-amber-950/40 dark:text-amber-200">
          <strong>Framework draft</strong>
          <p>Suggested competencies and proficiency levels require review before publication.</p>
          {validation?.codes?.includes("insufficient_evidence") && (
            <p>No verified role-specific market evidence was found. These competencies are unverified proposals for HR/Admin review.</p>
          )}
        </div>
      )}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <Link
          href="/"
          className="text-xs font-medium text-indigo-700 hover:underline focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-600 rounded dark:text-indigo-400"
        >
          ← Search another role
        </Link>

        {exportError&&<p role="alert">{exportError}</p>}
        {framework_pixel_id && (
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => {
                diffQuery.refetch();
                setShowDiffModal(true);
              }}
              className="rounded-lg border border-indigo-300 bg-indigo-50 px-3 py-1.5 text-xs font-semibold text-indigo-700 hover:bg-indigo-100 transition inline-flex items-center gap-1.5"
            >
              <GitCompare className="h-3.5 w-3.5" />
              Review Draft Diff
            </button>
            {canPropose && !isSupportReadOnly && (
              <button
                type="button"
                onClick={() => setShowDraftModal(true)}
                className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 transition"
              >
                Propose Draft Change
              </button>
            )}
            {/* Context-Preserving Action Hub for Published Frameworks */}
            <Link
              href={`/mobility?role=${encodeURIComponent(summary.role_name)}&role_id=${encodeURIComponent(summary.canonical_role_id || "")}&action=talent_match`}
              className="rounded-lg border border-indigo-200 bg-indigo-50 px-3 py-1.5 text-xs font-semibold text-indigo-700 hover:bg-indigo-100 transition inline-flex items-center gap-1.5 dark:bg-indigo-950/80 dark:border-indigo-800 dark:text-indigo-300"
              title="Find internal talent matching this verified role framework"
            >
              <Users className="h-3.5 w-3.5" /> Find Talent
            </Link>
            <Link
              href={`/org?role=${encodeURIComponent(summary.role_name)}&role_id=${encodeURIComponent(summary.canonical_role_id || "")}&view=gaps`}
              className="rounded-lg border border-sky-200 bg-sky-50 px-3 py-1.5 text-xs font-semibold text-sky-700 hover:bg-sky-100 transition inline-flex items-center gap-1.5 dark:bg-sky-950/80 dark:border-sky-800 dark:text-sky-300"
              title="Analyze workforce skill gaps for this role"
            >
              <BarChart3 className="h-3.5 w-3.5" /> Skill Gaps
            </Link>
            <Link
              href={`/intelligence?role=${encodeURIComponent(summary.role_name)}&view=capabilities`}
              className="rounded-lg border border-teal-200 bg-teal-50 px-3 py-1.5 text-xs font-semibold text-teal-700 hover:bg-teal-100 transition inline-flex items-center gap-1.5 dark:bg-teal-950/80 dark:border-teal-800 dark:text-teal-300"
              title="Review department capabilities and coverage"
            >
              <Building2 className="h-3.5 w-3.5" /> Capabilities
            </Link>
            <Link
              href={`/planning?role=${encodeURIComponent(summary.role_name)}&role_id=${encodeURIComponent(summary.canonical_role_id || "")}&action=add_demand`}
              className="rounded-lg border border-purple-200 bg-purple-50 px-3 py-1.5 text-xs font-semibold text-purple-700 hover:bg-purple-100 transition inline-flex items-center gap-1.5 dark:bg-purple-950/80 dark:border-purple-800 dark:text-purple-300"
              title="Add this role directly to a strategic workforce planning scenario"
            >
              <TrendingUp className="h-3.5 w-3.5" /> Workforce Plan
            </Link>
            <Link
              href={`/evolution?role=${encodeURIComponent(summary.role_name)}`}
              className="rounded-lg border border-amber-200 bg-amber-50 px-3 py-1.5 text-xs font-semibold text-amber-700 hover:bg-amber-100 transition inline-flex items-center gap-1.5 dark:bg-amber-950/80 dark:border-amber-800 dark:text-amber-300"
              title="Review skill evolution and market demand signals"
            >
              <Sparkles className="h-3.5 w-3.5" /> Evolution
            </Link>
            <Link
              href={`/planning?role=${encodeURIComponent(summary.role_name)}&role_id=${encodeURIComponent(summary.canonical_role_id || "")}&action=create_ijp`}
              className="rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-1.5 text-xs font-semibold text-emerald-700 hover:bg-emerald-100 transition inline-flex items-center gap-1.5 dark:bg-emerald-950/80 dark:border-emerald-800 dark:text-emerald-300"
              title="Create an Internal Job Posting (IJP) when authorized workforce demand exists"
            >
              <Briefcase className="h-3.5 w-3.5" /> Create IJP
            </Link>
            <button
              type="button" onClick={()=>downloadFramework(framework_pixel_id,"csv")}
              className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-800 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200 dark:hover:bg-slate-700 transition"
            >
              Export CSV
            </button>
            <button
              type="button" onClick={()=>downloadFramework(framework_pixel_id,"json")}
              className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-800 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200 dark:hover:bg-slate-700 transition"
            >
              Export JSON
            </button>
          </div>
        )}
      </div>

      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <div className="flex flex-wrap items-center gap-3">
          <h1 className="text-2xl sm:text-3xl font-bold tracking-tight text-slate-900 dark:text-white">
            {summary.display_title || (summary.abbreviation ? `${summary.role_name} (${summary.abbreviation})` : summary.role_name)}
          </h1>
          {summary.canonical_role_id && (user?.role === "super_admin" || user?.role === "platform_admin") && (
            <span className="inline-flex items-center gap-1 rounded-full border border-purple-300 bg-purple-50 px-3 py-0.5 text-xs font-bold text-purple-800 dark:border-purple-800 dark:bg-purple-950/80 dark:text-purple-300">
              Taxonomy: {summary.canonical_role_id}
            </span>
          )}
          {summary.original_query && summary.original_query.toLowerCase() !== summary.role_name.toLowerCase() && (
            <span className="text-xs text-slate-500 dark:text-slate-400">
              (Search query: &ldquo;{summary.original_query}&rdquo;)
            </span>
          )}
          {validation?.assumptions?.some((a) => a.startsWith("Normalized role title")) && (
            <span
              title={validation.assumptions.find((a) => a.startsWith("Normalized role title"))}
              className="inline-flex items-center gap-1 rounded-full border border-emerald-300 bg-emerald-50 px-2.5 py-0.5 text-xs font-semibold text-emerald-800 dark:border-emerald-800 dark:bg-emerald-950/80 dark:text-emerald-300"
            >
              ✓ Title Auto-Corrected
            </span>
          )}
        </div>
        <div className="mt-3 flex flex-wrap items-center gap-2 text-xs text-slate-600 dark:text-slate-400">
          {summary.canonical_role_id && (user?.role === "super_admin" || user?.role === "platform_admin") && (
            <span className="rounded-md bg-purple-50 px-2 py-0.5 font-mono text-[11px] font-semibold text-purple-700 dark:bg-purple-950/60 dark:text-purple-300">
              Canonical ID: {summary.canonical_role_id}
            </span>
          )}
          {summary.pathway_type && <span className="rounded-md bg-slate-100 px-2 py-0.5 font-medium text-slate-700 dark:bg-slate-800 dark:text-slate-300">Career Track: {summary.pathway_type}</span>}
          <span className="rounded-md bg-slate-100 px-2 py-0.5 font-medium text-slate-700 dark:bg-slate-800 dark:text-slate-300">
            Domain: {summary.domain}
          </span>
          <span className="rounded-md bg-slate-100 px-2 py-0.5 font-medium text-slate-700 dark:bg-slate-800 dark:text-slate-300">
            Industry: {summary.industry}
          </span>
          {summary.seniority && (
            <span className="rounded-md bg-indigo-50 px-2 py-0.5 font-semibold text-indigo-700 dark:bg-indigo-950/60 dark:text-indigo-300">
              Seniority: {summary.seniority}
            </span>
          )}
          {summary.experience_level && (
            <span className="rounded-md bg-emerald-50 px-2 py-0.5 font-semibold text-emerald-700 dark:bg-emerald-950/60 dark:text-emerald-300">
              Experience Level: {summary.experience_level}
            </span>
          )}
        </div>
      </section>

      <CareerPlanningRoadmap
        rows={framework}
        roleName={summary.role_name}
        domain={summary.domain}
        currentExperienceLevel={summary.experience_level ?? "Experienced"}
        currentSeniority={summary.seniority ?? ""}
        onFilterSkills={(ids) => {
          setCareerPlanningSkillIds((prev) =>
            prev.length === ids.length && prev.every((id, idx) => id === ids[idx]) ? [] : ids,
          );
        }}
      />

      <section
        aria-label="Filter framework table"
        className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900"
      >
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-6">
          <div>
            <label htmlFor="tbl-search" className="block text-xs font-medium text-slate-700 dark:text-slate-300">
              Filter Skill / Pixel ID
            </label>
            <input
              id="tbl-search"
              type="search"
              value={skillQuery}
              onChange={(e) => setSkillQuery(e.target.value)}
              placeholder="e.g. SQL, k8s, PX-R001"
              className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs text-slate-900 focus:border-indigo-600 focus:outline-none dark:border-slate-700 dark:bg-slate-800 dark:text-slate-100"
            />
          </div>

          <div>
            <label htmlFor="tbl-skill-type" className="block text-xs font-medium text-slate-700 dark:text-slate-300">
              Skill Type
            </label>
            <select
              id="tbl-skill-type"
              value={skillTypeFilter}
              onChange={(e) => setSkillTypeFilter(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs text-slate-900 focus:border-indigo-600 focus:outline-none dark:border-slate-700 dark:bg-slate-800 dark:text-slate-100"
            >
              <option value="">All types</option>
              <option value="Common Foundational">Common Foundational</option>
              <option value="Role-Specific">Role-Specific</option>
            </select>
          </div>

          <div>
            <label htmlFor="tbl-category" className="block text-xs font-medium text-slate-700 dark:text-slate-300">
              Skill Category
            </label>
            <select
              id="tbl-category"
              value={categoryFilter}
              onChange={(e) => setCategoryFilter(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs text-slate-900 focus:border-indigo-600 focus:outline-none dark:border-slate-700 dark:bg-slate-800 dark:text-slate-100"
            >
              <option value="">All categories</option>
              {categories.map((cat) => (
                <option key={cat} value={cat}>
                  {cat}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label htmlFor="tbl-level" className="block text-xs font-medium text-slate-700 dark:text-slate-300">
              Required Level
            </label>
            <select
              id="tbl-level"
              value={levelFilter}
              onChange={(e) => setLevelFilter(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs text-slate-900 focus:border-indigo-600 focus:outline-none dark:border-slate-700 dark:bg-slate-800 dark:text-slate-100"
            >
              <option value="">All levels</option>
              {levels.map((lvl) => {
                const count = (query.data?.framework ?? []).filter(
                  (r) => getRowProficiency(r).level === lvl.level
                ).length;
                return (
                  <option key={lvl.level} value={lvl.name}>
                    L{lvl.level} · {lvl.name} ({count})
                  </option>
                );
              })}
            </select>
            <div className="mt-1.5 flex items-center gap-1">
              {[1, 2, 3, 4, 5].map((lvl) => {
                const info = PROFICIENCY_LEVELS_MAP[lvl];
                const active = levelFilter === info.name;
                const count = (query.data?.framework ?? []).filter(
                  (r) => getRowProficiency(r).level === lvl
                ).length;
                return (
                  <button
                    key={lvl}
                    type="button"
                    aria-label={`Filter by Level ${lvl} ${info.name}: ${count} skill(s)`}
                    onClick={() => setLevelFilter((prev) => (prev === info.name ? "" : info.name))}
                    className={`rounded px-1.5 py-0.5 font-mono text-[10px] font-semibold transition cursor-pointer flex items-center gap-1 ${
                      active
                        ? "bg-indigo-600 text-white shadow-xs scale-105"
                        : count > 0
                          ? "bg-slate-100 text-slate-700 hover:bg-slate-200 dark:bg-slate-800 dark:text-slate-300 dark:hover:bg-slate-700"
                          : "bg-slate-50 text-slate-400 opacity-60 dark:bg-slate-800/50 dark:text-slate-600"
                    }`}
                  >
                    <span>L{lvl}</span>
                    <span className="text-[9px] opacity-75">({count})</span>
                  </button>
                );
              })}
            </div>
          </div>

          <div>
            <label htmlFor="tbl-trend" className="block text-xs font-medium text-slate-700 dark:text-slate-300">
              Skill Trend
            </label>
            <select
              id="tbl-trend"
              value={trendFilter}
              onChange={(e) => setTrendFilter(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs text-slate-900 focus:border-indigo-600 focus:outline-none dark:border-slate-700 dark:bg-slate-800 dark:text-slate-100"
            >
              <option value="">All trends</option>
              {trends.map((t) => (
                <option key={t} value={t}>
                  {t}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label htmlFor="tbl-origin" className="block text-xs font-medium text-slate-700 dark:text-slate-300">
              Source
            </label>
            <select
              id="tbl-origin"
              value={originFilter}
              onChange={(e) => setOriginFilter(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs text-slate-900 focus:border-indigo-600 focus:outline-none dark:border-slate-700 dark:bg-slate-800 dark:text-slate-100"
            >
              <option value="">All sources</option>
              <option value="knowledge_base">KB Verified</option>
              <option value="llm_suggested">Draft suggestions</option>
            </select>
          </div>
        </div>

        <div className="mt-3 flex flex-wrap items-center justify-between gap-2 text-xs text-slate-600 dark:text-slate-400">
          <div className="flex flex-wrap items-center gap-2">
            <span>
              Showing {filteredRows.length} of {framework.length} skills
            </span>
            {careerPlanningSkillIds.length > 0 && (
              <span className="inline-flex items-center gap-1 rounded-full border border-indigo-200 bg-indigo-50 px-2.5 py-0.5 text-[11px] font-semibold text-indigo-800 dark:border-indigo-800 dark:bg-indigo-950 dark:text-indigo-300">
                <span>Filtered to {careerPlanningSkillIds.length} Career Promotion Skills</span>
                <button
                  type="button"
                  onClick={() => setCareerPlanningSkillIds([])}
                  className="ml-1 text-indigo-600 hover:text-indigo-900 dark:text-indigo-400 dark:hover:text-indigo-200"
                  aria-label="Clear career planning skill filter"
                >
                  ✕
                </button>
              </span>
            )}
          </div>
          {hasTableFilters && (
            <button
              type="button"
              onClick={() => {
                setSkillQuery("");
                setSkillTypeFilter("");
                setCategoryFilter("");
                setLevelFilter("");
                setTrendFilter("");
                setOriginFilter("");
                setNatureFilter("");
                setCareerPlanningSkillIds([]);
              }}
              className="font-medium text-indigo-700 hover:underline dark:text-indigo-400"
            >
              Clear table filters
            </button>
          )}
        </div>
      </section>

      <section className="rounded-xl border border-slate-200 bg-white shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <div className="border-b border-slate-200 px-5 py-3 flex flex-wrap items-center justify-between gap-2 dark:border-slate-800">
          <div className="flex flex-wrap items-center gap-3">
            <h2 className="text-sm font-semibold text-slate-900 dark:text-white">
              Standardized Role Skill Framework
            </h2>
            <span className="rounded-full border border-slate-200 bg-slate-100 px-2.5 py-0.5 text-[11px] font-medium text-slate-700 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-300">
              {filteredRows.length} {filteredRows.length === 1 ? "skill" : "skills"}
            </span>
          </div>
          <div className="flex flex-wrap items-center gap-2 text-xs">
            <span className="font-semibold text-slate-700 dark:text-slate-300">Proficiency Scale:</span>
            {[1, 2, 3, 4, 5].map((lvl) => {
              const info = PROFICIENCY_LEVELS_MAP[lvl];
              const isSelected = levelFilter === info.name;
              const matchingCount = (query.data?.framework ?? []).filter(
                (r) => getRowProficiency(r).level === lvl
              ).length;
              return (
                <div key={lvl} className="group/scale relative">
                  <button
                    type="button"
                    onClick={() => setLevelFilter((prev) => (prev === info.name ? "" : info.name))}
                    aria-label={`Filter by Level ${lvl} ${info.name}`}
                    className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-[11px] font-semibold transition hover:scale-105 hover:shadow-xs cursor-pointer ${
                      info.pillClasses
                    } ${isSelected ? `${info.activeRing} shadow-sm font-bold` : matchingCount === 0 ? "opacity-60 hover:opacity-100" : "opacity-95 hover:opacity-100"}`}
                  >
                    <span className="font-mono text-[10px] font-bold">L{lvl}</span>
                    <span>{info.name}</span>
                    <span
                      className={`rounded-full px-1.5 py-0.2 font-mono text-[9px] font-bold ${
                        isSelected
                          ? "bg-slate-900 text-white dark:bg-white dark:text-slate-900"
                          : matchingCount > 0
                            ? "bg-slate-200/90 text-slate-800 dark:bg-slate-700 dark:text-slate-200"
                            : "bg-slate-200/50 text-slate-400 dark:bg-slate-800 dark:text-slate-500"
                      }`}
                    >
                      {matchingCount}
                    </span>
                  </button>

                  {/* Rich hover card popup positioned downward into open space */}
                  <div className="pointer-events-none absolute top-full left-0 z-50 mt-2 opacity-0 transition-all duration-150 group-hover/scale:opacity-100 group-hover/scale:translate-y-0 -translate-y-1 w-72 rounded-xl border border-slate-200 bg-white p-3 text-left shadow-2xl dark:border-slate-700 dark:bg-slate-900">
                    <div className="flex items-center justify-between border-b border-slate-100 pb-1.5 dark:border-slate-800">
                      <span className={`font-bold text-xs ${info.accentText}`}>
                        Level {lvl} · {info.name}
                      </span>
                      <span className="rounded bg-slate-100 px-1.5 py-0.2 font-mono text-[9px] font-bold text-slate-700 dark:bg-slate-800 dark:text-slate-300">
                        {lvl} / 5
                      </span>
                    </div>
                    <p className="mt-1.5 text-[11px] font-semibold text-slate-900 dark:text-white leading-tight">
                      {info.tagline}
                    </p>
                    <p className="mt-1 text-[10px] leading-relaxed text-slate-600 dark:text-slate-400">
                      {info.description}
                    </p>
                    <div className="mt-2 flex items-center justify-between text-[10px] text-slate-500 dark:text-slate-400 pt-1.5 border-t border-slate-100 dark:border-slate-800">
                      <span><strong>Autonomy:</strong> {info.autonomy}</span>
                      <span className="text-indigo-600 dark:text-indigo-400 font-semibold">Click to filter</span>
                    </div>
                  </div>
                </div>
              );
            })}
            <button
              type="button"
              onClick={() => setShowProficiencyGuide((prev) => !prev)}
              title="Toggle detailed Role Skill Knowledge Level Guide and proficiency scale definitions"
              className="ml-1 inline-flex items-center gap-1.5 rounded-lg border border-indigo-200 bg-white px-2.5 py-0.5 text-[11px] font-semibold text-indigo-700 transition hover:bg-indigo-50 hover:border-indigo-300 dark:border-indigo-800 dark:bg-slate-800 dark:text-indigo-300 dark:hover:bg-indigo-950 cursor-pointer"
            >
              <Info className="h-3.5 w-3.5" />
              <span>{showProficiencyGuide ? "Hide Guide" : "Proficiency Guide"}</span>
            </button>
          </div>
        </div>

        {/* Expandable Knowledge & Proficiency Level Reference Matrix */}
        {showProficiencyGuide && (
          <div className="border-b border-indigo-100 bg-gradient-to-r from-indigo-50/60 via-purple-50/40 to-slate-50 p-4 dark:border-slate-800 dark:from-slate-900 dark:to-slate-950">
            <div className="flex items-center justify-between">
              <h3 className="text-xs font-bold text-indigo-950 dark:text-white flex items-center gap-1.5">
                <BookOpen className="h-4 w-4 text-indigo-600 dark:text-indigo-400" /> Role Skill Knowledge Levels &amp; Proficiency Definitions (1–5)
              </h3>
              <span className="text-[11px] text-slate-500 dark:text-slate-400">
                Calibrated per role seniority &amp; industry benchmarks
              </span>
            </div>
            <div className="mt-3 grid grid-cols-1 gap-2.5 sm:grid-cols-2 lg:grid-cols-5 text-xs">
              <div className="rsf-card-lift rounded-lg border border-slate-200 bg-white p-3 shadow-2xs dark:border-slate-800 dark:bg-slate-900">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-slate-900 dark:text-white">Level 1 · Foundation</span>
                  <span className="rounded bg-slate-100 px-1.5 py-0.5 font-mono text-[10px] font-bold text-slate-700 dark:bg-slate-800 dark:text-slate-300">1 / 5</span>
                </div>
                <p className="mt-1 text-[11px] font-semibold text-slate-700 dark:text-slate-300">Basic Conceptual Knowledge</p>
                <p className="mt-1 text-[10px] leading-relaxed text-slate-600 dark:text-slate-400">
                  Knows definitions, fundamental syntax, and purpose. Works under direct supervision following step-by-step guidance.
                </p>
                <div className="mt-2 text-[10px] text-slate-500 dark:text-slate-500 font-medium">Autonomy: Guided / Supervised</div>
              </div>

              <div className="rsf-card-lift rounded-lg border border-blue-200 bg-white p-3 shadow-2xs dark:border-blue-900 dark:bg-slate-900">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-blue-900 dark:text-blue-300">Level 2 · Proficiency</span>
                  <span className="rounded bg-blue-100 px-1.5 py-0.5 font-mono text-[10px] font-bold text-blue-800 dark:bg-blue-900/60 dark:text-blue-200">2 / 5</span>
                </div>
                <p className="mt-1 text-[11px] font-semibold text-blue-800 dark:text-blue-300">Working Operational Knowledge</p>
                <p className="mt-1 text-[10px] leading-relaxed text-slate-600 dark:text-slate-400">
                  Applies practical knowledge to execute routine tasks and standard procedures independently. Solves common errors.
                </p>
                <div className="mt-2 text-[10px] text-blue-600 dark:text-blue-400 font-medium">Autonomy: Guided Routine Tasks</div>
              </div>

              <div className="rsf-card-lift rounded-lg border border-emerald-200 bg-white p-3 shadow-2xs dark:border-emerald-900 dark:bg-slate-900">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-emerald-900 dark:text-emerald-300">Level 3 · Competent</span>
                  <span className="rounded bg-emerald-100 px-1.5 py-0.5 font-mono text-[10px] font-bold text-emerald-800 dark:bg-emerald-900/60 dark:text-emerald-200">3 / 5</span>
                </div>
                <p className="mt-1 text-[11px] font-semibold text-emerald-800 dark:text-emerald-300">Full Applied Mastery (Core Standard)</p>
                <p className="mt-1 text-[10px] leading-relaxed text-slate-600 dark:text-slate-400">
                  Thorough end-to-end task execution. Adapts methods to non-standard scenarios, conducts root cause diagnostics autonomously.
                </p>
                <div className="mt-2 text-[10px] text-emerald-700 dark:text-emerald-400 font-medium">Autonomy: Fully Autonomous</div>
              </div>

              <div className="rsf-card-lift rounded-lg border border-indigo-200 bg-white p-3 shadow-2xs dark:border-indigo-900 dark:bg-slate-900">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-indigo-900 dark:text-indigo-300">Level 4 · Advance</span>
                  <span className="rounded bg-indigo-100 px-1.5 py-0.5 font-mono text-[10px] font-bold text-indigo-800 dark:bg-indigo-900/60 dark:text-indigo-200">4 / 5</span>
                </div>
                <p className="mt-1 text-[11px] font-semibold text-indigo-800 dark:text-indigo-300">Deep Technical &amp; Design Mastery</p>
                <p className="mt-1 text-[10px] leading-relaxed text-slate-600 dark:text-slate-400">
                  Handles multi-system complexity, designs architectures, mentors junior colleagues, and optimizes workflow pipelines.
                </p>
                <div className="mt-2 text-[10px] text-indigo-700 dark:text-indigo-400 font-medium">Autonomy: Technical Lead / Specialist</div>
              </div>

              <div className="rsf-card-lift rounded-lg border border-purple-200 bg-white p-3 shadow-2xs dark:border-purple-900 dark:bg-slate-900">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-purple-900 dark:text-purple-300">Level 5 · Expert</span>
                  <span className="rounded bg-purple-100 px-1.5 py-0.5 font-mono text-[10px] font-bold text-purple-800 dark:bg-purple-900/60 dark:text-purple-200">5 / 5</span>
                </div>
                <p className="mt-1 text-[11px] font-semibold text-purple-800 dark:text-purple-300">Authoritative Industry Expert</p>
                <p className="mt-1 text-[10px] leading-relaxed text-slate-600 dark:text-slate-400">
                  Sets organizational standards, guides enterprise technology decisions, and drives industry-level innovation.
                </p>
                <div className="mt-2 text-[10px] text-purple-700 dark:text-purple-400 font-medium">Autonomy: Strategic Authority</div>
              </div>
            </div>
          </div>
        )}

        {/* Role Perspective Switcher: Restricts internal governance columns for employees */}
        <div className="mb-2 flex flex-wrap items-center justify-between gap-3 rounded-lg border border-slate-200 bg-slate-50/80 px-4 py-2.5 text-xs dark:border-slate-800 dark:bg-slate-900">
          <div className="flex items-center gap-2">
            <span className="font-semibold text-slate-700 dark:text-slate-300">Role Perspective:</span>
            {isEmployeeView ? (
              <span className="inline-flex items-center gap-1 rounded-full bg-blue-100 px-2.5 py-0.5 font-bold text-blue-900 dark:bg-blue-950/80 dark:text-blue-300">
                <span>Employee View</span>
                <span className="font-normal text-blue-700 dark:text-blue-400">· Internal metrics restricted (Approval ID, Validation, Trend Ratio, Market Frequency)</span>
              </span>
            ) : (
              <span className="inline-flex items-center gap-1 rounded-full bg-emerald-100 px-2.5 py-0.5 font-bold text-emerald-900 dark:bg-emerald-950/80 dark:text-emerald-300">
                <span>HR / Admin View</span>
                <span className="font-normal text-emerald-700 dark:text-emerald-400">· Full governance &amp; evidence columns</span>
              </span>
            )}
          </div>
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => setViewPerspective("employee")}
              aria-pressed={isEmployeeView}
              className={`rounded-md px-3 py-1 font-semibold transition ${
                isEmployeeView
                  ? "bg-blue-600 text-white shadow-sm"
                  : "border border-slate-300 bg-white text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
              }`}
            >
              Employee View
            </button>
            <button
              type="button"
              onClick={() => setViewPerspective("admin")}
              aria-pressed={!isEmployeeView}
              className={`rounded-md px-3 py-1 font-semibold transition ${
                !isEmployeeView
                  ? "bg-slate-900 text-white shadow-sm dark:bg-emerald-600"
                  : "border border-slate-300 bg-white text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
              }`}
            >
              HR / Admin View
            </button>
          </div>
        </div>

        {/* Tools vs Practices Segmentation Pills */}
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3 rounded-lg border border-indigo-100 bg-indigo-50/50 px-4 py-2 text-xs dark:border-slate-800 dark:bg-slate-900">
          <div className="flex flex-wrap items-center gap-2">
            <span className="font-semibold text-slate-700 dark:text-slate-300">Filter Classification:</span>
            <div className="inline-flex rounded-lg border border-slate-200 bg-white p-0.5 shadow-xs dark:border-slate-700 dark:bg-slate-800">
              <button
                type="button"
                onClick={() => setNatureFilter("")}
                className={`rounded-md px-2.5 py-1 text-xs font-semibold transition ${
                  natureFilter === ""
                    ? "bg-indigo-600 text-white shadow-xs"
                    : "text-slate-600 hover:text-slate-900 dark:text-slate-300 dark:hover:text-white"
                }`}
              >
                All Skills ({natureCounts.total})
              </button>
              <button
                type="button"
                onClick={() => setNatureFilter("Practice")}
                className={`inline-flex items-center gap-1.5 rounded-md px-2.5 py-1 text-xs font-semibold transition ${
                  natureFilter === "Practice"
                    ? "bg-blue-600 text-white shadow-xs"
                    : "text-slate-600 hover:text-blue-700 dark:text-slate-300 dark:hover:text-blue-400"
                }`}
              >
                <span>📋 Practices</span>
                <span
                  className={`rounded-full px-1.5 py-0.2 text-[10px] ${
                    natureFilter === "Practice"
                      ? "bg-white/20 text-white"
                      : "bg-blue-100 text-blue-800 dark:bg-blue-900/60 dark:text-blue-200"
                  }`}
                >
                  {natureCounts.practices}
                </span>
              </button>
              <button
                type="button"
                onClick={() => setNatureFilter("Tool")}
                className={`inline-flex items-center gap-1.5 rounded-md px-2.5 py-1 text-xs font-semibold transition ${
                  natureFilter === "Tool"
                    ? "bg-amber-600 text-white shadow-xs"
                    : "text-slate-600 hover:text-amber-700 dark:text-slate-300 dark:hover:text-amber-400"
                }`}
              >
                <span>🛠️ Tools &amp; Tech</span>
                <span
                  className={`rounded-full px-1.5 py-0.2 text-[10px] ${
                    natureFilter === "Tool"
                      ? "bg-white/20 text-white"
                      : "bg-amber-100 text-amber-800 dark:bg-amber-900/60 dark:text-amber-200"
                  }`}
                >
                  {natureCounts.tools}
                </span>
              </button>
              {natureCounts.found > 0 && (
                <button
                  type="button"
                  onClick={() => setNatureFilter("Foundational")}
                  className={`inline-flex items-center gap-1.5 rounded-md px-2.5 py-1 text-xs font-semibold transition ${
                    natureFilter === "Foundational"
                      ? "bg-purple-600 text-white shadow-xs"
                      : "text-slate-600 hover:text-purple-700 dark:text-slate-300 dark:hover:text-purple-400"
                  }`}
                >
                  <span>🧠 Foundational</span>
                  <span
                    className={`rounded-full px-1.5 py-0.2 text-[10px] ${
                      natureFilter === "Foundational"
                        ? "bg-white/20 text-white"
                        : "bg-purple-100 text-purple-800 dark:bg-purple-900/60 dark:text-purple-200"
                    }`}
                  >
                    {natureCounts.found}
                  </span>
                </button>
              )}
            </div>
          </div>
          <span className="text-[11px] text-slate-500 dark:text-slate-400 hidden sm:inline">
            Skills separated into operational <strong className="text-blue-700 dark:text-blue-400 font-semibold">Practices</strong> and underlying <strong className="text-amber-700 dark:text-amber-400 font-semibold">Tools &amp; Utilities</strong>.
          </span>
        </div>

        <div className="overflow-x-auto max-h-[72vh] overflow-y-auto">
          <table className="min-w-full divide-y divide-slate-200 text-left text-xs dark:divide-slate-800">
            <thead className="sticky top-0 z-10 bg-slate-50 font-semibold text-slate-700 shadow-sm dark:bg-slate-800 dark:text-slate-200">
              <tr>
                {[
                  { label: "Pixel ID", cls: "whitespace-nowrap" },
                  { label: "Role Name", cls: "whitespace-nowrap" },
                  { label: "Domain", cls: "whitespace-nowrap" },
                  { label: "Industry", cls: "whitespace-nowrap" },
                  ...(!isEmployeeView ? [{ label: "Approval ID", cls: "whitespace-nowrap" }] : []),
                  { label: "Skill ID", cls: "whitespace-nowrap" },
                  { label: "Skill Name", cls: "whitespace-nowrap" },
                  {
                    label: "Skill Nature",
                    cls: "whitespace-nowrap",
                    title: "Separation into 📋 Practice (operational workflow) vs 🛠️ Tool (software/technology/utility)",
                  },
                  {
                    label: "Tools & Key Utilities",
                    cls: "min-w-[190px]",
                    title: "Specific software packages, commands, engines, or utilities used",
                  },
                  {
                    label: "Practice / Workflow",
                    cls: "min-w-[220px]",
                    title: "Operational methodology, governance, or execution definition",
                  },
                  { label: "Skill Category", cls: "whitespace-nowrap" },
                  { label: "Skill Type", cls: "whitespace-nowrap" },
                  {
                    label: "Requirement Type",
                    cls: "whitespace-nowrap",
                    title: "Mandatory core requirement vs Preferred competency calibrated for this role",
                  },
                  {
                    label: "Required Level",
                    cls: "whitespace-nowrap",
                    title: "Proficiency Level Requirement (1-5): Foundation, Proficiency, Competent, Advance, or Expert calibrated for this role",
                  },
                  {
                    label: "Required Proficiency",
                    cls: "whitespace-nowrap",
                    title: "Calibrated 5-point knowledge scale: 1=Foundation, 2=Proficiency, 3=Competent, 4=Advance, 5=Expert",
                  },
                  { label: "Importance", cls: "whitespace-nowrap" },
                  {
                    label: "Skill Trend",
                    cls: "whitespace-nowrap",
                    title: "Temporal Trend: Emerging, Growing, Stable, or Declining based on P1 vs P2 velocity",
                  },
                  ...(!isEmployeeView
                    ? [
                        {
                          label: "Trend Ratio",
                          cls: "whitespace-nowrap",
                          title: "Trend Ratio (%): Explicit mentions divided by unique job descriptions in the observation window",
                        },
                      ]
                    : []),
                  ...(hasEvidenceMetrics
                    ? [
                        ...(!isEmployeeView
                          ? [
                              {
                                label: "Market Frequency",
                                cls: "whitespace-nowrap",
                                title: "Market Frequency (%): Absolute prevalence across all verified job descriptions in the repository",
                              },
                            ]
                          : []),
                        {
                          label: "Confidence Score",
                          cls: "whitespace-nowrap",
                          title: "Confidence Score (0-100): Multi-factor evidence reliability combining sample size, frequency, and source diversity",
                        },
                        ...(!isEmployeeView
                          ? [
                              {
                                label: "Validation",
                                cls: "whitespace-nowrap",
                                title: "Validation Status (Validated / Needs Review) and Source Type",
                              },
                            ]
                          : []),
                      ]
                    : []),
                ].map((col) => (
                  <th
                    key={col.label}
                    scope="col"
                    title={col.title}
                    className={`px-3 py-2.5 transition-colors cursor-help ${col.cls}`}
                  >
                    {col.label}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 dark:divide-slate-800">
              {filteredRows.length === 0 ? (
                <tr>
                  <td
                    colSpan={isEmployeeView ? 17 : hasEvidenceMetrics ? 21 : 18}
                    className="px-4 py-12 text-center text-slate-500 dark:text-slate-400"
                  >
                    <div className="mx-auto max-w-md space-y-3">
                      <p className="font-semibold text-slate-700 dark:text-slate-200">
                        No skills match the active table filters.
                      </p>
                      {levelFilter && (
                        <p className="text-xs text-slate-500 dark:text-slate-400">
                          Active Level Filter: <span className="font-semibold text-indigo-600 dark:text-indigo-400">{levelFilter}</span>.
                          {summary.experience_level === "Fresher" && (
                            <span> (Fresher pathways focus on Foundation L1 and Applied Proficiency L2 skills.)</span>
                          )}
                        </p>
                      )}
                      <div className="flex flex-wrap items-center justify-center gap-2 pt-1">
                        <button
                          type="button"
                          onClick={() => {
                            setSkillQuery("");
                            setSkillTypeFilter("");
                            setCategoryFilter("");
                            setLevelFilter("");
                            setTrendFilter("");
                            setOriginFilter("");
                            setNatureFilter("");
                            setCareerPlanningSkillIds([]);
                          }}
                          className="rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white shadow-xs hover:bg-indigo-700 cursor-pointer"
                        >
                          Show All {framework.length} Skills
                        </button>
                        <button
                          type="button"
                          onClick={() => {
                            setSkillQuery("");
                            setSkillTypeFilter("");
                            setCategoryFilter("");
                            setLevelFilter("Awareness");
                            setTrendFilter("");
                            setOriginFilter("");
                            setNatureFilter("");
                            setCareerPlanningSkillIds([]);
                          }}
                          className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200 cursor-pointer"
                        >
                          View L1 Awareness Skills ({framework.filter(row => row.required_proficiency === 1).length})
                        </button>
                      </div>
                    </div>
                  </td>
                </tr>
              ) : (
                filteredRows.map((row) => {
                  const classified = classifySkillNature(
                    row.skill_name,
                    row.skill_category,
                    row.definition || "",
                    row.skill_type || ""
                  );
                  return (
                    <tr
                      key={row.pixel_id}
                      data-skill-name={row.skill_name}
                      className="align-top transition-colors hover:bg-slate-50 dark:hover:bg-slate-800/50"
                    >
                      <td className="px-3 py-2.5 font-mono text-[11px] text-slate-600 dark:text-slate-400 whitespace-nowrap">
                        {row.pixel_id}
                      </td>
                      <td className="px-3 py-2.5 font-medium text-slate-900 dark:text-white whitespace-nowrap">
                        {row.role_name}
                      </td>
                      <td className="px-3 py-2.5 text-slate-700 dark:text-slate-300 whitespace-nowrap">{row.domain}</td>
                      <td className="px-3 py-2.5 text-slate-700 dark:text-slate-300 whitespace-nowrap">{row.industry}</td>
                      {!isEmployeeView && (
                        <td className="px-3 py-2.5 whitespace-nowrap">
                          {row.approval_id ? (
                            <span className="font-mono text-emerald-800 dark:text-emerald-400">{row.approval_id}</span>
                          ) : (
                            <span className="rounded bg-slate-100 px-1.5 py-0.5 text-[11px] text-slate-600 dark:bg-slate-800 dark:text-slate-400">
                              Pending approval
                            </span>
                          )}
                        </td>
                      )}
                      <td className="px-3 py-2.5 font-mono text-[11px] text-slate-600 dark:text-slate-400 whitespace-nowrap cursor-help" title={`Skill ID: ${row.skill_id}`}>
                        {row.skill_id}
                      </td>
                      <td className="px-3 py-2.5 whitespace-nowrap">
                        <div className="flex items-center gap-1.5 flex-wrap">
                          <span
                            className="font-semibold text-slate-900 dark:text-white cursor-help hover:text-indigo-600 dark:hover:text-indigo-400 transition-colors"
                            title={`Skill: ${row.skill_name}\nCategory: ${row.skill_category}\nType: ${row.skill_type ?? "Role-Specific"}\nNature: ${classified.nature}\n\nDefinition:\n${row.definition || classified.practice || "Competency requirement for " + row.role_name}`}
                          >
                            {row.skill_name}
                          </span>
                          {row.origin === "llm_suggested" && (
                            <span
                              title="Draft competency from catalog, AI assistance, or manual submission. Supporting evidence requires HR/Admin validation before publication."
                              className="rounded border border-indigo-200 bg-indigo-50 px-1.5 py-0.5 text-[10px] font-semibold text-indigo-900 dark:border-indigo-500/60 dark:bg-indigo-900/60 dark:text-indigo-200 cursor-help"
                            >
                              Draft
                            </span>
                          )}
                        </div>
                      </td>
                      <td className="px-3 py-2.5 whitespace-nowrap">
                        <span
                          title={
                            classified.nature === "Tool"
                              ? "🛠️ Tool & Tech: Software utility, platform, programming language, database, or runtime library."
                              : classified.nature === "Practice"
                                ? "📋 Practice & Workflow: Operational process, methodology, architecture, governance, or engineering practice."
                                : "🧠 Common Foundational: Baseline communication, aptitude, digital & workplace literacy applicable across organizations."
                          }
                          className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[11px] font-semibold cursor-help ${
                            classified.nature === "Tool"
                              ? "border border-amber-200 bg-amber-50 text-amber-800 dark:border-amber-800/80 dark:bg-amber-950/70 dark:text-amber-300"
                              : classified.nature === "Practice"
                                ? "border border-blue-200 bg-blue-50 text-blue-800 dark:border-blue-800/80 dark:bg-blue-950/70 dark:text-blue-300"
                                : "border border-purple-200 bg-purple-50 text-purple-800 dark:border-purple-800/80 dark:bg-purple-950/70 dark:text-purple-300"
                          }`}
                        >
                          {classified.nature === "Tool"
                            ? "🛠️ Tool"
                            : classified.nature === "Practice"
                              ? "📋 Practice"
                              : "🧠 Foundational"}
                        </span>
                      </td>
                      <td className="px-3 py-2.5 text-xs">
                        <div
                          className="flex flex-wrap gap-1 max-w-[210px] cursor-help"
                          title={`Tools & Technologies used for ${row.skill_name}:\n${classified.tools.join(", ")}`}
                        >
                          {classified.tools.map((tool, tIdx) => (
                            <span
                              key={tIdx}
                              className="inline-flex items-center rounded border border-slate-200 bg-slate-50 px-1.5 py-0.5 font-mono text-[10px] font-medium text-slate-700 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-300"
                            >
                              {tool}
                            </span>
                          ))}
                        </div>
                      </td>
                      <td className="px-3 py-2.5 text-xs text-slate-600 dark:text-slate-400 max-w-sm">
                        <div
                          className="line-clamp-2 cursor-help"
                          title={`Practice / Workflow Application:\n${classified.practice}`}
                        >
                          {classified.practice}
                        </div>
                      </td>
                      <td
                        className="px-3 py-2.5 text-slate-700 dark:text-slate-300 whitespace-nowrap cursor-help"
                        title={`Skill Category: ${row.skill_category}`}
                      >
                        {row.skill_category}
                      </td>
                      <td className="px-3 py-2.5 whitespace-nowrap">
                        <span
                          title={
                            row.skill_type === "Common Foundational"
                              ? "Common Foundational Skill: Universal workplace, aptitude, and communication baseline calibrated to L1 Foundation for Freshers."
                              : "Role-Specific Skill: Technical and domain-specific execution requirement tailored to this role."
                          }
                          className={`inline-flex rounded-full border px-2 py-0.5 text-[11px] font-medium cursor-help ${
                            row.skill_type === "Common Foundational"
                              ? "border-slate-300 bg-slate-100 text-slate-800 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-300"
                              : "border-indigo-200 bg-indigo-50 text-indigo-700 dark:border-indigo-800 dark:bg-indigo-950/70 dark:text-indigo-300"
                          }`}
                        >
                          {row.skill_type ?? "Role-Specific"}
                        </span>
                      </td>
                      <td className="px-3 py-2.5 whitespace-nowrap">
                        <span
                          className={`inline-flex rounded-full border px-2 py-0.5 text-[11px] font-semibold ${
                            (row.requirement_type || "Mandatory").toLowerCase() === "preferred"
                              ? "border-blue-200 bg-blue-50 text-blue-700 dark:border-blue-800 dark:bg-blue-950/70 dark:text-blue-300"
                              : "border-rose-200 bg-rose-50 text-rose-700 dark:border-rose-800 dark:bg-rose-950/70 dark:text-rose-300"
                          }`}
                        >
                          {row.requirement_type || "Mandatory"}
                        </span>
                      </td>
                    <td className="px-3 py-2.5 font-medium whitespace-nowrap">
                      {(() => {
                        const { level: lvl } = getRowProficiency(row);
                        const info = PROFICIENCY_LEVELS_MAP[lvl] || PROFICIENCY_LEVELS_MAP[1];
                        return (
                          <ProficiencyBadgeTooltip
                            level={lvl}
                            proficiencyName={info.name}
                            roleName={row.role_name}
                            skillName={row.skill_name}
                            descriptor={row.required_proficiency_description || info.description}
                            autonomy={info.autonomy}
                            tagline={info.tagline}
                            variant="pill"
                            align="left"
                          />
                        );
                      })()}
                    </td>
                    <td className="px-3 py-2.5 whitespace-nowrap">
                      {(() => {
                        const { level: lvl } = getRowProficiency(row);
                        const info = PROFICIENCY_LEVELS_MAP[lvl] || PROFICIENCY_LEVELS_MAP[1];
                        return (
                          <div className="group/dots relative inline-flex items-center gap-2 font-mono text-xs font-bold text-slate-800 dark:text-slate-200 cursor-help">
                            <span className="text-indigo-700 dark:text-indigo-400">{lvl} / 5</span>
                            <div className="flex gap-0.5" aria-hidden="true">
                              {[1, 2, 3, 4, 5].map((blockLvl) => (
                                <span
                                  key={blockLvl}
                                  className={`h-2 w-2 rounded-xs transition-transform duration-100 group-hover/dots:scale-110 ${
                                    blockLvl <= lvl
                                      ? info.accentBg
                                      : "bg-slate-200 dark:bg-slate-700"
                                  }`}
                                />
                              ))}
                            </div>

                            {/* Knowledge Depth Popover on Hover */}
                            <div className="pointer-events-none absolute left-0 top-full z-50 mt-1.5 hidden group-hover/dots:block w-72 max-w-[calc(100vw-2rem)] whitespace-normal [overflow-wrap:anywhere] rounded-lg border border-slate-200 bg-white p-2.5 text-left shadow-xl dark:border-slate-700 dark:bg-slate-900 animate-in fade-in duration-150">
                              <div className="flex flex-wrap items-center justify-between gap-x-3 gap-y-1 text-[11px] font-bold text-slate-900 dark:text-white">
                                <span className="min-w-0">Proficiency Score: {lvl} of 5</span>
                                <span className={`min-w-0 ${info.accentText}`}>{info.name}</span>
                              </div>
                              <p className="mt-1 text-[10px] text-slate-600 dark:text-slate-400">
                                {info.tagline}
                              </p>
                              <p className="mt-1 font-mono text-[9px] text-slate-500 dark:text-slate-400">
                                Autonomy: {info.autonomy}
                              </p>
                            </div>
                          </div>
                        );
                      })()}
                    </td>
                    <td
                      className="px-3 py-2.5 text-slate-700 dark:text-slate-300 whitespace-nowrap cursor-help"
                      title={`Role Importance: ${row.importance ?? "Standard"}\nSignifies priority weight in competency assessment, JD matching, and hiring.`}
                    >
                      {row.importance ?? "Insufficient data"}
                    </td>
                    <td className="px-3 py-2.5 whitespace-nowrap">
                      <span
                        title={`Temporal Trend: ${row.skill_trend}\nObserved growth velocity comparing early vs recent job market postings.`}
                        className={`inline-flex rounded-full px-2 py-0.5 text-[11px] font-medium cursor-help ${
                          row.skill_trend === "Insufficient data"
                            ? "bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-300"
                            : row.skill_trend === "Growing" || row.skill_trend === "Emerging"
                              ? "bg-emerald-50 text-emerald-800 dark:bg-emerald-950/70 dark:text-emerald-300"
                              : row.skill_trend === "Declining"
                                ? "bg-amber-50 text-amber-800 dark:bg-amber-950/70 dark:text-amber-300"
                                : "bg-sky-50 text-sky-800 dark:bg-sky-950/70 dark:text-sky-300"
                        }`}
                      >
                        {row.skill_trend}
                      </span>
                    </td>
                    {!isEmployeeView && (
                      <td className="px-3 py-2.5 font-mono text-slate-900 dark:text-slate-100 whitespace-nowrap">
                        {row.trend_ratio === null || row.trend_ratio === undefined ? (
                          <span className="text-slate-500 dark:text-slate-400 font-sans">Insufficient data</span>
                        ) : (
                          <span
                            className="cursor-help"
                            title={`Skill Trend (%): ${row.skill_name} explicitly mentioned in ${row.trend_ratio}% (${row.mentions ?? 0} of ${evidence?.unique_postings ?? 0}) of unique original JDs. P1: ${row.period_one_share ?? "—"}% → P2: ${row.period_two_share ?? "—"}%.`}
                          >
                            {row.trend_ratio}%
                            {evidence?.unique_postings ? (
                              <span className="ml-1 font-sans text-[10px] text-slate-500 dark:text-slate-400">
                                ({row.mentions ?? 0}/{evidence.unique_postings})
                              </span>
                            ) : null}
                          </span>
                        )}
                      </td>
                    )}
                    {hasEvidenceMetrics && (
                      <>
                        {!isEmployeeView && (
                          <td className="px-3 py-2.5 font-mono text-slate-900 dark:text-slate-100 whitespace-nowrap">
                            {row.market_frequency !== null && row.market_frequency !== undefined ? (
                              <span
                                className="cursor-help"
                                title={`Market Frequency: ${row.market_frequency}% of all market postings reference this skill.`}
                              >
                                {row.market_frequency}%
                                {(evidence as { total_market_postings?: number })?.total_market_postings ? (
                                  <span className="ml-1 font-sans text-[10px] text-slate-500 dark:text-slate-400">
                                    ({row.mentions ?? 0}/
                                    {(evidence as { total_market_postings?: number }).total_market_postings}{" "}
                                    market JDs)
                                  </span>
                                ) : null}
                              </span>
                            ) : (
                              "Insufficient data"
                            )}
                          </td>
                        )}
                        <td
                          className="px-3 py-2.5 font-mono font-semibold text-slate-900 dark:text-slate-100 whitespace-nowrap cursor-help"
                          title={`Evidence Confidence Score: ${
                            row.confidence_score !== null && row.confidence_score !== undefined
                              ? `${row.confidence_score}%`
                              : "Insufficient data"
                          }\nMulti-factor confidence metric based on JD sample size, mention frequency, and source diversity.`}
                        >
                          {row.confidence_score !== null && row.confidence_score !== undefined
                            ? `${row.confidence_score}%`
                            : "Insufficient data"}
                        </td>
                        {!isEmployeeView && (
                          <td className="px-3 py-2.5 whitespace-nowrap">
                            <span
                              title={
                                row.market_evidence && row.market_evidence.length > 0
                                  ? row.market_evidence
                                      .map((ev) => `${ev.source} (${ev.external_posting_id}): ${ev.snippet}`)
                                      .join(" | ")
                                  : "No supporting job descriptions yet"
                              }
                              className={`inline-flex rounded-full border px-2 py-0.5 text-[11px] font-medium ${
                                row.validation_status === "Validated"
                                  ? "border-emerald-200 bg-emerald-50 text-emerald-800 dark:border-emerald-800/80 dark:bg-emerald-950/70 dark:text-emerald-300"
                                  : "border-amber-200 bg-amber-50 text-amber-800 dark:border-amber-800/80 dark:bg-amber-950/70 dark:text-amber-300"
                              }`}
                            >
                              {row.validation_status ?? "Needs Review"}
                            </span>
                          </td>
                        )}
                      </>
                    )}
                  </tr>
                );
              })
              )}
            </tbody>
          </table>
        </div>
      </section>

      {isEmployeeView ? (
        <div className="rsf-card-lift rounded-xl border border-blue-200 bg-blue-50/60 p-4 text-xs text-blue-900 dark:border-blue-900/60 dark:bg-blue-950/30 dark:text-blue-200">
          <div className="flex items-center gap-2 font-bold">
            <Lock className="h-3.5 w-3.5 text-blue-700 dark:text-blue-300" />
            <span>Employee Competency View Active</span>
          </div>
          <p className="mt-1 text-slate-600 dark:text-slate-400">
            Internal governance metrics (Approval ID, Validation status, Trend Ratio, and Market JD Frequency) are restricted for standard employee profiles. Switch to HR / Admin view above to review administrative evidence and approval auditing.
          </p>
        </div>
      ) : (
        <>
          {/* Evidence Metrics & Provenance Guide */}
          <section
            aria-label="Evidence metrics provenance guide"
            className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900"
          >
            <div className="mb-4 flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3 dark:border-slate-800">
              <div>
                <div className="flex items-center gap-2">
                  <h2 className="text-sm font-bold text-slate-900 dark:text-white">
                    Evidence Metrics &amp; Data Provenance Guide
                  </h2>
                  <span className="rounded-full bg-emerald-100 px-2 py-0.5 text-[10px] font-semibold text-emerald-800 dark:bg-emerald-950/80 dark:text-emerald-300">
                    Audited Provenance
                  </span>
                </div>
                <p className="mt-0.5 text-xs text-slate-600 dark:text-slate-400">
                  Understanding the distinct sources, mathematical formulas, and business purposes of Trend Ratio, Market Frequency, and Confidence Score.
                </p>
              </div>
            </div>

            <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
              {/* Card 1: Market Frequency */}
              <div className="rsf-card-lift rounded-lg border border-teal-200 bg-teal-50/50 p-3.5 dark:border-teal-900/60 dark:bg-teal-950/20">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-teal-900 dark:text-teal-200">
                    1. Market Frequency (%)
                  </span>
                  <span className="rounded bg-teal-100 px-1.5 py-0.5 text-[10px] font-semibold text-teal-800 dark:bg-teal-900/80 dark:text-teal-200">
                    Volume / Prevalence
                  </span>
                </div>
                <p className="mt-2 text-xs text-slate-700 dark:text-slate-300">
                  <strong className="text-slate-900 dark:text-white">What it answers:</strong> How common is this skill in real job descriptions right now?
                </p>
                <div className="mt-2 rounded bg-white/80 p-2 text-[11px] text-slate-600 dark:bg-slate-900/70 dark:text-slate-400">
                  <span className="font-semibold text-teal-700 dark:text-teal-400">Where we get it:</span> Parsed &amp; semantic-matched directly against verified JDs.
                  <div className="mt-1 font-mono text-[10px] text-slate-500">
                    Formula: (Postings mentioning skill ÷ Total verified JDs) × 100%
                  </div>
                </div>
                <p className="mt-2 text-[11px] text-slate-500 dark:text-slate-400">
                  *A skill can have high frequency (e.g. 95%) even if its growth is stable or mature.
                </p>
              </div>

              {/* Card 2: Trend Ratio & Velocity */}
              <div className="rsf-card-lift rounded-lg border border-indigo-200 bg-indigo-50/50 p-3.5 dark:border-indigo-900/60 dark:bg-indigo-950/20">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-indigo-900 dark:text-indigo-200">
                    2. Trend Ratio &amp; Skill Trend
                  </span>
                  <span className="rounded bg-indigo-100 px-1.5 py-0.5 text-[10px] font-semibold text-indigo-800 dark:bg-indigo-900/80 dark:text-indigo-200">
                    Temporal Velocity
                  </span>
                </div>
                <p className="mt-2 text-xs text-slate-700 dark:text-slate-300">
                  <strong className="text-slate-900 dark:text-white">What it answers:</strong> Is demand for this skill accelerating, cooling off, or emerging?
                </p>
                <div className="mt-2 rounded bg-white/80 p-2 text-[11px] text-slate-600 dark:bg-slate-900/70 dark:text-slate-400">
                  <span className="font-semibold text-indigo-700 dark:text-indigo-400">Where we get it:</span> Temporal split analysis comparing Baseline Period (P1) vs Recent Window (P2).
                  <div className="mt-1 font-mono text-[10px] text-slate-500">
                    Velocity: Δ = Share(P2) - Share(P1) [Emerging, Growing, Stable, Declining]
                  </div>
                </div>
                <p className="mt-2 text-[11px] text-slate-500 dark:text-slate-400">
                  *Measures trajectory and hiring velocity over time, independent of overall volume.
                </p>
              </div>

              {/* Card 3: Confidence Score */}
              <div className="rsf-card-lift rounded-lg border border-emerald-200 bg-emerald-50/50 p-3.5 dark:border-emerald-900/60 dark:bg-emerald-950/20">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-emerald-900 dark:text-emerald-200">
                    3. Confidence Score (0–100)
                  </span>
                  <span className="rounded bg-emerald-100 px-1.5 py-0.5 text-[10px] font-semibold text-emerald-800 dark:bg-emerald-900/80 dark:text-emerald-200">
                    Statistical Trust
                  </span>
                </div>
                <p className="mt-2 text-xs text-slate-700 dark:text-slate-300">
                  <strong className="text-slate-900 dark:text-white">What it answers:</strong> How statistically reliable and multi-source verified is this data?
                </p>
                <div className="mt-2 rounded bg-white/80 p-2 text-[11px] text-slate-600 dark:bg-slate-900/70 dark:text-slate-400">
                  <span className="font-semibold text-emerald-700 dark:text-emerald-400">Where we get it:</span> 5-factor Data Quality auditor &amp; source diversity cross-check.
                  <div className="mt-1 font-mono text-[10px] text-slate-500">
                    Audit: 45% Sample Factor + 32% Frequency + 15% Multi-Source + KB Bonus
                  </div>
                </div>
                <p className="mt-2 text-[11px] text-slate-500 dark:text-slate-400">
                  *Protects against false positives from small sample sizes or single-employer bias.
                </p>
              </div>
            </div>
          </section>

          {allSkillsCandlestickData.length > 0 && (
            <MarketCandlestickTerminal
              title={`Skill Demand & Market Intelligence Map · ${summary.role_name}`}
              subtitle={`Interactive hiring demand, market frequency, and verified posting volume across all ${allSkillsCandlestickData.length} skills in this framework`}
              data={allSkillsCandlestickData}
              totalDatasetPostings={evidence?.unique_postings ?? 0}
              allowSkillScopeFilter={true}
              defaultScope="all"
              defaultView="ranking"
            />
          )}
        </>
      )}

      {/* Governed Connected Business Actions Panel */}
      <section className="rsf-card-lift rounded-xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 pb-4 border-b border-slate-100 dark:border-slate-800">
          <div>
            <h2 className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
              <Briefcase className="h-5 w-5 text-indigo-600 dark:text-indigo-400" />
              Connected Business Actions &amp; Workforce Execution
            </h2>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              Execute strategic HR, talent mobility, capability, and workforce planning actions for <strong>{summary.role_name}</strong> without manual re-entry.
            </p>
          </div>
          <div className="flex items-center gap-2">
            <span className="text-[11px] font-medium text-emerald-700 bg-emerald-50 dark:bg-emerald-950/60 dark:text-emerald-300 px-2.5 py-1 rounded-full border border-emerald-200 dark:border-emerald-800 inline-flex items-center gap-1">
              <ShieldCheck className="h-3.5 w-3.5" />
              Governed Framework Context Active
            </span>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4 mt-5">
          {/* Action 1: Find Internal Talent */}
          <Link
            href={`/mobility?role=${encodeURIComponent(summary.role_name)}&role_id=${encodeURIComponent(summary.canonical_role_id || "")}&action=talent_match`}
            className="group rounded-xl border border-slate-200 bg-slate-50/50 p-4 hover:border-indigo-300 hover:bg-indigo-50/40 hover:shadow-sm transition flex flex-col justify-between dark:border-slate-800 dark:bg-slate-800/40 dark:hover:border-indigo-700 dark:hover:bg-indigo-950/20"
          >
            <div>
              <div className="flex items-center justify-between text-indigo-600 dark:text-indigo-400 mb-2">
                <div className="p-2 rounded-lg bg-indigo-100/70 dark:bg-indigo-900/50">
                  <Users className="h-4 w-4" />
                </div>
                <ArrowUpRight className="h-4 w-4 opacity-0 group-hover:opacity-100 transition-opacity" />
              </div>
              <h3 className="text-xs font-semibold text-slate-900 dark:text-white group-hover:text-indigo-600 dark:group-hover:text-indigo-400">
                Find Internal Talent
              </h3>
              <p className="text-[11px] text-slate-500 dark:text-slate-400 mt-1 line-clamp-2">
                Search verified employee competencies and identify qualified internal candidates for {summary.role_name}.
              </p>
            </div>
            <div className="mt-3 pt-2 border-t border-slate-200/60 dark:border-slate-700/60 text-[10px] font-medium text-indigo-600 dark:text-indigo-400 flex items-center gap-1">
              Match Employees →
            </div>
          </Link>

          {/* Action 2: Analyze Employee Skill Gaps */}
          <Link
            href={`/org?role=${encodeURIComponent(summary.role_name)}&role_id=${encodeURIComponent(summary.canonical_role_id || "")}&view=gaps`}
            className="group rounded-xl border border-slate-200 bg-slate-50/50 p-4 hover:border-sky-300 hover:bg-sky-50/40 hover:shadow-sm transition flex flex-col justify-between dark:border-slate-800 dark:bg-slate-800/40 dark:hover:border-sky-700 dark:hover:bg-sky-950/20"
          >
            <div>
              <div className="flex items-center justify-between text-sky-600 dark:text-sky-400 mb-2">
                <div className="p-2 rounded-lg bg-sky-100/70 dark:bg-sky-900/50">
                  <BarChart3 className="h-4 w-4" />
                </div>
                <ArrowUpRight className="h-4 w-4 opacity-0 group-hover:opacity-100 transition-opacity" />
              </div>
              <h3 className="text-xs font-semibold text-slate-900 dark:text-white group-hover:text-sky-600 dark:group-hover:text-sky-400">
                Analyze Skill Gaps
              </h3>
              <p className="text-[11px] text-slate-500 dark:text-slate-400 mt-1 line-clamp-2">
                Evaluate organizational readiness and pinpoint skill deficits against required framework proficiency levels.
              </p>
            </div>
            <div className="mt-3 pt-2 border-t border-slate-200/60 dark:border-slate-700/60 text-[10px] font-medium text-sky-600 dark:text-sky-400 flex items-center gap-1">
              Explore Gap Heatmaps →
            </div>
          </Link>

          {/* Action 3: Review Department Capabilities */}
          <Link
            href={`/intelligence?role=${encodeURIComponent(summary.role_name)}&view=capabilities`}
            className="group rounded-xl border border-slate-200 bg-slate-50/50 p-4 hover:border-teal-300 hover:bg-teal-50/40 hover:shadow-sm transition flex flex-col justify-between dark:border-slate-800 dark:bg-slate-800/40 dark:hover:border-teal-700 dark:hover:bg-teal-950/20"
          >
            <div>
              <div className="flex items-center justify-between text-teal-600 dark:text-teal-400 mb-2">
                <div className="p-2 rounded-lg bg-teal-100/70 dark:bg-teal-900/50">
                  <Building2 className="h-4 w-4" />
                </div>
                <ArrowUpRight className="h-4 w-4 opacity-0 group-hover:opacity-100 transition-opacity" />
              </div>
              <h3 className="text-xs font-semibold text-slate-900 dark:text-white group-hover:text-teal-600 dark:group-hover:text-teal-400">
                Department Capabilities
              </h3>
              <p className="text-[11px] text-slate-500 dark:text-slate-400 mt-1 line-clamp-2">
                Review department-level capability radars, functional coverage, and succession depth for this role.
              </p>
            </div>
            <div className="mt-3 pt-2 border-t border-slate-200/60 dark:border-slate-700/60 text-[10px] font-medium text-teal-600 dark:text-teal-400 flex items-center gap-1">
              View Department Metrics →
            </div>
          </Link>

          {/* Action 4: Add to Workforce Plan */}
          <Link
            href={`/planning?role=${encodeURIComponent(summary.role_name)}&role_id=${encodeURIComponent(summary.canonical_role_id || "")}&action=add_demand`}
            className="group rounded-xl border border-slate-200 bg-slate-50/50 p-4 hover:border-purple-300 hover:bg-purple-50/40 hover:shadow-sm transition flex flex-col justify-between dark:border-slate-800 dark:bg-slate-800/40 dark:hover:border-purple-700 dark:hover:bg-purple-950/20"
          >
            <div>
              <div className="flex items-center justify-between text-purple-600 dark:text-purple-400 mb-2">
                <div className="p-2 rounded-lg bg-purple-100/70 dark:bg-purple-900/50">
                  <TrendingUp className="h-4 w-4" />
                </div>
                <ArrowUpRight className="h-4 w-4 opacity-0 group-hover:opacity-100 transition-opacity" />
              </div>
              <h3 className="text-xs font-semibold text-slate-900 dark:text-white group-hover:text-purple-600 dark:group-hover:text-purple-400">
                Workforce Planning
              </h3>
              <p className="text-[11px] text-slate-500 dark:text-slate-400 mt-1 line-clamp-2">
                Incorporate {summary.role_name} demand rows into active workforce plans and model budget scenarios.
              </p>
            </div>
            <div className="mt-3 pt-2 border-t border-slate-200/60 dark:border-slate-700/60 text-[10px] font-medium text-purple-600 dark:text-purple-400 flex items-center gap-1">
              Add Role Demand →
            </div>
          </Link>

          {/* Action 5: Review Skill Evolution */}
          <Link
            href={`/evolution?role=${encodeURIComponent(summary.role_name)}`}
            className="group rounded-xl border border-slate-200 bg-slate-50/50 p-4 hover:border-amber-300 hover:bg-amber-50/40 hover:shadow-sm transition flex flex-col justify-between dark:border-slate-800 dark:bg-slate-800/40 dark:hover:border-amber-700 dark:hover:bg-amber-950/20"
          >
            <div>
              <div className="flex items-center justify-between text-amber-600 dark:text-amber-400 mb-2">
                <div className="p-2 rounded-lg bg-amber-100/70 dark:bg-amber-900/50">
                  <Sparkles className="h-4 w-4" />
                </div>
                <ArrowUpRight className="h-4 w-4 opacity-0 group-hover:opacity-100 transition-opacity" />
              </div>
              <h3 className="text-xs font-semibold text-slate-900 dark:text-white group-hover:text-amber-600 dark:group-hover:text-amber-400">
                Review Skill Evolution
              </h3>
              <p className="text-[11px] text-slate-500 dark:text-slate-400 mt-1 line-clamp-2">
                Track real-time market velocity signals, rising competencies, and emerging industry demands.
              </p>
            </div>
            <div className="mt-3 pt-2 border-t border-slate-200/60 dark:border-slate-700/60 text-[10px] font-medium text-amber-600 dark:text-amber-400 flex items-center gap-1">
              Inspect Market Signals →
            </div>
          </Link>

          {/* Action 6: Propose Framework Updates */}
          <button
            type="button"
            onClick={() => setShowDraftModal(true)}
            className="group text-left rounded-xl border border-slate-200 bg-slate-50/50 p-4 hover:border-indigo-300 hover:bg-indigo-50/40 hover:shadow-sm transition flex flex-col justify-between dark:border-slate-800 dark:bg-slate-800/40 dark:hover:border-indigo-700 dark:hover:bg-indigo-950/20"
          >
            <div>
              <div className="flex items-center justify-between text-indigo-600 dark:text-indigo-400 mb-2">
                <div className="p-2 rounded-lg bg-indigo-100/70 dark:bg-indigo-900/50">
                  <GitBranch className="h-4 w-4" />
                </div>
                <ArrowUpRight className="h-4 w-4 opacity-0 group-hover:opacity-100 transition-opacity" />
              </div>
              <h3 className="text-xs font-semibold text-slate-900 dark:text-white group-hover:text-indigo-600 dark:group-hover:text-indigo-400">
                Propose Framework Updates
              </h3>
              <p className="text-[11px] text-slate-500 dark:text-slate-400 mt-1 line-clamp-2">
                Draft skill additions or proficiency adjustments with full versioning and maker-checker governance.
              </p>
            </div>
            <div className="mt-3 pt-2 border-t border-slate-200/60 dark:border-slate-700/60 text-[10px] font-medium text-indigo-600 dark:text-indigo-400 flex items-center gap-1">
              Open Proposal Studio →
            </div>
          </button>

          {/* Action 7: Create IJP (Internal Job Posting) */}
          <Link
            href={`/planning?role=${encodeURIComponent(summary.role_name)}&role_id=${encodeURIComponent(summary.canonical_role_id || "")}&action=create_ijp`}
            className="group rounded-xl border border-slate-200 bg-slate-50/50 p-4 hover:border-emerald-300 hover:bg-emerald-50/40 hover:shadow-sm transition flex flex-col justify-between dark:border-slate-800 dark:bg-slate-800/40 dark:hover:border-emerald-700 dark:hover:bg-emerald-950/20"
          >
            <div>
              <div className="flex items-center justify-between text-emerald-600 dark:text-emerald-400 mb-2">
                <div className="p-2 rounded-lg bg-emerald-100/70 dark:bg-emerald-900/50">
                  <Briefcase className="h-4 w-4" />
                </div>
                <ArrowUpRight className="h-4 w-4 opacity-0 group-hover:opacity-100 transition-opacity" />
              </div>
              <h3 className="text-xs font-semibold text-slate-900 dark:text-white group-hover:text-emerald-600 dark:group-hover:text-emerald-400">
                Create Internal Job Posting
              </h3>
              <p className="text-[11px] text-slate-500 dark:text-slate-400 mt-1 line-clamp-2">
                Generate governed internal vacancy requisitions backed by approved competencies when authorized demand exists.
              </p>
            </div>
            <div className="mt-3 pt-2 border-t border-slate-200/60 dark:border-slate-700/60 text-[10px] font-medium text-emerald-600 dark:text-emerald-400 flex items-center gap-1">
              Initiate Vacancy →
            </div>
          </Link>
        </div>
      </section>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {evidence && (
          <section className="rsf-card-lift rounded-xl border border-slate-200 bg-white p-5 shadow-sm text-xs">
            <div className="flex items-center justify-between gap-2">
              <h2 className="text-sm font-semibold text-slate-900">Market Evidence Metadata</h2>
              <Link href="/market-data" className="font-semibold text-indigo-700 hover:underline">
                Manage market data →
              </Link>
            </div>
            <dl className="mt-3 space-y-2 text-slate-700">
              <div className="flex justify-between gap-4">
                <dt className="text-slate-500">Unique relevant postings:</dt>
                <dd className="font-semibold text-slate-900">{evidence.unique_postings}</dd>
              </div>
              <div className="flex justify-between gap-4">
                <dt className="text-slate-500">Sub-period postings (P1 / P2):</dt>
                <dd className="font-medium text-slate-900">
                  {evidence.period_one_postings} / {evidence.period_two_postings}
                </dd>
              </div>
              <div className="flex justify-between gap-4">
                <dt className="text-slate-500">Sources:</dt>
                <dd className="font-medium text-slate-900 text-right">
                  {evidence.sources.length > 0 ? evidence.sources.join(", ") : "None supplied"}
                </dd>
              </div>
              <div>
                <dt className="text-slate-500">Calculation method:</dt>
                <dd className="mt-0.5 text-slate-800">{evidence.calculation_method}</dd>
              </div>
              {evidence.limitations.length > 0 && (
                <div className="rounded-lg border border-amber-300 bg-amber-50 p-3">
                  <dt className="font-semibold text-amber-900">Important Alerts &amp; Limitations:</dt>
                  <dd className="mt-1">
                    <ul className="list-disc pl-4 space-y-1 text-amber-900">
                      {evidence.limitations.map((lim) => (
                        <li key={lim}>{lim}</li>
                      ))}
                    </ul>
                  </dd>
                </div>
              )}
            </dl>
          </section>
        )}

        {validation && (
          <section className="rsf-card-lift rounded-xl border border-slate-200 bg-white p-5 shadow-sm text-xs">
            <h2 className="text-sm font-semibold text-slate-900">Validation &amp; Review Report</h2>
            <div className="mt-3 space-y-3">
              {validation.assumptions.length > 0 && (
                <div>
                  <h3 className="font-semibold text-slate-700">Assumptions</h3>
                  <ul className="mt-1 list-disc pl-4 space-y-1 text-slate-600">
                    {validation.assumptions.map((a) => (
                      <li key={a}>{a}</li>
                    ))}
                  </ul>
                </div>
              )}
              {validation.warnings.length > 0 && (
                <div className="rounded-lg border border-amber-300 bg-amber-50 p-3">
                  <h3 className="font-semibold text-amber-900">Important Warnings</h3>
                  <ul className="mt-1 list-disc pl-4 space-y-1 text-amber-900">
                    {validation.warnings.map((w) => (
                      <li key={w}>{w}</li>
                    ))}
                  </ul>
                </div>
              )}
              {validation.requires_review.length > 0 && (
                <div>
                  <h3 className="font-semibold text-slate-800">
                    Generated Suggestions Requiring Review ({validation.requires_review.length})
                  </h3>
                  <ul className="mt-1 list-disc pl-4 space-y-1 text-slate-600">
                    {validation.requires_review.map((r) => (
                      <li key={r}>{r}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          </section>
        )}

      {showDiffModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
          <div className="w-full max-w-2xl rounded-2xl bg-white p-6 shadow-xl dark:bg-slate-900 border border-slate-200 dark:border-slate-800">
            <div className="flex items-center justify-between pb-4 border-b border-slate-200 dark:border-slate-800">
              <div>
                <h3 className="text-lg font-bold text-slate-900 dark:text-white">
                  Published vs Draft Framework Comparison
                </h3>
                <p className="text-xs text-slate-500 mt-0.5">
                  Pixel ID: <span className="font-mono">{pixelId}</span> | Published: v{diffQuery.data?.published_version ?? 1} → Draft: v{diffQuery.data?.draft_version ?? 2}
                </p>
                {diffQuery.data?.author && (
                  <p className="text-xs text-slate-400 mt-0.5">
                    Author: <span className="font-medium text-slate-600 dark:text-slate-300">{diffQuery.data.author}</span> | Timestamp: {diffQuery.data.updated_at ? new Date(diffQuery.data.updated_at).toLocaleString() : "Recent"}
                  </p>
                )}
              </div>
              <button
                type="button"
                onClick={() => setShowDiffModal(false)}
                className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800"
              >
                ✕
              </button>
            </div>

            <div className="my-6 space-y-4 max-h-[60vh] overflow-y-auto">
              {/* Added Section */}
              <div>
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2">
                  Added Skills ({diffQuery.data?.skills_added?.length ?? 0})
                </h4>
                {(!diffQuery.data?.skills_added || diffQuery.data.skills_added.length === 0) ? (
                  <p className="text-xs text-slate-400 italic">No added skills in this draft.</p>
                ) : (
                  <div className="space-y-2">
                    {diffQuery.data.skills_added.map((item, idx) => (
                      <div key={idx} className="flex items-center justify-between rounded-lg border border-emerald-200 bg-emerald-50/60 p-3 text-xs">
                        <div>
                          <span className="font-semibold text-emerald-950">{item.skill_name}</span>
                          {item.required_proficiency && (
                            <span className="ml-2 text-emerald-700">(L{item.required_proficiency})</span>
                          )}
                        </div>
                        <span className="rounded-full bg-emerald-600 px-2.5 py-0.5 font-bold text-white text-[11px]">
                          Added
                        </span>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {/* Removed Section */}
              <div>
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2">
                  Removed Skills ({diffQuery.data?.skills_removed?.length ?? 0})
                </h4>
                {(!diffQuery.data?.skills_removed || diffQuery.data.skills_removed.length === 0) ? (
                  <p className="text-xs text-slate-400 italic">No removed skills in this draft.</p>
                ) : (
                  <div className="space-y-2">
                    {diffQuery.data.skills_removed.map((item, idx) => (
                      <div key={idx} className="flex items-center justify-between rounded-lg border border-rose-200 bg-rose-50/60 p-3 text-xs">
                        <span className="font-semibold text-rose-950">{item.skill_name}</span>
                        <span className="rounded-full bg-rose-600 px-2.5 py-0.5 font-bold text-white text-[11px]">
                          Removed
                        </span>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {/* Modified Section */}
              <div>
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2">
                  Modified Skills ({diffQuery.data?.skills_modified?.length ?? 0})
                </h4>
                {(!diffQuery.data?.skills_modified || diffQuery.data.skills_modified.length === 0) ? (
                  <p className="text-xs text-slate-400 italic">No modified skills in this draft.</p>
                ) : (
                  <div className="space-y-2">
                    {diffQuery.data.skills_modified.map((item, idx) => (
                      <div key={idx} className="flex items-center justify-between rounded-lg border border-amber-200 bg-amber-50/60 p-3 text-xs">
                        <div>
                          <span className="font-semibold text-amber-950">{item.skill_name}</span>
                          <span className="ml-2 text-amber-800">
                            (L{String(item.published_value)} → L{String(item.draft_value)})
                          </span>
                        </div>
                        <span className="rounded-full bg-amber-600 px-2.5 py-0.5 font-bold text-white text-[11px]">
                          Modified
                        </span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>

            <div className="flex items-center justify-end gap-3 pt-4 border-t border-slate-200 dark:border-slate-800">
              <button
                type="button"
                onClick={() => setShowDiffModal(false)}
                className="rounded-lg border border-slate-300 px-4 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 transition"
              >
                Close
              </button>
              {canPublish ? (
                <button
                  type="button"
                  disabled={isPublishing}
                  onClick={async () => {
                    try {
                      setIsPublishing(true);
                      await api.publishFramework(pixelId);
                      alert("Framework published successfully!");
                      setShowDiffModal(false);
                      query.refetch();
                      diffQuery.refetch();
                    } catch (err: unknown) {
                      alert((err as Error)?.message || "Publish failed");
                    } finally {
                      setIsPublishing(false);
                    }
                  }}
                  className="rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700 transition"
                >
                  {isPublishing ? "Publishing..." : "Publish Framework"}
                </button>
              ) : (
                <span className="rounded-lg bg-amber-50 border border-amber-300 px-3 py-1.5 text-xs font-semibold text-amber-800">
                  {user?.role === "expert" ? "Draft Proposal Mode · HR Approval Required to Publish" : "Read-Only View"}
                </span>
              )}
            </div>
          </div>
        </div>
      )}

      {showDraftModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
          <div className="w-full max-w-lg rounded-2xl bg-white p-6 shadow-xl dark:bg-slate-900 border border-slate-200 dark:border-slate-800">
            <div className="flex items-center justify-between pb-4 border-b border-slate-200 dark:border-slate-800">
              <h3 className="text-lg font-bold text-slate-900 dark:text-white">Propose Draft Modification</h3>
              <button
                type="button"
                onClick={() => setShowDraftModal(false)}
                className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800"
              >
                ✕
              </button>
            </div>

            <div className="my-6 space-y-4">
              <div className="rounded-lg border border-indigo-200 bg-indigo-50/60 p-3">
                <p className="text-xs font-semibold text-indigo-900 mb-2">Preset Quick Actions:</p>
                <button
                  type="button"
                  onClick={async () => {
                    await api.saveFrameworkDraft(pixelId, {
                      skills_added: [
                        { skill_name: "Docker", required_proficiency: 3, requirement_type: "Role-Specific", badge: "Added" }
                      ],
                      skills_removed: [
                        { skill_name: "SVN", badge: "Removed" }
                      ],
                      skills_modified: [
                        { skill_name: "Python", field: "required_proficiency", published_value: 3, draft_value: 4, badge: "Modified" }
                      ]
                    });
                    diffQuery.refetch();
                    setShowDraftModal(false);
                    setShowDiffModal(true);
                  }}
                  className="rounded bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700 transition"
                >
                  Apply TC23 Preset: Docker (L3), Remove SVN, Python L3→L4
                </button>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Action Type</label>
                <select
                  value={draftAction}
                  onChange={(e) => setDraftAction(e.target.value as "add" | "remove" | "modify")}
                  className="w-full rounded-lg border border-slate-300 p-2 text-xs"
                >
                  <option value="add">Add Skill</option>
                  <option value="remove">Remove Skill</option>
                  <option value="modify">Modify Proficiency Level</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Skill Name</label>
                <input
                  type="text"
                  value={draftSkillName}
                  onChange={(e) => setDraftSkillName(e.target.value)}
                  placeholder="e.g. Docker, Python, etc."
                  className="w-full rounded-lg border border-slate-300 p-2 text-xs"
                />
              </div>

              {draftAction !== "remove" && (
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Required Proficiency Level (1-5)</label>
                  <select
                    value={draftProficiency}
                    onChange={(e) => setDraftProficiency(Number(e.target.value))}
                    className="w-full rounded-lg border border-slate-300 p-2 text-xs"
                  >
                    {[1, 2, 3, 4, 5].map((lvl) => (
                      <option key={lvl} value={lvl}>Level {lvl}</option>
                    ))}
                  </select>
                </div>
              )}
            </div>

            <div className="flex items-center justify-end gap-3 pt-4 border-t border-slate-200 dark:border-slate-800">
              <button
                type="button"
                onClick={() => setShowDraftModal(false)}
                className="rounded-lg border border-slate-300 px-4 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 transition"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={async () => {
                  if (!draftSkillName.trim()) return;
                  const currentAdded = diffQuery.data?.skills_added || [];
                  const currentRemoved = diffQuery.data?.skills_removed || [];
                  const currentModified = diffQuery.data?.skills_modified || [];

                  const newAdded = [...currentAdded];
                  const newRemoved = [...currentRemoved];
                  const newModified = [...currentModified];

                  if (draftAction === "add") {
                    newAdded.push({ skill_name: draftSkillName.trim(), required_proficiency: draftProficiency, badge: "Added" });
                  } else if (draftAction === "remove") {
                    newRemoved.push({ skill_name: draftSkillName.trim(), badge: "Removed" });
                  } else {
                    newModified.push({ skill_name: draftSkillName.trim(), field: "required_proficiency", published_value: 3, draft_value: draftProficiency, badge: "Modified" });
                  }

                  await api.saveFrameworkDraft(pixelId, {
                    skills_added: newAdded,
                    skills_removed: newRemoved,
                    skills_modified: newModified,
                  });
                  diffQuery.refetch();
                  setShowDraftModal(false);
                  setShowDiffModal(true);
                }}
                className="rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700 transition"
              >
                Save Draft
              </button>
            </div>
          </div>
        </div>
      )}
      </div>
    </div>
  );
}
