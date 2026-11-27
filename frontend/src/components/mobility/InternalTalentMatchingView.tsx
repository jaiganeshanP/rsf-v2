"use client";

import React, { useCallback, useEffect, useMemo, useState } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  ArrowLeft,
  Award,
  Briefcase,
  Building2,
  CheckCircle2,
  Clock,
  Eye,
  MapPin,
  RefreshCw,
  Search,
  ShieldAlert,
  Sparkles,
  User,
  Users,
  X,
} from "lucide-react";
import {
  api,
  ApiError,
  type EmployeeVacancyMatchOut,
  type MatchedVacancyItem,
  type OrgEmployeeSummaryOut,
  type VacancyExploreOut,
  type VacancySkillBreakdownItem,
} from "@/lib/api";

interface InternalTalentMatchingViewProps {
  employeeId: string;
  returnTo: string | null;
  isAuthorized: boolean;
  onSelectEmployee: (nextEmployeeId: string) => void;
}

function isSafeRelativePath(path: string | null): path is string {
  return Boolean(path && path.startsWith("/") && !path.startsWith("//"));
}

function SkillPillList({
  items,
  emptyLabel,
  tone,
  renderDetail,
}: {
  items: VacancySkillBreakdownItem[];
  emptyLabel: string;
  tone: "slate" | "emerald" | "rose" | "amber";
  renderDetail: (item: VacancySkillBreakdownItem) => string;
}) {
  if (items.length === 0) {
    return <p className="text-[11px] text-slate-500 italic">{emptyLabel}</p>;
  }

  const toneClasses: Record<typeof tone, string> = {
    slate: "bg-slate-100 text-slate-800 border-slate-200",
    emerald: "bg-emerald-50 text-emerald-800 border-emerald-200",
    rose: "bg-rose-50 text-rose-800 border-rose-200",
    amber: "bg-amber-50 text-amber-800 border-amber-200",
  };

  return (
    <div className="flex flex-wrap gap-1.5">
      {items.map((item) => (
        <span
          key={item.skill_id}
          className={`inline-flex items-center gap-1 rounded-md border px-2 py-0.5 text-[11px] font-medium ${toneClasses[tone]}`}
        >
          <span>{item.skill_name}</span>
          <span className="font-mono text-[10px] opacity-80">{renderDetail(item)}</span>
        </span>
      ))}
    </div>
  );
}

export function InternalTalentMatchingView({
  employeeId,
  returnTo,
  isAuthorized,
  onSelectEmployee,
}: InternalTalentMatchingViewProps) {
  const [employees, setEmployees] = useState<OrgEmployeeSummaryOut[]>([]);
  const [matchData, setMatchData] = useState<EmployeeVacancyMatchOut | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [errorState, setErrorState] = useState<{ status?: number; message: string } | null>(null);
  const [vacancySearch, setVacancySearch] = useState<string>("");

  // Explore modal state
  const [exploringPostingId, setExploringPostingId] = useState<number | null>(null);
  const [exploreLoading, setExploreLoading] = useState<boolean>(false);
  const [exploreError, setExploreError] = useState<string | null>(null);
  const [exploreData, setExploreData] = useState<VacancyExploreOut | null>(null);

  useEffect(() => {
    if (!isAuthorized) return;
    let active = true;
    api.org
      .listEmployees()
      .then((list) => {
        if (active) setEmployees(list);
      })
      .catch(() => {
        // Non-blocking: employee dropdown gracefully degrades if directory fetch fails
      });
    return () => {
      active = false;
    };
  }, [isAuthorized]);

  const loadMatchingResults = useCallback(async () => {
    if (!isAuthorized) return;
    const trimmed = employeeId.trim();
    if (!trimmed) {
      setMatchData(null);
      setErrorState(null);
      return;
    }

    setLoading(true);
    setErrorState(null);
    try {
      const data = await api.internalJobs.matchEmployee(trimmed);
      setMatchData(data);
    } catch (err) {
      setMatchData(null);
      if (err instanceof ApiError) {
        setErrorState({ status: err.status, message: err.message });
      } else {
        setErrorState({
          message: err instanceof Error ? err.message : "Failed to load internal vacancy matching results.",
        });
      }
    } finally {
      setLoading(false);
    }
  }, [employeeId, isAuthorized]);

  useEffect(() => {
    void loadMatchingResults();
  }, [loadMatchingResults]);

  const handleExploreVacancy = async (postingId: number) => {
    setExploringPostingId(postingId);
    setExploreLoading(true);
    setExploreError(null);
    setExploreData(null);
    try {
      const data = await api.internalJobs.explore(postingId, employeeId.trim() || undefined);
      setExploreData(data);
    } catch (err) {
      setExploreError(
        err instanceof Error ? err.message : "Unable to load vacancy skill comparison."
      );
    } finally {
      setExploreLoading(false);
    }
  };

  const closeExploreModal = () => {
    setExploringPostingId(null);
    setExploreData(null);
    setExploreError(null);
  };

  const backToProfileHref = useMemo(() => {
    if (isSafeRelativePath(returnTo) && returnTo !== "/org") {
      return returnTo;
    }
    if (matchData?.employee?.id && matchData.employee.current_role_id) {
      return `/org/gaps/${encodeURIComponent(matchData.employee.id)}/${encodeURIComponent(matchData.employee.current_role_id)}`;
    }
    if (employeeId.trim()) {
      return `/org/preview/${encodeURIComponent(employeeId.trim())}`;
    }
    return "/org";
  }, [returnTo, matchData, employeeId]);

  const filteredVacancies = useMemo(() => {
    const list = matchData?.vacancies ?? [];
    const term = vacancySearch.trim().toLowerCase();
    if (!term) return list;
    return list.filter(
      (v) =>
        v.title.toLowerCase().includes(term) ||
        v.department.toLowerCase().includes(term) ||
        v.posting_uid.toLowerCase().includes(term)
    );
  }, [matchData, vacancySearch]);

  if (!isAuthorized) {
    return (
      <div
        role="alert"
        className="rounded-2xl border border-rose-200 bg-rose-50 p-6 text-sm text-rose-900 space-y-3"
      >
        <div className="flex items-center gap-2 font-bold">
          <ShieldAlert className="h-5 w-5 text-rose-700" />
          <span>HR or Management Authorization Required</span>
        </div>
        <p className="text-xs text-rose-800">
          Internal Talent Matching across employee profiles is restricted to authorized HR Administrators, Organization Administrators, Platform Administrators, and People Managers.
        </p>
        <Link
          href="/mobility"
          className="inline-flex items-center gap-1.5 rounded-lg bg-rose-700 px-3.5 py-1.5 text-xs font-semibold text-white hover:bg-rose-800"
        >
          <ArrowLeft className="h-3.5 w-3.5" />
          <span>Return to Career Mobility</span>
        </Link>
      </div>
    );
  }

  return (
    <div className="space-y-6" data-testid="internal-talent-matching-view">
      {/* Top Action & Employee Selector Bar */}
      <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div className="flex flex-wrap items-center gap-3">
          <Link
            href={backToProfileHref}
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-slate-50 px-3.5 py-2 text-xs font-semibold text-slate-800 hover:bg-slate-100 transition"
          >
            <ArrowLeft className="h-3.5 w-3.5" />
            <span>Back to Employee Profile</span>
          </Link>
          <Link
            href="/org"
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs font-medium text-slate-600 hover:bg-slate-50 transition"
          >
            <Users className="h-3.5 w-3.5" />
            <span>Employees &amp; Skills</span>
          </Link>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <label
            htmlFor="matching-employee-select"
            className="text-xs font-semibold text-slate-700 whitespace-nowrap"
          >
            Selected Employee:
          </label>
          <select
            id="matching-employee-select"
            aria-label="Selected Employee"
            value={employeeId}
            onChange={(e) => onSelectEmployee(e.target.value)}
            className="min-w-[260px] rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs font-medium text-slate-900 focus:border-indigo-600 focus:outline-none"
          >
            <option value="">Select an employee...</option>
            {employees.map((emp) => (
              <option key={emp.employee_id} value={emp.employee_id}>
                {emp.full_name} ({emp.employee_id}) — {emp.role_title}
              </option>
            ))}
            {employeeId &&
              !employees.some((emp) => emp.employee_id === employeeId) && (
                <option value={employeeId}>{employeeId}</option>
              )}
          </select>
        </div>
      </div>

      {/* Missing employee_id guidance */}
      {!employeeId.trim() && !loading && !errorState && (
        <div className="rounded-2xl border border-dashed border-slate-300 bg-slate-50 p-10 text-center space-y-3">
          <Users className="mx-auto h-9 w-9 text-indigo-600" />
          <h2 className="text-base font-bold text-slate-900">Select an Employee to Match Internal Vacancies</h2>
          <p className="text-xs text-slate-600 max-w-md mx-auto">
            Choose an employee from the selector above or click &ldquo;Match Internal Vacancies&rdquo; from Employees &amp; Skills to evaluate their validated competencies against published internal job postings.
          </p>
        </div>
      )}

      {/* Loading State */}
      {loading && (
        <div className="rounded-2xl border border-slate-200 bg-white p-12 text-center">
          <RefreshCw className="mx-auto h-7 w-7 animate-spin text-indigo-600 mb-3" />
          <p className="text-sm font-medium text-slate-700">
            Evaluating {employeeId} against published internal vacancies...
          </p>
        </div>
      )}

      {/* Error State (403 / 404 / Network) */}
      {!loading && errorState && (
        <div
          role="alert"
          className="rounded-2xl border border-rose-200 bg-rose-50 p-6 space-y-3 text-rose-900"
        >
          <div className="flex items-center gap-2 font-bold text-sm">
            <AlertTriangle className="h-5 w-5 text-rose-700 shrink-0" />
            <span>
              {errorState.status === 403
                ? "Access Rejected — Tenant Isolation / Authorization Policy"
                : errorState.status === 404
                  ? "Employee Profile Not Found"
                  : "Unable to Retrieve Internal Vacancy Matches"}
            </span>
          </div>
          <p className="text-xs text-rose-800">{errorState.message}</p>
          <div className="flex flex-wrap items-center gap-2 pt-1">
            <button
              type="button"
              onClick={() => void loadMatchingResults()}
              className="rounded-lg bg-rose-700 px-3.5 py-1.5 text-xs font-semibold text-white hover:bg-rose-800 cursor-pointer"
            >
              Retry
            </button>
            <Link
              href="/org"
              className="rounded-lg border border-rose-300 bg-white px-3.5 py-1.5 text-xs font-semibold text-rose-800 hover:bg-rose-100"
            >
              Return to Employees &amp; Skills
            </Link>
          </div>
        </div>
      )}

      {/* Selected Employee Profile & Vacancy Match Results */}
      {!loading && !errorState && matchData && (
        <>
          {/* Selected Employee Summary Card */}
          <section
            data-testid="selected-employee-summary"
            className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-5"
          >
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
              <div className="space-y-1.5">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="inline-flex items-center gap-1 rounded-full bg-indigo-50 border border-indigo-200 px-2.5 py-0.5 text-[11px] font-semibold text-indigo-700">
                    <User className="h-3 w-3" />
                    Selected Employee Match Context
                  </span>
                  <span className="rounded bg-slate-100 px-2 py-0.5 font-mono text-xs font-semibold text-slate-700">
                    {matchData.employee.id}
                  </span>
                  <span className="rounded-full bg-emerald-50 border border-emerald-200 px-2.5 py-0.5 text-[11px] font-semibold text-emerald-800">
                    {matchData.employee.availability_status}
                  </span>
                </div>
                <h2 className="text-xl font-bold text-slate-900">
                  {matchData.employee.full_name}
                </h2>
                <p className="text-sm text-slate-600 flex flex-wrap items-center gap-x-3 gap-y-1">
                  <span className="inline-flex items-center gap-1">
                    <Briefcase className="h-3.5 w-3.5 text-slate-400" />
                    <strong>Current Role:</strong> {matchData.employee.current_role_title}
                  </span>
                  <span className="inline-flex items-center gap-1">
                    <Building2 className="h-3.5 w-3.5 text-slate-400" />
                    <strong>Department:</strong> {matchData.employee.department_name}
                  </span>
                </p>
              </div>

              <div className="grid grid-cols-3 divide-x divide-slate-200 rounded-xl border border-slate-200 bg-slate-50 p-3 shrink-0">
                <div className="px-4 text-center">
                  <div className="text-lg font-bold text-slate-900">
                    {matchData.employee.validated_skills_count}
                  </div>
                  <div className="text-[11px] text-slate-600">Validated Skills</div>
                </div>
                <div className="px-4 text-center">
                  <div className="text-lg font-bold text-indigo-700">
                    {matchData.total_active_vacancies}
                  </div>
                  <div className="text-[11px] text-slate-600">Published Vacancies</div>
                </div>
                <div className="px-4 text-center">
                  <div className="text-lg font-bold text-emerald-700">
                    {matchData.suitable_vacancies_count}
                  </div>
                  <div className="text-[11px] text-slate-600">Strong Matches (&ge;70%)</div>
                </div>
              </div>
            </div>

            {/* Validated Skills Strip */}
            <div className="border-t border-slate-100 pt-4 space-y-2">
              <div className="flex items-center justify-between">
                <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 flex items-center gap-1.5">
                  <Award className="h-4 w-4 text-emerald-700" />
                  <span>Validated Employee Skills ({matchData.employee.validated_skills_count})</span>
                </h3>
                <span className="text-[11px] text-slate-500">
                  Evaluated directly against published vacancy frameworks (no career aspiration required)
                </span>
              </div>
              {matchData.employee.validated_skills.length === 0 ? (
                <p className="text-xs text-slate-500 italic">
                  No validated skills recorded yet for {matchData.employee.full_name}. Unassessed competencies are reported transparently per vacancy.
                </p>
              ) : (
                <div className="flex flex-wrap gap-2">
                  {matchData.employee.validated_skills.map((sk) => (
                    <div
                      key={sk.skill_id}
                      className="inline-flex items-center gap-1.5 rounded-lg border border-emerald-200 bg-emerald-50 px-2.5 py-1 text-xs text-emerald-900"
                    >
                      <CheckCircle2 className="h-3.5 w-3.5 text-emerald-700 shrink-0" />
                      <span className="font-semibold">{sk.skill_name}</span>
                      <span className="rounded bg-white/80 px-1.5 py-0.2 font-mono text-[11px] font-bold text-emerald-800">
                        L{sk.assessed_level} · {sk.proficiency_name}
                      </span>
                      <span className="text-[10px] text-emerald-700">({sk.provenance})</span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </section>

          {/* Vacancies Header & Search Filter */}
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div>
              <h3 className="text-lg font-bold text-slate-900 flex items-center gap-2">
                <Sparkles className="h-5 w-5 text-indigo-700" />
                <span>
                  Published Internal Vacancies ({filteredVacancies.length}
                  {vacancySearch ? ` of ${matchData.vacancies.length}` : ""})
                </span>
              </h3>
              <p className="text-xs text-slate-600">
                Ranked internal opportunities in the authorized organization with skill coverage and gap visibility.
              </p>
            </div>

            {matchData.vacancies.length > 0 && (
              <div className="relative">
                <Search className="absolute left-3 top-2.5 h-3.5 w-3.5 text-slate-400" />
                <input
                  type="search"
                  value={vacancySearch}
                  onChange={(e) => setVacancySearch(e.target.value)}
                  placeholder="Filter vacancies by title or department..."
                  className="w-64 rounded-lg border border-slate-300 bg-white pl-8 pr-3 py-1.5 text-xs text-slate-900 focus:border-indigo-600 focus:outline-none"
                />
              </div>
            )}
          </div>

          {/* Empty Vacancies State */}
          {matchData.vacancies.length === 0 ? (
            <div className="rounded-2xl border border-dashed border-slate-300 bg-slate-50 p-10 text-center space-y-3">
              <Briefcase className="mx-auto h-9 w-9 text-slate-400" />
              <h4 className="text-sm font-bold text-slate-900">
                No Published Internal Vacancies Available
              </h4>
              <p className="text-xs text-slate-600 max-w-md mx-auto">
                There are currently no published internal job postings in this organization to match against {matchData.employee.full_name}.
              </p>
              <Link
                href="/planning"
                className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700"
              >
                Open Workforce Planning
              </Link>
            </div>
          ) : filteredVacancies.length === 0 ? (
            <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-8 text-center text-xs text-slate-600">
              No published vacancies match &ldquo;{vacancySearch}&rdquo;.
            </div>
          ) : (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-5" data-testid="matched-vacancies-grid">
              {filteredVacancies.map((vacancy: MatchedVacancyItem) => {
                const belowReqSkills = vacancy.proficiency_gaps.filter(
                  (g) => g.employee_level !== null && g.employee_level > 0
                );
                return (
                  <article
                    key={vacancy.posting_id}
                    data-testid={`vacancy-match-card-${vacancy.posting_id}`}
                    className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs flex flex-col justify-between space-y-4 hover:border-indigo-300 transition"
                  >
                    <div className="space-y-4">
                      {/* Card Header */}
                      <div className="flex items-start justify-between gap-3">
                        <div className="space-y-1">
                          <div className="flex flex-wrap items-center gap-2">
                            <span className="rounded bg-slate-100 px-2 py-0.5 font-mono text-[11px] font-semibold text-slate-700">
                              {vacancy.posting_uid}
                            </span>
                            <span
                              className={`rounded-full border px-2.5 py-0.5 text-[11px] font-semibold ${vacancy.is_competency_suitable
                                  ? "bg-emerald-50 text-emerald-800 border-emerald-200"
                                  : "bg-amber-50 text-amber-800 border-amber-200"
                                }`}
                            >
                              {vacancy.match_status_label}
                            </span>
                          </div>
                          <h4 className="text-lg font-bold text-slate-900">{vacancy.title}</h4>
                          <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-slate-600">
                            <span className="inline-flex items-center gap-1 font-medium text-slate-800">
                              <Building2 className="h-3.5 w-3.5 text-slate-400" />
                              {vacancy.department}
                            </span>
                            <span className="inline-flex items-center gap-1">
                              <MapPin className="h-3.5 w-3.5 text-slate-400" />
                              {vacancy.location}
                            </span>
                            <span>
                              {vacancy.employment_type} &bull; {vacancy.headcount} opening{vacancy.headcount === 1 ? "" : "s"}
                            </span>
                          </div>
                        </div>

                        <div className="text-right shrink-0">
                          <div className="text-2xl font-extrabold text-indigo-700">
                            {vacancy.matching_percentage}%
                          </div>
                          <div className="text-[11px] font-medium text-slate-500">Match</div>
                        </div>
                      </div>

                      {/* Progress Bar */}
                      <div className="w-full h-2 rounded-full bg-slate-100 overflow-hidden">
                        <div
                          className={`h-full rounded-full transition-all duration-500 ${vacancy.matching_percentage >= 70
                              ? "bg-emerald-500"
                              : vacancy.matching_percentage >= 40
                                ? "bg-indigo-500"
                                : "bg-amber-500"
                            }`}
                          style={{ width: `${Math.min(100, vacancy.matching_percentage)}%` }}
                        />
                      </div>

                      {/* 4 Skill Breakdown Sections */}
                      <div className="space-y-3 rounded-xl border border-slate-200 bg-slate-50/70 p-3.5">
                        <div>
                          <div className="text-[11px] font-bold uppercase tracking-wider text-slate-700 mb-1">
                            Required Skills ({vacancy.required_skills_count})
                          </div>
                          <SkillPillList
                            items={vacancy.required_skills}
                            emptyLabel="No active published role skills mapped."
                            tone="slate"
                            renderDetail={(item) => `Req L${item.required_level}`}
                          />
                        </div>

                        <div>
                          <div className="text-[11px] font-bold uppercase tracking-wider text-emerald-800 mb-1">
                            Matched Skills ({vacancy.matched_skills_count})
                          </div>
                          <SkillPillList
                            items={vacancy.matched_skills}
                            emptyLabel="None met yet"
                            tone="emerald"
                            renderDetail={(item) =>
                              `L${item.employee_level ?? 0} / Req L${item.required_level}`
                            }
                          />
                        </div>

                        <div>
                          <div className="text-[11px] font-bold uppercase tracking-wider text-rose-800 mb-1">
                            Missing Skills ({vacancy.missing_skills_count}
                            {belowReqSkills.length > 0 ? ` · ${belowReqSkills.length} below level` : ""})
                          </div>
                          <SkillPillList
                            items={
                              belowReqSkills.length > 0
                                ? [...belowReqSkills, ...vacancy.missing_skills]
                                : vacancy.missing_skills
                            }
                            emptyLabel="No missing skills"
                            tone="rose"
                            renderDetail={(item) =>
                              item.employee_level && item.employee_level > 0
                                ? `Have L${item.employee_level} / Req L${item.required_level}`
                                : `Need L${item.required_level}`
                            }
                          />
                        </div>

                        <div>
                          <div className="text-[11px] font-bold uppercase tracking-wider text-amber-800 mb-1">
                            Unassessed Skills ({vacancy.unassessed_skills_count})
                          </div>
                          <SkillPillList
                            items={vacancy.unassessed_skills}
                            emptyLabel="All required skills assessed"
                            tone="amber"
                            renderDetail={(item) => `Req L${item.required_level}`}
                          />
                        </div>
                      </div>
                    </div>

                    <div className="pt-2 border-t border-slate-100 flex items-center justify-between gap-2">
                      <span className="text-[11px] text-slate-500">
                        {vacancy.experience_required || "Competency-aligned role"}
                      </span>
                      <button
                        type="button"
                        onClick={() => void handleExploreVacancy(vacancy.posting_id)}
                        className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-3.5 py-2 text-xs font-semibold text-white shadow-xs hover:bg-indigo-700 transition cursor-pointer"
                      >
                        <Eye className="h-3.5 w-3.5" />
                        <span>Explore</span>
                      </button>
                    </div>
                  </article>
                );
              })}
            </div>
          )}
        </>
      )}

      {/* Explore Modal: Employee Actual Proficiency vs Vacancy Required Proficiency */}
      {exploringPostingId !== null && (
        <div
          role="dialog"
          aria-modal="true"
          aria-label="Vacancy Skill Proficiency Comparison"
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-xs p-4"
        >
          <div className="bg-white border border-slate-200 rounded-2xl max-w-4xl w-full max-h-[90vh] flex flex-col shadow-2xl overflow-hidden">
            <div className="flex items-start justify-between gap-4 border-b border-slate-200 px-6 py-4 bg-slate-50">
              <div>
                <span className="text-[11px] font-bold uppercase tracking-wider text-indigo-700">
                  Employee vs Vacancy Proficiency Comparison
                </span>
                <h3 className="text-lg font-bold text-slate-900 mt-0.5">
                  {exploreData?.posting.title || "Loading vacancy details..."}
                </h3>
                {exploreData && (
                  <p className="text-xs text-slate-600 mt-0.5">
                    {exploreData.posting.department} &bull; {exploreData.posting.location} &bull;{" "}
                    {exploreData.posting.employment_type}
                    {exploreData.employee
                      ? ` — Candidate: ${exploreData.employee.full_name} (${exploreData.employee.current_role_title})`
                      : ""}
                  </p>
                )}
              </div>
              <button
                type="button"
                aria-label="Close comparison"
                onClick={closeExploreModal}
                className="rounded-lg p-1.5 text-slate-500 hover:bg-slate-200 hover:text-slate-900 cursor-pointer"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            <div className="p-6 overflow-y-auto space-y-5">
              {exploreLoading && (
                <div className="py-12 text-center text-slate-600">
                  <RefreshCw className="mx-auto h-6 w-6 animate-spin text-indigo-600 mb-2" />
                  <p className="text-xs">Loading proficiency comparison...</p>
                </div>
              )}

              {!exploreLoading && exploreError && (
                <div
                  role="alert"
                  className="rounded-xl border border-rose-200 bg-rose-50 p-4 text-xs text-rose-900"
                >
                  {exploreError}
                </div>
              )}

              {!exploreLoading && !exploreError && exploreData && (
                <>
                  {exploreData.posting.description && (
                    <p className="text-xs text-slate-600 bg-slate-50 border border-slate-200 rounded-xl p-3.5">
                      {exploreData.posting.description}
                    </p>
                  )}

                  {exploreData.employee_match ? (
                    <>
                      <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
                        <div className="rounded-xl border border-indigo-200 bg-indigo-50 p-3 text-center">
                          <div className="text-[11px] font-medium text-indigo-700">Match Score</div>
                          <div className="text-xl font-extrabold text-indigo-900">
                            {exploreData.employee_match.matching_percentage}%
                          </div>
                        </div>
                        <div className="rounded-xl border border-slate-200 bg-slate-50 p-3 text-center">
                          <div className="text-[11px] font-medium text-slate-600">Required</div>
                          <div className="text-xl font-bold text-slate-900">
                            {exploreData.employee_match.required_skills_count}
                          </div>
                        </div>
                        <div className="rounded-xl border border-emerald-200 bg-emerald-50 p-3 text-center">
                          <div className="text-[11px] font-medium text-emerald-700">Matched</div>
                          <div className="text-xl font-bold text-emerald-800">
                            {exploreData.employee_match.matched_skills_count}
                          </div>
                        </div>
                        <div className="rounded-xl border border-rose-200 bg-rose-50 p-3 text-center">
                          <div className="text-[11px] font-medium text-rose-700">Missing</div>
                          <div className="text-xl font-bold text-rose-800">
                            {exploreData.employee_match.missing_skills_count}
                          </div>
                        </div>
                        <div className="rounded-xl border border-amber-200 bg-amber-50 p-3 text-center">
                          <div className="text-[11px] font-medium text-amber-700">Unassessed</div>
                          <div className="text-xl font-bold text-amber-800">
                            {exploreData.employee_match.unassessed_skills_count}
                          </div>
                        </div>
                      </div>

                      {exploreData.employee_match.skill_comparison.length === 0 ? (
                        <div className="rounded-xl border border-dashed border-slate-300 bg-slate-50 p-6 text-center text-xs text-slate-600">
                          No active published role competencies are linked to this vacancy yet.
                        </div>
                      ) : (
                        <div className="rounded-xl border border-slate-200 overflow-x-auto">
                          <table className="w-full text-left text-xs">
                            <thead className="bg-slate-50 border-b border-slate-200 text-slate-600 uppercase font-semibold">
                              <tr>
                                <th className="py-3 px-4">Skill &amp; Requirement</th>
                                <th className="py-3 px-4">Vacancy Required Proficiency</th>
                                <th className="py-3 px-4">Employee Actual Proficiency</th>
                                <th className="py-3 px-4 text-center">Gap</th>
                                <th className="py-3 px-4">Status</th>
                              </tr>
                            </thead>
                            <tbody className="divide-y divide-slate-200">
                              {exploreData.employee_match.skill_comparison.map((sk) => (
                                <tr key={sk.skill_id} className="hover:bg-slate-50/70">
                                  <td className="py-3 px-4">
                                    <div className="font-semibold text-slate-900">{sk.skill_name}</div>
                                    <div className="text-[11px] text-slate-500">
                                      {sk.category ? `${sk.category} · ` : ""}
                                      {sk.requirement_type}
                                    </div>
                                  </td>
                                  <td className="py-3 px-4 font-semibold text-indigo-800">
                                    L{sk.required_level}
                                    {sk.required_proficiency_name
                                      ? ` (${sk.required_proficiency_name})`
                                      : ""}
                                  </td>
                                  <td className="py-3 px-4">
                                    {sk.employee_level !== null ? (
                                      <div>
                                        <span className="font-semibold text-slate-900">
                                          L{sk.employee_level}
                                          {sk.employee_proficiency_name
                                            ? ` (${sk.employee_proficiency_name})`
                                            : ""}
                                        </span>
                                        {sk.provenance && (
                                          <span className="ml-1.5 text-[11px] text-slate-500">
                                            · {sk.provenance}
                                          </span>
                                        )}
                                      </div>
                                    ) : (
                                      <span className="inline-flex items-center gap-1 text-amber-800 font-medium">
                                        <Clock className="h-3.5 w-3.5" />
                                        {sk.status === "Self-declared"
                                          ? "Self-declared (Unverified)"
                                          : "Not Assessed"}
                                      </span>
                                    )}
                                  </td>
                                  <td className="py-3 px-4 text-center font-mono">
                                    {sk.status === "Met" ? (
                                      <span className="rounded bg-emerald-50 px-2 py-0.5 font-bold text-emerald-800">
                                        0
                                      </span>
                                    ) : (
                                      <span className="rounded bg-rose-50 px-2 py-0.5 font-bold text-rose-800">
                                        -{sk.gap}
                                      </span>
                                    )}
                                  </td>
                                  <td className="py-3 px-4">
                                    {sk.status === "Met" ? (
                                      <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 border border-emerald-200 px-2.5 py-0.5 text-[11px] font-bold text-emerald-800">
                                        <CheckCircle2 className="h-3 w-3" /> Met
                                      </span>
                                    ) : sk.status === "Gap" ? (
                                      <span className="inline-flex items-center gap-1 rounded-full bg-rose-50 border border-rose-200 px-2.5 py-0.5 text-[11px] font-bold text-rose-800">
                                        Below Requirement
                                      </span>
                                    ) : (
                                      <span className="inline-flex items-center gap-1 rounded-full bg-amber-50 border border-amber-200 px-2.5 py-0.5 text-[11px] font-bold text-amber-800">
                                        {sk.status}
                                      </span>
                                    )}
                                  </td>
                                </tr>
                              ))}
                            </tbody>
                          </table>
                        </div>
                      )}
                    </>
                  ) : (
                    <div className="rounded-xl border border-dashed border-slate-300 bg-slate-50 p-6 text-center text-xs text-slate-600">
                      This vacancy does not have a mapped organizational role framework for automated proficiency comparison.
                    </div>
                  )}
                </>
              )}
            </div>

            <div className="border-t border-slate-200 px-6 py-3 bg-slate-50 flex justify-end">
              <button
                type="button"
                onClick={closeExploreModal}
                className="rounded-lg bg-slate-900 px-4 py-2 text-xs font-semibold text-white hover:bg-slate-800 cursor-pointer"
              >
                Close Comparison
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

