"use client";

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import {
  AlertTriangle,
  ArrowLeft,
  Award,
  BookOpen,
  Calendar,
  CheckCircle2,
  Clock,
  ExternalLink,
  Lock,
  Shield,
  TrendingUp,
  User,
} from "lucide-react";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

export default function EmployeePreviewPage() {
  const params = useParams();
  const router = useRouter();
  const employeeId = params?.employeeId as string;
  const { user } = useAuth();

  const { data, isLoading, error } = useQuery({
    queryKey: ["employee-preview", employeeId],
    queryFn: () => api.org.getEmployeePreview(employeeId),
    enabled: Boolean(employeeId),
  });

  if (isLoading) {
    return (
      <div className="mx-auto max-w-6xl py-12 px-4 text-center">
        <div className="inline-block h-8 w-8 animate-spin rounded-full border-4 border-solid border-indigo-600 border-r-transparent"></div>
        <p className="mt-3 text-sm text-slate-600 dark:text-slate-400">Loading secure employee preview...</p>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="mx-auto max-w-2xl py-12 px-4">
        <div className="rounded-xl border border-red-200 bg-red-50 p-6 text-red-900 dark:border-red-900/50 dark:bg-red-950/40 dark:text-red-300">
          <div className="flex items-center gap-3">
            <AlertTriangle className="h-6 w-6 text-red-600 dark:text-red-400" />
            <h2 className="text-lg font-bold">Preview Authorization Failed</h2>
          </div>
          <p className="mt-2 text-sm">
            {error instanceof Error
              ? error.message
              : "You do not have administrative or managerial permission to preview this employee profile."}
          </p>
          <div className="mt-4">
            <Link
              href="/org"
              className="inline-flex items-center gap-1.5 rounded-lg bg-red-600 px-4 py-2 text-xs font-semibold text-white hover:bg-red-700"
            >
              <ArrowLeft className="h-4 w-4" /> Return to Organization Portal
            </Link>
          </div>
        </div>
      </div>
    );
  }

  const { employee, gaps, career_readiness, learning_plan, recent_assessments, authorized_viewer } = data;

  return (
    <div className="mx-auto max-w-7xl py-6 px-4 space-y-6">
      {/* 1. Prominent Admin Read-Only Banner */}
      <div className="rounded-xl border-2 border-amber-300 bg-amber-50 p-4 shadow-sm dark:border-amber-700 dark:bg-amber-950/40">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div className="flex items-start gap-3">
            <div className="rounded-lg bg-amber-200 p-2 text-amber-900 dark:bg-amber-900 dark:text-amber-200">
              <Shield className="h-6 w-6" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="inline-flex items-center rounded-md bg-amber-200 px-2 py-0.5 text-xs font-bold uppercase tracking-wider text-amber-900 dark:bg-amber-900 dark:text-amber-200">
                  Preview Mode (Read-Only)
                </span>
                <span className="text-xs text-amber-800 dark:text-amber-300">
                  Viewer: <strong>{authorized_viewer?.email}</strong> ({authorized_viewer?.role})
                </span>
              </div>
              <p className="mt-1 text-xs text-amber-900 dark:text-amber-200">
                You are viewing <strong>{employee?.full_name}</strong>&apos;s development profile and employee-facing view. All mutations, submissions, and task completions are strictly disabled.
              </p>
            </div>
          </div>
          <div className="flex flex-wrap items-center gap-2 self-start sm:self-center">
            {["super_admin", "platform_admin", "org_admin", "hr_admin", "manager"].includes(user?.role || "") && (
              <Link
                href={`/mobility?tab=matching&employee_id=${encodeURIComponent(employee.id)}&return_to=${encodeURIComponent(`/org/preview/${employee.id}`)}`}
                className="inline-flex items-center gap-1.5 rounded-lg bg-emerald-600 px-3.5 py-1.5 text-xs font-semibold text-white shadow-xs hover:bg-emerald-700 transition"
              >
                Match Internal Vacancies
              </Link>
            )}
            <Link
              href="/org"
              className="inline-flex items-center gap-1.5 rounded-lg border border-amber-400 bg-white px-3.5 py-1.5 text-xs font-medium text-amber-900 hover:bg-amber-100 dark:border-amber-700 dark:bg-slate-900 dark:text-amber-200 dark:hover:bg-slate-800"
            >
              <ArrowLeft className="h-4 w-4" /> Exit Preview
            </Link>
          </div>
        </div>
      </div>

      {/* 2. Employee Profile Header */}
      <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div className="flex items-center gap-4">
            <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-indigo-100 text-indigo-700 font-bold text-xl dark:bg-indigo-950 dark:text-indigo-300">
              {employee?.full_name?.charAt(0) || "E"}
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-xl font-bold text-slate-900 dark:text-white">{employee?.full_name}</h1>
                <span className="rounded bg-slate-100 px-2 py-0.5 font-mono text-xs text-slate-700 dark:bg-slate-800 dark:text-slate-300">
                  {employee?.id}
                </span>
                {employee?.is_synthetic_demo && (
                  <span className="rounded bg-blue-50 px-2 py-0.5 text-[10px] font-medium text-blue-700 dark:bg-blue-950 dark:text-blue-300">
                    Synthetic Demo
                  </span>
                )}
              </div>
              <p className="mt-0.5 text-xs text-slate-600 dark:text-slate-400">
                {employee?.role_title} &bull; {employee?.department_name} &bull; {employee?.company_name} ({employee?.company_id})
              </p>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Email: {employee?.email} {employee?.manager_id && `• Reports to: ${employee.manager_id}`}
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* 3. Career Readiness & Summary Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <div className="text-xs font-medium text-slate-500">Role Readiness Level</div>
          <div className="mt-2 text-lg font-bold text-indigo-700 dark:text-indigo-400">
            {career_readiness?.readiness_level || "Under Evaluation"}
          </div>
          <div className="mt-1 text-[11px] text-slate-500">
            Target: {career_readiness?.role_title || employee?.role_title}
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <div className="text-xs font-medium text-slate-500">Mandatory Skills Met</div>
          <div className="mt-2 text-2xl font-bold text-slate-900 dark:text-white">
            {career_readiness?.mandatory_coverage_percent ?? 0}%
          </div>
          <div className="mt-1 text-[11px] text-slate-500">
            {career_readiness?.mandatory_met_count ?? 0} of {career_readiness?.mandatory_skills_count ?? 0} mandatory skills
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <div className="text-xs font-medium text-slate-500">Overall Role Coverage</div>
          <div className="mt-2 text-2xl font-bold text-slate-900 dark:text-white">
            {career_readiness?.overall_coverage_percent ?? 0}%
          </div>
          <div className="mt-1 text-[11px] text-slate-500">Across all role-skill mappings</div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <div className="text-xs font-medium text-slate-500">Assessment Coverage</div>
          <div className="mt-2 text-2xl font-bold text-slate-900 dark:text-white">
            {career_readiness?.assessment_coverage_percent ?? 0}%
          </div>
          <div className="mt-1 text-[11px] text-slate-500">
            {career_readiness?.unassessed_skills_count ?? 0} unassessed skills
          </div>
        </div>
      </div>

      {career_readiness?.unassessed_warning && (
        <div className="rounded-lg border border-sky-200 bg-sky-50 p-3 text-xs text-sky-900 dark:border-sky-900 dark:bg-sky-950/40 dark:text-sky-300">
          <strong>Notice:</strong> {career_readiness.unassessed_warning} {career_readiness.recommended_action}
        </div>
      )}

      {/* 4. Active Learning Plan & Daily Tasks (Read-Only) */}
      <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3 dark:border-slate-800">
          <div className="flex items-center gap-2">
            <BookOpen className="h-5 w-5 text-indigo-600" />
            <h2 className="text-base font-bold text-slate-900 dark:text-white">
              Assigned Learning Roadmap & Tasks
            </h2>
          </div>
          <span className="inline-flex items-center gap-1 rounded bg-slate-100 px-2 py-0.5 text-xs text-slate-600 dark:bg-slate-800 dark:text-slate-300">
            <Lock className="h-3 w-3" /> Actions Disabled in Preview
          </span>
        </div>

        {learning_plan ? (
          <div className="space-y-4">
            <div className="rounded-lg border border-slate-200 bg-slate-50 p-4 dark:border-slate-800 dark:bg-slate-800/40">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                <div>
                  <h3 className="text-sm font-bold text-slate-900 dark:text-white">{learning_plan.title}</h3>
                  <p className="text-xs text-slate-600 dark:text-slate-400">
                    Target: {learning_plan.target_role_title} &bull; Type: {learning_plan.plan_type} &bull; Daily Target: {learning_plan.daily_commitment_minutes} mins
                  </p>
                </div>
                <div className="text-right">
                  <div className="text-sm font-bold text-indigo-700 dark:text-indigo-400">
                    {learning_plan.progress_percent}% Complete
                  </div>
                  <div className="text-[11px] text-slate-500">
                    {learning_plan.completed_items_count} of {learning_plan.items_count} skills completed
                  </div>
                </div>
              </div>

              {/* Progress Bar */}
              <div className="mt-3 h-2 w-full overflow-hidden rounded-full bg-slate-200 dark:bg-slate-700">
                <div
                  className="h-full rounded-full bg-indigo-600 transition-all duration-300"
                  style={{ width: `${Math.min(100, learning_plan.progress_percent)}%` }}
                />
              </div>
            </div>

            {/* Tasks List */}
            <div>
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2">
                Assigned Learning Tasks ({learning_plan.tasks?.length ?? 0})
              </h4>
              {learning_plan.tasks && learning_plan.tasks.length > 0 ? (
                <div className="divide-y divide-slate-100 rounded-lg border border-slate-200 dark:divide-slate-800 dark:border-slate-800">
                  {learning_plan.tasks.map((task) => (
                    <div key={task.id} className="flex flex-col sm:flex-row sm:items-center justify-between p-3 gap-2">
                      <div className="space-y-0.5">
                        <div className="flex items-center gap-2">
                          <span className="font-semibold text-xs text-slate-900 dark:text-white">{task.title}</span>
                          <span className="rounded bg-slate-100 px-1.5 py-0.5 text-[10px] text-slate-600 dark:bg-slate-800 dark:text-slate-300">
                            {task.task_type}
                          </span>
                          <span
                            className={`rounded px-1.5 py-0.5 text-[10px] font-semibold ${
                              task.status === "completed"
                                ? "bg-emerald-50 text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300"
                                : task.status === "in_progress"
                                ? "bg-amber-50 text-amber-700 dark:bg-amber-950 dark:text-amber-300"
                                : "bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-400"
                            }`}
                          >
                            {task.status}
                          </span>
                        </div>
                        <div className="text-[11px] text-slate-500 flex items-center gap-3">
                          <span>Est: {task.estimated_minutes}m</span>
                          <span>Due: {task.due_date}</span>
                          {task.completed_at && <span>Completed: {new Date(task.completed_at).toLocaleDateString()}</span>}
                        </div>
                      </div>

                      {/* Disabled Action Button with Tooltip */}
                      <button
                        type="button"
                        disabled
                        title="Action disabled in Administrator Preview Mode"
                        className="self-start sm:self-center inline-flex items-center gap-1 rounded border border-slate-300 bg-slate-100 px-2.5 py-1 text-xs font-medium text-slate-400 cursor-not-allowed dark:border-slate-700 dark:bg-slate-800 dark:text-slate-500"
                      >
                        <Lock className="h-3 w-3" />
                        {task.status === "completed" ? "Completed" : "Complete Task"}
                      </button>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-xs text-slate-500 italic">No scheduled daily tasks found for this plan.</p>
              )}
            </div>
          </div>
        ) : (
          <div className="rounded-lg border border-dashed border-slate-300 p-6 text-center text-xs text-slate-500">
            No active learning roadmap currently created for this employee.
          </div>
        )}
      </div>

      {/* 5. Role Skill Gap Analysis (Read-Only) */}
      <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900 space-y-4">
        <div className="flex items-center justify-between border-b border-slate-100 pb-3 dark:border-slate-800">
          <div className="flex items-center gap-2">
            <TrendingUp className="h-5 w-5 text-indigo-600" />
            <h2 className="text-base font-bold text-slate-900 dark:text-white">
              Skill Profile & Gap Analysis
            </h2>
          </div>
          <span className="text-xs text-slate-500">
            Total Skills: {gaps?.items?.length ?? 0}
          </span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-200 bg-slate-50 text-slate-600 dark:border-slate-800 dark:bg-slate-800/60 dark:text-slate-400">
              <tr>
                <th className="py-2.5 px-3 font-semibold">Skill</th>
                <th className="py-2.5 px-3 font-semibold">Importance</th>
                <th className="py-2.5 px-3 font-semibold">Required</th>
                <th className="py-2.5 px-3 font-semibold">Actual</th>
                <th className="py-2.5 px-3 font-semibold">Status</th>
                <th className="py-2.5 px-3 font-semibold">Provenance</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {gaps?.items?.map((item) => (
                <tr key={item.skill_id} className="hover:bg-slate-50/50 dark:hover:bg-slate-800/40">
                  <td className="py-2.5 px-3">
                    <div className="font-semibold text-slate-900 dark:text-white">{item.skill_name}</div>
                    <div className="font-mono text-[10px] text-slate-400">{item.skill_id} &bull; {item.category}</div>
                  </td>
                  <td className="py-2.5 px-3">
                    <span
                      className={`rounded px-1.5 py-0.5 text-[10px] font-bold ${
                        item.importance === "Mandatory" || item.importance === "High"
                          ? "bg-red-50 text-red-700 dark:bg-red-950 dark:text-red-300"
                          : "bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-400"
                      }`}
                    >
                      {item.importance}
                    </span>
                  </td>
                  <td className="py-2.5 px-3 font-semibold text-slate-700 dark:text-slate-300">
                    L{item.required_level}
                  </td>
                  <td className="py-2.5 px-3 font-semibold">
                    {item.actual_level ? `L${item.actual_level}` : <span className="text-slate-400">Not assessed</span>}
                  </td>
                  <td className="py-2.5 px-3">
                    <span
                      className={`rounded px-2 py-0.5 text-[10px] font-bold ${
                        item.status === "meets_requirement"
                          ? "bg-emerald-50 text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300"
                          : item.status === "below_requirement"
                          ? "bg-amber-50 text-amber-700 dark:bg-amber-950 dark:text-amber-300"
                          : "bg-slate-100 text-slate-500 dark:bg-slate-800 dark:text-slate-400"
                      }`}
                    >
                      {item.status.replace("_", " ")}
                    </span>
                  </td>
                  <td className="py-2.5 px-3 text-slate-600 dark:text-slate-400">
                    {item.official_provenance || item.unverified_provenance || "Unassessed"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* 6. Assessment History (Read-Only) */}
      <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900 space-y-4">
        <div className="flex items-center justify-between border-b border-slate-100 pb-3 dark:border-slate-800">
          <div className="flex items-center gap-2">
            <Award className="h-5 w-5 text-indigo-600" />
            <h2 className="text-base font-bold text-slate-900 dark:text-white">
              Assessment & Validation Records ({recent_assessments?.length ?? 0})
            </h2>
          </div>
        </div>

        {recent_assessments && recent_assessments.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="border-b border-slate-200 bg-slate-50 text-slate-600 dark:border-slate-800 dark:bg-slate-800/60 dark:text-slate-400">
                <tr>
                  <th className="py-2 px-3 font-semibold">Skill</th>
                  <th className="py-2 px-3 font-semibold">Level</th>
                  <th className="py-2 px-3 font-semibold">Provenance</th>
                  <th className="py-2 px-3 font-semibold">Assessor</th>
                  <th className="py-2 px-3 font-semibold">Assessed On</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                {recent_assessments.map((a) => (
                  <tr key={a.id} className="hover:bg-slate-50/50 dark:hover:bg-slate-800/40">
                    <td className="py-2 px-3 font-semibold text-slate-900 dark:text-white">{a.skill_id}{a.retired_for_current_role&&<span className="ml-2 text-slate-500">Retired for current role</span>}</td>
                    <td className="py-2 px-3 font-bold text-indigo-600 dark:text-indigo-400">L{a.assessed_level}</td>
                    <td className="py-2 px-3">
                      <span className="rounded bg-slate-100 px-1.5 py-0.5 text-[10px] font-medium text-slate-700 dark:bg-slate-800 dark:text-slate-300">
                        {a.provenance}
                      </span>
                    </td>
                    <td className="py-2 px-3 text-slate-600 dark:text-slate-400">{a.assessor_name || "System"}</td>
                    <td className="py-2 px-3 text-slate-500">{a.assessed_on}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="text-xs text-slate-500 italic">No historical assessments recorded for this employee.</p>
        )}
      </div>
    </div>
  );
}

