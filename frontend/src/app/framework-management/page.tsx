"use client";

import Link from "next/link";
import { useEffect, useRef, useState, type FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ArrowUpRight, Bot, CheckCircle2, Download, ExternalLink, FileSpreadsheet, Filter, LoaderCircle, ShieldCheck, Sparkles, Upload } from "lucide-react";
import { api, apiFetch } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { useMotion } from "@/components/motion/MotionProvider";

const endpoint = "/api/v1/data-management";
const companyFramework = "company_framework";
const panel = "rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-6 dark:border-zinc-800 dark:bg-zinc-900";
const secondary = "inline-flex items-center gap-2 rounded-lg border border-slate-300 px-3 py-2 text-sm font-semibold hover:bg-slate-100 focus-visible:ring-2 focus-visible:ring-indigo-500 dark:border-zinc-700 dark:hover:bg-zinc-800";
const primary = "inline-flex items-center justify-center gap-2 rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700 focus-visible:ring-2 focus-visible:ring-indigo-500 disabled:opacity-50";
const fields = [
  ["role_id", "Role ID"], ["skill_id", "Skill ID"], ["required_proficiency", "Level"],
  ["requirement_type", "Requirement"], ["importance", "Importance"], ["action", "Action"],
];

export default function FrameworkManagementPage() {
  const { user, isLoading, hasPermission } = useAuth();
  const { addToast } = useMotion();
  const queryClient = useQueryClient();
  const allowed = (user?.role === "platform_admin" || user?.role === "super_admin") && hasPermission("data_mgmt:read");
  const canWrite = hasPermission("data_mgmt:write");
  const [company, setCompany] = useState("");
  const [dataset, setDataset] = useState(companyFramework);
  const [file, setFile] = useState<File | null>(null);
  const [overwrite, setOverwrite] = useState(false);
  const [progress, setProgress] = useState(0);
  const [dragging, setDragging] = useState(false);
  const [preview, setPreview] = useState<Awaited<ReturnType<typeof api.dataManagement.previewImport>>>();
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [summary, setSummary] = useState<{ ready: number; skipped: number } | null>(null);
  const [aiProviderFilter, setAiProviderFilter] = useState<"all" | "openrouter" | "ollama" | "imported" | "manual">("all");
  const [aiApprovalFilter, setAiApprovalFilter] = useState<string>("All");
  const fileInput = useRef<HTMLInputElement>(null);
  useEffect(() => {
    setCompany(new URLSearchParams(window.location.search).get("company_id") ?? "");
  }, []);
  const companies = useQuery({
    queryKey: ["org-companies"],
    queryFn: api.org.getCompanies,
    enabled: allowed,
  });
  const history = useQuery({
    queryKey: ["dm-history", user?.id, company],
    queryFn: () => api.dataManagement.listHistory(company),
    enabled: allowed && Boolean(company),
  });
  const aiFrameworks = useQuery({
    queryKey: ["framework-mgmt-ai-frameworks", aiProviderFilter, aiApprovalFilter],
    queryFn: () => api.admin.listFrameworks(aiProviderFilter, aiApprovalFilter),
    enabled: allowed,
  });
  const proposals = useQuery({
    queryKey: ["mapping-proposals", user?.id, company],
    queryFn: () => apiFetch<Array<{ id: string; status: string }>>(
      `/api/v1/org/mapping-proposals?company_id=${encodeURIComponent(company)}`,
    ),
    enabled: allowed && Boolean(company) && hasPermission("mapping:propose"),
  });
  const fail = (cause: unknown) => {
    const message = cause instanceof Error ? cause.message : "The request failed. Try again.";
    setError(message);
    addToast({ type: "error", title: "Framework request failed", description: message });
  };
  const upload = useMutation({
    mutationFn: (form: FormData) => api.dataManagement.previewImportWithProgress(form, setProgress),
    onSuccess: (result) => {
      setPreview(result);
      void queryClient.invalidateQueries({ queryKey: ["dm-history"] });
    },
    onError: fail,
  });
  const confirm = useMutation({
    mutationFn: api.dataManagement.confirmImport,
    onSuccess: ({ batch }) => {
      setSuccess(dataset === companyFramework ? "Company framework submitted for review." : `${batch.review_proposals_created ?? 0} mapping proposals submitted for review.`);
      setSummary({ ready: batch.valid_rows, skipped: batch.duplicate_rows });
      addToast({ type: "success", title: "Import submitted for review", description: batch.batch_uid });
      setPreview(undefined);
      setFile(null);
      if (fileInput.current) fileInput.current.value = "";
      for (const key of ["dm-history", "mapping-proposals", "mapping-drafts"]) {
        void queryClient.invalidateQueries({ queryKey: [key] });
      }
    },
    onError: fail,
  });
  const busy = upload.isPending || confirm.isPending;

  function resetPreview() {
    setPreview(undefined);
    setError("");
    setSuccess("");
    setSummary(null);
  }

  function chooseFile(next: File | null) {
    resetPreview();
    if (next && (!/\.(csv|xlsx)$/i.test(next.name) || next.size > 10 * 1024 * 1024)) {
      setFile(null);
      if (fileInput.current) fileInput.current.value = "";
      fail(new Error("Choose a CSV or XLSX file no larger than 10 MB."));
      return;
    }
    setFile(next);
  }

  function submit(event: FormEvent) {
    event.preventDefault();
    resetPreview();
    if (!company || !file) return;
    const form = new FormData();
    form.set("company_id", company);
    form.set("dataset_type", dataset);
    form.set("overwrite_existing", String(overwrite));
    form.set("file", file);
    setProgress(0);
    upload.mutate(form);
  }

  async function download(path: string, filename: string) {
    setError("");
    try {
      await api.dataManagement.downloadFile(path, filename);
    } catch (cause) {
      fail(cause);
    }
  }

  if (isLoading) return <p role="status" className="p-6">Loading framework management…</p>;
  if (!allowed) return <p role="alert" className="p-6">Framework Management requires platform administrator access.</p>;

  const reviewPath = `/org/manage?company_id=${encodeURIComponent(company)}`;
  const proposalStatus = new Map(proposals.data?.map((proposal) => [proposal.id, proposal.status]));

  return (
    <main className="mx-auto max-w-6xl space-y-6 text-slate-900 dark:text-zinc-100">
      <header className="flex flex-wrap items-end justify-between gap-4 rounded-2xl bg-slate-950 px-6 py-7 text-white sm:px-8">
        <div>
          <h1 className="flex items-center gap-3 text-2xl font-bold tracking-tight sm:text-3xl">
            <FileSpreadsheet className="shrink-0 text-indigo-300" aria-hidden="true" /> Framework Change Management
          </h1>
          <p className="mt-2 text-sm text-slate-300">Import role and skill requirements from CSV or Excel and submit them for publication review.</p>
        </div>
        <Link href={`${reviewPath}#mapping-review`} className="inline-flex items-center gap-1 text-sm font-semibold text-indigo-200 hover:text-white">
          Mapping review queue <ArrowUpRight size={16} aria-hidden="true" />
        </Link>
      </header>

      {error && <p role="alert" className="rounded-xl border border-rose-300 bg-rose-50 p-4 text-sm text-rose-900">{error}</p>}
      {success && (
        <div role="status" className="flex flex-wrap items-center gap-3 rounded-xl border border-emerald-300 bg-emerald-50 p-4 text-sm text-emerald-900">
          <CheckCircle2 aria-hidden="true" className="motion-safe:animate-[bounce_600ms_ease-out_1]" size={20} />
          {success}
          {summary && <span>{summary.ready} requirements submitted · {summary.skipped} duplicates skipped</span>}
          <Link href={`${reviewPath}#mapping-review`} className="font-semibold underline">Review proposals</Link>
        </div>
      )}

      <section className={panel} aria-labelledby="upload-heading">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <h2 id="upload-heading" className="text-lg font-semibold">Import a framework</h2>
            <p className="mt-1 text-sm text-slate-600 dark:text-zinc-400">Import departments, roles, skills and requirements from a spreadsheet. Match existing records by name or ID, and submit new records for review.</p>
          </div>
          <div className="flex flex-wrap gap-2">
            {["csv", "xlsx"].map((format) => (
              <button key={format} type="button" className={secondary}
                onClick={() => void download(`${endpoint}/templates/${dataset}?format=${format}`, `${dataset}_template.${format}`)}>
                <Download size={15} aria-hidden="true" /> {format === "csv" ? "CSV template" : "Excel template"}
              </button>
            ))}
          </div>
        </div>

        <form onSubmit={submit} className="mt-6 space-y-4">
          <fieldset disabled={busy} className="grid gap-4 sm:grid-cols-2">
            <label htmlFor="framework-layout" className="block text-sm font-semibold sm:col-span-2">
              Import layout
              <select id="framework-layout" value={dataset} onChange={(event) => { resetPreview(); setDataset(event.target.value); }}
                className="ml-3 rounded-lg border border-slate-300 bg-transparent p-2 font-normal dark:border-zinc-600 dark:bg-zinc-900">
                <option value={companyFramework}>Complete company framework</option>
                <option value="role_skill_mappings">Role-skill mappings by ID</option>
              </select>
            </label>
            <label className="block rounded-xl border border-slate-200 p-4 text-sm font-semibold dark:border-zinc-700">
              Organisation
              <select required aria-label="Organisation" value={company} onChange={(event) => { resetPreview(); setCompany(event.target.value); }}
                className="mt-2 w-full rounded-lg border border-slate-300 bg-transparent p-2 font-normal dark:border-zinc-600 dark:bg-zinc-900">
                <option value="">{companies.isPending ? "Loading organisations…" : "Select an organisation"}</option>
                {companies.data?.map((org) => <option key={org.id} value={org.id}>{org.name}</option>)}
              </select>
            </label>
            {canWrite && (
              <label className={`block rounded-xl border border-dashed p-4 text-sm font-semibold transition-colors ${dragging ? "border-indigo-600 bg-indigo-100 dark:bg-indigo-900" : "border-indigo-300 bg-indigo-50/50 dark:border-indigo-800 dark:bg-indigo-950/30"}`}
                onDragOver={(event) => { event.preventDefault(); if (!busy) setDragging(true); }}
                onDragLeave={() => setDragging(false)}
                onDrop={(event) => {
                  event.preventDefault();
                  setDragging(false);
                  if (busy) return;
                  if (event.dataTransfer.files.length !== 1) {
                    fail(new Error("Drop one framework file at a time."));
                    return;
                  }
                  if (fileInput.current) fileInput.current.files = event.dataTransfer.files;
                  chooseFile(event.dataTransfer.files[0]);
                }}>
                Framework file
                <input ref={fileInput} type="file" aria-label="Framework file" aria-describedby="framework-file-limit" accept=".csv,.xlsx"
                  onChange={(event) => chooseFile(event.target.files?.[0] ?? null)}
                  className="mt-2 block w-full text-sm font-normal file:mr-3 file:rounded-md file:border-0 file:bg-indigo-100 file:px-3 file:py-2 file:font-semibold file:text-indigo-800" />
                <span id="framework-file-limit" className="mt-2 block text-xs font-normal text-slate-600 dark:text-zinc-400">Drop one CSV or XLSX file here · Up to 10 MB and 10,000 rows</span>
              </label>
            )}
            {canWrite && (
              <label className="flex items-center gap-2 text-sm sm:col-span-2">
                <input type="checkbox" checked={overwrite} onChange={(event) => { resetPreview(); setOverwrite(event.target.checked); }} />
                Include changes to existing mappings
              </label>
            )}
          </fieldset>
          {companies.isError && <p role="alert" className="text-sm text-rose-700">Could not load organisations. <button type="button" className="underline" onClick={() => void companies.refetch()}>Retry</button></p>}
          {canWrite && (
            <button className={primary} disabled={!company || !file || busy}>
              {upload.isPending ? <LoaderCircle size={17} className="motion-safe:animate-spin" /> : <Upload size={17} />}
              Upload and validate
            </button>
          )}
          {upload.isPending && (
            <div role="status" className="space-y-2 rounded-lg bg-indigo-50 p-3 text-sm text-indigo-900 dark:bg-indigo-950 dark:text-indigo-200">
              <p>{progress < 100 ? `Uploading file · ${progress}%` : "Validating rows against the selected organisation…"}</p>
              <progress className="block h-2 w-full accent-indigo-600" aria-label="Upload progress" max={100} value={progress < 100 ? progress : undefined} />
            </div>
          )}
        </form>
      </section>

      {upload.isPending && progress === 100 && (
        <section className={panel} aria-busy="true" aria-label="Preparing validation preview">
          <div aria-hidden="true" className="space-y-3 motion-safe:animate-pulse">
            <div className="h-5 w-40 rounded bg-slate-200 dark:bg-zinc-800" />
            <div className="grid grid-cols-4 gap-3">{[0, 1, 2, 3].map((index) => <div key={index} className="h-14 rounded-lg bg-slate-100 dark:bg-zinc-800" />)}</div>
            <div className="h-16 rounded-lg bg-slate-100 dark:bg-zinc-800" />
          </div>
        </section>
      )}

      {preview && (
        <section className={panel} aria-labelledby="preview-heading">
          <h2 id="preview-heading" className="text-lg font-semibold">Validation preview</h2>
          <p className="mt-1 break-all text-sm text-slate-500">{preview.filename}</p>
          <dl className="my-4 grid grid-cols-2 gap-3 sm:grid-cols-4">
            {[["Rows", preview.total_rows], ["Ready", preview.valid_rows], ["Duplicates skipped", preview.duplicate_rows], ["Errors", preview.error_rows]].map(([label, count]) => (
              <div className="rounded-xl bg-slate-100 p-3 dark:bg-zinc-800" key={label}>
                <dt className="text-sm">{label}</dt><dd className="mt-1 text-2xl font-semibold tabular-nums">{count}</dd>
              </div>
            ))}
          </dl>
          {preview.errors.length > 0 && (
            <div className="mb-4 rounded-xl bg-rose-50 p-4 text-sm text-rose-900">
              <ul className="list-disc pl-5">{preview.errors.map(({ row_number, error }) => <li key={row_number}>Row {row_number} · {error}</li>)}</ul>
              <button type="button" className="mt-2 font-semibold underline" onClick={() => void download(
                `${endpoint}/batches/${preview.batch_uid}/errors.csv`, `${preview.batch_uid}_errors.csv`,
              )}>Download error report</button>
            </div>
          )}
          {preview.preview_rows.length > 0 && (
            <div className="overflow-x-auto rounded-xl border border-slate-200 dark:border-zinc-700">
              <table className="w-full text-left text-sm">
                <caption className="px-3 py-2 text-left text-slate-500">Showing {preview.preview_rows.length} of {preview.valid_rows} ready rows</caption>
                <thead className="bg-slate-100 dark:bg-zinc-800"><tr>{(dataset === companyFramework ? [["role_name", "Role"], ["skill_name", "Skill"], ...fields] : fields).map(([key, label]) => <th className="px-3 py-2" key={key} scope="col">{label}</th>)}</tr></thead>
                <tbody>{preview.preview_rows.map((row, index) => (
                  <tr key={index} className="border-t border-slate-200 dark:border-zinc-700">
                    {(dataset === companyFramework ? ["role_name", "skill_name", ...fields.map(([key]) => key)] : fields.map(([key]) => key)).map((key) => <td className="px-3 py-2" key={key}>{row[key] || "—"}</td>)}
                  </tr>
                ))}</tbody>
              </table>
            </div>
          )}
          {canWrite && preview.valid_rows > 0 && (dataset !== companyFramework || preview.error_rows === 0) && (
            <div className="mt-4 flex flex-wrap items-center gap-3">
              <button type="button" className={primary} disabled={busy} onClick={() => { setError(""); confirm.mutate(preview.batch_uid); }}>
                {confirm.isPending && <LoaderCircle size={17} className="motion-safe:animate-spin" />}
                {confirm.isPending ? "Submitting for review…" : "Submit ready rows for review"}
              </button>
              {preview.error_rows > 0 && <p className="text-sm text-slate-500">Rows with errors will be skipped.</p>}
            </div>
          )}
          {dataset === companyFramework && preview.error_rows > 0 && <p className="mt-4 text-sm text-slate-600">Correct the errors in the workbook and upload it again to submit the complete framework.</p>}
        </section>
      )}

      <section className={panel} aria-labelledby="history-heading">
        <h2 id="history-heading" className="text-lg font-semibold">Import history</h2>
        {!company && <p className="mt-2 text-sm text-slate-500">Select an organisation to see its imports.</p>}
        {company && history.isPending && (
          <div role="status" className="mt-3 space-y-3">
            <span className="sr-only">Loading import history</span>
            {[0, 1].map((row) => <div key={row} className="h-12 rounded-lg bg-slate-100 motion-safe:animate-pulse dark:bg-zinc-800" />)}
          </div>
        )}
        {history.isError && <p role="alert" className="mt-2 text-sm text-rose-700">Could not load import history. <button type="button" className="underline" onClick={() => void history.refetch()}>Retry</button></p>}
        {proposals.isError && <p role="alert" className="mt-2 text-sm text-rose-700">Could not load review status. <button type="button" className="underline" onClick={() => void proposals.refetch()}>Retry</button></p>}
        {history.data?.batches.length === 0 && <p className="mt-2 text-sm text-slate-500">This organisation has no framework imports yet.</p>}
        <ul className="divide-y divide-slate-200 dark:divide-zinc-800">
          {history.data?.batches.map((batch) => {
            const counts = new Map<string, number>();
            for (const id of batch.proposal_ids) {
              const status = proposalStatus.get(id);
              if (status) counts.set(status, (counts.get(status) ?? 0) + 1);
            }
            return (
              <li key={batch.batch_uid} className="flex flex-wrap items-center justify-between gap-3 py-4 text-sm">
                <div>
                  <p className="break-all font-semibold">{batch.filename}</p>
                  <p className="text-slate-500">{batch.batch_uid} · {batch.total_rows} rows {batch.created_at && `· ${new Date(batch.created_at).toLocaleString()}`}</p>
                </div>
                <div className="flex flex-wrap items-center gap-2">
                  {counts.size ? Array.from(counts, ([status, count]) => (
                    <span key={status} className="rounded-full bg-slate-100 px-3 py-1 dark:bg-zinc-800">{count} {status.toLowerCase()}</span>
                  )) : <span className="text-slate-500">{({ PREVIEW: "Previewed", COMMITTED: "Submitted", ROLLED_BACK: "Withdrawn" } as Record<string, string>)[batch.status] ?? batch.status}</span>}
                  {batch.proposal_ids.length > 0 && (
                    <Link className="font-semibold text-indigo-700 hover:underline dark:text-indigo-300"
                      href={`${reviewPath}&batch_uid=${encodeURIComponent(batch.batch_uid)}#mapping-review`}>View review</Link>
                  )}
                </div>
              </li>
            );
          })}
        </ul>
      </section>

      <section className={panel} aria-labelledby="ai-frameworks-heading">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h2 id="ai-frameworks-heading" className="flex items-center gap-2 text-lg font-semibold">
              <Bot className="h-5 w-5 text-indigo-600 dark:text-indigo-400" />
              Persisted AI Knowledge & Governed Frameworks
            </h2>
            <p className="mt-1 text-sm text-slate-600 dark:text-zinc-400">
              Generated frameworks stored in PostgreSQL from OpenRouter and Ollama, alongside manual and imported sources.
            </p>
          </div>
          <Link
            href="/admin"
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-indigo-600 hover:text-indigo-800 dark:text-indigo-400"
          >
            Open AI Knowledge Registry <ArrowUpRight className="h-4 w-4" />
          </Link>
        </div>

        <div className="mt-4 flex flex-wrap items-center justify-between gap-3 border-y border-slate-100 py-3 dark:border-zinc-800">
          <div className="flex flex-wrap items-center gap-1.5">
            <span className="text-xs font-medium text-slate-500 mr-1 flex items-center gap-1">
              <Filter className="h-3 w-3" /> Provider:
            </span>
            {(
              [
                { id: "all", label: "All Sources" },
                { id: "openrouter", label: "OpenRouter" },
                { id: "ollama", label: "Ollama" },
                { id: "imported", label: "Imported" },
                { id: "manual", label: "Manual" },
              ] as const
            ).map((tab) => (
              <button
                key={tab.id}
                type="button"
                onClick={() => setAiProviderFilter(tab.id)}
                className={`rounded-full px-2.5 py-1 text-xs font-medium transition-colors ${
                  aiProviderFilter === tab.id
                    ? "bg-indigo-600 text-white"
                    : "bg-slate-100 text-slate-600 hover:bg-slate-200 dark:bg-zinc-800 dark:text-zinc-300"
                }`}
              >
                {tab.label}
              </button>
            ))}
          </div>

          <div className="flex items-center gap-2">
            <label htmlFor="ai-status-filter" className="text-xs text-slate-500 font-medium">Status:</label>
            <select
              id="ai-status-filter"
              value={aiApprovalFilter}
              onChange={(e) => setAiApprovalFilter(e.target.value)}
              className="rounded-lg border border-slate-200 bg-white px-2.5 py-1 text-xs font-medium dark:border-zinc-700 dark:bg-zinc-800"
            >
              <option value="All">All Statuses</option>
              <option value="Pending">Needs Review / Draft</option>
              <option value="Approved">Approved</option>
              <option value="Rejected">Rejected</option>
            </select>
          </div>
        </div>

        {aiFrameworks.isPending && (
          <div className="py-8 text-center text-sm text-slate-500">
            <LoaderCircle className="mx-auto h-5 w-5 animate-spin text-indigo-600" />
            <p className="mt-2">Loading persisted frameworks...</p>
          </div>
        )}

        {aiFrameworks.isError && (
          <p className="mt-4 text-xs text-rose-600">Failed to load persisted frameworks.</p>
        )}

        {aiFrameworks.data && aiFrameworks.data.length === 0 && (
          <p className="py-6 text-center text-sm text-slate-500">No frameworks found matching the selected provider and status filters.</p>
        )}

        {aiFrameworks.data && aiFrameworks.data.length > 0 && (
          <div className="mt-4 overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 text-slate-600 dark:bg-zinc-800 dark:text-zinc-300">
                <tr>
                  <th className="px-3 py-2 font-semibold">Role Name</th>
                  <th className="px-3 py-2 font-semibold">Source / Provider</th>
                  <th className="px-3 py-2 font-semibold">Model / Scope</th>
                  <th className="px-3 py-2 font-semibold">Skills</th>
                  <th className="px-3 py-2 font-semibold">Status</th>
                  <th className="px-3 py-2 font-semibold text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-zinc-800">
                {aiFrameworks.data.map((fw) => (
                  <tr key={fw.pixel_id} className="hover:bg-slate-50/50 dark:hover:bg-zinc-800/50">
                    <td className="px-3 py-2.5">
                      <span className="font-semibold text-slate-900 dark:text-zinc-100">{fw.role_name}</span>
                      {fw.canonical_role_id && (
                        <span className="ml-1 text-[10px] text-slate-400">({fw.canonical_role_id})</span>
                      )}
                    </td>
                    <td className="px-3 py-2.5">
                      <span
                        className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 font-medium ${
                          fw.provider === "openrouter"
                            ? "bg-purple-100 text-purple-700 dark:bg-purple-900/40 dark:text-purple-300"
                            : fw.provider === "ollama"
                            ? "bg-blue-100 text-blue-700 dark:bg-blue-900/40 dark:text-blue-300"
                            : fw.provider === "imported"
                            ? "bg-emerald-100 text-emerald-700 dark:bg-emerald-900/40 dark:text-emerald-300"
                            : "bg-slate-100 text-slate-700 dark:bg-zinc-800 dark:text-zinc-300"
                        }`}
                      >
                        {fw.provider === "openrouter" ? "OpenRouter" : fw.provider === "ollama" ? "Ollama" : fw.provider}
                        {fw.fallback_used && (
                          <span className="rounded bg-purple-200 px-1 text-[9px] text-purple-800 dark:bg-purple-800 dark:text-purple-100">
                            Fallback
                          </span>
                        )}
                      </span>
                    </td>
                    <td className="px-3 py-2.5 text-slate-500 font-mono text-[11px]">
                      {fw.model || fw.organization_scope || "Standard"}
                    </td>
                    <td className="px-3 py-2.5 font-semibold text-slate-700 dark:text-zinc-300">
                      {fw.skill_count}
                    </td>
                    <td className="px-3 py-2.5">
                      <span
                        className={`rounded-full px-2 py-0.5 text-[10px] font-medium ${
                          fw.approval_status === "Approved"
                            ? "bg-emerald-100 text-emerald-800 dark:bg-emerald-900/30 dark:text-emerald-400"
                            : fw.approval_status === "Needs Review"
                            ? "bg-amber-100 text-amber-800 dark:bg-amber-900/30 dark:text-amber-400"
                            : "bg-rose-100 text-rose-800 dark:bg-rose-900/30 dark:text-rose-400"
                        }`}
                      >
                        {fw.approval_status}
                      </span>
                    </td>
                    <td className="px-3 py-2.5 text-right">
                      <Link
                        href={`/admin#frameworks-approval-queue`}
                        className="font-medium text-indigo-600 hover:text-indigo-800 dark:text-indigo-400"
                      >
                        Review
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </main>
  );
}
