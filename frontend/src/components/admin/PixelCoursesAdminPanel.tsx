"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
  Database,
  RefreshCw,
  CheckCircle2,
  AlertTriangle,
  Layers,
  Film,
  BookOpen,
  ShieldCheck,
  Clock,
  ArrowUpRight,
  Sparkles,
} from "lucide-react";
import { api, type PixelCoursesStatusOut, type PixelCoursesSyncHistoryOut } from "@/lib/api";

export function PixelCoursesAdminPanel() {
  const queryClient = useQueryClient();
  const [feedbackMsg, setFeedbackMsg] = useState<{ type: "success" | "error"; text: string } | null>(null);

  const {
    data: statusData,
    isLoading: statusLoading,
    refetch: refetchStatus,
  } = useQuery({
    queryKey: ["pixel-courses-status"],
    queryFn: () => api.pixelCourses.getStatus(),
  });

  const {
    data: historyData,
    isLoading: historyLoading,
    refetch: refetchHistory,
  } = useQuery({
    queryKey: ["pixel-courses-history"],
    queryFn: () => api.pixelCourses.getSyncHistory(50),
  });

  const syncSkillsMutation = useMutation({
    mutationFn: () => api.pixelCourses.syncSkills(),
    onSuccess: (data) => {
      setFeedbackMsg({
        type: "success",
        text: `Skills synchronization completed! Created: ${data.created_count}, Skipped: ${data.skipped_count}, Failed: ${data.failed_count}`,
      });
      queryClient.invalidateQueries({ queryKey: ["pixel-courses-status"] });
      queryClient.invalidateQueries({ queryKey: ["pixel-courses-history"] });
    },
    onError: (err: any) => {
      setFeedbackMsg({
        type: "error",
        text: err?.message || "Skills synchronization failed",
      });
    },
  });

  const syncReelsMutation = useMutation({
    mutationFn: () => api.pixelCourses.syncReels(),
    onSuccess: (data) => {
      setFeedbackMsg({
        type: "success",
        text: `Educational reels refreshed! Pulled: ${data.total_records}, New: ${data.created_count}, Updated: ${data.skipped_count}`,
      });
      queryClient.invalidateQueries({ queryKey: ["pixel-courses-status"] });
      queryClient.invalidateQueries({ queryKey: ["pixel-courses-history"] });
      queryClient.invalidateQueries({ queryKey: ["educational-reels"] });
    },
    onError: (err: any) => {
      setFeedbackMsg({
        type: "error",
        text: err?.message || "Reels synchronization failed",
      });
    },
  });

  return (
    <div className="space-y-6">
      {/* Top Banner & Quick Metrics */}
      <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-6">
          <div>
            <div className="flex items-center gap-2.5 mb-1.5">
              <span className="p-2 rounded-xl bg-indigo-500/10 text-indigo-400 border border-indigo-500/20">
                <Database className="w-5 h-5" />
              </span>
              <h2 className="text-xl font-bold text-white">Pixel Courses API Integration</h2>
              <span
                className={`px-2.5 py-0.5 rounded-full text-xs font-semibold border ${
                  statusData?.is_configured
                    ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/20"
                    : "bg-amber-500/10 text-amber-400 border-amber-500/20"
                }`}
              >
                {statusData?.is_configured ? "Connected & Active" : "Pending Config"}
              </span>
            </div>
            <p className="text-sm text-slate-400">
              Synchronize canonical RSF skills, pull short-form educational reels, and link verified online course catalogs.
            </p>
          </div>

          {/* Sync Trigger Actions */}
          <div className="flex flex-wrap items-center gap-2.5">
            <button
              type="button"
              onClick={() => syncSkillsMutation.mutate()}
              disabled={syncSkillsMutation.isPending || syncReelsMutation.isPending}
              className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl text-xs font-semibold bg-emerald-600 hover:bg-emerald-500 text-white shadow-lg shadow-emerald-900/30 transition-all disabled:opacity-50"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${syncSkillsMutation.isPending ? "animate-spin" : ""}`} />
              {syncSkillsMutation.isPending ? "Exporting Skills..." : "Export Skills Catalog (Batch ≤500)"}
            </button>

            <button
              type="button"
              onClick={() => syncReelsMutation.mutate()}
              disabled={syncSkillsMutation.isPending || syncReelsMutation.isPending}
              className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 transition-all disabled:opacity-50"
            >
              <Film className={`w-3.5 h-3.5 ${syncReelsMutation.isPending ? "animate-spin" : ""}`} />
              {syncReelsMutation.isPending ? "Refreshing Reels..." : "Pull Educational Reels"}
            </button>
          </div>
        </div>

        {/* Feedback Alert */}
        {feedbackMsg && (
          <div
            className={`p-4 rounded-xl mb-6 text-sm flex items-center justify-between gap-3 border ${
              feedbackMsg.type === "success"
                ? "bg-emerald-950/30 border-emerald-800 text-emerald-200"
                : "bg-rose-950/30 border-rose-800 text-rose-200"
            }`}
          >
            <div className="flex items-center gap-2">
              {feedbackMsg.type === "success" ? (
                <CheckCircle2 className="w-4 h-4 text-emerald-400" />
              ) : (
                <AlertTriangle className="w-4 h-4 text-rose-400" />
              )}
              <span>{feedbackMsg.text}</span>
            </div>
            <button
              type="button"
              onClick={() => setFeedbackMsg(null)}
              className="text-xs font-medium underline opacity-80 hover:opacity-100"
            >
              Dismiss
            </button>
          </div>
        )}

        {/* Metrics Grid */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 pt-4 border-t border-slate-800/80">
          <div className="p-3.5 bg-slate-800/40 rounded-xl border border-slate-800">
            <span className="text-xs text-slate-400 block mb-1">API Base URL</span>
            <span className="text-xs font-mono font-medium text-slate-200 truncate block">
              {statusData?.base_url || "—"}
            </span>
          </div>

          <div className="p-3.5 bg-slate-800/40 rounded-xl border border-slate-800">
            <span className="text-xs text-slate-400 block mb-1">Client ID (Masked)</span>
            <span className="text-xs font-mono font-medium text-slate-200 block">
              {statusData?.client_id_masked || "—"}
            </span>
          </div>

          <div className="p-3.5 bg-slate-800/40 rounded-xl border border-slate-800">
            <span className="text-xs text-slate-400 block mb-1">Cached Courses</span>
            <span className="text-lg font-bold text-emerald-400 block">
              {statusData?.total_cached_courses ?? 0}
            </span>
          </div>

          <div className="p-3.5 bg-slate-800/40 rounded-xl border border-slate-800">
            <span className="text-xs text-slate-400 block mb-1">Educational Reels</span>
            <span className="text-lg font-bold text-indigo-400 block">
              {statusData?.total_cached_reels ?? 0}
            </span>
          </div>
        </div>
      </div>

      {/* Sync Audit History Table */}
      <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h3 className="text-base font-bold text-white">Synchronization Audit History</h3>
            <p className="text-xs text-slate-400">
              Complete transactional history of imports, duplicates skipped, and API sync runs.
            </p>
          </div>
          <button
            type="button"
            onClick={() => refetchHistory()}
            className="p-2 rounded-xl text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
            title="Refresh history"
          >
            <RefreshCw className="w-4 h-4" />
          </button>
        </div>

        {historyLoading ? (
          <div className="py-12 flex justify-center">
            <div className="h-6 w-6 animate-spin rounded-full border-2 border-emerald-500 border-t-transparent" />
          </div>
        ) : !historyData || historyData.length === 0 ? (
          <div className="py-12 text-center text-sm text-slate-500 bg-slate-850 rounded-xl">
            No synchronization history recorded yet. Use the buttons above to trigger your first export or reel sync.
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs text-slate-300">
              <thead className="bg-slate-800/60 text-slate-400 font-semibold border-b border-slate-800">
                <tr>
                  <th className="py-3 px-3">Started At</th>
                  <th className="py-3 px-3">Sync Type</th>
                  <th className="py-3 px-3">Total</th>
                  <th className="py-3 px-3">Created</th>
                  <th className="py-3 px-3">Skipped</th>
                  <th className="py-3 px-3">Failed</th>
                  <th className="py-3 px-3">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800">
                {historyData.map((row) => (
                  <tr key={row.id} className="hover:bg-slate-800/40 transition-colors">
                    <td className="py-3 px-3 font-mono text-slate-400">
                      {new Date(row.started_at).toLocaleString()}
                    </td>
                    <td className="py-3 px-3">
                      <span className="capitalize font-medium text-slate-200">
                        {row.sync_type.replace("_", " ")}
                      </span>
                    </td>
                    <td className="py-3 px-3 font-semibold text-slate-100">{row.total_records}</td>
                    <td className="py-3 px-3 text-emerald-400 font-medium">+{row.created_count}</td>
                    <td className="py-3 px-3 text-amber-400">{row.skipped_count}</td>
                    <td className="py-3 px-3 text-rose-400">{row.failed_count}</td>
                    <td className="py-3 px-3">
                      <span
                        className={`inline-flex items-center px-2 py-0.5 rounded-full text-[10px] font-semibold ${
                          row.status === "SUCCESS"
                            ? "bg-emerald-500/10 text-emerald-400 border border-emerald-500/30"
                            : row.status === "PARTIAL_SUCCESS"
                            ? "bg-amber-500/10 text-amber-400 border border-amber-500/30"
                            : "bg-rose-500/10 text-rose-400 border border-rose-500/30"
                        }`}
                      >
                        {row.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
