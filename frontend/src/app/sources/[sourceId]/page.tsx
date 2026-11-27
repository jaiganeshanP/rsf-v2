"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useMemo, useState, type FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Database, Search, ExternalLink, X, AlertTriangle, ShieldCheck } from "lucide-react";
import { api, ApiError, type CollectionRecordOut } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

const STATUS_BADGE: Record<string, string> = {
  APPROVED_PUBLIC: "border-teal-300 bg-teal-50 text-teal-900 dark:border-teal-700 dark:bg-teal-950/60 dark:text-teal-200",
  APPROVED_WITH_RESTRICTIONS: "border-sky-300 bg-sky-50 text-sky-900 dark:border-sky-700 dark:bg-sky-950/60 dark:text-sky-200",
  MANUAL_REVIEW: "border-amber-300 bg-amber-50 text-amber-900 dark:border-amber-700 dark:bg-amber-950/60 dark:text-amber-200",
  AUTHORIZATION_REQUIRED: "border-purple-300 bg-purple-50 text-purple-900 dark:border-purple-700 dark:bg-purple-950/60 dark:text-purple-200",
  BLOCKED: "border-rose-300 bg-rose-50 text-rose-900 dark:border-rose-700 dark:bg-rose-950/60 dark:text-rose-200",
  REJECTED: "border-red-400 bg-red-100 text-red-950 dark:border-red-800 dark:bg-red-950/80 dark:text-red-300",
  DISABLED: "border-slate-300 bg-slate-100 text-slate-700 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-400",
};

export default function SourceDetailPage() {
  const params = useParams<{ sourceId: string }>();
  const sourceId = Number(params?.sourceId || 0);
  const queryClient = useQueryClient();
  const { user, hasPermission } = useAuth();
  const canRead = Boolean(user && hasPermission("collection:read"));
  const canWrite = Boolean(user && hasPermission("collection:write"));

  const detailQuery = useQuery({
    queryKey: ["collection-source-detail", sourceId],
    queryFn: () => api.collection.getSourceDetail(sourceId),
    enabled: canRead && Number.isFinite(sourceId),
  });

  const recordsQuery = useQuery({
    queryKey: ["collection-records", sourceId],
    queryFn: () => api.collection.listRecords(sourceId),
    enabled: canRead && Number.isFinite(sourceId),
  });

  const [itemSelector, setItemSelector] = useState("");
  const [frequency, setFrequency] = useState("weekly");
  const [customHours, setCustomHours] = useState("24");
  const [delaySeconds, setDelaySeconds] = useState("2");
  const [message, setMessage] = useState<string | null>(null);
  const [errMessage, setErrMessage] = useState<string | null>(null);
  const [recordSearch, setRecordSearch] = useState("");
  const [selectedRecord, setSelectedRecord] = useState<CollectionRecordOut | null>(null);

  // Admin Policy Review State
  const [showReviewModal, setShowReviewModal] = useState(false);
  const [reviewDecision, setReviewDecision] = useState<string>("APPROVED_PUBLIC");
  const [reviewNotes, setReviewNotes] = useState<string>("");
  const [reviewDelay, setReviewDelay] = useState<string>("5");

  const rawRecords = recordsQuery.data;
  const records = useMemo<CollectionRecordOut[]>(() => rawRecords || [], [rawRecords]);

  const filteredRecords = useMemo<CollectionRecordOut[]>(() => {
    if (!recordSearch.trim()) return records;
    const q = recordSearch.toLowerCase();
    return records.filter((r: CollectionRecordOut) => {
      const role = (r.normalized?.canonical_role || r.normalized?.raw_title || "").toLowerCase();
      const company = (r.normalized?.normalized_company || r.normalized?.raw_company || "").toLowerCase();
      const skills = (r.normalized?.normalized_skills || []).join(" ").toLowerCase();
      return role.includes(q) || company.includes(q) || skills.includes(q);
    });
  }, [records, recordSearch]);

  const uniqueSkillsCount = useMemo(() => {
    const s = new Set<string>();
    records.forEach((r: CollectionRecordOut) => {
      (r.normalized?.normalized_skills || []).forEach((sk: string) => s.add(sk.toLowerCase()));
    });
    return s.size;
  }, [records]);

  const validatedCount = useMemo(() => {
    return records.filter((r: CollectionRecordOut) => r.normalized?.validation_status === "Validated").length;
  }, [records]);

  useEffect(() => {
    const d = detailQuery.data;
    if (!d) return;
    setFrequency(d.source.crawl_frequency || "weekly");
    if (d.source.custom_interval_hours) {
      setCustomHours(String(d.source.custom_interval_hours));
    }
    if (d.crawler_config) {
      setDelaySeconds(String(d.crawler_config.request_delay_seconds));
    }
    const activeRule = d.extraction_rules.find((r) => r.is_active);
    if (activeRule) setItemSelector(activeRule.item_selector);
  }, [detailQuery.data]);

  const onErr = (err: unknown) => {
    setMessage(null);
    setErrMessage(err instanceof ApiError ? err.message : "Operation failed");
  };

  const refresh = () => {
    void queryClient.invalidateQueries({ queryKey: ["collection-source-detail", sourceId] });
    void queryClient.invalidateQueries({ queryKey: ["collection-overview"] });
    void queryClient.invalidateQueries({ queryKey: ["collection-records", sourceId] });
  };

  const classifyMut = useMutation({
    mutationFn: () => api.collection.classifySource(sourceId, { fetch_live_robots: true }),
    onSuccess: (res) => {
      setErrMessage(null);
      setMessage(`Re-classified permissions: ${res.permission_status}`);
      refresh();
    },
    onError: onErr,
  });

  const testActivateMut = useMutation({
    mutationFn: () => api.collection.testExtractSource(sourceId),
    onSuccess: (res) => {
      setErrMessage(null);
      setMessage(res.reason);
      refresh();
    },
    onError: onErr,
  });

  const crawlMut = useMutation({
    mutationFn: () => api.collection.crawlSource(sourceId),
    onSuccess: (job) => {
      setErrMessage(null);
      setMessage(
        `Executed ${job.job_uid}: ${job.status} (${job.records_extracted} extracted, ${job.records_validated} validated${job.duplicates_found ? `, ${job.duplicates_found} cached/duplicates` : ""}).`
      );
      refresh();
    },
    onError: onErr,
  });

  const reviewSourceMut = useMutation({
    mutationFn: (args: { decision: string; notes?: string; delay?: number }) =>
      api.collection.reviewSource(sourceId, {
        decision: args.decision,
        notes: args.notes,
        crawl_delay_seconds: args.delay,
      }),
    onSuccess: (res) => {
      setErrMessage(null);
      setMessage(
        `Policy decision applied: ${res.permission_status} (Active: ${res.is_active ? "Yes" : "No"}).`
      );
      setShowReviewModal(false);
      setReviewNotes("");
      refresh();
    },
    onError: onErr,
  });

  const retryJobMut = useMutation({
    mutationFn: (jobId: number) => api.collection.retryJob(jobId),
    onSuccess: (job) => {
      setErrMessage(null);
      setMessage(`Retry job ${job.job_uid} scheduled. Status: ${job.status}.`);
      refresh();
    },
    onError: onErr,
  });

  const saveConfigMut = useMutation({
    mutationFn: async () => {
      await api.collection.updateConfig(sourceId, {
        request_delay_seconds: Number(delaySeconds) || 2,
        item_selector: itemSelector.trim() || undefined,
      });
      await api.collection.updateSchedule(sourceId, {
        crawl_frequency: frequency,
        custom_interval_hours: frequency === "custom" ? Number(customHours) || 24 : null,
      });
    },
    onSuccess: () => {
      setErrMessage(null);
      setMessage("Saved crawler rule, rate limit, and schedule configuration.");
      refresh();
    },
    onError: onErr,
  });

  const handleSave = (e: FormEvent) => {
    e.preventDefault();
    saveConfigMut.mutate();
  };

  if (!canRead) {
    return (
      <div className="mx-auto max-w-3xl space-y-4 rounded-xl border border-amber-300 bg-amber-50 p-6 text-sm text-amber-950">
        <h1 className="text-lg font-bold">Super Admin Access Required</h1>
        <p className="text-xs">
          Global Source configuration details are restricted to Super Admin accounts.
        </p>
        <Link href="/" className="inline-block text-xs font-semibold underline">
          ← Back to Role Generator
        </Link>
      </div>
    );
  }

  if (detailQuery.isLoading) {
    return <div className="p-8 text-sm text-slate-600">Loading website source details…</div>;
  }

  if (detailQuery.isError || !detailQuery.data) {
    return (
      <div className="mx-auto max-w-4xl p-6 text-sm text-red-700">
        Unable to load DataSource #{sourceId}.{" "}
        <Link href="/sources" className="underline">
          Back to Global Sources
        </Link>
      </div>
    );
  }

  const { source, permission, crawler_config, health, extraction_rules, recent_jobs, recent_logs } =
    detailQuery.data;

  return (
    <div className="mx-auto max-w-6xl space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <span className="font-mono text-xs text-slate-500">{source.source_uid}</span>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white">{source.name}</h1>
          <p className="text-xs text-slate-600 dark:text-slate-300">
            {source.base_url} · {source.country_code} · {source.language_code} ·{" "}
            {source.category_slug}
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Link
            href="/sources"
            className="rounded-lg border border-slate-300 px-3 py-2 text-xs font-medium hover:bg-slate-50 dark:text-white"
          >
            ← All Sources
          </Link>
          {canWrite && (
            <>
              <button
                type="button"
                onClick={() => {
                  setReviewDecision(source.status === "MANUAL_REVIEW" ? "APPROVED_PUBLIC" : source.status);
                  setShowReviewModal(true);
                }}
                className={`rounded-lg border px-3 py-2 text-xs font-semibold transition ${
                  source.status === "MANUAL_REVIEW"
                    ? "border-amber-400 bg-amber-50 text-amber-900 hover:bg-amber-100 dark:border-amber-600 dark:bg-amber-950/60 dark:text-amber-200"
                    : "border-slate-300 hover:bg-slate-50 dark:text-white"
                }`}
              >
                Admin Review
              </button>
              <button
                type="button"
                onClick={() => classifyMut.mutate()}
                className="rounded-lg border border-slate-300 px-3 py-2 text-xs font-semibold hover:bg-slate-50 dark:text-white"
              >
                Check Permissions
              </button>
              <button
                type="button"
                onClick={() => testActivateMut.mutate()}
                className="rounded-lg border border-teal-400 bg-teal-50 px-3 py-2 text-xs font-semibold text-teal-900"
              >
                Test & Activate
              </button>
              <button
                type="button"
                onClick={() => crawlMut.mutate()}
                className="rounded-lg bg-indigo-600 px-3 py-2 text-xs font-semibold text-white hover:bg-indigo-700 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-600"
              >
                Run Crawl Now
              </button>
            </>
          )}
        </div>
      </div>

      {message && (
        <div className="rounded-xl border border-teal-300 bg-teal-50 p-3 text-xs text-teal-950">
          {message}
        </div>
      )}
      {errMessage && (
        <div role="alert" className="rounded-xl border border-red-300 bg-red-50 p-3 text-xs text-red-900">
          {errMessage}
        </div>
      )}

      {(source.status === "MANUAL_REVIEW" || permission?.permission_status === "MANUAL_REVIEW") && (
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-amber-300 bg-amber-50 p-4 text-xs text-amber-950 dark:border-amber-700 dark:bg-amber-950/50 dark:text-amber-200">
          <div className="flex items-start gap-2.5">
            <AlertTriangle className="h-5 w-5 shrink-0 text-amber-600 mt-0.5" />
            <div>
              <p className="font-bold text-sm text-amber-900 dark:text-amber-200">
                Source Pending Admin Review (status: MANUAL_REVIEW)
              </p>
              <p className="mt-0.5 text-amber-800/90 dark:text-amber-300/90 leading-relaxed">
                Automated crawling is blocked by compliance policy. An authorized Admin or Super Admin must inspect source permissions, robots.txt, and website terms to approve or reject this source.
              </p>
            </div>
          </div>
          {canWrite && (
            <button
              type="button"
              onClick={() => {
                setReviewDecision("APPROVED_PUBLIC");
                setShowReviewModal(true);
              }}
              className="rounded-lg bg-amber-600 px-3.5 py-2 font-semibold text-white shadow-sm hover:bg-amber-700 focus:outline-none"
            >
              Inspect & Review Source
            </button>
          )}
        </div>
      )}

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
        <section className="rsf-card-lift rounded-xl border border-slate-200 bg-white p-5 shadow-sm text-xs space-y-2">
          <h2 className="text-sm font-semibold text-slate-900 dark:text-white">
            Permission & Compliance Classification
          </h2>
          <div>
            <strong>Status:</strong> {permission?.permission_status || source.status} (
            {source.is_active ? "Active" : "Inactive"})
          </div>
          <div>
            <strong>robots.txt:</strong> {permission?.robots_txt_status} (Allowed:{" "}
            {permission?.robots_allowed ? "Yes" : "No"})
          </div>
          <div>
            <strong>Rate Limit:</strong> {permission?.crawl_delay_seconds}s delay ·{" "}
            {permission?.requests_per_minute} req/min
          </div>
          <div>
            <strong>Protection Signals:</strong> Login={String(permission?.requires_login)} · Paywall=
            {String(permission?.has_paywall)} · CAPTCHA={String(permission?.has_captcha)} · Anti-Bot=
            {String(permission?.has_anti_bot)}
          </div>
          <div>
            <strong>Domain Allowlist:</strong> {(permission?.domain_allowlist || []).join(", ")}
          </div>
          <div>
            <strong>Encrypted Credentials:</strong>{" "}
            {crawler_config?.has_encrypted_credentials
              ? `Configured (${crawler_config.credential_hint})`
              : "None (Public Access)"}
          </div>
        </section>

        <section className="rsf-card-lift rounded-xl border border-slate-200 bg-white p-5 shadow-sm text-xs space-y-2">
          <h2 className="text-sm font-semibold text-slate-900 dark:text-white">
            Health & Extraction Rules
          </h2>
          <div>
            <strong>Health Status:</strong> {health?.health_status || "UNKNOWN"} (Consecutive
            Failures: {health?.consecutive_failures ?? 0})
          </div>
          <div>
            <strong>Last HTTP:</strong> {health?.last_http_status ?? "—"} ·{" "}
            <strong>Avg Completeness:</strong> {health?.avg_completeness ?? 0}% ·{" "}
            <strong>Validation Rate:</strong> {health?.validation_rate ?? 0}%
          </div>
          <div>
            <strong>Active Selector Rule:</strong>{" "}
            {extraction_rules.find((r) => r.is_active)?.item_selector || "Default"}
          </div>
          {canWrite && (
            <form onSubmit={handleSave} className="mt-3 space-y-2 border-t border-slate-200 pt-3">
              <div className="flex gap-2">
                <select
                  aria-label="Crawl Frequency"
                  value={frequency}
                  onChange={(e) => setFrequency(e.target.value)}
                  className="w-1/2 rounded border border-slate-300 bg-white px-2 py-1.5 text-xs"
                >
                  <option value="daily">Daily</option>
                  <option value="weekly">Weekly</option>
                  <option value="monthly">Monthly</option>
                  <option value="custom">Custom Hours</option>
                </select>
                {frequency === "custom" && (
                  <input
                    type="number"
                    min={1}
                    value={customHours}
                    onChange={(e) => setCustomHours(e.target.value)}
                    placeholder="Hours"
                    className="w-1/2 rounded border border-slate-300 bg-white px-2 py-1.5 text-xs"
                  />
                )}
                <input
                  type="number"
                  step="0.5"
                  min={1}
                  value={delaySeconds}
                  onChange={(e) => setDelaySeconds(e.target.value)}
                  aria-label="Delay seconds"
                  className="w-1/3 rounded border border-slate-300 bg-white px-2 py-1.5 text-xs"
                />
              </div>
              <input
                value={itemSelector}
                onChange={(e) => setItemSelector(e.target.value)}
                aria-label="CSS Item Selector"
                placeholder="CSS Item Selector"
                className="w-full rounded border border-slate-300 bg-white px-2 py-1.5 text-xs font-mono"
              />
              <button
                type="submit"
                className="rounded bg-[#2563eb] px-3 py-1.5 text-xs font-semibold text-white"
              >
                Save Config & Schedule
              </button>
            </form>
          )}
        </section>
      </div>

      {/* Extracted Market Data & Skills Preview Section */}
      <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-zinc-800 dark:bg-zinc-900">
        <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
          <div>
            <div className="flex items-center gap-2">
              <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-emerald-100 text-emerald-700 dark:bg-emerald-950/60 dark:text-emerald-300">
                <Database className="h-4 w-4" />
              </span>
              <h2 className="text-base font-bold text-slate-900 dark:text-white">
                Harvested Market Data & Skills ({records.length})
              </h2>
            </div>
            <p className="mt-1 text-xs text-slate-500 dark:text-zinc-400">
              Live job postings, skill requirements, and 5-factor quality scores harvested from this source.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <div className="relative">
              <Search className="absolute left-2.5 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-slate-400" />
              <input
                type="text"
                value={recordSearch}
                onChange={(e) => setRecordSearch(e.target.value)}
                placeholder="Search roles or skills..."
                className="h-8 w-56 rounded-lg border border-slate-200 bg-slate-50 pl-8 pr-3 text-xs text-slate-800 placeholder-slate-400 focus:border-emerald-500 focus:bg-white focus:outline-none dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-100 dark:placeholder-zinc-500"
              />
            </div>
            <button
              type="button"
              onClick={() => recordsQuery.refetch()}
              className="inline-flex h-8 items-center gap-1.5 rounded-lg border border-slate-200 px-3 text-xs font-medium text-slate-700 hover:bg-slate-50 dark:border-zinc-700 dark:text-zinc-200 dark:hover:bg-zinc-800"
            >
              Refresh Feed
            </button>
          </div>
        </div>

        {/* Quick summary metric cards */}
        <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-4">
          <div className="rsf-card-lift rounded-xl border border-slate-100 bg-slate-50/70 p-3 dark:border-zinc-800/80 dark:bg-zinc-800/40">
            <div className="text-[11px] font-medium text-slate-500 dark:text-zinc-400">Total Postings</div>
            <div className="mt-1 text-lg font-bold text-slate-900 dark:text-white">{records.length}</div>
          </div>
          <div className="rsf-card-lift rounded-xl border border-slate-100 bg-slate-50/70 p-3 dark:border-zinc-800/80 dark:bg-zinc-800/40">
            <div className="text-[11px] font-medium text-slate-500 dark:text-zinc-400">Validated Records</div>
            <div className="mt-1 text-lg font-bold text-emerald-600 dark:text-emerald-400">{validatedCount}</div>
          </div>
          <div className="rsf-card-lift rounded-xl border border-slate-100 bg-slate-50/70 p-3 dark:border-zinc-800/80 dark:bg-zinc-800/40">
            <div className="text-[11px] font-medium text-slate-500 dark:text-zinc-400">Unique Skills Extracted</div>
            <div className="mt-1 text-lg font-bold text-indigo-600 dark:text-indigo-400">{uniqueSkillsCount}</div>
          </div>
          <div className="rsf-card-lift rounded-xl border border-slate-100 bg-slate-50/70 p-3 dark:border-zinc-800/80 dark:bg-zinc-800/40">
            <div className="text-[11px] font-medium text-slate-500 dark:text-zinc-400">Evidence Quality Avg</div>
            <div className="mt-1 text-lg font-bold text-slate-900 dark:text-white">
              {records.length > 0 && records[0].quality
                ? `${Math.round(records.reduce((acc, r) => acc + (r.quality?.confidence_score || 0), 0) / records.length)}%`
                : "—"}
            </div>
          </div>
        </div>

        {/* Records Table */}
        <div className="mt-4 overflow-x-auto">
          {recordsQuery.isLoading ? (
            <div className="py-8 text-center text-xs text-slate-500">Loading harvested records...</div>
          ) : filteredRecords.length === 0 ? (
            <div className="rounded-xl border border-dashed border-slate-200 py-8 text-center text-xs text-slate-500 dark:border-zinc-800">
              {recordSearch
                ? `No extracted records match "${recordSearch}".`
                : "No data has been harvested yet from this source. Click 'Run Crawl Now' or 'Test & Activate' to collect live postings."}
            </div>
          ) : (
            <table className="min-w-full divide-y divide-slate-200 text-left text-xs dark:divide-zinc-800">
              <thead>
                <tr className="text-[11px] font-semibold uppercase text-slate-500 dark:text-zinc-400">
                  <th className="py-2.5 pr-3">Role & Posting Title</th>
                  <th className="py-2.5 pr-3">Company & Region</th>
                  <th className="py-2.5 pr-3">Harvested Skills</th>
                  <th className="py-2.5 pr-3">Status</th>
                  <th className="py-2.5 pr-3">Confidence</th>
                  <th className="py-2.5">Collected</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-zinc-800/60">
                {filteredRecords.map((rec) => {
                  const role = rec.normalized?.canonical_role || rec.normalized?.raw_title || "Unnamed Posting";
                  const company = rec.normalized?.normalized_company || rec.normalized?.raw_company || "Unknown Org";
                  const country = rec.normalized?.normalized_country || "Global";
                  const skills = rec.normalized?.normalized_skills || [];
                  const validation = rec.normalized?.validation_status || (rec.is_duplicate ? "Duplicate" : "Pending");
                  const conf = rec.quality?.confidence_score;
                  const dateStr = rec.normalized?.posted_date || rec.collected_at.slice(0, 10);

                  return (
                    <tr
                      key={rec.id}
                      onClick={() => setSelectedRecord(rec)}
                      className="cursor-pointer transition hover:bg-slate-50/80 dark:hover:bg-zinc-800/50"
                    >
                      <td className="py-2.5 pr-3">
                        <div className="font-semibold text-slate-900 dark:text-white flex items-center gap-1.5">
                          <span>{role}</span>
                          {rec.source_url && (
                            <a
                              href={rec.source_url}
                              target="_blank"
                              rel="noreferrer"
                              onClick={(e) => e.stopPropagation()}
                              className="text-slate-400 hover:text-emerald-600 transition"
                              title="Open original posting"
                            >
                              <ExternalLink className="h-3 w-3" />
                            </a>
                          )}
                        </div>
                        <div className="font-mono text-[10px] text-slate-400">{rec.record_uid}</div>
                      </td>
                      <td className="py-2.5 pr-3">
                        <div className="text-slate-800 dark:text-zinc-200">{company}</div>
                        <div className="text-[11px] text-slate-400">{country}</div>
                      </td>
                      <td className="py-2.5 pr-3 max-w-xs">
                        <div className="flex flex-wrap gap-1">
                          {skills.length === 0 ? (
                            <span className="text-[11px] text-slate-400">—</span>
                          ) : (
                            skills.slice(0, 4).map((sk) => (
                              <span
                                key={sk}
                                className="inline-flex items-center rounded-md bg-emerald-50 px-1.5 py-0.5 text-[10px] font-medium text-emerald-800 ring-1 ring-inset ring-emerald-600/20 dark:bg-emerald-950/40 dark:text-emerald-300"
                              >
                                {sk}
                              </span>
                            ))
                          )}
                          {skills.length > 4 && (
                            <span className="inline-flex items-center rounded-md bg-slate-100 px-1.5 py-0.5 text-[10px] text-slate-600 dark:bg-zinc-800 dark:text-zinc-400">
                              +{skills.length - 4}
                            </span>
                          )}
                        </div>
                      </td>
                      <td className="py-2.5 pr-3">
                        <span
                          className={`inline-flex items-center rounded-full px-2 py-0.5 text-[10px] font-medium ${
                            validation === "Validated"
                              ? "bg-emerald-100 text-emerald-800 dark:bg-emerald-950/60 dark:text-emerald-300"
                              : rec.is_duplicate
                              ? "bg-slate-100 text-slate-700 dark:bg-zinc-800 dark:text-zinc-300"
                              : "bg-amber-100 text-amber-800 dark:bg-amber-950/60 dark:text-amber-300"
                          }`}
                        >
                          {validation}
                        </span>
                      </td>
                      <td className="py-2.5 pr-3">
                        {conf !== undefined ? (
                          <span className="font-medium text-slate-700 dark:text-zinc-300">
                            {conf.toFixed(1)}%
                          </span>
                        ) : (
                          <span className="text-slate-400">—</span>
                        )}
                      </td>
                      <td className="py-2.5 font-mono text-[11px] text-slate-500 dark:text-zinc-400">
                        {dateStr}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          )}
        </div>
      </section>

      {/* Record Inspection Slide-over / Modal */}
      {selectedRecord && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4 backdrop-blur-sm">
          <div className="w-full max-w-xl rounded-2xl border border-slate-200 bg-white p-6 shadow-2xl dark:border-zinc-800 dark:bg-zinc-900">
            <div className="flex items-start justify-between gap-4">
              <div>
                <span className="font-mono text-xs text-slate-400">{selectedRecord.record_uid}</span>
                <h3 className="text-lg font-bold text-slate-900 dark:text-white">
                  {selectedRecord.normalized?.canonical_role || selectedRecord.normalized?.raw_title || "Extracted Record"}
                </h3>
                <p className="text-xs text-slate-500">
                  {selectedRecord.normalized?.normalized_company || "Unknown Company"} ·{" "}
                  {selectedRecord.normalized?.normalized_country || "Global"}
                </p>
              </div>
              <button
                type="button"
                onClick={() => setSelectedRecord(null)}
                className="rounded-lg p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-700 dark:hover:bg-zinc-800"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            <div className="mt-5 space-y-4 text-xs">
              <div>
                <h4 className="font-semibold text-slate-700 dark:text-zinc-300">Harvested Skills ({selectedRecord.normalized?.normalized_skills.length || 0})</h4>
                <div className="mt-1.5 flex flex-wrap gap-1.5">
                  {(selectedRecord.normalized?.normalized_skills || []).map((sk) => (
                    <span
                      key={sk}
                      className="rounded-lg bg-emerald-50 px-2.5 py-1 text-xs font-medium text-emerald-800 ring-1 ring-inset ring-emerald-600/20 dark:bg-emerald-950/40 dark:text-emerald-300"
                    >
                      {sk}
                    </span>
                  ))}
                </div>
              </div>

              {selectedRecord.quality && (
                <div className="rounded-xl border border-slate-100 bg-slate-50/70 p-3 dark:border-zinc-800 dark:bg-zinc-800/40">
                  <h4 className="font-semibold text-slate-700 dark:text-zinc-300">5-Factor Data Quality Assessment</h4>
                  <div className="mt-2 grid grid-cols-3 gap-2 text-center text-[11px]">
                    <div className="rounded bg-white p-1.5 dark:bg-zinc-900">
                      <div className="text-slate-400">Completeness</div>
                      <div className="font-bold text-slate-900 dark:text-white">{selectedRecord.quality.completeness_score}%</div>
                    </div>
                    <div className="rounded bg-white p-1.5 dark:bg-zinc-900">
                      <div className="text-slate-400">Validity</div>
                      <div className="font-bold text-slate-900 dark:text-white">{selectedRecord.quality.validity_score}%</div>
                    </div>
                    <div className="rounded bg-white p-1.5 dark:bg-zinc-900">
                      <div className="text-slate-400">Reliability</div>
                      <div className="font-bold text-slate-900 dark:text-white">{selectedRecord.quality.reliability_score}%</div>
                    </div>
                    <div className="rounded bg-white p-1.5 dark:bg-zinc-900">
                      <div className="text-slate-400">Freshness</div>
                      <div className="font-bold text-slate-900 dark:text-white">{selectedRecord.quality.freshness_score}%</div>
                    </div>
                    <div className="rounded bg-white p-1.5 dark:bg-zinc-900">
                      <div className="text-slate-400">Verification</div>
                      <div className="font-bold text-slate-900 dark:text-white">{selectedRecord.quality.verification_score}%</div>
                    </div>
                    <div className="rounded bg-emerald-50 p-1.5 text-emerald-900 dark:bg-emerald-950/60 dark:text-emerald-200">
                      <div>Confidence</div>
                      <div className="font-bold">{selectedRecord.quality.confidence_score.toFixed(1)}%</div>
                    </div>
                  </div>
                  <p className="mt-2 text-[10px] text-slate-400">
                    {selectedRecord.quality.confidence_explanation}
                  </p>
                </div>
              )}

              <div className="flex items-center justify-between border-t border-slate-100 pt-3 dark:border-zinc-800">
                <span className="font-mono text-slate-400">Collected: {new Date(selectedRecord.collected_at).toLocaleString()}</span>
                {selectedRecord.source_url && (
                  <a
                    href={selectedRecord.source_url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1 rounded-lg bg-emerald-600 px-3 py-1.5 font-semibold text-white hover:bg-emerald-700"
                  >
                    <span>View Original Posting</span>
                    <ExternalLink className="h-3.5 w-3.5" />
                  </a>
                )}
              </div>
            </div>
          </div>
        </div>
      )}

      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm text-xs">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-sm font-semibold text-slate-900 dark:text-white">Recent Crawl Jobs</h2>
            <p className="mt-0.5 text-[11px] text-slate-500">
              Audit trail of automated and manual crawls, policy enforcement, and extraction results.
            </p>
          </div>
        </div>
        <div className="mt-3 overflow-x-auto">
          <table className="min-w-full divide-y divide-slate-200 text-left">
            <thead>
              <tr className="text-[11px] uppercase text-slate-500 bg-slate-50">
                <th className="py-2 px-3">Job UID</th>
                <th className="py-2 px-3">Source & URL</th>
                <th className="py-2 px-3">Source Status</th>
                <th className="py-2 px-3">Job Status</th>
                <th className="py-2 px-3">Pages</th>
                <th className="py-2 px-3">Records</th>
                <th className="py-2 px-3">Policy Reason / Summary</th>
                <th className="py-2 px-3">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {recent_jobs.map((j) => (
                <tr key={j.id} className="hover:bg-slate-50/70 transition-colors">
                  <td className="py-2 px-3 font-mono text-[11px]">{j.job_uid}</td>
                  <td className="py-2 px-3 max-w-[200px]">
                    <div className="font-semibold text-slate-800 dark:text-slate-200 truncate">
                      {j.source_name || source.name}
                    </div>
                    <a
                      href={j.source_url || source.base_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="inline-flex items-center gap-1 font-mono text-[10px] text-slate-500 hover:text-indigo-600 truncate max-w-full"
                    >
                      <span className="truncate">{j.domain || source.domain}</span>
                      <ExternalLink className="h-2.5 w-2.5 shrink-0" />
                    </a>
                  </td>
                  <td className="py-2 px-3">
                    <span
                      className={`inline-block rounded-full border px-2 py-0.5 text-[10px] font-semibold ${
                        STATUS_BADGE[j.source_status || source.status] ?? STATUS_BADGE.MANUAL_REVIEW
                      }`}
                    >
                      {j.source_status || source.status}
                    </span>
                  </td>
                  <td className="py-2 px-3">
                    <span
                      className={`inline-block rounded px-2 py-0.5 text-[10px] font-bold ${
                        j.status === "SUCCEEDED"
                          ? "bg-teal-100 text-teal-800 dark:bg-teal-950 dark:text-teal-300"
                          : j.status === "BLOCKED_BY_POLICY"
                            ? "bg-amber-100 text-amber-900 border border-amber-300 dark:bg-amber-950/80 dark:text-amber-300"
                            : j.status === "FAILED"
                              ? "bg-red-100 text-red-900 border border-red-300 dark:bg-red-950 dark:text-red-300"
                              : "bg-slate-100 text-slate-800 dark:bg-slate-800 dark:text-slate-300"
                      }`}
                    >
                      {j.status}
                    </span>
                  </td>
                  <td className="py-2 px-3">{j.pages_fetched}</td>
                  <td className="py-2 px-3">
                    {j.records_extracted} ({j.records_validated} valid, {j.duplicates_found} dup)
                  </td>
                  <td className="py-2 px-3 max-w-[280px]">
                    {j.status === "BLOCKED_BY_POLICY" ? (
                      <div className="rounded-lg border border-amber-300 bg-amber-50/90 p-2 text-[11px] text-amber-950 dark:border-amber-700 dark:bg-amber-950/40 dark:text-amber-200">
                        <div className="flex items-center gap-1 font-semibold text-amber-800 dark:text-amber-300">
                          <AlertTriangle className="h-3 w-3 shrink-0" />
                          <span>Blocked by Policy</span>
                        </div>
                        <p className="mt-0.5 leading-relaxed">{j.error_summary}</p>
                      </div>
                    ) : (
                      <span className="text-slate-600 dark:text-slate-300 text-[11px]">
                        {j.error_summary || "—"}
                      </span>
                    )}
                  </td>
                  <td className="py-2 px-3 whitespace-nowrap">
                    {canWrite && (j.status === "BLOCKED_BY_POLICY" || j.status === "FAILED") && (
                      <>
                        {j.is_retry_eligible ? (
                          <button
                            type="button"
                            onClick={() => retryJobMut.mutate(j.id)}
                            disabled={retryJobMut.isPending}
                            className="rounded bg-indigo-600 px-2 py-1 text-[11px] font-semibold text-white hover:bg-indigo-700 disabled:opacity-50"
                          >
                            {retryJobMut.isPending ? "Retrying…" : "Retry Crawl"}
                          </button>
                        ) : (
                          <button
                            type="button"
                            disabled
                            title={j.retry_ineligible_reason || "Source status is ineligible for retry"}
                            className="cursor-not-allowed rounded border border-slate-300 bg-slate-100 px-2 py-1 text-[11px] font-medium text-slate-400 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-500"
                          >
                            Retry Disabled
                          </button>
                        )}
                      </>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm text-xs">
        <h2 className="text-sm font-semibold text-slate-900 dark:text-white">
          Operational & Error Logs
        </h2>
        <div className="mt-3 space-y-2">
          {recent_logs.length === 0 ? (
            <p className="text-slate-500">No logs recorded yet for this source.</p>
          ) : (
            recent_logs.map((lg) => (
              <div key={lg.id} className="rounded border border-slate-200 p-2.5">
                <span className="font-semibold">
                  [{lg.level}] {lg.category}
                </span>
                : {lg.message}
                {lg.suggested_action && (
                  <div className="mt-0.5 text-amber-800 dark:text-amber-300">
                    Suggested Action: {lg.suggested_action}
                  </div>
                )}
              </div>
            ))
          )}
        </div>
      </section>

      {/* Admin Policy Review Modal */}
      {showReviewModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4 backdrop-blur-sm">
          <div className="relative w-full max-w-xl rounded-2xl border border-slate-200 bg-white p-6 shadow-2xl dark:border-slate-800 dark:bg-slate-900">
            <button
              type="button"
              onClick={() => setShowReviewModal(false)}
              className="absolute right-4 top-4 rounded-lg p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-600 dark:hover:bg-slate-800"
            >
              <X className="h-5 w-5" />
            </button>

            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600 dark:bg-indigo-950/60 dark:text-indigo-400">
                <ShieldCheck className="h-6 w-6" />
              </div>
              <div>
                <h3 className="text-base font-bold text-slate-900 dark:text-white">
                  Admin Source Policy Review & Compliance Authorization
                </h3>
                <p className="text-xs text-slate-500">
                  Inspect source permissions, robots.txt compliance, and decide collection authorization.
                </p>
              </div>
            </div>

            <div className="mt-4 rounded-xl border border-slate-100 bg-slate-50 p-3 text-xs space-y-1.5 dark:border-slate-800 dark:bg-slate-800/50">
              <div className="flex items-center justify-between">
                <span className="font-semibold text-slate-700 dark:text-slate-200">{source.name}</span>
                <span
                  className={`inline-block rounded-full border px-2 py-0.5 text-[10px] font-semibold ${
                    STATUS_BADGE[source.status] ?? STATUS_BADGE.MANUAL_REVIEW
                  }`}
                >
                  Current: {source.status}
                </span>
              </div>
              <div className="text-slate-500 font-mono text-[11px]">Domain: {source.domain}</div>
              <div className="text-slate-500 text-[11px] truncate">
                Target URL:{" "}
                <a
                  href={source.base_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-indigo-600 underline dark:text-sky-400"
                >
                  {source.base_url}
                </a>
              </div>
            </div>

            <form
              onSubmit={(e) => {
                e.preventDefault();
                if (!reviewNotes.trim()) {
                  setErrMessage("Review notes / policy justification are required for audit history.");
                  return;
                }
                reviewSourceMut.mutate({
                  decision: reviewDecision,
                  notes: reviewNotes.trim(),
                  delay: Number(reviewDelay) || 5,
                });
              }}
              className="mt-4 space-y-4 text-xs"
            >
              <div>
                <label className="block font-semibold text-slate-800 dark:text-slate-200">
                  Policy Decision:
                </label>
                <div className="mt-2 space-y-2">
                  {[
                    {
                      id: "APPROVED_PUBLIC",
                      title: "Approve Public Collection",
                      desc: "Source allows crawling via robots.txt and has no login, paywall, or anti-bot blocks.",
                      color: "border-teal-300 bg-teal-50/50 dark:border-teal-700 dark:bg-teal-950/30",
                    },
                    {
                      id: "APPROVED_WITH_RESTRICTIONS",
                      title: "Approve With Restrictions",
                      desc: "Permitted with strict crawl delay (≥ 5s) and rate-limit controls.",
                      color: "border-sky-300 bg-sky-50/50 dark:border-sky-700 dark:bg-sky-950/30",
                    },
                    {
                      id: "REJECTED",
                      title: "Reject Source",
                      desc: "Terms of service prohibit automated collection or content is disallowed. Blocks all crawling.",
                      color: "border-red-300 bg-red-50/50 dark:border-red-700 dark:bg-red-950/30",
                    },
                    {
                      id: "DISABLED",
                      title: "Disable Source",
                      desc: "Deactivate source crawling temporarily without deleting historical evidence.",
                      color: "border-slate-300 bg-slate-100/50 dark:border-slate-700 dark:bg-slate-800/30",
                    },
                    {
                      id: "MANUAL_REVIEW",
                      title: "Keep in Manual Review",
                      desc: "Retain pending status for legal inquiry or unverified robots.txt directives.",
                      color: "border-amber-300 bg-amber-50/50 dark:border-amber-700 dark:bg-amber-950/30",
                    },
                  ].map((opt) => (
                    <label
                      key={opt.id}
                      className={`flex cursor-pointer items-start gap-3 rounded-xl border p-3 transition ${opt.color} ${
                        reviewDecision === opt.id
                          ? "ring-2 ring-indigo-600 dark:ring-indigo-400 font-semibold"
                          : "opacity-80 hover:opacity-100"
                      }`}
                    >
                      <input
                        type="radio"
                        name="decision"
                        value={opt.id}
                        checked={reviewDecision === opt.id}
                        onChange={(e) => setReviewDecision(e.target.value)}
                        className="mt-0.5"
                      />
                      <div>
                        <div className="font-semibold text-slate-900 dark:text-white">{opt.title}</div>
                        <div className="text-[11px] text-slate-600 dark:text-slate-300 font-normal">
                          {opt.desc}
                        </div>
                      </div>
                    </label>
                  ))}
                </div>
              </div>

              {reviewDecision === "APPROVED_WITH_RESTRICTIONS" && (
                <div>
                  <label className="block font-semibold text-slate-800 dark:text-slate-200">
                    Enforced Crawl Delay (seconds):
                  </label>
                  <input
                    type="number"
                    min="1"
                    max="120"
                    value={reviewDelay}
                    onChange={(e) => setReviewDelay(e.target.value)}
                    className="mt-1 w-full rounded-lg border border-slate-300 p-2 text-xs"
                  />
                </div>
              )}

              <div>
                <label className="block font-semibold text-slate-800 dark:text-slate-200">
                  Review Justification & Audit Notes (Recorded with reviewer ID & timestamp):
                </label>
                <textarea
                  rows={3}
                  required
                  value={reviewNotes}
                  onChange={(e) => setReviewNotes(e.target.value)}
                  placeholder="Explain why this decision complies with robots.txt, website terms, and data licensing policies..."
                  className="mt-1 w-full rounded-lg border border-slate-300 p-2 text-xs"
                />
              </div>

              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowReviewModal(false)}
                  className="rounded-lg border border-slate-300 px-4 py-2 text-xs font-medium hover:bg-slate-100"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={reviewSourceMut.isPending}
                  className="rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700 disabled:opacity-50"
                >
                  {reviewSourceMut.isPending ? "Saving Decision…" : "Save Policy Decision"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

