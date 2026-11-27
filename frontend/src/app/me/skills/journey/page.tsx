"use client";

import { useState } from "react";
import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import {
  Award,
  Calendar,
  CheckCircle2,
  Clock,
  History,
  Info,
  Layers,
  Search,
  ShieldCheck,
  TrendingUp,
  UserCheck,
  ArrowRight,
  ChevronRight,
  Filter,
} from "lucide-react";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

export default function SkillJourneyPage() {
  const { user } = useAuth();
  const [filter, setFilter] = useState<"all" | "validated" | "pending" | "reassessment">("all");
  const [search, setSearch] = useState("");
  const [selectedSkillId, setSelectedSkillId] = useState<string | null>(null);

  const { data: journey, isLoading: journeyLoading } = useQuery({
    queryKey: ["me-journey"],
    queryFn: () => api.me.getJourney(),
    enabled: Boolean(user?.employee_id),
  });

  const { data: skillHistory, isLoading: historyLoading } = useQuery({
    queryKey: ["me-skill-history", selectedSkillId],
    queryFn: () => (selectedSkillId ? api.me.getSkillHistory(selectedSkillId) : null),
    enabled: Boolean(selectedSkillId),
  });

  if (journeyLoading) {
    return (
      <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6">
        <div className="flex h-64 items-center justify-center">
          <div className="h-8 w-8 animate-spin rounded-full border-4 border-indigo-600 border-t-transparent" />
        </div>
      </div>
    );
  }

  const items = journey?.journey || [];
  const filteredItems = items.filter((item: any) => {
    const matchesSearch =
      item.skill_name.toLowerCase().includes(search.toLowerCase()) ||
      item.skill_id.toLowerCase().includes(search.toLowerCase());
    if (!matchesSearch) return false;
    if (filter === "validated") return item.validation_status === "validated";
    if (filter === "pending") return item.validation_status === "under_validation";
    if (filter === "reassessment") return item.validation_status === "reassessment_required";
    return true;
  });

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6">
      {/* Breadcrumb & Header */}
      <div className="mb-6">
        <div className="flex items-center gap-2 text-xs font-medium text-slate-500">
          <Link href="/me" className="hover:text-indigo-600">My Dashboard</Link>
          <ChevronRight className="h-3 w-3" />
          <span className="text-slate-800 dark:text-zinc-200">Skill Journey</span>
        </div>
        <div className="mt-2 flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h1 className="text-2xl font-bold tracking-tight text-slate-900 dark:text-zinc-100">
              My Skill Journey
            </h1>
            <p className="text-sm text-slate-500 dark:text-zinc-400">
              Your chronological, immutable record of validated skill development and proficiency progressions.
            </p>
          </div>
          <Link
            href="/me"
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 shadow-sm hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-300"
          >
            Back to Dashboard
            <ArrowRight className="h-3.5 w-3.5" />
          </Link>
        </div>
      </div>

      {/* Governance Notice */}
      <div className="mb-6 rounded-xl border border-indigo-100 bg-indigo-50/60 p-4 dark:border-indigo-950/60 dark:bg-indigo-950/20">
        <div className="flex items-start gap-3">
          <ShieldCheck className="h-5 w-5 text-indigo-600 dark:text-indigo-400 shrink-0 mt-0.5" />
          <div>
            <h2 className="text-sm font-semibold text-indigo-900 dark:text-indigo-200">
              Enterprise Data Lineage & Immutable Audit Trail
            </h2>
            <p className="mt-0.5 text-xs text-indigo-700 dark:text-indigo-300">
              All validated proficiency changes shown here are backed by verified project evidence, signed off by authorized managers, and stored in the PostgreSQL audit log. Self-reported ratings are flagged accordingly and excluded from career mobility readiness.
            </p>
          </div>
        </div>
      </div>

      {/* Filters and Search Bar */}
      <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex flex-wrap items-center gap-2">
          <button
            onClick={() => setFilter("all")}
            className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
              filter === "all"
                ? "bg-indigo-600 text-white shadow-sm"
                : "border border-slate-200 bg-white text-slate-700 hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-300"
            }`}
          >
            All Skills ({items.length})
          </button>
          <button
            onClick={() => setFilter("validated")}
            className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
              filter === "validated"
                ? "bg-indigo-600 text-white shadow-sm"
                : "border border-slate-200 bg-white text-slate-700 hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-300"
            }`}
          >
            Validated
          </button>
          <button
            onClick={() => setFilter("pending")}
            className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
              filter === "pending"
                ? "bg-indigo-600 text-white shadow-sm"
                : "border border-slate-200 bg-white text-slate-700 hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-300"
            }`}
          >
            Under Validation
          </button>
          <button
            onClick={() => setFilter("reassessment")}
            className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
              filter === "reassessment"
                ? "bg-indigo-600 text-white shadow-sm"
                : "border border-slate-200 bg-white text-slate-700 hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-300"
            }`}
          >
            Reassessment Needed
          </button>
        </div>

        <div className="relative w-full sm:w-64">
          <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search skill name or ID..."
            className="w-full rounded-lg border border-slate-200 bg-white py-1.5 pl-9 pr-3 text-xs text-slate-900 placeholder:text-slate-400 focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500 dark:border-zinc-700 dark:bg-zinc-900 dark:text-zinc-100"
          />
        </div>
      </div>

      {/* Main Timeline View */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2 space-y-4">
          {filteredItems.length === 0 ? (
            <div className="rounded-xl border border-dashed border-slate-200 bg-white p-8 text-center dark:border-zinc-800 dark:bg-zinc-900">
              <Info className="mx-auto h-8 w-8 text-slate-400" />
              <p className="mt-2 text-sm font-medium text-slate-700 dark:text-zinc-300">No skill records match your filter</p>
              <p className="text-xs text-slate-500">Try adjusting your search criteria or filter tabs above.</p>
            </div>
          ) : (
            filteredItems.map((item: any, idx: number) => {
              const isGapClosed = item.current_validated_level >= item.required_level;
              const isSelected = selectedSkillId === item.skill_id;

              return (
                <div
                  key={item.skill_id}
                  onClick={() => setSelectedSkillId(item.skill_id)}
                  className={`group relative cursor-pointer rounded-xl border bg-white p-5 shadow-sm transition hover:border-indigo-400 hover:shadow-md dark:bg-zinc-900 ${
                    isSelected
                      ? "border-indigo-600 ring-2 ring-indigo-500/20 dark:border-indigo-500"
                      : "border-slate-200 dark:border-zinc-800"
                  }`}
                >
                  <div className="flex items-start justify-between gap-4">
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="font-mono text-xs font-semibold text-slate-400">{item.skill_id}</span>
                        <h3 className="text-base font-bold text-slate-900 group-hover:text-indigo-600 dark:text-zinc-100 dark:group-hover:text-indigo-400">
                          {item.skill_name}
                        </h3>
                        {item.framework_status === "newly_required" && (
                          <span className="rounded bg-amber-100 px-1.5 py-0.5 text-[10px] font-bold text-amber-800 dark:bg-amber-950/60 dark:text-amber-300">
                            NEW
                          </span>
                        )}
                        {item.framework_status === "requirement_increased" && (
                          <span className="rounded bg-rose-100 px-1.5 py-0.5 text-[10px] font-bold text-rose-800 dark:bg-rose-950/60 dark:text-rose-300">
                            LEVEL RAISED
                          </span>
                        )}
                      </div>
                      <p className="mt-1 text-xs text-slate-500 dark:text-zinc-400">
                        Required Level: <span className="font-semibold text-slate-700 dark:text-zinc-300">L{item.required_level}</span>
                      </p>
                    </div>

                    <div className="flex flex-col items-end gap-1.5">
                      {isGapClosed ? (
                        <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-2.5 py-0.5 text-xs font-semibold text-emerald-700 dark:bg-emerald-950/50 dark:text-emerald-400">
                          <CheckCircle2 className="h-3 w-3" />
                          Gap Closed
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 rounded-full bg-amber-50 px-2.5 py-0.5 text-xs font-semibold text-amber-700 dark:bg-amber-950/50 dark:text-amber-400">
                          <Clock className="h-3 w-3" />
                          Gap of {item.required_level - item.current_validated_level} level(s)
                        </span>
                      )}
                      <span className="text-[11px] text-slate-400">
                        Click to view audit log
                      </span>
                    </div>
                  </div>

                  {/* Level Progression Indicator */}
                  <div className="mt-4 flex items-center gap-4 rounded-lg bg-slate-50 p-3 dark:bg-zinc-800/60">
                    <div className="flex items-center gap-2">
                      <span className="text-xs text-slate-500">Previous:</span>
                      <span className="rounded bg-slate-200 px-2 py-0.5 font-mono text-xs font-bold text-slate-700 dark:bg-zinc-700 dark:text-zinc-300">
                        {item.previous_validated_level !== null ? `L${item.previous_validated_level}` : "None"}
                      </span>
                    </div>
                    <ArrowRight className="h-4 w-4 text-slate-400" />
                    <div className="flex items-center gap-2">
                      <span className="text-xs text-slate-500">Current Validated:</span>
                      <span className="rounded bg-indigo-100 px-2 py-0.5 font-mono text-xs font-bold text-indigo-700 dark:bg-indigo-950 dark:text-indigo-300">
                        L{item.current_validated_level}
                      </span>
                    </div>
                    {item.self_reported_level !== null && item.self_reported_level !== item.current_validated_level && (
                      <div className="ml-auto text-xs text-slate-400">
                        (Self-reported: L{item.self_reported_level})
                      </div>
                    )}
                  </div>

                  {/* Evidence & Approver Details */}
                  <div className="mt-3 flex flex-wrap items-center justify-between gap-2 text-xs text-slate-500 dark:text-zinc-400">
                    <div className="flex items-center gap-1.5">
                      <UserCheck className="h-3.5 w-3.5 text-slate-400" />
                      <span>Approved by: {item.approved_by || "Verified Manager"}</span>
                    </div>
                    {item.evidence_summary && (
                      <div className="max-w-xs truncate text-[11px] text-slate-400" title={item.evidence_summary}>
                        Evidence: {item.evidence_summary}
                      </div>
                    )}
                    {item.effective_at && (
                      <div className="flex items-center gap-1 text-[11px] text-slate-400">
                        <Calendar className="h-3 w-3" />
                        <span>{new Date(item.effective_at).toLocaleDateString()}</span>
                      </div>
                    )}
                  </div>
                </div>
              );
            })
          )}
        </div>

        {/* Audit Log / History Sidebar */}
        <div className="lg:col-span-1">
          <div className="sticky top-20 rounded-xl border border-slate-200 bg-white p-5 shadow-sm dark:border-zinc-800 dark:bg-zinc-900">
            <div className="flex items-center gap-2 pb-3 border-b border-slate-100 dark:border-zinc-800">
              <History className="h-4 w-4 text-indigo-600 dark:text-indigo-400" />
              <h2 className="text-sm font-bold text-slate-900 dark:text-zinc-100">
                Detailed Audit Log
              </h2>
            </div>

            {selectedSkillId ? (
              <div className="mt-4">
                <p className="font-mono text-xs font-semibold text-indigo-600 dark:text-indigo-400">
                  {selectedSkillId}
                </p>
                {historyLoading ? (
                  <div className="flex h-32 items-center justify-center">
                    <div className="h-6 w-6 animate-spin rounded-full border-2 border-indigo-600 border-t-transparent" />
                  </div>
                ) : (
                  <div className="mt-4 space-y-4">
                    {skillHistory?.history && skillHistory.history.length > 0 ? (
                      skillHistory.history.map((record: any, i: number) => (
                        <div key={record.id || i} className="relative pl-5 border-l-2 border-indigo-200 dark:border-indigo-800 pb-2">
                          <div className="absolute -left-[5px] top-1 h-2 w-2 rounded-full bg-indigo-600" />
                          <p className="text-xs font-bold text-slate-800 dark:text-zinc-200">
                            {record.previous_level !== null ? `L${record.previous_level}` : "Unrated"} &rarr; L{record.new_level}
                          </p>
                          <p className="text-[11px] text-slate-500 mt-0.5">
                            Source: <span className="font-medium text-slate-700 dark:text-zinc-300">{record.change_source}</span>
                          </p>
                          <p className="text-[10px] text-slate-400 mt-1">
                            {record.effective_at ? new Date(record.effective_at).toLocaleString() : "Initial assessment"}
                          </p>
                        </div>
                      ))
                    ) : (
                      <p className="text-xs text-slate-500">No previous historical versions found for this skill.</p>
                    )}
                  </div>
                )}
              </div>
            ) : (
              <div className="py-12 text-center">
                <History className="mx-auto h-8 w-8 text-slate-300 dark:text-zinc-700" />
                <p className="mt-2 text-xs font-medium text-slate-600 dark:text-zinc-400">
                  Select any skill from the list
                </p>
                <p className="text-[11px] text-slate-400">
                  Click on any card to view its immutable transition events and sign-offs.
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
