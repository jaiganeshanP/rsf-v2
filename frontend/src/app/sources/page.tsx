"use client";

import Link from "next/link";
import { useState, type FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ExternalLink, AlertTriangle, ShieldCheck, X } from "lucide-react";
import { api, ApiError } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

type DashboardTab =
  | "sources"
  | "register"
  | "reviews"
  | "jobs"
  | "quality"
  | "logs";

const STATUS_BADGE: Record<string, string> = {
  APPROVED_PUBLIC: "border-teal-300 bg-teal-50 text-teal-900 dark:border-teal-700 dark:bg-teal-950/60 dark:text-teal-200",
  APPROVED_WITH_RESTRICTIONS: "border-sky-300 bg-sky-50 text-sky-900 dark:border-sky-700 dark:bg-sky-950/60 dark:text-sky-200",
  MANUAL_REVIEW: "border-amber-300 bg-amber-50 text-amber-900 dark:border-amber-700 dark:bg-amber-950/60 dark:text-amber-200",
  AUTHORIZATION_REQUIRED: "border-purple-300 bg-purple-50 text-purple-900 dark:border-purple-700 dark:bg-purple-950/60 dark:text-purple-200",
  BLOCKED: "border-rose-300 bg-rose-50 text-rose-900 dark:border-rose-700 dark:bg-rose-950/60 dark:text-rose-200",
  REJECTED: "border-red-400 bg-red-100 text-red-950 dark:border-red-800 dark:bg-red-950/80 dark:text-red-300",
  DISABLED: "border-slate-300 bg-slate-100 text-slate-700 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-400",
};

export default function GlobalSourcesDashboardPage() {
  const queryClient = useQueryClient();
  const { user, hasPermission } = useAuth();
  const canReadOps = Boolean(user && hasPermission("collection:read"));
  const canWriteOps = Boolean(user && hasPermission("collection:write"));

  const [tab, setTab] = useState<DashboardTab>("sources");
  const [country, setCountry] = useState("");
  const [category, setCategory] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [methodFilter, setMethodFilter] = useState("");
  const [dataTypeFilter, setDataTypeFilter] = useState("");
  const [updatedAfter, setUpdatedAfter] = useState("");
  const [searchQ, setSearchQ] = useState("");
  const [offset, setOffset] = useState(0);
  const limit = 25;

  // Registration form
  const [regName, setRegName] = useState("");
  const [regUrl, setRegUrl] = useState("");
  const [regCountry, setRegCountry] = useState("US");
  const [regLanguage, setRegLanguage] = useState("en");
  const [regCategory, setRegCategory] = useState("job_portals");
  const [regMethod, setRegMethod] = useState("html_parser");
  const [regDataType, setRegDataType] = useState("job_postings");
  const [regFreq, setRegFreq] = useState("weekly");
  const [regNotes, setRegNotes] = useState("");
  const [regCred, setRegCred] = useState("");

  const [feedback, setFeedback] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Admin Policy Review Modal State
  interface ReviewTarget {
    id: number;
    name: string;
    domain: string;
    base_url: string;
    status: string;
    permission_status?: string;
  }
  const [reviewModalSource, setReviewModalSource] = useState<ReviewTarget | null>(null);
  const [reviewDecision, setReviewDecision] = useState<string>("APPROVED_PUBLIC");
  const [reviewNotes, setReviewNotes] = useState<string>("");
  const [reviewDelay, setReviewDelay] = useState<string>("5");

  const overviewQuery = useQuery({
    queryKey: ["collection-overview"],
    queryFn: api.collection.getOverview,
    enabled: canReadOps,
  });

  const lookupsQuery = useQuery({
    queryKey: ["collection-lookups"],
    queryFn: api.collection.getLookups,
    enabled: canReadOps,
  });

  const sourcesQuery = useQuery({
    queryKey: [
      "collection-sources",
      country,
      category,
      statusFilter,
      methodFilter,
      dataTypeFilter,
      updatedAfter,
      searchQ,
      offset,
    ],
    queryFn: () =>
      api.collection.listSources({
        country,
        category,
        status: statusFilter,
        collection_method: methodFilter,
        data_type: dataTypeFilter,
        updated_after: updatedAfter,
        q: searchQ,
        limit,
        offset,
      }),
    enabled: canReadOps,
  });

  const reviewsQuery = useQuery({
    queryKey: ["collection-reviews"],
    queryFn: () => api.collection.listReviewQueue("ALL"),
    enabled: canReadOps && tab === "reviews",
  });

  const jobsQuery = useQuery({
    queryKey: ["collection-jobs"],
    queryFn: () => api.collection.listJobs(),
    enabled: canReadOps && tab === "jobs",
  });

  const recordsQuery = useQuery({
    queryKey: ["collection-records"],
    queryFn: () => api.collection.listRecords(),
    enabled: canReadOps && tab === "quality",
  });

  const logsQuery = useQuery({
    queryKey: ["collection-logs"],
    queryFn: () => api.collection.listLogs(),
    enabled: canReadOps && tab === "logs",
  });

  const invalidateAll = () => {
    void queryClient.invalidateQueries({ queryKey: ["collection-overview"] });
    void queryClient.invalidateQueries({ queryKey: ["collection-sources"] });
    void queryClient.invalidateQueries({ queryKey: ["collection-reviews"] });
    void queryClient.invalidateQueries({ queryKey: ["collection-jobs"] });
    void queryClient.invalidateQueries({ queryKey: ["collection-records"] });
    void queryClient.invalidateQueries({ queryKey: ["collection-logs"] });
  };

  const handleMutationError = (err: unknown) => {
    setFeedback(null);
    if (err instanceof ApiError) {
      setErrorMsg(err.message);
    } else {
      setErrorMsg(err instanceof Error ? err.message : "Operation failed");
    }
  };

  const registerMutation = useMutation({
    mutationFn: api.collection.registerSource,
    onSuccess: (res) => {
      setErrorMsg(null);
      setFeedback(
        `Registered ${res.source.name} (${res.source.domain}) with initial status ${res.source.status}. Classify permissions and run a live test extraction before activating.`
      );
      setRegName("");
      setRegUrl("");
      setRegNotes("");
      setRegCred("");
      invalidateAll();
      setTab("sources");
    },
    onError: handleMutationError,
  });

  const classifyMutation = useMutation({
    mutationFn: (sourceId: number) =>
      api.collection.classifySource(sourceId, { fetch_live_robots: true }),
    onSuccess: (res) => {
      setErrorMsg(null);
      setFeedback(`Classified source #${res.source_id} as ${res.permission_status}.`);
      invalidateAll();
    },
    onError: handleMutationError,
  });

  const testActivateMutation = useMutation({
    mutationFn: (sourceId: number) => api.collection.testExtractSource(sourceId),
    onSuccess: (res) => {
      setErrorMsg(null);
      setFeedback(res.reason);
      invalidateAll();
    },
    onError: handleMutationError,
  });

  const crawlMutation = useMutation({
    mutationFn: (sourceId: number) => api.collection.crawlSource(sourceId),
    onSuccess: (job) => {
      setErrorMsg(null);
      setFeedback(
        `Crawl ${job.job_uid}: ${job.status} (${job.pages_fetched} page(s), ${job.records_extracted} record(s), ${job.duplicates_found} dup(s)).`
      );
      invalidateAll();
    },
    onError: handleMutationError,
  });

  const reviewDecisionMutation = useMutation({
    mutationFn: ({ uid, approve }: { uid: string; approve: boolean }) =>
      api.collection.decideReview(uid, {
        approve,
        resolution_note: approve
          ? "Approved candidate rule via Global Source Management Dashboard"
          : "Rejected candidate rule update",
      }),
    onSuccess: (res) => {
      setErrorMsg(null);
      setFeedback(`Review ${res.review_uid} updated to ${res.status}.`);
      invalidateAll();
    },
    onError: handleMutationError,
  });

  const runDueMutation = useMutation({
    mutationFn: () => api.collection.runDueCrawls(),
    onSuccess: (res) => {
      setErrorMsg(null);
      setFeedback(`Executed ${res.executed} due scheduled crawl job(s).`);
      invalidateAll();
    },
    onError: handleMutationError,
  });

  const cancelJobMutation = useMutation({
    mutationFn: (jobId: number) => api.collection.cancelJob(jobId),
    onSuccess: (job) => {
      setErrorMsg(null);
      setFeedback(`Job ${job.job_uid} status: ${job.status}.`);
      invalidateAll();
    },
    onError: handleMutationError,
  });

  const retryJobMutation = useMutation({
    mutationFn: (jobId: number) => api.collection.retryJob(jobId),
    onSuccess: (job) => {
      setErrorMsg(null);
      setFeedback(`Retry job ${job.job_uid} scheduled. Status: ${job.status}.`);
      invalidateAll();
    },
    onError: handleMutationError,
  });

  const reviewSourceMutation = useMutation({
    mutationFn: (args: { sourceId: number; decision: string; notes?: string; delay?: number }) =>
      api.collection.reviewSource(args.sourceId, {
        decision: args.decision,
        notes: args.notes,
        crawl_delay_seconds: args.delay,
      }),
    onSuccess: (res) => {
      setErrorMsg(null);
      setFeedback(
        `Source '${res.source_name}' policy decision applied: ${res.permission_status} (Active: ${
          res.is_active ? "Yes" : "No"
        }).`
      );
      setReviewModalSource(null);
      setReviewNotes("");
      invalidateAll();
    },
    onError: handleMutationError,
  });

  const handleRegister = (e: FormEvent) => {
    e.preventDefault();
    setFeedback(null);
    setErrorMsg(null);
    registerMutation.mutate({
      name: regName.trim(),
      base_url: regUrl.trim(),
      country_code: regCountry,
      language_code: regLanguage,
      category_slug: regCategory,
      collection_method: regMethod,
      data_type: regDataType,
      crawl_frequency: regFreq,
      notes: regNotes.trim() || undefined,
      raw_credential: regCred.trim() || undefined,
    });
  };

  const ov = overviewQuery.data;

  if (!canReadOps) {
    return (
      <div className="mx-auto max-w-3xl space-y-4 rounded-xl border border-amber-300 bg-amber-50 p-6 text-sm text-amber-950">
        <h1 className="text-lg font-bold">Super Admin Access Required</h1>
        <p className="text-xs leading-relaxed">
          Global Source Management is restricted to Super Admin accounts. Other roles can view
          approved market evidence and skill frameworks from the Role Generator and Market Data
          pages.
        </p>
        <div className="flex flex-wrap gap-3 text-xs font-semibold">
          <Link href="/login" className="rounded-lg bg-indigo-600 px-3 py-2 text-white hover:bg-indigo-700">
            Sign in as Super Admin
          </Link>
          <Link href="/" className="rounded-lg border border-amber-400 px-3 py-2 hover:bg-amber-100">
            ← Back to Role Generator
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-7xl space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b border-slate-200 pb-6 dark:border-zinc-800">
        <div>
          <div className="flex items-center gap-2.5 mb-1">
            <div className="p-2.5 bg-indigo-50 text-indigo-600 rounded-xl border border-indigo-200 dark:bg-indigo-950/50 dark:border-indigo-800/60 dark:text-indigo-400">
              <ShieldCheck className="w-6 h-6" />
            </div>
            <h1 className="text-2xl md:text-3xl font-extrabold tracking-tight text-slate-900 dark:text-white">
              Global Evidence Sources
            </h1>
            <span className="rounded-full bg-indigo-100 px-2.5 py-0.5 text-xs font-bold text-indigo-700 dark:bg-indigo-900/60 dark:text-indigo-300">
              Collection Engine
            </span>
          </div>
          <p className="text-xs text-slate-600 dark:text-slate-400 max-w-2xl">
            Discover, permission-classify, crawl, normalize, and score evidence quality across 500+ worldwide sources without bypassing access restrictions.
          </p>
        </div>
        <Link
          href="/"
          className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 shadow-2xs hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200"
        >
          ← Back to Role Generator
        </Link>
      </div>

      {!canWriteOps && (
        <div className="rounded-2xl border border-amber-200 bg-amber-50/70 p-4 text-xs font-medium text-amber-900 dark:border-amber-900/60 dark:bg-amber-950/40 dark:text-amber-300">
          You are viewing public registry metrics in read-only mode.{" "}
          <Link href="/login" className="font-bold underline">
            Sign in as Platform Admin or HR Admin
          </Link>{" "}
          to register sources, run permission checks, test-activate crawlers, approve self-healing rules, or inspect error logs.
        </div>
      )}

      {feedback && (
        <div className="rounded-2xl border border-teal-200 bg-teal-50 px-4 py-3 text-xs font-semibold text-teal-900 dark:border-teal-900/50 dark:bg-teal-950/40 dark:text-teal-300">
          {feedback}
        </div>
      )}
      {errorMsg && (
        <div role="alert" className="rounded-2xl border border-rose-200 bg-rose-50 px-4 py-3 text-xs font-semibold text-rose-900 dark:border-rose-900/50 dark:bg-rose-950/40 dark:text-rose-300">
          {errorMsg}
        </div>
      )}

      {/* Overview KPIs & Source Status Indicators */}
      <section className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
        {[
          { label: "Total Registered", val: ov?.total_registered_websites ?? "—", badgeColor: "" },
          { label: "Approved Sources", val: ov?.approved_sources ?? "—", badgeColor: "text-teal-600 dark:text-teal-400" },
          { label: "Pending Review", val: ov?.manual_review_sources ?? "—", badgeColor: "text-amber-600 dark:text-amber-400" },
          { label: "Rejected Sources", val: ov?.rejected_sources ?? "—", badgeColor: "text-red-600 dark:text-red-400" },
          { label: "Disabled Sources", val: ov?.disabled_sources ?? "—", badgeColor: "text-slate-500 dark:text-slate-400" },
          { label: "Active Crawling", val: ov?.active_sources ?? "—", badgeColor: "text-indigo-600 dark:text-indigo-400" },
          { label: "Restricted / Blocked", val: ov?.restricted_sources ?? "—", badgeColor: "text-rose-600 dark:text-rose-400" },
          { label: "Failed / Degraded", val: ov?.failed_sources ?? "—", badgeColor: "" },
          { label: "Pages Collected", val: ov?.total_pages_collected ?? "—", badgeColor: "" },
          { label: "Records Extracted", val: ov?.total_records_extracted ?? "—", badgeColor: "" },
          {
            label: "Validation Rate",
            val: ov ? `${ov.data_validation_rate}%` : "—",
            badgeColor: "text-emerald-600 dark:text-emerald-400",
          },
          {
            label: "Avg Completeness",
            val: ov ? `${ov.extraction_completeness}%` : "—",
            badgeColor: "text-blue-600 dark:text-blue-400",
          },
        ].map((kpi) => (
          <div
            key={kpi.label}
            className="rounded-2xl border border-slate-200 bg-white p-4 shadow-2xs dark:border-zinc-800 dark:bg-zinc-900 transition-all hover:shadow-md hover:-translate-y-0.5"
          >
            <div className="text-[10px] font-bold uppercase tracking-wider text-slate-400 dark:text-zinc-500">
              {kpi.label}
            </div>
            <div className={`mt-1.5 text-xl font-black text-slate-900 dark:text-white ${kpi.badgeColor}`}>
              {kpi.val}
            </div>
          </div>
        ))}
      </section>

      {ov && (
        <div className="flex flex-wrap items-center gap-6 rounded-2xl border border-slate-200 bg-white px-5 py-3 text-xs text-slate-600 shadow-2xs dark:border-zinc-800 dark:bg-zinc-900 dark:text-zinc-300">
          <span className="flex items-center gap-1.5">
            <span className="font-semibold text-slate-500 dark:text-zinc-400">Last Successful Crawl:</span>{" "}
            <span className="font-bold text-slate-800 dark:text-zinc-200">
              {ov.last_successful_crawl
                ? new Date(ov.last_successful_crawl).toLocaleString()
                : "None yet"}
            </span>
          </span>
          <span className="flex items-center gap-1.5">
            <span className="font-semibold text-slate-500 dark:text-zinc-400">Next Scheduled Crawl:</span>{" "}
            <span className="font-bold text-slate-800 dark:text-zinc-200">
              {ov.next_scheduled_crawl
                ? new Date(ov.next_scheduled_crawl).toLocaleString()
                : "No active scheduled source yet"}
            </span>
          </span>
        </div>
      )}

      {/* Navigation Tabs */}
      <div className="flex flex-wrap gap-1.5 rounded-2xl border border-slate-200 bg-slate-100/70 p-1.5 dark:border-zinc-800 dark:bg-zinc-800/60">
        {(
          [
            ["sources", "Sources Directory"],
            ["register", "Register Website"],
            ["reviews", "Self-Healing Review Queue"],
            ["jobs", "Jobs & Scheduler"],
            ["quality", "5-Factor Quality & Score"],
            ["logs", "Error Monitoring"],
          ] as const
        ).map(([key, label]) => (
          <button
            key={key}
            type="button"
            onClick={() => setTab(key)}
            className={`rounded-xl px-4 py-2 text-xs font-bold transition-all cursor-pointer ${
              tab === key
                ? "bg-white text-slate-900 shadow-xs dark:bg-zinc-900 dark:text-white"
                : "text-slate-600 hover:text-slate-900 hover:bg-white/60 dark:text-zinc-400 dark:hover:text-zinc-200 dark:hover:bg-zinc-700/50"
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      {/* Tab 1: Sources Directory */}
      {tab === "sources" && (
        <section className="space-y-4 rounded-2xl border border-slate-200 bg-white p-6 shadow-2xs dark:border-zinc-800 dark:bg-zinc-900">
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
            <input
              type="search"
              placeholder="Search name or domain…"
              value={searchQ}
              onChange={(e) => {
                setOffset(0);
                setSearchQ(e.target.value);
              }}
              aria-label="Search sources"
              className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-medium text-slate-800 outline-none focus:border-indigo-500 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200"
            />
            <select
              aria-label="Filter by Country"
              value={country}
              onChange={(e) => {
                setOffset(0);
                setCountry(e.target.value);
              }}
              className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-medium text-slate-800 outline-none focus:border-indigo-500 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200"
            >
              <option value="">All Countries</option>
              {lookupsQuery.data?.countries.map((c) => (
                <option key={c.code} value={c.code}>
                  {c.name} ({c.code})
                </option>
              ))}
            </select>
            <select
              aria-label="Filter by Website Category"
              value={category}
              onChange={(e) => {
                setOffset(0);
                setCategory(e.target.value);
              }}
              className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-medium text-slate-800 outline-none focus:border-indigo-500 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200"
            >
              <option value="">All Categories</option>
              {lookupsQuery.data?.categories.map((c) => (
                <option key={c.slug} value={c.slug}>
                  {c.name}
                </option>
              ))}
            </select>
            <select
              aria-label="Filter by Source Status"
              value={statusFilter}
              onChange={(e) => {
                setOffset(0);
                setStatusFilter(e.target.value);
              }}
              className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-medium text-slate-800 outline-none focus:border-indigo-500 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200"
            >
              <option value="">All Statuses</option>
              {lookupsQuery.data?.permission_statuses.map((s) => (
                <option key={s} value={s}>
                  {s}
                </option>
              ))}
            </select>
            <select
              aria-label="Filter by Collection Method"
              value={methodFilter}
              onChange={(e) => {
                setOffset(0);
                setMethodFilter(e.target.value);
              }}
              className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-medium text-slate-800 outline-none focus:border-indigo-500 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200"
            >
              <option value="">All Collection Methods</option>
              {lookupsQuery.data?.collection_methods.map((m) => (
                <option key={m} value={m}>
                  {m}
                </option>
              ))}
            </select>
            <select
              aria-label="Filter by Data Type"
              value={dataTypeFilter}
              onChange={(e) => {
                setOffset(0);
                setDataTypeFilter(e.target.value);
              }}
              className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-medium text-slate-800 outline-none focus:border-indigo-500 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200"
            >
              <option value="">All Data Types</option>
              {lookupsQuery.data?.data_types.map((dt) => (
                <option key={dt} value={dt}>
                  {dt}
                </option>
              ))}
            </select>
            <input
              type="date"
              aria-label="Updated After"
              value={updatedAfter}
              onChange={(e) => {
                setOffset(0);
                setUpdatedAfter(e.target.value);
              }}
              className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-medium text-slate-800 outline-none focus:border-indigo-500 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200"
            />
            <button
              type="button"
              onClick={() => {
                setCountry("");
                setCategory("");
                setStatusFilter("");
                setMethodFilter("");
                setDataTypeFilter("");
                setUpdatedAfter("");
                setSearchQ("");
                setOffset(0);
              }}
              className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 cursor-pointer"
            >
              Reset Filters
            </button>
          </div>

          <div className="overflow-x-auto rounded-xl border border-slate-200 dark:border-zinc-800">
            <table className="min-w-full divide-y divide-slate-100 text-left text-xs dark:divide-zinc-800">
              <thead className="bg-slate-50/75 text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:bg-zinc-800/50 dark:text-zinc-400">
                <tr>
                  <th className="px-3.5 py-3">Source</th>
                  <th className="px-3.5 py-3">Country / Lang</th>
                  <th className="px-3.5 py-3">Category</th>
                  <th className="px-3.5 py-3">Permission Status</th>
                  <th className="px-3.5 py-3">Active</th>
                  <th className="px-3.5 py-3">Method / Freq</th>
                  <th className="px-3.5 py-3">Health / Quality</th>
                  <th className="px-3.5 py-3">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-zinc-800/60">
                {sourcesQuery.data?.items.map((src) => (
                  <tr key={src.id} className="hover:bg-indigo-50/20 dark:hover:bg-indigo-950/20 transition-colors">
                    <td className="px-3.5 py-3">
                      <Link
                        href={`/sources/${src.id}`}
                        className="font-bold text-indigo-600 hover:text-indigo-500 dark:text-sky-300"
                      >
                        {src.name}
                      </Link>
                      <div className="font-mono text-[11px] text-slate-400">{src.domain}</div>
                    </td>
                    <td className="px-3.5 py-3 font-medium text-slate-700 dark:text-zinc-300">
                      {src.country_code} / {src.language_code}
                    </td>
                    <td className="px-3.5 py-3 text-slate-600 dark:text-zinc-400">{src.category_slug}</td>
                    <td className="px-3.5 py-3">
                      <span
                        className={`inline-block rounded-full border px-2.5 py-0.5 text-[10px] font-bold uppercase tracking-wider ${
                          STATUS_BADGE[src.status] ?? STATUS_BADGE.MANUAL_REVIEW
                        }`}
                      >
                        {src.status}
                      </span>
                    </td>
                    <td className="px-3.5 py-3">
                      {src.is_active ? (
                        <span className="inline-flex items-center gap-1 font-bold text-emerald-600 dark:text-emerald-400">
                          <span className="h-1.5 w-1.5 rounded-full bg-emerald-500"></span>
                          Active
                        </span>
                      ) : (
                        <span className="text-slate-400">Inactive</span>
                      )}
                    </td>
                    <td className="px-3.5 py-3">
                      <div className="font-semibold text-slate-800 dark:text-zinc-200">{src.collection_method}</div>
                      <div className="text-[11px] text-slate-400 capitalize">{src.crawl_frequency}</div>
                    </td>
                    <td className="px-3.5 py-3">
                      <div className="font-semibold text-slate-800 dark:text-zinc-200">{src.health_status}</div>
                      <div className="text-[11px] text-slate-400 font-mono">
                        Comp: {src.avg_completeness}% · Val: {src.validation_rate}%
                      </div>
                    </td>
                    <td className="px-3.5 py-3">
                      <div className="flex flex-wrap gap-1.5">
                        <Link
                          href={`/sources/${src.id}`}
                          className="rounded-lg border border-slate-200 bg-white px-2.5 py-1 text-[11px] font-semibold text-slate-700 hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200"
                        >
                          Manage
                        </Link>
                        {canWriteOps && (
                          <>
                            <button
                              type="button"
                              onClick={() => {
                                setReviewModalSource({
                                  id: src.id,
                                  name: src.name,
                                  domain: src.domain,
                                  base_url: src.base_url,
                                  status: src.status,
                                });
                                setReviewDecision(
                                  src.status === "MANUAL_REVIEW" ? "APPROVED_PUBLIC" : src.status
                                );
                                setReviewNotes("");
                              }}
                              className={`rounded-lg px-2.5 py-1 text-[11px] font-bold transition cursor-pointer ${
                                src.status === "MANUAL_REVIEW"
                                  ? "border border-amber-300 bg-amber-50 text-amber-900 hover:bg-amber-100 dark:border-amber-700 dark:bg-amber-950/60 dark:text-amber-200"
                                  : "border border-slate-200 bg-white text-slate-700 hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200"
                              }`}
                            >
                              {src.status === "MANUAL_REVIEW" ? "Review Source" : "Policy Review"}
                            </button>
                            <button
                              type="button"
                              onClick={() => classifyMutation.mutate(src.id)}
                              className="rounded-lg border border-slate-200 bg-white px-2.5 py-1 text-[11px] font-semibold text-slate-700 hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 cursor-pointer"
                            >
                              Classify
                            </button>
                            <button
                              type="button"
                              onClick={() => testActivateMutation.mutate(src.id)}
                              className="rounded-lg border border-teal-200 bg-teal-50 px-2.5 py-1 text-[11px] font-bold text-teal-800 hover:bg-teal-100 dark:border-teal-800 dark:bg-teal-950/60 dark:text-teal-300 cursor-pointer"
                            >
                              Test &amp; Activate
                            </button>
                            <button
                              type="button"
                              onClick={() => crawlMutation.mutate(src.id)}
                              className="rounded-lg border border-indigo-200 bg-indigo-50 px-2.5 py-1 text-[11px] font-bold text-indigo-700 hover:bg-indigo-100 dark:border-indigo-800 dark:bg-indigo-950/60 dark:text-indigo-300 cursor-pointer"
                            >
                              Crawl
                            </button>
                          </>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="flex items-center justify-between pt-2 text-xs text-slate-600 dark:text-slate-300">
            <span>
              Showing {sourcesQuery.data ? offset + 1 : 0}–
              {sourcesQuery.data
                ? Math.min(offset + sourcesQuery.data.items.length, sourcesQuery.data.total)
                : 0}{" "}
              of {sourcesQuery.data?.total ?? 0} registered websites
            </span>
            <div className="flex gap-2">
              <button
                type="button"
                disabled={offset === 0}
                onClick={() => setOffset(Math.max(0, offset - limit))}
                className="rounded border border-slate-300 px-3 py-1 disabled:opacity-40"
              >
                Previous
              </button>
              <button
                type="button"
                disabled={!sourcesQuery.data || offset + limit >= sourcesQuery.data.total}
                onClick={() => setOffset(offset + limit)}
                className="rounded border border-slate-300 px-3 py-1 disabled:opacity-40"
              >
                Next
              </button>
            </div>
          </div>
        </section>
      )}

      {/* Tab 2: Register Manual Website */}
      {tab === "register" && (
        <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <h2 className="text-base font-semibold text-slate-900 dark:text-white">
            Register New Website Source
          </h2>
          <p className="mt-1 text-xs text-slate-600 dark:text-slate-300">
            New websites always enter as <strong>MANUAL_REVIEW</strong> (inactive) and require
            permission classification plus a passing live sample extraction test before activation.
          </p>
          <form onSubmit={handleRegister} className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div>
              <label className="block text-xs font-medium">Website Name</label>
              <input
                required
                value={regName}
                onChange={(e) => setRegName(e.target.value)}
                placeholder="e.g. Python.org Jobs Board"
                className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs"
              />
            </div>
            <div>
              <label className="block text-xs font-medium">Base URL</label>
              <input
                required
                value={regUrl}
                onChange={(e) => setRegUrl(e.target.value)}
                placeholder="https://www.python.org/jobs/"
                className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs"
              />
            </div>
            <div>
              <label className="block text-xs font-medium">Country</label>
              <select
                value={regCountry}
                onChange={(e) => setRegCountry(e.target.value)}
                className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs"
              >
                {lookupsQuery.data?.countries.map((c) => (
                  <option key={c.code} value={c.code}>
                    {c.name}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium">Language</label>
              <select
                value={regLanguage}
                onChange={(e) => setRegLanguage(e.target.value)}
                className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs"
              >
                {lookupsQuery.data?.languages.map((l) => (
                  <option key={l.code} value={l.code}>
                    {l.name}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium">Category</label>
              <select
                value={regCategory}
                onChange={(e) => setRegCategory(e.target.value)}
                className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs"
              >
                {lookupsQuery.data?.categories.map((c) => (
                  <option key={c.slug} value={c.slug}>
                    {c.name}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium">Crawler Engine & Frequency</label>
              <div className="mt-1 flex gap-2">
                <select
                  value={regMethod}
                  onChange={(e) => setRegMethod(e.target.value)}
                  className="w-1/2 rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs"
                >
                  <option value="html_parser">HTML Parser</option>
                  <option value="playwright">Playwright</option>
                  <option value="scrapy">Scrapy Adapter</option>
                </select>
                <select
                  value={regFreq}
                  onChange={(e) => setRegFreq(e.target.value)}
                  className="w-1/2 rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs"
                >
                  <option value="daily">Daily</option>
                  <option value="weekly">Weekly</option>
                  <option value="monthly">Monthly</option>
                </select>
              </div>
            </div>
            <div>
              <label className="block text-xs font-medium">Data Type</label>
              <select
                value={regDataType}
                onChange={(e) => setRegDataType(e.target.value)}
                className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs"
              >
                {lookupsQuery.data?.data_types.map((dt) => (
                  <option key={dt} value={dt}>
                    {dt}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium">
                Optional Authorized Credential (Encrypted at Rest)
              </label>
              <input
                type="password"
                value={regCred}
                onChange={(e) => setRegCred(e.target.value)}
                placeholder="Never logged in plaintext"
                className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs"
              />
            </div>
            <div className="sm:col-span-2">
              <label className="block text-xs font-medium">Compliance & ToS Notes</label>
              <textarea
                rows={2}
                value={regNotes}
                onChange={(e) => setRegNotes(e.target.value)}
                placeholder="Licensing terms, public career feed details, or contact approval..."
                className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs"
              />
            </div>
            <div className="sm:col-span-2">
              <button
                type="submit"
                disabled={!canWriteOps || registerMutation.isPending}
                className="rounded-lg bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-600 disabled:opacity-60"
              >
                {registerMutation.isPending ? "Registering…" : "Register Website Source"}
              </button>
            </div>
          </form>
        </section>
      )}

      {/* Tab 3: Self-Healing Review Queue */}
      {tab === "reviews" && (
        <section className="space-y-4 rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <h2 className="text-base font-semibold text-slate-900 dark:text-white">
            Structure Drift & Self-Healing Approval Queue
          </h2>
          {!canReadOps ? (
            <p className="text-xs text-slate-500">Sign in to inspect pending extraction rule approvals.</p>
          ) : reviewsQuery.data?.length === 0 ? (
            <p className="text-xs text-slate-500">No pending or historical self-healing reviews yet.</p>
          ) : (
            <div className="space-y-3">
              {reviewsQuery.data?.map((rev) => (
                <div key={rev.review_uid} className="rounded-lg border border-slate-200 p-4 text-xs">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div>
                      <span className="font-mono text-[11px] text-slate-500">{rev.review_uid}</span>{" "}
                      <span className="font-semibold text-slate-900 dark:text-white">{rev.title}</span>
                    </div>
                    <span className="rounded-full border border-amber-300 bg-amber-50 px-2 py-0.5 text-[10px] font-semibold text-amber-900">
                      {rev.status}
                    </span>
                  </div>
                  <p className="mt-1 text-slate-600 dark:text-slate-300">{rev.reason}</p>
                  {rev.sample_test_result && (
                    <p className="mt-1 font-mono text-[11px] text-teal-700 dark:text-teal-300">
                      Sample Dry-Run: {JSON.stringify(rev.sample_test_result)}
                    </p>
                  )}
                  {rev.status === "PENDING" && canWriteOps && (
                    <div className="mt-3 flex gap-2">
                      <button
                        type="button"
                        onClick={() =>
                          reviewDecisionMutation.mutate({ uid: rev.review_uid, approve: true })
                        }
                        className="rounded-lg bg-[#2563eb] px-3 py-1.5 text-xs font-semibold text-white"
                      >
                        Approve & Deploy Rule
                      </button>
                      <button
                        type="button"
                        onClick={() =>
                          reviewDecisionMutation.mutate({ uid: rev.review_uid, approve: false })
                        }
                        className="rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-medium"
                      >
                        Reject
                      </button>
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </section>
      )}

      {/* Tab 4: Jobs & Scheduler */}
      {tab === "jobs" && (
        <section className="space-y-4 rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="text-base font-semibold text-slate-900 dark:text-white">
                Crawl Jobs & Automated Pipeline Execution
              </h2>
              <p className="mt-0.5 text-xs text-slate-500">
                Inspect crawl jobs, source names, target URLs, policy block reasons, and trigger retries for eligible sources.
              </p>
            </div>
            {canWriteOps && (
              <button
                type="button"
                onClick={() => runDueMutation.mutate()}
                disabled={runDueMutation.isPending}
                className="rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-medium text-white hover:bg-indigo-700 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-600 disabled:opacity-60"
              >
                {runDueMutation.isPending ? "Running Due Crawls…" : "Run Due Scheduled Crawls"}
              </button>
            )}
          </div>
          {!canReadOps ? (
            <p className="text-xs text-slate-500">Sign in to view crawl execution jobs.</p>
          ) : (
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
                <thead className="bg-slate-50 text-[11px] font-semibold uppercase text-slate-600 dark:text-slate-300">
                  <tr>
                    <th className="px-3 py-2.5">Job UID</th>
                    <th className="px-3 py-2.5">Source & URL</th>
                    <th className="px-3 py-2.5">Source Status</th>
                    <th className="px-3 py-2.5">Job Status</th>
                    <th className="px-3 py-2.5">Pages</th>
                    <th className="px-3 py-2.5">Extracted / Valid / Dup</th>
                    <th className="px-3 py-2.5">Policy Block Reason / Summary</th>
                    <th className="px-3 py-2.5">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {jobsQuery.data?.map((j) => (
                    <tr key={j.id} className="hover:bg-slate-50/80 transition-colors">
                      <td className="px-3 py-2.5 font-mono text-[11px]">
                        <div>{j.job_uid}</div>
                        <div className="text-[10px] text-slate-400">
                          {new Date(j.scheduled_for).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                        </div>
                      </td>
                      <td className="px-3 py-2.5 max-w-[220px]">
                        <Link
                          href={`/sources/${j.source_id}`}
                          className="font-semibold text-indigo-700 hover:underline dark:text-sky-300 block truncate"
                          title={j.source_name || `Source #${j.source_id}`}
                        >
                          {j.source_name || `Source #${j.source_id}`}
                        </Link>
                        {j.source_url && (
                          <a
                            href={j.source_url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="inline-flex items-center gap-1 font-mono text-[11px] text-slate-500 hover:text-indigo-600 truncate max-w-full"
                            title={j.source_url}
                          >
                            <span className="truncate">{j.domain || j.source_url}</span>
                            <ExternalLink className="h-3 w-3 shrink-0" />
                          </a>
                        )}
                      </td>
                      <td className="px-3 py-2.5">
                        <span
                          className={`inline-block rounded-full border px-2 py-0.5 text-[10px] font-semibold ${
                            STATUS_BADGE[j.source_status || ""] ?? STATUS_BADGE.MANUAL_REVIEW
                          }`}
                        >
                          {j.source_status || "UNKNOWN"}
                        </span>
                      </td>
                      <td className="px-3 py-2.5">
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
                      <td className="px-3 py-2.5">
                        {j.pages_fetched}/{j.pages_discovered}
                      </td>
                      <td className="px-3 py-2.5">
                        {j.records_extracted} / {j.records_validated} / {j.duplicates_found}
                      </td>
                      <td className="px-3 py-2.5 max-w-[320px]">
                        {j.status === "BLOCKED_BY_POLICY" ? (
                          <div className="rounded-lg border border-amber-300 bg-amber-50/90 p-2 text-[11px] text-amber-950 dark:border-amber-700 dark:bg-amber-950/40 dark:text-amber-200">
                            <div className="flex items-center gap-1 font-semibold text-amber-800 dark:text-amber-300">
                              <AlertTriangle className="h-3.5 w-3.5 shrink-0" />
                              <span>Crawl Blocked by Policy</span>
                            </div>
                            <p className="mt-0.5 leading-relaxed">{j.error_summary}</p>
                          </div>
                        ) : j.status === "FAILED" ? (
                          <div className="rounded-lg border border-red-200 bg-red-50 p-2 text-[11px] text-red-900 dark:border-red-800 dark:bg-red-950/40 dark:text-red-200">
                            <p className="leading-relaxed">{j.error_summary || "Execution failed"}</p>
                          </div>
                        ) : (
                          <span className="text-slate-600 dark:text-slate-300 text-[11px]">
                            {j.error_summary || "—"}
                          </span>
                        )}
                      </td>
                      <td className="px-3 py-2.5 whitespace-nowrap">
                        <div className="flex flex-col gap-1.5">
                          {canWriteOps && (j.status === "QUEUED" || j.status === "RUNNING") && (
                            <button
                              type="button"
                              onClick={() => cancelJobMutation.mutate(j.id)}
                              disabled={cancelJobMutation.isPending}
                              className="rounded border border-red-300 px-2 py-1 text-[11px] font-semibold text-red-700 hover:bg-red-50"
                            >
                              Cancel Job
                            </button>
                          )}
                          {canWriteOps && (j.status === "BLOCKED_BY_POLICY" || j.status === "FAILED") && (
                            <>
                              {j.is_retry_eligible ? (
                                <button
                                  type="button"
                                  onClick={() => retryJobMutation.mutate(j.id)}
                                  disabled={retryJobMutation.isPending}
                                  className="rounded bg-indigo-600 px-2 py-1 text-[11px] font-semibold text-white hover:bg-indigo-700 disabled:opacity-50"
                                >
                                  {retryJobMutation.isPending ? "Retrying…" : "Retry Crawl"}
                                </button>
                              ) : (
                                <button
                                  type="button"
                                  disabled
                                  title={j.retry_ineligible_reason || "Source is not eligible for retry"}
                                  className="cursor-not-allowed rounded border border-slate-300 bg-slate-100 px-2 py-1 text-[11px] font-medium text-slate-400 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-500"
                                >
                                  Retry Disabled
                                </button>
                              )}
                            </>
                          )}
                          {canWriteOps && j.source_status === "MANUAL_REVIEW" && (
                            <button
                              type="button"
                              onClick={() => {
                                setReviewModalSource({
                                  id: j.source_id,
                                  name: j.source_name || `Source #${j.source_id}`,
                                  domain: j.domain || "",
                                  base_url: j.source_url || "",
                                  status: j.source_status || "MANUAL_REVIEW",
                                });
                                setReviewDecision("APPROVED_PUBLIC");
                                setReviewNotes("");
                              }}
                              className="rounded border border-amber-400 bg-amber-50 px-2 py-1 text-[11px] font-semibold text-amber-900 hover:bg-amber-100 dark:border-amber-600 dark:bg-amber-950/60 dark:text-amber-200"
                            >
                              Review Source
                            </button>
                          )}
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      )}

      {/* Tab 5: 5-Factor Quality & Evidence Confidence Score */}
      {tab === "quality" && (
        <section className="space-y-4 rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <div>
            <h2 className="text-base font-semibold text-slate-900 dark:text-white">
              Extracted Records & 5-Factor Data Quality Breakdown
            </h2>
            <p className="mt-1 text-xs text-slate-600 dark:text-slate-300">
              Scores measure <strong>Completeness (A)</strong>, <strong>Field Validity (B)</strong>,{" "}
              <strong>Source Reliability (C)</strong>, <strong>Freshness (D)</strong>, and{" "}
              <strong>Independent Verification (E)</strong> — representing evidence strength, never
              a claim of guaranteed factual certainty.
            </p>
          </div>
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
              <thead className="bg-slate-50 text-[11px] font-semibold uppercase text-slate-600 dark:text-slate-300">
                <tr>
                  <th className="px-3 py-2">Role / Company</th>
                  <th className="px-3 py-2">Normalized Skills</th>
                  <th className="px-3 py-2">A. Comp</th>
                  <th className="px-3 py-2">B. Valid</th>
                  <th className="px-3 py-2">C. Reliab</th>
                  <th className="px-3 py-2">D. Fresh</th>
                  <th className="px-3 py-2">E. Verif</th>
                  <th className="px-3 py-2">Confidence Score</th>
                  <th className="px-3 py-2">Status / Dup</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {recordsQuery.data?.map((rec) => (
                  <tr key={rec.id}>
                    <td className="px-3 py-2">
                      <div className="font-semibold text-slate-900 dark:text-white">
                        {rec.normalized?.canonical_role || rec.normalized?.raw_title || rec.record_uid}
                      </div>
                      <div className="text-[11px] text-slate-500">
                        {rec.normalized?.normalized_company || "—"} ·{" "}
                        {rec.normalized?.normalized_country || "Global"}
                      </div>
                    </td>
                    <td className="px-3 py-2">
                      {(rec.normalized?.normalized_skills || []).slice(0, 5).join(", ") || "—"}
                    </td>
                    <td className="px-3 py-2">{rec.quality?.completeness_score ?? "—"}%</td>
                    <td className="px-3 py-2">{rec.quality?.validity_score ?? "—"}%</td>
                    <td className="px-3 py-2">{rec.quality?.reliability_score ?? "—"}%</td>
                    <td className="px-3 py-2">{rec.quality?.freshness_score ?? "—"}%</td>
                    <td className="px-3 py-2">{rec.quality?.verification_score ?? "—"}%</td>
                    <td className="px-3 py-2 font-bold text-teal-700 dark:text-teal-300">
                      {rec.quality?.confidence_score ?? "—"}%
                    </td>
                    <td className="px-3 py-2">
                      <div>{rec.normalized?.validation_status || "—"}</div>
                      {rec.is_duplicate && (
                        <span className="text-[10px] font-semibold text-amber-700">Duplicate</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      {/* Tab 6: Error Monitoring & Notifications */}
      {tab === "logs" && (
        <section className="space-y-3 rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <h2 className="text-base font-semibold text-slate-900 dark:text-white">
            Error Monitoring & Suggested Corrective Actions
          </h2>
          {!canReadOps ? (
            <p className="text-xs text-slate-500">Sign in to view detailed crawl logs.</p>
          ) : (
            <div className="space-y-2">
              {logsQuery.data?.map((lg) => (
                <div
                  key={lg.id}
                  className={`rounded-lg border p-3 text-xs ${
                    lg.level === "ERROR"
                      ? "border-red-300 bg-red-50 text-red-950"
                      : lg.level === "WARNING"
                        ? "border-amber-300 bg-amber-50 text-amber-950"
                        : "border-slate-200 bg-slate-50 text-slate-800 dark:text-slate-200"
                  }`}
                >
                  <div className="flex flex-wrap items-center justify-between gap-2 font-semibold">
                    <span>
                      [{lg.level}] {lg.category} {lg.domain ? `· ${lg.domain}` : ""}
                    </span>
                    <span className="font-mono text-[10px] opacity-75">
                      {new Date(lg.created_at).toLocaleString()}
                    </span>
                  </div>
                  <p className="mt-1">{lg.message}</p>
                  {lg.suggested_action && (
                    <p className="mt-1 font-medium">Action: {lg.suggested_action}</p>
                  )}
                </div>
              ))}
            </div>
          )}
        </section>
      )}
      {/* Admin Policy Review Modal */}
      {reviewModalSource && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4 backdrop-blur-sm">
          <div className="relative w-full max-w-xl rounded-2xl border border-slate-200 bg-white p-6 shadow-2xl dark:border-slate-800 dark:bg-slate-900">
            <button
              type="button"
              onClick={() => setReviewModalSource(null)}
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
                <span className="font-semibold text-slate-700 dark:text-slate-200">{reviewModalSource.name}</span>
                <span
                  className={`inline-block rounded-full border px-2 py-0.5 text-[10px] font-semibold ${
                    STATUS_BADGE[reviewModalSource.status] ?? STATUS_BADGE.MANUAL_REVIEW
                  }`}
                >
                  Current: {reviewModalSource.status}
                </span>
              </div>
              <div className="text-slate-500 font-mono text-[11px]">
                Domain: {reviewModalSource.domain}
              </div>
              <div className="text-slate-500 text-[11px] truncate">
                Target URL:{" "}
                <a
                  href={reviewModalSource.base_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-indigo-600 underline dark:text-sky-400"
                >
                  {reviewModalSource.base_url}
                </a>
              </div>
            </div>

            <form
              onSubmit={(e) => {
                e.preventDefault();
                if (!reviewNotes.trim()) {
                  setErrorMsg("Review notes / policy justification are required for audit history.");
                  return;
                }
                reviewSourceMutation.mutate({
                  sourceId: reviewModalSource.id,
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
                  onClick={() => setReviewModalSource(null)}
                  className="rounded-lg border border-slate-300 px-4 py-2 text-xs font-medium hover:bg-slate-100"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={reviewSourceMutation.isPending}
                  className="rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700 disabled:opacity-50"
                >
                  {reviewSourceMutation.isPending ? "Saving Decision…" : "Save Policy Decision"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

