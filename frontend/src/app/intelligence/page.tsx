"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { getAuthToken, API_BASE } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { PersonalizedGreeting } from "@/components/PersonalizedGreeting";
import {
  BarChart3,
  Users,
  Briefcase,
  Layers,
  AlertTriangle,
  TrendingUp,
  ShieldAlert,
  ShieldCheck,
  CheckCircle2,
  Clock,
  Compass,
  ArrowRight,
  Download,
  Filter,
  Eye,
  EyeOff,
  Flame,
  FileSpreadsheet,
} from "lucide-react";

interface DepartmentIntelligence {
  department_id: string;
  department_name: string;
  total_employees: number;
  assessed_employees: number;
  assessment_rate_pct: number;
  avg_gap_points: number;
  critical_gap_roles_count: number;
  is_suppressed: boolean;
}

interface CriticalSkillShortage {
  skill_id: string;
  skill_name: string;
  category: string;
  trend: string;
  roles_requiring_count: number;
  employees_with_gap_count: number;
  total_gap_points_deficit: number;
  avg_required_level: number;
  avg_current_level: number;
}

interface CompanyIntelligenceSummary {
  company_id: string;
  company_name: string;
  total_employees: number;
  total_roles: number;
  total_mapped_skills: number;
  roles_with_complete_profiles: number;
  employees_assessed: number;
  assessment_coverage_pct: number;
  emerging_skills_count: number;
  potential_mobility_count: number;
  roles_without_pipeline_count: number;
  gap_distribution: Record<string, number>;
  critical_shortages: CriticalSkillShortage[];
  department_breakdown: DepartmentIntelligence[];
  reporting_period: string;
  last_refreshed_at: string;
  privacy_threshold: number;
  metrics_suppressed: boolean;
}

interface SkillHeatmapItem {
  skill_id: string;
  skill_name: string;
  category: string;
  trend: string;
  roles_requiring: number;
  employees_proficient: number;
  employees_evaluated: number;
  coverage_pct: number;
  shortage_risk: "Low" | "Moderate" | "High" | "Critical";
}

interface MobilityPipelineRole {
  role_id: string;
  role_title: string;
  department_name: string;
  ready_now_count: number;
  ready_6_12m_count: number;
  ready_12_24m_count: number;
  long_term_count: number;
  has_incoming_paths: boolean;
  pipeline_health: "Healthy" | "Developing" | "Vulnerable" | "No Pipeline";
}

interface MappingInventory {
  industries: string[];
  totals: Record<"active" | "archived" | "all" | "Current" | "Emerging" | "Declining", number>;
  companies: Array<{ company_id: string; name: string; active: number; archived: number }>;
}

export default function WorkforceIntelligencePage() {
  const { hasPermission, user } = useAuth();
  const isDepartmentHead = user?.role === "dept_head";
  const canView = isDepartmentHead || hasPermission("intelligence:read") || hasPermission("org:employees:read") || hasPermission("org:read_all");
  const isPlatform = user?.role === "platform_admin" || user?.role === "super_admin";
  const [industry, setIndustry] = useState("");
  const [companyId, setCompanyId] = useState("");
  const [activeTab, setActiveTab] = useState<"overview" | "heatmap" | "pipeline">("overview");

  useEffect(() => {
    if (typeof window !== "undefined") {
      const params = new URLSearchParams(window.location.search);
      const view = params.get("view");
      if (view === "capabilities" || view === "heatmap") {
        setActiveTab("heatmap");
      }
    }
  }, []);
  const [summary, setSummary] = useState<CompanyIntelligenceSummary | null>(null);
  const [heatmap, setHeatmap] = useState<SkillHeatmapItem[]>([]);
  const [pipeline, setPipeline] = useState<MobilityPipelineRole[]>([]);
  const [selectedDept, setSelectedDept] = useState<string>("");
  const [departments, setDepartments] = useState<DepartmentIntelligence[]>([]);
  const [metricsRetry, setMetricsRetry] = useState(0);
  const [loading, setLoading] = useState<boolean>(true);
  const [loadError, setLoadError] = useState("");

  const apiBase = API_BASE;

  const getAuthHeaders = (): Record<string, string> => {
    const token = getAuthToken();
    const headers: Record<string, string> = {};
    if (token) {
      headers["Authorization"] = `Bearer ${token}`;
    }
    return headers;
  };

  const inventory = useQuery({
    queryKey: ["mapping-inventory", user?.id, industry],
    enabled: canView && Boolean(user),
    queryFn: async ({ signal }): Promise<MappingInventory> => {
      const params = new URLSearchParams({ industry });
      const response = await fetch(`${API_BASE}/api/v1/intelligence/mapping-inventory?${params}`, {
        headers: getAuthHeaders(), signal,
      });
      if (!response.ok) throw new Error("Unable to load mapping inventory.");
      return response.json();
    },
  });

  useEffect(() => {
    const controller = new AbortController();
    const loadWorkforceMetrics = async () => {
      setLoadError("");
      setSummary(null);
      setHeatmap([]);
      setPipeline([]);
      if (!canView || !user || (isPlatform && !companyId)) {
        setLoading(false);
        return;
      }
      setLoading(true);
      const params = new URLSearchParams();
      if (selectedDept) params.set("department_id", selectedDept);
      if (companyId) params.set("company_id", companyId);
      try {
        const [nextSummary, nextHeatmap, nextPipeline] = await Promise.all(
          ["summary", "heatmap", "pipeline"].map(async (path) => {
            const response = await fetch(`${API_BASE}/api/v1/intelligence/${path}?${params}`, {
              headers: getAuthHeaders(), signal: controller.signal,
            });
            if (!response.ok) throw new Error("Unable to load workforce metrics.");
            return response.json();
          })
        );
        if (controller.signal.aborted) return;
        setSummary(nextSummary);
        if (!selectedDept) setDepartments(nextSummary.department_breakdown);
        setHeatmap(nextHeatmap);
        setPipeline(nextPipeline);
      } catch {
        if (!controller.signal.aborted) setLoadError("Unable to load workforce metrics.");
      } finally {
        if (!controller.signal.aborted) setLoading(false);
      }
    };
    void loadWorkforceMetrics();
    return () => controller.abort();
  }, [selectedDept, canView, user, isPlatform, companyId, metricsRetry]);

  const handleExportCSV = () => {
    if (!summary) return;
    const rows = [
      ["Metric", "Value"],
      ["Report", "Role Skill Framework Workforce Intelligence"],
      ["Company", summary.company_name],
      ["Reporting Period", summary.reporting_period],
      ["Last Refreshed", summary.last_refreshed_at],
      ["Total Headcount", employeeMetric(summary.total_employees)],
      ["Active Roles", summary.total_roles.toString()],
      ["Mapped Active Skills", summary.total_mapped_skills.toString()],
      ["Assessment Coverage %", employeeMetric(`${summary.assessment_coverage_pct}%`)],
      ["Potential Internal Mobility", employeeMetric(summary.potential_mobility_count)],
      ["Roles with No Pipeline", employeeMetric(summary.roles_without_pipeline_count)],
    ];

    const csv = rows.map((row) => row.map((value) => `"${value.replaceAll('"', '""')}"`).join(",")).join("\r\n");
    const encodedUri = URL.createObjectURL(new Blob([csv], { type: "text/csv;charset=utf-8" }));
    const link = document.createElement("a");
    link.setAttribute("href", encodedUri);
    link.setAttribute("download", `workforce_intelligence_${summary.company_id}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(encodedUri);
  };

  function employeeMetric(value: string | number) {
    return summary?.metrics_suppressed ? "Suppressed" : String(value);
  }

  if (!canView) {
    return (
      <div className="rounded-xl border border-amber-200 bg-amber-50 p-6 text-center text-amber-800 dark:border-amber-800 dark:bg-amber-950/40 dark:text-amber-300">
        <p role="alert" className="text-sm font-medium">Workforce intelligence access is required.</p>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Personalized Greeting */}
      <PersonalizedGreeting activePersona="executive" showJourneyToggle={false} />

      {/* Title and Controls */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-200 pb-6 dark:border-zinc-800">
        <div>
          <div className="flex items-center gap-3 mb-1">
            <div className="p-2.5 bg-blue-50 text-blue-600 rounded-xl border border-blue-200 dark:bg-blue-950/50 dark:border-blue-800/60 dark:text-blue-400">
              <BarChart3 className="w-6 h-6" />
            </div>
            <h1 className="text-2xl md:text-3xl font-extrabold tracking-tight text-[#F3F4F6]">
              Workforce Intelligence Dashboard
            </h1>
            <span className="px-2.5 py-0.5 text-xs font-semibold rounded-md bg-blue-50 text-blue-700 border border-blue-200 dark:bg-blue-950 dark:text-blue-300 dark:border-blue-800">
              Enterprise Analytics
            </span>
          </div>
          <p className="text-sm text-[#9CA3AF] max-w-2xl">
            Turn individual competency assessments into enterprise-level workforce insights. Strictly active mappings, privacy-governed group aggregations, and talent pipeline diagnostics.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={handleExportCSV}
            disabled={loading || !summary}
            className="inline-flex items-center gap-2 px-4 py-2 text-xs font-semibold rounded-lg bg-[#12151C] hover:bg-slate-50 dark:hover:bg-zinc-700 text-slate-700 dark:text-zinc-200 border border-white/10 transition-all cursor-pointer shadow-xs"
          >
            <Download className="w-4 h-4" />
            Export Report
          </button>
        </div>
      </div>

      <section className="space-y-4 rounded-2xl border border-slate-200 bg-white p-5 shadow-2xs dark:border-zinc-800 dark:bg-zinc-900" aria-labelledby="mapping-inventory-heading">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 border-b border-slate-100 pb-3 dark:border-zinc-800">
          <div>
            <h2 id="mapping-inventory-heading" className="text-base font-bold text-[#F3F4F6] flex items-center gap-2">
              <Layers className="h-4 w-4 text-blue-600 dark:text-blue-400" />
              Role-Skill Mapping Inventory
            </h2>
            <p className="text-xs text-[#9CA3AF]">
              Aggregated governance inventory across active company roles and master taxonomies.
            </p>
          </div>
          <label className="flex items-center gap-2 text-xs font-semibold text-[#9CA3AF]">
            Industry:
            <select
              className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs font-medium text-slate-800 outline-none focus:border-blue-500 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 cursor-pointer"
              value={industry}
              onChange={(event) => {
                setIndustry(event.target.value);
                setCompanyId("");
                setSelectedDept("");
              }}
            >
              <option value="">All permitted industries</option>
              {inventory.data?.industries.map((option) => <option key={option}>{option}</option>)}
            </select>
          </label>
        </div>

        {inventory.isPending && <p role="status" className="text-xs text-slate-500 animate-pulse">Loading mapping inventory…</p>}
        {inventory.isError && <p role="alert" className="text-xs font-semibold text-rose-600">{inventory.error.message}</p>}
        {inventory.data && (
          <div className="space-y-4">
            <dl className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
              {([
                ["active", "Active Mappings", "text-emerald-600 dark:text-emerald-400"],
                ["Current", "Current Demand", "text-blue-600 dark:text-blue-400"],
                ["Emerging", "Emerging Skills", "text-purple-600 dark:text-purple-400"],
                ["Declining", "Declining Skills", "text-amber-600 dark:text-amber-400"],
                ["archived", "Archived Mappings", "text-[#9CA3AF]"],
                ["all", "Total Repository", "text-[#F3F4F6]"],
              ] as const).map(([key, label, color]) => (
                <div key={key} className="rounded-xl border border-slate-100 bg-slate-50/60 p-3 dark:border-zinc-800 dark:bg-zinc-800/40">
                  <dt className="text-[10px] font-bold uppercase tracking-wider text-slate-400">{label}</dt>
                  <dd className={`mt-1 text-xl font-black ${color}`}>{inventory.data.totals[key]}</dd>
                </div>
              ))}
            </dl>

            <div className="flex flex-wrap items-center gap-2 pt-1 text-xs">
              <span className="font-semibold text-[#9CA3AF]">Tenant Scopes:</span>
              <ul className="flex flex-wrap items-center gap-2">
                {inventory.data.companies.map((company) => (
                  <li key={company.company_id} className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-2.5 py-1 text-slate-700 shadow-2xs dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-300">
                    <strong className="font-bold">{company.name}</strong>
                    <span className="text-[11px] text-slate-400">· {company.active} active · {company.archived} archived</span>
                  </li>
                ))}
              </ul>
            </div>

            {isPlatform && (
              <label className="flex flex-wrap items-center gap-2 pt-2 text-xs font-semibold text-slate-700 dark:text-zinc-300 border-t border-slate-100 dark:border-zinc-800">
                Scope Metrics by Organisation:
                <select
                  aria-label="Organisation for workforce metrics"
                  className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs font-medium text-slate-800 outline-none focus:border-blue-500 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 cursor-pointer"
                  value={companyId}
                  onChange={(event) => {
                    setCompanyId(event.target.value);
                    setSelectedDept("");
                    setDepartments([]);
                  }}
                >
                  <option value="">Select an organisation</option>
                  {inventory.data.companies.map((company) => (
                    <option key={company.company_id} value={company.company_id}>{company.name}</option>
                  ))}
                </select>
              </label>
            )}
            {!isDepartmentHead && departments.length > 0 && (
              <label className="flex items-center gap-2 text-xs font-semibold">
                Department for workforce metrics
                <select className="rounded-lg border bg-white p-2 dark:bg-slate-900" value={selectedDept}
                  onChange={(event) => setSelectedDept(event.target.value)}>
                  <option value="">All departments</option>
                  {departments.map((department) => (
                    <option key={department.department_id} value={department.department_id}>{department.department_name}</option>
                  ))}
                </select>
              </label>
            )}
          </div>
        )}
      </section>
      {loadError && (
        <div role="alert" className="flex items-center gap-2 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-xs font-semibold text-rose-800 dark:border-rose-900/50 dark:bg-rose-950/40 dark:text-rose-300">
          <AlertTriangle className="h-4 w-4 shrink-0 text-rose-600 dark:text-rose-400" />
          <span>{loadError}</span>
          <button type="button" className="underline" onClick={() => setMetricsRetry((current) => current + 1)}>Retry metrics</button>
        </div>
      )}

      {/* Global KPI Summary Bar (Section 17.2) */}
      {summary && (
        <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-7 gap-3">
          <div className="p-4 rounded-2xl bg-white border border-slate-200 shadow-2xs dark:bg-zinc-900 dark:border-zinc-800 transition-all hover:shadow-md hover:-translate-y-0.5">
            <div className="flex items-center justify-between mb-1">
              <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400">Total Headcount</span>
              <Users className="h-4 w-4 text-blue-600 dark:text-blue-400" />
            </div>
            <div className="text-2xl font-black text-[#F3F4F6]">{employeeMetric(summary.total_employees)}</div>
            <span className="text-[11px] text-[#9CA3AF]">Live roster</span>
          </div>

          <div className="p-4 rounded-2xl bg-white border border-slate-200 shadow-2xs dark:bg-zinc-900 dark:border-zinc-800 transition-all hover:shadow-md hover:-translate-y-0.5">
            <div className="flex items-center justify-between mb-1">
              <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400">Active Roles</span>
              <Briefcase className="h-4 w-4 text-blue-600 dark:text-blue-400" />
            </div>
            <div className="text-2xl font-black text-blue-600 dark:text-blue-400">{summary.total_roles}</div>
            <span className="text-[11px] text-[#9CA3AF]">{summary.roles_with_complete_profiles} with profiles</span>
          </div>

          <div className="p-4 rounded-2xl bg-white border border-slate-200 shadow-2xs dark:bg-zinc-900 dark:border-zinc-800 transition-all hover:shadow-md hover:-translate-y-0.5">
            <div className="flex items-center justify-between mb-1">
              <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400">Active Skills</span>
              <Layers className="h-4 w-4 text-indigo-600 dark:text-indigo-400" />
            </div>
            <div className="text-2xl font-black text-indigo-600 dark:text-indigo-400">{summary.total_mapped_skills}</div>
            <span className="text-[11px] text-[#9CA3AF]">Active mappings</span>
          </div>

          <div className="p-4 rounded-2xl bg-white border border-slate-200 shadow-2xs dark:bg-zinc-900 dark:border-zinc-800 transition-all hover:shadow-md hover:-translate-y-0.5">
            <div className="flex items-center justify-between mb-1">
              <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400">Assessed Staff</span>
              <CheckCircle2 className="h-4 w-4 text-emerald-600 dark:text-emerald-400" />
            </div>
            <div className="text-2xl font-black text-emerald-600 dark:text-emerald-400">
              {employeeMetric(summary.employees_assessed)}
            </div>
            <span className="text-[11px] text-emerald-600 dark:text-emerald-400 font-bold">
              {employeeMetric(`${summary.assessment_coverage_pct}% coverage`)}
            </span>
          </div>

          <div className="p-4 rounded-2xl bg-white border border-slate-200 shadow-2xs dark:bg-zinc-900 dark:border-zinc-800 transition-all hover:shadow-md hover:-translate-y-0.5">
            <div className="flex items-center justify-between mb-1">
              <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400">Emerging Skills</span>
              <Flame className="h-4 w-4 text-purple-600 dark:text-purple-400" />
            </div>
            <div className="text-2xl font-black text-purple-600 dark:text-purple-400">{summary.emerging_skills_count}</div>
            <span className="text-[11px] text-purple-600/80 dark:text-purple-400/80 font-medium">Next-gen capability</span>
          </div>

          <div className="p-4 rounded-2xl bg-white border border-slate-200 shadow-2xs dark:bg-zinc-900 dark:border-zinc-800 transition-all hover:shadow-md hover:-translate-y-0.5">
            <div className="flex items-center justify-between mb-1">
              <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400">Mobility Ready</span>
              <Compass className="h-4 w-4 text-teal-600 dark:text-teal-400" />
            </div>
            <div className="text-2xl font-black text-teal-600 dark:text-teal-400">{employeeMetric(summary.potential_mobility_count)}</div>
            <span className="text-[11px] text-teal-600 dark:text-teal-400 font-bold">&ge; 70% readiness</span>
          </div>

          <div className="p-4 rounded-2xl bg-white border border-slate-200 shadow-2xs dark:bg-zinc-900 dark:border-zinc-800 transition-all hover:shadow-md hover:-translate-y-0.5">
            <div className="flex items-center justify-between mb-1">
              <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400">Zero Pipeline</span>
              <AlertTriangle className="h-4 w-4 text-rose-600 dark:text-rose-400" />
            </div>
            <div className="text-2xl font-black text-rose-600 dark:text-rose-400">{employeeMetric(summary.roles_without_pipeline_count)}</div>
            <span className="text-[11px] text-rose-500 dark:text-rose-400 font-medium">External hire risk</span>
          </div>
        </div>
      )}

      {/* Tab Controls */}
      <div className="flex space-x-1 border border-white/10 bg-slate-100/80 dark:bg-zinc-800/60 p-1 rounded-2xl max-w-xl">
        <button
          onClick={() => setActiveTab("overview")}
          className={`flex-1 py-2 px-3 rounded-xl text-xs font-bold transition-all cursor-pointer flex items-center justify-center gap-2 ${
            activeTab === "overview"
              ? "bg-white text-slate-900 shadow-xs dark:bg-zinc-900 dark:text-white"
              : "text-slate-600 hover:text-slate-900 hover:bg-white/60 dark:text-zinc-400 dark:hover:text-zinc-200 dark:hover:bg-zinc-700/50"
          }`}
        >
          <BarChart3 className="w-3.5 h-3.5" />
          Executive Overview
        </button>
        <button
          onClick={() => setActiveTab("heatmap")}
          className={`flex-1 py-2 px-3 rounded-xl text-xs font-bold transition-all cursor-pointer flex items-center justify-center gap-2 ${
            activeTab === "heatmap"
              ? "bg-white text-slate-900 shadow-xs dark:bg-zinc-900 dark:text-white"
              : "text-slate-600 hover:text-slate-900 hover:bg-white/60 dark:text-zinc-400 dark:hover:text-zinc-200 dark:hover:bg-zinc-700/50"
          }`}
        >
          <Flame className="w-3.5 h-3.5" />
          Skill Coverage Heatmap
        </button>
        <button
          onClick={() => setActiveTab("pipeline")}
          className={`flex-1 py-2 px-3 rounded-xl text-xs font-bold transition-all cursor-pointer flex items-center justify-center gap-2 ${
            activeTab === "pipeline"
              ? "bg-white text-slate-900 shadow-xs dark:bg-zinc-900 dark:text-white"
              : "text-slate-600 hover:text-slate-900 hover:bg-white/60 dark:text-zinc-400 dark:hover:text-zinc-200 dark:hover:bg-zinc-700/50"
          }`}
        >
          <Compass className="w-3.5 h-3.5" />
          Mobility Pipeline (21.8)
        </button>
      </div>

      {/* Privacy Note Banner (Section 17.5 & 27) */}
      <div className="px-4 py-3 rounded-2xl bg-emerald-50/70 dark:bg-emerald-950/40 border border-emerald-200 dark:border-emerald-800/60 flex items-center justify-between text-xs text-emerald-800 dark:text-emerald-300">
        <div className="flex items-center gap-2">
          <ShieldCheck className="w-4 h-4 text-emerald-600 dark:text-emerald-400 shrink-0" />
          <span>
            <strong>Privacy Protection Active:</strong> Aggregated views strictly suppress groups smaller than {summary?.privacy_threshold ?? 5} people (Section 17.5 &amp; Section 27).
          </span>
        </div>
        <span className="text-[#9CA3AF] font-mono text-[11px]">Cycle: {summary?.reporting_period}</span>
      </div>

      {/* TAB 1: EXECUTIVE OVERVIEW */}
      {activeTab === "overview" && summary && (
        <div className="space-y-8">
          {/* Top row: Gap distribution & Critical Deficits */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Gap distribution */}
            <div className="p-6 rounded-2xl bg-white border border-slate-200 shadow-2xs dark:bg-zinc-900 dark:border-zinc-800 flex flex-col justify-between">
              <div>
                <h3 className="text-base font-bold text-[#F3F4F6] mb-1 flex items-center gap-2">
                  <Users className="w-4 h-4 text-blue-600 dark:text-blue-400" />
                  Workforce Skill Gap Distribution
                </h3>
                <p className="text-xs text-[#9CA3AF] mb-6">
                  Employees categorized by required level gap points against their current role.
                </p>

                <div className="space-y-4">
                  {Object.entries(summary.gap_distribution).map(([band, count]) => {
                    const total = summary.total_employees || 1;
                    const pct = Math.round((count / total) * 100);
                    const color =
                      band === "No Gap"
                        ? "bg-emerald-500"
                        : band.includes("Low")
                        ? "bg-blue-500"
                        : band.includes("Moderate")
                        ? "bg-amber-500"
                        : "bg-rose-500";

                    return (
                      <div key={band}>
                        <div className="flex items-center justify-between text-xs font-semibold mb-1.5">
                          <span className="text-slate-700 dark:text-zinc-300">{band}</span>
                          <span className="text-[#9CA3AF]">
                            {count} employees ({pct}%)
                          </span>
                        </div>
                        <div className="w-full bg-[#191D26] h-2.5 rounded-full overflow-hidden">
                          <div className={`${color} h-full rounded-full transition-all duration-500`} style={{ width: `${pct}%` }} />
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>

              <div className="pt-4 border-t border-slate-100 dark:border-zinc-800 mt-6 text-xs text-[#9CA3AF] flex items-center justify-between">
                <span>Assessed Base: {employeeMetric(`${summary.employees_assessed} / ${summary.total_employees}`)}</span>
                <span className="font-bold text-emerald-600 dark:text-emerald-400">{employeeMetric(`${summary.assessment_coverage_pct}% Complete`)}</span>
              </div>
            </div>

            {/* Top 10 Critical Skill Deficits */}
            <div className="lg:col-span-2 p-6 rounded-2xl bg-white border border-slate-200 shadow-2xs dark:bg-zinc-900 dark:border-zinc-800">
              <h3 className="text-base font-bold text-[#F3F4F6] mb-1 flex items-center gap-2">
                <AlertTriangle className="w-4 h-4 text-amber-500" />
                Top Skill Deficits Requiring Training Intervention
              </h3>
              <p className="text-xs text-[#9CA3AF] mb-4">
                Skills with highest cumulative gap points across active employee roles.
              </p>

              {summary.critical_shortages.length === 0 ? (
                <div className="py-12 text-center text-slate-400 text-xs">
                  No critical skill shortages detected across active workforce.
                </div>
              ) : (
                <div className="overflow-x-auto rounded-xl border border-slate-100 dark:border-zinc-800">
                  <table className="w-full text-left text-xs border-collapse">
                    <thead>
                      <tr className="bg-slate-50/75 dark:bg-zinc-800/50 text-[11px] font-bold uppercase tracking-wider text-[#9CA3AF] border-b border-white/10">
                        <th className="p-3">Skill Name</th>
                        <th className="p-3">Trend</th>
                        <th className="p-3 text-center">Roles</th>
                        <th className="p-3 text-center">Gapped Staff</th>
                        <th className="p-3 text-right">Required vs Avg</th>
                        <th className="p-3 text-right">Deficit</th>
                        <th className="p-3 text-right">Action</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100 dark:divide-zinc-800/60 text-slate-700 dark:text-zinc-300">
                      {summary.critical_shortages.map((item) => (
                        <tr key={item.skill_id} className="hover:bg-slate-50/70 dark:hover:bg-zinc-800/40 transition-colors">
                          <td className="p-3 font-semibold text-[#F3F4F6]">
                            {item.skill_name}
                            <span className="block text-[10px] text-slate-400 font-normal">{item.category}</span>
                          </td>
                          <td className="p-3">
                            <span
                              className={`px-2 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wider ${
                                item.trend === "Emerging"
                                  ? "bg-purple-50 text-purple-700 border border-purple-200 dark:bg-purple-950 dark:text-purple-300 dark:border-purple-800"
                                  : "bg-slate-100 text-slate-700 border border-slate-200 dark:bg-zinc-800 dark:text-zinc-300 dark:border-zinc-700"
                              }`}
                            >
                              {item.trend}
                            </span>
                          </td>
                          <td className="p-3 text-center font-bold text-slate-700 dark:text-zinc-300">
                            {item.roles_requiring_count}
                          </td>
                          <td className="p-3 text-center font-bold text-amber-600 dark:text-amber-400">
                            {item.employees_with_gap_count}
                          </td>
                          <td className="p-3 text-right font-mono text-[#9CA3AF]">
                            L{item.avg_required_level} &rarr; L{item.avg_current_level}
                          </td>
                          <td className="p-3 text-right font-bold text-rose-600 dark:text-rose-400 font-mono">
                            -{item.total_gap_points_deficit} pts
                          </td>
                          <td className="p-3 text-right">
                            <Link
                              href={`/planning?shortage=${encodeURIComponent(item.skill_name)}&skill_id=${encodeURIComponent(item.skill_id)}`}
                              className="inline-flex items-center gap-1 rounded-md border border-indigo-200 bg-indigo-50 px-2 py-1 text-[11px] font-semibold text-indigo-700 hover:bg-indigo-100 transition shadow-xs dark:bg-indigo-950/80 dark:border-indigo-800 dark:text-indigo-300"
                              title={`Model workforce capacity planning to resolve ${item.skill_name} shortage`}
                            >
                              Plan Expansion →
                            </Link>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          </div>

          {/* Department Breakdown with Privacy Suppression */}
          <div className="p-6 rounded-2xl bg-white border border-slate-200 shadow-2xs dark:bg-zinc-900 dark:border-zinc-800">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h3 className="text-base font-bold text-[#F3F4F6] flex items-center gap-2">
                  <Briefcase className="w-4 h-4 text-blue-600 dark:text-blue-400" />
                  Departmental Health &amp; Assessment Coverage
                </h3>
                <p className="text-xs text-[#9CA3AF]">
                  Groups smaller than 5 are masked to prevent individual re-identification (Section 27).
                </p>
              </div>
            </div>

            <div className="overflow-x-auto rounded-xl border border-slate-100 dark:border-zinc-800">
              <table className="w-full text-left text-xs border-collapse">
                <thead>
                  <tr className="bg-slate-50/75 dark:bg-zinc-800/50 text-[11px] font-bold uppercase tracking-wider text-[#9CA3AF] border-b border-white/10">
                    <th className="p-3">Department</th>
                    <th className="p-3 text-center">Headcount</th>
                    <th className="p-3 text-center">Assessed</th>
                    <th className="p-3 text-center">Coverage Rate</th>
                    <th className="p-3 text-center">Avg Gap Points</th>
                    <th className="p-3 text-right">Privacy Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-zinc-800/60 text-slate-700 dark:text-zinc-300">
                  {summary.department_breakdown.map((dept) => (
                    <tr key={dept.department_id} className="hover:bg-slate-50/70 dark:hover:bg-zinc-800/40 transition-colors">
                      <td className="p-3 font-bold text-[#F3F4F6]">
                        {dept.department_name}
                        <span className="block text-[10px] text-slate-400 font-normal font-mono">{dept.department_id}</span>
                      </td>

                      {dept.is_suppressed ? (
                        <td colSpan={4} className="p-3 text-center text-slate-500 italic bg-slate-50/60 dark:bg-zinc-800/40">
                          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-[#191D26] text-[#9CA3AF] text-[11px] font-semibold border border-white/10">
                            <EyeOff className="w-3.5 h-3.5 text-amber-500" />
                            Metrics Suppressed (&lt; 5 members)
                          </span>
                        </td>
                      ) : (
                        <>
                          <td className="p-3 text-center font-bold text-[#F3F4F6]">
                            {dept.total_employees}
                          </td>
                          <td className="p-3 text-center font-bold text-emerald-600 dark:text-emerald-400">
                            {dept.assessed_employees}
                          </td>
                          <td className="p-3 text-center font-mono">
                            <div className="inline-flex items-center gap-2">
                              <span className="font-bold text-slate-700 dark:text-zinc-300">{dept.assessment_rate_pct}%</span>
                              <div className="w-16 bg-[#191D26] h-2 rounded-full overflow-hidden">
                                <div
                                  className="bg-emerald-500 h-full rounded-full transition-all duration-500"
                                  style={{ width: `${dept.assessment_rate_pct}%` }}
                                />
                              </div>
                            </div>
                          </td>
                          <td className="p-3 text-center font-mono font-bold text-amber-600 dark:text-amber-400">
                            {dept.avg_gap_points} pts
                          </td>
                        </>
                      )}

                      <td className="p-3 text-right">
                        {dept.is_suppressed ? (
                          <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-amber-50 text-amber-700 border border-amber-200 dark:bg-amber-950 dark:text-amber-300 dark:border-amber-800">
                            Protected
                          </span>
                        ) : (
                          <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-emerald-50 text-emerald-700 border border-emerald-200 dark:bg-emerald-950 dark:text-emerald-300 dark:border-emerald-800">
                            Public Aggregation
                          </span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* TAB 2: SKILL COVERAGE HEATMAP (Section 17.3) */}
      {activeTab === "heatmap" && (
        <div className="p-6 rounded-2xl bg-white border border-slate-200 shadow-2xs dark:bg-zinc-900 dark:border-zinc-800 space-y-6">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
            <div>
              <h3 className="text-base font-bold text-[#F3F4F6] flex items-center gap-2">
                <Flame className="w-4 h-4 text-blue-600 dark:text-blue-400" />
                Enterprise Skill Coverage Matrix
              </h3>
              <p className="text-xs text-[#9CA3AF]">
                Evaluates verified proficiency levels against role requirements for all active framework skills.
              </p>
            </div>

            <div className="flex flex-wrap items-center gap-2 text-xs">
              <span className="px-2.5 py-1 rounded-full bg-rose-50 text-rose-700 border border-rose-200 dark:bg-rose-950 dark:text-rose-300 dark:border-rose-800 font-bold text-[10px] uppercase">Critical (&lt; 40%)</span>
              <span className="px-2.5 py-1 rounded-full bg-amber-50 text-amber-700 border border-amber-200 dark:bg-amber-950 dark:text-amber-300 dark:border-amber-800 font-bold text-[10px] uppercase">High (40-59%)</span>
              <span className="px-2.5 py-1 rounded-full bg-blue-50 text-blue-700 border border-blue-200 dark:bg-blue-950 dark:text-blue-300 dark:border-blue-800 font-bold text-[10px] uppercase">Moderate (60-79%)</span>
              <span className="px-2.5 py-1 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 dark:bg-emerald-950 dark:text-emerald-300 dark:border-emerald-800 font-bold text-[10px] uppercase">Low (&ge; 80%)</span>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {heatmap.map((item) => (
              <div
                key={item.skill_id}
                className="p-5 rounded-2xl bg-white border border-slate-200 hover:border-slate-300 dark:bg-zinc-800/40 dark:border-zinc-800 dark:hover:border-zinc-700 transition-all hover:shadow-md hover:-translate-y-0.5 space-y-3 shadow-2xs"
              >
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <h4 className="text-sm font-bold text-[#F3F4F6]">{item.skill_name}</h4>
                    <span className="text-[11px] text-slate-400">{item.category}</span>
                  </div>
                  <span
                    className={`px-2.5 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wider ${
                      item.shortage_risk === "Critical"
                        ? "bg-rose-50 text-rose-700 border border-rose-200 dark:bg-rose-950 dark:text-rose-300 dark:border-rose-800"
                        : item.shortage_risk === "High"
                        ? "bg-amber-50 text-amber-700 border border-amber-200 dark:bg-amber-950 dark:text-amber-300 dark:border-amber-800"
                        : item.shortage_risk === "Moderate"
                        ? "bg-blue-50 text-blue-700 border border-blue-200 dark:bg-blue-950 dark:text-blue-300 dark:border-blue-800"
                        : "bg-emerald-50 text-emerald-700 border border-emerald-200 dark:bg-emerald-950 dark:text-emerald-300 dark:border-emerald-800"
                    }`}
                  >
                    {item.shortage_risk} Risk
                  </span>
                </div>

                <div>
                  <div className="flex items-center justify-between text-xs font-semibold mb-1.5">
                    <span className="text-[#9CA3AF]">Coverage</span>
                    <span className="text-[#F3F4F6] font-bold">{item.coverage_pct}%</span>
                  </div>
                  <div className="w-full bg-slate-100 dark:bg-zinc-700 h-2 rounded-full overflow-hidden">
                    <div
                      className={`h-full rounded-full transition-all duration-500 ${
                        item.shortage_risk === "Critical"
                          ? "bg-rose-500"
                          : item.shortage_risk === "High"
                          ? "bg-amber-500"
                          : item.shortage_risk === "Moderate"
                          ? "bg-blue-500"
                          : "bg-emerald-500"
                      }`}
                      style={{ width: `${item.coverage_pct}%` }}
                    />
                  </div>
                </div>

                <div className="grid grid-cols-3 gap-2 pt-3 border-t border-slate-100 dark:border-zinc-800 text-[11px] text-[#9CA3AF] text-center">
                  <div>
                    <span className="block text-slate-400 text-[10px] uppercase font-semibold">Requiring</span>
                    <span className="font-bold text-[#F3F4F6]">{item.roles_requiring} roles</span>
                  </div>
                  <div>
                    <span className="block text-slate-400 text-[10px] uppercase font-semibold">Proficient</span>
                    <span className="font-bold text-emerald-600 dark:text-emerald-400">{item.employees_proficient} staff</span>
                  </div>
                  <div>
                    <span className="block text-slate-400 text-[10px] uppercase font-semibold">Evaluated</span>
                    <span className="font-bold text-[#F3F4F6]">{item.employees_evaluated} staff</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* TAB 3: MOBILITY PIPELINE (Section 21.8) */}
      {activeTab === "pipeline" && (
        <div className="p-6 rounded-2xl bg-white border border-slate-200 shadow-2xs dark:bg-zinc-900 dark:border-zinc-800 space-y-6">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-base font-bold text-[#F3F4F6] flex items-center gap-2">
                <Compass className="w-4 h-4 text-blue-600 dark:text-blue-400" />
                Internal Talent Mobility &amp; Succession Pipeline (Section 21.8)
              </h3>
              <p className="text-xs text-[#9CA3AF]">
                Talent readiness bands for all published roles. Highlights vulnerable roles with zero internal succession.
              </p>
            </div>
          </div>

          <div className="overflow-x-auto rounded-xl border border-slate-100 dark:border-zinc-800">
            <table className="w-full text-left text-xs border-collapse">
              <thead>
                <tr className="bg-slate-50/75 dark:bg-zinc-800/50 text-[11px] font-bold uppercase tracking-wider text-[#9CA3AF] border-b border-white/10">
                  <th className="p-3">Target Role</th>
                  <th className="p-3">Department</th>
                  <th className="p-3 text-center">Ready Now (&ge;90%)</th>
                  <th className="p-3 text-center">6-12 Months (&ge;70%)</th>
                  <th className="p-3 text-center">12-24 Months (&ge;50%)</th>
                  <th className="p-3 text-center">Long-Term</th>
                  <th className="p-3 text-right">Pipeline Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-zinc-800/60 text-slate-700 dark:text-zinc-300">
                {pipeline.map((p) => (
                  <tr key={p.role_id} className="hover:bg-slate-50/70 dark:hover:bg-zinc-800/40 transition-colors">
                    <td className="p-3 font-bold text-[#F3F4F6]">
                      {p.role_title}
                      <span className="block text-[10px] text-slate-400 font-normal font-mono">{p.role_id}</span>
                    </td>
                    <td className="p-3 text-[#9CA3AF]">{p.department_name}</td>
                    <td className="p-3 text-center font-bold text-emerald-600 dark:text-emerald-400">
                      {p.ready_now_count > 0 ? (
                        <span className="px-2.5 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 dark:bg-emerald-950 dark:text-emerald-300 dark:border-emerald-800 text-[11px]">
                          {p.ready_now_count}
                        </span>
                      ) : (
                        <span className="text-slate-300 dark:text-zinc-600">0</span>
                      )}
                    </td>
                    <td className="p-3 text-center font-bold text-blue-600 dark:text-blue-400">
                      {p.ready_6_12m_count > 0 ? (
                        <span className="px-2.5 py-0.5 rounded-full bg-blue-50 text-blue-700 border border-blue-200 dark:bg-blue-950 dark:text-blue-300 dark:border-blue-800 text-[11px]">
                          {p.ready_6_12m_count}
                        </span>
                      ) : (
                        <span className="text-slate-300 dark:text-zinc-600">0</span>
                      )}
                    </td>
                    <td className="p-3 text-center font-bold text-purple-600 dark:text-purple-400">
                      {p.ready_12_24m_count}
                    </td>
                    <td className="p-3 text-center text-slate-500 dark:text-zinc-500">
                      {p.long_term_count}
                    </td>
                    <td className="p-3 text-right">
                      <span
                        className={`px-2.5 py-1 rounded-full text-[10px] font-bold uppercase tracking-wider ${
                          p.pipeline_health === "Healthy"
                            ? "bg-emerald-50 text-emerald-700 border border-emerald-200 dark:bg-emerald-950 dark:text-emerald-300 dark:border-emerald-800"
                            : p.pipeline_health === "Developing"
                            ? "bg-blue-50 text-blue-700 border border-blue-200 dark:bg-blue-950 dark:text-blue-300 dark:border-blue-800"
                            : p.pipeline_health === "Vulnerable"
                            ? "bg-amber-50 text-amber-700 border border-amber-200 dark:bg-amber-950 dark:text-amber-300 dark:border-amber-800"
                            : "bg-rose-50 text-rose-700 border border-rose-200 dark:bg-rose-950 dark:text-rose-300 dark:border-rose-800"
                        }`}
                      >
                        {p.pipeline_health}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
