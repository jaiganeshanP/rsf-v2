"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import {
  ArrowRight,
  CheckCircle2,
  Clock,
  RotateCcw,
  ShieldAlert,
  ShieldCheck,
  XCircle,
  MessageSquare,
} from "lucide-react";

export default function AssessmentResultPage() {
  const params = useParams<{ attemptUid: string }>();
  const { user } = useAuth();
  const attemptUid = params?.attemptUid || "";

  const attemptQuery = useQuery({
    queryKey: ["assessment-attempt-result", attemptUid],
    queryFn: () => api.assessments.getAttempt(attemptUid),
    enabled: Boolean(attemptUid && user),
  });

  const attempt = attemptQuery.data;

  if (attemptQuery.isLoading) {
    return (
      <div className="py-24 text-center text-xs text-slate-500">
        <Clock className="mx-auto h-8 w-8 animate-spin text-indigo-600 mb-2" />
        <p>Loading assessment evaluation transcript…</p>
      </div>
    );
  }

  if (attemptQuery.isError || !attempt) {
    return (
      <div className="rounded-xl border border-rose-200 bg-rose-50/70 p-8 text-center text-xs dark:border-rose-900/50 dark:bg-rose-950/30">
        <ShieldAlert className="mx-auto h-8 w-8 text-rose-600" />
        <h2 className="mt-2 text-base font-bold text-rose-950 dark:text-rose-200">Attempt Details Not Found</h2>
        <p className="mt-1 text-slate-600 dark:text-slate-400">
          We could not load the evaluation transcript for attempt {attemptUid}.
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

  const isPassed = attempt.status === "PASSED";
  const isUnderReview = attempt.status === "UNDER_REVIEW";

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      {/* Top Breadcrumb */}
      <div className="flex items-center gap-2 text-xs">
        <Link href="/assessments" className="font-medium text-indigo-600 hover:underline dark:text-indigo-400">
          ← Assessment Portal
        </Link>
        <span className="text-slate-400">/</span>
        <span className="font-semibold text-slate-700 dark:text-slate-300">Official Evaluation Transcript</span>
      </div>

      {/* Outcome Status Banner */}
      <div
        className={`rounded-2xl border p-6 shadow-xs ${
          isPassed
            ? "border-emerald-300 bg-emerald-50/70 dark:border-emerald-900 dark:bg-emerald-950/30"
            : isUnderReview
            ? "border-amber-300 bg-amber-50/70 dark:border-amber-900 dark:bg-amber-950/30"
            : "border-rose-300 bg-rose-50/70 dark:border-rose-900 dark:bg-rose-950/30"
        }`}
      >
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-4">
            <div
              className={`flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl ${
                isPassed
                  ? "bg-emerald-600 text-white shadow-md shadow-emerald-500/20"
                  : isUnderReview
                  ? "bg-amber-500 text-white shadow-md shadow-amber-500/20"
                  : "bg-rose-600 text-white shadow-md shadow-rose-500/20"
              }`}
            >
              {isPassed ? (
                <CheckCircle2 className="h-8 w-8" />
              ) : isUnderReview ? (
                <Clock className="h-8 w-8" />
              ) : (
                <XCircle className="h-8 w-8" />
              )}
            </div>

            <div>
              <div className="flex items-center gap-2">
                <span className="font-mono text-[10px] text-slate-500 uppercase">
                  Attempt #{attempt.attempt_number} · {attempt.attempt_uid}
                </span>
                <span
                  className={`rounded-full px-2.5 py-0.5 text-[10px] font-bold ${
                    isPassed
                      ? "bg-emerald-100 text-emerald-800 dark:bg-emerald-900/60 dark:text-emerald-300"
                      : isUnderReview
                      ? "bg-amber-100 text-amber-800 dark:bg-amber-900/60 dark:text-amber-300"
                      : "bg-rose-100 text-rose-800 dark:bg-rose-900/60 dark:text-rose-300"
                  }`}
                >
                  {attempt.status}
                </span>
              </div>
              <h1 className="mt-1 text-2xl font-black text-slate-900 dark:text-white">
                {isPassed
                  ? "Assessment Passed!"
                  : isUnderReview
                  ? "Submitted for Manager Rubric Evaluation"
                  : "Assessment Not Passed"}
              </h1>
              <p className="mt-0.5 text-xs text-slate-600 dark:text-slate-400">
                {isPassed
                  ? "Congratulations! You have satisfied the proficiency criteria for this competency."
                  : isUnderReview
                  ? "Your subjective responses have been queued for your Engineering Manager to grade using the official rubric."
                  : "You did not achieve the required passing score on this attempt. Review the topics below to prepare for your next attempt."}
              </p>
            </div>
          </div>

          <div className="text-right">
            <span className="text-[11px] font-medium text-slate-500">Achieved Score</span>
            <p className="font-mono text-3xl font-black text-slate-900 dark:text-white">
              {attempt.score_percent !== null && attempt.score_percent !== undefined
                ? `${attempt.score_percent.toFixed(1)}%`
                : "Pending"}
            </p>
          </div>
        </div>

        {/* Verified Proficiency Banner */}
        {attempt.verified_assessment_id && (
          <div className="mt-4 flex items-center gap-2.5 rounded-xl border border-emerald-300 bg-white/80 p-3 text-xs text-emerald-950 dark:border-emerald-800 dark:bg-slate-900/80 dark:text-emerald-300">
            <ShieldCheck className="h-5 w-5 shrink-0 text-emerald-600" />
            <div>
              <strong>Verified Skill Record Recorded!</strong> Official proficiency benchmark ID #
              {attempt.verified_assessment_id} has been applied to your employee profile with Validated provenance.
            </div>
          </div>
        )}
      </div>

      {/* Evaluator Feedback Strip (if reviewed) */}
      {attempt.evaluator_feedback && (
        <div className="rounded-xl border border-indigo-200 bg-indigo-50/70 p-5 dark:border-indigo-900/60 dark:bg-indigo-950/30 space-y-2">
          <div className="flex items-center gap-2 text-xs font-bold text-indigo-950 dark:text-indigo-200">
            <MessageSquare className="h-4 w-4 text-indigo-600" />
            <span>Engineering Evaluator Feedback &amp; Rubric Notes:</span>
          </div>
          <p className="text-xs text-slate-700 italic dark:text-slate-300 pl-6 border-l-2 border-indigo-400">
            &ldquo;{attempt.evaluator_feedback}&rdquo;
          </p>
        </div>
      )}

      {/* Breakdown Cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs dark:border-slate-800 dark:bg-slate-900">
          <span className="text-[11px] font-medium text-slate-500">Evaluation Mode</span>
          <p className="mt-1 text-sm font-bold text-slate-900 dark:text-white">
            {isUnderReview ? "Manual Rubric Scoring" : "Automated Engine Grading"}
          </p>
          <p className="mt-1 text-[10px] text-slate-400 font-mono">Anti-Degradation Active</p>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs dark:border-slate-800 dark:bg-slate-900">
          <span className="text-[11px] font-medium text-slate-500">Submitted Timestamp</span>
          <p className="mt-1 text-sm font-bold text-slate-900 dark:text-white">
            {attempt.submitted_at ? new Date(attempt.submitted_at).toLocaleTimeString() : "In Progress"}
          </p>
          <p className="mt-1 text-[10px] text-slate-400">
            {attempt.submitted_at ? new Date(attempt.submitted_at).toLocaleDateString() : "--"}
          </p>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs dark:border-slate-800 dark:bg-slate-900">
          <span className="text-[11px] font-medium text-slate-500">Profile Career Readiness</span>
          <p className="mt-1 text-sm font-bold text-emerald-600 dark:text-emerald-400 flex items-center gap-1">
            <CheckCircle2 className="h-4 w-4" />
            <span>Transparently Linked</span>
          </p>
          <p className="mt-1 text-[10px] text-slate-400">Updates live career readiness</p>
        </div>
      </div>

      {/* Quick Actions */}
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-200 bg-white p-4 shadow-2xs dark:border-slate-800 dark:bg-slate-900">
        <Link
          href="/assessments"
          className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 px-3.5 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:text-slate-300 dark:hover:bg-slate-800"
        >
          <RotateCcw className="h-3.5 w-3.5" />
          <span>Return to Assessments</span>
        </Link>

        <div className="flex items-center gap-2">
          <Link
            href="/learning/tasks"
            className="inline-flex items-center gap-1.5 rounded-lg border border-indigo-200 bg-indigo-50 px-3.5 py-2 text-xs font-semibold text-indigo-700 hover:bg-indigo-100 dark:border-indigo-900 dark:bg-indigo-950/50 dark:text-indigo-300"
          >
            <Clock className="h-3.5 w-3.5" />
            <span>Daily Learning Tasks</span>
          </Link>
          <Link
            href="/org"
            className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700"
          >
            <span>View Updated Skill Gaps</span>
            <ArrowRight className="h-3.5 w-3.5" />
          </Link>
        </div>
      </div>
    </div>
  );
}
