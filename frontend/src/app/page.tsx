"use client";

import { useState, useEffect, useRef, type FormEvent } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useMutation, useQuery } from "@tanstack/react-query";
import { ArrowRight, Search, Zap, SlidersHorizontal, ChevronDown, Sparkles } from "lucide-react";
import { api, getAuthToken, type ClarificationOut, type MarketDatasetSummaryOut } from "@/lib/api";
import { normalizeQuery, normalizeRoleTitle } from "@/lib/search-synonyms";
import { BrandLogo } from "@/components/BrandLogo";
import { buildAuthRedirectUrl, useAuth } from "@/lib/auth-context";
import { SkillSphereCanvas } from "@/components/landing/SkillSphereCanvas";
import { TiltCard, Magnetic } from "@/components/landing/LandingInteractive";

const SAMPLE_ROLES = [
  "CFO",
  "PM",
  "Auditor",
  "SEO Analyst",
  "Windows Administrator",
  "Linux Administrator",
  "Java Developer",
  "Data Analyst",
  "Financial Data Analyst",
  "Backend Developer",
  "Video Editor",
  "CNC Machine Operator",
  "Wheel Alignment Technician",
  "Managing Director",
];

const SYNONYM_SHOWCASE: ReadonlyArray<{ code: string; meaning: string }> = [
  { code: "CFO", meaning: "Chief Financial Officer (Finance)" },
  { code: "PM", meaning: "Project / Product / Program Manager" },
  { code: "Auditor", meaning: "Internal / External / Financial / IT Auditor" },
  { code: "SDE", meaning: "Software Development Engineer" },
  { code: "HRBP", meaning: "Human Resources Business Partner" },
  { code: "JR", meaning: "Junior / Jr / Associate" },
  { code: "SR", meaning: "Senior / Sr" },
  { code: "MD", meaning: "Managing Director / Dir" },
];

export default function WelcomeRoleSearchPage() {
  const router = useRouter();
  const { user, hasPermission, isLoading: authLoading } = useAuth();
  const isSupportReadOnly = Boolean(hasPermission("support:framework_read") || hasPermission("support:read"));
  const userRef = useRef(user);
  const authLoadingRef = useRef(authLoading);
  useEffect(() => {
    userRef.current = user;
    authLoadingRef.current = authLoading;
  }, [user, authLoading]);




  const [jobRole, setJobRole] = useState("");
  const [canonicalRoleId, setCanonicalRoleId] = useState<string | null>(null);
  const [originalQuery, setOriginalQuery] = useState<string | null>(null);
  const [confirmedCanonical, setConfirmedCanonical] = useState<{
    canonical_role_id: string;
    canonical_title: string;
    display_title: string;
    abbreviation?: string | null;
    domain: string;
    industry: string;
    seniority: string;
  } | null>(null);

  const [domain, setDomain] = useState("");
  const [industry, setIndustry] = useState("");
  const [geography, setGeography] = useState("Global");
  const [experienceLevel, setExperienceLevel] = useState<"" | "Fresher" | "Experienced">("");
  const [seniority, setSeniority] = useState("");
  const [pathway, setPathway] = useState("");
  const [specializationFilter, setSpecializationFilter] = useState("");
  const [skillTrend, setSkillTrend] = useState("");
  const [selectedStacks, setSelectedStacks] = useState<string[]>([]);
  const [startDate] = useState("2025-11-01");
  const [endDate] = useState(() => new Date().toISOString().slice(0, 10));
  const [clarification, setClarification] = useState<ClarificationOut | null>(null);
  const [formError, setFormError] = useState<string | null>(null);
  const [autoLoadingTitle, setAutoLoadingTitle] = useState<string | null>(null);
  const [contextAutoFilled, setContextAutoFilled] = useState(false);
  const formErrorRef = useRef<HTMLDivElement>(null);
  const clarificationRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (formError) {
      formErrorRef.current?.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }
  }, [formError]);

  useEffect(() => {
    if (clarification) {
      clarificationRef.current?.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }
  }, [clarification]);

  // Debounced search input (250ms) to prevent query storming
  const [debouncedJobRole, setDebouncedJobRole] = useState(jobRole);
  useEffect(() => {
    const handler = setTimeout(() => {
      setDebouncedJobRole(jobRole);
    }, 250);
    return () => clearTimeout(handler);
  }, [jobRole]);

  // Role addition review request state
  const [showRoleRequestForm, setShowRoleRequestForm] = useState(false);
  const [roleRequestTitle, setRoleRequestTitle] = useState("");
  const [roleRequestIndustry, setRoleRequestIndustry] = useState("");
  const [roleRequestDomain, setRoleRequestDomain] = useState("");
  const [roleRequestSeniority, setRoleRequestSeniority] = useState("Mid-level");
  const [roleRequestRationale, setRoleRequestRationale] = useState("");
  const [roleRequestSubmittedId, setRoleRequestSubmittedId] = useState<number | null>(null);
  const [roleRequestError, setRoleRequestError] = useState<string | null>(null);

  const submitRoleRequestMutation = useMutation({
    mutationFn: (data: {
      requested_role_title: string;
      target_industry?: string;
      target_domain?: string;
      requested_seniority?: string;
      rationale?: string;
    }) => api.taxonomy.submitRoleRequest(data),
    onSuccess: (res) => {
      setRoleRequestSubmittedId(res.request_id);
      setRoleRequestError(null);
    },
    onError: (err: unknown) => {
      setRoleRequestError(err instanceof Error ? err.message : "Failed to submit role request");
    },
  });

  const dynamicSpecializationsQuery = useQuery({
    queryKey: ["dynamic-specializations", debouncedJobRole.trim(), industry, domain],
    queryFn: ({ signal }) =>
      api.taxonomy.getDynamicSpecializations({
        q: debouncedJobRole.trim() || undefined,
        industry: industry || undefined,
        domain: domain || undefined,
        limit: 12,
      }, signal),
    enabled: debouncedJobRole.trim().length >= 2,
    staleTime: 60_000,
  });

  const suggestionsQuery = useQuery({
    queryKey: ["role-suggestions", debouncedJobRole.trim()],
    queryFn: ({ signal }) => api.getRoleSuggestions(debouncedJobRole.trim() || undefined, signal),
    enabled: debouncedJobRole.trim().length >= 2,
    staleTime: 60_000,
  });

  const expandedSearchQuery = useQuery({
    queryKey: ["role-search-expanded", debouncedJobRole.trim()],
    queryFn: ({ signal }) => api.searchRolesExpanded(debouncedJobRole.trim(), signal),
    enabled: debouncedJobRole.trim().length >= 2,
    staleTime: 60_000,
  });

  const filtersQuery = useQuery({
    queryKey: ["filter-options"],
    queryFn: api.getFilterOptions,
  });

  const taxonomyQuery = useQuery({
    queryKey: ["taxonomy-hierarchy"],
    queryFn: api.getTaxonomy,
  });

  const marketSummary = useQuery({
    queryKey: ["market-dataset-summary"],
    queryFn: api.getMarketSummary,
  });
  const taxonomyDomains = taxonomyQuery.data?.domains ?? [];
  const technologyRoles = taxonomyDomains.flatMap((entry) =>
    entry.roles.filter((role) => role.stacks.length > 0).map((role) => ({
      roleName: role.name,
      taxonomyDomain: entry.name,
      exactTitle: normalizeQuery(role.name),
      normalizedTitle: normalizeRoleTitle(role.name),
    })),
  );
  const exactTechnologyRoles = new Map(technologyRoles.map((role) =>
    [role.exactTitle, role] as const,
  ));
  const marketRoles: {
    segment: NonNullable<MarketDatasetSummaryOut["segments"]>[number];
    roleName: string;
    taxonomyDomain: string;
  }[] = [];
  const seenMarketRoles = new Set<string>();
  for (const segment of marketSummary.data?.segments ?? []) {
    if (!segment.unique_postings) continue;
    let role = exactTechnologyRoles.get(normalizeQuery(segment.canonical_role));
    if (!role) {
      const normalizedTitle = normalizeRoleTitle(segment.canonical_role);
      const matches = technologyRoles.filter((entry) => entry.normalizedTitle === normalizedTitle);
      if (matches.length === 1) role = matches[0];
    }
    if (!role || seenMarketRoles.has(role.exactTitle)) continue;
    marketRoles.push({ segment, roleName: role.roleName, taxonomyDomain: role.taxonomyDomain });
    seenMarketRoles.add(role.exactTitle);
    if (marketRoles.length === 6) break;
  }

  const selectedTaxonomyDomain = taxonomyDomains.find(
    (d) => d.name.toLowerCase() === domain.trim().toLowerCase()
  );
  const availableTaxonomyRoles = selectedTaxonomyDomain
    ? selectedTaxonomyDomain.roles
    : taxonomyDomains.flatMap((d) => d.roles);
  const matchedTaxonomyRole = availableTaxonomyRoles.find(
    (r) => r.name.toLowerCase() === jobRole.trim().toLowerCase()
  );
  const rawAvailableStacks =
    matchedTaxonomyRole?.stacks ??
    (selectedTaxonomyDomain ? selectedTaxonomyDomain.roles.flatMap((r) => r.stacks) : []);
  const availableStacks = rawAvailableStacks.filter(
    (s, idx, arr) => arr.findIndex((x) => x.name === s.name) === idx
  );

  const toggleStack = (stackName: string) => {
    setSelectedStacks((prev) =>
      prev.includes(stackName) ? prev.filter((s) => s !== stackName) : [...prev, stackName]
    );
  };

  const [manualCompetencies, setManualCompetencies] = useState("");
  const manualMutation = useMutation({
    mutationFn: () => {
      const skills = manualCompetencies.trim().split("\n").map((line) => {
        const [skill_name, proficiency, definition, evidence_reference] = line.split("|").map(v => v.trim());
        return { skill_name, required_proficiency: Number(proficiency), definition, evidence_reference };
      });
      return api.submitManualFramework({ job_role: jobRole.trim(), domain: domain || "Unspecified", industry: industry || "Cross-Industry", skills });
    },
    onError: (err) => setFormError(err instanceof Error ? err.message : "Manual submission failed"),
  });

  const generateMutation = useMutation({
    mutationFn: api.generateFramework,
    onSuccess: (res) => {
      if (res.status === "clarification_needed" && res.clarification) {
        setAutoLoadingTitle(null);
        setClarification(res.clarification);
        return;
      }
      if (res.status === "ok" && res.framework_pixel_id) {
        setClarification(null);
        const targetPath = `/frameworks/${encodeURIComponent(res.framework_pixel_id)}`;
        const isAuthenticated = Boolean(userRef.current || (authLoadingRef.current && getAuthToken()));
        if (!isAuthenticated) {
          const roleLabel = res.role_summary?.display_title || res.role_summary?.role_name || jobRole.trim();
          router.push(buildAuthRedirectUrl("/signup", targetPath, roleLabel));
          return;
        }
        router.push(targetPath);
      }
    },
    onError: (err) => {
      setAutoLoadingTitle(null);
      setFormError(err instanceof Error ? err.message : "Failed to generate framework");
    },
  });

  const submitWithContext = (
    overrideDomain?: string,
    overrideIndustry?: string,
    overrideCanonicalId?: string,
    overrideJobRole?: string,
    overrideOriginalQuery?: string,
    overrideTechStacks?: string[],
  ) => {
    setFormError(null);
    const roleToSubmit = (overrideJobRole ?? jobRole).trim();
    if (!roleToSubmit) {
      setAutoLoadingTitle(null);
      setFormError("Please enter a job role (e.g. Financial Data Analyst, Java Developer).");
      return;
    }
    generateMutation.mutate({
      job_role: roleToSubmit,
      canonical_role_id: overrideCanonicalId ?? canonicalRoleId ?? undefined,
      original_query: (overrideOriginalQuery ?? originalQuery) || jobRole.trim() || roleToSubmit,
      domain: (overrideDomain ?? domain).trim() || null,
      industry: (overrideIndustry ?? industry).trim() || null,
      geography: geography.trim() || "Global",
      experience_level: experienceLevel || null,
      seniority: experienceLevel === "Experienced" ? seniority || null : null,
      skill_trend: skillTrend || null,
      tech_stacks: overrideTechStacks ?? selectedStacks,
      start_date: startDate || null,
      end_date: endDate || null,
    });
  };

  const handleSelectRoleAndAutoLoad = (
    title: string,
    canonicalId?: string | null,
    rDomain?: string,
    rIndustry?: string,
    rSeniority?: string
  ) => {
    if (generateMutation.isPending) return;
    const prevQuery = jobRole.trim();
    const effectiveOriginalQuery = prevQuery || title;
    const isRoleChanged = title.trim().toLowerCase() !== prevQuery.toLowerCase();

    const nextDomain = rDomain !== undefined ? rDomain : (contextAutoFilled ? "" : domain);
    const nextIndustry = rIndustry !== undefined ? rIndustry : (contextAutoFilled ? "" : industry);
    const nextSeniority = rSeniority !== undefined ? rSeniority : (contextAutoFilled ? "" : seniority);
    const nextStacks = isRoleChanged ? [] : selectedStacks;

    setAutoLoadingTitle(title);
    setJobRole(title);
    setCanonicalRoleId(canonicalId || null);
    setOriginalQuery(effectiveOriginalQuery);
    setDomain(nextDomain);
    setIndustry(nextIndustry);
    setSeniority(nextSeniority);
    if (isRoleChanged) {
      setSelectedStacks([]);
    }
    setContextAutoFilled(Boolean(rDomain || rIndustry || rSeniority));
    setFormError(null);
    setClarification(null);

    if (canonicalId) {
      setConfirmedCanonical({
        canonical_role_id: canonicalId,
        canonical_title: title,
        display_title: title,
        domain: nextDomain,
        industry: nextIndustry,
        seniority: nextSeniority,
      });
    } else {
      setConfirmedCanonical(null);
    }

    submitWithContext(
      nextDomain,
      nextIndustry,
      canonicalId || undefined,
      title,
      effectiveOriginalQuery,
      nextStacks,
    );
  };

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    submitWithContext();
  };

  const scrollToBuilder = () => {
    const el = document.getElementById("framework-builder");
    if (el) {
      el.scrollIntoView({ behavior: "smooth", block: "start" });
      const input = document.getElementById("job-role-input");
      input?.focus();
    }
  };



  return (
    <div className="mx-auto max-w-7xl space-y-10 py-4 sm:py-8">
      {isSupportReadOnly && (
        <div className="rounded-xl border border-sky-300 bg-sky-50 p-4 text-xs font-medium text-sky-900 dark:border-sky-800 dark:bg-sky-950/60 dark:text-sky-200">
          <strong>Support Read-Only Mode:</strong> Framework inspection enabled with limited support permission. Generation, manual editing, and governance modifications are disabled.
        </div>
      )}

      {/* 1. Immersive Hero Section from index (24).html & tamilspellcheck.com */}
      <section className="relative overflow-hidden rounded-3xl border border-slate-200/90 bg-white shadow-xl dark:border-zinc-800 dark:bg-zinc-900">
        {!user && <SkillSphereCanvas />}

        <div className="relative z-10 px-6 py-12 sm:px-12 sm:py-16 lg:px-16 lg:py-20 max-w-4xl">
          <div className="mb-6">
            <BrandLogo
              variant="full"
              className="w-[155px] sm:w-[175px] shrink-0 rounded-xl px-2.5 py-1.5 shadow-sm"
              priority
            />
          </div>

          <h1 className="text-4xl sm:text-6xl lg:text-7xl font-extrabold tracking-tight leading-[1.02] text-[#F3F4F6]">
            Understand the work.<br />
            <span className="text-[#F3F4F6]">
              Master every skill.
            </span>
          </h1>

          <p className="mt-6 text-base sm:text-xl text-[#9CA3AF] leading-relaxed max-w-2xl">
            An AI-powered role and skill framework. Verified competencies, auditable pathways, zero guesswork.
          </p>

          <div className="mt-8 flex flex-wrap items-center gap-3 sm:gap-3.5">
            <Link href="/demo" className="inline-flex min-h-11 items-center rounded-full bg-white px-6 font-semibold text-slate-900 hover:bg-slate-100">Explore the interactive demo</Link>
            <Magnetic>
              <Link
                href="/signup"
                className="btn-shimmer group inline-flex h-11 sm:h-12 items-center justify-center gap-2 rounded-full bg-slate-950 px-6 text-sm sm:text-base font-bold text-white shadow-md transition-all hover:bg-slate-800 hover:shadow-lg active:scale-[0.98] dark:bg-white dark:text-slate-950 dark:hover:bg-zinc-200 whitespace-nowrap shrink-0"
              >
                <span>Get Started</span>
                <ArrowRight className="h-4 w-4 shrink-0 transition-transform group-hover:translate-x-0.5" />
              </Link>
            </Magnetic>
            <Magnetic>
              <Link
                href="/login"
                className="inline-flex h-11 sm:h-12 items-center justify-center gap-2 rounded-full border border-slate-300 bg-white/95 px-6 text-sm sm:text-base font-semibold text-slate-800 shadow-xs backdrop-blur-md transition-all hover:bg-slate-50 hover:border-slate-400 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 dark:hover:bg-zinc-700 whitespace-nowrap shrink-0"
              >
                <span>Log In</span>
              </Link>
            </Magnetic>
            <Magnetic>
              <button
                type="button"
                onClick={scrollToBuilder}
                className="group inline-flex h-11 sm:h-12 items-center justify-center gap-2 rounded-full border border-amber-300/80 bg-amber-50/80 px-6 text-sm sm:text-base font-semibold text-amber-950 shadow-xs backdrop-blur-md transition-all hover:bg-amber-100 hover:border-amber-400 cursor-pointer dark:border-amber-700/60 dark:bg-amber-950/40 dark:text-amber-200 dark:hover:bg-amber-900/50 whitespace-nowrap shrink-0"
              >
                <span>Start Role Matching</span>
                <ChevronDown className="h-4 w-4 shrink-0 text-amber-700 dark:text-amber-400 transition-transform group-hover:translate-y-0.5" />
              </button>
            </Magnetic>
            <Magnetic>
              <a
                href="#paths"
                className="group inline-flex h-11 sm:h-12 items-center justify-center gap-1.5 rounded-full px-5 text-sm sm:text-base font-semibold text-slate-600 hover:text-slate-950 hover:bg-slate-100/70 dark:text-zinc-400 dark:hover:text-white dark:hover:bg-zinc-800/70 transition-all whitespace-nowrap shrink-0"
              >
                <span>Explore Career Path</span>
                <ArrowRight className="h-3.5 w-3.5 shrink-0 transition-transform group-hover:translate-x-0.5" />
              </a>
            </Magnetic>
          </div>
        </div>
      </section>

      <section aria-label="Trending Roles" className="min-w-0 space-y-3 rounded-xl border border-slate-200 p-4 dark:border-zinc-800">
        <h2 className="font-semibold">Trending Roles</h2>
        {marketSummary.isPending ? (
          <p role="status">Loading market evidence…</p>
        ) : marketSummary.isError ? (
          <p role="status">Market evidence is temporarily unavailable.</p>
        ) : (
          <>
            <p className="text-sm">{(marketSummary.data?.total_unique_postings ?? 0).toLocaleString()} recorded postings across all roles.</p>
            {marketRoles.length === 0 ? (
              <p className="text-sm">No recorded market segments match roles with technology stacks.</p>
            ) : (
              <div className="trending-role-rows space-y-2">
                {[0, 1].map((row) => {
                  const roles = marketRoles.filter((_, index) => index % 2 === row);
                  const rowRoles = roles.length ? roles : marketRoles;
                  return (
                    <div key={row} className="trending-role-row overflow-hidden">
                      <div className={`animate-marquee trending-role-track${row === 1 ? " trending-role-track-reverse" : ""}`}>
                        {[false, true].map((copy) => (
                          <ul key={String(copy)} aria-hidden={copy || !roles.length || undefined}
                            className={`trending-role-group${copy ? " trending-role-copy" : ""}`}>
                            {rowRoles.map(({ segment, roleName, taxonomyDomain }) => (
                              <li key={roleName}>
                                <button type="button"
                                  tabIndex={copy || !roles.length ? -1 : undefined}
                                  aria-pressed={normalizeQuery(jobRole) === normalizeQuery(roleName)}
                                  className="rounded-lg border px-3 py-2 text-sm focus-visible:outline focus-visible:outline-2 focus-visible:-outline-offset-2 aria-pressed:border-indigo-600 aria-pressed:bg-indigo-50 dark:aria-pressed:bg-indigo-950"
                                  onClick={() => handleSelectRoleAndAutoLoad(roleName, null, taxonomyDomain, segment.industry)}>
                                  {roleName} · {segment.unique_postings.toLocaleString()} postings in {segment.geography}
                                </button>
                              </li>
                            ))}
                          </ul>
                        ))}
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </>
        )}
      </section>

      {/* 4. Career Path Section */}
      <section id="paths" className="space-y-4 sm:space-y-6">
        <div>
          <div className="text-xs font-mono font-bold uppercase tracking-widest text-[#9CA3AF]">
            CAREER PATH
          </div>
          <h2 className="mt-1 text-2xl sm:text-4xl font-extrabold tracking-tight text-[#F3F4F6]">
            Two career paths. One truth.
          </h2>
        </div>

        <div className="grid grid-cols-1 gap-4 sm:gap-6 md:grid-cols-2">
          <TiltCard
            onClick={() => {
              setExperienceLevel("Fresher");
              scrollToBuilder();
            }}
            className="group cursor-pointer rounded-2xl border border-slate-200/80 bg-white p-5 sm:p-8 shadow-sm transition hover:border-slate-400 hover:shadow-md dark:border-zinc-800 dark:bg-zinc-900 dark:hover:border-zinc-600"
          >
            <div className="flex h-full flex-col justify-between space-y-4 sm:space-y-6">
              <div>
                <h3 className="text-xl sm:text-2xl font-bold text-[#F3F4F6] group-hover:text-slate-700 dark:group-hover:text-zinc-300 transition-colors">
                  Fresher Pathway
                </h3>
                <p className="mt-2 sm:mt-3 text-xs sm:text-sm text-[#9CA3AF] leading-relaxed">
                  Role-specific knowledge and practical tasks calibrated to entry-level work. Zero assumptions, step-by-step verified foundations.
                </p>
              </div>
              <div className="flex items-center gap-1.5 text-xs font-bold text-[#F3F4F6] group-hover:text-slate-950 dark:group-hover:text-white">
                <span>Start Fresher Pathway</span>
                <ArrowRight className="h-3.5 w-3.5 transition-transform group-hover:translate-x-1" />
              </div>
            </div>
          </TiltCard>

          <TiltCard
            onClick={() => {
              setExperienceLevel("Experienced");
              scrollToBuilder();
            }}
            className="group cursor-pointer rounded-2xl border border-slate-200/80 bg-white p-5 sm:p-8 shadow-sm transition hover:border-slate-400 hover:shadow-md dark:border-zinc-800 dark:bg-zinc-900 dark:hover:border-zinc-600"
          >
            <div className="flex h-full flex-col justify-between space-y-4 sm:space-y-6">
              <div>
                <h3 className="text-xl sm:text-2xl font-bold text-[#F3F4F6] group-hover:text-slate-700 dark:group-hover:text-zinc-300 transition-colors">
                  Experienced Professional
                </h3>
                <p className="mt-2 sm:mt-3 text-xs sm:text-sm text-[#9CA3AF] leading-relaxed">
                  Skills calibrated to Mid-Level, Senior or Lead, with evidence-backed proficiencies, architectural rubrics, and executive scope.
                </p>
              </div>
              <div className="flex items-center gap-1.5 text-xs font-bold text-[#F3F4F6] group-hover:text-slate-950 dark:group-hover:text-white">
                <span>Start Experienced Pathway</span>
                <ArrowRight className="h-3.5 w-3.5 transition-transform group-hover:translate-x-1" />
              </div>
            </div>
          </TiltCard>
        </div>
      </section>

      {/* 5. How It Works Section */}
      <section id="how" className="space-y-4 sm:space-y-6">
        <div>
          <div className="text-xs font-mono font-bold uppercase tracking-widest text-indigo-600 dark:text-indigo-400">
            HOW IT WORKS
          </div>
          <h2 className="mt-1 text-2xl sm:text-4xl font-extrabold tracking-tight text-[#F3F4F6]">
            From role to roadmap.
          </h2>
        </div>

        <div className="grid grid-cols-1 gap-4 sm:gap-6 md:grid-cols-3">
          <div className="rounded-2xl border border-slate-200/80 bg-white p-5 sm:p-6 shadow-sm dark:border-zinc-800 dark:bg-zinc-900">
            <div className="text-4xl sm:text-5xl font-black text-slate-300 dark:text-zinc-700">01</div>
            <h4 className="mt-2.5 sm:mt-3 text-base sm:text-lg font-bold text-[#F3F4F6]">Pick a role</h4>
            <p className="mt-1.5 sm:mt-2 text-xs sm:text-sm text-[#9CA3AF] leading-relaxed">
              Search any role or abbreviation across 18 domains with real-time synonyms and suggestions.
            </p>
          </div>

          <div className="rounded-2xl border border-slate-200/80 bg-white p-5 sm:p-6 shadow-sm dark:border-zinc-800 dark:bg-zinc-900">
            <div className="text-4xl sm:text-5xl font-black text-slate-300 dark:text-zinc-700">02</div>
            <h4 className="mt-2.5 sm:mt-3 text-base sm:text-lg font-bold text-[#F3F4F6]">See the evidence</h4>
            <p className="mt-1.5 sm:mt-2 text-xs sm:text-sm text-[#9CA3AF] leading-relaxed">
              Explore skills, required proficiency levels, and the verified sources and industry rubrics behind them.
            </p>
          </div>

          <div className="rounded-2xl border border-slate-200/80 bg-white p-5 sm:p-6 shadow-sm dark:border-zinc-800 dark:bg-zinc-900">
            <div className="text-4xl sm:text-5xl font-black text-slate-300 dark:text-zinc-700">03</div>
            <h4 className="mt-2.5 sm:mt-3 text-base sm:text-lg font-bold text-[#F3F4F6]">Close the gap</h4>
            <p className="mt-1.5 sm:mt-2 text-xs sm:text-sm text-[#9CA3AF] leading-relaxed">
              Compare directly to employee profiles, benchmark market demand, and generate customized learning plans.
            </p>
          </div>
        </div>
      </section>

      {/* 2-Column Hero layout styled after Jobright.ai */}
      <section className="grid grid-cols-1 items-start gap-6 md:gap-8 lg:grid-cols-12 lg:gap-10">
        {/* Left Column: Product Mockup Browser Window containing Market Insights preview & #framework-builder */}
        <div className="lg:col-span-7 space-y-4">
          <div className="overflow-hidden rounded-2xl border border-slate-300/80 bg-white shadow-xl dark:border-zinc-800 dark:bg-zinc-900">
            {/* macOS Browser Window Dots Bar */}
            <div className="flex items-center justify-between border-b border-slate-200/90 bg-slate-100/90 px-4 py-2.5 dark:border-zinc-800 dark:bg-zinc-800/80">
              <div className="flex items-center gap-2">
                <span className="h-3 w-3 rounded-full bg-[#ff5f56] inline-block shadow-sm" />
                <span className="h-3 w-3 rounded-full bg-[#ffbd2e] inline-block shadow-sm" />
                <span className="h-3 w-3 rounded-full bg-[#27c93f] inline-block shadow-sm" />
              </div>
              <span className="text-[11px] font-mono font-medium text-slate-500">
                roleskill/generator
              </span>
              <div className="w-10" />
            </div>

            {/* Market Insights Visual Preview (matching the Jobright mockup in the screenshot) */}
            <div className="border-b border-slate-200/90 bg-gradient-to-b from-slate-50/70 to-white p-4 dark:border-zinc-800 dark:from-zinc-900 dark:to-zinc-950">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div className="max-w-md">
                  <h3 className="text-base font-bold text-[#F3F4F6]">
                    Market insights
                  </h3>
                  <p className="mt-0.5 text-xs text-[#9CA3AF] leading-snug">
                    Market measures are shown only when supported by permitted, non-synthetic job descriptions for the selected role and period.
                  </p>
                </div>
                <div className="relative">
                  <button
                    type="button"
                    onClick={() => {
                      const el = document.getElementById("job-role-input");
                      el?.focus();
                      el?.scrollIntoView({ behavior: "smooth", block: "center" });
                    }}
                    className="group relative inline-flex items-center gap-1.5 rounded-full bg-[#6366F1] hover:bg-[#4F46E5] px-4 py-1.5 text-xs font-bold text-[#ffffff] shadow-md shadow-[#6366F1]/30 transition-all hover:scale-[1.03] cursor-pointer"
                  >
                    <span>Start Role Matching</span>
                    <ArrowRight className="h-3.5 w-3.5 transition-transform group-hover:translate-x-0.5" />
                  </button>
                </div>
              </div>

              <p className="mt-3 text-xs text-slate-500">Select a role to inspect its requirements, source evidence and any calculated market trends.</p>
            </div>

            {/* The live interactive framework generator card `#framework-builder` */}
            <div id="framework-builder" className="bg-white p-5 sm:p-6 space-y-6 dark:bg-zinc-900">
              <div
                id="tour-pathways"
                role="group"
                aria-label="Experience level pathways"
                className="grid grid-cols-1 gap-3 sm:grid-cols-2"
              >
                <button
                  type="button"
                  onClick={() => setExperienceLevel(experienceLevel === "Fresher" ? "" : "Fresher")}
                  aria-pressed={experienceLevel === "Fresher"}
                  className={`rsf-card-lift cursor-pointer rounded-lg border p-4 text-left transition ${experienceLevel === "Fresher"
                    ? "border-indigo-600 bg-indigo-50 ring-1 ring-indigo-600 dark:border-indigo-500 dark:bg-indigo-950/50 dark:ring-indigo-500/30"
                    : "border-slate-200 bg-slate-50 hover:border-indigo-300 dark:border-zinc-800 dark:bg-zinc-800/60 dark:hover:border-zinc-700"
                    }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-sm font-semibold text-[#F3F4F6]">Fresher Pathway</span>
                    <span className="rounded border border-slate-300 bg-white px-2 py-0.5 text-[11px] font-medium text-slate-700 dark:border-zinc-700 dark:bg-zinc-800 dark:text-slate-300">
                      Guided execution
                    </span>
                  </div>
                  <p className="mt-1 text-xs text-[#9CA3AF]">
                    Calibrates role-specific knowledge and practical tasks to entry-level work. Communication competencies require role context.
                  </p>
                </button>

                <button
                  type="button"
                  onClick={() =>
                    setExperienceLevel(experienceLevel === "Experienced" ? "" : "Experienced")
                  }
                  aria-pressed={experienceLevel === "Experienced"}
                  className={`rsf-card-lift cursor-pointer rounded-lg border p-4 text-left transition ${experienceLevel === "Experienced"
                    ? "border-indigo-600 bg-indigo-50 ring-1 ring-indigo-600 dark:border-indigo-500 dark:bg-indigo-950/50 dark:ring-indigo-500/30"
                    : "border-slate-200 bg-slate-50 hover:border-indigo-300 dark:border-zinc-800 dark:bg-zinc-800/60 dark:hover:border-zinc-700"
                    }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-sm font-semibold text-[#F3F4F6]">
                      Experienced Professional Pathway
                    </span>
                    <span className="rounded border border-slate-300 bg-white px-2 py-0.5 text-[11px] font-medium text-slate-700 dark:border-zinc-700 dark:bg-zinc-800 dark:text-slate-300">
                      Seniority-Scaled
                    </span>
                  </div>
                  <p className="mt-1 text-xs text-[#9CA3AF]">
                    Generates Role-Specific skills calibrated to Mid-Level, Senior, or Lead seniority.
                  </p>
                </button>
              </div>

              <form onSubmit={handleSubmit} className="space-y-5">
                <div className="grid grid-cols-1 gap-3 sm:grid-cols-2" aria-label="Role discovery filters">
                  <label className="text-xs font-semibold text-[#9CA3AF]" htmlFor="pathway-filter">
                    Career pathway
                    <select
                      id="pathway-filter"
                      value={pathway}
                      onChange={(e) => setPathway(e.target.value)}
                      className="mt-1 block w-full rounded-md border border-slate-300 bg-white px-2.5 py-2 text-sm font-normal text-slate-900 dark:border-zinc-700 dark:bg-zinc-800 dark:text-slate-100"
                    >
                      <option value="">All pathways</option>
                      <option value="individual_contributor">Individual contributor</option>
                      <option value="management">Management</option>
                      <option value="technical_specialist">Technical specialist</option>
                      <option value="executive">Executive</option>
                    </select>
                  </label>
                  <label className="text-xs font-semibold text-[#9CA3AF]" htmlFor="specialization-filter">
                    Specialization
                    <select
                      id="specialization-filter"
                      value={specializationFilter}
                      onChange={(e) => setSpecializationFilter(e.target.value)}
                      className="mt-1 block w-full rounded-md border border-slate-300 bg-white px-2.5 py-2 text-sm font-normal text-slate-900 dark:border-zinc-700 dark:bg-zinc-800 dark:text-slate-100"
                    >
                      <option value="">All specializations</option>
                      {availableStacks.map((stack) => <option key={stack.name} value={stack.name}>{stack.name}</option>)}
                    </select>
                  </label>
                </div>
                {experienceLevel === "Experienced" && (
                  <div className="flex flex-wrap items-center gap-3 rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 text-xs dark:border-zinc-800 dark:bg-zinc-800/60">
                    <label htmlFor="seniority-select" className="font-semibold text-[#F3F4F6]">
                      Seniority Level:
                    </label>
                    <select
                      id="seniority-select"
                      value={seniority}
                      onChange={(e) => setSeniority(e.target.value)}
                      className="rounded-md border border-slate-300 bg-white px-2.5 py-1 text-xs text-slate-900 dark:border-zinc-700 dark:bg-zinc-800 dark:text-slate-100"
                    >
                      <option value="">Mid-Level (Default)</option>
                      <option value="Junior">Junior</option>
                      <option value="Mid-Level">Mid-Level</option>
                      <option value="Senior">Senior</option>
                      <option value="Lead">Lead / Principal</option>
                    </select>
                  </div>
                )}

                <div id="tour-role-search">
                  <label htmlFor="job-role-input" className="block text-sm font-bold text-[#F3F4F6]">
                    Job Role
                  </label>
                  <div className="mt-2 flex flex-col gap-3 sm:flex-row">
                    <div className="relative flex-1">
                      <Search className="absolute left-3.5 top-3.5 h-4 w-4 text-[#9CA3AF]" />
                      <input
                        id="job-role-input"
                        aria-label="Job Role"
                        type="text"
                        required
                        list="kb-role-suggestions"
                        value={jobRole}
                        onChange={(e) => {
                          setJobRole(e.target.value);
                          if (canonicalRoleId || confirmedCanonical || contextAutoFilled) {
                            setDomain("");
                            setIndustry("");
                            setSeniority("");
                            setContextAutoFilled(false);
                          }
                          setCanonicalRoleId(null);
                          setConfirmedCanonical(null);
                          setOriginalQuery(null);
                          setClarification(null);
                          setFormError(null);
                        }}
                        placeholder="e.g. Financial Data Analyst, Java Developer, JR, SR, FULL STACK..."
                        className="w-full rounded-xl border border-slate-300 bg-white py-2.5 pl-10 pr-3.5 text-sm text-slate-900 placeholder:text-slate-400 focus:border-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-600/20 dark:border-zinc-700 dark:bg-zinc-800 dark:text-white dark:placeholder:text-zinc-500 shadow-2xs"
                      />
                    </div>
                    <datalist id="kb-role-suggestions">
                      {(suggestionsQuery.data ?? []).map((s, idx) => (
                        <option
                          key={`${s.role_name}-${s.domain}-${s.industry}-${idx}`}
                          value={s.role_name}
                        >{`${s.domain} · ${s.industry}`}</option>
                      ))}
                    </datalist>
                    <button
                      type="submit"
                      disabled={generateMutation.isPending}
                      className="inline-flex items-center justify-center gap-2 rounded-xl bg-[#6366F1] hover:bg-[#4F46E5] px-6 py-2.5 text-sm font-bold text-[#ffffff] shadow-md shadow-[#6366F1]/30 transition-all hover:scale-[1.02] active:scale-[0.98] focus:outline-none focus-visible:ring-2 focus-visible:ring-[#6366F1] disabled:opacity-60 cursor-pointer"
                    >
                      <Zap className="h-4 w-4 text-[#ffffff]" />
                      <span>{generateMutation.isPending ? "Generating..." : "Generate Framework"}</span>
                    </button>
                  </div>
                  {confirmedCanonical && (
                    <div className="mt-2.5 flex items-center justify-between gap-2 rounded-xl border border-blue-200 bg-blue-50/80 px-3.5 py-2 text-xs dark:border-blue-900/60 dark:bg-blue-950/40 shadow-2xs">
                      <div className="flex items-center gap-2 flex-wrap">
                        <span className="font-mono text-[10px] font-bold text-blue-700 dark:text-blue-300 bg-blue-100 dark:bg-blue-900/50 px-1.5 py-0.5 rounded">
                          [{confirmedCanonical.canonical_role_id}]
                        </span>
                        <span className="font-bold text-blue-950 dark:text-blue-100">
                          {confirmedCanonical.display_title}
                        </span>
                        <span className="text-[#9CA3AF]">
                          · {confirmedCanonical.domain} ({confirmedCanonical.seniority})
                        </span>
                      </div>
                      <button
                        type="button"
                        onClick={() => {
                          setConfirmedCanonical(null);
                          setCanonicalRoleId(null);
                          setOriginalQuery(null);
                        }}
                        className="text-[11px] font-semibold text-blue-700 hover:underline dark:text-blue-300 cursor-pointer"
                      >
                        Reset
                      </button>
                    </div>
                  )}
                </div>

                <div className="flex flex-wrap items-center gap-1.5 text-xs">
                  <span className="mr-1 text-[#9CA3AF] font-semibold">Quick fill:</span>
                  {SAMPLE_ROLES.map((sample) => (
                    <button
                      key={sample}
                      type="button"
                      disabled={generateMutation.isPending}
                      onClick={() => {
                        handleSelectRoleAndAutoLoad(sample);
                      }}
                      className="rounded-full border border-slate-200/90 bg-white px-3 py-1 font-medium text-slate-700 shadow-2xs transition-all hover:border-blue-400 hover:bg-blue-50/70 hover:text-blue-700 focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 disabled:opacity-60 dark:border-zinc-800 dark:bg-zinc-850 dark:text-zinc-300 dark:hover:border-blue-500 dark:hover:bg-blue-950/40 dark:hover:text-blue-300 cursor-pointer"
                    >
                      {sample}
                    </button>
                  ))}
                </div>

                {expandedSearchQuery.data && (
                  <div
                    role="region"
                    aria-label="Expanded keyword search matches"
                    className="rounded-lg border border-indigo-200 bg-indigo-50/70 p-4 text-xs space-y-3 dark:border-indigo-950 dark:bg-zinc-900/90"
                  >
                    {/* Unambiguous Abbreviation Resolution Confirmation */}
                    {expandedSearchQuery.data.resolution && expandedSearchQuery.data.resolution.requires_confirmation && (
                      <div
                        role="region"
                        aria-label="Recognized Abbreviation Resolution"
                        className="rounded-lg border border-emerald-300 bg-emerald-50/90 p-3.5 text-xs shadow-xs dark:border-emerald-800 dark:bg-emerald-950/40"
                      >
                        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
                          <div>
                            <p className="font-bold text-emerald-950 dark:text-emerald-200 flex items-center gap-1.5">
                              <span className="text-sm">✨</span> Recognized Abbreviation: <span className="font-mono">{expandedSearchQuery.data.resolution.query}</span> → {expandedSearchQuery.data.resolution.display_title}
                            </p>
                            <p className="mt-0.5 text-[11px] text-emerald-800/90 dark:text-emerald-300/80">
                              Classified under <strong>{expandedSearchQuery.data.resolution.domain}</strong> · {expandedSearchQuery.data.resolution.industry} ({expandedSearchQuery.data.resolution.seniority})
                            </p>
                          </div>
                          <button
                            type="button"
                            onClick={() => {
                              const res = expandedSearchQuery.data.resolution!;
                              setJobRole(res.canonical_title!);
                              setCanonicalRoleId(res.canonical_role_id || null);
                              setOriginalQuery(jobRole.trim());
                              setDomain(res.domain || "");
                              setIndustry(res.industry || "");
                              setSeniority(res.seniority || "");
                              setContextAutoFilled(true);
                              setConfirmedCanonical({
                                canonical_role_id: res.canonical_role_id || "",
                                canonical_title: res.canonical_title || "",
                                display_title: res.canonical_title || "",
                                abbreviation: res.abbreviation,
                                domain: res.domain || "",
                                industry: res.industry || "",
                                seniority: res.seniority || "",
                              });
                              setClarification(null);
                            }}
                            className="shrink-0 rounded-md bg-emerald-700 px-3 py-1.5 text-xs font-bold text-white shadow-xs hover:bg-emerald-800 transition cursor-pointer"
                          >
                            Confirm {expandedSearchQuery.data.resolution.canonical_title}
                          </button>
                        </div>
                      </div>
                    )}

                    {/* Ambiguity Clarification Candidates Selection */}
                    {!clarification && expandedSearchQuery.data.clarification?.candidates && expandedSearchQuery.data.clarification.candidates.length > 0 && (
                      <div
                        role="dialog"
                        aria-label="Role Ambiguity Disambiguation"
                        className="rounded-lg border border-amber-300 bg-amber-50/90 p-4 shadow-sm dark:border-amber-800 dark:bg-zinc-900 space-y-2.5"
                      >
                        <div className="flex items-start justify-between gap-2">
                          <div>
                            <p className="text-xs font-bold text-amber-950 dark:text-amber-200 flex items-center gap-1.5">
                              <span className="text-base">❓</span> Which role did you mean?
                            </p>
                            <p className="text-[11px] text-amber-900/80 dark:text-amber-300/80 mt-0.5">
                              The role or abbreviation &ldquo;<strong>{jobRole.trim()}</strong>&rdquo; has multiple standard interpretations across industries. Please choose:
                            </p>
                          </div>
                        </div>
                        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2.5 pt-1">
                          {expandedSearchQuery.data.clarification.candidates.map((cand) => (
                            <button
                              key={cand.canonical_role_id}
                              type="button"
                              onClick={() => {
                                setJobRole(cand.canonical_title);
                                setCanonicalRoleId(cand.canonical_role_id);
                                setOriginalQuery(jobRole.trim());
                                setDomain(cand.domain);
                                setIndustry(cand.industry);
                                setSeniority(cand.seniority);
                                setContextAutoFilled(true);
                                setConfirmedCanonical(cand);
                                setClarification(null);
                              }}
                              className="group rsf-card-lift cursor-pointer flex flex-col justify-between rounded-lg border border-amber-200 bg-white p-3 text-left transition hover:border-amber-500 hover:shadow-md dark:border-zinc-800 dark:bg-zinc-800 dark:hover:border-amber-500"
                            >
                              <div>
                                <div className="flex items-center justify-between gap-1">
                                  <span className="font-bold text-xs text-slate-900 group-hover:text-amber-700 dark:text-white dark:group-hover:text-amber-300">
                                    {cand.display_title || cand.canonical_title}
                                  </span>
                                  <span className="shrink-0 rounded-full bg-amber-100 px-2 py-0.5 text-[9px] font-bold text-amber-900 dark:bg-amber-900/60 dark:text-amber-200">
                                    {cand.seniority}
                                  </span>
                                </div>
                                <p className="text-[10px] text-slate-600 font-medium mt-1 dark:text-slate-400">
                                  {cand.domain} · {cand.industry}
                                </p>
                              </div>
                              {cand.disambiguation_hint && (
                                <p className="mt-2 text-[10px] leading-tight text-amber-900/90 dark:text-amber-300/90 italic">
                                  {cand.disambiguation_hint}
                                </p>
                              )}
                            </button>
                          ))}
                        </div>
                      </div>
                    )}

                    {expandedSearchQuery.data.specializations && (
                      <div className="rounded-lg border border-indigo-300 bg-white p-3.5 shadow-xs dark:border-zinc-800 dark:bg-zinc-850 dark:bg-zinc-900">
                        <div className="flex items-start justify-between gap-2">
                          <div>
                            <p className="text-xs font-bold text-indigo-950 dark:text-indigo-300 flex items-center gap-1.5">
                              <span className="text-sm">🎯</span> Select Specialized Stack for {expandedSearchQuery.data.specializations.umbrella_title}
                            </p>
                            <p className="text-[11px] text-[#9CA3AF] mt-0.5">
                              {expandedSearchQuery.data.specializations.description}
                            </p>
                          </div>
                        </div>
                        <div className="mt-3 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2.5">
                          {expandedSearchQuery.data.specializations.specializations.map((spec, sIdx) => (
                            <button
                              key={`${spec.role_name}-${sIdx}`}
                              type="button"
                              disabled={generateMutation.isPending}
                              onClick={() => {
                                handleSelectRoleAndAutoLoad(
                                  spec.role_name,
                                  null,
                                  spec.domain,
                                  spec.industry
                                );
                              }}
                              className="group rsf-card-lift cursor-pointer flex flex-col justify-between rounded-lg border border-slate-200 bg-slate-50/80 p-2.5 text-left transition hover:border-indigo-500 hover:bg-white hover:shadow-sm disabled:opacity-60 dark:border-zinc-800 dark:bg-zinc-800/80 dark:hover:border-indigo-500 dark:hover:bg-zinc-800"
                            >
                              <div>
                                <div className="flex items-center justify-between gap-1">
                                  <span className="font-semibold text-xs text-slate-900 group-hover:text-indigo-700 dark:text-white dark:group-hover:text-indigo-300">
                                    {spec.role_name}
                                  </span>
                                  {spec.badge && (
                                    <span className="shrink-0 rounded-full bg-indigo-100 px-2 py-0.5 text-[9px] font-bold text-indigo-800 dark:border dark:border-indigo-800 dark:bg-indigo-950 dark:text-indigo-300">
                                      {spec.badge}
                                    </span>
                                  )}
                                </div>
                                <p className="text-[10px] text-slate-500 font-medium mt-0.5 dark:text-slate-400">{spec.stack_name}</p>
                              </div>
                              <div className="mt-2 flex flex-wrap gap-1">
                                {spec.key_technologies.slice(0, 4).map((tech: string) => (
                                  <span key={tech} className="rounded bg-white border border-slate-200 px-1.5 py-0.5 text-[9px] text-slate-700 font-mono dark:border-zinc-700 dark:bg-zinc-900 dark:text-zinc-300">
                                    {tech}
                                  </span>
                                ))}
                              </div>
                            </button>
                          ))}
                        </div>
                      </div>
                    )}

                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <p className="font-semibold text-[#F3F4F6]">
                        Matching roles ({expandedSearchQuery.data.results.length})
                      </p>
                      {expandedSearchQuery.data.expanded_terms.length > 1 && (
                        <p className="text-[#9CA3AF]">
                          Expanded keywords:{" "}
                          <span className="font-mono text-indigo-700 dark:text-indigo-400">
                            {expandedSearchQuery.data.expanded_terms.join(", ")}
                          </span>
                        </p>
                      )}
                    </div>

                    {expandedSearchQuery.data.results.length === 0 ? (
                      expandedSearchQuery.data.resolution?.is_plausible === false ? (
                        <div className="mt-3 rounded-lg border border-rose-200 bg-rose-50/70 p-4 dark:border-rose-900/50 dark:bg-rose-950/30 space-y-2">
                          <div className="flex items-start gap-2.5">
                            <span className="text-xl">⚠️</span>
                            <div>
                              <h3 className="text-xs font-bold text-rose-900 dark:text-rose-200">
                                Invalid or unrecognized occupation title: &ldquo;{jobRole}&rdquo;
                              </h3>
                              <p className="mt-0.5 text-[11px] text-rose-700 dark:text-rose-300">
                                {expandedSearchQuery.data.resolution?.message ||
                                  "Enter a real occupational title, abbreviation, or domain role. Nonsensical inputs cannot generate frameworks."}
                              </p>
                            </div>
                          </div>
                        </div>
                      ) : (
                      <div className="mt-3 rounded-lg border border-amber-200 bg-amber-50/60 p-4 dark:border-amber-900/40 dark:bg-zinc-900/90 space-y-3">
                        <div className="flex items-start gap-2.5">
                          <span className="text-xl">🔍</span>
                          <div>
                            <h3 className="text-xs font-bold text-[#F3F4F6]">
                              Generate a draft for &ldquo;{jobRole}&rdquo;
                            </h3>
                            <p className="mt-0.5 text-[11px] text-[#9CA3AF]">
                              Domain and industry are optional. Suggested skills require review.
                            </p>
                          </div>
                        </div>

                        <button
                          type="button"
                          onClick={() => submitWithContext()}
                          disabled={generateMutation.isPending}
                          className="rounded-md bg-indigo-700 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-800 disabled:opacity-60"
                        >
                          {generateMutation.isPending ? "Generating draft…" : "Generate AI Draft"}
                        </button>

                        {!showRoleRequestForm && !roleRequestSubmittedId && (
                          <div className="flex flex-wrap items-center gap-2 pt-1">
                            <button
                              type="button"
                              onClick={() => {
                                setRoleRequestTitle(jobRole.trim());
                                setRoleRequestIndustry(industry || "");
                                setRoleRequestDomain(domain || "");
                                setShowRoleRequestForm(true);
                              }}
                              className="rounded-md bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white shadow-xs hover:bg-indigo-700 transition cursor-pointer"
                            >
                              + Request Role Addition (Authorized Review)
                            </button>
                          </div>
                        )}

                        {roleRequestSubmittedId && (
                          <div className="rounded-md border border-emerald-300 bg-emerald-50 p-3 text-xs text-emerald-950 dark:border-emerald-800 dark:bg-emerald-950/40 dark:text-emerald-200">
                            <p className="font-bold flex items-center gap-1.5">
                              <span>✅</span> Role request #{roleRequestSubmittedId} submitted!
                            </p>
                            <p className="mt-0.5 text-[11px] text-emerald-800 dark:text-emerald-300">
                              Your request for &ldquo;{roleRequestTitle}&rdquo; has been persisted to the taxonomy review queue. A taxonomy administrator will evaluate canonical definitions before publishing.
                            </p>
                          </div>
                        )}

                        {showRoleRequestForm && !roleRequestSubmittedId && (
                          <div className="rounded-md border border-slate-200 bg-white p-3.5 shadow-xs dark:border-zinc-800 dark:bg-zinc-850 space-y-2.5">
                            <div className="flex items-center justify-between">
                              <span className="text-xs font-bold text-[#F3F4F6]">
                                Submit Role for Taxonomy Review
                              </span>
                              <button
                                type="button"
                                onClick={() => setShowRoleRequestForm(false)}
                                className="text-[11px] text-slate-500 hover:text-slate-700 dark:text-slate-400"
                              >
                                Cancel
                              </button>
                            </div>

                            {roleRequestError && (
                              <p className="text-[11px] text-red-600 dark:text-red-400 font-medium">
                                {roleRequestError}
                              </p>
                            )}

                            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs">
                              <div>
                                <label className="block text-[10px] font-semibold text-[#9CA3AF]">
                                  Requested Role Title *
                                </label>
                                <input
                                  type="text"
                                  value={roleRequestTitle}
                                  onChange={(e) => setRoleRequestTitle(e.target.value)}
                                  required
                                  className="mt-1 w-full rounded border border-slate-300 px-2 py-1 text-xs text-slate-900 dark:border-zinc-700 dark:bg-zinc-800 dark:text-white"
                                />
                              </div>
                              <div>
                                <label className="block text-[10px] font-semibold text-[#9CA3AF]">
                                  Target Industry
                                </label>
                                <input
                                  type="text"
                                  list="kb-industries"
                                  value={roleRequestIndustry}
                                  onChange={(e) => setRoleRequestIndustry(e.target.value)}
                                  placeholder="e.g. Food Processing, Manufacturing"
                                  className="mt-1 w-full rounded border border-slate-300 px-2 py-1 text-xs text-slate-900 dark:border-zinc-700 dark:bg-zinc-800 dark:text-white"
                                />
                              </div>
                              <div>
                                <label className="block text-[10px] font-semibold text-[#9CA3AF]">
                                  Target Domain
                                </label>
                                <input
                                  type="text"
                                  list="kb-domains"
                                  value={roleRequestDomain}
                                  onChange={(e) => setRoleRequestDomain(e.target.value)}
                                  placeholder="e.g. Food Safety & QA"
                                  className="mt-1 w-full rounded border border-slate-300 px-2 py-1 text-xs text-slate-900 dark:border-zinc-700 dark:bg-zinc-800 dark:text-white"
                                />
                              </div>
                              <div>
                                <label className="block text-[10px] font-semibold text-[#9CA3AF]">
                                  Requested Seniority
                                </label>
                                <select
                                  value={roleRequestSeniority}
                                  onChange={(e) => setRoleRequestSeniority(e.target.value)}
                                  className="mt-1 w-full rounded border border-slate-300 px-2 py-1 text-xs text-slate-900 dark:border-zinc-700 dark:bg-zinc-800 dark:text-white"
                                >
                                  <option value="Entry-level">Entry-level / Fresher</option>
                                  <option value="Junior">Junior</option>
                                  <option value="Mid-level">Mid-level</option>
                                  <option value="Senior">Senior</option>
                                  <option value="Lead">Lead / Principal</option>
                                  <option value="Executive">Executive</option>
                                </select>
                              </div>
                            </div>

                            <div>
                              <label className="block text-[10px] font-semibold text-[#9CA3AF]">
                                Rationale &amp; Competency Context
                              </label>
                              <textarea
                                rows={2}
                                value={roleRequestRationale}
                                onChange={(e) => setRoleRequestRationale(e.target.value)}
                                placeholder="Describe the operational scope, responsibilities or industry standards for this role..."
                                className="mt-1 w-full rounded border border-slate-300 px-2 py-1 text-xs text-slate-900 dark:border-zinc-700 dark:bg-zinc-800 dark:text-white"
                              />
                            </div>

                            <div className="flex justify-end gap-2 pt-1">
                              <button
                                type="button"
                                disabled={!roleRequestTitle.trim() || submitRoleRequestMutation.isPending}
                                onClick={() => {
                                  submitRoleRequestMutation.mutate({
                                    requested_role_title: roleRequestTitle.trim(),
                                    target_industry: roleRequestIndustry.trim() || undefined,
                                    target_domain: roleRequestDomain.trim() || undefined,
                                    requested_seniority: roleRequestSeniority || undefined,
                                    rationale: roleRequestRationale.trim() || undefined,
                                  });
                                }}
                                className="rounded bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700 disabled:opacity-50 cursor-pointer"
                              >
                                {submitRoleRequestMutation.isPending ? "Submitting..." : "Submit for Taxonomy Review"}
                              </button>
                            </div>
                          </div>
                        )}

                        {/* Dynamic specializations explorer pills */}
                        {dynamicSpecializationsQuery.data?.specializations && dynamicSpecializationsQuery.data.specializations.length > 0 && (
                          <div className="pt-2 border-t border-amber-200/60 dark:border-zinc-800">
                            <p className="text-[11px] font-semibold text-[#9CA3AF] mb-1.5">
                              Explore verified industry specializations:
                            </p>
                            <div className="flex flex-wrap gap-1.5">
                              {dynamicSpecializationsQuery.data.specializations.slice(0, 8).map((spec) => (
                                <button
                                  key={spec.id}
                                  type="button"
                                  disabled={generateMutation.isPending}
                                  onClick={() => {
                                    handleSelectRoleAndAutoLoad(
                                      spec.role_name,
                                      null,
                                      spec.domain,
                                      spec.industry
                                    );
                                  }}
                                  className="rounded-md border border-slate-300 bg-white px-2 py-1 text-[11px] text-slate-700 hover:border-indigo-500 hover:text-indigo-600 disabled:opacity-60 dark:border-zinc-700 dark:bg-zinc-800 dark:text-slate-200 cursor-pointer"
                                >
                                  <span className="font-medium">{spec.name}</span>
                                  <span className="text-[9px] text-[#9CA3AF] ml-1">({spec.industry})</span>
                                </button>
                              ))}
                            </div>
                          </div>
                        )}
                      </div>
                      )
                    ) : (
                      <>
                      {expandedSearchQuery.data.resolution?.status === "unknown" && expandedSearchQuery.data.resolution?.is_plausible !== false && (
                        <div className="mt-3 rounded-lg border border-amber-200 bg-amber-50/60 p-4 dark:border-amber-900/40 dark:bg-zinc-900/90 space-y-3">
                          <div>
                            <h3 className="text-xs font-bold text-[#F3F4F6]">Generate a draft for &ldquo;{jobRole}&rdquo;</h3>
                            <p className="mt-0.5 text-[11px] text-[#9CA3AF]">Related search results are not an approved framework. Any generated draft requires authorised review.</p>
                          </div>
                          <button type="button" onClick={() => submitWithContext()} disabled={generateMutation.isPending} className="rounded-md bg-indigo-700 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-800 disabled:opacity-60">
                            {generateMutation.isPending ? "Generating draft…" : "Generate AI Draft"}
                          </button>
                        </div>
                      )}
                      <div className="mt-2 grid grid-cols-1 gap-2 sm:grid-cols-2">
                        {expandedSearchQuery.data.results.slice(0, 8).map((item, itemIdx) => (
                          <button
                            key={`${item.role_name}-${item.domain}-${item.industry}-${itemIdx}`}
                            type="button"
                            disabled={generateMutation.isPending}
                            onClick={() => {
                              handleSelectRoleAndAutoLoad(
                                item.role_name,
                                item.canonical_role_id || null,
                                item.domain,
                                item.industry,
                                item.career_level
                              );
                            }}
                            className="rsf-card-lift cursor-pointer flex items-start justify-between gap-2 rounded-md border border-slate-200 bg-white p-2.5 text-left hover:border-indigo-300 disabled:opacity-60 dark:border-zinc-800 dark:bg-zinc-800/80 dark:hover:border-indigo-500 transition"
                          >
                            <div>
                              <div className="flex items-center gap-1.5">
                                <p className="font-semibold text-[#F3F4F6]">
                                  {item.display_title || item.role_name}
                                </p>
                                {item.match_type && <span className="rounded border px-1 text-[10px]">{item.match_type === "approved_alias" ? "Approved alias" : item.match_type === "exact" ? "Exact match" : "Related role"}</span>}
                                {item.badge && (
                                  <span className="rounded bg-indigo-100 px-1.5 py-0.2 text-[9px] font-semibold text-indigo-800 dark:border dark:border-indigo-800 dark:bg-indigo-950 dark:text-indigo-300">
                                    {item.badge}
                                  </span>
                                )}
                              </div>
                              <p className="text-[11px] text-[#9CA3AF]">
                                {item.domain} · {item.industry}
                              </p>
                            </div>
                            <span
                              className={`shrink-0 rounded px-1.5 py-0.5 text-[10px] font-medium ${item.source === "knowledge_base"
                                ? "bg-emerald-50 text-emerald-800 dark:border dark:border-emerald-800 dark:bg-emerald-950/80 dark:text-emerald-300"
                                : item.source === "canonical_taxonomy"
                                  ? "bg-amber-100 text-amber-900 border border-amber-300 dark:bg-amber-950 dark:text-amber-200 dark:border-amber-800"
                                  : item.source === "market_records"
                                    ? "bg-blue-100 text-blue-900 border border-blue-300 dark:bg-blue-950 dark:text-blue-200 dark:border-blue-800"
                                    : (item.source as string) === "specialization_engine"
                                      ? "bg-purple-50 text-purple-800 dark:border dark:border-purple-800 dark:bg-purple-950/80 dark:text-purple-300"
                                      : "bg-indigo-50 text-indigo-900 dark:border dark:border-indigo-800 dark:bg-indigo-950/80 dark:text-indigo-300"
                                }`}
                            >
                              {item.source === "knowledge_base"
                                ? "Verified KB"
                                : item.source === "canonical_taxonomy"
                                  ? "Canonical Taxonomy"
                                  : item.source === "market_records"
                                    ? "Live Postings"
                                    : (item.source as string) === "specialization_engine"
                                      ? "Specialization"
                                      : "Role Catalog"}
                            </span>
                          </button>
                        ))}
                      </div>
                      </>
                    )}
                  </div>
                )}

                {/* Progressive Disclosure: Advanced Framework Parameters (Domain, Industry, Geography, Stacks) */}
                <details className="group rounded-2xl border border-slate-200/90 bg-slate-50/70 p-4 transition-all dark:border-zinc-800 dark:bg-zinc-850/50">
                  <summary className="flex cursor-pointer items-center justify-between font-bold text-xs text-[#F3F4F6] select-none">
                    <span className="flex items-center gap-2">
                      <SlidersHorizontal className="h-4 w-4 text-indigo-600 dark:text-indigo-400" />
                      <span>Advanced Framework Parameters (Domain, Industry &amp; Stacks)</span>
                      {(domain || industry || selectedStacks.length > 0) && (
                        <span className="rounded-full bg-indigo-100 px-2 py-0.5 text-[10px] font-bold text-indigo-800 dark:bg-indigo-900/60 dark:text-indigo-200">
                          Active Parameters
                        </span>
                      )}
                    </span>
                    <span className="flex items-center gap-1 text-[11px] font-semibold text-indigo-600 dark:text-indigo-400 group-open:hidden">
                      <span>Configure</span>
                      <ChevronDown className="h-3.5 w-3.5" />
                    </span>
                  </summary>

                  <div className="mt-4 space-y-4 pt-3 border-t border-slate-200/80 dark:border-zinc-800">
                    <div id="tour-domain-stacks" className="rounded-lg border border-slate-200 bg-white p-4 space-y-4 dark:border-zinc-800 dark:bg-zinc-900/50">
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <h2 className="text-xs font-semibold uppercase tracking-wide text-[#9CA3AF]">
                          Domain, Industry &amp; Specialization Parameters
                        </h2>
                        {(domain || industry || selectedStacks.length > 0) && (
                          <button
                            type="button"
                            onClick={() => {
                              setDomain("");
                              setIndustry("");
                              setSelectedStacks([]);
                              setContextAutoFilled(false);
                            }}
                            className="text-[11px] font-medium text-indigo-700 dark:text-indigo-400 hover:underline cursor-pointer"
                          >
                            Reset parameters
                          </button>
                        )}
                      </div>

                      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                        <div>
                          <label htmlFor="tax-domain" className="block text-[11px] font-medium text-[#9CA3AF]">
                            Functional / IT Domain
                          </label>
                          <select
                            id="tax-domain"
                            value={domain}
                            onChange={(e) => {
                              setDomain(e.target.value);
                              setSelectedStacks([]);
                              setContextAutoFilled(false);
                            }}
                            className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-xs text-slate-900 dark:border-zinc-700 dark:bg-zinc-800 dark:text-slate-100"
                          >
                            <option value="">All Domains (or pick one of 18 IT Domains)</option>
                            {taxonomyDomains.map((d) => (
                              <option key={d.id} value={d.name}>
                                {d.name}
                              </option>
                            ))}
                          </select>
                        </div>

                        <div>
                          <label htmlFor="industry-select" className="block text-[11px] font-medium text-[#9CA3AF]">
                            Industry Context
                          </label>
                          <input
                            id="industry-select"
                            type="text"
                            list="kb-industries"
                            value={industry}
                            onChange={(e) => {
                              setIndustry(e.target.value);
                              setContextAutoFilled(false);
                            }}
                            placeholder="e.g. Financial Services, Healthcare, E-Commerce"
                            className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-xs text-slate-900 dark:border-zinc-700 dark:bg-zinc-800 dark:text-slate-100"
                          />
                          <datalist id="kb-industries">
                            {(filtersQuery.data?.industries ?? []).map((ind) => (
                              <option key={ind} value={ind} />
                            ))}
                          </datalist>
                        </div>
                      </div>

                      {availableStacks.length > 0 && (
                        <div>
                          <p className="text-[11px] font-medium text-[#9CA3AF]">
                            Specialization / Technology Stacks (affects required skills):
                          </p>
                          <div className="mt-1.5 flex flex-wrap gap-1.5">
                            {availableStacks.map((stk) => {
                              const active = selectedStacks.includes(stk.name);
                              return (
                                <button
                                  key={stk.id}
                                  type="button"
                                  onClick={() => toggleStack(stk.name)}
                                  aria-pressed={active}
                                  className={`rounded-full border px-2.5 py-1 text-[11px] font-medium transition cursor-pointer ${active
                                    ? "border-indigo-600 bg-indigo-600 text-white"
                                    : "border-slate-300 bg-white text-slate-700 hover:border-indigo-400 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 dark:hover:border-indigo-400"
                                    }`}
                                >
                                  {stk.name} ({stk.skill_count})
                                </button>
                              );
                            })}
                          </div>
                        </div>
                      )}

                      <div className="rounded-md border border-slate-100 bg-slate-50 p-2.5 text-[11px] text-slate-500 dark:border-zinc-800 dark:bg-zinc-850 flex items-center justify-between">
                        <span>Looking for job posting observation windows, regional demand, and emerging trends?</span>
                        <Link href="/market" className="font-semibold text-indigo-600 hover:underline dark:text-indigo-400 shrink-0 ml-2">
                          Open Market Intelligence →
                        </Link>
                      </div>
                    </div>
                  </div>
                </details>
              </form>

              {formError && (
                <div
                  ref={formErrorRef}
                  role="alert"
                  className="rounded-lg border border-red-200 bg-red-50 p-4 text-xs text-red-900 space-y-2 dark:border-red-900/50 dark:bg-red-950/40 dark:text-red-200"
                >
                  <p className="font-semibold">{formError}</p>
                  <details className="space-y-2">
                    <summary className="cursor-pointer font-semibold">Submit your framework for HR/Admin review</summary>
                    <p>Enter one competency per line: skill name | proficiency (1–5) | definition | supporting reference. References require administrator verification.</p>
                    <textarea aria-label="Manual framework competencies" className="w-full rounded border p-2 text-slate-900" rows={5}
                      value={manualCompetencies} onChange={e => setManualCompetencies(e.target.value)} />
                    <button type="button" onClick={() => manualMutation.mutate()} disabled={!manualCompetencies.trim() || manualMutation.isPending || manualMutation.isSuccess}
                      className="rounded bg-indigo-700 px-3 py-2 text-white disabled:opacity-50">
                      {manualMutation.isPending ? "Submitting…" : "Submit Framework for Review"}
                    </button>
                    {manualMutation.data && <p role="status">Framework {manualMutation.data.framework_pixel_id} submitted. Status: {manualMutation.data.approval_status}.</p>}
                  </details>
                  {!showRoleRequestForm && !roleRequestSubmittedId && jobRole.trim() && (
                    <div className="pt-1">
                      <button
                        type="button"
                        onClick={() => {
                          setRoleRequestTitle(jobRole.trim());
                          setRoleRequestIndustry(industry || "");
                          setRoleRequestDomain(domain || "");
                          setShowRoleRequestForm(true);
                        }}
                        className="rounded-md bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white shadow-xs hover:bg-indigo-700 transition cursor-pointer"
                      >
                        Submit &ldquo;{jobRole.trim()}&rdquo; for Manual HR/Admin Review
                      </button>
                    </div>
                  )}
                </div>
              )}

              {clarification && (
                <div
                  ref={clarificationRef}
                  role="region"
                  aria-label="Role context clarification"
                  className="rounded-lg border border-amber-300 bg-amber-50/90 p-4 text-sm text-amber-950 dark:border-amber-700/60 dark:bg-amber-950/40 dark:text-amber-200 space-y-3"
                >
                  <div className="flex items-center gap-2">
                    <span className="rounded bg-amber-200 px-2 py-0.5 text-xs font-bold uppercase tracking-wider text-amber-900 dark:bg-amber-900/60 dark:text-amber-200">
                      Clarification needed
                    </span>
                  </div>
                  <div>
                    <p className="font-bold text-amber-900 dark:text-amber-200 flex items-center gap-1.5">
                      <span>❓</span> {clarification.question || "Which role did you mean?"}
                    </p>
                    <p className="mt-0.5 text-xs text-amber-800/90 dark:text-amber-300/80">
                      {clarification.candidates?.length
                        ? "Select the role you meant to continue."
                        : "Add context to help identify the role."}
                    </p>
                  </div>

                  {clarification.candidates && clarification.candidates.length > 0 && (
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 pt-1">
                      {clarification.candidates.map((cand) => (
                        <button
                          key={cand.canonical_role_id}
                          type="button"
                          onClick={() => {
                            setJobRole(cand.canonical_title);
                            setCanonicalRoleId(cand.canonical_role_id);
                            setOriginalQuery(jobRole.trim());
                            setDomain(cand.domain);
                            setIndustry(cand.industry);
                            setSeniority(cand.seniority);
                            setConfirmedCanonical(cand);
                            setClarification(null);
                            submitWithContext(cand.domain, cand.industry, cand.canonical_role_id, cand.canonical_title);
                          }}
                          className="flex flex-col justify-between rounded-lg border border-amber-300 bg-white p-3 text-left shadow-xs transition hover:border-amber-600 hover:bg-amber-50 dark:border-amber-800 dark:bg-zinc-900 dark:hover:border-amber-500 cursor-pointer"
                        >
                          <div>
                            <div className="flex items-center justify-between gap-1">
                              <span className="font-bold text-xs text-[#F3F4F6]">
                                {cand.display_title || cand.canonical_title}
                              </span>
                              <span className="rounded bg-amber-100 px-1.5 py-0.5 text-[9px] font-bold text-amber-900 dark:bg-amber-900/60 dark:text-amber-200">
                                {cand.seniority}
                              </span>
                            </div>
                            <p className="mt-1 text-[11px] text-[#9CA3AF]">
                              {cand.domain} · {cand.industry}
                            </p>
                          </div>
                          {cand.disambiguation_hint && (
                            <p className="mt-2 text-[10px] leading-tight text-amber-900/90 dark:text-amber-300/90 italic">
                              {cand.disambiguation_hint}
                            </p>
                          )}
                        </button>
                      ))}
                    </div>
                  )}

                  {clarification.suggested_contexts && clarification.suggested_contexts.length > 0 && (!clarification.candidates || clarification.candidates.length === 0) && (
                    <div className="flex flex-wrap gap-2 pt-1">
                      {clarification.suggested_contexts.map((ctx, ctxIdx) => (
                        <button
                          key={`${ctx.domain}-${ctx.industry}-${ctxIdx}`}
                          type="button"
                          onClick={() => {
                            setDomain(ctx.domain);
                            setIndustry(ctx.industry);
                            submitWithContext(ctx.domain, ctx.industry);
                          }}
                          className="rounded-md border border-amber-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-900 hover:bg-amber-100 focus:outline-none focus-visible:ring-2 focus-visible:ring-amber-600 dark:border-amber-800 dark:bg-zinc-800 dark:text-slate-200"
                        >
                          {ctx.industry} ({ctx.domain})
                        </button>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>
          </div>
        </div>
        {/* Right Column: Hero headline, CTA button, counter stats & credentials */}
        <div className="lg:col-span-5 space-y-6 pt-2 lg:sticky lg:top-20">
          <div>
            <h2 className="text-3xl sm:text-4xl font-extrabold tracking-tight text-slate-950 dark:text-white leading-[1.1]">
              Calibrate competencies in <span className="text-[#F3F4F6] font-extrabold">real time</span>
            </h2>
            <p className="mt-3 text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
              Explore verified role-specific competencies, benchmark market demand, and generate auditable career pathways with zero hallucination.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3 pt-1">
            <button
              type="button"
              onClick={() => {
                const el = document.getElementById("job-role-input");
                el?.focus();
                el?.scrollIntoView({ behavior: "smooth", block: "center" });
              }}
              className="inline-flex items-center justify-center gap-2 rounded-xl bg-[#6366F1] hover:bg-[#4F46E5] px-6 py-3 text-sm font-bold text-[#ffffff] shadow-lg shadow-[#6366F1]/30 transition-all duration-200 hover:scale-[1.02] active:scale-[0.98] cursor-pointer"
            >
              <span>Search a Role</span>
              <ArrowRight className="h-4 w-4 text-[#ffffff]" />
            </button>
            <button
              type="button"
              onClick={() => router.push("/skills")}
              className="inline-flex items-center justify-center gap-2 rounded-xl border border-slate-300/80 bg-white/90 px-4 py-3 text-sm font-semibold text-slate-700 shadow-2xs backdrop-blur-xs transition hover:bg-slate-50 hover:text-slate-900 dark:border-zinc-700 dark:bg-zinc-800/80 dark:text-zinc-200 dark:hover:bg-zinc-800 cursor-pointer"
            >
              Skill Library
            </button>
          </div>

          {!user ? (
            <div className="rounded-2xl border border-blue-200/80 bg-gradient-to-br from-blue-50/70 via-indigo-50/50 to-white p-5 shadow-xs dark:border-blue-900/60 dark:from-blue-950/40 dark:via-zinc-900 dark:to-zinc-900">
              <h3 className="text-sm font-bold text-[#F3F4F6]">
                Save &amp; Export Your Frameworks
              </h3>
              <p className="mt-1 text-xs text-[#9CA3AF] leading-relaxed">
                Create a free account to download frameworks as JSON/CSV, map organizational skill gaps, and track competencies.
              </p>
              <div className="mt-3 flex items-center gap-2">
                <Link
                  href="/signup"
                  className="inline-flex items-center justify-center rounded-lg bg-blue-600 px-3.5 py-1.5 text-xs font-semibold text-white shadow-xs hover:bg-blue-700 transition"
                >
                  Get Started
                </Link>
                <Link
                  href="/login"
                  className="inline-flex items-center justify-center rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 transition"
                >
                  Log In
                </Link>
              </div>
            </div>
          ) : (
            <div className="rounded-2xl border border-[rgba(255,255,255,0.08)] bg-gradient-to-br from-[#12151C] via-white to-[#191D26]/50 p-5 shadow-xs dark:border-[rgba(255,255,255,0.1)] dark:from-[#12151C] dark:via-[#0B0D12] dark:to-[#12151C]">
              <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
                <div>
                  <h3 className="text-sm font-bold text-[#F3F4F6] dark:text-[#12151C]">
                    Personalized Welcome Dashboard
                  </h3>
                  <p className="mt-1 text-xs text-[#9CA3AF] dark:text-[#9CA3AF]">
                    Access your role-specific metrics, team progress, and priority quick actions.
                  </p>
                </div>
                <Link
                  href="/welcome"
                  className="inline-flex shrink-0 items-center justify-center gap-1.5 rounded-xl bg-[#6366F1] hover:bg-[#4F46E5] px-3.5 py-2 text-xs font-bold text-[#ffffff] shadow-sm transition hover:scale-[1.02] active:scale-[0.98]"
                >
                  <Sparkles className="h-3.5 w-3.5 text-[#6366F1]" />
                  <span>Go to Dashboard</span>
                </Link>
              </div>
            </div>
          )}

          <div className="grid grid-cols-2 gap-3 pt-3 border-t border-slate-200/90 dark:border-zinc-800">
            <div className="rounded-xl border border-slate-200/70 bg-white/70 p-3 shadow-2xs backdrop-blur-xs dark:border-zinc-800/70 dark:bg-zinc-900/60">
              <div className="text-xl sm:text-2xl font-black text-[#F3F4F6]">18+ Domains</div>
              <div className="text-xs text-[#9CA3AF]">Standardized tech &amp; business</div>
            </div>
            <div className="rounded-xl border border-slate-200/70 bg-white/70 p-3 shadow-2xs backdrop-blur-xs dark:border-zinc-800/70 dark:bg-zinc-900/60">
              <div className="text-xl sm:text-2xl font-black text-blue-600 dark:text-blue-400">2,400+ Skills</div>
              <div className="text-xs text-[#9CA3AF]">With verified proficiencies</div>
            </div>
            <div className="rounded-xl border border-slate-200/70 bg-white/70 p-3 shadow-2xs backdrop-blur-xs dark:border-zinc-800/70 dark:bg-zinc-900/60">
              <div className="text-xl sm:text-2xl font-black text-emerald-600 dark:text-emerald-400">100% Traceable</div>
              <div className="text-xs text-[#9CA3AF]">Evidence-backed rubrics</div>
            </div>
            <div className="rounded-xl border border-slate-200/70 bg-white/70 p-3 shadow-2xs backdrop-blur-xs dark:border-zinc-800/70 dark:bg-zinc-900/60">
              <div className="text-xl sm:text-2xl font-black text-indigo-600 dark:text-indigo-400">Zero Guesswork</div>
              <div className="text-xs text-[#9CA3AF]">Auditable review decisions</div>
            </div>
          </div>
        </div>
      </section>

      <section aria-label="Shortcuts and shorthand reference" className="grid grid-cols-1 gap-4 lg:grid-cols-12">
        <div id="tour-quick-presets" className="rounded-xl border border-slate-200 bg-white p-5 lg:col-span-7 dark:border-zinc-800 dark:bg-zinc-900">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="text-sm font-semibold text-[#F3F4F6]">Quick Presets &amp; Workflows</h2>
              <p className="mt-0.5 text-xs text-[#9CA3AF]">
                Pre-fill common role contexts or open market evidence and organization gap tools.
              </p>
            </div>
          </div>
          <div className="mt-4 flex flex-wrap items-center gap-2 text-xs">
            <button
              type="button"
              onClick={() => {
                setExperienceLevel("Experienced");
                setSeniority("Lead");
                setJobRole("Full Stack Developer");
                setDomain("Full Stack Development");
                setIndustry("Information Technology Services");
                setSelectedStacks(["MERN Stack", "Java Full Stack"]);
                setClarification(null);
                setFormError(null);
              }}
              className="rounded-md border border-indigo-300 bg-indigo-50 px-3 py-1.5 font-medium text-indigo-800 hover:bg-indigo-100 dark:border-indigo-800 dark:bg-indigo-950/70 dark:text-indigo-300 dark:hover:bg-indigo-900"
            >
              Career Planning: Full Stack → Lead Architect
            </button>
            <button
              type="button"
              onClick={() => {
                setExperienceLevel("Experienced");
                setSeniority("Senior");
                setJobRole("Data Scientist");
                setDomain("Data Science");
                setIndustry("Information Technology Services");
                setClarification(null);
                setFormError(null);
              }}
              className="rounded-md border border-indigo-300 bg-indigo-50 px-3 py-1.5 font-medium text-indigo-800 hover:bg-indigo-100 dark:border-indigo-800 dark:bg-indigo-950/70 dark:text-indigo-300 dark:hover:bg-indigo-900"
            >
              Career Planning: Junior → Senior Data Scientist
            </button>
            <button
              type="button"
              onClick={() => {
                setExperienceLevel("Fresher");
                setJobRole("Java Developer");
                setDomain("Software Engineering");
                setIndustry("Information Technology Services");
                setClarification(null);
              }}
              className="rounded-md border border-slate-300 bg-slate-50 px-3 py-1.5 font-medium text-slate-800 hover:border-indigo-300 hover:bg-indigo-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 dark:hover:bg-zinc-700"
            >
              Fresher Java Developer
            </button>
            <button
              type="button"
              onClick={() => {
                setExperienceLevel("Experienced");
                setSeniority("Senior");
                setJobRole("Financial Data Analyst");
                setDomain("Data & Analytics");
                setIndustry("Banking & Financial Services");
                setClarification(null);
              }}
              className="rounded-md border border-slate-300 bg-slate-50 px-3 py-1.5 font-medium text-slate-800 hover:border-indigo-300 hover:bg-indigo-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 dark:hover:bg-zinc-700"
            >
              Senior Financial Analyst
            </button>
            <button
              type="button"
              onClick={() => router.push("/org")}
              className="rounded-md border border-slate-300 bg-slate-50 px-3 py-1.5 font-medium text-slate-800 hover:border-indigo-300 hover:bg-indigo-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 dark:hover:bg-zinc-700"
            >
              Audit Org Gaps
            </button>
            <button
              type="button"
              onClick={() => router.push("/market-data")}
              className="rounded-md border border-slate-300 bg-slate-50 px-3 py-1.5 font-medium text-slate-800 hover:border-indigo-300 hover:bg-indigo-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 dark:hover:bg-zinc-700"
            >
              Upload Job Postings
            </button>
          </div>
          <p className="mt-4 text-xs text-[#9CA3AF]">
            Evidence policy: Competency frameworks are calibrated strictly against industry data;
            unmapped roles remain marked Pending Approval until reviewed by HR.
          </p>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 lg:col-span-5 dark:border-zinc-800 dark:bg-zinc-900">
          <h2 className="text-sm font-semibold text-[#F3F4F6]">Shorthand Lookup</h2>
          <p className="mt-0.5 text-xs text-[#9CA3AF]">
            Select an abbreviation to populate the role search input.
          </p>
          <div className="mt-3 grid grid-cols-2 gap-2 text-xs">
            {SYNONYM_SHOWCASE.map((item) => (
              <button
                key={item.code}
                type="button"
                onClick={() => setJobRole(item.code)}
                className="rsf-card-lift cursor-pointer rounded-md border border-slate-200 bg-slate-50 px-2.5 py-2 text-left hover:border-indigo-300 hover:bg-indigo-50 dark:border-zinc-800 dark:bg-zinc-800/80 dark:text-zinc-200 dark:hover:border-indigo-500 dark:hover:bg-zinc-800"
              >
                <span className="block font-mono font-semibold text-[#F3F4F6]">{item.code}</span>
                <span className="mt-0.5 block text-[11px] text-[#9CA3AF]">{item.meaning}</span>
              </button>
            ))}
          </div>
        </div>
      </section>

      {/* 7. Final CTA Banner (#go) from index (24).html & tamilspellcheck.com */}
      <section id="go" className="relative overflow-hidden rounded-3xl border border-slate-200/90 bg-white/95 p-8 sm:p-14 text-center shadow-xl dark:border-zinc-800 dark:bg-zinc-900/95">
        <div className="relative z-10 max-w-2xl mx-auto space-y-6">
          <h2 className="text-3xl sm:text-5xl font-extrabold tracking-tight text-[#F3F4F6]">
            Ready to map the work?
          </h2>
          <p className="text-sm sm:text-base text-[#9CA3AF] leading-relaxed max-w-xl mx-auto">
            Create your account to save, audit, and benchmark verified competency frameworks across your entire organization.
          </p>
          <div className="flex flex-wrap items-center justify-center gap-3 pt-2 max-w-md sm:max-w-none mx-auto">
            <Magnetic>
              <Link
                href="/signup"
                className="btn-shimmer group inline-flex h-11 sm:h-12 items-center justify-center gap-2 rounded-full bg-slate-950 px-7 text-sm sm:text-base font-bold text-white shadow-md transition-all hover:bg-slate-800 hover:shadow-lg active:scale-[0.98] dark:bg-white dark:text-slate-950 dark:hover:bg-zinc-200 whitespace-nowrap shrink-0"
              >
                <span>Get Started</span>
                <ArrowRight className="h-4 w-4 shrink-0 transition-transform group-hover:translate-x-0.5" />
              </Link>
            </Magnetic>
            <Magnetic>
              <Link
                href="/login"
                className="inline-flex h-11 sm:h-12 items-center justify-center gap-2 rounded-full border border-slate-300 bg-white/95 px-6 text-sm sm:text-base font-semibold text-slate-800 shadow-xs backdrop-blur-md transition-all hover:bg-slate-50 hover:border-slate-400 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 dark:hover:bg-zinc-700 whitespace-nowrap shrink-0"
              >
                <span>Log In</span>
              </Link>
            </Magnetic>
            <Magnetic>
              <button
                type="button"
                onClick={scrollToBuilder}
                className="group inline-flex h-11 sm:h-12 items-center justify-center gap-2 rounded-full border border-amber-300/80 bg-amber-50/80 px-6 text-sm sm:text-base font-semibold text-amber-950 shadow-xs backdrop-blur-md transition-all hover:bg-amber-100 hover:border-amber-400 cursor-pointer dark:border-amber-700/60 dark:bg-amber-950/40 dark:text-amber-200 dark:hover:bg-amber-900/50 whitespace-nowrap shrink-0"
              >
                <span>Start Role Matching</span>
                <ChevronDown className="h-4 w-4 shrink-0 rotate-180 text-amber-700 dark:text-amber-400" />
              </button>
            </Magnetic>
          </div>
        </div>
      </section>

      {/* Auto-loading Framework Overlay */}
      {generateMutation.isPending && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 backdrop-blur-xs">
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-2xl dark:border-zinc-800 dark:bg-zinc-900 flex flex-col items-center gap-3 text-center max-w-sm mx-4">
            <div className="h-10 w-10 animate-spin rounded-full border-4 border-indigo-600 border-t-transparent" />
            <p className="text-base font-bold text-[#F3F4F6]">
              Loading Validated Framework
            </p>
            <p className="text-xs text-[#9CA3AF]">
              {autoLoadingTitle
                ? `Retrieving verified competency standards for ${autoLoadingTitle}...`
                : "Retrieving verified competency standards, required proficiencies, and evidence..."}
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
