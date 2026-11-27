"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState, useMemo } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
  api,
  type AssessmentAttemptOut,
} from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import {
  Award,
  BookOpen,
  Calendar,
  CheckCircle2,
  Clock,
  FileCheck2,
  HelpCircle,
  Play,
  RotateCcw,
  ShieldCheck,
  Timer,
} from "lucide-react";
import { ProficiencyBadgeTooltip } from "@/components/ProficiencyBadgeTooltip";

export default function AssessmentsPage() {
  const router = useRouter();
  const queryClient = useQueryClient();
  const { user } = useAuth();
  const [activeTab, setActiveTab] = useState<"assigned" | "catalog" | "schedules" | "history">("assigned");

  const isManagerOrAdmin =
    user &&
    (user.role === "manager" ||
      user.role === "hr_admin" ||
      user.role === "admin" ||
      user.role === "super_admin" ||
      user.role === "org_admin" ||
      user.role === "platform_admin");

  // Queries
  const assignmentsQuery = useQuery({
    queryKey: ["my-assessment-assignments"],
    queryFn: () => api.assessments.myAssignments(),
    enabled: Boolean(user),
  });

  const catalogQuery = useQuery({
    queryKey: ["assessments-catalog"],
    queryFn: () => api.assessments.list({ is_active: true }),
    enabled: Boolean(user),
  });

  const schedulesQuery = useQuery({
    queryKey: ["assessment-schedules"],
    queryFn: () => api.assessments.schedules(),
    enabled: Boolean(user),
  });

  // Start attempt mutation
  const startAttemptMutation = useMutation({
    mutationFn: async ({ assessmentId, assignmentId }: { assessmentId: number; assignmentId?: number }) => {
      return api.assessments.startAttempt(assessmentId, assignmentId);
    },
    onSuccess: (attempt: AssessmentAttemptOut) => {
      queryClient.invalidateQueries({ queryKey: ["my-assessment-assignments"] });
      router.push(`/assessments/${attempt.attempt_uid}`);
    },
  });

  const assignments = useMemo(() => assignmentsQuery.data || [], [assignmentsQuery.data]);
  const catalog = useMemo(() => catalogQuery.data || [], [catalogQuery.data]);
  const schedules = useMemo(() => schedulesQuery.data || [], [schedulesQuery.data]);

  const filteredCatalog = catalog;

  if (!user) {
    return (
      <div className="rounded-xl border border-slate-200 bg-white p-8 text-center text-sm shadow-xs dark:border-slate-800 dark:bg-slate-900">
        <p className="text-slate-700 dark:text-slate-300">Sign in to view your formal assessments and skill verifications.</p>
        <Link
          href="/login"
          className="mt-3 inline-block rounded-lg bg-indigo-600 px-4 py-2 font-semibold text-white hover:bg-indigo-700"
        >
          Sign In
        </Link>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {startAttemptMutation.isError && <p role="alert" className="text-red-700">{(startAttemptMutation.error as Error).message}</p>}
      {/* Page Header */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <Link href="/" className="text-xs font-medium text-indigo-600 hover:underline dark:text-indigo-400">
              RoleSkill Framework
            </Link>
            <span className="text-slate-400">/</span>
            <span className="text-xs font-semibold text-slate-700 dark:text-slate-300">Assessment Portal</span>
          </div>
          <h1 className="mt-1 text-2xl font-bold text-slate-900 dark:text-white flex items-center gap-2">
            <span>Formal Skill Assessments &amp; Certifications</span>
            <Award className="h-6 w-6 text-indigo-600 dark:text-indigo-400" />
          </h1>
          <p className="mt-0.5 text-xs text-slate-500 dark:text-slate-400">
            Take official skill evaluations, complete assigned certifications, and earn verified proficiency badges.
          </p>
        </div>

        <div className="flex items-center gap-2">
          {isManagerOrAdmin && (
            <Link
              href="/manager"
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
            >
              <FileCheck2 className="h-4 w-4 text-indigo-600" />
              <span>Manager Evaluations</span>
            </Link>
          )}
          <Link
            href="/learning/tasks"
            className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
          >
            <Clock className="h-4 w-4" />
            <span>Daily Learning Tasks</span>
          </Link>
        </div>
      </div>

      {/* Metrics Row */}
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs dark:border-slate-800 dark:bg-slate-900">
          <span className="text-[11px] font-medium text-slate-500 dark:text-slate-400">Assigned Assessments</span>
          <p className="mt-1 text-3xl font-extrabold text-indigo-600 dark:text-indigo-400">
            {assignments.length}
          </p>
          <p className="mt-1 text-[10px] text-slate-500">Awaiting your completion</p>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs dark:border-slate-800 dark:bg-slate-900">
          <span className="text-[11px] font-medium text-slate-500 dark:text-slate-400">Available Catalog</span>
          <p className="mt-1 text-3xl font-extrabold text-slate-900 dark:text-white">
            {catalog.length}
          </p>
          <p className="mt-1 text-[10px] text-slate-500">Official org assessments</p>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs dark:border-slate-800 dark:bg-slate-900">
          <span className="text-[11px] font-medium text-slate-500 dark:text-slate-400">Scheduled Sessions</span>
          <p className="mt-1 text-3xl font-extrabold text-emerald-600 dark:text-emerald-400">
            {schedules.length}
          </p>
          <p className="mt-1 text-[10px] text-slate-500">Time-windowed exams</p>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs dark:border-slate-800 dark:bg-slate-900">
          <span className="text-[11px] font-medium text-slate-500 dark:text-slate-400">Verified Rule</span>
          <p className="mt-1 text-sm font-bold text-slate-800 dark:text-slate-200 flex items-center gap-1 pt-2">
            <ShieldCheck className="h-4 w-4 text-emerald-600" />
            <span>Anti-Degradation</span>
          </p>
          <p className="mt-1 text-[10px] text-slate-500">Verified levels never downgraded</p>
        </div>
      </div>

      {/* Navigation Tabs */}
      <div className="flex border-b border-slate-200 dark:border-slate-800">
        <button
          onClick={() => setActiveTab("assigned")}
          className={`flex items-center gap-1.5 border-b-2 px-4 py-2.5 text-xs font-semibold transition ${activeTab === "assigned"
              ? "border-indigo-600 text-indigo-600 dark:border-indigo-400 dark:text-indigo-400"
              : "border-transparent text-slate-500 hover:text-slate-700 dark:text-slate-400 dark:hover:text-slate-200"
            }`}
        >
          <BookOpen className="h-4 w-4" />
          <span>Assigned to Me ({assignments.length})</span>
        </button>

        <button
          onClick={() => setActiveTab("catalog")}
          className={`flex items-center gap-1.5 border-b-2 px-4 py-2.5 text-xs font-semibold transition ${activeTab === "catalog"
              ? "border-indigo-600 text-indigo-600 dark:border-indigo-400 dark:text-indigo-400"
              : "border-transparent text-slate-500 hover:text-slate-700 dark:text-slate-400 dark:hover:text-slate-200"
            }`}
        >
          <HelpCircle className="h-4 w-4" />
          <span>Assessment Catalog ({catalog.length})</span>
        </button>

        <button
          onClick={() => setActiveTab("schedules")}
          className={`flex items-center gap-1.5 border-b-2 px-4 py-2.5 text-xs font-semibold transition ${activeTab === "schedules"
              ? "border-indigo-600 text-indigo-600 dark:border-indigo-400 dark:text-indigo-400"
              : "border-transparent text-slate-500 hover:text-slate-700 dark:text-slate-400 dark:hover:text-slate-200"
            }`}
        >
          <Calendar className="h-4 w-4" />
          <span>Scheduled Windows ({schedules.length})</span>
        </button>
      </div>

      {/* Tab 1: Assigned to Me */}
      {activeTab === "assigned" && (
        <div className="space-y-4">
          {assignmentsQuery.isLoading ? (
            <p className="py-12 text-center text-xs text-slate-500">Loading your assigned assessments…</p>
          ) : assignments.length === 0 ? (
            <div className="rounded-xl border border-dashed border-slate-300 bg-white p-12 text-center text-xs dark:border-slate-800 dark:bg-slate-900">
              <CheckCircle2 className="mx-auto h-8 w-8 text-emerald-500" />
              <p className="mt-2 font-semibold text-slate-700 dark:text-slate-300">You are all caught up!</p>
              <p className="mt-1 text-slate-500">
                You have no pending required assessments. Explore the Assessment Catalog below to challenge yourself and verify additional competencies.
              </p>
              <button
                onClick={() => setActiveTab("catalog")}
                className="mt-4 inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-4 py-2 font-semibold text-white hover:bg-indigo-700"
              >
                <span>Browse Assessment Catalog</span>
              </button>
            </div>
          ) : (
            <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
              {assignments.map((asgn) => {
                const attemptsUsed = asgn.attempts_used ?? asgn.attempt_count ?? 0;
                const maxAttempts = asgn.max_attempts ?? 3;
                const attemptsLeft = maxAttempts - attemptsUsed;
                const canAttempt = attemptsLeft > 0;
                const bestScore = asgn.highest_score ?? asgn.best_score ?? null;

                return (
                  <div
                    key={asgn.id}
                    className="flex flex-col justify-between rounded-xl border border-slate-200 bg-white p-5 shadow-2xs dark:border-slate-800 dark:bg-slate-900"
                  >
                    <div className="space-y-2.5">
                      <div className="flex items-start justify-between gap-2">
                        <div>
                          <span className="rounded bg-indigo-50 px-2 py-0.5 font-mono text-[10px] font-semibold text-indigo-700 dark:bg-indigo-950/60 dark:text-indigo-300">
                            {asgn.assessment_type.toUpperCase()}
                          </span>
                          <h3 className="mt-1 text-base font-bold text-slate-900 dark:text-white">
                            {asgn.assessment_title}
                          </h3>
                        </div>

                        {asgn.is_mandatory && (
                          <span className="rounded-full bg-rose-50 border border-rose-200 px-2 py-0.5 text-[10px] font-bold text-rose-700 dark:bg-rose-950/50 dark:border-rose-900 dark:text-rose-300">
                            Mandatory
                          </span>
                        )}
                      </div>

                      <div className="grid grid-cols-2 gap-2 text-xs text-slate-600 dark:text-slate-400">
                        <div className="flex items-center gap-1.5">
                          <Timer className="h-4 w-4 text-slate-400" />
                          <span>Duration: <strong>{asgn.time_limit_minutes} mins</strong></span>
                        </div>
                        <div className="flex items-center gap-1.5">
                          <Award className="h-4 w-4 text-slate-400" />
                          <span>Passing: <strong>{asgn.passing_score_percent}%</strong></span>
                        </div>
                        <div className="flex items-center gap-1.5">
                          <RotateCcw className="h-4 w-4 text-slate-400" />
                          <span>Attempts: <strong>{attemptsUsed} / {maxAttempts}</strong></span>
                        </div>
                        {asgn.due_date && (
                          <div className="flex items-center gap-1.5">
                            <Calendar className="h-4 w-4 text-amber-500" />
                            <span>Due: <strong>{new Date(asgn.due_date).toLocaleDateString()}</strong></span>
                          </div>
                        )}
                      </div>

                      {bestScore !== null && bestScore !== undefined && (
                        <div className="rounded-md bg-slate-50 p-2 text-xs dark:bg-slate-800/40">
                          <span className="text-slate-500">Highest Score Achieved: </span>
                          <strong className="text-slate-900 dark:text-white font-mono">{bestScore}%</strong>
                        </div>
                      )}
                    </div>

                    <div className="mt-4 flex items-center justify-between border-t border-slate-100 pt-3 dark:border-slate-800">
                      <span className="text-[11px] text-slate-500">
                        {canAttempt ? `${attemptsLeft} attempt(s) remaining` : "No attempts remaining"}
                      </span>

                      <button
                        onClick={() => startAttemptMutation.mutate({ assessmentId: asgn.assessment_id, assignmentId: asgn.id })}
                        disabled={!canAttempt || startAttemptMutation.isPending}
                        className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-3.5 py-1.5 text-xs font-semibold text-white transition hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed"
                      >
                        <Play className="h-3.5 w-3.5 fill-current" />
                        <span>{startAttemptMutation.isPending ? "Starting…" : "Start Assessment"}</span>
                      </button>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      )}

      {/* Tab 2: Catalog */}
      {activeTab === "catalog" && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <span className="text-xs text-slate-500">
              Showing {filteredCatalog.length} official assessments
            </span>
          </div>

          {catalogQuery.isLoading ? (
            <p className="py-12 text-center text-xs text-slate-500">Loading assessment catalog…</p>
          ) : filteredCatalog.length === 0 ? (
            <div className="rounded-xl border border-dashed border-slate-300 bg-white p-12 text-center text-xs dark:border-slate-800 dark:bg-slate-900">
              <p className="font-semibold text-slate-700 dark:text-slate-300">No assessments found.</p>
            </div>
          ) : (
            <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
              {filteredCatalog.map((asm) => (
                <div
                  key={asm.id}
                  className="flex flex-col justify-between rounded-xl border border-slate-200 bg-white p-5 shadow-2xs dark:border-slate-800 dark:bg-slate-900"
                >
                  <div className="space-y-3">
                    <div className="flex items-start justify-between gap-2">
                      <span className="rounded bg-indigo-50 px-2 py-0.5 font-mono text-[10px] font-semibold text-indigo-700 dark:bg-indigo-950/60 dark:text-indigo-300">
                        {asm.assessment_type.toUpperCase()}
                      </span>
                      <span className="text-[10px] text-slate-500 font-mono">
                        {asm.question_count} questions
                      </span>
                    </div>

                    <div>
                      <h3 className="text-sm font-bold text-slate-900 dark:text-white line-clamp-1">
                        {asm.title}
                      </h3>
                      {asm.description && (
                        <p className="mt-1 text-xs text-slate-500 line-clamp-2">
                          {asm.description}
                        </p>
                      )}
                    </div>

                    {/* Mapped Skills Badge Strip */}
                    {asm.skills && asm.skills.length > 0 && (
                      <div className="flex flex-wrap gap-1">
                        {asm.skills.map((s) => (
                          <ProficiencyBadgeTooltip
                            key={s.id}
                            level={s.target_level}
                            skillName={s.skill_name}
                            variant="pill"
                            align="left"
                          />
                        ))}
                      </div>
                    )}

                    <div className="grid grid-cols-2 gap-2 text-[11px] text-slate-500 border-t border-slate-100 pt-2 dark:border-slate-800">
                      <div>Time Limit: <strong>{asm.time_limit_minutes}m</strong></div>
                      <div>Passing: <strong>{asm.passing_score_percent}%</strong></div>
                      <div>Format: <strong>{asm.is_auto_graded ? "Auto-graded" : "Manager Rubric"}</strong></div>
                      <div>Max Attempts: <strong>{asm.max_attempts}</strong></div>
                    </div>
                  </div>

                  <div className="mt-4 border-t border-slate-100 pt-3 dark:border-slate-800">
                    <button
                      onClick={() => startAttemptMutation.mutate({ assessmentId: asm.id })}
                      disabled={startAttemptMutation.isPending}
                      className="w-full inline-flex items-center justify-center gap-1.5 rounded-lg bg-indigo-600 px-3.5 py-2 text-xs font-semibold text-white transition hover:bg-indigo-700 disabled:opacity-50"
                    >
                      <Play className="h-3.5 w-3.5 fill-current" />
                      <span>{startAttemptMutation.isPending ? "Starting…" : "Start Attempt"}</span>
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Tab 3: Scheduled Windows */}
      {activeTab === "schedules" && (
        <div className="space-y-4">
          {schedulesQuery.isLoading ? (
            <p className="py-12 text-center text-xs text-slate-500">Loading scheduled sessions…</p>
          ) : schedules.length === 0 ? (
            <div className="rounded-xl border border-dashed border-slate-300 bg-white p-12 text-center text-xs dark:border-slate-800 dark:bg-slate-900">
              <Calendar className="mx-auto h-8 w-8 text-slate-400" />
              <p className="mt-2 font-semibold text-slate-700 dark:text-slate-300">No active scheduled windows.</p>
              <p className="mt-1 text-slate-500">
                Scheduled proctored sessions will appear here with timezone details and start/end windows.
              </p>
            </div>
          ) : (
            <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
              {schedules.map((sch) => (
                <div
                  key={sch.id}
                  className="rounded-xl border border-slate-200 bg-white p-5 shadow-2xs dark:border-slate-800 dark:bg-slate-900 space-y-3"
                >
                  <div className="flex items-start justify-between">
                    <div>
                      <span className="font-mono text-[10px] text-slate-500">{sch.schedule_uid}</span>
                      <h3 className="text-base font-bold text-slate-900 dark:text-white">{sch.title}</h3>
                      <p className="text-xs text-indigo-600 dark:text-indigo-400">{sch.assessment_title}</p>
                    </div>
                    {sch.is_proctored && (
                      <span className="rounded bg-indigo-100 px-2 py-0.5 text-[10px] font-bold text-indigo-800 dark:bg-indigo-950/60 dark:text-indigo-300">
                        Proctored
                      </span>
                    )}
                  </div>

                  <div className="rounded-lg bg-slate-50 p-3 text-xs dark:bg-slate-800/40 space-y-1">
                    <div>Start: <strong>{new Date(sch.start_time).toLocaleString()}</strong></div>
                    <div>End: <strong>{new Date(sch.end_time).toLocaleString()}</strong></div>
                    <div>Timezone: <span className="font-mono">{sch.timezone}</span></div>
                    {sch.instructions && <div className="text-slate-500 pt-1">{sch.instructions}</div>}
                  </div>

                  <div className="pt-2">
                    <button
                      onClick={() => startAttemptMutation.mutate({ assessmentId: sch.assessment_id })}
                      className="w-full inline-flex items-center justify-center gap-1.5 rounded-lg bg-indigo-600 px-3.5 py-2 text-xs font-semibold text-white hover:bg-indigo-700"
                    >
                      <Play className="h-3.5 w-3.5 fill-current" />
                      <span>Enter Assessment Session</span>
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
