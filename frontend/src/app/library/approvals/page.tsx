"use client";

import { useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import {
  BookOpen,
  CheckCircle2,
  RotateCcw,
  ShieldCheck,
  AlertCircle,
  TrendingUp,
} from "lucide-react";
import { getAuthToken } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

interface CandidateReviewItem {
  id: string;
  company_id: string | null;
  term: string;
  detected_category: string;
  proposed_definition: string;
  parent_skill_id: string | null;
  postings_count: number;
  employers_count: number;
  sample_roles: string[];
  status: string;
  proposed_by_user_id: number | null;
  proposed_by_name: string | null;
  proposed_at: string | null;
  reviewed_by_name: string | null;
  created_skill_id: string | null;
  created_at: string | null;
}

async function apiReq<T>(path: string, body?: unknown, method = "GET"): Promise<T> {
  const token = getAuthToken();
  const res = await fetch(path, {
    method,
    headers: {
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      "Content-Type": "application/json",
    },
    ...(body !== undefined ? { body: JSON.stringify(body) } : {}),
  });
  const data = await res.json();
  if (!res.ok) {
    throw new Error(typeof data?.detail === "string" ? data.detail : JSON.stringify(data?.detail || "Request failed"));
  }
  return data as T;
}

export default function LibraryApprovalsPage() {
  const { user, isLoading } = useAuth();
  const queryClient = useQueryClient();

  const [statusFilter, setStatusFilter] = useState("all");
  const [notice, setNotice] = useState("");
  const [errorMsg, setErrorMsg] = useState("");
  const [busyId, setBusyId] = useState<string | null>(null);
  const [parentSelection, setParentSelection] = useState<Record<string, string>>({});

  const candidatesQuery = useQuery({
    queryKey: ["library-approval-candidates", statusFilter],
    enabled: Boolean(user),
    queryFn: () =>
      apiReq<{ total: number; candidates: CandidateReviewItem[] }>(
        `/api/v1/skills/candidates?status=${encodeURIComponent(statusFilter)}`
      ),
  });

  const skillsOptionsQuery = useQuery({
    queryKey: ["skill-form-options-approvals"],
    enabled: Boolean(user),
    queryFn: () => apiReq<{ skills: Array<{ id: string; name: string }> }>("/api/v1/skills/form-options"),
  });

  const candidates = (candidatesQuery.data?.candidates || []).filter((c) =>
    statusFilter === "all" ? ["Proposed", "Pending", "Approved", "Rejected"].includes(c.status) : true
  );
  const parentOptions = skillsOptionsQuery.data?.skills || [];

  const handleDecision = async (cand: CandidateReviewItem, action: "approve" | "reject" | "propose") => {
    setNotice("");
    setErrorMsg("");
    setBusyId(cand.id);
    try {
      const parentId = parentSelection[cand.id] || cand.parent_skill_id || undefined;
      const res = await apiReq<{ status: string; candidate: CandidateReviewItem }>(
        `/api/v1/skills/candidates/${encodeURIComponent(cand.id)}/triage`,
        {
          action,
          ...(parentId ? { parent_skill_id: parentId } : {}),
          reason:
            action === "approve"
              ? `Approved '${cand.term}' by administrator ${user?.full_name || user?.email}`
              : action === "reject"
              ? `Rejected '${cand.term}' during library review`
              : `Proposed '${cand.term}' for second-reviewer approval`,
        },
        "POST"
      );
      setNotice(
        res.candidate.status === "Approved"
          ? `Skill candidate '${cand.term}' approved (${res.candidate.created_skill_id}) and added to authoritative Skill Library.`
          : `Skill candidate '${cand.term}' updated to ${res.candidate.status}.`
      );
      await queryClient.invalidateQueries({ queryKey: ["library-approval-candidates"] });
      await queryClient.invalidateQueries({ queryKey: ["skill-candidates"] });
    } catch (e) {
      setErrorMsg(e instanceof Error ? e.message : "Action failed");
    } finally {
      setBusyId(null);
    }
  };

  const handleUndoAutoRun = async () => {
    setNotice("");
    setErrorMsg("");
    try {
      const res = await apiReq<{ status: string; reverted_count: number; growth_run_uid: string | null }>(
        "/api/v1/skills/candidates/rollback-run",
        {},
        "POST"
      );
      setNotice(
        res.reverted_count > 0
          ? `Rolled back automatic growth run ${res.growth_run_uid} (${res.reverted_count} unapproved candidate(s) reverted).`
          : "No pending automatic candidate run available to roll back."
      );
      await queryClient.invalidateQueries({ queryKey: ["library-approval-candidates"] });
    } catch (e) {
      setErrorMsg(e instanceof Error ? e.message : "Rollback failed");
    }
  };

  if (!isLoading && !user) {
    return (
      <div className="mx-auto max-w-4xl p-8 text-sm text-slate-600">
        Sign in as Platform Administrator or HR Admin to review extracted skill candidates.
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-5xl space-y-6 p-6">
      <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900 dark:text-slate-100 flex items-center gap-2">
            <BookOpen className="text-indigo-600 dark:text-indigo-400" /> Global & Organization Library Approvals
          </h1>
          <p className="text-sm text-slate-500">
            PostgreSQL-backed administrator review before promoting discovered skill candidates into authoritative master data (enforces 4-eyes two-step verification on global proposals).
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <Link
            href="/data/growth"
            className="flex items-center gap-1.5 rounded-md border border-indigo-200 bg-indigo-50 px-3 py-1.5 text-xs font-semibold text-indigo-700 hover:bg-indigo-100"
          >
            <TrendingUp size={14} /> Posting Extraction & Triage
          </Link>
          <button
            type="button"
            onClick={handleUndoAutoRun}
            className="flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
          >
            <RotateCcw size={14} /> Undo Last Automatic Run
          </button>
        </div>
      </div>

      {notice && (
        <div className="rounded-lg border border-emerald-200 bg-emerald-50 p-4 text-sm text-emerald-800 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <CheckCircle2 size={16} />
            <span>{notice}</span>
          </div>
          <button onClick={() => setNotice("")} className="text-xs font-bold underline">Dismiss</button>
        </div>
      )}

      {errorMsg && (
        <div className="rounded-lg border border-rose-200 bg-rose-50 p-4 text-sm text-rose-800 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <AlertCircle size={16} />
            <span>{errorMsg}</span>
          </div>
          <button onClick={() => setErrorMsg("")} className="text-xs font-bold underline">Dismiss</button>
        </div>
      )}

      <div className="rounded-xl border border-indigo-100 bg-indigo-50/50 p-4 text-xs text-indigo-900 dark:border-indigo-900 dark:bg-indigo-950/40 dark:text-indigo-200 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex items-center gap-3">
          <ShieldCheck size={20} className="text-indigo-600" />
          <div>
            <p className="font-semibold text-sm">Authoritative Library Governance Active</p>
            <p className="text-indigo-700 dark:text-indigo-300">
              Proposing a global candidate locks self-approval; an independent second administrator must approve it before authoritative Skill IDs are created.
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <label className="font-semibold text-slate-700 dark:text-slate-300">Filter:</label>
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="rounded border border-indigo-200 bg-white px-2 py-1 text-xs text-slate-800 dark:bg-slate-900 dark:text-slate-200"
          >
            <option value="all">Pending & Proposed</option>
            <option value="Proposed">Proposed (Awaiting 2nd Reviewer)</option>
            <option value="Pending">Pending Discovery</option>
            <option value="Approved">Approved</option>
            <option value="Rejected">Rejected</option>
          </select>
        </div>
      </div>

      <div className="space-y-4">
        {candidates.length === 0 ? (
          <div className="rounded-xl border border-slate-200 bg-white p-8 text-center text-sm text-slate-500 dark:border-slate-800 dark:bg-slate-900">
            No candidate skills match this queue filter. Discover new skills from job postings in{" "}
            <Link href="/data/growth" className="text-indigo-600 underline font-semibold">Market Data Growth</Link>.
          </div>
        ) : (
          candidates.map((c) => (
            <div
              key={c.id}
              className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs dark:border-slate-800 dark:bg-slate-900 space-y-3"
            >
              <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                <div className="space-y-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="font-mono text-xs font-semibold text-slate-500">{c.id}</span>
                    <span className="rounded bg-slate-100 px-2 py-0.5 text-xs text-slate-700 dark:bg-slate-800 dark:text-slate-300">
                      {c.detected_category}
                    </span>
                    <span
                      className={`rounded-full px-2 py-0.5 text-xs font-semibold ${
                        c.status === "Approved"
                          ? "bg-emerald-50 text-emerald-700"
                          : c.status === "Rejected"
                          ? "bg-rose-50 text-rose-700"
                          : c.status === "Proposed"
                          ? "bg-indigo-50 text-indigo-700"
                          : "bg-amber-50 text-amber-700"
                      }`}
                    >
                      {c.status}
                    </span>
                    <span className="text-[11px] text-slate-500">
                      {c.postings_count} posting(s) · {c.employers_count} source(s)
                    </span>
                  </div>
                  <h3 className="text-base font-bold text-slate-900 dark:text-slate-100">{c.term}</h3>
                  <p className="text-xs text-slate-600 dark:text-slate-400 max-w-2xl">{c.proposed_definition}</p>
                  <p className="text-[11px] text-slate-400">
                    {c.proposed_by_name ? `Proposed by: ${c.proposed_by_name}` : "Discovered from postings"}
                    {c.reviewed_by_name ? ` · Reviewed by: ${c.reviewed_by_name}` : ""}
                    {c.created_skill_id ? ` · Master ID: ${c.created_skill_id}` : ""}
                  </p>
                </div>

                {(c.status === "Pending" || c.status === "Proposed") && (
                  <div className="flex flex-col items-end gap-2">
                    <select
                      aria-label={`Optional parent skill for ${c.term}`}
                      value={parentSelection[c.id] || c.parent_skill_id || ""}
                      onChange={(e) => setParentSelection((prev) => ({ ...prev, [c.id]: e.target.value }))}
                      className="rounded border border-slate-300 bg-white px-2 py-1 text-xs dark:border-slate-700 dark:bg-slate-800"
                    >
                      <option value="">No Parent Skill</option>
                      {parentOptions.slice(0, 120).map((p) => (
                        <option key={p.id} value={p.id}>
                          Parent: {p.name}
                        </option>
                      ))}
                    </select>
                    <div className="flex items-center gap-2">
                      {c.status === "Pending" && (
                        <button
                          type="button"
                          disabled={busyId === c.id}
                          onClick={() => handleDecision(c, "propose")}
                          className="rounded-md bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700 disabled:opacity-50"
                        >
                          Propose for 2-Step Review
                        </button>
                      )}
                      <button
                        type="button"
                        disabled={busyId === c.id}
                        onClick={() => handleDecision(c, "approve")}
                        className="flex items-center gap-1 rounded-md bg-emerald-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-emerald-700 disabled:opacity-50"
                      >
                        <CheckCircle2 size={14} /> Approve to Library
                      </button>
                      <button
                        type="button"
                        disabled={busyId === c.id}
                        onClick={() => handleDecision(c, "reject")}
                        className="rounded-md border border-slate-300 px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
                      >
                        Reject
                      </button>
                    </div>
                  </div>
                )}
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
