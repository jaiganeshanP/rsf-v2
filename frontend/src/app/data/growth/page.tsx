"use client";

import { useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import {
  TrendingUp,
  RefreshCw,
  Upload,
  CheckCircle2,
  AlertCircle,
  Sparkles,
  FileSpreadsheet,
  Search,
} from "lucide-react";
import Link from "next/link";
import { getAuthToken } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

interface SkillCandidate {
  id: string;
  company_id: string | null;
  term: string;
  normalized_term: string;
  detected_category: string;
  proposed_definition: string;
  postings_count: number;
  employers_count: number;
  sample_roles: string[];
  sample_employers: string[];
  source_name: string | null;
  match_classification: string;
  matched_skill_id: string | null;
  matched_skill_name: string | null;
  created_skill_id: string | null;
  status: string;
}

interface ExistingSkillOption {
  id: string;
  name: string;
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

export default function DataGrowthPage() {
  const { user, isLoading } = useAuth();
  const queryClient = useQueryClient();

  const [minEmployers, setMinEmployers] = useState(1);
  const [statusFilter, setStatusFilter] = useState("all");
  const [searchQuery, setSearchQuery] = useState("");
  const [notice, setNotice] = useState("");
  const [errorMsg, setErrorMsg] = useState("");
  const [sourceName, setSourceName] = useState("Enterprise Posting Ingestion");
  const [aliasTargets, setAliasTargets] = useState<Record<string, string>>({});

  // Live Posting Extraction & Staging Drawer
  const [showExtractBox, setShowExtractBox] = useState(false);
  const [postingTitle, setPostingTitle] = useState("");
  const [postingText, setPostingText] = useState("");
  const [extractResult, setExtractResult] = useState<{
    matched_skills: Array<{ skill_id: string; skill_name: string; category: string; match_kind: string }>;
    candidate_terms: Array<{ term: string; detected_category: string; proposed_definition: string }>;
    staging?: { staged_candidates: number; updated_candidates: number } | null;
  } | null>(null);
  const [busyId, setBusyId] = useState<string | null>(null);
  const [scanning, setScanning] = useState(false);

  const candidatesQuery = useQuery({
    queryKey: ["skill-candidates", minEmployers, statusFilter, searchQuery],
    enabled: Boolean(user),
    queryFn: () =>
      apiReq<{ total: number; candidates: SkillCandidate[] }>(
        `/api/v1/skills/candidates?min_employers=${minEmployers}&status=${encodeURIComponent(statusFilter)}&q=${encodeURIComponent(searchQuery)}`
      ),
  });

  const skillsOptionsQuery = useQuery({
    queryKey: ["skill-form-options-growth"],
    enabled: Boolean(user),
    queryFn: () => apiReq<{ skills: ExistingSkillOption[]; categories: string[] }>("/api/v1/skills/form-options"),
  });

  const candidates = candidatesQuery.data?.candidates || [];
  const existingSkills = skillsOptionsQuery.data?.skills || [];

  const handleRescan = async () => {
    setErrorMsg("");
    setNotice("");
    setScanning(true);
    try {
      const res = await apiReq<{
        growth_run_uid: string;
        scanned_postings: number;
        staged_candidates: number;
        updated_candidates: number;
        matched_library_skills: number;
      }>("/api/v1/skills/candidates/rescan", { min_employers: minEmployers, source_name: sourceName }, "POST");
      setNotice(
        `Scan ${res.growth_run_uid} checked ${res.scanned_postings} PostgreSQL postings: matched ${res.matched_library_skills} library skills, staged ${res.staged_candidates} new candidates, updated ${res.updated_candidates}.`
      );
      await queryClient.invalidateQueries({ queryKey: ["skill-candidates"] });
    } catch (e) {
      setErrorMsg(e instanceof Error ? e.message : "Scan failed");
    } finally {
      setScanning(false);
    }
  };

  const handleExtractPosting = async (stage: boolean) => {
    if (!postingText.trim()) return;
    setErrorMsg("");
    setNotice("");
    try {
      const res = await apiReq<{
        matched_skills: Array<{ skill_id: string; skill_name: string; category: string; match_kind: string }>;
        candidate_terms: Array<{ term: string; detected_category: string; proposed_definition: string }>;
        staging?: { staged_candidates: number; updated_candidates: number } | null;
      }>(
        "/api/v1/skills/taxonomy/extract",
        {
          title: postingTitle.trim(),
          jd_text: postingText.trim(),
          explicit_skills: [],
          stage_candidates: stage,
          source_name: sourceName,
        },
        "POST"
      );
      setExtractResult(res);
      if (stage) {
        setNotice(
          `Extracted ${res.matched_skills.length} library skills and staged ${res.staging?.staged_candidates ?? 0} new candidates in PostgreSQL for review.`
        );
        await queryClient.invalidateQueries({ queryKey: ["skill-candidates"] });
      }
    } catch (e) {
      setErrorMsg(e instanceof Error ? e.message : "Extraction failed");
    }
  };

  const handleTriage = async (cand: SkillCandidate, action: "propose" | "alias" | "ignore") => {
    setErrorMsg("");
    setNotice("");
    setBusyId(cand.id);
    try {
      const targetId = aliasTargets[cand.id] || existingSkills[0]?.id || undefined;
      if (action === "alias" && !targetId) {
        throw new Error("Select an existing skill before mapping an alias.");
      }
      const res = await apiReq<{ status: string; candidate: SkillCandidate }>(
        `/api/v1/skills/candidates/${encodeURIComponent(cand.id)}/triage`,
        {
          action,
          ...(action === "alias" ? { target_skill_id: targetId } : {}),
          reason: `Triaged '${cand.term}' via Market Data Growth workbench`,
        },
        "POST"
      );
      setNotice(`Candidate '${cand.term}' (${cand.id}) updated to status: ${res.candidate.status}.`);
      await queryClient.invalidateQueries({ queryKey: ["skill-candidates"] });
    } catch (e) {
      setErrorMsg(e instanceof Error ? e.message : "Triage failed");
    } finally {
      setBusyId(null);
    }
  };

  if (!isLoading && !user) {
    return (
      <div className="mx-auto max-w-4xl p-8 text-sm text-slate-600">
        Sign in as Platform Administrator or HR Admin to access skill candidate extraction and triage.
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-7xl space-y-6 p-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900 dark:text-slate-100 flex items-center gap-2">
            <TrendingUp className="text-indigo-600 dark:text-indigo-400" /> Market Data Growth & Skill Extraction
          </h1>
          <p className="text-sm text-slate-500">
            Extracts skill mentions from imported job postings, compares against authoritative PostgreSQL skills, and stages new candidates for review before modifying master data.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            disabled={scanning}
            onClick={handleRescan}
            className="flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-60 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
          >
            <RefreshCw size={14} className={scanning ? "animate-spin" : ""} /> {scanning ? "Scanning Postings..." : "Re-scan PostgreSQL Postings"}
          </button>
          <button
            type="button"
            onClick={() => setShowExtractBox((v) => !v)}
            className="flex items-center gap-1.5 rounded-md bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
          >
            <Upload size={14} /> {showExtractBox ? "Hide Posting Extractor" : "Extract from Job Posting"}
          </button>
          <Link
            href="/library/approvals"
            className="flex items-center gap-1.5 rounded-md border border-indigo-200 bg-indigo-50 px-3 py-1.5 text-xs font-semibold text-indigo-700 hover:bg-indigo-100 dark:border-indigo-800 dark:bg-indigo-950/60 dark:text-indigo-200"
          >
            <FileSpreadsheet size={14} /> Review & Approval Queue
          </Link>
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

      {showExtractBox && (
        <div className="rounded-xl border border-indigo-200 bg-white p-5 shadow-xs dark:border-indigo-900 dark:bg-slate-900 space-y-3">
          <div className="flex items-center gap-2">
            <Sparkles size={16} className="text-indigo-600" />
            <h2 className="text-sm font-bold text-slate-900 dark:text-slate-100">Extract & Classify Posting Skills Against PostgreSQL Library</h2>
          </div>
          <div className="grid gap-3 sm:grid-cols-2">
            <input
              type="text"
              placeholder="Job Posting Title (e.g. Senior Platform Engineer)"
              value={postingTitle}
              onChange={(e) => setPostingTitle(e.target.value)}
              className="rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
            />
            <input
              type="text"
              placeholder="Source / Employer Name"
              value={sourceName}
              onChange={(e) => setSourceName(e.target.value)}
              className="rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
            />
          </div>
          <textarea
            rows={4}
            placeholder="Paste job description text containing skills and technologies (e.g. Python, k8s, PostgreSQL, OpenTelemetry, eBPF, DuckDB)..."
            value={postingText}
            onChange={(e) => setPostingText(e.target.value)}
            className="w-full rounded-md border border-slate-300 p-2.5 text-sm dark:border-slate-700 dark:bg-slate-800"
          />
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              onClick={() => handleExtractPosting(false)}
              className="rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
            >
              Preview Classification
            </button>
            <button
              type="button"
              onClick={() => handleExtractPosting(true)}
              className="rounded-md bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
            >
              Extract & Stage New Candidates in DB
            </button>
          </div>
          {extractResult && (
            <div className="grid gap-3 sm:grid-cols-2 pt-2 text-xs">
              <div className="rounded-lg border border-emerald-200 bg-emerald-50/50 p-3 dark:border-emerald-900 dark:bg-emerald-950/30">
                <p className="font-bold text-emerald-900 dark:text-emerald-200 mb-1.5">
                  Matched Authoritative Skills ({extractResult.matched_skills.length})
                </p>
                <div className="flex flex-wrap gap-1.5">
                  {extractResult.matched_skills.map((m) => (
                    <span key={m.skill_id} className="rounded bg-white px-2 py-0.5 font-medium text-emerald-800 border border-emerald-200 dark:bg-slate-900 dark:text-emerald-300">
                      {m.skill_name} <span className="text-[10px] opacity-75">({m.match_kind})</span>
                    </span>
                  ))}
                </div>
              </div>
              <div className="rounded-lg border border-amber-200 bg-amber-50/50 p-3 dark:border-amber-900 dark:bg-amber-950/30">
                <p className="font-bold text-amber-900 dark:text-amber-200 mb-1.5">
                  New Unmapped Candidate Terms ({extractResult.candidate_terms.length})
                </p>
                <div className="flex flex-wrap gap-1.5">
                  {extractResult.candidate_terms.map((c) => (
                    <span key={c.term} className="rounded bg-white px-2 py-0.5 font-medium text-amber-900 border border-amber-200 dark:bg-slate-900 dark:text-amber-200">
                      {c.term} <span className="text-[10px] opacity-75">[{c.detected_category}]</span>
                    </span>
                  ))}
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Control Filters */}
      <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs dark:border-slate-800 dark:bg-slate-900 grid gap-4 sm:grid-cols-3">
        <div>
          <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
            Filter Candidate Keyword
          </label>
          <div className="relative">
            <Search size={14} className="absolute left-2.5 top-2.5 text-slate-400" />
            <input
              type="text"
              placeholder="Search candidate skill or category..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full rounded-md border border-slate-300 pl-8 pr-2 py-2 text-sm dark:border-slate-700 dark:bg-slate-800"
            />
          </div>
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
            Status
          </label>
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
          >
            <option value="all">All Statuses</option>
            <option value="Pending">Pending Review</option>
            <option value="Proposed">Proposed for 2nd Reviewer</option>
            <option value="Approved">Approved in Master Library</option>
            <option value="Added as Alias">Mapped as Alias</option>
            <option value="Ignored">Ignored</option>
            <option value="Rejected">Rejected</option>
          </select>
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
            Minimum Employers Threshold: ({minEmployers})
          </label>
          <div className="flex items-center gap-3 mt-1.5">
            <input
              type="range"
              min={1}
              max={25}
              value={minEmployers}
              onChange={(e) => setMinEmployers(Number(e.target.value))}
              className="w-full"
            />
            <span className="font-bold text-sm text-slate-800 dark:text-slate-200 min-w-8">{minEmployers}</span>
          </div>
        </div>
      </div>

      {/* Triage Candidates Table */}
      <div className="rounded-xl border border-slate-200 bg-white shadow-xs dark:border-slate-800 dark:bg-slate-900 overflow-hidden">
        <div className="border-b border-slate-200 p-4 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-900/50 flex items-center justify-between">
          <h2 className="text-base font-bold text-slate-900 dark:text-slate-100">
            PostgreSQL Staged Candidates ({candidates.length})
          </h2>
          {candidatesQuery.isLoading && <span className="text-xs text-slate-500">Loading live records...</span>}
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-200 bg-slate-50 text-xs font-semibold text-slate-600 dark:border-slate-800 dark:bg-slate-800/50 dark:text-slate-400">
              <tr>
                <th className="px-4 py-3">Candidate Keyword</th>
                <th className="px-4 py-3">Category</th>
                <th className="px-4 py-3">Employers</th>
                <th className="px-4 py-3">Postings</th>
                <th className="px-4 py-3">Sample Role Context</th>
                <th className="px-4 py-3">Map Alias Target</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3 text-right">Triage Decision</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {candidates.length === 0 ? (
                <tr>
                  <td colSpan={8} className="px-4 py-8 text-center text-sm text-slate-500">
                    No staged candidate skills match current filters. Click <strong>Re-scan PostgreSQL Postings</strong> or <strong>Extract from Job Posting</strong> above to discover new skill candidates.
                  </td>
                </tr>
              ) : (
                candidates.map((c) => (
                  <tr key={c.id} className="hover:bg-slate-50/50 dark:hover:bg-slate-800/40">
                    <td className="px-4 py-3 font-semibold text-slate-900 dark:text-slate-100">
                      <div>{c.term}</div>
                      <div className="text-[11px] font-normal text-slate-500">{c.id}</div>
                    </td>
                    <td className="px-4 py-3 text-xs text-slate-600 dark:text-slate-400">{c.detected_category}</td>
                    <td className="px-4 py-3 font-bold text-indigo-600">{c.employers_count}</td>
                    <td className="px-4 py-3 font-medium text-slate-700 dark:text-slate-300">{c.postings_count}</td>
                    <td className="px-4 py-3 text-xs text-slate-600 dark:text-slate-400">
                      {(c.sample_roles || []).slice(0, 2).join(", ") || "—"}
                    </td>
                    <td className="px-4 py-3 text-xs">
                      {c.status === "Pending" && existingSkills.length > 0 ? (
                        <select
                          aria-label={`Target canonical skill for ${c.term}`}
                          value={aliasTargets[c.id] || ""}
                          onChange={(e) => setAliasTargets((prev) => ({ ...prev, [c.id]: e.target.value }))}
                          className="max-w-44 rounded border border-slate-300 bg-white px-2 py-1 text-xs dark:border-slate-700 dark:bg-slate-800"
                        >
                          <option value="">Select skill for alias...</option>
                          {existingSkills.slice(0, 120).map((s) => (
                            <option key={s.id} value={s.id}>
                              {s.name}
                            </option>
                          ))}
                        </select>
                      ) : c.matched_skill_name ? (
                        <span className="text-blue-700 font-medium">{c.matched_skill_name}</span>
                      ) : (
                        <span className="text-slate-400">—</span>
                      )}
                    </td>
                    <td className="px-4 py-3 text-xs">
                      <span
                        className={`rounded px-2 py-0.5 font-semibold text-[11px] ${
                          c.status === "Pending"
                            ? "bg-amber-50 text-amber-700"
                            : c.status === "Proposed"
                            ? "bg-indigo-50 text-indigo-700"
                            : c.status === "Approved"
                            ? "bg-emerald-50 text-emerald-700"
                            : c.status === "Added as Alias"
                            ? "bg-blue-50 text-blue-700"
                            : "bg-slate-100 text-slate-600"
                        }`}
                      >
                        {c.status}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-right">
                      {c.status === "Pending" ? (
                        <div className="flex items-center justify-end gap-1.5">
                          <button
                            type="button"
                            disabled={busyId === c.id}
                            onClick={() => handleTriage(c, "propose")}
                            className="rounded bg-emerald-50 px-2 py-1 text-xs font-semibold text-emerald-700 hover:bg-emerald-100 disabled:opacity-50"
                          >
                            Propose Skill
                          </button>
                          <button
                            type="button"
                            disabled={busyId === c.id || !aliasTargets[c.id]}
                            onClick={() => handleTriage(c, "alias")}
                            className="rounded bg-blue-50 px-2 py-1 text-xs font-semibold text-blue-700 hover:bg-blue-100 disabled:opacity-40"
                          >
                            Map Alias
                          </button>
                          <button
                            type="button"
                            disabled={busyId === c.id}
                            onClick={() => handleTriage(c, "ignore")}
                            className="rounded px-2 py-1 text-xs text-slate-500 hover:text-slate-700"
                          >
                            Ignore
                          </button>
                        </div>
                      ) : (
                        <span className="text-xs text-slate-400">
                          {c.created_skill_id ? `Created (${c.created_skill_id})` : "Triaged"}
                        </span>
                      )}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
