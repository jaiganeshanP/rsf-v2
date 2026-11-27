"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import {
  Layers,
  TrendingUp,
  TrendingDown,
  Calendar,
  Flame,
  Database,
  Sparkles,
  Briefcase,
  ShieldCheck,
  RefreshCw,
  Search,
  ExternalLink,
} from "lucide-react";

type EvidenceRole = { name: string; start: string; end: string };
type Evidence = {
  skill_metrics: Record<string, {
    skill_trend: string; trend_ratio: number | null; mentions: number;
    period_one_share: number | null; period_two_share: number | null;
  }>;
  evidence: {
    unique_postings: number; period_one_postings: number; period_two_postings: number;
    sources: string[]; limitations: string[];
  };
};

function Trends({ role, userId }: { role: EvidenceRole; userId: number }) {
  const [search, setSearch] = useState<URLSearchParams | null>(
    () => new URLSearchParams({ role: role.name, start: role.start, end: role.end })
  );
  const [start, setStart] = useState(role.start);
  const [end, setEnd] = useState(role.end);
  const [filterTrend, setFilterTrend] = useState<"all" | "Emerging" | "Current" | "Declining">("all");
  const [searchQuery, setSearchQuery] = useState("");

  const trends = useQuery({
    queryKey: ["evolution-trends", userId, search?.toString()],
    queryFn: () => apiFetch<Evidence>(`/api/v1/evolution/trends?${search}`),
    enabled: search !== null,
    staleTime: 60_000,
  });

  const result = trends.data;
  const allRows = Object.entries(result?.skill_metrics ?? {}).sort((a, b) => b[1].mentions - a[1].mentions);
  const filteredRows = allRows.filter(([name, row]) => {
    const matchesFilter = filterTrend === "all" || row.skill_trend === filterTrend;
    const matchesSearch = !searchQuery || name.toLowerCase().includes(searchQuery.toLowerCase());
    return matchesFilter && matchesSearch;
  });

  const percent = (value: number | null) => (value === null ? "—" : `${value}%`);

  const emergingCount = allRows.filter(([, r]) => r.skill_trend === "Emerging").length;
  const currentCount = allRows.filter(([, r]) => r.skill_trend === "Current").length;
  const decliningCount = allRows.filter(([, r]) => r.skill_trend === "Declining").length;

  return (
    <div className="space-y-6">
      {/* Parameters & Date Picker Card */}
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-zinc-800 dark:bg-zinc-900">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <h2 className="text-base font-bold text-slate-900 dark:text-zinc-100 flex items-center gap-2">
              <Calendar className="h-4 w-4 text-indigo-600 dark:text-indigo-400" />
              <span>Evidence Date Window</span>
            </h2>
            <p className="mt-0.5 text-xs text-slate-500 dark:text-zinc-400">
              Filter job market postings by historical observation window to compute period-over-period trend velocity.
            </p>
          </div>

          <form
            className="flex flex-wrap items-center gap-3 text-xs"
            onSubmit={(event) => {
              event.preventDefault();
              setSearch(new URLSearchParams({ role: role.name, start, end }));
            }}
          >
            <div className="flex items-center gap-1.5 rounded-xl border border-slate-200 bg-slate-50 px-3 py-1.5 dark:border-zinc-700 dark:bg-zinc-800">
              <span className="font-semibold text-slate-500 dark:text-zinc-400">From</span>
              <input
                className="bg-transparent font-medium text-slate-800 outline-none dark:text-zinc-200"
                type="date"
                value={start}
                onChange={(event) => setStart(event.target.value)}
                required
              />
            </div>
            <div className="flex items-center gap-1.5 rounded-xl border border-slate-200 bg-slate-50 px-3 py-1.5 dark:border-zinc-700 dark:bg-zinc-800">
              <span className="font-semibold text-slate-500 dark:text-zinc-400">To</span>
              <input
                className="bg-transparent font-medium text-slate-800 outline-none dark:text-zinc-200"
                type="date"
                value={end}
                onChange={(event) => setEnd(event.target.value)}
                required
              />
            </div>
            <button
              type="submit"
              disabled={start > end || trends.isFetching}
              className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-4 py-2 font-semibold text-white shadow-sm transition hover:bg-indigo-500 disabled:opacity-50 cursor-pointer"
            >
              {trends.isFetching ? (
                <>
                  <RefreshCw className="h-3.5 w-3.5 animate-spin" />
                  Analyzing…
                </>
              ) : (
                <>
                  <Sparkles className="h-3.5 w-3.5" />
                  Analyze Trends
                </>
              )}
            </button>
          </form>
        </div>
        {start > end && (
          <p className="mt-2 text-xs font-semibold text-rose-600">
            End date must be on or after start date.
          </p>
        )}
      </div>

      {trends.error && (
        <div className="rounded-xl border border-rose-200 bg-rose-50 p-4 text-xs font-medium text-rose-800 dark:border-rose-900/50 dark:bg-rose-950/40 dark:text-rose-300">
          {trends.error.message}
        </div>
      )}

      {result && (
        <>
          {/* Top KPI Metric Cards */}
          <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-zinc-800 dark:bg-zinc-900">
              <div className="flex items-center justify-between text-slate-500 dark:text-zinc-400">
                <span className="text-xs font-semibold uppercase tracking-wider">Unique Postings</span>
                <Database className="h-4 w-4 text-indigo-600 dark:text-indigo-400" />
              </div>
              <div className="mt-3 flex items-baseline gap-2">
                <span className="text-2xl font-black text-slate-900 dark:text-zinc-100">
                  {result.evidence.unique_postings.toLocaleString()}
                </span>
                <span className="text-xs text-slate-500">records</span>
              </div>
              <p className="mt-1 text-[11px] text-slate-500 dark:text-zinc-400">
                P1: {result.evidence.period_one_postings} · P2: {result.evidence.period_two_postings} (unique postings)
              </p>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-zinc-800 dark:bg-zinc-900">
              <div className="flex items-center justify-between text-slate-500 dark:text-zinc-400">
                <span className="text-xs font-semibold uppercase tracking-wider">Emerging Skills</span>
                <Flame className="h-4 w-4 text-emerald-600 dark:text-emerald-400" />
              </div>
              <div className="mt-3 flex items-baseline gap-2">
                <span className="text-2xl font-black text-emerald-600 dark:text-emerald-400">
                  {emergingCount}
                </span>
                <span className="text-xs text-slate-500">accelerating</span>
              </div>
              <p className="mt-1 text-[11px] text-emerald-700/80 dark:text-emerald-300/80">
                High period-over-period growth
              </p>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-zinc-800 dark:bg-zinc-900">
              <div className="flex items-center justify-between text-slate-500 dark:text-zinc-400">
                <span className="text-xs font-semibold uppercase tracking-wider">Stable Skills</span>
                <TrendingUp className="h-4 w-4 text-blue-600 dark:text-blue-400" />
              </div>
              <div className="mt-3 flex items-baseline gap-2">
                <span className="text-2xl font-black text-blue-600 dark:text-blue-400">
                  {currentCount}
                </span>
                <span className="text-xs text-slate-500">mainstream</span>
              </div>
              <p className="mt-1 text-[11px] text-slate-500 dark:text-zinc-400">
                Consistent market presence
              </p>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-zinc-800 dark:bg-zinc-900">
              <div className="flex items-center justify-between text-slate-500 dark:text-zinc-400">
                <span className="text-xs font-semibold uppercase tracking-wider">Declining Skills</span>
                <TrendingDown className="h-4 w-4 text-amber-500" />
              </div>
              <div className="mt-3 flex items-baseline gap-2">
                <span className="text-2xl font-black text-amber-600 dark:text-amber-400">
                  {decliningCount}
                </span>
                <span className="text-xs text-slate-500">fading</span>
              </div>
              <p className="mt-1 text-[11px] text-slate-500 dark:text-zinc-400">
                Decreasing demand ratio
              </p>
            </div>
          </div>

          {/* Source Attribution & Evidence Banner */}
          <div className="rounded-2xl border border-indigo-100 bg-gradient-to-r from-indigo-50/70 to-slate-50 p-5 dark:border-indigo-950/60 dark:from-indigo-950/20 dark:to-zinc-900">
            <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
              <div className="flex items-center gap-3">
                <ShieldCheck className="h-5 w-5 text-indigo-600 dark:text-indigo-400 shrink-0" />
                <div>
                  <h3 aria-label="Skill evidence" className="text-xs font-bold text-slate-900 dark:text-zinc-100 uppercase tracking-wider">
                    Skill evidence · Authoritative Market Source Lineage
                  </h3>
                  <p className="text-xs text-slate-600 dark:text-zinc-400">
                    Observation window: <strong>{search?.get("start")}</strong> to <strong>{search?.get("end")}</strong>
                  </p>
                </div>
              </div>
              {result.evidence.sources.length > 0 && (
                <div className="flex flex-wrap items-center gap-1.5 text-xs">
                  <span className="text-[11px] font-medium text-slate-500">Ingested Sources:</span>
                  {result.evidence.sources.map((src) => (
                    <span
                      key={src}
                      className="rounded-full border border-slate-200 bg-white px-2.5 py-0.5 text-[11px] font-semibold text-slate-700 shadow-2xs dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-300"
                    >
                      {src}
                    </span>
                  ))}
                </div>
              )}
            </div>

            {result.evidence.limitations.length > 0 && (
              <div className="mt-3 pt-3 border-t border-indigo-200/50 dark:border-zinc-800 text-[11px] text-slate-600 dark:text-zinc-400 space-y-1">
                {result.evidence.limitations.map((lim, idx) => (
                  <p key={idx} className="flex items-center gap-1.5">
                    <span className="h-1.5 w-1.5 rounded-full bg-indigo-500 shrink-0" />
                    <span>{lim}</span>
                  </p>
                ))}
              </div>
            )}
          </div>

          {/* Interactive Skill Trend Matrix */}
          <div className="rounded-2xl border border-slate-200 bg-white shadow-sm overflow-hidden dark:border-zinc-800 dark:bg-zinc-900">
            {/* Filter & Search Header */}
            <div className="border-b border-slate-200 bg-slate-50/50 p-4 dark:border-zinc-800 dark:bg-zinc-900/60 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
              <div className="flex flex-wrap items-center gap-2">
                {(
                  [
                    { key: "all", label: `All Skills (${allRows.length})` },
                    { key: "Emerging", label: `Emerging (${emergingCount})` },
                    { key: "Current", label: `Current (${currentCount})` },
                    { key: "Declining", label: `Declining (${decliningCount})` },
                  ] as const
                ).map((tab) => (
                  <button
                    key={tab.key}
                    type="button"
                    onClick={() => setFilterTrend(tab.key)}
                    className={`rounded-xl px-3 py-1.5 text-xs font-semibold transition cursor-pointer ${
                      filterTrend === tab.key
                        ? "bg-indigo-600 text-white shadow-xs"
                        : "text-slate-600 hover:bg-slate-200/60 dark:text-zinc-400 dark:hover:bg-zinc-800"
                    }`}
                  >
                    {tab.label}
                  </button>
                ))}
              </div>

              <div className="relative">
                <Search className="absolute left-3 top-2.5 h-3.5 w-3.5 text-slate-400" />
                <input
                  type="text"
                  placeholder="Filter skills…"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="rounded-xl border border-slate-200 bg-white py-1.5 pl-8 pr-3 text-xs text-slate-800 outline-none focus:border-indigo-500 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200"
                />
              </div>
            </div>

            {/* Table */}
            {filteredRows.length === 0 ? (
              <div className="py-12 text-center text-xs text-slate-500 dark:text-zinc-400">
                No skills matching the active filter or search query.
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead className="border-b border-slate-200 bg-slate-50 font-semibold text-slate-600 dark:border-zinc-800 dark:bg-zinc-800/50 dark:text-zinc-300">
                    <tr>
                      <th className="py-3.5 px-4">Skill Name</th>
                      <th className="py-3.5 px-4">Market Mentions</th>
                      <th className="py-3.5 px-4">Trend Classification</th>
                      <th className="py-3.5 px-4">Period 1 Share</th>
                      <th className="py-3.5 px-4">Period 2 Share</th>
                      <th className="py-3.5 px-4">Overall Ratio</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 dark:divide-zinc-800">
                    {filteredRows.map(([name, row]) => {
                      const isEmerging = row.skill_trend === "Emerging";
                      const isDeclining = row.skill_trend === "Declining";
                      return (
                        <tr
                          key={name}
                          className="hover:bg-slate-50/80 transition-colors dark:hover:bg-zinc-800/50"
                        >
                          <td className="py-3 px-4 font-semibold text-slate-900 dark:text-zinc-100">
                            {name}
                          </td>
                          <td className="py-3 px-4 text-slate-600 dark:text-zinc-400 font-mono">
                            {row.mentions.toLocaleString()}
                          </td>
                          <td className="py-3 px-4">
                            <span
                              className={`inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-[11px] font-bold ${
                                isEmerging
                                  ? "bg-emerald-50 text-emerald-700 border border-emerald-200 dark:bg-emerald-950/60 dark:text-emerald-300 dark:border-emerald-800"
                                  : isDeclining
                                  ? "bg-amber-50 text-amber-700 border border-amber-200 dark:bg-amber-950/60 dark:text-amber-300 dark:border-amber-800"
                                  : "bg-blue-50 text-blue-700 border border-blue-200 dark:bg-blue-950/60 dark:text-blue-300 dark:border-blue-800"
                              }`}
                            >
                              {isEmerging ? (
                                <Flame className="h-3 w-3" />
                              ) : isDeclining ? (
                                <TrendingDown className="h-3 w-3" />
                              ) : (
                                <TrendingUp className="h-3 w-3" />
                              )}
                              {row.skill_trend}
                            </span>
                          </td>
                          <td className="py-3 px-4 font-mono text-slate-600 dark:text-zinc-400">
                            {percent(row.period_one_share)}
                          </td>
                          <td className="py-3 px-4 font-mono font-medium text-slate-900 dark:text-zinc-100">
                            {percent(row.period_two_share)}
                          </td>
                          <td className="py-3 px-4 font-mono font-bold text-indigo-700 dark:text-indigo-400">
                            {percent(row.trend_ratio)}
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
}

export default function FrameworkEvolutionPage() {
  const { user, isLoading } = useAuth();
  const [selected, setSelected] = useState("");

  useEffect(() => {
    if (typeof window !== "undefined") {
      const paramRole = new URLSearchParams(window.location.search).get("role");
      if (paramRole) {
        setSelected(paramRole);
      }
    }
  }, []);
  const [activeTab, setActiveTab] = useState<"trends" | "signals">("trends");
  const [notice, setNotice] = useState("");

  // Signal submission state
  const [sigName, setSigName] = useState("");
  const [sigSource, setSigSource] = useState("");
  const [sigType, setSigType] = useState("Market Posting Shift");
  const [sigDirection, setSigDirection] = useState(0.75); // -1 to +1
  const [sigReliability, setSigReliability] = useState(0.85); // 0 to 1
  const [sigDate, setSigDate] = useState("2026-11-20");
  const [sigSummary, setSigSummary] = useState("");
  const [sigLicense, setSigLicense] = useState("");
  const [showSubmitModal, setShowSubmitModal] = useState(false);

  // Review modal state
  const [reviewSignal, setReviewSignal] = useState<any | null>(null);
  const [reviewVerdict, setReviewVerdict] = useState<"Approved" | "Rejected">("Approved");
  const [reviewComment, setReviewComment] = useState("");

  const allowed = Boolean(
    user &&
      ["super_admin", "platform_admin", "org_admin", "hr_admin", "manager", "dept_head"].includes(user.role)
  );

  const signalsQuery = useQuery({
    queryKey: ["evolution-signals", user?.id],
    queryFn: () => apiFetch<any[]>("/api/v1/evolution/signals"),
    enabled: allowed,
  });

  const signals = signalsQuery.data || [];

  const handleAddSignal = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!sigLicense.trim()) {
      alert("License note is strictly required to verify evidence provenance.");
      return;
    }
    try {
      await apiFetch("/api/v1/evolution/signals", {
        method: "POST",
        body: JSON.stringify({
          name: sigName,
          source: sigSource,
          signal_type: sigType,
          direction: sigDirection,
          reliability: sigReliability,
          evidence_date: sigDate,
          summary: sigSummary,
          license_note: sigLicense,
        }),
      });
      await signalsQuery.refetch();
      setShowSubmitModal(false);
      setNotice("Evidence signal submitted for expert evaluation and persisted to database.");
      // Reset
      setSigName("");
      setSigSource("");
      setSigSummary("");
      setSigLicense("");
    } catch (err: any) {
      alert(err.message || "Failed to submit signal");
    }
  };

  const handleDecision = async (e: React.FormEvent) => {
    e.preventDefault();
    if (reviewVerdict === "Rejected" && !reviewComment.trim()) {
      alert("A specific reason is strictly required to reject an evidence signal.");
      return;
    }

    try {
      await apiFetch(`/api/v1/evolution/signals/${reviewSignal.id}/verdict`, {
        method: "POST",
        body: JSON.stringify({
          verdict: reviewVerdict,
          comment: reviewComment,
        }),
      });
      await signalsQuery.refetch();
      if (reviewVerdict === "Approved") {
        setNotice(`Signal ${reviewSignal.id} approved! Created Draft Change proposal routed to Approvals (RE-14).`);
      } else {
        setNotice(`Signal ${reviewSignal.id} rejected.`);
      }
      setReviewSignal(null);
      setReviewComment("");
    } catch (err: any) {
      alert(err.message || "Failed to record verdict");
    }
  };

  const roles = useQuery({
    queryKey: ["evolution-roles", user?.id],
    queryFn: () => apiFetch<EvidenceRole[]>("/api/v1/evolution/roles"),
    enabled: allowed,
  });

  const role = roles.data?.find((item) => item.name === selected) ?? roles.data?.[0];

  if (isLoading) {
    return (
      <div className="flex min-h-[50vh] items-center justify-center p-8">
        <div className="flex flex-col items-center gap-3">
          <RefreshCw className="h-8 w-8 animate-spin text-indigo-600 dark:text-indigo-400" />
          <p className="text-xs font-semibold text-slate-500">Loading framework evolution data…</p>
        </div>
      </div>
    );
  }

  if (!allowed || !user) {
    return (
      <div className="rounded-2xl border border-amber-200 bg-amber-50 p-6 text-center text-xs text-amber-900 dark:border-amber-900/50 dark:bg-amber-950/40 dark:text-amber-200">
        <ShieldCheck className="mx-auto h-8 w-8 text-amber-600" />
        <h2 className="mt-2 text-base font-bold">Access Restricted</h2>
        <p className="mt-1">
          Framework Evolution & Market Trend Diagnostics requires HR, Manager, or Administrator permissions.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Page Header */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between border-b border-slate-200 pb-6 dark:border-zinc-800">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <div className="p-2.5 bg-indigo-50 text-indigo-600 rounded-xl border border-indigo-200 dark:bg-indigo-950/50 dark:border-indigo-800/60 dark:text-indigo-400">
              <Layers className="w-6 h-6" />
            </div>
            <h1 className="text-2xl md:text-3xl font-extrabold tracking-tight text-slate-900 dark:text-zinc-100">
              Framework Evolution & Trends
            </h1>
            <span className="rounded-full bg-indigo-100 px-2.5 py-0.5 text-xs font-bold text-indigo-700 dark:bg-indigo-900/60 dark:text-indigo-300">
              Live Market Evidence
            </span>
          </div>
          <p className="text-xs text-slate-600 dark:text-zinc-400 max-w-2xl">
            Audit competency demand velocity across verified external postings. Track emerging, current, and declining skills strictly from non-fabricated historical data.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => setShowSubmitModal(true)}
            className="inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-3.5 py-2 text-xs font-semibold text-white shadow-xs hover:bg-indigo-700"
          >
            <Sparkles className="h-3.5 w-3.5" />
            <span>Submit Evidence Signal</span>
          </button>
          <Link
            href="/market-data"
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 shadow-xs hover:bg-slate-50 dark:border-zinc-800 dark:bg-zinc-900 dark:text-zinc-200 dark:hover:bg-zinc-800"
          >
            <span>Market Data</span>
            <ExternalLink className="h-3.5 w-3.5" />
          </Link>
        </div>
      </div>

      {notice && (
        <div className="rounded-xl border border-emerald-200 bg-emerald-50 p-4 text-xs font-semibold text-emerald-800 flex items-center justify-between">
          <span>{notice}</span>
          <button onClick={() => setNotice("")} className="underline text-[11px]">Dismiss</button>
        </div>
      )}

      {/* Tabs */}
      <div className="flex gap-4 border-b border-slate-200 text-sm font-semibold dark:border-zinc-800">
        <button
          type="button"
          onClick={() => setActiveTab("trends")}
          className={`pb-3 px-2 border-b-2 transition ${
            activeTab === "trends"
              ? "border-indigo-600 text-indigo-600 dark:border-indigo-400 dark:text-indigo-400"
              : "border-transparent text-slate-500 hover:text-slate-700"
          }`}
        >
          Market Posting Analytics
        </button>
        <button
          type="button"
          onClick={() => setActiveTab("signals")}
          className={`pb-3 px-2 border-b-2 transition ${
            activeTab === "signals"
              ? "border-indigo-600 text-indigo-600 dark:border-indigo-400 dark:text-indigo-400"
              : "border-transparent text-slate-500 hover:text-slate-700"
          }`}
        >
          Evidence Signals & Expert Review ({signals.length})
        </button>
      </div>

      {activeTab === "signals" && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-bold text-slate-900 dark:text-zinc-100">
              Submitted Evolution Signals Awaiting Expert Verdict
            </h2>
            <span className="text-xs text-slate-400">
              Approved signals automatically create Draft Changes in Approvals.
            </span>
          </div>

          <div className="space-y-3">
            {signals.map((sig) => (
              <div
                key={sig.id}
                className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs dark:border-zinc-800 dark:bg-zinc-900 space-y-3"
              >
                <div className="flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between">
                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      <span className="font-mono text-xs font-bold text-slate-500">{sig.id}</span>
                      <span className="rounded bg-slate-100 px-2 py-0.5 text-[11px] font-semibold text-slate-600 dark:bg-zinc-800 dark:text-zinc-300">
                        {sig.signal_type}
                      </span>
                      <span
                        className={`rounded-full px-2 py-0.5 text-[11px] font-bold ${
                          sig.direction > 0
                            ? "bg-emerald-50 text-emerald-700"
                            : "bg-rose-50 text-rose-700"
                        }`}
                      >
                        {sig.direction > 0 ? `▲ Emerging (+${sig.direction})` : `▼ Declining (${sig.direction})`}
                      </span>
                      <span
                        className={`rounded-full px-2 py-0.5 text-[11px] font-semibold ${
                          sig.status.startsWith("Approved")
                            ? "bg-emerald-100 text-emerald-800"
                            : sig.status === "Rejected"
                            ? "bg-rose-100 text-rose-800"
                            : "bg-amber-100 text-amber-800"
                        }`}
                      >
                        {sig.status}
                      </span>
                    </div>

                    <h3 className="text-base font-bold text-slate-900 dark:text-zinc-100">
                      {sig.name}
                    </h3>
                    <p className="text-xs text-slate-600 dark:text-zinc-300">{sig.summary}</p>

                    <div className="flex flex-wrap items-center gap-3 pt-2 text-[11px] text-slate-400">
                      <span>Source: <strong className="text-slate-600 dark:text-zinc-300">{sig.source}</strong></span>
                      <span>•</span>
                      <span>Reliability: <strong>{Math.round(sig.reliability * 100)}%</strong></span>
                      <span>•</span>
                      <span>Evidence Date: {sig.evidence_date}</span>
                      <span>•</span>
                      <span>License Note: <strong className="text-slate-600 dark:text-zinc-300">{sig.license_note}</strong></span>
                    </div>

                    {sig.comment && (
                      <div className="mt-2 rounded-lg bg-slate-50 p-2 text-xs text-slate-700 dark:bg-zinc-800 dark:text-zinc-300 border border-slate-200 dark:border-zinc-700">
                        <strong>Reviewer Comment:</strong> {sig.comment}
                      </div>
                    )}
                  </div>

                  {sig.status === "Under Expert Review" && (
                    <div className="flex items-center gap-2 self-start sm:self-center">
                      <button
                        type="button"
                        onClick={() => {
                          setReviewSignal(sig);
                          setReviewVerdict("Approved");
                        }}
                        className="rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-bold text-white hover:bg-indigo-700"
                      >
                        Record Verdict
                      </button>
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {activeTab === "trends" && (
        <>
          {roles.isPending && (
            <div className="p-8 text-center text-xs text-slate-500">
              <RefreshCw className="mx-auto mb-2 h-6 w-6 animate-spin text-indigo-600" />
              Loading active market roles…
            </div>
          )}

          {roles.error && (
            <div className="rounded-xl border border-rose-200 bg-rose-50 p-4 text-xs font-semibold text-rose-800">
              {roles.error.message}
            </div>
          )}

          {roles.data?.length === 0 && (
            <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center text-xs text-slate-600 shadow-sm dark:border-zinc-800 dark:bg-zinc-900">
              <p>No eligible job postings are currently available for trend analysis.</p>
              <Link
                href="/market-data"
                className="mt-3 inline-block rounded-xl bg-indigo-600 px-4 py-2 font-semibold text-white hover:bg-indigo-500"
              >
                View Market Dataset
              </Link>
            </div>
          )}

          {role && (
            <div className="space-y-6">
              {/* Target Role Selector Bar */}
              <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm dark:border-zinc-800 dark:bg-zinc-900">
                <div className="flex items-center gap-3">
                  <div className="rounded-xl bg-slate-100 p-2 text-slate-700 dark:bg-zinc-800 dark:text-zinc-300">
                    <Briefcase className="h-5 w-5" />
                  </div>
                  <div>
                    <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400">
                      Target Role Taxonomy
                    </span>
                    <p className="text-sm font-bold text-slate-900 dark:text-zinc-100">
                      {role.name}
                    </p>
                  </div>
                </div>

                <div className="flex items-center gap-2">
                  <label htmlFor="evolution-role-select" className="text-xs font-semibold text-slate-500 dark:text-zinc-400">
                    Market role
                  </label>
                  <select
                    id="evolution-role-select"
                    aria-label="Market role"
                    className="rounded-xl border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-slate-800 shadow-2xs outline-none focus:border-indigo-500 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200"
                    value={role.name}
                    onChange={(event) => setSelected(event.target.value)}
                  >
                    {roles.data?.map((item) => (
                      <option key={item.name} value={item.name}>
                        {item.name}
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              <Trends key={`${user.id}-${role.name}`} role={role} userId={user.id} />
            </div>
          )}
        </>
      )}

      {/* Submit Signal Modal */}
      {showSubmitModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-xs p-4">
          <div className="w-full max-w-lg rounded-2xl border border-slate-200 bg-white p-6 shadow-xl dark:border-zinc-800 dark:bg-zinc-900 my-6">
            <h3 className="text-lg font-bold text-slate-900 dark:text-zinc-100">Submit Evidence Signal</h3>
            <p className="text-xs text-slate-500 mt-0.5">Ingest verifiable market signal to trigger skill evolution review.</p>

            <form onSubmit={handleAddSignal} className="mt-4 space-y-3">
              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300 mb-1">
                  Signal Name / Competency *
                </label>
                <input
                  type="text"
                  required
                  value={sigName}
                  onChange={(e) => setSigName(e.target.value)}
                  placeholder="e.g. Distributed Consensus (Raft / Paxos)"
                  className="w-full rounded-xl border border-slate-300 p-2 text-xs dark:border-zinc-700 dark:bg-zinc-800"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300 mb-1">
                    Source
                  </label>
                  <input
                    type="text"
                    required
                    value={sigSource}
                    onChange={(e) => setSigSource(e.target.value)}
                    placeholder="e.g. ACM Tech Pack 2026"
                    className="w-full rounded-xl border border-slate-300 p-2 text-xs dark:border-zinc-700 dark:bg-zinc-800"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300 mb-1">
                    Signal Type
                  </label>
                  <select
                    value={sigType}
                    onChange={(e) => setSigType(e.target.value)}
                    className="w-full rounded-xl border border-slate-300 p-2 text-xs dark:border-zinc-700 dark:bg-zinc-800"
                  >
                    <option value="Market Posting Shift">Market Posting Shift</option>
                    <option value="Academic & Industry Standard">Academic & Industry Standard</option>
                    <option value="Regulatory Requirement">Regulatory Requirement</option>
                    <option value="Peer Expert Consensus">Peer Expert Consensus</option>
                  </select>
                </div>
              </div>

              <div className="grid grid-cols-3 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300 mb-1">
                    Direction (-1 to +1)
                  </label>
                  <input
                    type="number"
                    step="0.05"
                    min="-1"
                    max="1"
                    value={sigDirection}
                    onChange={(e) => setSigDirection(Number(e.target.value))}
                    className="w-full rounded-xl border border-slate-300 p-2 text-xs dark:border-zinc-700 dark:bg-zinc-800"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300 mb-1">
                    Reliability (0 to 1)
                  </label>
                  <input
                    type="number"
                    step="0.05"
                    min="0"
                    max="1"
                    value={sigReliability}
                    onChange={(e) => setSigReliability(Number(e.target.value))}
                    className="w-full rounded-xl border border-slate-300 p-2 text-xs dark:border-zinc-700 dark:bg-zinc-800"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300 mb-1">
                    Evidence Date
                  </label>
                  <input
                    type="date"
                    value={sigDate}
                    onChange={(e) => setSigDate(e.target.value)}
                    className="w-full rounded-xl border border-slate-300 p-2 text-xs dark:border-zinc-700 dark:bg-zinc-800"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300 mb-1">
                  Summary in your own words *
                </label>
                <textarea
                  rows={2}
                  required
                  value={sigSummary}
                  onChange={(e) => setSigSummary(e.target.value)}
                  placeholder="Explain why this skill is changing in demand..."
                  className="w-full rounded-xl border border-slate-300 p-2 text-xs dark:border-zinc-700 dark:bg-zinc-800"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300 mb-1">
                  License Note (Required) *
                </label>
                <input
                  type="text"
                  required
                  value={sigLicense}
                  onChange={(e) => setSigLicense(e.target.value)}
                  placeholder="e.g. Licensed under Creative Commons BY-ND / Open Data"
                  className="w-full rounded-xl border border-slate-300 p-2 text-xs dark:border-zinc-700 dark:bg-zinc-800"
                />
              </div>

              <div className="flex justify-end gap-2 pt-3 border-t border-slate-100 dark:border-zinc-800">
                <button
                  type="button"
                  onClick={() => setShowSubmitModal(false)}
                  className="rounded-xl border border-slate-300 px-3.5 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="rounded-xl bg-indigo-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
                >
                  Submit Signal
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Review Signal Verdict Modal */}
      {reviewSignal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-xs p-4">
          <div className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-6 shadow-xl dark:border-zinc-800 dark:bg-zinc-900">
            <h3 className="text-lg font-bold text-slate-900 dark:text-zinc-100">Expert Review Verdict</h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Decide on evidence signal <strong className="text-slate-800 dark:text-zinc-200">{reviewSignal.id}</strong>.
            </p>

            <form onSubmit={handleDecision} className="mt-4 space-y-3">
              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300 mb-1">
                  Verdict Decision *
                </label>
                <select
                  value={reviewVerdict}
                  onChange={(e) => setReviewVerdict(e.target.value as any)}
                  className="w-full rounded-xl border border-slate-300 p-2 text-xs dark:border-zinc-700 dark:bg-zinc-800 font-bold"
                >
                  <option value="Approved">Approved (Create Draft Framework Change)</option>
                  <option value="Rejected">Rejected</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300 mb-1">
                  Comment {reviewVerdict === "Rejected" && "(Reason required to reject) *"}
                </label>
                <textarea
                  rows={3}
                  required={reviewVerdict === "Rejected"}
                  value={reviewComment}
                  onChange={(e) => setReviewComment(e.target.value)}
                  placeholder={
                    reviewVerdict === "Rejected"
                      ? "Mandatory reason explaining why this evidence signal is invalid..."
                      : "Optional review feedback note..."
                  }
                  className="w-full rounded-xl border border-slate-300 p-2 text-xs dark:border-zinc-700 dark:bg-zinc-800"
                />
              </div>

              <div className="flex justify-end gap-2 pt-3 border-t border-slate-100 dark:border-zinc-800">
                <button
                  type="button"
                  onClick={() => setReviewSignal(null)}
                  className="rounded-xl border border-slate-300 px-3.5 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className={`rounded-xl px-4 py-1.5 text-xs font-semibold text-white ${
                    reviewVerdict === "Approved" ? "bg-indigo-600 hover:bg-indigo-700" : "bg-rose-600 hover:bg-rose-700"
                  }`}
                >
                  Confirm Verdict
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
