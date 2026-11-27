"use client";

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useCallback, useEffect, useState, useMemo } from "react";
import { useQuery, useMutation } from "@tanstack/react-query";
import { api, type AssessmentQuestionStudentOut } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import {
  AlertTriangle,
  ArrowLeft,
  ArrowRight,
  CheckCircle2,
  Clock,
  Send,
  ShieldAlert,
} from "lucide-react";

export default function AssessmentRunnerPage() {
  const params = useParams<{ attemptUid: string }>();
  const router = useRouter();
  const { user } = useAuth();
  const attemptUid = params?.attemptUid || "";

  const [currentIndex, setCurrentIndex] = useState<number>(0);
  const [answers, setAnswers] = useState<Record<number, string | string[]>>({});
  const [showConfirmModal, setShowConfirmModal] = useState<boolean>(false);
  const [timeRemainingSeconds, setTimeRemainingSeconds] = useState<number | null>(null);

  // Load Attempt Details
  const attemptQuery = useQuery({
    queryKey: ["assessment-attempt", attemptUid],
    queryFn: () => api.assessments.getAttempt(attemptUid),
    enabled: Boolean(attemptUid && user),
    refetchOnWindowFocus: false,
  });

  const attempt = attemptQuery.data;

  // Submit Mutation
  const submitMutation = useMutation({
    mutationFn: async () => {
      const formattedAnswers = Object.entries(answers).map(([qid, ans]) => ({
        question_id: Number(qid),
        answer: ans,
      }));
      return api.assessments.submitAttempt(attemptUid, formattedAnswers);
    },
    onSuccess: () => {
      router.push(`/assessments/${attemptUid}/result`);
    },
  });

  const handleAutoSubmit = useCallback(() => {
    if (submitMutation.isPending) return;
    submitMutation.mutate();
  }, [submitMutation]);

  // Initialize saved answers if any
  useEffect(() => {
    if (attempt?.answers) {
      const initial: Record<number, string | string[]> = {};
      Object.entries(attempt.answers).forEach(([qid, val]) => {
        initial[Number(qid)] = val as string | string[];
      });
      setAnswers((prev) => ({ ...initial, ...prev }));
    }
  }, [attempt?.answers]);

  // If already completed or submitted, redirect to result
  useEffect(() => {
    if (attempt && attempt.status !== "IN_PROGRESS" && attempt.status !== "NOT_STARTED") {
      router.replace(`/assessments/${attemptUid}/result`);
    }
  }, [attempt, attemptUid, router]);

  // Timer countdown
  useEffect(() => {
    if (!attempt?.expires_at) return;

    const expiresAtMs = new Date(attempt.expires_at).getTime();

    const interval = setInterval(() => {
      const nowMs = Date.now();
      const diffSec = Math.max(0, Math.floor((expiresAtMs - nowMs) / 1000));
      setTimeRemainingSeconds(diffSec);

      if (diffSec <= 0) {
        clearInterval(interval);
        // Time expired! Trigger auto-submit
        handleAutoSubmit();
      }
    }, 1000);

    return () => clearInterval(interval);
  }, [attempt?.expires_at, handleAutoSubmit]);

  const questions: AssessmentQuestionStudentOut[] = useMemo(() => {
    return attempt?.questions || [];
  }, [attempt?.questions]);

  const currentQuestion = questions[currentIndex];

  const answeredCount = useMemo(() => {
    return Object.keys(answers).filter((qid) => {
      const val = answers[Number(qid)];
      if (val === undefined || val === null || val === "") return false;
      if (Array.isArray(val) && val.length === 0) return false;
      return true;
    }).length;
  }, [answers]);

  const handleSelectOption = (questionId: number, optionId: string, isMulti: boolean) => {
    setAnswers((prev) => {
      if (!isMulti) {
        return { ...prev, [questionId]: optionId };
      }
      const existing: string[] = Array.isArray(prev[questionId]) ? prev[questionId] : [];
      if (existing.includes(optionId)) {
        return { ...prev, [questionId]: existing.filter((id) => id !== optionId) };
      } else {
        return { ...prev, [questionId]: [...existing, optionId] };
      }
    });
  };

  const handleOpenEndedChange = (questionId: number, text: string) => {
    setAnswers((prev) => ({ ...prev, [questionId]: text }));
  };

  // Format timer
  const formatTime = (totalSeconds: number | null) => {
    if (totalSeconds === null) return "--:--";
    const minutes = Math.floor(totalSeconds / 60);
    const seconds = totalSeconds % 60;
    return `${String(minutes).padStart(2, "0")}:${String(seconds).padStart(2, "0")}`;
  };

  if (attemptQuery.isLoading) {
    return (
      <div className="py-24 text-center text-xs text-slate-500">
        <Clock className="mx-auto h-8 w-8 animate-spin text-indigo-600 mb-2" />
        <p>Loading secure assessment environment…</p>
      </div>
    );
  }

  if (attemptQuery.isError || !attempt) {
    return (
      <div className="rounded-xl border border-rose-200 bg-rose-50/70 p-8 text-center text-xs dark:border-rose-900/50 dark:bg-rose-950/30">
        <ShieldAlert className="mx-auto h-8 w-8 text-rose-600" />
        <h2 className="mt-2 text-base font-bold text-rose-950 dark:text-rose-200">Assessment Attempt Not Found</h2>
        <p className="mt-1 text-slate-600 dark:text-slate-400">
          We could not load this assessment attempt or your session has expired.
        </p>
        <Link
          href="/assessments"
          className="mt-4 inline-block rounded-lg bg-indigo-600 px-4 py-2 font-semibold text-white hover:bg-indigo-700"
        >
          Return to Assessment Portal
        </Link>
      </div>
    );
  }

  const isLowTime = timeRemainingSeconds !== null && timeRemainingSeconds < 300; // < 5 mins

  return (
    <div className="mx-auto max-w-5xl space-y-6">
      {/* Runner Header Strip */}
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-slate-200 bg-white p-4 shadow-2xs dark:border-slate-800 dark:bg-slate-900">
        <div className="flex items-center gap-3">
          <Link
            href="/assessments"
            className="rounded-lg border border-slate-200 p-2 text-slate-500 hover:bg-slate-50 dark:border-slate-700 dark:hover:bg-slate-800"
          >
            <ArrowLeft className="h-4 w-4" />
          </Link>
          <div>
            <span className="font-mono text-[10px] text-slate-400">UID: {attempt.attempt_uid}</span>
            <h1 className="text-base font-bold text-slate-900 dark:text-white">{attempt.assessment_title}</h1>
          </div>
        </div>

        <div className="flex items-center gap-4">
          {/* Live Timer */}
          <div
            className={`flex items-center gap-1.5 rounded-lg border px-3 py-1.5 font-mono text-xs font-bold ${
              isLowTime
                ? "border-rose-300 bg-rose-50 text-rose-700 animate-pulse dark:border-rose-900 dark:bg-rose-950/50 dark:text-rose-300"
                : "border-slate-200 bg-slate-50 text-slate-800 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
            }`}
          >
            <Clock className="h-4 w-4" />
            <span>Time Left: {formatTime(timeRemainingSeconds)}</span>
          </div>

          <button
            onClick={() => setShowConfirmModal(true)}
            className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
          >
            <Send className="h-3.5 w-3.5" />
            <span>Submit Assessment</span>
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-4">
        {/* Left Column: Question Navigator */}
        <div className="lg:col-span-1 space-y-4">
          <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs dark:border-slate-800 dark:bg-slate-900">
            <div className="flex items-center justify-between border-b border-slate-100 pb-2 text-xs font-bold text-slate-900 dark:border-slate-800 dark:text-white">
              <span>Questions Navigator</span>
              <span className="font-mono text-[11px] text-indigo-600 dark:text-indigo-400">
                {answeredCount} / {questions.length} answered
              </span>
            </div>

            <div className="mt-3 grid grid-cols-4 gap-2">
              {questions.map((q, idx) => {
                const isAnswered = answers[q.id] !== undefined && answers[q.id] !== "" && (!Array.isArray(answers[q.id]) || answers[q.id].length > 0);
                const isCurrent = idx === currentIndex;

                return (
                  <button
                    key={q.id}
                    onClick={() => setCurrentIndex(idx)}
                    className={`flex h-9 w-full items-center justify-center rounded-lg font-mono text-xs font-semibold transition ${
                      isCurrent
                        ? "bg-indigo-600 text-white shadow-xs"
                        : isAnswered
                        ? "border border-emerald-300 bg-emerald-50 text-emerald-800 dark:border-emerald-800 dark:bg-emerald-950/60 dark:text-emerald-300"
                        : "border border-slate-200 bg-slate-50 text-slate-600 hover:bg-slate-100 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-300"
                    }`}
                  >
                    {idx + 1}
                  </button>
                );
              })}
            </div>

            <div className="mt-4 border-t border-slate-100 pt-3 text-[11px] text-slate-500 space-y-1 dark:border-slate-800">
              <div className="flex items-center gap-2">
                <span className="h-2.5 w-2.5 rounded-full bg-indigo-600" />
                <span>Current Question</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="h-2.5 w-2.5 rounded-full bg-emerald-500" />
                <span>Answered</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="h-2.5 w-2.5 rounded-full bg-slate-300 dark:bg-slate-700" />
                <span>Unanswered</span>
              </div>
            </div>
          </div>
        </div>

        {/* Right Column: Question Content */}
        <div className="lg:col-span-3 space-y-4">
          {currentQuestion ? (
            <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-2xs dark:border-slate-800 dark:bg-slate-900 space-y-6">
              {/* Question Header */}
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3 dark:border-slate-800">
                <div className="flex items-center gap-2">
                  <span className="rounded bg-indigo-50 px-2 py-0.5 font-mono text-xs font-bold text-indigo-700 dark:bg-indigo-950/60 dark:text-indigo-300">
                    Question {currentIndex + 1} of {questions.length}
                  </span>
                  <span className="rounded bg-slate-100 px-2 py-0.5 font-mono text-[10px] text-slate-600 dark:bg-slate-800 dark:text-slate-300">
                    {currentQuestion.question_type.replace("_", " ").toUpperCase()}
                  </span>
                </div>

                <span className="font-mono text-xs text-slate-500">
                  Worth: <strong>{currentQuestion.points} points</strong>
                </span>
              </div>

              {/* Question Text */}
              <div>
                <p className="text-base font-semibold leading-relaxed text-slate-900 dark:text-white">
                  {currentQuestion.question_text}
                </p>
              </div>

              {/* Question Answers based on type */}
              <div className="space-y-3 pt-2">
                {currentQuestion.question_type === "single_choice" && currentQuestion.options && (
                  <div className="space-y-2">
                    <p className="text-xs font-semibold text-slate-700 dark:text-slate-300">
                      Select one correct answer
                    </p>
                    {currentQuestion.options.map((opt, optIdx) => {
                      const optId = String(opt.id ?? (opt as unknown as Record<string, unknown>).key ?? (opt as unknown as Record<string, unknown>).value ?? optIdx);
                      const isSelected = answers[currentQuestion.id] === optId;
                      return (
                        <label
                          key={optId}
                          className={`flex w-full cursor-pointer items-center gap-3 rounded-xl border p-3.5 text-left text-xs font-medium transition ${
                            isSelected
                              ? "border-indigo-600 bg-indigo-50/70 text-indigo-950 shadow-2xs dark:border-indigo-500 dark:bg-indigo-950/40 dark:text-indigo-200"
                              : "border-slate-200 bg-white text-slate-700 hover:border-slate-300 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200 dark:hover:bg-slate-800/80"
                          }`}
                        >
                          <input
                            type="radio"
                            name={`question-${currentQuestion.id}`}
                            value={optId}
                            checked={isSelected}
                            onChange={() => handleSelectOption(currentQuestion.id, optId, false)}
                            className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-slate-300 dark:border-slate-600 cursor-pointer"
                          />
                          <span
                            className={`flex h-5 w-5 shrink-0 items-center justify-center rounded-full border text-[11px] font-bold ${
                              isSelected
                                ? "border-indigo-600 bg-indigo-600 text-white"
                                : "border-slate-300 text-slate-500 dark:border-slate-600"
                            }`}
                          >
                            {optId.toUpperCase()}
                          </span>
                          <span className="leading-snug">{opt.text}</span>
                        </label>
                      );
                    })}
                  </div>
                )}

                {currentQuestion.question_type === "multiple_choice" && currentQuestion.options && (
                  <div className="space-y-2">
                    <p className="text-xs font-semibold text-slate-700 dark:text-slate-300">
                      Select all correct answers
                    </p>
                    {currentQuestion.options.map((opt, optIdx) => {
                      const optId = String(opt.id ?? (opt as unknown as Record<string, unknown>).key ?? (opt as unknown as Record<string, unknown>).value ?? optIdx);
                      const rawAns = answers[currentQuestion.id];
                      const selectedList: string[] = Array.isArray(rawAns) ? rawAns : [];
                      const isSelected = selectedList.includes(optId);

                      return (
                        <label
                          key={optId}
                          className={`flex w-full cursor-pointer items-center gap-3 rounded-xl border p-3.5 text-left text-xs font-medium transition ${
                            isSelected
                              ? "border-indigo-600 bg-indigo-50/70 text-indigo-950 shadow-2xs dark:border-indigo-500 dark:bg-indigo-950/40 dark:text-indigo-200"
                              : "border-slate-200 bg-white text-slate-700 hover:border-slate-300 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200 dark:hover:bg-slate-800/80"
                          }`}
                        >
                          <input
                            type="checkbox"
                            value={optId}
                            checked={isSelected}
                            onChange={() => handleSelectOption(currentQuestion.id, optId, true)}
                            className="h-4 w-4 rounded text-indigo-600 focus:ring-indigo-500 border-slate-300 dark:border-slate-600 cursor-pointer"
                          />
                          <span
                            className={`flex h-5 w-5 shrink-0 items-center justify-center rounded border text-[11px] font-bold ${
                              isSelected
                                ? "border-indigo-600 bg-indigo-600 text-white"
                                : "border-slate-300 text-slate-500 dark:border-slate-600"
                            }`}
                          >
                            {isSelected ? "✓" : optId.toUpperCase()}
                          </span>
                          <span className="leading-snug">{opt.text}</span>
                        </label>
                      );
                    })}
                  </div>
                )}

                {(currentQuestion.question_type === "open_ended" || currentQuestion.question_type === "code_challenge") && (
                  <div className="space-y-2">
                    <label className="text-xs text-slate-600 dark:text-slate-400">
                      Write your comprehensive response below. Manager rubric evaluation applies:
                    </label>
                    <textarea
                      rows={8}
                      value={answers[currentQuestion.id] || ""}
                      onChange={(e) => handleOpenEndedChange(currentQuestion.id, e.target.value)}
                      placeholder="Type your explanation, architecture decision, or code solution here…"
                      className="w-full rounded-xl border border-slate-300 bg-white p-3 font-mono text-xs text-slate-900 shadow-2xs focus:border-indigo-500 focus:outline-hidden dark:border-slate-700 dark:bg-slate-800 dark:text-white"
                    />
                    <div className="flex justify-end text-[10px] text-slate-400">
                      {(answers[currentQuestion.id] || "").length} characters entered
                    </div>
                  </div>
                )}
              </div>

              {/* Navigation Footer */}
              <div className="flex items-center justify-between border-t border-slate-100 pt-4 dark:border-slate-800">
                <button
                  type="button"
                  onClick={() => setCurrentIndex((prev) => Math.max(0, prev - 1))}
                  disabled={currentIndex === 0}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 px-3.5 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-40 disabled:cursor-not-allowed dark:border-slate-700 dark:text-slate-300 dark:hover:bg-slate-800"
                >
                  <ArrowLeft className="h-3.5 w-3.5" />
                  <span>Previous</span>
                </button>

                {currentIndex < questions.length - 1 ? (
                  <button
                    type="button"
                    onClick={() => setCurrentIndex((prev) => Math.min(questions.length - 1, prev + 1))}
                    className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
                  >
                    <span>Next Question</span>
                    <ArrowRight className="h-3.5 w-3.5" />
                  </button>
                ) : (
                  <button
                    type="button"
                    onClick={() => setShowConfirmModal(true)}
                    className="inline-flex items-center gap-1.5 rounded-lg bg-emerald-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-emerald-700"
                  >
                    <CheckCircle2 className="h-3.5 w-3.5" />
                    <span>Review &amp; Submit</span>
                  </button>
                )}
              </div>
            </div>
          ) : (
            <p className="text-xs text-slate-500">No question selected.</p>
          )}
        </div>
      </div>

      {/* Submit Confirmation Modal */}
      {showConfirmModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 p-4 backdrop-blur-xs">
          <div className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-6 shadow-xl dark:border-slate-800 dark:bg-slate-900 space-y-4">
            <div className="flex items-center gap-3">
              <div className="rounded-full bg-indigo-50 p-2 text-indigo-600 dark:bg-indigo-950/60 dark:text-indigo-400">
                <CheckCircle2 className="h-6 w-6" />
              </div>
              <div>
                <h3 className="text-base font-bold text-slate-900 dark:text-white">Submit Assessment?</h3>
                <p className="text-xs text-slate-500">Please review your submission details</p>
              </div>
            </div>

            <div className="rounded-xl border border-slate-100 bg-slate-50/70 p-4 text-xs dark:border-slate-800 dark:bg-slate-800/40 space-y-2">
              <div className="flex justify-between">
                <span className="text-slate-600 dark:text-slate-400">Total Questions:</span>
                <span className="font-bold text-slate-900 dark:text-white">{questions.length}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-600 dark:text-slate-400">Answered Questions:</span>
                <span className="font-bold text-emerald-600 dark:text-emerald-400 font-mono">{answeredCount}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-600 dark:text-slate-400">Unanswered Questions:</span>
                <span className="font-bold text-amber-600 dark:text-amber-400 font-mono">
                  {questions.length - answeredCount}
                </span>
              </div>
            </div>

            {questions.length - answeredCount > 0 && (
              <div className="flex items-center gap-2 rounded-lg bg-amber-50 p-2.5 text-xs text-amber-800 dark:bg-amber-950/40 dark:text-amber-300">
                <AlertTriangle className="h-4 w-4 shrink-0" />
                <span>You have unanswered questions. Unanswered questions receive 0 points.</span>
              </div>
            )}

            <div className="flex items-center justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={() => setShowConfirmModal(false)}
                className="rounded-lg border border-slate-300 px-3.5 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:text-slate-300 dark:hover:bg-slate-800"
              >
                Back to Questions
              </button>
              <button
                type="button"
                onClick={() => {
                  setShowConfirmModal(false);
                  submitMutation.mutate();
                }}
                disabled={submitMutation.isPending}
                className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700 disabled:opacity-50"
              >
                <Send className="h-3.5 w-3.5" />
                <span>{submitMutation.isPending ? "Submitting…" : "Confirm Submission"}</span>
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
