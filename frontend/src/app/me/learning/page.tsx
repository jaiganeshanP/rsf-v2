"use client";

import { useState } from "react";
import Link from "next/link";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
  AlertTriangle,
  ArrowRight,
  Calendar,
  CheckCircle2,
  ChevronRight,
  Clock,
  ExternalLink,
  Info,
  ListTodo,
  Play,
  Send,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
} from "lucide-react";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { EducationalReelsCard } from "@/components/learning/EducationalReelsCard";

interface TaskItem {
  id: number;
  skill_id: string;
  skill_name: string;
  title: string;
  description?: string;
  task_type: string;
  priority: string;
  status: "assigned" | "in_progress" | "submitted" | "completed" | "overdue";
  progress_percent: number;
  assigned_by: string;
  due_date: string;
  is_overdue: boolean;
  days_overdue?: number;
  escalation_tier?: string;
  estimated_minutes?: number;
  actual_minutes_spent?: number;
  review_status?: string;
}

export default function MyLearningPage() {
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const [tab, setTab] = useState<"all" | "today" | "overdue" | "submitted" | "completed">("all");
  const [submittingTaskId, setSubmittingTaskId] = useState<number | null>(null);
  const [evidenceNotes, setEvidenceNotes] = useState("");
  const [minutesSpent, setMinutesSpent] = useState<number>(30);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const { data: tasksData, isLoading: tasksLoading } = useQuery({
    queryKey: ["me-learning-tasks"],
    queryFn: () => api.me.getLearningTasks(),
    enabled: Boolean(user?.employee_id),
  });

  const { data: overdueData } = useQuery({
    queryKey: ["me-learning-overdue"],
    queryFn: () => api.me.getOverdueTasks(),
    enabled: Boolean(user?.employee_id),
  });

  const startMutation = useMutation({
    mutationFn: (taskId: number) => api.me.startTask(taskId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["me-learning-tasks"] });
      queryClient.invalidateQueries({ queryKey: ["me-learning-overdue"] });
    },
    onError: (err: any) => {
      setErrorMsg(err.message || "Failed to start task");
    },
  });

  const submitMutation = useMutation({
    mutationFn: ({ taskId, notes, actual_minutes }: { taskId: number; notes: string; actual_minutes: number }) =>
      api.me.submitTask(taskId, { notes, actual_minutes_spent: actual_minutes }),
    onSuccess: () => {
      setSubmittingTaskId(null);
      setEvidenceNotes("");
      setErrorMsg(null);
      queryClient.invalidateQueries({ queryKey: ["me-learning-tasks"] });
      queryClient.invalidateQueries({ queryKey: ["me-learning-overdue"] });
    },
    onError: (err: any) => {
      setErrorMsg(err.message || "Failed to submit task evidence");
    },
  });

  if (tasksLoading) {
    return (
      <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6">
        <div className="flex h-64 items-center justify-center">
          <div className="h-8 w-8 animate-spin rounded-full border-4 border-indigo-600 border-t-transparent" />
        </div>
      </div>
    );
  }

  const allTasks: TaskItem[] = tasksData?.tasks || [];
  const overdueCount = overdueData?.total_overdue || allTasks.filter((t) => t.is_overdue).length;

  const filteredTasks = allTasks.filter((t) => {
    if (tab === "today") {
      const today = new Date().toISOString().split("T")[0];
      return t.due_date && t.due_date.startsWith(today);
    }
    if (tab === "overdue") return t.is_overdue || t.status === "overdue";
    if (tab === "submitted") return t.status === "submitted" || t.review_status === "awaiting_review";
    if (tab === "completed") return t.status === "completed";
    return true;
  });

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6">
      {/* Header & Breadcrumb */}
      <div className="mb-6">
        <div className="flex items-center gap-2 text-xs font-medium text-slate-500">
          <Link href="/me" className="hover:text-indigo-600">My Dashboard</Link>
          <ChevronRight className="h-3 w-3" />
          <span className="text-[#F3F4F6]">My Learning</span>
        </div>
        <div className="mt-2 flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h1 className="text-2xl font-bold tracking-tight text-[#F3F4F6]">
              My Learning Workspace
            </h1>
            <p className="text-sm text-[#9CA3AF]">
              Manage your assigned development tasks, active study modules, and submit completion deliverables.
            </p>
          </div>
        </div>
      </div>

      {/* Mandatory Governance Invariant Alert */}
      <div className="mb-6 rounded-xl border border-indigo-200 bg-gradient-to-r from-indigo-50 to-blue-50 p-4 dark:border-indigo-900/60 dark:from-indigo-950/30 dark:to-blue-950/20">
        <div className="flex items-start gap-3">
          <ShieldCheck className="h-5 w-5 text-indigo-600 dark:text-indigo-400 shrink-0 mt-0.5" />
          <div>
            <h2 className="text-sm font-semibold text-indigo-950 dark:text-indigo-100">
              Proficiency Integrity Rule: Learning Tasks vs Validated Capability
            </h2>
            <p className="mt-0.5 text-xs text-indigo-800 dark:text-indigo-300">
              Completing learning tasks demonstrates active development, but does <strong>not</strong> automatically grant validated proficiency or change gap calculations. To advance your validated level, submit a <em>Project Proficiency Increase Request</em> backed by production deliverables for manager approval.
            </p>
          </div>
        </div>
      </div>

      {/* Tab Selectors */}
      <div className="mb-6 flex flex-wrap items-center gap-2 border-b border-slate-200 pb-3 dark:border-zinc-800">
        <button
          onClick={() => setTab("all")}
          className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
            tab === "all"
              ? "bg-indigo-600 text-white shadow-sm"
              : "text-slate-600 hover:bg-slate-100 dark:text-zinc-400 dark:hover:bg-zinc-800"
          }`}
        >
          All Tasks ({allTasks.length})
        </button>
        <button
          onClick={() => setTab("today")}
          className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
            tab === "today"
              ? "bg-indigo-600 text-white shadow-sm"
              : "text-slate-600 hover:bg-slate-100 dark:text-zinc-400 dark:hover:bg-zinc-800"
          }`}
        >
          Due Today
        </button>
        <button
          onClick={() => setTab("overdue")}
          className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
            tab === "overdue"
              ? "bg-rose-600 text-white shadow-sm"
              : "text-rose-600 hover:bg-rose-50 dark:text-rose-400 dark:hover:bg-rose-950/40"
          }`}
        >
          <AlertTriangle className="h-3.5 w-3.5" />
          Overdue ({overdueCount})
        </button>
        <button
          onClick={() => setTab("submitted")}
          className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
            tab === "submitted"
              ? "bg-indigo-600 text-white shadow-sm"
              : "text-slate-600 hover:bg-slate-100 dark:text-zinc-400 dark:hover:bg-zinc-800"
          }`}
        >
          Awaiting Review
        </button>
        <button
          onClick={() => setTab("completed")}
          className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
            tab === "completed"
              ? "bg-indigo-600 text-white shadow-sm"
              : "text-slate-600 hover:bg-slate-100 dark:text-zinc-400 dark:hover:bg-zinc-800"
          }`}
        >
          Completed
        </button>
      </div>

      {errorMsg && (
        <div className="mb-4 rounded-lg bg-rose-50 p-3 text-xs text-rose-700 dark:bg-rose-950/40 dark:text-rose-300">
          {errorMsg}
        </div>
      )}

      {/* Task List */}
      <div className="space-y-4">
        {filteredTasks.length === 0 ? (
          <div className="rounded-xl border border-dashed border-slate-200 bg-white p-12 text-center dark:border-zinc-800 dark:bg-zinc-900">
            <CheckCircle2 className="mx-auto h-8 w-8 text-emerald-500" />
            <p className="mt-2 text-sm font-semibold text-[#F3F4F6]">No tasks in this category</p>
            <p className="text-xs text-slate-500">You are all caught up! Browse your complete learning catalog or request new assignments.</p>
          </div>
        ) : (
          filteredTasks.map((task) => {
            const isSubmittingThis = submittingTaskId === task.id;

            return (
              <div
                key={task.id}
                className={`rounded-xl border bg-white p-5 shadow-sm transition dark:bg-zinc-900 ${
                  task.is_overdue
                    ? "border-rose-300 bg-rose-50/20 dark:border-rose-900/50"
                    : "border-white/10"
                }`}
              >
                <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                  <div className="space-y-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="font-mono text-xs font-bold text-indigo-600 dark:text-indigo-400">
                        {task.skill_id}
                      </span>
                      <span className="rounded bg-slate-100 px-2 py-0.5 text-xs font-medium text-slate-600 dark:bg-zinc-800 dark:text-zinc-300">
                        {task.skill_name}
                      </span>
                      <span
                        className={`rounded px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider ${
                          task.priority === "critical"
                            ? "bg-rose-100 text-rose-800 dark:bg-rose-950 dark:text-rose-300"
                            : task.priority === "high"
                            ? "bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-300"
                            : "bg-blue-100 text-blue-800 dark:bg-blue-950 dark:text-blue-300"
                        }`}
                      >
                        {task.priority || "Normal"}
                      </span>
                      {task.is_overdue && (
                        <span className="inline-flex items-center gap-1 rounded bg-rose-600 px-2 py-0.5 text-[10px] font-bold text-white">
                          <AlertTriangle className="h-3 w-3" />
                          {task.days_overdue ? `${task.days_overdue}d Overdue` : "Overdue"}
                          {task.escalation_tier && ` (${task.escalation_tier})`}
                        </span>
                      )}
                    </div>
                    <h3 className="text-base font-bold text-[#F3F4F6]">
                      {task.title}
                    </h3>
                    {task.description && (
                      <p className="text-xs text-[#9CA3AF] max-w-2xl">
                        {task.description}
                      </p>
                    )}
                  </div>

                  {/* Actions */}
                  <div className="flex items-center gap-2 shrink-0">
                    {task.status === "assigned" && (
                      <button
                        onClick={() => startMutation.mutate(task.id)}
                        disabled={startMutation.isPending}
                        className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white shadow-sm hover:bg-indigo-700 disabled:opacity-50"
                      >
                        <Play className="h-3.5 w-3.5" />
                        Start Task
                      </button>
                    )}

                    {task.status === "in_progress" && !isSubmittingThis && (
                      <button
                        onClick={() => {
                          setSubmittingTaskId(task.id);
                          setEvidenceNotes("");
                        }}
                        className="inline-flex items-center gap-1.5 rounded-lg bg-emerald-600 px-3 py-1.5 text-xs font-semibold text-white shadow-sm hover:bg-emerald-700"
                      >
                        <Send className="h-3.5 w-3.5" />
                        Submit Deliverable
                      </button>
                    )}

                    {task.status === "submitted" && (
                      <span className="inline-flex items-center gap-1 rounded-full bg-amber-50 px-2.5 py-1 text-xs font-semibold text-amber-700 dark:bg-amber-950/50 dark:text-amber-400">
                        <Clock className="h-3.5 w-3.5" />
                        Under Manager Review
                      </span>
                    )}

                    {task.status === "completed" && (
                      <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-2.5 py-1 text-xs font-semibold text-emerald-700 dark:bg-emerald-950/50 dark:text-emerald-400">
                        <CheckCircle2 className="h-3.5 w-3.5" />
                        Activity Completed
                      </span>
                    )}
                  </div>
                </div>

                {/* Due Date & Assignee Footer */}
                <div className="mt-4 flex flex-wrap items-center justify-between gap-2 border-t border-slate-100 pt-3 text-xs text-slate-500 dark:border-zinc-800 dark:text-zinc-400">
                  <div className="flex items-center gap-4">
                    <span className="flex items-center gap-1">
                      <Calendar className="h-3.5 w-3.5 text-slate-400" />
                      Due: {task.due_date ? new Date(task.due_date).toLocaleDateString() : "Flexible"}
                    </span>
                    <span className="flex items-center gap-1">
                      <Clock className="h-3.5 w-3.5 text-slate-400" />
                      Est. Time: {task.estimated_minutes || 60}m
                    </span>
                  </div>
                  <div>
                    Assigned by: <span className="font-medium text-slate-700 dark:text-zinc-300">{task.assigned_by || "Assigned Manager"}</span>
                  </div>
                </div>

                {/* Inline Submission Drawer */}
                {isSubmittingThis && (
                  <div className="mt-4 rounded-lg border border-indigo-200 bg-indigo-50/50 p-4 dark:border-indigo-900/60 dark:bg-zinc-800/80">
                    <h4 className="text-xs font-bold text-indigo-900 dark:text-indigo-200">
                      Submit Evidence & Learning Notes
                    </h4>
                    <p className="mt-0.5 text-[11px] text-slate-500">
                      Provide a brief summary of what you implemented, links to your PR or exercise notes, and actual time spent.
                    </p>
                    <div className="mt-3 space-y-3">
                      <div>
                        <label className="text-xs font-medium text-slate-700 dark:text-zinc-300">Deliverable Notes / Repository Link</label>
                        <textarea
                          rows={3}
                          value={evidenceNotes}
                          onChange={(e) => setEvidenceNotes(e.target.value)}
                          placeholder="Completed the guided unit test suite and refactored module in staging repo..."
                          className="mt-1 w-full rounded-lg border border-slate-200 bg-white p-2 text-xs text-slate-900 focus:border-indigo-500 focus:outline-none dark:border-zinc-700 dark:bg-zinc-900 dark:text-zinc-100"
                        />
                      </div>
                      <div className="flex items-center gap-4">
                        <div>
                          <label className="text-xs font-medium text-slate-700 dark:text-zinc-300">Actual Minutes Spent</label>
                          <input
                            type="number"
                            value={minutesSpent}
                            onChange={(e) => setMinutesSpent(Number(e.target.value))}
                            className="mt-1 w-24 rounded-lg border border-slate-200 bg-white p-1.5 text-xs text-slate-900 focus:border-indigo-500 focus:outline-none dark:border-zinc-700 dark:bg-zinc-900 dark:text-zinc-100"
                          />
                        </div>
                        <div className="flex items-center gap-2 pt-5">
                          <button
                            onClick={() =>
                              submitMutation.mutate({
                                taskId: task.id,
                                notes: evidenceNotes,
                                actual_minutes: minutesSpent,
                              })
                            }
                            disabled={!evidenceNotes.trim() || submitMutation.isPending}
                            className="rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white shadow-sm hover:bg-indigo-700 disabled:opacity-50"
                          >
                            Confirm Submission
                          </button>
                          <button
                            onClick={() => setSubmittingTaskId(null)}
                            className="rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-slate-600 hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-900 dark:text-zinc-300"
                          >
                            Cancel
                          </button>
                        </div>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            );
          })
        )}
      </div>

      {/* Synchronized Educational Reels from Pixel Courses API */}
      <div className="mt-10">
        <EducationalReelsCard title="Educational Micro-Learning Reels" />
      </div>
    </div>
  );
}

