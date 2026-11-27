"use client";

import Link from "next/link";
import { Suspense, useEffect, useMemo, useState } from "react";
import { useSearchParams } from "next/navigation";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api, type LearningTaskOut } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import {
  CheckCircle2,
  Clock,
  Calendar,
  Flame,
  Play,
  Pause,
  RotateCcw,
  SkipForward,
  AlertCircle,
  Sparkles,
  BookOpen,
  Code2,
  GraduationCap,
  HelpCircle,
  FileText,
} from "lucide-react";

function DailyLearningTaskQueueContent() {
  const { user } = useAuth();
  const queryClient = useQueryClient();

  const [activeTab, setActiveTab] = useState<"all" | "today" | "pending" | "completed" | "skipped">("all");
  const [completeModalTask, setCompleteModalTask] = useState<LearningTaskOut | null>(null);
  const [skipModalTask, setSkipModalTask] = useState<LearningTaskOut | null>(null);
  const [actualMinutes, setActualMinutes] = useState<number>(30);
  const [completionNotes, setCompletionNotes] = useState<string>("");
  const [skipReason, setSkipReason] = useState<string>("");
  const [actionMsg, setActionMsg] = useState<{ type: "success" | "error"; text: string } | null>(null);

  // Active Timer state for the current working task
  const [timerTaskId, setTimerTaskId] = useState<number | null>(null);
  const [timerSeconds, setTimerSeconds] = useState<number>(0);
  const [isTimerRunning, setIsTimerRunning] = useState<boolean>(false);

  // Stopwatch timer effect
  useEffect(() => {
    let interval: NodeJS.Timeout | null = null;
    if (isTimerRunning && timerTaskId !== null) {
      interval = setInterval(() => {
        setTimerSeconds((prev) => prev + 1);
      }, 1000);
    }
    return () => {
      if (interval) clearInterval(interval);
    };
  }, [isTimerRunning, timerTaskId]);

  const targetEmployeeId = user?.employee_id || undefined;

  const tasksQuery = useQuery({
    queryKey: ["learning-tasks", targetEmployeeId],
    queryFn: () => api.learning.getDailyTasks(targetEmployeeId),
    enabled: Boolean(user),
  });

  const completeMutation = useMutation({
    mutationFn: ({ taskId, payload }: { taskId: number; payload: { actual_minutes_spent?: number; notes?: string } }) =>
      api.learning.completeTask(taskId, payload),
    onSuccess: (data) => {
      setActionMsg({
        type: "success",
        text: `Task completed! +${data.task.actual_minutes_spent} minutes logged to your learning plan.`,
      });
      setCompleteModalTask(null);
      setTimerTaskId(null);
      setIsTimerRunning(false);
      setTimerSeconds(0);
      void queryClient.invalidateQueries({ queryKey: ["learning-tasks", targetEmployeeId] });
      void queryClient.invalidateQueries({ queryKey: ["learning-heatmap", targetEmployeeId] });
    },
    onError: (err) => {
      setActionMsg({
        type: "error",
        text: err instanceof Error ? err.message : "Failed to complete task",
      });
    },
  });

  const skipMutation = useMutation({
    mutationFn: ({ taskId, reason }: { taskId: number; reason?: string }) =>
      api.learning.skipTask(taskId, reason),
    onSuccess: () => {
      setActionMsg({ type: "success", text: "Task skipped." });
      setSkipModalTask(null);
      void queryClient.invalidateQueries({ queryKey: ["learning-tasks", targetEmployeeId] });
    },
    onError: (err) => {
      setActionMsg({
        type: "error",
        text: err instanceof Error ? err.message : "Failed to skip task",
      });
    },
  });

  const rescheduleMutation = useMutation({
    mutationFn: () => api.learning.rescheduleTasks({ employee_id: targetEmployeeId }),
    onSuccess: (data) => {
      setActionMsg({
        type: "success",
        text: `Successfully rescheduled ${data.rescheduled_count} pending/overdue task(s) forward!`,
      });
      void queryClient.invalidateQueries({ queryKey: ["learning-tasks", targetEmployeeId] });
    },
    onError: (err) => {
      setActionMsg({
        type: "error",
        text: err instanceof Error ? err.message : "Failed to reschedule tasks",
      });
    },
  });

  const todayStr = useMemo(() => new Date().toISOString().slice(0, 10), []);

  const tasks = useMemo(() => tasksQuery.data || [], [tasksQuery.data]);

  const overdueCount = useMemo(() => {
    return tasks.filter((t) => t.status === "pending" && t.scheduled_date < todayStr).length;
  }, [tasks, todayStr]);

  const searchParams = useSearchParams();
  const filterSkillId = searchParams?.get("skill_id") || "";

  const filteredTasks = useMemo(() => {
    let result = tasks;
    if (filterSkillId) {
      result = result.filter((t) => t.skill_id === filterSkillId);
    }
    if (activeTab === "today") {
      return result.filter((t) => t.scheduled_date === todayStr);
    }
    if (activeTab === "pending") {
      return result.filter((t) => t.status === "pending");
    }
    if (activeTab === "completed") {
      return result.filter((t) => t.status === "completed");
    }
    if (activeTab === "skipped") {
      return result.filter((t) => t.status === "skipped");
    }
    return result;
  }, [tasks, activeTab, todayStr, filterSkillId]);

  const summary = useMemo(() => {
    const totalEst = tasks.reduce((acc, t) => acc + (t.estimated_minutes || 0), 0);
    const totalActual = tasks.reduce((acc, t) => acc + (t.actual_minutes_spent || 0), 0);
    const completedCount = tasks.filter((t) => t.status === "completed").length;
    const pendingCount = tasks.filter((t) => t.status === "pending").length;
    const todayCount = tasks.filter((t) => t.scheduled_date === todayStr).length;

    return { totalEst, totalActual, completedCount, pendingCount, todayCount };
  }, [tasks, todayStr]);

  const handleStartTimer = (task: LearningTaskOut) => {
    if (timerTaskId !== task.id) {
      setTimerTaskId(task.id);
      setTimerSeconds(0);
    }
    setIsTimerRunning(true);
  };

  const handlePauseTimer = () => {
    setIsTimerRunning(false);
  };

  const handleCompleteWithTimer = (task: LearningTaskOut) => {
    setIsTimerRunning(false);
    const minutes = Math.max(1, Math.round(timerSeconds / 60) || task.estimated_minutes);
    setActualMinutes(minutes);
    setCompleteModalTask(task);
  };

  const getTaskTypeIcon = (type: string) => {
    switch (type.toLowerCase()) {
      case "reading":
        return <BookOpen className="h-3.5 w-3.5 text-blue-500" />;
      case "practice":
        return <Code2 className="h-3.5 w-3.5 text-emerald-500" />;
      case "quiz":
        return <HelpCircle className="h-3.5 w-3.5 text-purple-500" />;
      default:
        return <FileText className="h-3.5 w-3.5 text-amber-500" />;
    }
  };

  if (!user) {
    return (
      <div className="rounded-xl border border-slate-200 bg-white p-8 text-center text-sm shadow-xs dark:border-slate-800 dark:bg-slate-900">
        <p className="text-slate-700 dark:text-slate-300">Sign in to view your personalized daily learning tasks.</p>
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
      {/* Breadcrumb & Navigation Header */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <Link href="/org" className="text-xs font-medium text-indigo-600 hover:underline dark:text-indigo-400">
              ← Organization Portal
            </Link>
            <span className="text-slate-400">/</span>
            <span className="text-xs font-semibold text-slate-700 dark:text-slate-300">Daily Learning Task Queue</span>
          </div>
          <h1 className="mt-1 text-2xl font-bold text-slate-900 dark:text-white flex items-center gap-2">
            <span>Daily Learning Tasks</span>
            <Sparkles className="h-5 w-5 text-amber-500" />
          </h1>
          <p className="mt-0.5 text-xs text-slate-500 dark:text-slate-400">
            Actionable micro-learning tasks generated from your active career roadmap
          </p>
        </div>

        <div className="flex items-center gap-2">
          <Link
            href="/me"
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
          >
            <GraduationCap className="h-4 w-4 text-[#C77D57]" />
            <span>My Growth Roadmap</span>
          </Link>

          <button
            type="button"
            onClick={() => rescheduleMutation.mutate()}
            disabled={rescheduleMutation.isPending || tasks.length === 0}
            className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-3.5 py-1.5 text-xs font-semibold text-white shadow-xs hover:bg-indigo-700 disabled:opacity-50"
          >
            <RotateCcw className={`h-3.5 w-3.5 ${rescheduleMutation.isPending ? "animate-spin" : ""}`} />
            <span>{rescheduleMutation.isPending ? "Rescheduling..." : "Adaptive Reschedule"}</span>
          </button>
        </div>
      </div>

      {/* Action Notification Alert */}
      {actionMsg && (
        <div
          role="alert"
          className={`flex items-center justify-between rounded-xl border p-4 text-xs font-medium ${
            actionMsg.type === "success"
              ? "border-emerald-200 bg-emerald-50 text-emerald-900 dark:border-emerald-900/50 dark:bg-emerald-950/40 dark:text-emerald-200"
              : "border-red-200 bg-red-50 text-red-900 dark:border-red-900/50 dark:bg-red-950/40 dark:text-red-200"
          }`}
        >
          <span>{actionMsg.text}</span>
          <button
            type="button"
            onClick={() => setActionMsg(null)}
            className="text-xs font-bold opacity-70 hover:opacity-100"
          >
            ✕
          </button>
        </div>
      )}

      {/* Overdue Tasks Notice */}
      {overdueCount > 0 && (
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-amber-300 bg-amber-50/80 p-4 text-xs text-amber-900 dark:border-amber-800/60 dark:bg-amber-950/30 dark:text-amber-200">
          <div className="flex items-center gap-2">
            <AlertCircle className="h-4 w-4 text-amber-600 dark:text-amber-400 shrink-0" />
            <span>
              You have <strong>{overdueCount} overdue task(s)</strong>. Adaptive rescheduling will smoothly shift them
              forward without penalty.
            </span>
          </div>
          <button
            type="button"
            onClick={() => rescheduleMutation.mutate()}
            disabled={rescheduleMutation.isPending}
            className="rounded-lg bg-amber-600 px-3 py-1 font-semibold text-white hover:bg-amber-700 disabled:opacity-50"
          >
            Shift Overdue Forward
          </button>
        </div>
      )}

      {/* Metrics Summary Strip */}
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs dark:border-slate-800 dark:bg-slate-900">
          <span className="text-[11px] font-medium text-slate-500 dark:text-slate-400">Scheduled Today</span>
          <p className="mt-1 text-2xl font-bold text-slate-900 dark:text-white">{summary.todayCount}</p>
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs dark:border-slate-800 dark:bg-slate-900">
          <span className="text-[11px] font-medium text-slate-500 dark:text-slate-400">Pending Execution</span>
          <p className="mt-1 text-2xl font-bold text-amber-600 dark:text-amber-400">{summary.pendingCount}</p>
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs dark:border-slate-800 dark:bg-slate-900">
          <span className="text-[11px] font-medium text-slate-500 dark:text-slate-400">Completed Tasks</span>
          <p className="mt-1 text-2xl font-bold text-emerald-600 dark:text-emerald-400">{summary.completedCount}</p>
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs dark:border-slate-800 dark:bg-slate-900">
          <span className="text-[11px] font-medium text-slate-500 dark:text-slate-400">Study Time (Est / Done)</span>
          <p className="mt-1 text-2xl font-bold text-indigo-600 dark:text-indigo-400">
            {summary.totalActual}m <span className="text-sm font-normal text-slate-400">/ {summary.totalEst}m</span>
          </p>
        </div>
      </div>

      {/* Active Timer Box if timer is running or paused */}
      {timerTaskId !== null && (
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-indigo-200 bg-indigo-50/70 p-4 text-xs dark:border-indigo-900/60 dark:bg-indigo-950/40">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-indigo-600 text-white font-mono text-sm font-bold shadow-xs">
              ⏱
            </div>
            <div>
              <p className="font-semibold text-indigo-950 dark:text-indigo-200">
                Active Study Session: Task #{timerTaskId}
              </p>
              <p className="font-mono text-sm font-bold text-indigo-700 dark:text-indigo-300">
                {String(Math.floor(timerSeconds / 60)).padStart(2, "0")}:
                {String(timerSeconds % 60).padStart(2, "0")} elapsed
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            {isTimerRunning ? (
              <button
                type="button"
                onClick={handlePauseTimer}
                className="inline-flex items-center gap-1 rounded-lg border border-indigo-300 bg-white px-3 py-1.5 font-semibold text-indigo-700 hover:bg-indigo-50 dark:border-indigo-700 dark:bg-slate-800 dark:text-indigo-300"
              >
                <Pause className="h-3.5 w-3.5" />
                <span>Pause</span>
              </button>
            ) : (
              <button
                type="button"
                onClick={() => setIsTimerRunning(true)}
                className="inline-flex items-center gap-1 rounded-lg bg-indigo-600 px-3 py-1.5 font-semibold text-white hover:bg-indigo-700"
              >
                <Play className="h-3.5 w-3.5" />
                <span>Resume</span>
              </button>
            )}

            <button
              type="button"
              onClick={() => {
                const task = tasks.find((t) => t.id === timerTaskId);
                if (task) handleCompleteWithTimer(task);
              }}
              className="inline-flex items-center gap-1 rounded-lg bg-emerald-600 px-3.5 py-1.5 font-semibold text-white hover:bg-emerald-700"
            >
              <CheckCircle2 className="h-3.5 w-3.5" />
              <span>Complete Task</span>
            </button>
          </div>
        </div>
      )}

      {/* Filter Tabs */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 pb-2 dark:border-slate-800">
        <div className="flex gap-1">
          {(["all", "today", "pending", "completed", "skipped"] as const).map((tab) => (
            <button
              key={tab}
              type="button"
              onClick={() => setActiveTab(tab)}
              className={`rounded-lg px-3 py-1.5 text-xs font-semibold capitalize transition ${
                activeTab === tab
                  ? "bg-slate-900 text-white dark:bg-white dark:text-slate-900"
                  : "text-slate-600 hover:bg-slate-100 hover:text-slate-900 dark:text-slate-400 dark:hover:bg-slate-800 dark:hover:text-white"
              }`}
            >
              {tab}
            </button>
          ))}
        </div>
        <span className="text-xs text-slate-500 dark:text-slate-400">
          Showing {filteredTasks.length} of {tasks.length} task(s)
        </span>
      </div>

      {/* Task Queue Content */}
      {tasksQuery.isLoading ? (
        <p className="text-xs text-slate-500 py-8 text-center">Loading learning tasks…</p>
      ) : filteredTasks.length === 0 ? (
        <div className="rounded-xl border border-dashed border-slate-300 bg-white p-12 text-center text-xs dark:border-slate-800 dark:bg-slate-900">
          <p className="font-semibold text-slate-700 dark:text-slate-300">No tasks found for this view.</p>
          <p className="mt-1 text-slate-500">
            Generate or activate a learning roadmap in the Organization Gap Analysis view to populate daily tasks.
          </p>
          <Link
            href="/org"
            className="mt-4 inline-block rounded-lg bg-indigo-600 px-4 py-2 font-semibold text-white hover:bg-indigo-700"
          >
            Go to Organization Portal
          </Link>
        </div>
      ) : (
        <div className="space-y-3">
          {filteredTasks.map((task) => {
            const isCompleted = task.status === "completed";
            const isSkipped = task.status === "skipped";
            const isPending = task.status === "pending";
            const isToday = task.scheduled_date === todayStr;
            const isOverdue = isPending && task.scheduled_date < todayStr;
            const isTimerActiveOnThis = timerTaskId === task.id;

            return (
              <div
                key={task.id}
                className={`flex flex-col sm:flex-row sm:items-center justify-between gap-4 rounded-xl border p-4 transition shadow-2xs ${
                  isCompleted
                    ? "border-emerald-200 bg-emerald-50/30 dark:border-emerald-950/50 dark:bg-emerald-950/20"
                    : isOverdue
                    ? "border-amber-300 bg-amber-50/40 dark:border-amber-900/40 dark:bg-amber-950/20"
                    : isToday
                    ? "border-indigo-200 bg-indigo-50/30 dark:border-indigo-950/50 dark:bg-indigo-950/20"
                    : "border-slate-200 bg-white dark:border-slate-800 dark:bg-slate-900"
                }`}
              >
                {/* Left: Info & Badges */}
                <div className="space-y-1.5 max-w-2xl">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="flex items-center gap-1 rounded-md border border-slate-200 bg-slate-50 px-2 py-0.5 font-mono text-[10px] font-bold text-slate-700 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-300">
                      {getTaskTypeIcon(task.task_type)}
                      <span className="capitalize">{task.task_type}</span>
                    </span>

                    <span className="font-mono text-[10px] text-slate-500">#{task.task_uid}</span>

                    {isCompleted && (
                      <span className="rounded-full bg-emerald-100 px-2 py-0.5 text-[10px] font-bold text-emerald-800 dark:bg-emerald-950/80 dark:text-emerald-300">
                        ✓ Completed ({task.actual_minutes_spent}m)
                      </span>
                    )}

                    {isSkipped && (
                      <span className="rounded-full bg-slate-200 px-2 py-0.5 text-[10px] font-bold text-slate-700 dark:bg-slate-800 dark:text-slate-400">
                        Skipped
                      </span>
                    )}

                    {isOverdue && (
                      <span className="rounded-full bg-amber-100 px-2 py-0.5 text-[10px] font-bold text-amber-800 dark:bg-amber-950/80 dark:text-amber-300">
                        Overdue ({task.scheduled_date})
                      </span>
                    )}

                    {isToday && isPending && (
                      <span className="rounded-full bg-indigo-100 px-2 py-0.5 text-[10px] font-bold text-indigo-800 dark:bg-indigo-950/80 dark:text-indigo-300">
                        Due Today
                      </span>
                    )}
                  </div>

                  <h3 className="font-semibold text-slate-900 text-sm dark:text-white">{task.title}</h3>

                  {task.description && (
                    <p className="text-xs text-slate-600 dark:text-slate-400 line-clamp-2">{task.description}</p>
                  )}

                  <div className="flex flex-wrap items-center gap-4 pt-1 text-[11px] text-slate-500 dark:text-slate-400">
                    <span className="flex items-center gap-1 font-mono">
                      <Clock className="h-3 w-3" /> Est: {task.estimated_minutes} mins
                    </span>
                    <span className="flex items-center gap-1">
                      <Calendar className="h-3 w-3" /> Scheduled: {task.scheduled_date}
                    </span>
                    <span className="font-mono">Skill ID: {task.skill_id}</span>
                  </div>
                </div>

                {/* Right: Actions */}
                <div className="flex sm:flex-col items-center sm:items-end justify-between sm:justify-center gap-2 shrink-0">
                  {isPending && (
                    <div className="flex items-center gap-1.5 flex-wrap">
                      {!isTimerActiveOnThis ? (
                        <button
                          type="button"
                          onClick={() => handleStartTimer(task)}
                          className="inline-flex items-center gap-1 rounded-lg border border-slate-300 bg-white px-2.5 py-1 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
                        >
                          <Play className="h-3 w-3 text-indigo-600" />
                          <span>Start Timer</span>
                        </button>
                      ) : (
                        <button
                          type="button"
                          onClick={() => handleCompleteWithTimer(task)}
                          className="inline-flex items-center gap-1 rounded-lg bg-indigo-600 px-2.5 py-1 text-xs font-semibold text-white hover:bg-indigo-700"
                        >
                          <span>Log {Math.max(1, Math.round(timerSeconds / 60))}m</span>
                        </button>
                      )}

                      <button
                        type="button"
                        onClick={() => {
                          setActualMinutes(task.estimated_minutes);
                          setCompleteModalTask(task);
                        }}
                        className="inline-flex items-center gap-1 rounded-lg bg-emerald-600 px-2.5 py-1 text-xs font-semibold text-white hover:bg-emerald-700"
                      >
                        <CheckCircle2 className="h-3 w-3" />
                        <span>Complete</span>
                      </button>

                      <button
                        type="button"
                        onClick={() => setSkipModalTask(task)}
                        className="inline-flex items-center gap-1 rounded-lg border border-slate-300 px-2 py-1 text-xs font-medium text-slate-600 hover:bg-slate-100 dark:border-slate-700 dark:text-slate-400 dark:hover:bg-slate-800"
                      >
                        <SkipForward className="h-3 w-3" />
                        <span>Skip</span>
                      </button>
                    </div>
                  )}

                  {isCompleted && (
                    <span className="text-xs font-medium text-emerald-700 dark:text-emerald-400">
                      ✓ Logged {task.actual_minutes_spent} mins
                    </span>
                  )}

                  {isSkipped && (
                    <span className="text-xs text-slate-400">
                      Skipped
                    </span>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* Completion Modal */}
      {completeModalTask && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/50 backdrop-blur-xs p-4">
          <div className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-6 shadow-2xl dark:border-slate-800 dark:bg-slate-900">
            <h3 className="text-base font-bold text-slate-900 dark:text-white">Complete Learning Task</h3>
            <p className="mt-1 text-xs text-slate-600 dark:text-slate-400">{completeModalTask.title}</p>

            <form
              onSubmit={(e) => {
                e.preventDefault();
                completeMutation.mutate({
                  taskId: completeModalTask.id,
                  payload: {
                    actual_minutes_spent: actualMinutes,
                    notes: completionNotes || undefined,
                  },
                });
              }}
              className="mt-4 space-y-3 text-xs"
            >
              <div>
                <label className="block font-semibold text-slate-700 dark:text-slate-300">
                  Actual Study Minutes Spent:
                </label>
                <input
                  type="number"
                  min={1}
                  max={480}
                  required
                  value={actualMinutes}
                  onChange={(e) => setActualMinutes(Number(e.target.value))}
                  className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-slate-900 dark:border-slate-700 dark:bg-slate-800 dark:text-white"
                />
              </div>

              <div>
                <label className="block font-semibold text-slate-700 dark:text-slate-300">
                  Learner Reflection / Notes (optional):
                </label>
                <textarea
                  rows={3}
                  placeholder="Key concepts grasped, challenges overcome, or lab deliverable summary..."
                  value={completionNotes}
                  onChange={(e) => setCompletionNotes(e.target.value)}
                  className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-slate-900 dark:border-slate-700 dark:bg-slate-800 dark:text-white"
                />
              </div>

              <div className="mt-5 flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setCompleteModalTask(null)}
                  className="rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:text-slate-300"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={completeMutation.isPending}
                  className="rounded-lg bg-emerald-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-emerald-700 disabled:opacity-50"
                >
                  {completeMutation.isPending ? "Logging..." : "Confirm & Log Progress"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Skip Modal */}
      {skipModalTask && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/50 backdrop-blur-xs p-4">
          <div className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-6 shadow-2xl dark:border-slate-800 dark:bg-slate-900">
            <h3 className="text-base font-bold text-slate-900 dark:text-white">Skip Task</h3>
            <p className="mt-1 text-xs text-slate-600 dark:text-slate-400">{skipModalTask.title}</p>

            <form
              onSubmit={(e) => {
                e.preventDefault();
                skipMutation.mutate({
                  taskId: skipModalTask.id,
                  reason: skipReason || undefined,
                });
              }}
              className="mt-4 space-y-3 text-xs"
            >
              <div>
                <label className="block font-semibold text-slate-700 dark:text-slate-300">
                  Reason for Skipping (optional):
                </label>
                <input
                  type="text"
                  placeholder="e.g. Already mastered concept, rescheduled by manager..."
                  value={skipReason}
                  onChange={(e) => setSkipReason(e.target.value)}
                  className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-slate-900 dark:border-slate-700 dark:bg-slate-800 dark:text-white"
                />
              </div>

              <div className="mt-5 flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setSkipModalTask(null)}
                  className="rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:text-slate-300"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={skipMutation.isPending}
                  className="rounded-lg bg-slate-800 px-4 py-1.5 text-xs font-semibold text-white hover:bg-slate-900 disabled:opacity-50 dark:bg-slate-700"
                >
                  {skipMutation.isPending ? "Skipping..." : "Confirm Skip"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

export default function DailyLearningTaskQueuePage() {
  return (
    <Suspense fallback={<div className="p-8 text-center text-xs text-slate-500">Loading daily learning tasks…</div>}>
      <DailyLearningTaskQueueContent />
    </Suspense>
  );
}
