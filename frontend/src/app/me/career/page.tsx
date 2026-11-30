"use client";

import { useState, useEffect, useCallback } from "react";
import Link from "next/link";
import {
  Compass,
  Sparkles,
  ArrowRight,
  Eye,
  EyeOff,
  CheckCircle2,
  Plus,
  Trash2,
  Layers,
  ChevronRight,
  Target,
  RefreshCw,
  AlertCircle,
} from "lucide-react";
import { useAuth } from "@/lib/auth-context";
import { getAuthToken, API_BASE, api } from "@/lib/api";
import { EducationalReelsCard } from "@/components/learning/EducationalReelsCard";

interface Aspiration {
  id?: string;
  target_role_id: string;
  target_role_title: string;
  department: string;
  shared_with_manager: boolean;
  readiness_pct: number;
  unmet_skills_count: number;
  added_on: string;
}

interface RoleOption {
  role_id: string;
  job_title: string;
  department_name?: string;
  career_level?: string;
}

export default function MyCareerAspirationsPage() {
  const { user } = useAuth();
  const [aspirations, setAspirations] = useState<Aspiration[]>([]);
  const [notice, setNotice] = useState("");
  const [showAddModal, setShowAddModal] = useState(false);
  const [newTargetRole, setNewTargetRole] = useState("");
  const [loading, setLoading] = useState(true);
  const [currentRole, setCurrentRole] = useState<{ id: string; title: string } | null>(null);
  const [availableRoles, setAvailableRoles] = useState<RoleOption[]>([]);
  const [submitting, setSubmitting] = useState(false);

  const fetchAspirationsAndRoles = useCallback(async () => {
    try {
      const token = getAuthToken();
      const headers: Record<string, string> = token ? { Authorization: `Bearer ${token}` } : {};

      // 1. Fetch current employee summary for distinct current role identification
      let currentRoleId = "";
      try {
        const sumRes = await fetch(`${API_BASE}/api/v1/me/skills/summary`, { headers });
        if (sumRes.ok) {
          const sumData = await sumRes.json();
          if (sumData?.employee?.role_id) {
            currentRoleId = sumData.employee.role_id;
            setCurrentRole({
              id: sumData.employee.role_id,
              title: sumData.employee.role_title || "Current Role",
            });
          }
        }
      } catch (err) {
        console.warn("Could not load employee summary:", err);
      }

      // 2. Fetch published organization roles
      try {
        const rolesRes = await fetch(`${API_BASE}/api/v1/org/roles/search`, { headers });
        if (rolesRes.ok) {
          const rolesData = await rolesRes.json();
          const roleList: RoleOption[] = Array.isArray(rolesData)
            ? rolesData
            : Array.isArray(rolesData?.roles)
            ? rolesData.roles
            : [];
          // Filter out current role to prevent selecting current role as career aspiration
          const eligible = roleList.filter((r) => r.role_id !== currentRoleId);
          setAvailableRoles(eligible);
          if (eligible.length > 0 && !newTargetRole) {
            setNewTargetRole(eligible[0].role_id);
          }
        }
      } catch (err) {
        console.warn("Could not load organization roles:", err);
      }

      // 3. Fetch saved aspirations
      const res = await fetch(`${API_BASE}/api/v1/mobility/aspirations`, { headers });
      if (res.ok) {
        const data = await res.json();
        if (Array.isArray(data)) {
          setAspirations(
            data.map((a: any) => ({
              id: a.id,
              target_role_id: a.target_role_id,
              target_role_title: a.target_role_title || a.target_role_id,
              department: a.readiness?.target_role_department || "Enterprise",
              shared_with_manager: Boolean(a.shared_with_manager),
              readiness_pct: typeof a.readiness?.readiness_percentage === "number"
                ? Math.round(a.readiness.readiness_percentage)
                : (typeof a.readiness?.share_met_percent === "number" ? Math.round(a.readiness.share_met_percent) : 0),
              unmet_skills_count: typeof a.readiness?.skills_gap_count === "number"
                ? a.readiness.skills_gap_count
                : 0,
              added_on: a.created_at ? a.created_at.split("T")[0] : new Date().toISOString().split("T")[0],
            }))
          );
        }
      }
    } catch (err) {
      console.warn("Could not load database aspirations:", err);
    } finally {
      setLoading(false);
    }
  }, [newTargetRole]);

  useEffect(() => {
    fetchAspirationsAndRoles();
  }, [fetchAspirationsAndRoles]);

  const toggleShareWithManager = async (roleId: string, aspirationId?: string) => {
    const current = aspirations.find((a) => a.target_role_id === roleId);
    if (!current) return;
    const nextState = !current.shared_with_manager;

    // Optimistic UI update
    setAspirations((prev) =>
      prev.map((a) => (a.target_role_id === roleId ? { ...a, shared_with_manager: nextState } : a))
    );

    try {
      const token = getAuthToken();
      if (aspirationId) {
        await fetch(`${API_BASE}/api/v1/mobility/aspirations/${aspirationId}/share`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            ...(token ? { Authorization: `Bearer ${token}` } : {}),
          },
          body: JSON.stringify({ shared_with_manager: nextState }),
        });
      }
      setNotice(
        nextState
          ? `Aspiration '${current.target_role_title}' is now shared with your reporting manager.`
          : `Aspiration '${current.target_role_title}' is now private to you.`
      );
    } catch (err) {
      console.warn("Failed to persist sharing status:", err);
    }
  };

  const handleAddAspiration = async () => {
    if (!newTargetRole) return;
    if (currentRole && newTargetRole === currentRole.id) {
      setNotice("Your current assigned role cannot be selected as a career mobility aspiration.");
      return;
    }

    setSubmitting(true);
    try {
      const token = getAuthToken();
      const res = await fetch(`${API_BASE}/api/v1/mobility/aspirations`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify({
          target_role_id: newTargetRole,
          aspiration_type: aspirations.length === 0 ? "PRIMARY" : "SECONDARY",
          shared_with_manager: false,
          notes: "Added via career aspirations cockpit",
        }),
      });

      if (!res.ok) {
        const errorData = await res.json().catch(() => ({}));
        throw new Error(errorData.detail || "Failed to create aspiration.");
      }

      setShowAddModal(false);
      setNotice("New career aspiration saved successfully (Private to you by default).");
      await fetchAspirationsAndRoles();
    } catch (err) {
      setNotice(err instanceof Error ? err.message : "Failed to add aspiration.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleRemove = async (roleId: string, aspirationId?: string) => {
    try {
      const token = getAuthToken();
      if (aspirationId) {
        await fetch(`${API_BASE}/api/v1/mobility/aspirations/${aspirationId}`, {
          method: "DELETE",
          headers: (token ? { Authorization: `Bearer ${token}` } : {}) as Record<string, string>,
        });
      }
      setAspirations((prev) => prev.filter((a) => a.target_role_id !== roleId));
      setNotice("Aspiration removed.");
    } catch (err) {
      console.warn("Failed to delete aspiration from database:", err);
      setAspirations((prev) => prev.filter((a) => a.target_role_id !== roleId));
    }
  };

  return (
    <div className="mx-auto max-w-5xl space-y-6 p-6">
      <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-[#F3F4F6] flex items-center gap-2">
            <Compass className="text-indigo-600 dark:text-indigo-400" /> My Career Aspirations &amp; Mobility
          </h1>
          <p className="text-sm text-slate-500">
            Explore future roles, inspect skill gaps privately without manager involvement, and share aspirations only when you are ready.
          </p>
          {currentRole && (
            <p className="mt-1 text-xs text-[#9CA3AF]">
              Current Assigned Role: <strong className="text-[#F3F4F6]">{currentRole.title}</strong>
            </p>
          )}
        </div>

        <button
          type="button"
          onClick={() => setShowAddModal(true)}
          className="flex items-center gap-1.5 rounded-md bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700 shadow-xs cursor-pointer"
        >
          <Plus size={14} /> Add Future Aspiration
        </button>
      </div>

      {notice && (
        <div className="rounded-lg border border-emerald-200 bg-emerald-50 p-4 text-sm text-emerald-800 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <CheckCircle2 size={16} />
            <span>{notice}</span>
          </div>
          <button onClick={() => setNotice("")} className="text-xs font-bold underline cursor-pointer">Dismiss</button>
        </div>
      )}

      {/* Privacy Notice Card */}
      <div className="rounded-xl border border-indigo-100 bg-indigo-50/50 p-4 text-xs text-indigo-900 dark:border-indigo-900 dark:bg-indigo-950/40 dark:text-indigo-200 flex items-start gap-3">
        <Sparkles size={18} className="text-indigo-600 shrink-0 mt-0.5" />
        <div>
          <p className="font-semibold">Privacy Rule Enforced</p>
          <p className="mt-0.5 text-indigo-700 dark:text-indigo-300">
            Your career ambitions are strictly confidential. Your manager cannot view any aspiration or comparison unless you explicitly toggle &ldquo;Share with Manager&rdquo;.
          </p>
        </div>
      </div>

      {/* Loading State */}
      {loading && (
        <div className="py-12 text-center text-slate-400">
          <RefreshCw className="w-6 h-6 animate-spin mx-auto mb-2 text-indigo-600" />
          <p className="text-xs">Loading career aspirations...</p>
        </div>
      )}

      {/* Empty State: Explicitly required "No Career Aspiration Selected" */}
      {!loading && aspirations.length === 0 && (
        <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-12 text-center dark:border-slate-800 dark:bg-slate-900">
          <Target className="mx-auto h-12 w-12 text-slate-300 dark:text-slate-600" />
          <h3 className="mt-3 text-base font-bold text-[#F3F4F6]">
            No Career Aspiration Selected
          </h3>
          <p className="mt-1 text-xs text-slate-500 max-w-sm mx-auto">
            You have not selected a target career mobility aspiration yet. Choose a future role to track your readiness and identify personalized development milestones.
          </p>
          <div className="mt-6 flex justify-center">
            <button
              type="button"
              onClick={() => setShowAddModal(true)}
              className="inline-flex items-center gap-1.5 rounded-md bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700 shadow-xs cursor-pointer"
            >
              <Plus size={14} /> Add First Career Aspiration
            </button>
          </div>
        </div>
      )}

      {/* Aspirations List */}
      {!loading && aspirations.length > 0 && (
        <div className="space-y-4">
          {aspirations.map((asp) => (
            <div
              key={asp.target_role_id}
              className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs dark:border-slate-800 dark:bg-slate-900"
            >
              <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
                <div className="space-y-1.5">
                  <div className="flex items-center gap-2">
                    {/* Scrubbed raw ID for regular business users, keep governance clean */}
                    {user?.role === "super_admin" || user?.role === "platform_admin" ? (
                      <span className="font-mono text-xs font-semibold text-slate-500">{asp.target_role_id}</span>
                    ) : null}
                    <span className="rounded bg-slate-100 px-2 py-0.5 text-[11px] font-medium text-slate-600 dark:bg-slate-800 dark:text-slate-300">
                      {asp.department}
                    </span>
                    {asp.shared_with_manager ? (
                      <span className="flex items-center gap-1 rounded bg-emerald-50 px-2 py-0.5 text-[11px] font-semibold text-emerald-700 border border-emerald-200">
                        <Eye size={12} /> Shared with Manager
                      </span>
                    ) : (
                      <span className="flex items-center gap-1 rounded bg-slate-100 px-2 py-0.5 text-[11px] font-medium text-slate-500">
                        <EyeOff size={12} /> Private (Only You)
                      </span>
                    )}
                  </div>

                  <h3 className="text-lg font-bold text-[#F3F4F6]">
                    {asp.target_role_title}
                  </h3>

                  <p className="text-xs text-slate-500">
                    Target Role Readiness: <strong className="text-indigo-600 font-bold">{asp.readiness_pct}%</strong> · {asp.unmet_skills_count} competency gap(s) to close
                  </p>
                </div>

                <div className="flex flex-wrap items-center gap-2">
                  <button
                    type="button"
                    onClick={() => toggleShareWithManager(asp.target_role_id, asp.id)}
                    className={`rounded-md border px-3 py-1.5 text-xs font-semibold transition cursor-pointer ${
                      asp.shared_with_manager
                        ? "border-slate-300 bg-white text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
                        : "border-indigo-300 bg-indigo-50 text-indigo-700 hover:bg-indigo-100"
                    }`}
                  >
                    {asp.shared_with_manager ? "Make Private" : "Share with Manager"}
                  </button>

                  <Link
                    href={`/moves?from=${encodeURIComponent(currentRole?.id || "R001")}&to=${encodeURIComponent(asp.target_role_id)}`}
                    className="rounded-md bg-slate-900 px-3 py-1.5 text-xs font-semibold text-white hover:bg-slate-800 dark:bg-slate-100 dark:text-slate-900 flex items-center gap-1 cursor-pointer"
                  >
                    Inspect Gaps <ChevronRight size={14} />
                  </Link>

                  <button
                    type="button"
                    onClick={() => handleRemove(asp.target_role_id, asp.id)}
                    className="rounded-md p-1.5 text-slate-400 hover:text-rose-600 cursor-pointer"
                    title="Remove aspiration"
                  >
                    <Trash2 size={16} />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Educational Career Reels from Pixel Courses API */}
      <div className="mt-8">
        <EducationalReelsCard initialCategory="Career tips" title="Career Advancement & Interview Video Tips" compact={true} limit={6} />
      </div>

      {/* Add Aspiration Modal */}
      {showAddModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-xs p-4">
          <div className="w-full max-w-md rounded-xl border border-slate-200 bg-white p-6 shadow-xl dark:border-slate-800 dark:bg-slate-900">
            <h3 className="text-lg font-bold text-[#F3F4F6]">Add Career Aspiration</h3>
            <p className="mt-1 text-xs text-slate-500">
              Select a target role to track your readiness and personalized skill milestones.
            </p>

            <div className="mt-4 space-y-3">
              <label className="block text-xs font-semibold text-[#9CA3AF]">
                Target Role
              </label>
              {availableRoles.length === 0 ? (
                <p className="text-xs text-slate-500 italic">No alternative published roles available in organization.</p>
              ) : (
                <select
                  value={newTargetRole}
                  onChange={(e) => setNewTargetRole(e.target.value)}
                  className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
                >
                  {availableRoles.map((role) => (
                    <option key={role.role_id} value={role.role_id}>
                      {role.job_title} ({role.department_name || "General"})
                    </option>
                  ))}
                </select>
              )}
              {currentRole && (
                <p className="text-[11px] text-slate-500">
                  Current assigned role: <strong>{currentRole.title}</strong> is excluded from aspirational choices.
                </p>
              )}
            </div>

            <div className="mt-6 flex justify-end gap-2">
              <button
                type="button"
                onClick={() => setShowAddModal(false)}
                className="rounded-md border border-slate-300 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50 cursor-pointer"
              >
                Cancel
              </button>
              <button
                type="button"
                disabled={submitting || availableRoles.length === 0}
                onClick={handleAddAspiration}
                className="rounded-md bg-indigo-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700 disabled:opacity-50 cursor-pointer"
              >
                {submitting ? "Saving..." : "Save Aspiration"}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
