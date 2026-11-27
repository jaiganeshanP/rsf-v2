"use client";

import Link from "next/link";
import { useState, useEffect, useRef, type FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

export default function DataManagementPage() {
  const queryClient = useQueryClient();
  const { user, hasPermission } = useAuth();
  const canRead = Boolean(user && hasPermission("data_mgmt:read"));
  const canWrite = Boolean(user && hasPermission("data_mgmt:write"));
  const canRollback = Boolean(user && hasPermission("data_mgmt:delete"));

  const [datasetType, setDatasetType] = useState("job_descriptions");
  useEffect(()=>{if(user)setDatasetType(["platform_admin","super_admin"].includes(user.role)?"job_descriptions":"skills");},[user]);
  const [file, setFile] = useState<File | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [overwriteExisting, setOverwriteExisting] = useState(true);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [previewData, setPreviewData] = useState<{
    batch_uid: string;
    dataset_type: string;
    filename: string;
    total_rows: number;
    valid_rows: number;
    duplicate_rows: number;
    error_rows: number;
    preview_rows: Array<Record<string, string | number | string[] | undefined>>;
    errors: Array<{ row_number: number; error: string }>;
  } | null>(null);

  const [recordPage, setRecordPage] = useState(1);
  const [recordSearch, setRecordSearch] = useState("");
  const [activeSearch, setActiveSearch] = useState("");

  const datasetsQuery = useQuery({
    queryKey: ["dm-datasets"],
    queryFn: api.dataManagement.listDatasets,
    enabled: canRead,
  });

  const historyQuery = useQuery({
    queryKey: ["dm-history"],
    queryFn: () => api.dataManagement.listHistory(),
    enabled: canRead,
  });

  const recordsQuery = useQuery({
    queryKey: ["dataset-records", datasetType, recordPage, activeSearch],
    queryFn: () =>
      api.dataManagement.getRecords(datasetType, {
        page: recordPage,
        page_size: 20,
        search: activeSearch || undefined,
      }),
    enabled: canRead,
  });

  const previewMutation = useMutation({
    mutationFn: api.dataManagement.previewImport,
    onSuccess: (res) => {
      setErrorMsg(null);
      setStatusMsg(
        `Preview ready for ${res.filename}: ${res.valid_rows} valid, ${res.duplicate_rows} duplicate(s), ${res.error_rows} error(s) out of ${res.total_rows} row(s).`
      );
      setPreviewData(res);
      void queryClient.invalidateQueries({ queryKey: ["dm-history"] });
    },
    onError: (err) => {
      setStatusMsg(null);
      setErrorMsg(err instanceof Error ? err.message : "Failed to preview file");
    },
  });

  const confirmMutation = useMutation({
    mutationFn: api.dataManagement.confirmImport,
    onSuccess: (res) => {
      setErrorMsg(null);
      setStatusMsg(
        `Import ${res.batch.batch_uid} confirmed. ${res.batch.review_proposals_created ? `${res.batch.review_proposals_created} mapping change(s) await authorised review.` : `${res.batch.inserted_count} inserted, ${res.batch.updated_count} updated.`}`
      );
      setPreviewData(null);
      setFile(null);
      if(fileInputRef.current)fileInputRef.current.value="";
      void queryClient.invalidateQueries({ queryKey: ["dm-datasets"] });
      void queryClient.invalidateQueries({ queryKey: ["dm-history"] });
      void queryClient.invalidateQueries({ queryKey: ["market-summary"] });
      void queryClient.invalidateQueries({ queryKey: ["taxonomy-hierarchy"] });
      void queryClient.invalidateQueries({ queryKey: ["dataset-records"] });
    },
    onError: (err) => {
      setStatusMsg(null);
      setErrorMsg(err instanceof Error ? err.message : "Failed to confirm import");
    },
  });

  const rollbackMutation = useMutation({
    mutationFn: api.dataManagement.rollbackImport,
    onSuccess: (res) => {
      setErrorMsg(null);
      setStatusMsg(`Batch ${res.batch_uid} rolled back successfully.`);
      void queryClient.invalidateQueries({ queryKey: ["dm-datasets"] });
      void queryClient.invalidateQueries({ queryKey: ["dm-history"] });
      void queryClient.invalidateQueries({ queryKey: ["market-summary"] });
      void queryClient.invalidateQueries({ queryKey: ["dataset-records"] });
    },
    onError: (err) => {
      setStatusMsg(null);
      setErrorMsg(err instanceof Error ? err.message : "Rollback failed");
    },
  });

  if (!canRead) {
    return (
      <div className="mx-auto max-w-3xl space-y-4 rounded-xl border border-amber-300 bg-amber-50 p-6 text-sm text-amber-950">
        <h1 className="text-lg font-bold">Admin / Super Admin Access Required</h1>
        <p className="text-xs">
          Bulk CSV/Excel Data Management is restricted to Admin and Super Admin accounts. Regular
          users can view approved market evidence and skill frameworks.
        </p>
        <div className="flex gap-3 text-xs font-semibold">
          <Link href="/login" className="rounded-lg bg-indigo-600 px-3 py-2 text-white">
            Sign in
          </Link>
          <Link href="/" className="rounded-lg border border-amber-400 px-3 py-2">
            ← Back to Role Generator
          </Link>
        </div>
      </div>
    );
  }

  const datasets = datasetsQuery.data?.datasets ?? [];
  const selectedDataset = datasets.find((d) => d.dataset_type === datasetType);

  const handlePreview = (e: FormEvent) => {
    e.preventDefault();
    setStatusMsg(null);
    setErrorMsg(null);
    if (!file) {
      setErrorMsg("Please select a .csv or .xlsx file.");
      return;
    }
    const fd = new FormData();
    fd.append("dataset_type", datasetType);
    fd.append("overwrite_existing", String(overwriteExisting));
    fd.append("file", file);
    previewMutation.mutate(fd);
  };

  return (
    <div className="mx-auto max-w-6xl space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">
            Data Management (CSV &amp; Excel)
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            Bulk import, preview, validate, export, and manage JDs, roles, domains, stacks, skills,
            short forms, synonyms, and market evidence.
          </p>
        </div>
        <Link href="/" className="text-xs font-semibold text-indigo-700 hover:underline">
          ← Back to Role Generator
        </Link>
      </div>

      {statusMsg && (
        <div role="status" className="flex items-center justify-between rounded-lg border border-emerald-200 bg-emerald-50 p-3 text-xs text-emerald-900">
          <span>{statusMsg}</span>
          <button type="button" onClick={() => setStatusMsg(null)} className="ml-2 font-bold text-emerald-700 hover:text-emerald-900">✕</button>
        </div>
      )}
      {errorMsg && (
        <div role="alert" className="flex items-center justify-between rounded-lg border border-red-200 bg-red-50 p-3 text-xs text-red-900">
          <span>{errorMsg}</span>
          <button type="button" onClick={() => setErrorMsg(null)} className="ml-2 font-bold text-red-700 hover:text-red-900">✕</button>
        </div>
      )}

      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm space-y-4">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 text-xs">
          <div>
            <label htmlFor="dm-dataset" className="block font-semibold text-slate-800">
              1. Select Dataset
            </label>
            <select
              id="dm-dataset"
              value={datasetType}
              onChange={(e) => {
                setDatasetType(e.target.value);
                setPreviewData(null);
                setRecordPage(1);
                setRecordSearch("");
                setActiveSearch("");
              }}
              className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-slate-900"
            >
              {datasets.map((d) => (
                <option key={d.dataset_type} value={d.dataset_type}>
                  {d.label} ({d.record_count} records)
                </option>
              ))}
            </select>
            {selectedDataset && (
              <p className="mt-1 text-[11px] text-slate-500">
                {selectedDataset.dataset_type === "job_descriptions" || selectedDataset.dataset_type === "market_evidence" ? (
                  <span className="text-indigo-600 font-medium">
                    Approved aliases can identify a role. Missing posting IDs or industries are reported as unresolved; they are never invented.
                  </span>
                ) : (
                  <>Required columns: <span className="font-mono">{selectedDataset.required_columns.join(", ")}</span></>
                )}
              </p>
            )}
          </div>

          <div className="flex flex-wrap items-end gap-2">
            <button
              type="button"
              onClick={() =>
                void api.dataManagement.downloadFile(
                  `/api/v1/data-management/templates/${datasetType}?format=csv`,
                  `${datasetType}_template.csv`
                )
              }
              className="rounded-lg border border-slate-300 px-3 py-2 font-medium text-slate-700 hover:bg-slate-50"
            >
              Template (.csv)
            </button>
            <button
              type="button"
              onClick={() =>
                void api.dataManagement.downloadFile(
                  `/api/v1/data-management/templates/${datasetType}?format=xlsx`,
                  `${datasetType}_template.xlsx`
                )
              }
              className="rounded-lg border border-slate-300 px-3 py-2 font-medium text-slate-700 hover:bg-slate-50"
            >
              Template (.xlsx)
            </button>
            <button
              type="button"
              onClick={() =>
                void api.dataManagement.downloadFile(
                  `/api/v1/data-management/export/${datasetType}?format=csv`,
                  `${datasetType}_export.csv`
                )
              }
              className="rounded-lg border border-indigo-300 bg-indigo-50 px-3 py-2 font-medium text-indigo-800 hover:bg-indigo-100"
            >
              Export (.csv)
            </button>
            <button
              type="button"
              onClick={() =>
                void api.dataManagement.downloadFile(
                  `/api/v1/data-management/export/${datasetType}?format=xlsx`,
                  `${datasetType}_export.xlsx`
                )
              }
              className="rounded-lg border border-indigo-300 bg-indigo-50 px-3 py-2 font-medium text-indigo-800 hover:bg-indigo-100"
            >
              Export (.xlsx)
            </button>
          </div>
        </div>

        {canWrite && datasetType === "role_skill_mappings" && (
          <Link href="/framework-management" className="inline-block rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700">
            Import mappings in Framework Management
          </Link>
        )}
        {canWrite && datasetType !== "role_skill_mappings" && (
          <form onSubmit={handlePreview} className="space-y-3 border-t border-slate-100 pt-4 text-xs">
            <div className="flex flex-wrap items-center gap-4">
              <div>
                <label htmlFor="dm-file" className="block font-semibold text-slate-800">
                  2. Upload CSV (.csv) or Excel (.xlsx)
                </label>
                <input
                  id="dm-file"
                  ref={fileInputRef}
                  type="file"
                  accept=".csv,.xlsx"
                  onChange={(e) => setFile(e.target.files?.[0] ?? null)}
                  className="mt-1 block text-xs text-slate-700 file:mr-3 file:rounded-lg file:border-0 file:bg-indigo-50 file:px-3 file:py-1.5 file:font-semibold file:text-indigo-700"
                />
              </div>
              <label className="mt-4 inline-flex items-center gap-2 text-slate-700">
                <input
                  type="checkbox"
                  checked={overwriteExisting}
                  onChange={(e) => setOverwriteExisting(e.target.checked)}
                />
                Allow updating existing records by unique ID
              </label>
            </div>
            <button
              type="submit"
              disabled={previewMutation.isPending}
              className="rounded-lg bg-indigo-600 px-4 py-2 font-semibold text-white hover:bg-indigo-700 disabled:opacity-60"
            >
              {previewMutation.isPending ? "Validating..." : "Upload & Preview"}
            </button>
          </form>
        )}
      </section>

      {previewData && (
        <section className="rounded-xl border border-indigo-200 bg-white p-6 shadow-sm space-y-4 text-xs">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="text-sm font-semibold text-slate-900">
                Upload Preview: {previewData.filename} ({previewData.batch_uid})
              </h2>
              <p className="text-slate-600">
                Total: {previewData.total_rows} · Valid: {previewData.valid_rows} · Duplicates:{" "}
                {previewData.duplicate_rows} · Errors: {previewData.error_rows}
              </p>
            </div>
            <div className="flex gap-2">
              {previewData.error_rows > 0 && (
                <button
                  type="button"
                  onClick={() =>
                    void api.dataManagement.downloadFile(
                      `/api/v1/data-management/batches/${previewData.batch_uid}/errors.csv`,
                      `${previewData.batch_uid}_errors.csv`
                    )
                  }
                  className="rounded-lg border border-red-300 px-3 py-1.5 font-semibold text-red-700 hover:bg-red-50"
                >
                  Download Error Report (.csv)
                </button>
              )}
              {previewData.valid_rows > 0 && (
                <button
                  type="button"
                  disabled={confirmMutation.isPending}
                  onClick={() => confirmMutation.mutate(previewData.batch_uid)}
                  className="rounded-lg bg-emerald-600 px-4 py-1.5 font-semibold text-white hover:bg-emerald-700"
                >
                  {confirmMutation.isPending ? "Importing..." : "Confirm Import"}
                </button>
              )}
            </div>
          </div>

          {previewData.errors.length > 0 && (
            <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-red-900">
              <p className="font-semibold">Validation Errors:</p>
              <ul className="mt-1 list-disc pl-4">
                {previewData.errors.slice(0, 10).map((err, i) => (
                  <li key={i}>
                    Row {err.row_number}: {err.error}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {previewData.preview_rows.length > 0 && (() => {
            const hasSmartClassification = previewData.preview_rows.some(
              (r) => Array.isArray(r._auto_generated) && r._auto_generated.length > 0
            );
            const visibleCols = Object.keys(previewData.preview_rows[0]).filter(
              (col) => !col.startsWith("_")
            );

            return (
              <div className="space-y-3">
                {hasSmartClassification && (
                  <div className="rounded-lg border border-emerald-200 bg-emerald-50/80 p-3 text-emerald-900 dark:border-emerald-900/60 dark:bg-emerald-950/30 dark:text-emerald-300">
                    <div className="flex items-center gap-2 font-semibold">
                      <span>Approved role alias detected — review before import</span>
                    </div>
                    <p className="mt-0.5 text-[11px] text-emerald-800 dark:text-emerald-400">
                      The role was matched to an existing database identity. Source posting IDs and industries remain as supplied. Rows with unresolved fields are excluded and listed under Validation Errors.
                    </p>
                  </div>
                )}

                <div className="overflow-x-auto rounded-lg border border-slate-200 dark:border-zinc-800">
                  <table className="w-full text-left text-[11px]">
                    <thead className="bg-slate-50 dark:bg-zinc-900 border-b border-slate-200 dark:border-zinc-800 text-slate-600 dark:text-zinc-400">
                      <tr>
                        {visibleCols.map((col) => (
                          <th key={col} className="py-2 px-3 font-semibold uppercase tracking-wider text-[10px]">
                            {col}
                          </th>
                        ))}
                        {hasSmartClassification && (
                          <th className="py-2 px-3 font-semibold uppercase tracking-wider text-[10px]">
                            Classification Status
                          </th>
                        )}
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100 dark:divide-zinc-800">
                      {previewData.preview_rows.slice(0, 15).map((row, idx) => {
                        const autoGen = (row._auto_generated as string[]) || [];

                        return (
                          <tr key={idx} className="hover:bg-slate-50/50 dark:hover:bg-zinc-800/40">
                            {visibleCols.map((col) => {
                              const isAuto = autoGen.includes(col);
                              return (
                                <td key={col} className="max-w-[200px] truncate py-2 px-3 text-slate-800 dark:text-zinc-200">
                                  <span>{String(row[col] ?? "")}</span>
                                  {isAuto && (
                                    <span className="ml-1.5 inline-block rounded bg-purple-100 px-1 py-0.2 text-[9px] font-bold text-purple-700 dark:bg-purple-900/40 dark:text-purple-300">
                                      Auto
                                    </span>
                                  )}
                                </td>
                              );
                            })}
                            {hasSmartClassification && (
                              <td className="py-2 px-3 whitespace-nowrap">
                                <span className="rounded-full bg-indigo-100 px-2 py-0.5 text-[10px] font-semibold text-indigo-800 dark:bg-indigo-950 dark:text-indigo-300">
                                  {row._classification_method === "approved_database_alias" ? "Approved role identity" : "Supplied fields — source not verified"}
                                </span>
                              </td>
                            )}
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
              </div>
            );
          })()}
        </section>
      )}

      {/* 3. Live Stored Records Viewer */}
      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h2 className="text-sm font-semibold text-slate-900 flex items-center gap-2">
              <span>Live Stored Records</span>
              <span className="rounded-full bg-indigo-50 border border-indigo-200 px-2.5 py-0.5 text-[11px] font-bold text-indigo-700">
                {recordsQuery.data?.total != null
                  ? `${recordsQuery.data.total.toLocaleString()} total`
                  : `${selectedDataset?.record_count.toLocaleString() ?? "..."} total`}
              </span>
            </h2>
            <p className="mt-0.5 text-xs text-slate-500">
              Browse, search, and verify live database records for {selectedDataset?.label || datasetType}.
            </p>
          </div>

          {/* Search box */}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              setRecordPage(1);
              setActiveSearch(recordSearch.trim());
            }}
            className="flex items-center gap-2"
          >
            <div className="relative">
              <input
                type="text"
                placeholder="Search title, role, company..."
                value={recordSearch}
                onChange={(e) => setRecordSearch(e.target.value)}
                className="w-64 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs text-slate-900 placeholder:text-slate-400 focus:border-indigo-500 focus:outline-none"
              />
              {recordSearch && (
                <button
                  type="button"
                  onClick={() => {
                    setRecordSearch("");
                    setActiveSearch("");
                    setRecordPage(1);
                  }}
                  className="absolute right-2 top-1.5 text-xs text-slate-400 hover:text-slate-600"
                >
                  ✕
                </button>
              )}
            </div>
            <button
              type="submit"
              className="rounded-lg bg-slate-800 px-3 py-1.5 text-xs font-semibold text-white hover:bg-slate-900"
            >
              Search
            </button>
          </form>
        </div>

        {recordsQuery.isLoading ? (
          <div className="py-12 text-center text-xs text-slate-500">Loading stored records...</div>
        ) : recordsQuery.isError ? (
          <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-xs text-red-700">
            Failed to load records.
          </div>
        ) : !recordsQuery.data?.records.length ? (
          <div className="py-8 text-center text-xs text-slate-500">
            {activeSearch ? `No records found matching "${activeSearch}".` : "No records stored yet."}
          </div>
        ) : (
          <div className="space-y-3">
            <div className="overflow-x-auto rounded-lg border border-slate-200">
              <table className="w-full text-left text-[11px]">
                <thead className="bg-slate-50 border-b border-slate-200 text-slate-600">
                  <tr>
                    {recordsQuery.data.columns.map((col) => (
                      <th key={col} className="py-2.5 px-3 font-semibold uppercase tracking-wider text-[10px]">
                        {col.replace(/_/g, " ")}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {recordsQuery.data.records.map((r, i) => (
                    <tr key={i} className="hover:bg-slate-50/70 transition-colors">
                      {recordsQuery.data?.columns.map((col) => {
                        const val = r[col];
                        const text = Array.isArray(val) ? val.join(", ") : String(val ?? "—");
                        return (
                          <td key={col} className="max-w-[220px] truncate py-2 px-3 text-slate-800">
                            {col === "external_posting_id" ? (
                              <span className="font-mono text-[10px] text-slate-700 bg-slate-100 px-1.5 py-0.5 rounded">
                                {text}
                              </span>
                            ) : col === "canonical_role" ? (
                              <span className="font-semibold text-indigo-700">{text}</span>
                            ) : (
                              <span title={text}>{text}</span>
                            )}
                          </td>
                        );
                      })}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {/* Pagination */}
            <div className="flex items-center justify-between text-xs text-slate-600 pt-1">
              <span>
                Page <strong className="font-semibold text-slate-800">{recordsQuery.data.page}</strong> of{" "}
                <strong className="font-semibold text-slate-800">{recordsQuery.data.total_pages}</strong> (
                {recordsQuery.data.total.toLocaleString()} records)
              </span>
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  disabled={recordsQuery.data.page <= 1}
                  onClick={() => setRecordPage((p) => Math.max(1, p - 1))}
                  className="rounded border border-slate-300 px-2.5 py-1 text-xs font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-40"
                >
                  ← Prev
                </button>
                <button
                  type="button"
                  disabled={recordsQuery.data.page >= recordsQuery.data.total_pages}
                  onClick={() => setRecordPage((p) => p + 1)}
                  className="rounded border border-slate-300 px-2.5 py-1 text-xs font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-40"
                >
                  Next →
                </button>
              </div>
            </div>
          </div>
        )}
      </section>

      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-sm font-semibold text-slate-900">Import History &amp; Rollback</h2>
        <div className="mt-3 overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-200 text-slate-500">
                <th className="py-2 pr-3 font-semibold">Batch ID</th>
                <th className="py-2 pr-3 font-semibold">Dataset</th>
                <th className="py-2 pr-3 font-semibold">File</th>
                <th className="py-2 pr-3 font-semibold">Counts</th>
                <th className="py-2 pr-3 font-semibold">Uploaded By</th>
                <th className="py-2 pr-3 font-semibold">Status</th>
                <th className="py-2 font-semibold">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {(historyQuery.data?.batches ?? []).map((b) => (
                <tr key={b.batch_uid} className="hover:bg-slate-50/70 transition-colors">
                  <td className="py-2.5 pr-3 font-mono font-medium text-slate-800">{b.batch_uid}</td>
                  <td className="py-2.5 pr-3">{b.dataset_type}</td>
                  <td className="py-2.5 pr-3 text-slate-700">{b.filename}</td>
                  <td className="py-2.5 pr-3 font-mono text-[11px]">
                    <span className="text-emerald-700 font-semibold">{b.inserted_count} ins</span>
                    {" / "}
                    <span className="text-blue-700 font-semibold">{b.updated_count} upd</span>
                    {" / "}
                    <span className={b.error_rows > 0 ? "text-red-700 font-bold" : "text-slate-500"}>
                      {b.error_rows} err
                    </span>
                  </td>
                  <td className="py-2.5 pr-3 text-slate-600">{b.uploaded_by_email}</td>
                  <td className="py-2.5 pr-3">
                    {b.status === "COMMITTED" ? (
                      <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-200 bg-emerald-100 px-2.5 py-0.5 text-[11px] font-semibold text-emerald-800">
                        <span className="h-1.5 w-1.5 rounded-full bg-emerald-600"></span>
                        Success (Committed)
                      </span>
                    ) : b.status === "ROLLED_BACK" ? (
                      <span className="inline-flex items-center gap-1.5 rounded-full border border-red-200 bg-red-100 px-2.5 py-0.5 text-[11px] font-semibold text-red-800">
                        <span className="h-1.5 w-1.5 rounded-full bg-red-600"></span>
                        Rolled Back
                      </span>
                    ) : b.status === "FAILED" ? (
                      <span className="inline-flex items-center gap-1.5 rounded-full border border-red-200 bg-red-100 px-2.5 py-0.5 text-[11px] font-semibold text-red-800">
                        <span className="h-1.5 w-1.5 rounded-full bg-red-600"></span>
                        Failed
                      </span>
                    ) : (
                      <span className="inline-flex items-center gap-1.5 rounded-full border border-amber-200 bg-amber-100 px-2.5 py-0.5 text-[11px] font-semibold text-amber-800">
                        <span className="h-1.5 w-1.5 rounded-full bg-amber-600"></span>
                        {b.status}
                      </span>
                    )}
                  </td>
                  <td className="py-2.5">
                    <div className="flex items-center gap-2">
                      {b.status === "COMMITTED" ? (
                        <>
                          <span className="inline-flex items-center gap-1 rounded border border-emerald-300 bg-emerald-50 px-2 py-0.5 text-[11px] font-bold text-emerald-800">
                            <span>✓</span> Success
                          </span>
                          {canRollback && (
                            <button
                              type="button"
                              disabled={rollbackMutation.isPending}
                              onClick={() => {
                                if (
                                  window.confirm(
                                    `Are you sure you want to rollback batch ${b.batch_uid}? This will delete the imported records.`
                                  )
                                ) {
                                  rollbackMutation.mutate(b.batch_uid);
                                }
                              }}
                              className="rounded border border-red-300 bg-white px-2 py-0.5 text-[11px] font-semibold text-red-700 transition hover:bg-red-50 hover:border-red-400"
                              title="Rollback this batch"
                            >
                              Rollback
                            </button>
                          )}
                        </>
                      ) : b.status === "FAILED" || b.status === "ROLLED_BACK" ? (
                        <span className="inline-flex items-center gap-1 rounded border border-red-300 bg-red-50 px-2 py-0.5 text-[11px] font-bold text-red-800">
                          <span>✕</span> {b.status === "ROLLED_BACK" ? "Rolled Back" : "Failed"}
                        </span>
                      ) : b.status === "PREVIEW" ? (
                        <div className="flex items-center gap-1.5">
                          <span className="inline-flex items-center gap-1 rounded border border-blue-200 bg-blue-50 px-2 py-0.5 text-[11px] font-semibold text-blue-800">
                            Preview
                          </span>
                          {canWrite && (
                            <button
                              type="button"
                              disabled={confirmMutation.isPending}
                              onClick={() => confirmMutation.mutate(b.batch_uid)}
                              className="rounded bg-emerald-600 px-2 py-0.5 text-[11px] font-semibold text-white shadow-xs transition hover:bg-emerald-700"
                            >
                              Confirm
                            </button>
                          )}
                        </div>
                      ) : (
                        <span className="text-slate-400">—</span>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}

