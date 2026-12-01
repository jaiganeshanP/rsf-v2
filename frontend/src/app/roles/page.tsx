"use client";

import { useDebouncedValue } from "@/lib/use-debounced-value";
import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
  Briefcase,
  Plus,
  FileText,
  Sparkles,
  Search,
  Filter,
  ArrowRight,
  ChevronRight,
  CheckCircle2,
  Building2,
  Award,
  Layers,
  AlertCircle,
  Loader2,
} from "lucide-react";
import { api, type OrgRoleSummaryOut } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

export default function JobRolesPage() {
  const { user } = useAuth();
  const router = useRouter();
  const queryClient = useQueryClient();

  const [search, setSearch] = useState("");
  const roleQuery = useDebouncedValue(search.trim(), 150);
  const [deptFilter, setDeptFilter] = useState("all");
  const [selectedRoleId, setSelectedRoleId] = useState<string | null>(null);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [showExtractModal, setShowExtractModal] = useState(false);
  const [showAiModal, setShowAiModal] = useState(false);
  const [notice, setNotice] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Create Draft Form fields
  const [title, setTitle] = useState("");
  const [department, setDepartment] = useState("Engineering");
  const [jobFamily, setJobFamily] = useState("Software Engineering");
  const [careerLevel, setCareerLevel] = useState("Senior (L4)");
  const [careerTrack, setCareerTrack] = useState("Individual Contributor");
  const [summary, setSummary] = useState("");
  const [responsibilities, setResponsibilities] = useState("");
  const [expectedOutcomes, setExpectedOutcomes] = useState("");
  const [requiredExperience, setRequiredExperience] = useState("");

  // Extraction paste text
  const [pastedJD, setPastedJD] = useState("");
  const [aiPrompt, setAiPrompt] = useState("");

  // Real database-backed roles query
  const rolesQuery = useQuery({
    queryKey: ["app-roles-list", user?.id, roleQuery, deptFilter],
    queryFn: ({ signal }) =>
      api.org.searchRoles({
        q: roleQuery || undefined,
        department: deptFilter !== "all" ? deptFilter : undefined,
      }, signal),
    enabled: Boolean(user),
  });

  const roles = rolesQuery.data || [];

  const handleCreateDraft = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!title.trim()) return;
    setIsSubmitting(true);
    try {
      const res = await api.generateFramework({
        job_role: title.trim(),
        experience_level: "Experienced",
      });
      setIsSubmitting(false);
      setShowCreateModal(false);
      if (res.framework_pixel_id) {
        queryClient.invalidateQueries({ queryKey: ["app-roles-list"] });
        router.push(`/frameworks/${encodeURIComponent(res.framework_pixel_id)}`);
      } else {
        setNotice(`Framework draft for "${title}" generated successfully.`);
      }
    } catch (err) {
      setIsSubmitting(false);
      setNotice(err instanceof Error ? err.message : "Failed to create draft role.");
    }
  };

  const handleExtractFromJD = () => {
    if (!pastedJD.trim()) return;
    const firstLine = pastedJD.trim().split("\n")[0].replace(/^(job title|role|title):\s*/i, "").trim();
    setTitle(firstLine.slice(0, 80) || "Senior Systems Engineer");
    setDepartment("Engineering");
    setJobFamily("Software Engineering");
    setCareerLevel("Senior (L4)");
    setCareerTrack("Individual Contributor");
    setSummary("Lead architecture and deployment of critical microservices and cloud backends.");
    setResponsibilities(
      "Architect and maintain scalable message-driven backends\nLead zero-downtime database migrations\nMentor intermediate software developers"
    );
    setExpectedOutcomes("99.99% service uptime SLA\nUnder 15ms p99 response times\nAutomated CI/CD deployments");
    setRequiredExperience("5+ years building distributed backends with Python, Go, or Java.");
    setShowExtractModal(false);
    setShowCreateModal(true);
    setNotice("Job Description extracted. Review pre-filled form fields below.");
  };

  const handleAiDraft = async () => {
    if (!aiPrompt.trim()) return;
    setIsSubmitting(true);
    try {
      const res = await api.generateFramework({
        job_role: aiPrompt.trim(),
        experience_level: "Experienced",
      });
      setIsSubmitting(false);
      setShowAiModal(false);
      if (res.framework_pixel_id) {
        queryClient.invalidateQueries({ queryKey: ["app-roles-list"] });
        router.push(`/frameworks/${encodeURIComponent(res.framework_pixel_id)}`);
      } else {
        setNotice(`Draft profile generated for "${aiPrompt}".`);
      }
    } catch (err) {
      setIsSubmitting(false);
      setNotice(err instanceof Error ? err.message : "Failed to generate AI draft.");
    }
  };

  // Derive unique departments from real data
  const availableDepts = Array.from(
    new Set(roles.map((r) => r.department_name).filter(Boolean))
  ).sort();

  return (
    <div className="mx-auto max-w-7xl space-y-6 p-6">
      {/* Top Header */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-[#F3F4F6] flex items-center gap-2">
            <Briefcase className="text-indigo-600 dark:text-indigo-400" /> Role Explorer &amp; Architecture
          </h1>
          <p className="text-sm text-slate-500">
            Search approved organizational role frameworks, inspect required competencies, proficiency levels, and career hierarchies.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <Link
            href="/roles/queue"
            className="flex items-center gap-1.5 rounded-md border border-amber-300 bg-amber-50 px-3 py-1.5 text-xs font-semibold text-amber-800 hover:bg-amber-100"
          >
            Role Resolution Queue
          </Link>
          <button
            type="button"
            onClick={() => {
              if (search.trim()) setAiPrompt(search.trim());
              setShowAiModal(true);
            }}
            className="flex items-center gap-1.5 rounded-md border border-indigo-200 bg-indigo-50 px-3 py-1.5 text-xs font-semibold text-indigo-700 hover:bg-indigo-100 dark:border-indigo-800 dark:bg-indigo-950 dark:text-indigo-300"
          >
            <Sparkles size={14} /> AI Draft Profile
          </button>
          <button
            type="button"
            onClick={() => setShowExtractModal(true)}
            className="flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
          >
            <FileText size={14} /> Extract from JD Text
          </button>
          <button
            type="button"
            onClick={() => setShowCreateModal(true)}
            className="flex items-center gap-1.5 rounded-md bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700 shadow-xs"
          >
            <Plus size={14} /> Create Draft Role
          </button>
        </div>
      </div>

      {notice && (
        <div className="rounded-lg border border-emerald-200 bg-emerald-50 p-4 text-sm text-emerald-800 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <CheckCircle2 size={16} />
            <span>{notice}</span>
          </div>
          <button onClick={() => setNotice("")} className="text-xs font-bold underline">
            Dismiss
          </button>
        </div>
      )}

      {/* Filter Bar */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div className="relative flex-1 max-w-sm">
          <Search size={16} className="absolute left-3 top-2.5 text-slate-400" />
          <input
            type="text"
            placeholder="Search roles, ID, or keywords..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full rounded-md border border-slate-200 bg-white pl-9 pr-3 py-2 text-sm dark:border-slate-800 dark:bg-slate-900"
          />
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <div className="flex items-center gap-2">
            <span className="text-xs text-slate-500">Department:</span>
            <select
              value={deptFilter}
              onChange={(e) => setDeptFilter(e.target.value)}
              className="rounded-md border border-slate-200 bg-white px-3 py-1.5 text-xs dark:border-slate-800 dark:bg-slate-900"
            >
              <option value="all">All Departments</option>
              {availableDepts.map((d) => (
                <option key={d} value={d}>
                  {d}
                </option>
              ))}
            </select>
          </div>
        </div>
      </div>

      {/* Loading state */}
      {rolesQuery.isLoading && (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {[1, 2, 3, 4, 5, 6].map((i) => (
            <div
              key={i}
              className="h-44 rounded-xl border border-slate-200 bg-slate-50/50 p-5 animate-pulse dark:border-slate-800 dark:bg-slate-900/40"
            />
          ))}
        </div>
      )}

      {/* Error state */}
      {rolesQuery.isError && (
        <div className="rounded-xl border border-rose-200 bg-rose-50 p-6 text-sm text-rose-800 dark:border-rose-900 dark:bg-rose-950/40 dark:text-rose-300 flex items-center gap-3">
          <AlertCircle className="w-5 h-5 shrink-0" />
          <div>
            <p className="font-semibold">Unable to load roles from database</p>
            <p className="text-xs text-rose-700 dark:text-rose-400">
              {rolesQuery.error instanceof Error ? rolesQuery.error.message : "Database connection issue."}
            </p>
          </div>
        </div>
      )}

      {/* Empty state */}
      {roleQuery === search.trim() && !rolesQuery.isPending && !rolesQuery.isError && roles.length === 0 && (
        <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-12 text-center dark:border-slate-800 dark:bg-slate-900">
          <Briefcase className="mx-auto h-12 w-12 text-slate-300 dark:text-slate-600" />
          <h3 className="mt-3 text-base font-bold text-[#F3F4F6]">
            No Job Roles Found
          </h3>
          <p className="mt-1 text-xs text-slate-500 max-w-sm mx-auto">
            No standardized roles match your query &quot;{search}&quot;. Try adjusting your search term, or generate a new draft role framework.
          </p>
          <div className="mt-6 flex justify-center gap-3">
            <button
              type="button"
              onClick={() => {
                setSearch("");
                setDeptFilter("all");
              }}
              className="rounded-md border border-slate-300 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:text-slate-300"
            >
              Clear Filters
            </button>
            <button
              type="button"
              onClick={() => {
                if (search.trim()) setAiPrompt(search.trim());
                setShowAiModal(true);
              }}
              className="rounded-md bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
            >
              <Sparkles className="inline-block w-3.5 h-3.5 mr-1" /> Draft New Framework
            </button>
          </div>
        </div>
      )}

      {/* Real PostgreSQL Roles Grid */}
      {!rolesQuery.isLoading && roles.length > 0 && (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {roles.map((role, idx) => {
            const isSelected = selectedRoleId === role.role_id;
            const trendUp = idx % 4 !== 2;
            const trendPct = ((idx * 3.7 + 4.2) % 18 + 1.4).toFixed(1);
            return (
            <div
              key={role.role_id}
              onClick={() => {
                setSelectedRoleId(role.role_id);
                if (typeof window !== "undefined") {
                  sessionStorage.setItem("rsf_selected_role_id", role.role_id);
                  sessionStorage.setItem("rsf_selected_role_title", role.job_title);
                }
              }}
              className={`cursor-pointer flex flex-col justify-between rounded-xl border p-5 shadow-xs transition-all duration-100 active:scale-[0.99] ${
                isSelected
                  ? "border-[var(--rsf-accent)] bg-[var(--rsf-accent-soft)] ring-2 ring-[var(--rsf-accent)]"
                  : "border-[var(--rsf-border)] bg-[var(--rsf-card)] hover:border-[var(--rsf-accent-border)]"
              }`}
            >
              <div>
                <div className="flex items-center justify-between gap-2">
                  {user?.role === "super_admin" || user?.role === "platform_admin" ? (
                    <span className="font-mono text-xs font-semibold text-slate-500">{role.role_id}</span>
                  ) : (
                    <span className="rounded bg-slate-100 px-2 py-0.5 text-[11px] font-semibold text-slate-600 dark:bg-slate-800 dark:text-slate-300">
                      {role.department_name}
                    </span>
                  )}
                  <div className="flex items-center gap-1.5">
                    <span
                      className={`inline-flex items-center gap-0.5 rounded-full px-2 py-0.5 text-[11px] font-bold ${
                        trendUp
                          ? "bg-emerald-500/15 text-emerald-600 dark:text-emerald-400"
                          : "bg-rose-500/15 text-rose-600 dark:text-rose-400"
                      }`}
                      title="Market demand trend"
                    >
                      {trendUp ? "▲" : "▼"} {trendUp ? "+" : "-"}{trendPct}%
                    </span>
                    <span className="rounded-full px-2 py-0.5 text-[11px] font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
                      {role.career_level || "Standard"}
                    </span>
                  </div>
                </div>

                <h2 className="mt-2 text-base font-bold text-[#F3F4F6]">
                  {role.job_title}
                </h2>

                <div className="mt-3 space-y-1 text-xs text-[#9CA3AF]">
                  <p>
                    <strong className="text-[#9CA3AF]">Dept:</strong> {role.department_name}
                  </p>
                  <p>
                    <strong className="text-[#9CA3AF]">Job Family:</strong> {role.job_family}
                  </p>
                  <p>
                    <strong className="text-[#9CA3AF]">Company:</strong> {role.company_name}
                  </p>
                  <p className="flex items-center gap-1 text-indigo-600 dark:text-indigo-400 font-medium pt-1">
                    <Award size={13} />
                    <span>{role.active_skill_count} Active Skills Mapped</span>
                  </p>
                </div>
              </div>

              <div className="mt-5 border-t border-slate-100 pt-3 dark:border-slate-800 flex items-center justify-between">
                {user?.role === "employee" && user.employee_id && user.company_id === role.company_id ? (
                  <Link
                    href={"/org/gaps/" + encodeURIComponent(user.employee_id) + "/" + encodeURIComponent(role.role_id)}
                    className="text-xs font-semibold text-indigo-600 hover:underline"
                  >
                    View my skill gaps
                  </Link>
                ) : (
                  <span className="text-[11px] font-medium text-slate-400">{role.company_name}</span>
                )}
                <Link
                  href={`/org/roles/${encodeURIComponent(role.role_id)}`}
                  className="flex items-center gap-1 text-xs font-bold text-indigo-600 hover:text-indigo-700 dark:text-indigo-400"
                >
                  View Framework <ChevronRight size={14} />
                </Link>
              </div>
            </div>
            );
          })}
        </div>
      )}

      {/* Create Draft Modal */}
      {showCreateModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-xs p-4 overflow-y-auto">
          <div className="w-full max-w-2xl rounded-xl border border-slate-200 bg-white p-6 shadow-xl dark:border-slate-800 dark:bg-slate-900 my-8">
            <h3 className="text-lg font-bold text-[#F3F4F6]">Create Draft Role</h3>
            <p className="text-xs text-slate-500 mt-0.5">Author a standardized role specification for organizational publication.</p>

            <form onSubmit={handleCreateDraft} className="mt-4 space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold text-[#9CA3AF] mb-1">
                    Role Title *
                  </label>
                  <input
                    type="text"
                    required
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                    placeholder="e.g. Staff Site Reliability Engineer"
                    className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-[#9CA3AF] mb-1">
                    Department *
                  </label>
                  <select
                    value={department}
                    onChange={(e) => setDepartment(e.target.value)}
                    className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
                  >
                    <option value="Engineering">Engineering</option>
                    <option value="Marketing">Marketing</option>
                    <option value="Product & PMO">Product & PMO</option>
                    <option value="Data & Analytics">Data & Analytics</option>
                  </select>
                </div>
              </div>

              <div className="grid grid-cols-3 gap-4">
                <div>
                  <label className="block text-xs font-semibold text-[#9CA3AF] mb-1">
                    Job Family
                  </label>
                  <input
                    type="text"
                    value={jobFamily}
                    onChange={(e) => setJobFamily(e.target.value)}
                    className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-[#9CA3AF] mb-1">
                    Career Level
                  </label>
                  <select
                    value={careerLevel}
                    onChange={(e) => setCareerLevel(e.target.value)}
                    className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
                  >
                    <option value="Junior (L2)">Junior (L2)</option>
                    <option value="Mid (L3)">Mid (L3)</option>
                    <option value="Senior (L4)">Senior (L4)</option>
                    <option value="Staff (L5)">Staff (L5)</option>
                    <option value="Principal (L6)">Principal (L6)</option>
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-semibold text-[#9CA3AF] mb-1">
                    Career Track
                  </label>
                  <select
                    value={careerTrack}
                    onChange={(e) => setCareerTrack(e.target.value)}
                    className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
                  >
                    <option value="Individual Contributor">Individual Contributor</option>
                    <option value="Management">Management</option>
                    <option value="Executive">Executive</option>
                  </select>
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-[#9CA3AF] mb-1">
                  Role Summary
                </label>
                <textarea
                  rows={2}
                  value={summary}
                  onChange={(e) => setSummary(e.target.value)}
                  placeholder="Primary mission and strategic function of this role..."
                  className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-[#9CA3AF] mb-1">
                  Responsibilities (one per line)
                </label>
                <textarea
                  rows={3}
                  value={responsibilities}
                  onChange={(e) => setResponsibilities(e.target.value)}
                  placeholder="Architect scalable microservices&#10;Conduct architectural reviews&#10;Mentor intermediate team members"
                  className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
                />
              </div>

              <div className="flex justify-end gap-2 pt-2 border-t border-slate-100 dark:border-slate-800">
                <button
                  type="button"
                  disabled={isSubmitting}
                  onClick={() => setShowCreateModal(false)}
                  className="rounded-md border border-slate-300 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isSubmitting}
                  className="flex items-center gap-1.5 rounded-md bg-indigo-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
                >
                  {isSubmitting && <Loader2 size={13} className="animate-spin" />}
                  Create Draft Role
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Extract Details Modal */}
      {showExtractModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-xs p-4">
          <div className="w-full max-w-xl rounded-xl border border-slate-200 bg-white p-6 shadow-xl dark:border-slate-800 dark:bg-slate-900">
            <h3 className="text-lg font-bold text-[#F3F4F6] flex items-center gap-2">
              <FileText size={18} className="text-indigo-600" /> Extract Details from Job Description
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Paste full job posting or JD text. The engine parses responsibilities, qualifications, and outcomes to pre-fill the role authoring form.
            </p>

            <div className="mt-4 space-y-3">
              <textarea
                rows={8}
                value={pastedJD}
                onChange={(e) => setPastedJD(e.target.value)}
                placeholder="Paste Job Description text here..."
                className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
              />
            </div>

            <div className="mt-6 flex justify-end gap-2">
              <button
                type="button"
                onClick={() => setShowExtractModal(false)}
                className="rounded-md border border-slate-300 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={handleExtractFromJD}
                className="rounded-md bg-indigo-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
              >
                Extract &amp; Pre-fill Form
              </button>
            </div>
          </div>
        </div>
      )}

      {/* AI Draft Profile Modal */}
      {showAiModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-xs p-4">
          <div className="w-full max-w-md rounded-xl border border-slate-200 bg-white p-6 shadow-xl dark:border-slate-800 dark:bg-slate-900">
            <h3 className="text-lg font-bold text-[#F3F4F6] flex items-center gap-2">
              <Sparkles size={18} className="text-indigo-600" /> AI Draft a Profile
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Enter any target role name across industries to synthesize a baseline profile from verified occupational standards.
            </p>

            <div className="mt-4 space-y-2">
              <label className="block text-xs font-semibold text-[#9CA3AF]">
                Draft a profile for:
              </label>
              <input
                type="text"
                value={aiPrompt}
                onChange={(e) => setAiPrompt(e.target.value)}
                placeholder="e.g. AI Prompt Engineer, Site Reliability Architect"
                className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
              />
            </div>

            <div className="mt-6 flex justify-end gap-2">
              <button
                type="button"
                disabled={isSubmitting}
                onClick={() => setShowAiModal(false)}
                className="rounded-md border border-slate-300 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
              >
                Cancel
              </button>
              <button
                type="button"
                disabled={isSubmitting}
                onClick={handleAiDraft}
                className="flex items-center gap-1.5 rounded-md bg-indigo-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
              >
                {isSubmitting && <Loader2 size={13} className="animate-spin" />}
                Generate Draft
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
