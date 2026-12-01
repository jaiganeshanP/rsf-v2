"use client";

import { useState } from "react";
import Link from "next/link";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
  AlertTriangle,
  Calendar,
  CheckCircle2,
  ChevronDown,
  ChevronRight,
  Clock,
  LayoutGrid,
  LayoutList,
  Play,
  Send,
  ShieldCheck,
} from "lucide-react";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { Card, CollapsibleCard } from "@/components/ui/Card";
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
  const [cardLayout, setCardLayout] = useState<"grid" | "list">("grid");
  const [expandedTaskIds, setExpandedTaskIds] = useState<Record<number, boolean>>({});

  const toggleTaskDetails = (taskId: number) => {
    setExpandedTaskIds((prev) => ({ ...prev, [taskId]: !prev[taskId] }));
  };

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
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 space-y-6">
      {/* Header & Breadcrumb */}
      <div>
        <div className="flex items-center gap-2 text-xs font-medium text-[var(--rsf-text-secondary)]">
          <Link href="/me" className="hover:text-[var(--rsf-accent-text)] transition-colors">My Dashboard</Link>
          <ChevronRight className="h-3 w-3" />
          <span className="text-[var(--rsf-text-primary)] font-semibold">My Learning</span>
        </div>
        <div className="mt-2 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h1 className="text-2xl font-bold tracking-tight text-[var(--rsf-text-primary)]">
              My Learning Workspace
            </h1>
            <p className="text-sm text-[var(--rsf-text-secondary)]">
              Manage your assigned development tasks, active study modules, and submit completion deliverables.
            </p>
          </div>
          <div className="inline-flex items-center gap-1 self-start rounded-xl border border-[var(--rsf-border)] bg-[var(--rsf-card)] p-1 shadow-2xs">
            <button
              type="button"
              onClick={() => setCardLayout("grid")}
              className={`inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1 text-xs font-semibold transition cursor-pointer ${
                cardLayout === "grid"
                  ? "bg-[var(--rsf-accent)] text-[var(--rsf-accent-fg)]"
                  : "text-[var(--rsf-text-secondary)] hover:bg-[var(--rsf-accent-soft)]"
              }`}
            >
              <LayoutGrid className="h-3.5 w-3.5" />
              <span>Flex Grid</span>
            </button>
            <button
              type="button"
              onClick={() => setCardLayout("list")}
              className={`inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1 text-xs font-semibold transition cursor-pointer ${
                cardLayout === "list"
                  ? "bg-[var(--rsf-accent)] text-[var(--rsf-accent-fg)]"
                  : "text-[var(--rsf-text-secondary)] hover:bg-[var(--rsf-accent-soft)]"
              }`}
            >
              <LayoutList className="h-3.5 w-3.5" />
              <span>List</span>
            </button>
          </div>
        </div>
      </div>

      {/* Collapsible Mandatory Governance Invariant Alert */}
      <CollapsibleCard
        title="Proficiency Integrity Rule: Learning Tasks vs Validated Capability"
        subtitle="Click to expand or collapse governance policy details"
        icon={<ShieldCheck className="h-4 w-4" />}
        density="compact"
        defaultExpanded={false}
        className="border-indigo-200/80 dark:border-indigo-900/60"
      >
        <p className="text-xs leading-relaxed text-[var(--rsf-text-secondary)]">
          Completing learning tasks demonstrates active development, but does <strong>not</strong> automatically grant validated proficiency or change gap calculations. To advance your validated level, submit a <em>Project Proficiency Increase Request</em> backed by production deliverables for manager approval.
        </p>
      </CollapsibleCard>

      {/* Tab Selectors */}
      <div className="flex flex-wrap items-center gap-2 border-b border-[var(--rsf-border)] pb-3">
        <button
          onClick={() => setTab("all")}
          className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition cursor-pointer ${
            tab === "all"
              ? "bg-indigo-600 text-white shadow-sm"
              : "text-[var(--rsf-text-secondary)] hover:bg-[var(--rsf-surface-elevated)]"
          }`}
        >
          All Tasks ({allTasks.length})
        </button>
        <button
          onClick={() => setTab("today")}
          className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition cursor-pointer ${
            tab === "today"
              ? "bg-indigo-600 text-white shadow-sm"
              : "text-[var(--rsf-text-secondary)] hover:bg-[var(--rsf-surface-elevated)]"
          }`}
        >
          Due Today
        </button>
        <button
          onClick={() => setTab("overdue")}
          className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold transition cursor-pointer ${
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
          className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition cursor-pointer ${
            tab === "submitted"
              ? "bg-indigo-600 text-white shadow-sm"
              : "text-[var(--rsf-text-secondary)] hover:bg-[var(--rsf-surface-elevated)]"
          }`}
        >
          Awaiting Review
        </button>
        <button
          onClick={() => setTab("completed")}
          className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition cursor-pointer ${
            tab === "completed"
              ? "bg-indigo-600 text-white shadow-sm"
              : "text-[var(--rsf-text-secondary)] hover:bg-[var(--rsf-surface-elevated)]"
          }`}
        >
          Completed
        </button>
      </div>

      {errorMsg && (
        <div className="rounded-lg bg-rose-50 p-3 text-xs text-rose-700 dark:bg-rose-950/40 dark:text-rose-300">
          {errorMsg}
        </div>
      )}

      {/* Flexible Task Cards */}
      {filteredTasks.length === 0 ? (
        <Card className="border-dashed p-12 text-center">
          <CheckCircle2 className="mx-auto h-8 w-8 text-emerald-500" />
          <p className="mt-2 text-sm font-semibold text-[var(--rsf-text-primary)]">No tasks in this category</p>
          <p className="text-xs text-[var(--rsf-text-secondary)]">
            You are all caught up! Browse your complete learning catalog or request new assignments.
          </p>
        </Card>
      ) : (
        <div
          className={
            cardLayout === "grid"
              ? "grid gap-4 grid-cols-[repeat(auto-fit,minmax(min(100%,22rem),1fr))]"
              : "space-y-4"
          }
        >
          {filteredTasks.map((task) => {
            const isSubmittingThis = submittingTaskId === task.id;
            const isExpanded = Boolean(expandedTaskIds[task.id]) || isSubmittingThis;

            return (
              <Card
                key={task.id}
                interactive={!isSubmittingThis}
                className={`flex flex-col justify-between ${
                  task.is_overdue
                    ? "border-rose-300 dark:border-rose-900/60"
                    : ""
                }`}
              >
                <div>
                  <div className="flex flex-wrap items-start justify-between gap-3">
                    <div className="min-w-0 flex-1 space-y-1.5">
                      <div className="flex flex-wrap items-center gap-1.5">
                        <span className="font-mono text-xs font-bold text-[var(--rsf-accent-text)]">
                          {task.skill_id}
                        </span>
                        <span className="rounded-full bg-[var(--rsf-surface-elevated)] px-2 py-0.5 text-[11px] font-medium text-[var(--rsf-text-secondary)]">
                          {task.skill_name}
                        </span>
                        <span
                          className={`rounded-full px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider ${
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
                          <span className="inline-flex items-center gap-1 rounded-full bg-rose-600 px-2 py-0.5 text-[10px] font-bold text-white">
                            <AlertTriangle className="h-3 w-3" />
                            {task.days_overdue ? `${task.days_overdue}d Overdue` : "Overdue"}
                            {task.escalation_tier && ` (${task.escalation_tier})`}
                          </span>
                        )}
                      </div>

                      <h3 className="text-base font-bold text-[var(--rsf-text-primary)] leading-snug">
                        {task.title}
                      </h3>
                    </div>

                    <button
                      type="button"
                      onClick={() => toggleTaskDetails(task.id)}
                      aria-expanded={isExpanded}
                      aria-label={isExpanded ? `Collapse ${task.title}` : `Expand ${task.title}`}
                      className="inline-flex items-center gap-1 rounded-lg border border-[var(--rsf-border)] px-2 py-1 text-[11px] font-semibold text-[var(--rsf-text-secondary)] hover:border-[var(--rsf-accent-border)] hover:text-[var(--rsf-text-primary)] transition cursor-pointer shrink-0"
                    >
                      <span>{isExpanded ? "Less" : "Details"}</span>
                      <ChevronDown className={`h-3.5 w-3.5 transition-transform duration-200 ${isExpanded ? "rotate-180" : ""}`} />
                    </button>
                  </div>

                  {/* Interactive Progress Bar */}
                  <div className="mt-3 flex items-center gap-2">
                    <div className="h-1.5 flex-1 overflow-hidden rounded-full bg-[var(--rsf-surface-elevated)]">
                      <div
                        className="h-full rounded-full bg-[var(--rsf-accent)] transition-all duration-300"
                        style={{ width: `${Math.min(100, Math.max(0, task.progress_percent || (task.status === "completed" ? 100 : 0)))}%` }}
                      />
                    </div>
                    <span className="font-mono text-[10px] font-semibold text-[var(--rsf-text-secondary)]">
                      {task.progress_percent || (task.status === "completed" ? 100 : 0)}%
                    </span>
                  </div>

                  {/* Collapsible Details */}
                  <div
                    className={`grid transition-[grid-template-rows,opacity] duration-200 ease-out motion-reduce:transition-none ${
                      isExpanded ? "grid-rows-[1fr] opacity-100" : "grid-rows-[0fr] opacity-0 pointer-events-none"
                    }`}
                  >
                    <div className="overflow-hidden">
                      <div className="pt-3 space-y-2 text-xs text-[var(--rsf-text-secondary)]">
                        {task.description && <p className="leading-relaxed">{task.description}</p>}
                        <div className="flex flex-wrap items-center gap-3 text-[11px]">
                          <span className="inline-flex items-center gap-1">
                            <Calendar className="h-3.5 w-3.5" />
                            Due: {task.due_date ? new Date(task.due_date).toLocaleDateString() : "Flexible"}
                          </span>
                          <span className="inline-flex items-center gap-1">
                            <Clock className="h-3.5 w-3.5" />
                            Est: {task.estimated_minutes || 60}m
                          </span>
                          <span>
                            Assigned by: <strong className="text-[var(--rsf-text-primary)]">{task.assigned_by || "Assigned Manager"}</strong>
                          </span>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Footer Actions */}
                <div className="mt-4 flex flex-wrap items-center justify-between gap-2 border-t border-[var(--rsf-border)]/60 pt-3">
                  <span className="inline-flex items-center gap-1 text-[11px] text-[var(--rsf-text-secondary)]">
                    <Clock className="h-3.5 w-3.5" />
                    {task.due_date ? new Date(task.due_date).toLocaleDateString() : "Flexible"} · {task.estimated_minutes || 60}m
                  </span>

                  <div className="flex flex-wrap items-center gap-2 shrink-0">
                    {task.status === "assigned" && (
                      <button
                        onClick={() => startMutation.mutate(task.id)}
                        disabled={startMutation.isPending}
                        className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white shadow-sm hover:bg-indigo-700 disabled:opacity-50 cursor-pointer"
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
                        className="inline-flex items-center gap-1.5 rounded-lg bg-emerald-600 px-3 py-1.5 text-xs font-semibold text-white shadow-sm hover:bg-emerald-700 cursor-pointer"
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

                {/* Inline Submission Drawer */}
                {isSubmittingThis && (
                  <div className="mt-4 rounded-xl border border-indigo-200 bg-indigo-50/50 p-4 dark:border-indigo-900/60 dark:bg-zinc-800/80">
                    <h4 className="text-xs font-bold text-indigo-900 dark:text-indigo-200">
                      Submit Evidence & Learning Notes
                    </h4>
                    <p className="mt-0.5 text-[11px] text-slate-500 dark:text-zinc-400">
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
                      <div className="flex flex-wrap items-center gap-4">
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
                            className="rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white shadow-sm hover:bg-indigo-700 disabled:opacity-50 cursor-pointer"
                          >
                            Confirm Submission
                          </button>
                          <button
                            onClick={() => setSubmittingTaskId(null)}
                            className="rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-slate-600 hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-900 dark:text-zinc-300 cursor-pointer"
                          >
                            Cancel
                          </button>
                        </div>
                      </div>
                    </div>
                  </div>
                )}
              </Card>
            );
          })}
        </div>
      )}

      {/* Synchronized Educational Reels from Pixel Courses API */}
      <div className="mt-6">
        <EducationalReelsCard title="Educational Micro-Learning Reels" />
      </div>
    </div>
  );
}

