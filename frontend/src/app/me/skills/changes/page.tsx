"use client";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import {
  AlertCircle,
  ArrowRight,
  BookOpen,
  Calendar,
  CheckCircle2,
  ChevronRight,
  GitBranch,
  Layers,
  ShieldCheck,
  TrendingUp,
  Zap,
} from "lucide-react";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

export default function FrameworkChangesPage() {
  const { user } = useAuth();

  const { data: changesData, isLoading } = useQuery({
    queryKey: ["me-skill-changes"],
    queryFn: () => api.me.getSkillChanges(),
    enabled: Boolean(user?.employee_id),
  });

  if (isLoading) {
    return (
      <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6">
        <div className="flex h-64 items-center justify-center">
          <div className="h-8 w-8 animate-spin rounded-full border-4 border-indigo-600 border-t-transparent" />
        </div>
      </div>
    );
  }

  const changes = changesData?.changes || [];
  const newSkillsCount = changesData?.new_skills_count || 0;
  const increasedCount = changesData?.increased_requirements_count || 0;

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6">
      {/* Breadcrumb & Header */}
      <div className="mb-6">
        <div className="flex items-center gap-2 text-xs font-medium text-slate-500">
          <Link href="/me" className="hover:text-indigo-600">My Dashboard</Link>
          <ChevronRight className="h-3 w-3" />
          <span className="text-slate-800 dark:text-zinc-200">Role Changes</span>
        </div>
        <div className="mt-2 flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h1 className="text-2xl font-bold tracking-tight text-slate-900 dark:text-zinc-100">
              Framework Change Intelligence
            </h1>
            <p className="text-sm text-slate-500 dark:text-zinc-400">
              Review new expectations, proficiency baseline increases, and evolving competencies published for your role.
            </p>
          </div>
          <Link
            href="/me/skills/journey"
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 shadow-sm hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-300"
          >
            View Skill Journey
            <ArrowRight className="h-3.5 w-3.5" />
          </Link>
        </div>
      </div>

      {/* Role Version Card */}
      <div className="mb-6 rounded-xl border border-slate-200 bg-white p-5 shadow-sm dark:border-zinc-800 dark:bg-zinc-900">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600 dark:bg-indigo-950/60 dark:text-indigo-400">
              <GitBranch className="h-5 w-5" />
            </div>
            <div>
              <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">Current Assigned Role</p>
              <h2 className="text-base font-bold text-slate-900 dark:text-zinc-100">
                {changesData?.role_title || "Engineering Role"} ({changesData?.role_id})
              </h2>
            </div>
          </div>
          <div className="flex items-center gap-4">
            <div className="text-right">
              <p className="text-[11px] text-slate-400">Published Framework Version</p>
              <p className="font-mono text-xs font-bold text-indigo-600 dark:text-indigo-400">
                {changesData?.version_id || "v2.0-canonical"}
              </p>
            </div>
          </div>
        </div>

        {/* Change Metrics */}
        <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-4 border-t border-slate-100 pt-4 dark:border-zinc-800">
          <div className="rounded-lg bg-slate-50 p-3 dark:bg-zinc-800/50">
            <p className="text-[11px] text-slate-500">Newly Added Skills</p>
            <p className="text-lg font-bold text-amber-600">{newSkillsCount}</p>
          </div>
          <div className="rounded-lg bg-slate-50 p-3 dark:bg-zinc-800/50">
            <p className="text-[11px] text-slate-500">Increased Requirements</p>
            <p className="text-lg font-bold text-rose-600">{increasedCount}</p>
          </div>
          <div className="rounded-lg bg-slate-50 p-3 dark:bg-zinc-800/50">
            <p className="text-[11px] text-slate-500">Total Tracked Skills</p>
            <p className="text-lg font-bold text-slate-800 dark:text-zinc-200">{changes.length}</p>
          </div>
          <div className="rounded-lg bg-slate-50 p-3 dark:bg-zinc-800/50">
            <p className="text-[11px] text-slate-500">Framework Status</p>
            <p className="text-xs font-bold text-emerald-600 mt-1">Live & Enforced</p>
          </div>
        </div>
      </div>

      {/* Changes Feed */}
      <div className="space-y-4">
        <h2 className="text-sm font-bold text-slate-900 dark:text-zinc-100">
          Role Expectation Breakdown
        </h2>

        {changes.length === 0 ? (
          <div className="rounded-xl border border-dashed border-slate-200 bg-white p-8 text-center dark:border-zinc-800 dark:bg-zinc-900">
            <CheckCircle2 className="mx-auto h-8 w-8 text-emerald-500" />
            <p className="mt-2 text-sm font-semibold text-slate-800 dark:text-zinc-200">No framework changes pending</p>
            <p className="text-xs text-slate-500">Your role framework is aligned with current published requirements.</p>
          </div>
        ) : (
          changes.map((item: any, idx: number) => {
            const isNew = item.change_type === "newly_required";
            const isIncreased = item.change_type === "requirement_increased";

            return (
              <div
                key={item.skill_id || idx}
                className={`rounded-xl border bg-white p-5 shadow-sm transition dark:bg-zinc-900 ${
                  isNew
                    ? "border-amber-300 bg-amber-50/20 dark:border-amber-900/50"
                    : isIncreased
                    ? "border-rose-300 bg-rose-50/20 dark:border-rose-900/50"
                    : "border-slate-200 dark:border-zinc-800"
                }`}
              >
                <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="font-mono text-xs font-bold text-slate-400">{item.skill_id}</span>
                      <h3 className="text-base font-bold text-slate-900 dark:text-zinc-100">{item.skill_name}</h3>
                      {isNew && (
                        <span className="rounded bg-amber-100 px-2 py-0.5 text-[10px] font-bold text-amber-800 dark:bg-amber-950 dark:text-amber-300">
                          NEW REQUIREMENT
                        </span>
                      )}
                      {isIncreased && (
                        <span className="rounded bg-rose-100 px-2 py-0.5 text-[10px] font-bold text-rose-800 dark:bg-rose-950 dark:text-rose-300">
                          PROFICIENCY INCREASED
                        </span>
                      )}
                    </div>
                    <p className="mt-1 text-xs text-slate-600 dark:text-zinc-400">
                      Required by framework: <span className="font-semibold text-slate-800 dark:text-zinc-200">Level {item.required_level}</span>
                      {" "}&bull;{" "}
                      Current validated level: <span className="font-semibold text-slate-800 dark:text-zinc-200">Level {item.actual_validated_level}</span>
                    </p>
                  </div>

                  <div className="flex items-center gap-2">
                    {item.gap > 0 ? (
                      <span className="rounded-full bg-rose-50 px-2.5 py-1 text-xs font-semibold text-rose-700 dark:bg-rose-950/50 dark:text-rose-400">
                        Gap: {item.gap} Level(s)
                      </span>
                    ) : (
                      <span className="rounded-full bg-emerald-50 px-2.5 py-1 text-xs font-semibold text-emerald-700 dark:bg-emerald-950/50 dark:text-emerald-400">
                        Aligned
                      </span>
                    )}
                  </div>
                </div>

                <div className="mt-3 flex items-center justify-between border-t border-slate-100 pt-3 text-xs text-slate-500 dark:border-zinc-800 dark:text-zinc-400">
                  <div className="flex items-center gap-1.5">
                    <Zap className="h-3.5 w-3.5 text-indigo-500" />
                    <span>Action Recommended: {item.action_needed || "Submit project evidence for proficiency validation"}</span>
                  </div>
                  <Link
                    href="/me"
                    className="font-semibold text-indigo-600 hover:text-indigo-700 dark:text-indigo-400"
                  >
                    Request Validation &rarr;
                  </Link>
                </div>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}

