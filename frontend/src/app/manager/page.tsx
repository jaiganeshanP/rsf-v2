"use client";

import { useState } from "react";
import Link from "next/link";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
  Users,
  AlertTriangle,
  ArrowRight,
  ShieldCheck,
  Building,
  FileCheck2,
  CheckCircle2,
  Clock,
  X,
  Award,
  ListTodo,
  ExternalLink,
  Flame,
  Send,
  Search,
} from "lucide-react";
import { api, type OrgEmployeeSummaryOut, type AssessmentAttemptOut } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { ClaimReviewQueue } from "@/components/ClaimReviewQueue";
import { ClassyAvatar } from "@/components/ui/ClassyAvatar";
import { PersonalizedGreeting } from "@/components/PersonalizedGreeting";

export default function ManagerDashboardPage() {
  const queryClient = useQueryClient();
  const { user } = useAuth();
  const [selectedTab, setActiveTab] = useState<"team" | "proficiency" | "tasks" | "assessments">("team");
  const isSkillChampion = user?.role === "expert";
  const activeTab = isSkillChampion ? "assessments" : selectedTab;
  const [teamSearch, setTeamSearch] = useState("");
  const [teamPage, setTeamPage] = useState(1);
  const teamPerPage = 6;

  // Assessment evaluation states
  const [evaluatingAttemptUid, setEvaluatingAttemptUid] = useState<string | null>(null);
  const [rubricScores, setRubricScores] = useState<Record<string, number>>({});
  const [evalFeedback, setEvalFeedback] = useState<string>("");
  const [markVerifiedProficiency, setMarkVerifiedProficiency] = useState<boolean>(true);

  // Proficiency request approval states
  const [selectedProficiencyRequest, setSelectedProficiencyRequest] = useState<any | null>(null);
  const [approvalFeedback, setApprovalFeedback] = useState("");
  const [actionError, setActionError] = useState<string | null>(null);
  const [actionStatus, setActionStatus] = useState<string | null>(null);

  const isAuthorizedManager =
    user &&
    (user.role === "manager" ||
      user.role === "admin" ||
      user.role === "super_admin" ||
      user.role === "org_admin" ||
      user.role === "hr_admin" ||
      user.role === "platform_admin");

  // 1. Direct report employees
  const employeesQuery = useQuery({
    queryKey: ["manager-team-employees"],
    queryFn: () => api.org.listEmployees(),
    enabled: Boolean(isAuthorizedManager),
  });

  // 2. Pending subjective assessments
  const pendingEvaluationsQuery = useQuery({
    queryKey: ["manager-pending-evaluations", user?.id],
    queryFn: () => api.assessments.pendingEvaluations(),
    enabled: Boolean(isAuthorizedManager || isSkillChampion),
  });

  // 3. Team learning tasks (progress & overdue)
  const teamTasksQuery = useQuery({
    queryKey: ["manager-team-tasks"],
    queryFn: () => api.managers.getTeamTasks(),
    enabled: Boolean(isAuthorizedManager),
  });

  // 4. Pending project proficiency change requests
  const proficiencyQueueQuery = useQuery({
    queryKey: ["manager-proficiency-queue"],
    queryFn: () => api.managers.getProficiencyQueue("pending"),
    enabled: Boolean(isAuthorizedManager),
  });

  const attemptDetailQuery = useQuery({
    queryKey: ["attempt-detail", evaluatingAttemptUid],
    queryFn: () => api.assessments.getAttempt(evaluatingAttemptUid!),
    enabled: Boolean(evaluatingAttemptUid),
  });

  const employees: OrgEmployeeSummaryOut[] = employeesQuery.data || [];
  const pendingAttempts: AssessmentAttemptOut[] = pendingEvaluationsQuery.data || [];
  const teamTasks: any[] = teamTasksQuery.data?.tasks || [];
  const overdueTasksCount: number = teamTasksQuery.data?.total_overdue || teamTasks.filter((t: any) => t.is_overdue).length;
  const proficiencyRequests: any[] = proficiencyQueueQuery.data?.requests || [];

  const filteredTeam = employees.filter((m) => {
    if (!teamSearch.trim()) return true;
    const s = teamSearch.toLowerCase();
    return (
      m.full_name.toLowerCase().includes(s) ||
      m.employee_id.toLowerCase().includes(s) ||
      (m.role_title && m.role_title.toLowerCase().includes(s))
    );
  });
  const totalTeamPages = Math.max(1, Math.ceil(filteredTeam.length / teamPerPage));
  const paginatedTeam = filteredTeam.slice((teamPage - 1) * teamPerPage, teamPage * teamPerPage);

  // Mutations
  const approveProficiencyMutation = useMutation({
    mutationFn: ({ requestUid, feedback }: { requestUid: string; feedback: string }) =>
      api.managers.approveProficiency(requestUid, feedback),
    onMutate: () => { setActionError(null); setActionStatus(null); },
    onSuccess: () => {
      setSelectedProficiencyRequest(null);
      setApprovalFeedback("");
      setActionError(null);
      setActionStatus("Proficiency review approved.");
      queryClient.invalidateQueries({ queryKey: ["manager-proficiency-queue"] });
      queryClient.invalidateQueries({ queryKey: ["manager-team-employees"] });
    },
    onError: (err: Error) => {
      setActionError(err.message || "Approval failed");
    },
  });

  const rejectProficiencyMutation = useMutation({
    mutationFn: ({ requestUid, feedback }: { requestUid: string; feedback: string }) =>
      api.managers.rejectProficiency(requestUid, feedback),
    onMutate: () => { setActionError(null); setActionStatus(null); },
    onSuccess: () => {
      setSelectedProficiencyRequest(null);
      setApprovalFeedback("");
      setActionError(null);
      setActionStatus("Proficiency review rejected.");
      queryClient.invalidateQueries({ queryKey: ["manager-proficiency-queue"] });
    },
    onError: (err: Error) => {
      setActionError(err.message || "Rejection failed");
    },
  });

  const evaluateMutation = useMutation({
    onMutate: () => { setActionError(null); setActionStatus(null); },
    mutationFn: async () => {
      if (!evaluatingAttemptUid) return;
      return api.assessments.evaluateAttempt(evaluatingAttemptUid, {
        question_scores: rubricScores,
        feedback: evalFeedback,
        mark_verified: markVerifiedProficiency,
      });
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["manager-pending-evaluations"] });
      queryClient.invalidateQueries({ queryKey: ["manager-team-employees"] });
      setEvaluatingAttemptUid(null);
      setRubricScores({});
      setEvalFeedback("");
      setActionStatus("Assessment evaluation saved.");
    },
    onError: (error: Error) => setActionError(error.message),
  });
  const taskReview = useMutation({
    mutationFn: ({ id, review, feedback }: { id: number; review: "approved" | "needs_revision"; feedback: string }) =>
      api.managers.updateTask(id, { review_status: review, manager_feedback: feedback || undefined }),
    onMutate: () => { setActionError(null); setActionStatus(null); },
    onSuccess: (_, { review }) => {
      setActionStatus(review === "approved" ? "Learning task approved." : "Revision requested.");
      queryClient.invalidateQueries({ queryKey: ["manager-team-tasks"] });
    },
    onError: (error: Error) => setActionError(error.message),
  });
  const proficiencyPending = approveProficiencyMutation.isPending || rejectProficiencyMutation.isPending;

  if (!user) {
    return (
      <div className="rounded-xl border border-slate-200 bg-white p-8 text-center text-sm shadow-xs dark:border-slate-800 dark:bg-slate-900">
        <p className="text-[#9CA3AF]">Sign in to view the Manager Dashboard.</p>
        <Link
          href="/login"
          className="mt-3 inline-block rounded-lg bg-indigo-600 px-4 py-2 font-semibold text-white hover:bg-indigo-700"
        >
          Sign In
        </Link>
      </div>
    );
  }

  if (!isAuthorizedManager && !isSkillChampion) {
    return (
      <div className="rounded-xl border border-amber-200 bg-amber-50/70 p-8 text-center text-xs dark:border-amber-900/50 dark:bg-amber-950/30">
        <ShieldCheck className="mx-auto h-8 w-8 text-amber-600 dark:text-amber-400" />
        <h2 className="mt-2 text-base font-bold text-amber-950 dark:text-amber-200">Manager Access Restricted</h2>
        <p className="mt-1 text-[#9CA3AF] max-w-md mx-auto">
          The Manager Dashboard is restricted to team leads and workforce administrators. You are currently signed in as{" "}
          <strong className="font-semibold text-[#F3F4F6]">{user.email}</strong> ({user.role}).
        </p>
        <div className="mt-4">
          <Link
            href="/me"
            className="rounded-lg bg-indigo-600 px-4 py-2 font-semibold text-white hover:bg-indigo-700"
          >
            Go to My Dashboard
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Personalized Greeting */}
      <PersonalizedGreeting
        activePersona={user?.role === "dept_head" ? "dept_head" : "manager"}
        showJourneyToggle={false}
      />

      <ClaimReviewQueue />

      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-[#F3F4F6] flex items-center gap-2">
            <span>{isSkillChampion ? "Skill Champion Review" : "Team Management Workspace"}</span>
            <Users className="h-6 w-6 text-indigo-600 dark:text-indigo-400" />
          </h1>
          <p className="mt-0.5 text-xs text-slate-500 dark:text-slate-400">
            Direct-report skill oversight, task execution tracking, and demonstrated project proficiency validations.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <Link
            href="/assessments"
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
          >
            <FileCheck2 className="h-3.5 w-3.5 text-slate-500" />
            <span>Assessments</span>
          </Link>
          <Link
            href="/planning"
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
          >
            <span>Workforce Planning</span>
          </Link>
          <Link
            href="/mobility"
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
          >
            <span>Career Mobility</span>
          </Link>
        </div>
      </div>

      {/* Team Aggregation Metrics */}
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs dark:border-slate-800 dark:bg-slate-900">
          <span className="text-[11px] font-medium text-slate-500 dark:text-slate-400">Direct Reports</span>
          <p className="mt-1 text-3xl font-extrabold text-[#F3F4F6]">{employees.length}</p>
          <p className="mt-1 text-[10px] text-slate-500">Authorized team members</p>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs dark:border-slate-800 dark:bg-slate-900">
          <span className="text-[11px] font-medium text-slate-500 dark:text-slate-400">Assigned Learning Tasks</span>
          <p className="mt-1 text-3xl font-extrabold text-indigo-600 dark:text-indigo-400">{teamTasks.length}</p>
          <p className="mt-1 text-[10px] text-slate-500">Development activities</p>
        </div>

        <div className={`rounded-xl border p-4 shadow-2xs ${
          overdueTasksCount > 0
            ? "border-rose-300 bg-rose-50/40 dark:border-rose-900/50 dark:bg-rose-950/20"
            : "border-slate-200 bg-white dark:border-slate-800 dark:bg-slate-900"
        }`}>
          <span className={`text-[11px] font-medium ${overdueTasksCount > 0 ? "text-rose-700 dark:text-rose-400" : "text-slate-500"}`}>
            Overdue Tasks
          </span>
          <p className={`mt-1 text-3xl font-extrabold ${overdueTasksCount > 0 ? "text-rose-700 dark:text-rose-400" : "text-[#F3F4F6]"}`}>
            {overdueTasksCount}
          </p>
          <p className="mt-1 text-[10px] text-slate-500">Requires follow-up</p>
        </div>

        <div className={`rounded-xl border p-4 shadow-2xs ${
          proficiencyRequests.length > 0
            ? "border-amber-300 bg-amber-50/40 dark:border-amber-900/50 dark:bg-amber-950/20"
            : "border-slate-200 bg-white dark:border-slate-800 dark:bg-slate-900"
        }`}>
          <span className={`text-[11px] font-medium ${proficiencyRequests.length > 0 ? "text-amber-700 dark:text-amber-400" : "text-slate-500"}`}>
            Pending Proficiency Requests
          </span>
          <p className={`mt-1 text-3xl font-extrabold ${proficiencyRequests.length > 0 ? "text-amber-700 dark:text-amber-400" : "text-[#F3F4F6]"}`}>
            {proficiencyRequests.length}
          </p>
          <p className="mt-1 text-[10px] text-slate-500">Project evidence reviews</p>
        </div>
      </div>

      {isAuthorizedManager && <>
      {/* Tabs */}
      <div className="flex items-center gap-2 border-b border-slate-200 pb-2 dark:border-zinc-800 overflow-x-auto no-scrollbar tab-bar-responsive">
        <button
          onClick={() => setActiveTab("team")}
          className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition shrink-0 whitespace-nowrap ${
            activeTab === "team"
              ? "bg-indigo-600 text-white shadow-sm"
              : "text-slate-600 hover:bg-slate-100 dark:text-zinc-400 dark:hover:bg-zinc-800"
          }`}
        >
          Direct Reports ({employees.length})
        </button>
        <button
          onClick={() => setActiveTab("proficiency")}
          className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold transition shrink-0 whitespace-nowrap ${
            activeTab === "proficiency"
              ? "bg-indigo-600 text-white shadow-sm"
              : proficiencyRequests.length > 0
              ? "text-amber-700 hover:bg-amber-50 dark:text-amber-400"
              : "text-slate-600 hover:bg-slate-100 dark:text-zinc-400 dark:hover:bg-zinc-800"
          }`}
        >
          <span>Proficiency Approvals</span>
          {proficiencyRequests.length > 0 && (
            <span className="rounded-full bg-amber-200 px-1.5 py-0.2 text-[10px] font-bold text-amber-900">
              {proficiencyRequests.length}
            </span>
          )}
        </button>
        <button
          onClick={() => setActiveTab("tasks")}
          className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold transition shrink-0 whitespace-nowrap ${
            activeTab === "tasks"
              ? "bg-indigo-600 text-white shadow-sm"
              : overdueTasksCount > 0
              ? "text-rose-700 hover:bg-rose-50 dark:text-rose-400"
              : "text-slate-600 hover:bg-slate-100 dark:text-zinc-400 dark:hover:bg-zinc-800"
          }`}
        >
          <span>Team Learning Tasks</span>
          {overdueTasksCount > 0 && (
            <span className="rounded-full bg-rose-200 px-1.5 py-0.2 text-[10px] font-bold text-rose-900">
              {overdueTasksCount} overdue
            </span>
          )}
        </button>
        <button
          onClick={() => setActiveTab("assessments")}
          className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold transition shrink-0 whitespace-nowrap ${
            activeTab === "assessments"
              ? "bg-indigo-600 text-white shadow-sm"
              : "text-slate-600 hover:bg-slate-100 dark:text-zinc-400 dark:hover:bg-zinc-800"
          }`}
        >
          <span>Assessment Rubrics</span>
          {pendingAttempts.length > 0 && (
            <span className="rounded-full bg-slate-200 px-1.5 py-0.2 text-[10px] font-bold text-slate-800">
              {pendingAttempts.length}
            </span>
          )}
        </button>
      </div>

      </>}
      {actionError && !selectedProficiencyRequest && !evaluatingAttemptUid && (
        <div role="alert" className="rounded-lg bg-rose-50 p-3 text-xs text-rose-700 dark:bg-rose-950/40 dark:text-rose-300">
          {actionError}
        </div>
      )}
      {actionStatus && <p role="status" className="text-sm text-emerald-700 dark:text-emerald-300">{actionStatus}</p>}

      {/* TAB 1: DIRECT REPORTS OVERVIEW */}
      {activeTab === "team" && (
        <section className="space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div>
              <h2 className="text-sm font-bold text-[#F3F4F6]">Direct-Report Skill Matrix</h2>
              <span className="text-xs text-slate-500">Scoped to your team reporting line</span>
            </div>

            {employees.length > 0 && (
              <div className="relative">
                <Search className="absolute left-2.5 top-2.5 h-3.5 w-3.5 text-slate-400" />
                <input
                  type="search"
                  value={teamSearch}
                  onChange={(e) => {
                    setTeamSearch(e.target.value);
                    setTeamPage(1);
                  }}
                  placeholder="Filter direct reports…"
                  className="w-56 rounded-xl border border-slate-200 bg-white pl-8 pr-3 py-1.5 text-xs text-slate-900 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20 dark:border-zinc-700 dark:bg-zinc-900 dark:text-white"
                />
              </div>
            )}
          </div>

          {employeesQuery.isLoading ? (
            <p className="py-8 text-center text-xs text-slate-500">Loading authorized team members…</p>
          ) : employees.length === 0 ? (
            <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-12 text-center text-xs dark:border-slate-800 dark:bg-slate-900 shadow-xs">
              <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-indigo-50 text-indigo-600 dark:bg-indigo-950/60 dark:text-indigo-400">
                <Users className="h-6 w-6" />
              </div>
              <h3 className="mt-3 text-sm font-bold text-[#F3F4F6]">No Direct Reports Assigned</h3>
              <p className="mt-1 text-slate-500 max-w-md mx-auto">
                Employees mapped to your manager ID will automatically appear here to track skills, evaluate assessments, and review progression.
              </p>
              <div className="mt-5 flex items-center justify-center gap-3">
                <Link
                  href="/org"
                  className="rounded-xl bg-indigo-600 px-4 py-2 font-semibold text-white shadow-sm hover:bg-indigo-700 transition"
                >
                  Browse Organization Directory
                </Link>
                <Link
                  href="/skills"
                  className="rounded-xl border border-slate-200 bg-white px-4 py-2 font-semibold text-slate-700 hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 transition"
                >
                  Browse Skill Library
                </Link>
              </div>
            </div>
          ) : filteredTeam.length === 0 ? (
            <div className="rounded-2xl border border-dashed border-slate-200 bg-white p-10 text-center text-xs text-slate-500 dark:border-zinc-800 dark:bg-zinc-900">
              <p className="font-semibold text-slate-700 dark:text-zinc-300">No team members match &quot;{teamSearch}&quot;</p>
              <p className="mt-1">Try clearing your search query.</p>
            </div>
          ) : (
            <div className="space-y-4">
              <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
                {paginatedTeam.map((member) => (
                  <div
                    key={member.employee_id}
                    className="flex flex-col justify-between rounded-xl border border-slate-200 bg-white p-5 shadow-2xs transition hover:shadow-xs dark:border-slate-800 dark:bg-slate-900"
                  >
                    <div className="space-y-3">
                      <div className="flex flex-wrap items-start justify-between gap-3">
                        <div className="flex items-center gap-3">
                          <ClassyAvatar
                            id={member.employee_id}
                            name={member.full_name}
                            size="md"
                            showStatus
                            status="online"
                          />
                          <div>
                            <div className="flex items-center gap-2">
                              <span className="font-bold text-sm text-[#F3F4F6]">{member.full_name}</span>
                              <span className="rounded bg-slate-100 px-1.5 py-0.2 font-mono text-[10px] text-slate-600 dark:bg-slate-800 dark:text-slate-300">
                                {member.employee_id}
                              </span>
                            </div>
                            <p className="mt-0.5 text-xs text-[#9CA3AF]">
                              {member.role_title} <span className="font-mono text-[10px]">({member.role_id})</span> · Dept: {(member as any).department_name ?? member.department_id}
                            </p>
                          </div>
                        </div>
                      </div>
                    </div>

                    <div className="mt-4 flex flex-wrap items-center justify-between gap-2 border-t border-slate-100 pt-3 text-xs dark:border-slate-800">
                      <Link
                        href={`/org/roles/${member.role_id}`}
                        className="text-slate-600 hover:text-slate-900 hover:underline dark:text-slate-400 dark:hover:text-white"
                      >
                        Inspect Role Standard
                      </Link>

                      <div className="flex items-center gap-2">
                        <Link
                          href={`/mobility?tab=matching&employee_id=${encodeURIComponent(member.employee_id)}&return_to=%2Fmanager`}
                          className="inline-flex items-center gap-1 rounded-lg border border-emerald-300 bg-emerald-50 px-2.5 py-1.5 font-semibold text-emerald-700 hover:bg-emerald-100 dark:border-emerald-800 dark:bg-emerald-950/40 dark:text-emerald-300"
                        >
                          <span>Match Vacancies</span>
                        </Link>
                        <Link
                          href={`/org/gaps/${member.employee_id}/${member.role_id}`}
                          className="inline-flex items-center gap-1 rounded-lg bg-indigo-600 px-3 py-1.5 font-semibold text-white hover:bg-indigo-700"
                        >
                          <span>View Gaps &amp; Roadmap</span>
                          <ArrowRight className="h-3.5 w-3.5" />
                        </Link>
                      </div>
                    </div>
                  </div>
                ))}
              </div>

              {/* Team Pagination Bar */}
              {filteredTeam.length > teamPerPage && (
                <div className="flex items-center justify-between border-t border-slate-200/80 pt-4 dark:border-zinc-800 text-xs text-slate-500 dark:text-zinc-400">
                  <span>
                    Showing {(teamPage - 1) * teamPerPage + 1} to{" "}
                    {Math.min(teamPage * teamPerPage, filteredTeam.length)} of {filteredTeam.length} direct reports
                  </span>
                  <div className="flex items-center gap-1.5">
                    <button
                      type="button"
                      disabled={teamPage <= 1}
                      onClick={() => setTeamPage((p) => Math.max(1, p - 1))}
                      className="rounded-lg border border-slate-200 bg-white px-2.5 py-1 font-medium disabled:opacity-40 disabled:cursor-not-allowed hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-300"
                    >
                      Previous
                    </button>
                    <span className="px-2 font-medium">Page {teamPage} of {totalTeamPages}</span>
                    <button
                      type="button"
                      disabled={teamPage >= totalTeamPages}
                      onClick={() => setTeamPage((p) => p + 1)}
                      className="rounded-lg border border-slate-200 bg-white px-2.5 py-1 font-medium disabled:opacity-40 disabled:cursor-not-allowed hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-300"
                    >
                      Next
                    </button>
                  </div>
                </div>
              )}
            </div>
          )}
        </section>
      )}

      {/* TAB 2: PENDING PROFICIENCY APPROVALS */}
      {activeTab === "proficiency" && (
        <section className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-sm font-bold text-[#F3F4F6]">
                Project Proficiency Increase Requests ({proficiencyRequests.length})
              </h2>
              <p className="text-xs text-slate-500">
                Review demonstrated project evidence submitted by employees to increase validated skill levels.
              </p>
            </div>
          </div>

          {proficiencyQueueQuery.isLoading ? (
            <p className="py-8 text-center text-xs text-slate-500">Loading requests…</p>
          ) : proficiencyRequests.length === 0 ? (
            <div className="rounded-2xl border border-dashed border-slate-200 bg-white p-12 text-center dark:border-zinc-800 dark:bg-zinc-900 shadow-xs">
              <CheckCircle2 className="mx-auto h-9 w-9 text-emerald-500" />
              <h3 className="mt-3 text-sm font-bold text-slate-800 dark:text-zinc-200">Proficiency Approval Queue is Clear</h3>
              <p className="mt-1 text-xs text-slate-500 max-w-sm mx-auto">All direct-report project proficiency submissions have been reviewed and validated.</p>
              <button
                type="button"
                onClick={() => setActiveTab("team")}
                className="mt-4 inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-3.5 py-2 text-xs font-semibold text-white shadow-sm hover:bg-indigo-700 transition"
              >
                View Direct Reports
              </button>
            </div>
          ) : (
            <div className="space-y-3">
              {proficiencyRequests.map((req) => (
                <div
                  key={req.request_uid}
                  className="rounded-xl border border-amber-200 bg-white p-5 shadow-xs dark:border-amber-900/40 dark:bg-zinc-900"
                >
                  <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="font-mono text-xs font-bold text-indigo-600 dark:text-indigo-400">{req.skill_id}</span>
                        <h3 className="text-base font-bold text-slate-900 dark:text-zinc-100">{req.skill_name}</h3>
                        <span className="rounded bg-indigo-100 px-2 py-0.5 text-xs font-bold text-indigo-700 dark:bg-indigo-950 dark:text-indigo-300">
                          Requested: Level {req.requested_level}
                        </span>
                      </div>
                      <p className="text-xs text-slate-600 dark:text-zinc-400 mt-1">
                        Employee: <strong className="text-slate-900 dark:text-zinc-200">{req.employee_name}</strong> ({req.employee_id})
                      </p>
                      <p className="text-xs font-semibold text-slate-800 dark:text-zinc-200 mt-2">
                        Project: {req.project_name}
                      </p>
                      <p className="text-xs text-slate-600 dark:text-zinc-400 mt-0.5">{req.project_description}</p>
                      {req.repository_url && (
                        <p className="text-xs text-indigo-600 mt-1">
                          Repository: <a href={req.repository_url} target="_blank" rel="noreferrer" className="underline">{req.repository_url}</a>
                        </p>
                      )}
                      {req.explanation && (
                        <p className="text-xs italic text-slate-500 mt-1">&ldquo;{req.explanation}&rdquo;</p>
                      )}
                    </div>

                    <div className="flex items-center gap-2 shrink-0">
                      <button
                        onClick={() => setSelectedProficiencyRequest(req)}
                        className="rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white shadow-sm hover:bg-indigo-700"
                      >
                        Review Deliverable
                      </button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </section>
      )}

      {/* TAB 3: TEAM LEARNING TASKS */}
      {activeTab === "tasks" && (
        <section className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-sm font-bold text-[#F3F4F6]">
                Team Learning Tasks &amp; Deadlines ({teamTasks.length})
              </h2>
              <p className="text-xs text-slate-500">Track development task completion and overdue escalations across your team.</p>
            </div>
          </div>

          {teamTasksQuery.isLoading ? (
            <p role="status" className="py-8 text-center text-xs text-slate-500 motion-safe:animate-pulse">Loading team tasks…</p>
          ) : teamTasksQuery.isError ? (
            <p role="alert" className="text-sm text-rose-700">Could not load team tasks.{" "}
              <button type="button" className="underline" onClick={() => teamTasksQuery.refetch()}>Retry tasks</button>
            </p>
          ) : teamTasks.length === 0 ? (
            <div className="rounded-2xl border border-dashed border-slate-200 bg-white p-12 text-center dark:border-zinc-800 dark:bg-zinc-900 shadow-xs">
              <CheckCircle2 className="mx-auto h-9 w-9 text-emerald-500" />
              <h3 className="mt-3 text-sm font-bold text-slate-800 dark:text-zinc-200">All Assigned Tasks Completed</h3>
              <p className="mt-1 text-xs text-slate-500 max-w-sm mx-auto">There are currently no active or overdue learning tasks across your direct reports.</p>
              <Link
                href="/skills"
                className="mt-4 inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-3.5 py-2 text-xs font-semibold text-white shadow-sm hover:bg-indigo-700 transition"
              >
                Browse Skill Library
              </Link>
            </div>
          ) : (
            <div className="space-y-3">
              {teamTasks.map((t) => (
                <div
                  key={t.id}
                  className={`rounded-xl border bg-white p-4 shadow-2xs transition dark:bg-zinc-900 ${
                    t.is_overdue
                      ? "border-rose-300 bg-rose-50/20 dark:border-rose-900/50"
                      : "border-slate-200 dark:border-zinc-800"
                  }`}
                >
                  <div className="flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between">
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="font-mono text-xs font-bold text-indigo-600 dark:text-indigo-400">{t.skill_id}</span>
                        <h4 className="text-sm font-bold text-slate-900 dark:text-zinc-100">{t.title}</h4>
                        <span className={`rounded px-1.5 py-0.5 text-[10px] font-bold uppercase ${
                          t.priority === "critical"
                            ? "bg-rose-100 text-rose-800 dark:bg-rose-950 dark:text-rose-300"
                            : "bg-slate-100 text-slate-700 dark:bg-zinc-800 dark:text-zinc-300"
                        }`}>
                          {t.priority}
                        </span>
                        {t.is_overdue && (
                          <span className="rounded bg-rose-600 px-2 py-0.5 text-[10px] font-bold text-white">
                            OVERDUE ({t.days_overdue}d)
                          </span>
                        )}
                      </div>
                      <p className="text-xs text-slate-500 mt-0.5">
                        Assigned to: <strong className="text-slate-800 dark:text-zinc-200">{t.employee_name || t.employee_id}</strong> · Due: {t.due_date ? new Date(t.due_date).toLocaleDateString() : "--"}
                      </p>
                    </div>

                    <div className="flex items-center gap-2">
                      <span className="rounded bg-slate-100 px-2 py-1 font-mono text-xs text-slate-700 dark:bg-zinc-800 dark:text-zinc-300">
                        Status: {t.status}
                      </span>
                    </div>
                  </div>
                  {t.status === "submitted" && (
                    <form className="mt-3 flex flex-wrap items-end gap-2" onSubmit={(event) => {
                      event.preventDefault();
                      const submitter = (event.nativeEvent as SubmitEvent).submitter as HTMLButtonElement | null;
                      const review = submitter?.value === "needs_revision" ? "needs_revision" : "approved";
                      const feedback = String(new FormData(event.currentTarget).get("feedback") ?? "");
                      taskReview.mutate({ id: t.id, review, feedback });
                    }}>
                      <label className="grid gap-1 text-xs">Review feedback
                        <input name="feedback" className="rounded border bg-white p-2 dark:bg-slate-900" />
                      </label>
                      <button type="submit" value="approved" disabled={taskReview.isPending} className="rounded border px-3 py-2 text-xs">
                        Approve learning task
                      </button>
                      <button type="submit" value="needs_revision" disabled={taskReview.isPending} className="rounded border px-3 py-2 text-xs">
                        Request revision
                      </button>
                      {taskReview.isPending && taskReview.variables?.id === t.id && (
                        <span role="status" className="text-xs motion-safe:animate-pulse">Saving review…</span>
                      )}
                    </form>
                  )}
                </div>
              ))}
            </div>
          )}
        </section>
      )}

      {/* TAB 4: SUBJECTIVE ASSESSMENT REVIEWS */}
      {activeTab === "assessments" && (
        pendingAttempts.length === 0 ? (
          <div className="rounded-2xl border border-dashed border-slate-200 bg-white p-12 text-center dark:border-zinc-800 dark:bg-zinc-900 shadow-xs">
            <CheckCircle2 className="mx-auto h-9 w-9 text-emerald-500" />
            <h3 className="mt-3 text-sm font-bold text-slate-800 dark:text-zinc-200">No Assessment Reviews Pending</h3>
            <p className="mt-1 text-xs text-slate-500 max-w-sm mx-auto">
              All candidate subjective attempts have been scored against standard evaluation rubrics.
            </p>
            {isAuthorizedManager && (
            <button
              type="button"
              onClick={() => setActiveTab("team")}
              className="mt-4 inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-3.5 py-2 text-xs font-semibold text-white shadow-sm hover:bg-indigo-700 transition"
            >
              Return to Team Matrix
            </button>
            )}
          </div>
        ) : (
          <section className="space-y-3 rounded-2xl border border-amber-200 bg-amber-50/50 p-5 dark:border-amber-900/60 dark:bg-amber-950/20">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <FileCheck2 className="h-5 w-5 text-amber-600 dark:text-amber-400" />
                <h2 className="text-sm font-bold text-amber-950 dark:text-amber-200">
                  Pending Assessment Reviews ({pendingAttempts.length})
                </h2>
              </div>
              <span className="text-xs text-amber-800 dark:text-amber-300">Requires manual rubric evaluation</span>
            </div>

            <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
              {pendingAttempts.map((att) => (
                <div
                  key={att.id}
                  className="flex flex-col justify-between rounded-xl border border-amber-200 bg-white p-4 shadow-2xs dark:border-amber-900/40 dark:bg-slate-900"
                >
                  <div className="space-y-1">
                    <div className="flex items-center justify-between">
                      <span className="font-mono text-[10px] text-slate-400">{att.attempt_uid}</span>
                      <span className="rounded bg-amber-100 px-2 py-0.5 text-[10px] font-bold text-amber-800 dark:bg-amber-950/60 dark:text-amber-300">
                        UNDER REVIEW
                      </span>
                    </div>
                    <h3 className="text-sm font-bold text-[#F3F4F6]">{att.assessment_title}</h3>
                    <p className="text-xs text-[#9CA3AF]">
                      Candidate: <strong>{att.employee_name}</strong> ({att.employee_id})
                    </p>
                    <p className="text-[11px] text-slate-500">
                      Submitted: {att.submitted_at ? new Date(att.submitted_at).toLocaleString() : "--"}
                    </p>
                  </div>

                  <div className="mt-4 border-t border-slate-100 pt-3 dark:border-slate-800">
                    <button
                      onClick={() => {
                        setEvaluatingAttemptUid(att.attempt_uid);
                        setRubricScores({});
                        setEvalFeedback("");
                        setMarkVerifiedProficiency(true);
                      }}
                      className="w-full inline-flex items-center justify-center gap-1.5 rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
                    >
                      <FileCheck2 className="h-3.5 w-3.5" />
                      <span>Evaluate Candidate Submission</span>
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </section>
        )
      )}

      {/* Proficiency Approval Modal */}
      {selectedProficiencyRequest && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
          <div className="w-full max-w-lg rounded-2xl border border-slate-200 bg-white p-6 shadow-xl dark:border-zinc-800 dark:bg-zinc-900 space-y-4">
            <div className="flex items-center justify-between border-b pb-3 dark:border-zinc-800">
              <h3 className="text-base font-bold text-slate-900 dark:text-zinc-100">
                Review Demonstrated Project Evidence
              </h3>
              <button onClick={() => setSelectedProficiencyRequest(null)}>
                <X className="h-4 w-4 text-slate-400" />
              </button>
            </div>

            <div className="space-y-2 text-xs">
              <p>Candidate: <strong>{selectedProficiencyRequest.employee_name}</strong></p>
              <p>Skill: <strong>{selectedProficiencyRequest.skill_name}</strong> ({selectedProficiencyRequest.skill_id})</p>
              <p>Target Level: <strong className="text-indigo-600">Level {selectedProficiencyRequest.requested_level}</strong></p>
              <p>Project: <strong>{selectedProficiencyRequest.project_name}</strong></p>
              <p className="text-slate-600 dark:text-zinc-400">{selectedProficiencyRequest.project_description}</p>
              {selectedProficiencyRequest.repository_url && (
                <p className="text-indigo-600">Repository: {selectedProficiencyRequest.repository_url}</p>
              )}
            </div>

            <div>
              <label className="text-xs font-medium text-slate-700 dark:text-zinc-300">Manager Review Notes / Feedback</label>
              <textarea
                rows={3}
                value={approvalFeedback}
                onChange={(e) => setApprovalFeedback(e.target.value)}
                placeholder="Verified implementation meets Level standard..."
                className="mt-1 w-full rounded-lg border border-slate-200 bg-white p-2 text-xs text-slate-900 dark:border-zinc-700 dark:bg-zinc-950 dark:text-zinc-100"
              />
            </div>

            {actionError && <p role="alert" className="text-sm text-rose-700 dark:text-rose-300">{actionError}</p>}
            <div className="flex items-center justify-end gap-2 border-t pt-3 dark:border-zinc-800">
              <button
                onClick={() =>
                  rejectProficiencyMutation.mutate({
                    requestUid: selectedProficiencyRequest.request_uid,
                    feedback: approvalFeedback || "Insufficient evidence for level upgrade",
                  })
                }
                disabled={proficiencyPending}
                className="rounded-lg border border-rose-300 px-3 py-1.5 text-xs font-semibold text-rose-700 hover:bg-rose-50 dark:border-rose-900 dark:text-rose-400"
              >
                {rejectProficiencyMutation.isPending ? <span className="motion-safe:animate-pulse">Rejecting…</span> : "Reject Request"}
              </button>
              <button
                onClick={() =>
                  approveProficiencyMutation.mutate({
                    requestUid: selectedProficiencyRequest.request_uid,
                    feedback: approvalFeedback || "Demonstrated proficiency approved",
                  })
                }
                disabled={proficiencyPending}
                className="rounded-lg bg-emerald-600 px-4 py-1.5 text-xs font-semibold text-white shadow-sm hover:bg-emerald-700"
              >
                {approveProficiencyMutation.isPending
                  ? <span className="motion-safe:animate-pulse">Approving…</span>
                  : `Approve & Certify Level ${selectedProficiencyRequest.requested_level}`}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Assessment Evaluation Modal */}
      {evaluatingAttemptUid && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
          <div className="w-full max-w-2xl rounded-2xl border border-slate-200 bg-white p-6 shadow-xl dark:border-slate-800 dark:bg-slate-900 space-y-4 max-h-[90vh] overflow-y-auto">
            <div className="flex items-center justify-between border-b pb-3 dark:border-slate-800">
              <h3 className="text-base font-bold text-[#F3F4F6]">
                Evaluate Subjective Assessment Submission
              </h3>
              <button onClick={() => setEvaluatingAttemptUid(null)}>
                <X className="h-4 w-4 text-slate-400" />
              </button>
            </div>

            {attemptDetailQuery.isLoading ? (
              <p className="py-8 text-center text-xs text-slate-500">Loading attempt details…</p>
            ) : attemptDetailQuery.data ? (
              <div className="space-y-4 text-xs">
                <div>
                  <h4 className="font-bold text-[#F3F4F6]">{attemptDetailQuery.data.assessment_title}</h4>
                  <p className="text-slate-500">Candidate: {attemptDetailQuery.data.employee_name}</p>
                </div>

                <div className="space-y-3">
                  {((attemptDetailQuery.data as any).questions || []).map((q: any, idx: number) => {
                    const qId = String(q.id || q.question_uid || idx);
                    const ans = (attemptDetailQuery.data as any).answers?.[qId] ?? (attemptDetailQuery.data as any).answers?.[String(q.id)];
                    return (
                      <div key={qId} className="rounded-lg border border-slate-200 p-3 dark:border-slate-800">
                        <p className="font-semibold text-[#F3F4F6]">{q.question_text || q.prompt_text}</p>
                        <p className="mt-1 text-[#9CA3AF] bg-slate-50 p-2 rounded dark:bg-slate-800/60 font-mono text-[11px]">
                          {typeof ans === "object" ? JSON.stringify(ans) : String(ans || "(No text answer provided)")}
                        </p>
                        <div className="mt-2 flex items-center gap-2">
                          <span className="font-medium text-slate-600 dark:text-slate-300">Rubric score out of {q.points}</span>
                          <input
                            type="number"
                            aria-label={`Score for question ${q.sequence_order}`}
                            min={0}
                            max={q.points}
                            step="any"
                            value={rubricScores[qId] ?? ""}
                            onChange={(e) =>
                              setRubricScores({
                                ...rubricScores,
                                [qId]: Number(e.target.value),
                              })
                            }
                            className="w-16 rounded border border-slate-300 p-1 text-xs dark:border-slate-700 dark:bg-slate-800 dark:text-white"
                          />
                        </div>
                      </div>
                    );
                  })}
                </div>

                <div>
                  <label className="font-medium text-[#9CA3AF]">Manager Evaluation Feedback</label>
                  <textarea
                    rows={3}
                    value={evalFeedback}
                    onChange={(e) => setEvalFeedback(e.target.value)}
                    placeholder="Provide constructive feedback on candidate's answers..."
                    className="mt-1 w-full rounded-lg border border-slate-200 p-2 text-xs dark:border-slate-700 dark:bg-slate-800 dark:text-white"
                  />
                </div>

                <div className="flex items-center gap-2">
                  <input
                    type="checkbox"
                    id="mark-verified"
                    checked={markVerifiedProficiency}
                    onChange={(e) => setMarkVerifiedProficiency(e.target.checked)}
                    className="rounded border-slate-300 text-indigo-600"
                  />
                  <label htmlFor="mark-verified" className="text-[#9CA3AF]">
                    Certify validated proficiency upon passing rubric score
                  </label>
                </div>

                <div className="flex justify-end gap-2 border-t pt-3 dark:border-slate-800">
                  <button
                    onClick={() => setEvaluatingAttemptUid(null)}
                    className="rounded-lg border border-slate-300 px-3 py-1.5 font-medium text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:text-slate-300"
                  >
                    Cancel
                  </button>
                  {actionError && <p role="alert" className="text-sm text-rose-700 dark:text-rose-300">{actionError}</p>}
                  <button
                    onClick={() => evaluateMutation.mutate()}
                    disabled={evaluateMutation.isPending}
                    className="rounded-lg bg-indigo-600 px-4 py-1.5 font-semibold text-white shadow-sm hover:bg-indigo-700"
                  >
                    {evaluateMutation.isPending ? <span className="motion-safe:animate-pulse">Saving evaluation…</span> : "Submit Rubric Evaluation"}
                  </button>
                </div>
              </div>
            ) : (
              <div className="flex items-center gap-2">
                <p role="alert" className="text-xs text-slate-500">Could not load attempt details.</p>
                <button type="button" className="text-xs font-semibold underline" onClick={() => attemptDetailQuery.refetch()}>
                  Retry loading attempt
                </button>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
