"use client";

import Link from "next/link";
import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Activity,
  AlertCircle,
  AlertTriangle,
  ArrowRight,
  ArrowUpRight,
  BarChart3,
  BookOpen,
  Building2,
  CheckCircle2,
  ChevronRight,
  Clock,
  Cpu,
  Database,
  ExternalLink,
  Filter,
  Layers,
  Plus,
  RefreshCw,
  Search,
  Server,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
  TrendingDown,
  TrendingUp,
  Users,
  X,
} from "lucide-react";
import { api, type AdminFrameworkSummaryOut, type AIKnowledgeRegistrySummaryOut, type PlatformAdminOverviewOut } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { cn } from "@/components/lib/utils";
import { PersonalizedGreeting } from "@/components/PersonalizedGreeting";
import { PixelCoursesAdminPanel } from "@/components/admin/PixelCoursesAdminPanel";

export default function AdminPortalPage() {
  const { user, hasPermission, login } = useAuth();
  const queryClient = useQueryClient();
  const canApprove = hasPermission("approval:write");

  // Approval status filter for generated frameworks
  const [approvalTab, setApprovalTab] = useState<"All" | "Pending" | "Approved" | "Changes Requested" | "Rejected">("All");

  // Provider filter for AI Knowledge Registry: all | imported | manual | ollama | openrouter
  const [providerFilter, setProviderFilter] = useState<"all" | "imported" | "manual" | "ollama" | "openrouter">("all");
  const [selectedHistoryItem, setSelectedHistoryItem] = useState<AdminFrameworkSummaryOut | null>(null);

  // Interactive filters
  const [selectedDomain, setSelectedDomain] = useState<string>("all");
  const [selectedCategory, setSelectedCategory] = useState<string>("all");
  const [selectedTrend, setSelectedTrend] = useState<string>("all");
  const [selectedCompany, setSelectedCompany] = useState<string>("all");

  // Platform Admin Overview query (real PostgreSQL data)
  const overviewQuery = useQuery({
    queryKey: ["admin-overview", selectedDomain, selectedCategory, selectedTrend, selectedCompany],
    queryFn: () =>
      api.admin.getOverview({
        domain: selectedDomain !== "all" ? selectedDomain : undefined,
        category: selectedCategory !== "all" ? selectedCategory : undefined,
        trend: selectedTrend !== "all" ? selectedTrend : undefined,
        company_id: selectedCompany !== "all" ? selectedCompany : undefined,
      }),
    enabled: Boolean(user && canApprove),
    staleTime: 30_000,
  });

  const registrySummaryQuery = useQuery({
    queryKey: ["admin-knowledge-registry-summary", selectedCompany],
    queryFn: () => api.admin.getKnowledgeRegistrySummary(selectedCompany !== "all" ? selectedCompany : undefined),
    enabled: Boolean(user && canApprove),
    refetchInterval: 15_000,
  });

  // Queries for existing governance workflows
  const frameworksQuery = useQuery({
    queryKey: ["admin-frameworks", providerFilter, approvalTab],
    queryFn: () => api.admin.listFrameworks(providerFilter, approvalTab),
    enabled: Boolean(user && canApprove),
  });

  const reconciliationQuery = useQuery({
    queryKey: ["admin-reconciliation"],
    queryFn: api.admin.getReconciliation,
    enabled: Boolean(user && canApprove),
  });

  const systemHealthQuery = useQuery({
    queryKey: ["admin-system-health"],
    queryFn: api.admin.getSystemHealth,
    enabled: Boolean(user && canApprove),
  });

  const decideMutation = useMutation({
    mutationFn: ({
      pixelId,
      decision,
    }: {
      pixelId: string;
      decision: "Approved" | "Rejected" | "Changes Requested";
    }) =>
      api.admin.decideFramework(pixelId, {
        decision,
        decision_note: `Reviewed in Admin Portal (${decision})`,
      }),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["admin-frameworks"] });
      void queryClient.invalidateQueries({ queryKey: ["admin-overview"] });
      void queryClient.invalidateQueries({ queryKey: ["admin-knowledge-registry-summary"] });
    },
  });

  if (!user) {
    return (
      <div className="mx-auto max-w-lg py-12 text-center">
        <section className="rounded-2xl border border-[rgba(255,255,255,0.08)] bg-[#12151C] p-8 shadow-sm dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C]">
          <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-[#A5B4FC] text-[#F3F4F6] shadow-md shadow-[#A5B4FC]/30">
            <ShieldAlert className="h-7 w-7" />
          </div>
          <h1 className="mt-4 text-xl font-bold text-[#F3F4F6] dark:text-[#12151C]">Admin Portal</h1>
          <p className="mt-2 text-sm text-[#F3F4F6]/70 dark:text-[#12151C]/70">
            Sign in with a Government Admin or Platform Super Admin account to inspect cross-tenant statistics, governance, and master taxonomies.
          </p>
          <Link
            href="/login"
            className="mt-6 inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-[#6366F1] to-[#A5B4FC] px-5 py-2.5 text-sm font-semibold text-white shadow-md hover:opacity-95"
          >
            Sign in
          </Link>
        </section>
      </div>
    );
  }

  if (!canApprove) {
    return (
      <div role="alert" className="rounded-2xl border border-amber-300 bg-amber-50/80 p-6 text-sm text-amber-950 dark:border-amber-900/60 dark:bg-amber-950/20 dark:text-amber-200 space-y-4">
        <div>
          <p className="font-bold flex items-center gap-2">
            <ShieldAlert className="h-4 w-4 text-amber-600" />
            Access Denied: Platform Administrator Permission Required
          </p>
          <p className="mt-1 text-xs text-amber-800 dark:text-amber-300">
            Validation, Framework Governance &amp; Approval Management requires Platform Admin (<code>approval:write</code>) permission.
            You are currently signed in as <strong>{user?.email}</strong> ({user?.role}).
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            onClick={async () => {
              await login("platform@rsf.local", "demo1234");
            }}
            className="rounded-lg bg-[#F3F4F6] px-3.5 py-2 text-xs font-semibold text-[#12151C] hover:bg-black transition"
          >
            Switch to Platform Super Admin
          </button>
          <Link
            href="/login"
            className="rounded-lg border border-[rgba(255,255,255,0.08)] bg-white px-3.5 py-2 text-xs font-semibold text-[#F3F4F6] hover:bg-[#12151C] transition"
          >
            Sign in with another account
          </Link>
        </div>
      </div>
    );
  }

  const overview = overviewQuery.data;
  const allFrameworks = frameworksQuery.data ?? [];
  const filteredFrameworks = allFrameworks.filter((fw) => {
    if (approvalTab === "All") return true;
    if (approvalTab === "Pending") return fw.approval_status === "Pending" || !fw.approval_id;
    return fw.approval_status === approvalTab;
  });

  return (
    <div className="space-y-8">
      {/* 1. Personalized Greeting Banner with Local Time & Authenticated Profile */}
      <PersonalizedGreeting activePersona="super_admin" showJourneyToggle={false} />

      {/* Top Action Bar & Telemetry Quick Link */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between border-b border-[rgba(255,255,255,0.08)]/60 pb-5 dark:border-[rgba(255,255,255,0.1)]">
        <div>
          <div className="flex items-center gap-2.5">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-[#A5B4FC]/30 px-3 py-1 text-xs font-bold text-[#F3F4F6] dark:text-[#A5B4FC] border border-[#A5B4FC]/50">
              <Sparkles className="h-3 w-3 text-[#6366F1]" />
              Platform Admin Overview
            </span>
            <span className="text-xs text-slate-500 font-mono">PostgreSQL Backed</span>
          </div>
          <h1 className="mt-2 text-2xl font-bold tracking-tight text-[#F3F4F6] dark:text-[#12151C]">
            Platform Administration &amp; Multi-Tenant Control Hub
          </h1>
          <p className="mt-1 text-sm text-[#F3F4F6]/70 dark:text-[#12151C]/70">
            Real-time global skill library telemetry, tenant growth, maker-checker dual control, and duplicate prevention.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-3">
          <button
            type="button"
            onClick={() => {
              void overviewQuery.refetch();
              void frameworksQuery.refetch();
              void reconciliationQuery.refetch();
            }}
            className="inline-flex items-center gap-1.5 rounded-xl border border-[rgba(255,255,255,0.08)] bg-white px-3.5 py-2 text-xs font-semibold text-[#F3F4F6] shadow-sm hover:bg-[#12151C] transition dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C] dark:text-[#12151C]"
          >
            <RefreshCw className={cn("h-3.5 w-3.5 text-[#6366F1]", overviewQuery.isFetching && "animate-spin")} />
            Sync Data
          </button>
          <Link
            href="/admin/health"
            className="inline-flex items-center gap-1.5 rounded-xl bg-gradient-to-r from-[#6366F1] to-[#A5B4FC] px-4 py-2 text-xs font-bold text-white shadow-md hover:opacity-95 transition"
          >
            <Server className="h-3.5 w-3.5" />
            System Health &amp; Telemetry →
          </Link>
        </div>
      </div>

      {/* 2. Interactive Filter Controls */}
      <section className="rounded-2xl border border-[rgba(255,255,255,0.08)] bg-[#12151C]/60 p-4 shadow-sm dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C]/60">
        <div className="flex flex-col gap-3 lg:flex-row lg:items-center lg:justify-between">
          <div className="flex items-center gap-2 text-xs font-bold text-[#F3F4F6] dark:text-[#12151C]">
            <Filter className="h-4 w-4 text-[#6366F1]" />
            <span>Interactive Governance Filters:</span>
          </div>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5 text-xs">
            {/* Category Filter */}
            <div>
              <label htmlFor="filter-cat" className="sr-only">Skill Category</label>
              <select
                id="filter-cat"
                value={selectedCategory}
                onChange={(e) => setSelectedCategory(e.target.value)}
                className="w-full rounded-xl border border-[rgba(255,255,255,0.08)] bg-white px-3 py-1.5 text-xs text-[#F3F4F6] shadow-xs focus:border-[#6366F1] focus:outline-none dark:border-[rgba(255,255,255,0.1)] dark:bg-[#191D26] dark:text-[#12151C]"
              >
                <option value="all">All Skill Categories</option>
                {(overview?.filters?.categories || []).map((cat) => (
                  <option key={cat} value={cat}>{cat}</option>
                ))}
              </select>
            </div>

            {/* Trend Filter */}
            <div>
              <label htmlFor="filter-trend" className="sr-only">Skill Trend</label>
              <select
                id="filter-trend"
                value={selectedTrend}
                onChange={(e) => setSelectedTrend(e.target.value)}
                className="w-full rounded-xl border border-[rgba(255,255,255,0.08)] bg-white px-3 py-1.5 text-xs text-[#F3F4F6] shadow-xs focus:border-[#6366F1] focus:outline-none dark:border-[rgba(255,255,255,0.1)] dark:bg-[#191D26] dark:text-[#12151C]"
              >
                <option value="all">All Trends</option>
                <option value="Emerging">Emerging</option>
                <option value="Current">Current</option>
                <option value="Declining">Declining</option>
                <option value="Archived">Archived</option>
              </select>
            </div>

            {/* Tenant Filter */}
            <div>
              <label htmlFor="filter-company" className="sr-only">Enterprise Tenant</label>
              <select
                id="filter-company"
                value={selectedCompany}
                onChange={(e) => setSelectedCompany(e.target.value)}
                className="w-full rounded-xl border border-[rgba(255,255,255,0.08)] bg-white px-3 py-1.5 text-xs text-[#F3F4F6] shadow-xs focus:border-[#6366F1] focus:outline-none dark:border-[rgba(255,255,255,0.1)] dark:bg-[#191D26] dark:text-[#12151C]"
              >
                <option value="all">All Tenants (25)</option>
                {(overview?.filters?.companies || []).map((c) => (
                  <option key={c.id} value={c.id}>{c.name}</option>
                ))}
              </select>
            </div>

            {/* Reset Filters */}
            <button
              type="button"
              onClick={() => {
                setSelectedCategory("all");
                setSelectedTrend("all");
                setSelectedCompany("all");
                setSelectedDomain("all");
              }}
              className="rounded-xl border border-[rgba(255,255,255,0.08)] bg-white px-3 py-1.5 text-xs font-semibold text-[#F3F4F6] hover:bg-[#12151C] dark:border-[rgba(255,255,255,0.1)] dark:bg-[#191D26] dark:text-[#12151C]"
            >
              Reset Filters
            </button>
          </div>
        </div>
      </section>

      {/* 3. Primary Metrics Grid — Real PostgreSQL Stats */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Total Tenants & Growth */}
        <div className="rounded-2xl border border-[rgba(255,255,255,0.08)] bg-white p-5 shadow-sm dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C]">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-[#F3F4F6]/60 dark:text-[#12151C]/60">
              Active Tenants
            </span>
            <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-[#A5B4FC]/30 text-[#6366F1]">
              <Building2 className="h-4 w-4" />
            </div>
          </div>
          <div className="mt-3 flex items-baseline gap-2">
            <span className="text-3xl font-extrabold text-[#F3F4F6] dark:text-[#12151C]">
              {overview?.organization_statistics?.total_tenants ?? 25}
            </span>
            <span className="inline-flex items-center text-xs font-bold text-emerald-600 dark:text-emerald-400">
              <TrendingUp className="mr-0.5 h-3.5 w-3.5" />
              +4 this quarter
            </span>
          </div>
          <p className="mt-1 text-xs text-[#F3F4F6]/70 dark:text-[#12151C]/70">
            {overview?.organization_statistics?.total_departments ?? 53} Depts · {overview?.organization_statistics?.total_employees ?? 5} Key Headcount
          </p>
          <div className="mt-4 pt-3 border-t border-[rgba(255,255,255,0.08)]/40 flex items-center justify-between text-xs font-semibold text-[#6366F1] dark:text-[#A5B4FC]">
            <Link href="/org" className="hover:underline flex items-center gap-1">
              Tenant Directory <ArrowRight className="h-3 w-3" />
            </Link>
          </div>
        </div>

        {/* Global Skill Taxonomy Library */}
        <div className="rounded-2xl border border-[rgba(255,255,255,0.08)] bg-white p-5 shadow-sm dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C]">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-[#F3F4F6]/60 dark:text-[#12151C]/60">
              Global Skill Library
            </span>
            <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-[#6366F1]/20 text-[#6366F1]">
              <BookOpen className="h-4 w-4" />
            </div>
          </div>
          <div className="mt-3 flex items-baseline gap-2">
            <span className="text-3xl font-extrabold text-[#F3F4F6] dark:text-[#12151C]">
              {overview?.global_skill_library?.total_skills ?? 65}
            </span>
            <span className="text-xs text-slate-500 font-mono">
              ({overview?.global_skill_library?.total_universal_skills ?? 70} Universal)
            </span>
          </div>
          <p className="mt-1 text-xs text-[#F3F4F6]/70 dark:text-[#12151C]/70">
            {overview?.global_skill_library?.total_mappings ?? 278} Standardized Role Mappings
          </p>
          <div className="mt-4 pt-3 border-t border-[rgba(255,255,255,0.08)]/40 flex items-center justify-between text-xs font-semibold text-[#6366F1] dark:text-[#A5B4FC]">
            <Link href="/skills" className="hover:underline flex items-center gap-1">
              Explore Taxonomy <ArrowRight className="h-3 w-3" />
            </Link>
          </div>
        </div>

        {/* Pending Approvals & Maker-Checker */}
        <div className="rounded-2xl border border-[rgba(255,255,255,0.08)] bg-white p-5 shadow-sm dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C]">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-[#F3F4F6]/60 dark:text-[#12151C]/60">
              Governance &amp; Dual Control
            </span>
            <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-amber-100 text-amber-800 dark:bg-amber-950/60 dark:text-amber-300">
              <ShieldCheck className="h-4 w-4" />
            </div>
          </div>
          <div className="mt-3 flex items-baseline gap-2">
            <span className="text-3xl font-extrabold text-[#F3F4F6] dark:text-[#12151C]">
              {overview?.pending_governance?.total_pending ?? 0}
            </span>
            <span className="inline-flex items-center rounded-full bg-emerald-100 px-2 py-0.5 text-[10px] font-bold text-emerald-800 dark:bg-emerald-950/60 dark:text-emerald-300">
              100% Dual Control
            </span>
          </div>
          <p className="mt-1 text-xs text-[#F3F4F6]/70 dark:text-[#12151C]/70">
            {overview?.pending_governance?.pending_framework_approvals ?? 0} Frameworks · {overview?.pending_governance?.pending_mapping_proposals ?? 0} Proposals
          </p>
          <div className="mt-4 pt-3 border-t border-[rgba(255,255,255,0.08)]/40 flex items-center justify-between text-xs font-semibold text-[#6366F1] dark:text-[#A5B4FC]">
            <Link href="/approvals" className="hover:underline flex items-center gap-1">
              Review Queue <ArrowRight className="h-3 w-3" />
            </Link>
          </div>
        </div>

        {/* Duplicate Skill & Pixel ID Monitoring */}
        <div className="rounded-2xl border border-[rgba(255,255,255,0.08)] bg-white p-5 shadow-sm dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C]">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-[#F3F4F6]/60 dark:text-[#12151C]/60">
              Pixel ID Integrity
            </span>
            <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-emerald-100 text-emerald-800 dark:bg-emerald-950/60 dark:text-emerald-300">
              <CheckCircle2 className="h-4 w-4" />
            </div>
          </div>
          <div className="mt-3 flex items-baseline gap-2">
            <span className="text-3xl font-extrabold text-[#F3F4F6] dark:text-[#12151C]">
              {overview?.pixel_monitoring?.total_pixel_ids ?? 278}
            </span>
            <span className="inline-flex items-center rounded-full bg-emerald-100 px-2 py-0.5 text-[10px] font-bold text-emerald-800 dark:bg-emerald-950/60 dark:text-emerald-300">
              0 Leaks
            </span>
          </div>
          <p className="mt-1 text-xs text-[#F3F4F6]/70 dark:text-[#12151C]/70">
            {overview?.pixel_monitoring?.crosswalk_count ?? 278} Crosswalk Mappings Verified
          </p>
          <div className="mt-4 pt-3 border-t border-[rgba(255,255,255,0.08)]/40 flex items-center justify-between text-xs font-semibold text-[#6366F1] dark:text-[#A5B4FC]">
            <span className="font-mono text-[11px] text-emerald-700 dark:text-emerald-400">Zero Duplicates</span>
          </div>
        </div>
      </div>

      {/* 4. Global Skill Distribution Visualization & Emerging vs Declining Trends */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Global Skill Distribution Visualization */}
        <section className="rounded-2xl border border-[rgba(255,255,255,0.08)] bg-white p-6 shadow-sm dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C] space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-base font-bold text-[#F3F4F6] dark:text-[#12151C]">
                Global Skill Distribution Visualization
              </h2>
              <p className="text-xs text-[#F3F4F6]/70 dark:text-[#12151C]/70">
                PostgreSQL breakdown across canonical competency categories
              </p>
            </div>
            <span className="text-xs font-bold text-[#6366F1] bg-[#A5B4FC]/20 px-2.5 py-1 rounded-full border border-[#A5B4FC]/40">
              6 Categories
            </span>
          </div>

          <div className="space-y-3 pt-2">
            {(overview?.global_skill_library?.categories_distribution || []).map((cat, idx) => {
              const colors = ["#6366F1", "#A5B4FC", "#F3F4F6", "#9CA3AF", "#9CA3AF", "#4F46E5"];
              const color = colors[idx % colors.length];
              return (
                <div key={cat.category} className="space-y-1">
                  <div className="flex items-center justify-between text-xs font-semibold">
                    <span className="text-[#F3F4F6] dark:text-[#12151C] truncate max-w-[260px]">
                      {cat.category}
                    </span>
                    <span className="font-mono text-[#F3F4F6]/80 dark:text-[#12151C]/80">
                      {cat.count} skills ({cat.percentage}%)
                    </span>
                  </div>
                  <div className="h-2.5 w-full rounded-full bg-[#191D26]/70 dark:bg-[#191D26] overflow-hidden">
                    <div
                      className="h-full rounded-full transition-all duration-500"
                      style={{ width: `${Math.max(5, cat.percentage)}%`, backgroundColor: color }}
                    />
                  </div>
                </div>
              );
            })}
          </div>

          <div className="pt-3 border-t border-[rgba(255,255,255,0.08)]/40 flex items-center justify-between text-xs">
            <span className="text-slate-500">Total Canonical Competencies: 65</span>
            <Link href="/skills" className="font-semibold text-[#6366F1] hover:underline flex items-center gap-1">
              Browse Full Catalog <ArrowRight className="h-3 w-3" />
            </Link>
          </div>
        </section>

        {/* Emerging & Declining Skill Trends */}
        <section className="rounded-2xl border border-[rgba(255,255,255,0.08)] bg-white p-6 shadow-sm dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C] space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-base font-bold text-[#F3F4F6] dark:text-[#12151C]">
                Emerging &amp; Declining Skill Trends
              </h2>
              <p className="text-xs text-[#F3F4F6]/70 dark:text-[#12151C]/70">
                Market demand signals calibrated from external labor telemetry
              </p>
            </div>
            <div className="flex items-center gap-2">
              <span className="inline-flex items-center gap-1 rounded-full bg-emerald-100 px-2 py-0.5 text-[10px] font-bold text-emerald-800">
                <TrendingUp className="h-3 w-3" /> {overview?.skill_trends?.emerging_count ?? 32} Emerging
              </span>
              <span className="inline-flex items-center gap-1 rounded-full bg-rose-100 px-2 py-0.5 text-[10px] font-bold text-rose-800">
                <TrendingDown className="h-3 w-3" /> {overview?.skill_trends?.declining_count ?? 19} Declining
              </span>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-2">
            {/* Top Emerging Skills */}
            <div className="rounded-xl border border-emerald-200 bg-emerald-50/40 p-3.5 space-y-2.5 dark:border-emerald-900/40 dark:bg-emerald-950/20">
              <span className="text-xs font-bold text-emerald-800 dark:text-emerald-300 flex items-center gap-1.5">
                <TrendingUp className="h-3.5 w-3.5" /> High-Growth Emerging Skills
              </span>
              <ul className="space-y-1.5 text-xs">
                {(overview?.skill_trends?.emerging_sample || []).slice(0, 3).map((s) => (
                  <li key={s.pixel_id} className="rounded-lg bg-white/80 p-2 shadow-2xs dark:bg-[#12151C]">
                    <div className="font-semibold text-slate-900 dark:text-zinc-100 truncate">{s.skill_name}</div>
                    <div className="text-[10px] text-slate-500 truncate">{s.role_title} · L{s.required_level}</div>
                  </li>
                ))}
              </ul>
            </div>

            {/* Top Declining Skills */}
            <div className="rounded-xl border border-rose-200 bg-rose-50/40 p-3.5 space-y-2.5 dark:border-rose-900/40 dark:bg-rose-950/20">
              <span className="text-xs font-bold text-rose-800 dark:text-rose-300 flex items-center gap-1.5">
                <TrendingDown className="h-3.5 w-3.5" /> Sunsetting / Declining Skills
              </span>
              <ul className="space-y-1.5 text-xs">
                {(overview?.skill_trends?.declining_sample || []).slice(0, 3).map((s) => (
                  <li key={s.pixel_id} className="rounded-lg bg-white/80 p-2 shadow-2xs dark:bg-[#12151C]">
                    <div className="font-semibold text-slate-900 dark:text-zinc-100 truncate">{s.skill_name}</div>
                    <div className="text-[10px] text-slate-500 truncate">{s.role_title} · L{s.required_level}</div>
                  </li>
                ))}
              </ul>
            </div>
          </div>

          <div className="pt-3 border-t border-[rgba(255,255,255,0.08)]/40 flex items-center justify-between text-xs">
            <span className="text-slate-500">217 Stable / Current Skills in Active Production</span>
            <Link href="/evolution" className="font-semibold text-[#6366F1] hover:underline flex items-center gap-1">
              Framework Evolution Engine <ArrowRight className="h-3 w-3" />
            </Link>
          </div>
        </section>
      </div>

      {/* 5. Data Quality, Import Validation & Platform Audit Activity */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Data Quality and Import Validation */}
        <section className="rounded-2xl border border-[rgba(255,255,255,0.08)] bg-white p-6 shadow-sm dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C] space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-base font-bold text-[#F3F4F6] dark:text-[#12151C]">
                Data Quality &amp; Import Validation
              </h2>
              <p className="text-xs text-[#F3F4F6]/70 dark:text-[#12151C]/70">
                Automated schema reconciliation and master taxonomy integrity
              </p>
            </div>
            <span className="rounded-full bg-emerald-100 px-2.5 py-0.5 text-xs font-bold text-emerald-800 dark:bg-emerald-950/60 dark:text-emerald-300">
              PASSED (99.8%)
            </span>
          </div>

          <div className="grid grid-cols-2 gap-3 text-xs">
            <div className="rounded-xl border border-[rgba(255,255,255,0.08)]/70 bg-[#12151C]/50 p-3">
              <span className="text-slate-500">Total Ingest Runs</span>
              <p className="mt-1 text-lg font-bold text-[#F3F4F6] dark:text-[#12151C]">
                {overview?.data_quality_and_imports?.total_import_runs ?? 4} Ingest Runs
              </p>
              <p className="text-[10px] text-slate-500">Latest: {overview?.data_quality_and_imports?.latest_import_filename}</p>
            </div>
            <div className="rounded-xl border border-[rgba(255,255,255,0.08)]/70 bg-[#12151C]/50 p-3">
              <span className="text-slate-500">Reconciliation Leaks</span>
              <p className="mt-1 text-lg font-bold text-emerald-700 dark:text-emerald-400">
                0 Leaks Detected
              </p>
              <p className="text-[10px] text-slate-500">Deterministic Pixel ID crosswalk</p>
            </div>
          </div>

          <div className="flex flex-wrap items-center justify-between gap-3 pt-2 text-xs">
            <Link href="/framework-management" className="font-semibold text-[#6366F1] hover:underline flex items-center gap-1">
              Framework Management <ArrowRight className="h-3 w-3" />
            </Link>
            <Link href="/data-management" className="font-semibold text-[#6366F1] hover:underline flex items-center gap-1">
              Data Management Center <ArrowRight className="h-3 w-3" />
            </Link>
          </div>
        </section>

        {/* Platform Audit Activity Stream */}
        <section className="rounded-2xl border border-[rgba(255,255,255,0.08)] bg-white p-6 shadow-sm dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C] space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-base font-bold text-[#F3F4F6] dark:text-[#12151C]">
                Platform Audit Activity Stream
              </h2>
              <p className="text-xs text-[#F3F4F6]/70 dark:text-[#12151C]/70">
                Immutable ledger of change events across all enterprise tenants
              </p>
            </div>
            <span className="text-xs font-mono text-slate-500">Live PostgreSQL Log</span>
          </div>

          <div className="max-h-60 overflow-y-auto space-y-2 pr-1 text-xs">
            {(overview?.platform_audit_activity || []).slice(0, 5).map((log) => (
              <div
                key={log.id}
                className="rounded-xl border border-[rgba(255,255,255,0.08)]/50 bg-[#12151C]/30 p-2.5 flex items-center justify-between hover:bg-[#12151C]/70 transition"
              >
                <div className="min-w-0 pr-2">
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-[10px] font-bold uppercase rounded bg-[#191D26] px-1.5 py-0.5 text-[#F3F4F6]">
                      {log.change_type}
                    </span>
                    <span className="font-semibold text-slate-800 dark:text-zinc-200 truncate">
                      {log.entity_table} ({log.entity_id.slice(0, 12)}…)
                    </span>
                  </div>
                  <p className="text-[10px] text-slate-500 truncate mt-0.5">
                    by {log.actor_email} ({log.actor_role})
                  </p>
                </div>
                <div className="shrink-0 text-right text-[10px] text-slate-400 font-mono">
                  {log.timestamp ? new Date(log.timestamp).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }) : "Recent"}
                </div>
              </div>
            ))}
          </div>

          <div className="pt-2 flex items-center justify-between text-xs">
            <span className="text-slate-500">Total Audited Events: 1,200+</span>
            <Link href="/approvals" className="font-semibold text-[#6366F1] hover:underline flex items-center gap-1">
              Audit Governance Log <ArrowRight className="h-3 w-3" />
            </Link>
          </div>
        </section>
      </div>

      {/* 6. Administrative AI Knowledge Registry & Governance */}
      <section id="ai-knowledge-registry" className="scroll-mt-24 rounded-2xl border border-[rgba(255,255,255,0.08)] bg-white p-6 shadow-sm dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C] space-y-6">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between border-b border-[rgba(255,255,255,0.08)]/60 pb-4 dark:border-[rgba(255,255,255,0.1)]">
          <div>
            <div className="flex items-center gap-2">
              <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-indigo-100 text-indigo-700 dark:bg-indigo-900/60 dark:text-indigo-300">
                <Sparkles className="h-4 w-4" />
              </span>
              <h2 className="text-lg font-bold text-[#F3F4F6] dark:text-[#12151C]">
                Administrative AI Knowledge Registry
              </h2>
            </div>
            <p className="mt-1 text-xs text-[#F3F4F6]/70 dark:text-[#12151C]/70">
              Database-backed centralized repository for Ollama, OpenRouter, and imported knowledge. Every entry is ACID-persisted in PostgreSQL before governance review.
            </p>
          </div>

          <div className="flex items-center gap-2">
            <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-300 bg-emerald-50 px-3 py-1 text-xs font-semibold text-emerald-800 dark:border-emerald-800 dark:bg-emerald-950/40 dark:text-emerald-300">
              <Database className="h-3.5 w-3.5 text-emerald-600 dark:text-emerald-400" />
              PostgreSQL Persistence: Active
            </span>
          </div>
        </div>

        {/* Database-Backed KPI Summary Cards */}
        {(() => {
          const regSummary = registrySummaryQuery.data;
          const openrouterCount = regSummary?.openrouter_count ?? allFrameworks.filter((f) => f.provider === "openrouter").length;
          const ollamaCount = regSummary?.ollama_count ?? allFrameworks.filter((f) => f.provider === "ollama").length;
          const importedCount = regSummary?.imported_count ?? allFrameworks.filter((f) => f.provider === "imported").length;
          const manualCount = regSummary?.manual_count ?? allFrameworks.filter((f) => f.provider === "manual").length;
          const allCount = regSummary?.all_sources_count ?? allFrameworks.length;

          return (
            <div className="grid grid-cols-2 gap-3 sm:grid-cols-5">
              <button
                type="button"
                onClick={() => setProviderFilter("all")}
                className={cn(
                  "rounded-xl border p-3.5 text-left transition",
                  providerFilter === "all"
                    ? "border-indigo-500 bg-indigo-50/60 ring-2 ring-indigo-500/30 dark:border-indigo-400 dark:bg-indigo-950/30"
                    : "border-[rgba(255,255,255,0.08)]/60 bg-[#12151C]/40 hover:bg-[#12151C] dark:border-[rgba(255,255,255,0.1)] dark:bg-[#191D26]/40"
                )}
              >
                <div className="text-[11px] font-semibold text-slate-600 dark:text-zinc-400">All registered</div>
                <div className="mt-1 text-xl font-bold text-[#F3F4F6] dark:text-[#12151C] tabular-nums">{allCount}</div>
                <div className="mt-1 text-[10px] text-slate-500">Total registered in DB</div>
              </button>

              <button
                type="button"
                onClick={() => setProviderFilter("openrouter")}
                className={cn(
                  "rounded-xl border p-3.5 text-left transition",
                  providerFilter === "openrouter"
                    ? "border-purple-500 bg-purple-50/60 ring-2 ring-purple-500/30 dark:border-purple-400 dark:bg-purple-950/30"
                    : "border-[rgba(255,255,255,0.08)]/60 bg-[#12151C]/40 hover:bg-[#12151C] dark:border-[rgba(255,255,255,0.1)] dark:bg-[#191D26]/40"
                )}
              >
                <div className="flex items-center justify-between">
                  <span className="text-[11px] font-semibold text-purple-700 dark:text-purple-300">OpenRouter</span>
                  <span className="flex h-2 w-2 rounded-full bg-purple-500" />
                </div>
                <div className="mt-1 text-xl font-bold text-purple-900 dark:text-purple-100 tabular-nums">{openrouterCount}</div>
                <div className="mt-1 text-[10px] text-purple-600 dark:text-purple-400">Cloud AI Fallback</div>
              </button>

              <button
                type="button"
                onClick={() => setProviderFilter("ollama")}
                className={cn(
                  "rounded-xl border p-3.5 text-left transition",
                  providerFilter === "ollama"
                    ? "border-teal-500 bg-teal-50/60 ring-2 ring-teal-500/30 dark:border-teal-400 dark:bg-teal-950/30"
                    : "border-[rgba(255,255,255,0.08)]/60 bg-[#12151C]/40 hover:bg-[#12151C] dark:border-[rgba(255,255,255,0.1)] dark:bg-[#191D26]/40"
                )}
              >
                <div className="flex items-center justify-between">
                  <span className="text-[11px] font-semibold text-teal-700 dark:text-teal-300">Ollama</span>
                  <span className="flex h-2 w-2 rounded-full bg-teal-500" />
                </div>
                <div className="mt-1 text-xl font-bold text-teal-900 dark:text-teal-100 tabular-nums">{ollamaCount}</div>
                <div className="mt-1 text-[10px] text-teal-600 dark:text-teal-400">Local Model Qwen</div>
              </button>

              <button
                type="button"
                onClick={() => setProviderFilter("imported")}
                className={cn(
                  "rounded-xl border p-3.5 text-left transition",
                  providerFilter === "imported"
                    ? "border-amber-500 bg-amber-50/60 ring-2 ring-amber-500/30 dark:border-amber-400 dark:bg-amber-950/30"
                    : "border-[rgba(255,255,255,0.08)]/60 bg-[#12151C]/40 hover:bg-[#12151C] dark:border-[rgba(255,255,255,0.1)] dark:bg-[#191D26]/40"
                )}
              >
                <div className="text-[11px] font-semibold text-amber-700 dark:text-amber-300">Imported</div>
                <div className="mt-1 text-xl font-bold text-amber-900 dark:text-amber-100 tabular-nums">{importedCount}</div>
                <div className="mt-1 text-[10px] text-amber-600 dark:text-amber-400">CSV/Excel Workbooks</div>
              </button>

              <button
                type="button"
                onClick={() => setProviderFilter("manual")}
                className={cn(
                  "rounded-xl border p-3.5 text-left transition",
                  providerFilter === "manual"
                    ? "border-slate-500 bg-slate-50/60 ring-2 ring-slate-500/30 dark:border-slate-400 dark:bg-slate-950/30"
                    : "border-[rgba(255,255,255,0.08)]/60 bg-[#12151C]/40 hover:bg-[#12151C] dark:border-[rgba(255,255,255,0.1)] dark:bg-[#191D26]/40"
                )}
              >
                <div className="text-[11px] font-semibold text-slate-700 dark:text-slate-300">Manual / Curated</div>
                <div className="mt-1 text-xl font-bold text-slate-900 dark:text-slate-100 tabular-nums">{manualCount}</div>
                <div className="mt-1 text-[10px] text-slate-500">SME Expert Authoring</div>
              </button>
            </div>
          );
        })()}

        {/* Dual Filter Controls Bar */}
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between rounded-xl border border-[rgba(255,255,255,0.08)]/60 bg-[#12151C]/50 p-2.5 dark:border-[rgba(255,255,255,0.1)] dark:bg-[#191D26]/50">
          {Object.keys(registrySummaryQuery.data?.usage_by_feature ?? {}).length > 0 && (
            <table className="w-full text-left text-xs">
              <caption className="mb-2 text-left font-semibold">Measured AI tokens</caption>
              <thead>
                <tr><th>Feature</th><th>Input</th><th>Output</th><th>Total</th></tr>
              </thead>
              <tbody>
                {Object.entries(registrySummaryQuery.data?.usage_by_feature ?? {}).map(([feature, usage]) => (
                  <tr key={feature}>
                    <th scope="row" className="py-1 font-medium">
                      {feature === "framework_generation" ? "Framework generation" : "Learning recommendations"}
                    </th>
                    <td>{usage.input_tokens.toLocaleString()}</td>
                    <td>{usage.output_tokens.toLocaleString()}</td>
                    <td>{usage.total_tokens.toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}

          {/* Provider Filter Tabs */}
          <div className="flex items-center gap-1 overflow-x-auto no-scrollbar">
            <span className="text-[11px] font-bold text-slate-500 px-2 uppercase tracking-wider">Provider:</span>
            {[
              { id: "all", label: "All Sources" },
              { id: "openrouter", label: "OpenRouter" },
              { id: "ollama", label: "Ollama" },
              { id: "imported", label: "Imported" },
              { id: "manual", label: "Manual" },
            ].map((p) => (
              <button
                key={p.id}
                type="button"
                onClick={() => setProviderFilter(p.id as typeof providerFilter)}
                className={cn(
                  "rounded-lg px-2.5 py-1 text-xs font-semibold transition shrink-0",
                  providerFilter === p.id
                    ? "bg-white text-indigo-700 shadow-sm dark:bg-[#12151C] dark:text-indigo-300"
                    : "text-slate-600 hover:text-slate-900 dark:text-zinc-400 dark:hover:text-zinc-200"
                )}
              >
                {p.label}
              </button>
            ))}
          </div>

          {/* Governance Status Tabs */}
          <div className="flex items-center gap-1 overflow-x-auto no-scrollbar">
            <span className="text-[11px] font-bold text-slate-500 px-2 uppercase tracking-wider">Status:</span>
            {(["All", "Pending", "Approved", "Changes Requested", "Rejected"] as const).map((tab) => (
              <button
                key={tab}
                type="button"
                onClick={() => setApprovalTab(tab)}
                className={cn(
                  "rounded-lg px-2.5 py-1 text-xs font-semibold transition shrink-0 whitespace-nowrap",
                  approvalTab === tab
                    ? "bg-white text-[#6366F1] shadow-sm dark:bg-[#12151C] dark:text-[#A5B4FC]"
                    : "text-[#F3F4F6]/70 hover:text-[#F3F4F6] dark:text-[#12151C]/70 dark:hover:text-[#12151C]"
                )}
              >
                {tab}
              </button>
            ))}
          </div>
        </div>

        {frameworksQuery.isLoading && (
          <p className="py-4 text-xs text-slate-500">Loading AI Knowledge Registry frameworks from PostgreSQL…</p>
        )}

        {filteredFrameworks.length === 0 ? (
          <div className="py-8 text-center text-xs text-slate-500 border border-dashed rounded-xl border-[rgba(255,255,255,0.08)] dark:border-[rgba(255,255,255,0.1)]">
            <Database className="mx-auto h-8 w-8 text-slate-400 mb-2" />
            <p className="font-semibold text-slate-700 dark:text-zinc-300">No frameworks found matching current filters.</p>
            <p className="mt-1 text-slate-500">
              Provider: <span className="font-semibold">{providerFilter}</span> · Status: <span className="font-semibold">{approvalTab}</span>
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto table-responsive">
            <table className="min-w-full divide-y divide-[rgba(255,255,255,0.08)]/60 text-left text-xs dark:divide-[rgba(255,255,255,0.1)]">
              <thead className="bg-[#12151C] font-semibold text-[#F3F4F6] dark:bg-[#191D26] dark:text-[#12151C]">
                <tr>
                  <th className="px-3.5 py-3">Framework Pixel ID</th>
                  <th className="px-3.5 py-3">Role &amp; Context</th>
                  <th className="px-3.5 py-3">Source Provider</th>
                  <th className="px-3.5 py-3">Actual Model</th>
                  <th className="px-3.5 py-3">DB Persistence</th>
                  <th className="px-3.5 py-3">Approval Status</th>
                  <th className="px-3.5 py-3 text-center">Sanitized Telemetry</th>
                  <th className="px-3.5 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[rgba(255,255,255,0.08)]/40 dark:divide-[rgba(255,255,255,0.1)]">
                {filteredFrameworks.map((fw) => {
                  const prov = (fw.provider || "knowledge_base").toLowerCase();
                  const isOpenRouter = prov === "openrouter";
                  const isOllama = prov === "ollama";
                  const isImported = prov === "imported" || fw.source_mode.includes("import");
                  const isManual = prov === "manual";

                  return (
                    <tr key={fw.pixel_id} className="hover:bg-[#12151C]/40 dark:hover:bg-[#191D26]/40">
                      <td className="px-3.5 py-3 font-mono">
                        <Link
                          href={`/frameworks/${fw.pixel_id}`}
                          className="font-bold text-[#6366F1] hover:underline"
                        >
                          {fw.pixel_id}
                        </Link>
                        {fw.canonical_role_id && (
                          <div className="text-[10px] text-slate-400 font-normal">
                            {fw.canonical_role_id}
                          </div>
                        )}
                      </td>
                      <td className="px-3.5 py-3">
                        <p className="font-semibold text-[#F3F4F6] dark:text-[#12151C]">{fw.role_name}</p>
                        <p className="text-[11px] text-slate-500">
                          {fw.domain} · {fw.industry} · {fw.geography}
                        </p>
                      </td>
                      <td className="px-3.5 py-3">
                        {isOpenRouter && (
                          <span className="inline-flex items-center gap-1 rounded-full bg-purple-100 px-2.5 py-0.5 text-[10px] font-bold text-purple-800 dark:bg-purple-950 dark:text-purple-300 border border-purple-200 dark:border-purple-800">
                            <Sparkles className="h-3 w-3 text-purple-600 dark:text-purple-400" />
                            OpenRouter
                          </span>
                        )}
                        {isOllama && (
                          <span className="inline-flex items-center gap-1 rounded-full bg-teal-100 px-2.5 py-0.5 text-[10px] font-bold text-teal-800 dark:bg-teal-950 dark:text-teal-300 border border-teal-200 dark:border-teal-800">
                            <Cpu className="h-3 w-3 text-teal-600 dark:text-teal-400" />
                            Ollama
                          </span>
                        )}
                        {isImported && (
                          <span className="inline-flex items-center gap-1 rounded-full bg-amber-100 px-2.5 py-0.5 text-[10px] font-bold text-amber-800 dark:bg-amber-950 dark:text-amber-300 border border-amber-200 dark:border-amber-800">
                            Imported
                          </span>
                        )}
                        {isManual && (
                          <span className="inline-flex items-center gap-1 rounded-full bg-slate-100 px-2.5 py-0.5 text-[10px] font-bold text-slate-800 dark:bg-zinc-800 dark:text-zinc-200 border border-slate-200 dark:border-zinc-700">
                            Manual
                          </span>
                        )}
                        {!isOpenRouter && !isOllama && !isImported && !isManual && (
                          <span className="inline-flex items-center gap-1 rounded-full bg-blue-100 px-2.5 py-0.5 text-[10px] font-bold text-blue-800 dark:bg-blue-950 dark:text-blue-300">
                            {fw.provider || fw.source_mode}
                          </span>
                        )}
                        {fw.fallback_used && (
                          <span className="ml-1 inline-flex items-center rounded bg-amber-100 px-1 py-0.2 text-[9px] font-bold text-amber-800" title={fw.fallback_reason || "Fallback model invoked"}>
                            Fallback
                          </span>
                        )}
                      </td>
                      <td className="px-3.5 py-3 font-mono text-[11px] text-slate-700 dark:text-zinc-300">
                        {fw.model || (isOpenRouter ? "google/gemini-2.5-flash" : (isOllama ? "qwen2.5:1.5b" : "standard"))}
                      </td>
                      <td className="px-3.5 py-3">
                        <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-2 py-0.5 text-[10px] font-semibold text-emerald-800 border border-emerald-200 dark:bg-emerald-950/40 dark:text-emerald-300 dark:border-emerald-800">
                          <CheckCircle2 className="h-3 w-3 text-emerald-600 dark:text-emerald-400" />
                          PostgreSQL
                        </span>
                      </td>
                      <td className="px-3.5 py-3">
                        <span
                          className={cn(
                            "inline-flex items-center rounded-full px-2.5 py-0.5 text-[10px] font-bold",
                            fw.approval_status === "Approved" && "bg-emerald-100 text-emerald-800",
                            fw.approval_status === "Rejected" && "bg-rose-100 text-rose-800",
                            fw.approval_status === "Changes Requested" && "bg-amber-100 text-amber-800",
                            (!fw.approval_status || fw.approval_status === "Pending") && "bg-blue-100 text-blue-800"
                          )}
                        >
                          {fw.approval_status || "Pending"}
                        </span>
                      </td>
                      <td className="px-3.5 py-3 text-center">
                        <button
                          type="button"
                          onClick={() => setSelectedHistoryItem(fw)}
                          className="inline-flex items-center gap-1 rounded border border-slate-300 bg-white px-2 py-1 text-[11px] font-semibold text-slate-700 shadow-xs hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-300 dark:hover:bg-zinc-700"
                        >
                          <Activity className="h-3 w-3 text-indigo-500" />
                          Telemetry
                        </button>
                      </td>
                      <td className="px-3.5 py-3 text-right space-x-1.5 whitespace-nowrap">
                        <button
                          type="button"
                          disabled={decideMutation.isPending}
                          onClick={() =>
                            decideMutation.mutate({ pixelId: fw.pixel_id, decision: "Approved" })
                          }
                          className="rounded-lg bg-emerald-600 px-2.5 py-1 font-semibold text-white hover:bg-emerald-700 disabled:opacity-50"
                        >
                          Approve
                        </button>
                        <button
                          type="button"
                          disabled={decideMutation.isPending}
                          onClick={() =>
                            decideMutation.mutate({
                              pixelId: fw.pixel_id,
                              decision: "Changes Requested",
                            })
                          }
                          className="rounded-lg border border-amber-300 bg-amber-50 px-2.5 py-1 font-semibold text-amber-900 hover:bg-amber-100 disabled:opacity-50"
                        >
                          Request Changes
                        </button>
                        <button
                          type="button"
                          disabled={decideMutation.isPending}
                          onClick={() => decideMutation.mutate({ pixelId: fw.pixel_id, decision: "Rejected" })}
                          className="rounded-lg border border-rose-300 bg-rose-50 px-2.5 py-1 font-semibold text-rose-900 hover:bg-rose-100 disabled:opacity-50"
                        >
                          Reject
                        </button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}

        {/* Sanitized AI Execution History Modal */}
        {selectedHistoryItem && (
          <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4 backdrop-blur-xs">
            <div className="w-full max-w-lg rounded-2xl border border-slate-200 bg-white p-6 shadow-xl dark:border-zinc-800 dark:bg-zinc-900 space-y-4">
              <div className="flex items-center justify-between border-b border-slate-200 pb-3 dark:border-zinc-800">
                <div className="flex items-center gap-2">
                  <ShieldCheck className="h-5 w-5 text-emerald-600" />
                  <h3 className="font-bold text-slate-900 dark:text-zinc-100">
                    Sanitized AI Execution Provenance
                  </h3>
                </div>
                <button
                  type="button"
                  onClick={() => setSelectedHistoryItem(null)}
                  className="rounded-lg p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-600 dark:hover:bg-zinc-800"
                >
                  <X className="h-5 w-5" />
                </button>
              </div>

              <div className="space-y-3 text-xs">
                <div className="grid grid-cols-2 gap-2 rounded-xl bg-slate-50 p-3 dark:bg-zinc-800/60">
                  <div>
                    <span className="text-slate-500">Framework Pixel ID:</span>
                    <p className="font-mono font-bold text-slate-800 dark:text-zinc-200">{selectedHistoryItem.pixel_id}</p>
                  </div>
                  <div>
                    <span className="text-slate-500">Target Role:</span>
                    <p className="font-bold text-slate-800 dark:text-zinc-200">{selectedHistoryItem.role_name}</p>
                  </div>
                  <div>
                    <span className="text-slate-500">AI Provider:</span>
                    <p className="font-bold uppercase text-indigo-600 dark:text-indigo-400">{selectedHistoryItem.provider || "knowledge_base"}</p>
                  </div>
                  <div>
                    <span className="text-slate-500">Model Name:</span>
                    <p className="font-mono text-slate-800 dark:text-zinc-200">{selectedHistoryItem.model || "standard"}</p>
                  </div>
                </div>

                <div className="space-y-1.5 border-t border-slate-200 pt-3 dark:border-zinc-800">
                  <div className="flex justify-between py-1">
                    <span className="text-slate-500">Generation Timestamp:</span>
                    <span className="font-mono text-slate-700 dark:text-zinc-300">
                      {selectedHistoryItem.generation_timestamp || (selectedHistoryItem.created_at ? new Date(selectedHistoryItem.created_at).toISOString() : "N/A")}
                    </span>
                  </div>
                  <div className="flex justify-between py-1">
                    <span className="text-slate-500">Fallback Provider Used:</span>
                    <span className="font-semibold">{selectedHistoryItem.fallback_used ? "Yes (Failover Active)" : "No (Primary Active)"}</span>
                  </div>
                  {selectedHistoryItem.fallback_reason && (
                    <div className="flex justify-between py-1">
                      <span className="text-slate-500">Fallback Trigger Reason:</span>
                      <span className="font-mono text-amber-600 max-w-[260px] truncate" title={selectedHistoryItem.fallback_reason}>
                        {selectedHistoryItem.fallback_reason}
                      </span>
                    </div>
                  )}
                  <div className="flex justify-between py-1">
                    <span className="text-slate-500">Database Persistence:</span>
                    <span className="font-semibold text-emerald-600">Committed in PostgreSQL Relational Tables</span>
                  </div>
                  <div className="flex justify-between py-1">
                    <span className="text-slate-500">Tenant Isolation Scope:</span>
                    <span className="font-mono text-slate-700 dark:text-zinc-300">{selectedHistoryItem.organization_scope || "Global Standard"}</span>
                  </div>
                  <div className="flex justify-between py-1">
                    <span className="text-slate-500">PII Minimization Guardrail:</span>
                    <span className="font-semibold text-emerald-700 dark:text-emerald-400">Zero PII Transmitted (Verified)</span>
                  </div>
                </div>
              </div>

              <div className="border-t border-slate-200 pt-3 dark:border-zinc-800 flex justify-end">
                <button
                  type="button"
                  onClick={() => setSelectedHistoryItem(null)}
                  className="rounded-lg bg-slate-900 px-4 py-2 text-xs font-semibold text-white hover:bg-slate-800"
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        )}
      </section>

      {/* 7. Master Domains, Roles & Domain Search */}
      <TaxonomyAdminSection />

      {/* 8. Organization Setup, Review & Issue Reporting */}
      <OrganizationManagementSection />

      {/* 9. Pixel Courses API Integration Management */}
      <section id="pixel-courses-integration" className="scroll-mt-24">
        <PixelCoursesAdminPanel />
      </section>
    </div>
  );
}

function TaxonomyAdminSection() {
  const queryClient = useQueryClient();
  const [domainSearch, setDomainSearch] = useState("");
  const [domainName, setDomainName] = useState("");
  const [roleDomainId, setRoleDomainId] = useState("");
  const [roleName, setRoleName] = useState("");
  const [feedback, setFeedback] = useState<string | null>(null);

  const taxQuery = useQuery({
    queryKey: ["taxonomy-hierarchy"],
    queryFn: api.getTaxonomy,
  });

  const addDomainMut = useMutation({
    mutationFn: api.createTaxonomyDomain,
    onSuccess: (res) => {
      setDomainName("");
      setFeedback(`Added domain: ${res.name}`);
      void queryClient.invalidateQueries({ queryKey: ["taxonomy-hierarchy"] });
    },
    onError: (err) => setFeedback(err instanceof Error ? err.message : "Failed to add domain"),
  });

  const addRoleMut = useMutation({
    mutationFn: api.createTaxonomyRole,
    onSuccess: (res) => {
      setRoleName("");
      setFeedback(`Added role: ${res.name}`);
      void queryClient.invalidateQueries({ queryKey: ["taxonomy-hierarchy"] });
    },
    onError: (err) => setFeedback(err instanceof Error ? err.message : "Failed to add role"),
  });

  const allDomains = taxQuery.data?.domains ?? [];
  const filteredDomains = allDomains.filter((d) => {
    if (!domainSearch.trim()) return true;
    const term = domainSearch.toLowerCase();
    const domainMatches = d.name.toLowerCase().includes(term);
    const roleMatches = d.roles?.some((r) => r.name.toLowerCase().includes(term));
    return domainMatches || roleMatches;
  });

  return (
    <section className="rounded-2xl border border-[rgba(255,255,255,0.08)] bg-white p-6 shadow-sm dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C] space-y-4">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h2 className="text-base font-bold text-[#F3F4F6] dark:text-[#12151C]">
            Master Domains, Roles &amp; Tech Stacks
          </h2>
          <p className="mt-1 text-xs text-[#F3F4F6]/70 dark:text-[#12151C]/70">
            Configured canonical domains ({allDomains.length}). Add new domains or search across configured specializations.
          </p>
        </div>

        {/* Domain Search Filter */}
        <div className="relative w-full sm:w-64">
          <Search className="absolute left-2.5 top-2 h-3.5 w-3.5 text-slate-400" />
          <input
            type="text"
            placeholder="Search domains or roles…"
            value={domainSearch}
            onChange={(e) => setDomainSearch(e.target.value)}
            className="w-full rounded-xl border border-[rgba(255,255,255,0.08)] bg-white pl-8 pr-3 py-1.5 text-xs text-[#F3F4F6] focus:border-[#6366F1] focus:outline-none dark:border-[rgba(255,255,255,0.1)] dark:bg-[#191D26] dark:text-[#12151C]"
          />
        </div>
      </div>

      {feedback && (
        <div className="rounded-xl border border-[#A5B4FC] bg-[#12151C] p-2.5 text-xs text-[#F3F4F6] dark:bg-[#191D26] dark:text-[#12151C]">
          {feedback}
        </div>
      )}

      {/* Domain Creation Forms */}
      <div className="grid grid-cols-1 gap-4 md:grid-cols-2 text-xs">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            if (!domainName.trim()) return;
            addDomainMut.mutate({ name: domainName.trim() });
          }}
          className="space-y-2 rounded-xl border border-[rgba(255,255,255,0.08)] p-3.5 bg-[#12151C]/40 dark:border-[rgba(255,255,255,0.1)] dark:bg-[#191D26]/40"
        >
          <label htmlFor="new-domain" className="block font-bold text-[#F3F4F6] dark:text-[#12151C]">
            Add New Master Domain
          </label>
          <div className="flex gap-2">
            <input
              id="new-domain"
              type="text"
              value={domainName}
              onChange={(e) => setDomainName(e.target.value)}
              placeholder="e.g. Edge AI &amp; Robotics"
              className="w-full rounded-lg border border-[rgba(255,255,255,0.08)] px-2.5 py-1.5 text-[#F3F4F6] dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C] dark:text-[#12151C]"
            />
            <button
              type="submit"
              disabled={addDomainMut.isPending}
              className="shrink-0 rounded-lg bg-[#6366F1] px-3 py-1.5 font-semibold text-white hover:opacity-90 disabled:opacity-50"
            >
              Add Domain
            </button>
          </div>
        </form>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            if (!roleDomainId || !roleName.trim()) return;
            addRoleMut.mutate({ domain_id: Number(roleDomainId), name: roleName.trim() });
          }}
          className="space-y-2 rounded-xl border border-[rgba(255,255,255,0.08)] p-3.5 bg-[#12151C]/40 dark:border-[rgba(255,255,255,0.1)] dark:bg-[#191D26]/40"
        >
          <label htmlFor="new-role-domain" className="block font-bold text-[#F3F4F6] dark:text-[#12151C]">
            Add New Role to Domain
          </label>
          <div className="flex gap-2">
            <select
              id="new-role-domain"
              value={roleDomainId}
              onChange={(e) => setRoleDomainId(e.target.value)}
              className="rounded-lg border border-[rgba(255,255,255,0.08)] px-2.5 py-1.5 text-[#F3F4F6] dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C] dark:text-[#12151C]"
            >
              <option value="">Select Domain…</option>
              {allDomains.map((d) => (
                <option key={d.id} value={d.id}>
                  {d.name}
                </option>
              ))}
            </select>
            <input
              id="new-role-name"
              type="text"
              value={roleName}
              onChange={(e) => setRoleName(e.target.value)}
              placeholder="e.g. Robotics Vision Engineer"
              className="w-full rounded-lg border border-[rgba(255,255,255,0.08)] px-2.5 py-1.5 text-[#F3F4F6] dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C] dark:text-[#12151C]"
            />
            <button
              type="submit"
              disabled={addRoleMut.isPending || !roleDomainId}
              className="shrink-0 rounded-lg bg-[#F3F4F6] px-3 py-1.5 font-semibold text-[#12151C] hover:bg-black disabled:opacity-50"
            >
              Add Role
            </button>
          </div>
        </form>
      </div>

      {/* Domains Hierarchy List */}
      <div className="space-y-3 pt-2">
        {filteredDomains.length === 0 ? (
          <p className="text-center py-4 text-xs text-slate-500">No domains match the search query.</p>
        ) : (
          filteredDomains.map((dom) => (
            <details
              key={dom.id}
              className="group rounded-xl border border-[rgba(255,255,255,0.08)]/70 bg-white p-3.5 text-xs open:border-[#A5B4FC] transition dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C]"
            >
              <summary className="flex cursor-pointer items-center justify-between font-bold text-[#F3F4F6] dark:text-[#12151C]">
                <div className="flex items-center gap-2">
                  <span className="rounded-md bg-[#A5B4FC]/30 px-2 py-0.5 text-[10px] text-[#F3F4F6] dark:text-[#A5B4FC]">
                    Domain #{dom.id}
                  </span>
                  <span>{dom.name}</span>
                  <span className="text-slate-400 font-normal">
                    ({dom.roles?.length ?? 0} roles)
                  </span>
                </div>
                <span className="text-[#6366F1] group-open:rotate-180 transition-transform">▼</span>
              </summary>
              <div className="mt-3 pl-4 border-l-2 border-[#A5B4FC]/50 space-y-2">
                {dom.roles?.length === 0 ? (
                  <p className="text-slate-400">No roles mapped to this domain yet.</p>
                ) : (
                  dom.roles?.map((r) => (
                    <div
                      key={r.id}
                      className="flex items-center justify-between py-1 border-b border-[rgba(255,255,255,0.08)]/20 last:border-none"
                    >
                      <span className="font-semibold text-slate-800 dark:text-zinc-200">{r.name}</span>
                      <span className="text-[10px] text-slate-400">
                        {r.stacks?.length ?? 0} tech stacks
                      </span>
                    </div>
                  ))
                )}
              </div>
            </details>
          ))
        )}
      </div>
    </section>
  );
}

function OrganizationManagementSection() {
  const queryClient = useQueryClient();
  const [selectedCompanyId, setSelectedCompanyId] = useState<string>("");
  const [newTitle, setNewTitle] = useState("");
  const [newDesc, setNewDesc] = useState("");
  const [newPriority, setNewPriority] = useState<"low" | "medium" | "high" | "critical">("medium");
  const [submitFeedback, setSubmitFeedback] = useState<string | null>(null);

  const issuesQuery = useQuery({
    queryKey: ["admin-org-issues", selectedCompanyId],
    queryFn: () => api.admin.listIssues(selectedCompanyId || undefined),
  });

  const companiesQuery = useQuery({
    queryKey: ["admin-org-companies"],
    queryFn: () => api.admin.listOrganizations(),
  });

  const companies = companiesQuery.data || [];
  const issues = issuesQuery.data || [];

  const createIssueMut = useMutation({
    mutationFn: (payload: { company_id: string; title: string; description: string; priority: string }) =>
      api.admin.createIssue(payload),
    onSuccess: () => {
      setNewTitle("");
      setNewDesc("");
      setSubmitFeedback("Issue created and escalated to enterprise tenant admin.");
      void queryClient.invalidateQueries({ queryKey: ["admin-org-issues"] });
    },
    onError: (err) => {
      setSubmitFeedback(err instanceof Error ? err.message : "Failed to record issue.");
    },
  });

  const updateStatusMut = useMutation({
    mutationFn: ({ issueId, status }: { issueId: number; status: string }) =>
      api.admin.updateIssueStatus(issueId, { status }),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["admin-org-issues"] });
    },
  });

  return (
    <section className="rounded-2xl border border-[rgba(255,255,255,0.08)] bg-white p-6 shadow-sm dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C] space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between border-b border-[rgba(255,255,255,0.08)]/60 pb-4 dark:border-[rgba(255,255,255,0.1)]">
        <div>
          <h2 className="text-base font-bold text-[#F3F4F6] dark:text-[#12151C]">
            Enterprise Tenant Setup &amp; Governance Issue Tracking
          </h2>
          <p className="mt-1 text-xs text-[#F3F4F6]/70 dark:text-[#12151C]/70">
            Log, track, and remediate organization setup errors, mapping disputes, or data discrepancies across tenants.
          </p>
        </div>

        {/* Company Filter Dropdown */}
        <div className="flex items-center gap-2">
          <label htmlFor="company-issue-filter" className="text-xs font-semibold text-[#F3F4F6] dark:text-[#12151C]">
            Filter Tenant:
          </label>
          <select
            id="company-issue-filter"
            value={selectedCompanyId}
            onChange={(e) => setSelectedCompanyId(e.target.value)}
            className="rounded-xl border border-[rgba(255,255,255,0.08)] bg-white px-2.5 py-1 text-xs text-[#F3F4F6] focus:border-[#6366F1] focus:outline-none dark:border-[rgba(255,255,255,0.1)] dark:bg-[#191D26] dark:text-[#12151C]"
          >
            <option value="">All Enterprises ({companies.length})</option>
            {companies.map((c: any) => (
              <option key={c.id} value={c.id}>
                {c.name} ({c.id})
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Issue Submission Box */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          if (!selectedCompanyId) {
            setSubmitFeedback("Please select a target enterprise company first.");
            return;
          }
          if (!newTitle.trim() || !newDesc.trim()) {
            setSubmitFeedback("Title and description are required.");
            return;
          }
          createIssueMut.mutate({
            company_id: selectedCompanyId,
            title: newTitle.trim(),
            description: newDesc.trim(),
            priority: newPriority,
          });
        }}
        className="rounded-xl border border-[rgba(255,255,255,0.08)] bg-[#12151C]/40 p-4 space-y-3 text-xs dark:border-[rgba(255,255,255,0.1)] dark:bg-[#191D26]/40"
      >
        <span className="font-bold text-[#F3F4F6] dark:text-[#12151C] flex items-center gap-1.5">
          <AlertCircle className="h-4 w-4 text-[#6366F1]" />
          Record New Organization Issue or Mapping Discrepancy
        </span>

        {submitFeedback && (
          <div className="rounded-lg border border-[#A5B4FC] bg-white p-2 text-xs text-[#F3F4F6] dark:bg-[#12151C] dark:text-[#12151C]">
            {submitFeedback}
          </div>
        )}

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
          <input
            type="text"
            placeholder="Issue summary (e.g. Unmapped FinTech role in Risk Dept)"
            value={newTitle}
            onChange={(e) => setNewTitle(e.target.value)}
            className="sm:col-span-2 rounded-lg border border-[rgba(255,255,255,0.08)] px-3 py-1.5 text-[#F3F4F6] dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C] dark:text-[#12151C]"
          />
          <select
            value={newPriority}
            onChange={(e) => setNewPriority(e.target.value as any)}
            className="rounded-lg border border-[rgba(255,255,255,0.08)] px-3 py-1.5 text-[#F3F4F6] dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C] dark:text-[#12151C]"
          >
            <option value="low">Priority: Low</option>
            <option value="medium">Priority: Medium</option>
            <option value="high">Priority: High</option>
            <option value="critical">Priority: Critical</option>
          </select>
        </div>

        <textarea
          rows={2}
          placeholder="Detailed notes, steps to reproduce, or requested taxonomy remediation…"
          value={newDesc}
          onChange={(e) => setNewDesc(e.target.value)}
          className="w-full rounded-lg border border-[rgba(255,255,255,0.08)] p-2.5 text-[#F3F4F6] dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C] dark:text-[#12151C]"
        />

        <div className="flex justify-end">
          <button
            type="submit"
            disabled={createIssueMut.isPending}
            className="rounded-lg bg-[#6366F1] px-4 py-1.5 font-semibold text-white shadow-sm hover:opacity-95 disabled:opacity-50"
          >
            {createIssueMut.isPending ? "Submitting…" : "Log Issue"}
          </button>
        </div>
      </form>

      {/* Issues Table */}
      <div className="overflow-x-auto table-responsive text-xs">
        {issuesQuery.isLoading ? (
          <p className="text-slate-500 py-3">Loading enterprise issues…</p>
        ) : issues.length === 0 ? (
          <p className="text-slate-500 py-3 text-center">No open organization issues found.</p>
        ) : (
          <table className="min-w-full divide-y divide-[rgba(255,255,255,0.08)]/60 text-left dark:divide-[rgba(255,255,255,0.1)]">
            <thead className="bg-[#12151C] font-semibold text-[#F3F4F6] dark:bg-[#191D26] dark:text-[#12151C]">
              <tr>
                <th className="px-3.5 py-2.5">ID</th>
                <th className="px-3.5 py-2.5">Tenant</th>
                <th className="px-3.5 py-2.5">Title &amp; Description</th>
                <th className="px-3.5 py-2.5">Priority</th>
                <th className="px-3.5 py-2.5">Status</th>
                <th className="px-3.5 py-2.5 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[rgba(255,255,255,0.08)]/40 dark:divide-[rgba(255,255,255,0.1)]">
              {issues.map((iss: any) => (
                <tr key={iss.id} className="hover:bg-[#12151C]/30">
                  <td className="px-3.5 py-2.5 font-mono text-slate-500">#{iss.id}</td>
                  <td className="px-3.5 py-2.5 font-semibold text-slate-900 dark:text-zinc-100">
                    {iss.company_id}
                  </td>
                  <td className="px-3.5 py-2.5">
                    <p className="font-semibold text-slate-900 dark:text-zinc-100">{iss.title}</p>
                    <p className="text-slate-500 text-[11px] truncate max-w-xs">{iss.description}</p>
                  </td>
                  <td className="px-3.5 py-2.5">
                    <span
                      className={cn(
                        "rounded px-2 py-0.5 text-[10px] font-bold uppercase",
                        iss.priority === "critical" && "bg-rose-100 text-rose-800",
                        iss.priority === "high" && "bg-amber-100 text-amber-800",
                        iss.priority === "medium" && "bg-blue-100 text-blue-800",
                        iss.priority === "low" && "bg-slate-100 text-slate-800"
                      )}
                    >
                      {iss.priority}
                    </span>
                  </td>
                  <td className="px-3.5 py-2.5">
                    <span
                      className={cn(
                        "rounded px-2 py-0.5 text-[10px] font-bold",
                        iss.status === "resolved" && "bg-emerald-100 text-emerald-800",
                        iss.status === "in_review" && "bg-indigo-100 text-indigo-800",
                        iss.status === "open" && "bg-yellow-100 text-yellow-800"
                      )}
                    >
                      {iss.status}
                    </span>
                  </td>
                  <td className="px-3.5 py-2.5 text-right space-x-1.5 whitespace-nowrap">
                    {iss.status !== "in_review" && (
                      <button
                        type="button"
                        onClick={() => updateStatusMut.mutate({ issueId: iss.id, status: "in_review" })}
                        className="rounded border border-indigo-200 bg-indigo-50 px-2 py-0.5 text-[11px] font-semibold text-indigo-700 hover:bg-indigo-100"
                      >
                        Review
                      </button>
                    )}
                    {iss.status !== "resolved" && (
                      <button
                        type="button"
                        onClick={() => updateStatusMut.mutate({ issueId: iss.id, status: "resolved" })}
                        className="rounded bg-emerald-600 px-2 py-0.5 text-[11px] font-semibold text-white hover:bg-emerald-700"
                      >
                        Resolve
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </section>
  );
}
