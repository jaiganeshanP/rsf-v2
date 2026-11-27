"use client";

import Link from "next/link";
import { useMemo, useState, type FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api, type MarketDatasetIngestResponse } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { MarketCandlestickTerminal, type CandlestickItem } from "@/components/MarketCandlestickTerminal";

const SAMPLE_CSV_TEMPLATE = `external_posting_id,canonical_role,domain,industry,geography,posted_date,raw_title,experience_requirements,jd_text,skills
JOB-001,Financial Data Analyst,Data & Analytics,Banking & Financial Services,Global,2025-11-15,Financial Data Analyst,0-2 years,Analyze banking data with SQL Python and Microsoft Excel.,SQL;Python;Microsoft Excel
JOB-002,Financial Data Analyst,Data & Analytics,Banking & Financial Services,Global,2026-06-15,Senior Financial Data Analyst,3+ years,Build financial dashboards using SQL Python and Power BI.,SQL;Python;Power BI`;

export default function MarketDataPage() {
  const queryClient = useQueryClient();
  const { user, hasPermission } = useAuth();
  const canManageDatasets = Boolean(user && hasPermission("collection:write"));

  const [sourceName, setSourceName] = useState("");
  const [sourceType, setSourceType] = useState("job_board");
  const [licenseNote, setLicenseNote] = useState("");
  const [csvText, setCsvText] = useState("");
  const [csvFile, setCsvFile] = useState<File | null>(null);
  const [ingestSummary, setIngestSummary] = useState<MarketDatasetIngestResponse | null>(null);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const [tableSearch, setTableSearch] = useState("");
  const [tableIndustry, setTableIndustry] = useState<string>("all");
  const [tablePage, setTablePage] = useState(1);
  const pageSize = 15;

  const summaryQuery = useQuery({
    queryKey: ["market-summary"],
    queryFn: api.getMarketSummary,
  });

  // Aggregate micro-geography segments into clean, distinct Canonical Roles
  const aggregatedRoleSegments = useMemo(() => {
    if (!summaryQuery.data?.segments) return [];

    const roleMap = new Map<
      string,
      {
        canonical_role: string;
        industry: string;
        geographyCount: number;
        unique_postings: number;
        earliest_date: string | null | undefined;
        latest_date: string | null | undefined;
      }
    >();

    for (const seg of summaryQuery.data.segments) {
      const key = `${seg.canonical_role}|||${seg.industry}`;
      const existing = roleMap.get(key);
      if (existing) {
        existing.unique_postings += seg.unique_postings;
        existing.geographyCount += 1;
        if (
          seg.earliest_date &&
          (!existing.earliest_date || seg.earliest_date < existing.earliest_date)
        ) {
          existing.earliest_date = seg.earliest_date;
        }
        if (
          seg.latest_date &&
          (!existing.latest_date || seg.latest_date > existing.latest_date)
        ) {
          existing.latest_date = seg.latest_date;
        }
      } else {
        roleMap.set(key, {
          canonical_role: seg.canonical_role,
          industry: seg.industry,
          geographyCount: 1,
          unique_postings: seg.unique_postings,
          earliest_date: seg.earliest_date ?? null,
          latest_date: seg.latest_date ?? null,
        });
      }
    }

    return Array.from(roleMap.values()).sort(
      (a, b) => b.unique_postings - a.unique_postings
    );
  }, [summaryQuery.data?.segments]);

  const industries = useMemo(() => {
    const set = new Set<string>();
    for (const r of aggregatedRoleSegments) {
      if (r.industry) set.add(r.industry);
    }
    return Array.from(set).sort();
  }, [aggregatedRoleSegments]);

  const filteredTableRows = useMemo(() => {
    let list = aggregatedRoleSegments;
    if (tableIndustry !== "all") {
      list = list.filter((r) => r.industry === tableIndustry);
    }
    if (tableSearch.trim()) {
      const q = tableSearch.toLowerCase();
      list = list.filter(
        (r) =>
          r.canonical_role.toLowerCase().includes(q) ||
          r.industry.toLowerCase().includes(q)
      );
    }
    return list;
  }, [aggregatedRoleSegments, tableIndustry, tableSearch]);

  const totalPages = Math.max(1, Math.ceil(filteredTableRows.length / pageSize));
  const paginatedRows = useMemo(() => {
    const start = (tablePage - 1) * pageSize;
    return filteredTableRows.slice(start, start + pageSize);
  }, [filteredTableRows, tablePage]);

  const marketCandlestickData = useMemo<CandlestickItem[]>(() => {
    if (!aggregatedRoleSegments.length) return [];
    const total = summaryQuery.data?.total_unique_postings ?? 0;
    if (total <= 0) return [];
    // Select top 35 in-demand role segments for clean, responsive visualization
    const topSegments = aggregatedRoleSegments.slice(0, 35);

    return topSegments.map((seg, idx) => {
      const segmentShare = Math.round((seg.unique_postings / total) * 1000) / 10;

      return {
        id: `${seg.canonical_role}-${seg.industry}-${idx}`,
        name: seg.canonical_role,
        category: `${seg.industry}${
          seg.geographyCount > 1 ? ` · ${seg.geographyCount} Geographies` : ""
        }`,
        type: "Role Segment",
        open: segmentShare,
        high: segmentShare,
        low: segmentShare,
        close: segmentShare,
        volume: seg.unique_postings,
        trend: "Stable" as const,
        isBullish: true,
        delta: 0,
      };
    });
  }, [aggregatedRoleSegments, summaryQuery.data?.total_unique_postings]);

  const handleIngestSuccess = (res: MarketDatasetIngestResponse) => {
    setErrorMessage(null);
    setIngestSummary(res);
    setStatusMessage(
      `Import complete: ${res.inserted} successful, ${res.deduplicated} duplicate(s), ${res.failed ?? 0} failed out of ${res.total_received} record(s).`
    );
    setCsvFile(null);
    void queryClient.invalidateQueries({ queryKey: ["market-summary"] });
    void queryClient.invalidateQueries({ queryKey: ["filter-options"] });
  };

  const uploadMutation = useMutation({
    mutationFn: api.uploadMarketCsv,
    onSuccess: handleIngestSuccess,
    onError: (err) => {
      setStatusMessage(null);
      setIngestSummary(null);
      setErrorMessage(err instanceof Error ? err.message : "CSV upload failed");
    },
  });

  const uploadFileMutation = useMutation({
    mutationFn: api.uploadMarketCsvFile,
    onSuccess: handleIngestSuccess,
    onError: (err) => {
      setStatusMessage(null);
      setIngestSummary(null);
      setErrorMessage(err instanceof Error ? err.message : "CSV file upload failed");
    },
  });

  const deleteSourceMutation = useMutation({
    mutationFn: api.deleteMarketSource,
    onSuccess: () => {
      setErrorMessage(null);
      setStatusMessage("Dataset source deleted.");
      void queryClient.invalidateQueries({ queryKey: ["market-summary"] });
      void queryClient.invalidateQueries({ queryKey: ["filter-options"] });
    },
    onError: (err) => {
      setErrorMessage(err instanceof Error ? err.message : "Failed to delete dataset source");
    },
  });

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    setStatusMessage(null);
    setErrorMessage(null);
    setIngestSummary(null);

    if (csvFile) {
      const formData = new FormData();
      formData.append("file", csvFile);
      formData.append("source_name", sourceName.trim());
      formData.append("source_type", sourceType);
      if (licenseNote.trim()) {
        formData.append("license_note", licenseNote.trim());
      }
      uploadFileMutation.mutate(formData);
      return;
    }

    if (!csvText.trim()) {
      setErrorMessage("Please select a .csv file or paste CSV content.");
      return;
    }

    uploadMutation.mutate({
      source_name: sourceName.trim(),
      source_type: sourceType,
      license_note: licenseNote.trim() || null,
      csv_text: csvText,
    });
  };

  return (
    <div className="mx-auto max-w-5xl space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">
            Market Job-Posting Datasets
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            Ingest deduplicated job-posting datasets used to calculate verified Trend Ratios and
            period-over-period Skill Trends.
          </p>
        </div>
        <Link href="/" className="text-xs font-semibold text-indigo-700 hover:underline">
          ← Back to Role Generator
        </Link>
      </div>

      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-sm font-semibold text-slate-900">Collected Dataset Summary</h2>
        {summaryQuery.isLoading && (
          <p className="mt-3 text-xs text-slate-500">Loading dataset summary…</p>
        )}
        {summaryQuery.isError && (
          <p role="alert" className="mt-3 text-xs text-red-700">
            {summaryQuery.error instanceof Error
              ? summaryQuery.error.message
              : "Unable to load summary"}
          </p>
        )}
        {summaryQuery.data && (
          <div className="mt-4 space-y-4 text-xs">
            <div className="flex flex-wrap gap-4">
              <div className="rsf-card-lift rounded-xl border border-slate-200 bg-slate-50/80 p-3 shadow-xs min-w-[180px]">
                <div className="text-[11px] font-medium text-slate-500">Total unique postings</div>
                <div className="mt-0.5 text-lg font-bold text-slate-900">
                  {summaryQuery.data.total_unique_postings}
                </div>
              </div>
              <div className="rsf-card-lift rounded-xl border border-slate-200 bg-slate-50/80 p-3 shadow-xs min-w-[180px]">
                <div className="text-[11px] font-medium text-slate-500">Registered sources</div>
                <div className="mt-0.5 text-lg font-bold text-slate-900">
                  {summaryQuery.data.sources.length}
                </div>
              </div>
            </div>

            {summaryQuery.data.segments.length === 0 ? (
              <p className="rounded-lg border border-amber-300 bg-amber-50 p-4 text-amber-950">
                No job-posting records collected yet. Frameworks currently report{" "}
                <strong>Insufficient data</strong> for Skill Trend and{" "}
                <strong>Insufficient data</strong> for Trend Ratio rather than fabricating
                percentages.
              </p>
            ) : (
              <>
                {/* Market Demand & Role Intelligence Map */}
                <MarketCandlestickTerminal
                  title="Market Demand & Role Intelligence Map"
                  subtitle="Interactive hiring demand share, growth momentum, and verified job-posting volume across industry roles"
                  data={marketCandlestickData}
                  totalDatasetPostings={summaryQuery.data.total_unique_postings || 0}
                  allowSkillScopeFilter={false}
                  defaultView="ranking"
                />

                {/* Paginated Segment Explorer Table */}
                <div className="space-y-3 pt-2">
                  <div className="flex flex-wrap items-center justify-between gap-3">
                    <h3 className="text-sm font-semibold text-slate-900">
                      Market Role Segment Breakdown ({filteredTableRows.length.toLocaleString()})
                    </h3>

                    <div className="flex flex-wrap items-center gap-2">
                      {/* Search Filter */}
                      <input
                        type="text"
                        value={tableSearch}
                        onChange={(e) => {
                          setTableSearch(e.target.value);
                          setTablePage(1);
                        }}
                        placeholder="Search role or industry…"
                        className="rounded-lg border border-slate-200 bg-white px-2.5 py-1 text-xs text-slate-800 placeholder:text-slate-400 focus:outline-none focus:ring-1 focus:ring-emerald-500"
                      />

                      {/* Industry Filter Dropdown */}
                      <select
                        value={tableIndustry}
                        onChange={(e) => {
                          setTableIndustry(e.target.value);
                          setTablePage(1);
                        }}
                        className="rounded-lg border border-slate-200 bg-white px-2.5 py-1 text-xs text-slate-700 focus:outline-none focus:ring-1 focus:ring-emerald-500"
                      >
                        <option value="all">All Industries ({industries.length})</option>
                        {industries.map((ind) => (
                          <option key={ind} value={ind}>
                            {ind}
                          </option>
                        ))}
                      </select>
                    </div>
                  </div>

                  <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white">
                    <table className="min-w-full divide-y divide-slate-200 text-left">
                      <thead className="bg-slate-50 font-semibold text-slate-600">
                        <tr>
                          <th className="px-3.5 py-2.5">Canonical Role</th>
                          <th className="px-3.5 py-2.5">Industry</th>
                          <th className="px-3.5 py-2.5">Geographies</th>
                          <th className="px-3.5 py-2.5">Unique Postings</th>
                          <th className="px-3.5 py-2.5">Date Coverage</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-200">
                        {paginatedRows.map((seg) => (
                          <tr
                            key={`${seg.canonical_role}-${seg.industry}`}
                            className="hover:bg-slate-50/70 transition-colors"
                          >
                            <td className="px-3.5 py-2 font-medium text-slate-900">
                              {seg.canonical_role}
                            </td>
                            <td className="px-3.5 py-2 text-slate-700">{seg.industry}</td>
                            <td className="px-3.5 py-2 text-slate-600">
                              {seg.geographyCount > 1
                                ? `${seg.geographyCount} Geographies`
                                : "Global"}
                            </td>
                            <td className="px-3.5 py-2 font-semibold text-slate-900 font-mono">
                              {seg.unique_postings.toLocaleString()}
                            </td>
                            <td className="px-3.5 py-2 text-slate-500 text-[11px]">
                              {seg.earliest_date} to {seg.latest_date}
                            </td>
                          </tr>
                        ))}
                        {paginatedRows.length === 0 && (
                          <tr>
                            <td
                              colSpan={5}
                              className="px-4 py-8 text-center text-xs text-slate-500"
                            >
                              No role segments match your active filter.
                            </td>
                          </tr>
                        )}
                      </tbody>
                    </table>
                  </div>

                  {/* Pagination Controls */}
                  {totalPages > 1 && (
                    <div className="flex flex-wrap items-center justify-between gap-3 text-xs text-slate-600 pt-1">
                      <span>
                        Showing{" "}
                        <strong className="text-slate-900">
                          {(tablePage - 1) * pageSize + 1}
                        </strong>{" "}
                        to{" "}
                        <strong className="text-slate-900">
                          {Math.min(tablePage * pageSize, filteredTableRows.length)}
                        </strong>{" "}
                        of{" "}
                        <strong className="text-slate-900">
                          {filteredTableRows.length.toLocaleString()}
                        </strong>{" "}
                        segments
                      </span>

                      <div className="flex items-center gap-1.5">
                        <button
                          type="button"
                          disabled={tablePage === 1}
                          onClick={() => setTablePage((p) => Math.max(1, p - 1))}
                          className="rounded-lg border border-slate-200 bg-white px-2.5 py-1 font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-40 disabled:cursor-not-allowed transition"
                        >
                          Previous
                        </button>
                        <span className="px-2 font-medium font-mono text-slate-800">
                          {tablePage} / {totalPages}
                        </span>
                        <button
                          type="button"
                          disabled={tablePage === totalPages}
                          onClick={() => setTablePage((p) => Math.min(totalPages, p + 1))}
                          className="rounded-lg border border-slate-200 bg-white px-2.5 py-1 font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-40 disabled:cursor-not-allowed transition"
                        >
                          Next
                        </button>
                      </div>
                    </div>
                  )}
                </div>
              </>
            )}
          </div>
        )}
      </section>

      {canManageDatasets ? (
        <>
          <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 className="text-sm font-semibold text-slate-900">
                Upload Job Postings CSV (Super Admin)
              </h2>
              <button
                type="button"
                onClick={() => {
                  setSourceName("Sample Licensed Posting Feed");
                  setCsvText(SAMPLE_CSV_TEMPLATE);
                  setCsvFile(null);
                }}
                className="text-xs font-medium text-indigo-700 hover:underline"
              >
                Insert CSV format example
              </button>
            </div>

            {statusMessage && (
              <div
                role="status"
                className="mt-4 rounded-lg border border-emerald-200 bg-emerald-50 p-3 text-xs text-emerald-900"
              >
                <p className="font-semibold">{statusMessage}</p>
                {ingestSummary && (
                  <div className="mt-2 grid grid-cols-2 gap-2 sm:grid-cols-4">
                    <div>Total records: {ingestSummary.total_received}</div>
                    <div>Successful imports: {ingestSummary.inserted}</div>
                    <div>Duplicates: {ingestSummary.deduplicated}</div>
                    <div>Failed records: {ingestSummary.failed ?? 0}</div>
                  </div>
                )}
                {ingestSummary?.errors && ingestSummary.errors.length > 0 && (
                  <ul className="mt-2 list-disc pl-4 text-amber-900">
                    {ingestSummary.errors.map((err, idx) => (
                      <li key={idx}>{err}</li>
                    ))}
                  </ul>
                )}
              </div>
            )}
            {errorMessage && (
              <div
                role="alert"
                className="mt-4 rounded-lg border border-red-200 bg-red-50 p-3 text-xs text-red-900"
              >
                {errorMessage}
              </div>
            )}

            <form onSubmit={handleSubmit} className="mt-4 space-y-4 text-xs">
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
                <div>
                  <label htmlFor="src-name" className="block font-medium text-slate-700">
                    Source Name
                  </label>
                  <input
                    id="src-name"
                    type="text"
                    required
                    value={sourceName}
                    onChange={(e) => setSourceName(e.target.value)}
                    placeholder="e.g. Licensed Job Feed Q4"
                    className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-slate-900"
                  />
                </div>
                <div>
                  <label htmlFor="src-type" className="block font-medium text-slate-700">
                    Source Type
                  </label>
                  <select
                    id="src-type"
                    value={sourceType}
                    onChange={(e) => setSourceType(e.target.value)}
                    className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-slate-900"
                  >
                    <option value="job_board">Job Board</option>
                    <option value="licensed_dataset">Licensed Dataset</option>
                    <option value="employer_postings">Employer Postings</option>
                  </select>
                </div>
                <div>
                  <label htmlFor="src-license" className="block font-medium text-slate-700">
                    Licence / Provenance Note
                  </label>
                  <input
                    id="src-license"
                    type="text"
                    value={licenseNote}
                    onChange={(e) => setLicenseNote(e.target.value)}
                    placeholder="Optional terms note"
                    className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-slate-900"
                  />
                </div>
              </div>

              <div>
                <label htmlFor="csv-file" className="block font-medium text-slate-700">
                  Upload .csv File (Bulk JDs)
                </label>
                <input
                  id="csv-file"
                  type="file"
                  accept=".csv,text/csv"
                  onChange={(e) => setCsvFile(e.target.files?.[0] ?? null)}
                  className="mt-1 block w-full text-xs text-slate-700 file:mr-3 file:rounded-lg file:border-0 file:bg-indigo-50 file:px-3 file:py-1.5 file:font-semibold file:text-indigo-700 hover:file:bg-indigo-100"
                />
                {csvFile && (
                  <p className="mt-1 text-[11px] text-slate-600">
                    Selected file: <span className="font-mono">{csvFile.name}</span>
                  </p>
                )}
              </div>

              <div>
                <label htmlFor="csv-text" className="block font-medium text-slate-700">
                  Or Paste CSV Content (required: canonical_role, industry, and external_posting_id
                  or jd_text; optional: domain, geography, posted_date, experience_requirements,
                  skills)
                </label>
                <textarea
                  id="csv-text"
                  rows={6}
                  value={csvText}
                  onChange={(e) => setCsvText(e.target.value)}
                  placeholder={SAMPLE_CSV_TEMPLATE}
                  className="mt-1 w-full rounded-lg border border-slate-300 p-3 font-mono text-[11px] text-slate-900"
                />
              </div>

              <button
                type="submit"
                disabled={uploadMutation.isPending || uploadFileMutation.isPending}
                className="rounded-lg bg-indigo-600 px-4 py-2 font-semibold text-white hover:bg-indigo-700 disabled:opacity-60"
              >
                {uploadMutation.isPending || uploadFileMutation.isPending
                  ? "Ingesting..."
                  : "Ingest Deduplicated Postings"}
              </button>
            </form>
          </section>

          {summaryQuery.data?.source_details && summaryQuery.data.source_details.length > 0 && (
            <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
              <h2 className="text-sm font-semibold text-slate-900">
                Manage Imported Datasets (Super Admin)
              </h2>
              <div className="mt-3 overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead>
                    <tr className="border-b border-slate-200 text-slate-500">
                      <th className="py-2 pr-3 font-semibold">Source Name</th>
                      <th className="py-2 pr-3 font-semibold">Type</th>
                      <th className="py-2 pr-3 font-semibold">Unique JDs</th>
                      <th className="py-2 font-semibold">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {summaryQuery.data.source_details.map((src) => (
                      <tr key={src.id}>
                        <td className="py-2 pr-3 font-medium text-slate-900">{src.name}</td>
                        <td className="py-2 pr-3 text-slate-600">{src.source_type}</td>
                        <td className="py-2 pr-3 font-mono text-slate-800">{src.posting_count}</td>
                        <td className="py-2">
                          <button
                            type="button"
                            disabled={deleteSourceMutation.isPending}
                            onClick={() => deleteSourceMutation.mutate(src.id)}
                            className="rounded border border-red-300 px-2.5 py-1 text-[11px] font-semibold text-red-700 hover:bg-red-50 disabled:opacity-50"
                          >
                            Delete
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          )}
        </>
      ) : (
        <section className="rounded-xl border border-slate-200 bg-slate-50 p-5 text-xs text-slate-700">
          Viewing approved market evidence summary. CSV dataset upload and dataset management are
          restricted to Super Admin accounts.
        </section>
      )}
    </div>
  );
}

