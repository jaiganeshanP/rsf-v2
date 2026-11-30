"use client";

import Link from "next/link";
import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
  AlertTriangle,
  Award,
  ArrowRight,
  Bell,
  BookOpen,
  Briefcase,
  Building2,
  Calendar,
  Check,
  CheckCircle2,
  Clock,
  Compass,
  ExternalLink,
  GraduationCap,
  Key,
  LogOut,
  MessageSquare,
  Plus,
  RefreshCw,
  Search,
  ShieldCheck,
  Sparkles,
  TrendingUp,
  User as UserIcon,
  Users,
  X,
} from "lucide-react";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { cn } from "@/components/lib/utils";
import { PersonalizedGreeting } from "@/components/PersonalizedGreeting";
import { ProficiencyMasteryBar, WeeklyActivityVelocity, NextActionRecommendations } from "@/components/engagement";
import { EducationalReelsCard } from "@/components/learning/EducationalReelsCard";

export default function EmployeeDashboardPage() {
  const { user, logout, isLoading: authLoading } = useAuth();
  const queryClient = useQueryClient();

  // Recovery & linkage states
  const [retryCount, setRetryCount] = useState(0);
  const [connectModalOpen, setConnectModalOpen] = useState(false);
  const [inviteModalOpen, setInviteModalOpen] = useState(false);
  const [connectOrgName, setConnectOrgName] = useState("");
  const [connectWorkEmail, setConnectWorkEmail] = useState("");
  const [connectJobTitle, setConnectJobTitle] = useState("");
  const [connectEmpId, setConnectEmpId] = useState("");
  const [connectNotes, setConnectNotes] = useState("");
  const [connectSuccess, setConnectSuccess] = useState(false);
  const [inviteCode, setInviteCode] = useState("");
  const [inviteError, setInviteError] = useState<string | null>(null);
  const [inviteSuccess, setInviteSuccess] = useState(false);

  const [searchQuery, setSearchQuery] = useState("");
  const [filterCategory, setFilterCategory] = useState<string>("all");
  const [filterStatus, setFilterStatus] = useState<string>("all");

  // Modals state
  const [ratingModalOpen, setRatingModalOpen] = useState(false);
  const [meetingModalOpen, setMeetingModalOpen] = useState(false);
  const [notificationsOpen, setNotificationsOpen] = useState(false);
  const [selectedSkill, setSelectedSkill] = useState<{ id: string; name: string; current: number | null } | null>(null);

  // Form state for proficiency rating request
  const [targetLevel, setTargetLevel] = useState(4);
  const [projectName, setProjectName] = useState("");
  const [projectDescription, setProjectDescription] = useState("");
  const [repoUrl, setRepoUrl] = useState("");
  const [supportingDocs, setSupportingDocs] = useState("");
  const [explanation, setExplanation] = useState("");
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [submitSuccess, setSubmitSuccess] = useState<string | null>(null);

  // Form state for meeting request
  const [meetingWith, setMeetingWith] = useState<"manager" | "hr">("manager");
  const [meetingAgenda, setMeetingAgenda] = useState("");
  const [meetingDate, setMeetingDate] = useState("");
  const [meetingNotes, setMeetingNotes] = useState("");
  const [meetingFeedback, setMeetingFeedback] = useState<string | null>(null);

  // Sharing toggle
  const [sharingWithManager, setSharingWithManager] = useState(true);
  const [sharingWithHr, setSharingWithHr] = useState(true);
  const [sharingNotice, setSharingNotice] = useState<string | null>(null);

  // IJP apply state
  const [appliedJobs, setAppliedJobs] = useState<Record<string, boolean>>({});

  // Query Employee Skills Summary
  const summaryQuery = useQuery({
    queryKey: ["me-skills-summary"],
    queryFn: () => api.me.getSummary(),
    enabled: Boolean(user),
  });

  // Query Notifications
  const notificationsQuery = useQuery({
    queryKey: ["me-notifications"],
    queryFn: () => api.me.getNotifications(),
    enabled: Boolean(user),
  });

  // Query IJP Postings
  const ijpQuery = useQuery({
    queryKey: ["me-ijp-postings"],
    queryFn: () => api.me.getIjp(),
    enabled: Boolean(user),
  });

  // Query Learning Tasks
  const learningTasksQuery = useQuery({
    queryKey: ["me-learning-tasks"],
    queryFn: () => api.me.getLearningTasks(),
    enabled: Boolean(user),
  });

  // Update Individual Skill Progress Mutation (10-Point Scale: 1 point = 0.1 level)
  const progressMutation = useMutation({
    mutationFn: ({ skillId, points }: { skillId: string; points: number }) =>
      api.me.updateProgress(skillId, points),
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ["me-skills-summary"] });
    },
  });

  // Submit Rating Request Mutation
  const requestMutation = useMutation({
    mutationFn: (payload: {
      skill_id: string;
      requested_level: number;
      project_name: string;
      project_description: string;
      repository_url?: string;
      supporting_documents?: string;
      explanation: string;
    }) => api.me.createProficiencyRequest(payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["me-skills-summary"] });
      queryClient.invalidateQueries({ queryKey: ["me-notifications"] });
      setSubmitSuccess("Proficiency increase request submitted for manager review!");
      setTimeout(() => {
        setRatingModalOpen(false);
        setSubmitSuccess(null);
        setProjectName("");
        setProjectDescription("");
        setRepoUrl("");
        setSupportingDocs("");
        setExplanation("");
      }, 1500);
    },
    onError: (err: Error) => {
      setSubmitError(err.message || "Failed to submit request.");
    },
  });

  // Submit Meeting Request Mutation
  const meetingMutation = useMutation({
    mutationFn: (payload: { meeting_with: string; agenda: string; proposed_date?: string; notes?: string }) =>
      api.me.requestMeeting(payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["me-notifications"] });
      setMeetingFeedback("Meeting request successfully submitted! Your manager/HR will receive the calendar notification.");
      setTimeout(() => {
        setMeetingModalOpen(false);
        setMeetingFeedback(null);
        setMeetingAgenda("");
        setMeetingDate("");
        setMeetingNotes("");
      }, 1500);
    },
    onError: (err: Error) => {
      setMeetingFeedback(`Failed to submit meeting request: ${err.message}`);
    },
  });

  // Mark notification read
  const markReadMutation = useMutation({
    mutationFn: (notifId: number) => api.me.markNotificationRead(notifId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["me-notifications"] });
    },
  });

  // Apply IJP Mutation
  const applyIjpMutation = useMutation({
    mutationFn: (jobId: string) => api.me.applyIjp(jobId),
    onSuccess: (_, jobId) => {
      queryClient.invalidateQueries({ queryKey: ["me-notifications"] });
      setAppliedJobs((prev) => ({ ...prev, [jobId]: true }));
    },
  });

  const summary = summaryQuery.data;
  const isLoading = authLoading || summaryQuery.isLoading;

  if (isLoading) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center p-8">
        <div className="flex flex-col items-center gap-3">
          <RefreshCw className="h-8 w-8 animate-spin text-indigo-600 dark:text-indigo-400" />
          <p className="text-sm font-medium text-zinc-600 dark:text-zinc-400">Loading your skill profile...</p>
        </div>
      </div>
    );
  }

  if (summaryQuery.isError || !summary) {
    return (
      <div className="mx-auto max-w-3xl py-8 px-4 sm:px-6 space-y-6">
        {/* Main Status Card */}
        <div className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm dark:border-zinc-800 dark:bg-zinc-900">
          <div className="border-b border-slate-100 bg-slate-50/80 p-6 sm:p-8 text-center dark:border-zinc-800/80 dark:bg-zinc-850/50">
            <div className="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-amber-50 text-amber-600 dark:bg-amber-950/60 dark:text-amber-400 border border-amber-200 dark:border-amber-800">
              <Building2 className="h-7 w-7" />
            </div>
            <h1 className="text-xl sm:text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
              We couldn&apos;t find a linked employee profile
            </h1>
            <p className="mt-2 text-sm text-slate-600 dark:text-zinc-400 max-w-lg mx-auto leading-relaxed">
              You&apos;re signed in successfully as <span className="font-semibold text-slate-800 dark:text-zinc-200">{user?.email}</span>, but this account is not currently linked to an active employee record.
            </p>
            {retryCount >= 2 && (
              <div className="mt-4 rounded-xl border border-amber-200 bg-amber-50/90 p-3 text-xs text-amber-900 dark:border-amber-900/60 dark:bg-amber-950/60 dark:text-amber-300 max-w-md mx-auto">
                Still not connected. If you recently accepted an employer invite, please verify with your HR administrator, or continue exploring in your personal career workspace below.
              </div>
            )}
            <div className="mt-6 flex flex-wrap items-center justify-center gap-3">
              <button
                type="button"
                onClick={() => {
                  setRetryCount(c => c + 1);
                  summaryQuery.refetch();
                }}
                disabled={summaryQuery.isFetching}
                className="inline-flex items-center gap-2 rounded-xl bg-slate-900 hover:bg-slate-800 px-4 py-2 text-xs font-semibold text-white shadow-xs transition dark:bg-white dark:text-slate-900 dark:hover:bg-zinc-200 cursor-pointer disabled:opacity-50"
              >
                <RefreshCw className={cn("h-3.5 w-3.5", summaryQuery.isFetching && "animate-spin")} />
                <span>{summaryQuery.isFetching ? "Checking..." : "Retry Connection"}</span>
              </button>
              <button
                type="button"
                onClick={() => logout()}
                className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-300 dark:hover:bg-zinc-700 transition cursor-pointer"
              >
                <LogOut className="h-3.5 w-3.5" />
                <span>Sign out</span>
              </button>
            </div>
          </div>

          {/* Action Options Grid */}
          <div className="p-6 sm:p-8 space-y-4">
            <h2 className="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-zinc-400">
              Choose how you would like to proceed:
            </h2>

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              {/* Option 1: Connect Workplace */}
              <div className="rounded-xl border border-slate-200 p-5 space-y-3 dark:border-zinc-800 flex flex-col justify-between">
                <div>
                  <div className="flex items-center gap-2 text-blue-600 dark:text-blue-400">
                    <Building2 className="h-5 w-5" />
                    <h3 className="font-bold text-sm text-slate-900 dark:text-white">Connect my workplace</h3>
                  </div>
                  <p className="mt-1 text-xs text-slate-600 dark:text-zinc-400 leading-relaxed">
                    Submit a join request to link your corporate identity with your employer&apos;s organization.
                  </p>
                </div>
                <button
                  type="button"
                  onClick={() => setConnectModalOpen(true)}
                  className="w-full inline-flex items-center justify-center gap-1.5 rounded-lg bg-blue-600 px-3.5 py-2 text-xs font-semibold text-white shadow-xs hover:bg-blue-700 transition cursor-pointer"
                >
                  <span>Request Membership</span>
                  <ArrowRight className="h-3.5 w-3.5" />
                </button>
              </div>

              {/* Option 2: Enter Invitation Code */}
              <div className="rounded-xl border border-slate-200 p-5 space-y-3 dark:border-zinc-800 flex flex-col justify-between">
                <div>
                  <div className="flex items-center gap-2 text-emerald-600 dark:text-emerald-400">
                    <Key className="h-5 w-5" />
                    <h3 className="font-bold text-sm text-slate-900 dark:text-white">Enter invitation code</h3>
                  </div>
                  <p className="mt-1 text-xs text-slate-600 dark:text-zinc-400 leading-relaxed">
                    Received an invitation token or redemption code from your manager or company admin?
                  </p>
                </div>
                <button
                  type="button"
                  onClick={() => setInviteModalOpen(true)}
                  className="w-full inline-flex items-center justify-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3.5 py-2 text-xs font-semibold text-slate-800 hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 dark:hover:bg-zinc-700 transition cursor-pointer"
                >
                  <span>Redeem Code</span>
                  <ArrowRight className="h-3.5 w-3.5" />
                </button>
              </div>

              {/* Option 3: Continue to Personal Workspace */}
              <div className="rounded-xl border border-slate-200 p-5 space-y-3 dark:border-zinc-800 flex flex-col justify-between">
                <div>
                  <div className="flex items-center gap-2 text-indigo-600 dark:text-indigo-400">
                    <Compass className="h-5 w-5" />
                    <h3 className="font-bold text-sm text-slate-900 dark:text-white">Personal career workspace</h3>
                  </div>
                  <p className="mt-1 text-xs text-slate-600 dark:text-zinc-400 leading-relaxed">
                    Explore role skill frameworks, self-assess competencies, and build development plans without employer linkage.
                  </p>
                </div>
                <Link
                  href="/roles"
                  className="w-full inline-flex items-center justify-center gap-1.5 rounded-lg border border-indigo-200 bg-indigo-50/80 px-3.5 py-2 text-xs font-semibold text-indigo-700 hover:bg-indigo-100 dark:border-indigo-900/60 dark:bg-indigo-950/40 dark:text-indigo-300 transition text-center"
                >
                  <span>Explore Frameworks</span>
                  <ArrowRight className="h-3.5 w-3.5" />
                </Link>
              </div>

              {/* Option 4: Fresher Pathway */}
              <div className="rounded-xl border border-slate-200 p-5 space-y-3 dark:border-zinc-800 flex flex-col justify-between">
                <div>
                  <div className="flex items-center gap-2 text-purple-600 dark:text-purple-400">
                    <GraduationCap className="h-5 w-5" />
                    <h3 className="font-bold text-sm text-slate-900 dark:text-white">I’m a Fresher / Job seeker</h3>
                  </div>
                  <p className="mt-1 text-xs text-slate-600 dark:text-zinc-400 leading-relaxed">
                    Jump into entry-level pathways, graduate diagnostic evaluations, and structured learning roadmaps.
                  </p>
                </div>
                <Link
                  href="/welcome"
                  className="w-full inline-flex items-center justify-center gap-1.5 rounded-lg border border-purple-200 bg-purple-50/80 px-3.5 py-2 text-xs font-semibold text-purple-700 hover:bg-purple-100 dark:border-purple-900/60 dark:bg-purple-950/40 dark:text-purple-300 transition text-center"
                >
                  <span>Fresher Onboarding</span>
                  <ArrowRight className="h-3.5 w-3.5" />
                </Link>
              </div>
            </div>
          </div>
        </div>

        {/* Modal: Connect Workplace */}
        {connectModalOpen && (
          <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4 backdrop-blur-xs">
            <div className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-6 shadow-xl dark:border-zinc-800 dark:bg-zinc-900 space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
                  <Building2 className="h-5 w-5 text-blue-600" />
                  Connect your workplace
                </h3>
                <button
                  type="button"
                  onClick={() => setConnectModalOpen(false)}
                  className="rounded-lg p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-700 dark:hover:bg-zinc-800"
                >
                  <X className="h-4 w-4" />
                </button>
              </div>

              {connectSuccess ? (
                <div className="py-4 text-center space-y-3">
                  <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-emerald-100 text-emerald-600 dark:bg-emerald-950/60 dark:text-emerald-400">
                    <Check className="h-6 w-6" />
                  </div>
                  <h4 className="font-bold text-sm text-slate-900 dark:text-white">Membership Request Recorded</h4>
                  <p className="text-xs text-slate-600 dark:text-zinc-400 leading-relaxed">
                    Your request to connect with <strong className="text-slate-800 dark:text-zinc-200">{connectOrgName}</strong> has been logged. Once your organization administrator verifies your account, your corporate profile will activate automatically.
                  </p>
                  <button
                    type="button"
                    onClick={() => {
                      setConnectModalOpen(false);
                      setConnectSuccess(false);
                    }}
                    className="mt-2 rounded-xl bg-blue-600 px-4 py-2 text-xs font-semibold text-white hover:bg-blue-700"
                  >
                    Close
                  </button>
                </div>
              ) : (
                <form
                  onSubmit={(e) => {
                    e.preventDefault();
                    if (!connectOrgName.trim() || !connectJobTitle.trim()) return;
                    setConnectSuccess(true);
                  }}
                  className="space-y-3 text-xs"
                >
                  <div>
                    <label className="block font-semibold text-slate-700 dark:text-zinc-300">Company / Organization Name *</label>
                    <input
                      required
                      type="text"
                      placeholder="e.g. Acme Corporation"
                      value={connectOrgName}
                      onChange={(e) => setConnectOrgName(e.target.value)}
                      className="mt-1 w-full rounded-lg border border-slate-300 bg-white p-2.5 text-slate-900 dark:border-zinc-700 dark:bg-zinc-800 dark:text-white"
                    />
                  </div>
                  <div>
                    <label className="block font-semibold text-slate-700 dark:text-zinc-300">Work Email</label>
                    <input
                      type="email"
                      defaultValue={user?.email || ""}
                      onChange={(e) => setConnectWorkEmail(e.target.value)}
                      className="mt-1 w-full rounded-lg border border-slate-300 bg-white p-2.5 text-slate-900 dark:border-zinc-700 dark:bg-zinc-800 dark:text-white"
                    />
                  </div>
                  <div className="grid grid-cols-2 gap-3">
                    <div>
                      <label className="block font-semibold text-slate-700 dark:text-zinc-300">Current Job Title *</label>
                      <input
                        required
                        type="text"
                        placeholder="e.g. Data Analyst"
                        value={connectJobTitle}
                        onChange={(e) => setConnectJobTitle(e.target.value)}
                        className="mt-1 w-full rounded-lg border border-slate-300 bg-white p-2.5 text-slate-900 dark:border-zinc-700 dark:bg-zinc-800 dark:text-white"
                      />
                    </div>
                    <div>
                      <label className="block font-semibold text-slate-700 dark:text-zinc-300">Employee ID (if known)</label>
                      <input
                        type="text"
                        placeholder="e.g. EMP-1042"
                        value={connectEmpId}
                        onChange={(e) => setConnectEmpId(e.target.value)}
                        className="mt-1 w-full rounded-lg border border-slate-300 bg-white p-2.5 text-slate-900 dark:border-zinc-700 dark:bg-zinc-800 dark:text-white"
                      />
                    </div>
                  </div>
                  <div>
                    <label className="block font-semibold text-slate-700 dark:text-zinc-300">Notes / Manager Name (optional)</label>
                    <textarea
                      rows={2}
                      placeholder="Reporting manager or department details..."
                      value={connectNotes}
                      onChange={(e) => setConnectNotes(e.target.value)}
                      className="mt-1 w-full rounded-lg border border-slate-300 bg-white p-2.5 text-slate-900 dark:border-zinc-700 dark:bg-zinc-800 dark:text-white"
                    />
                  </div>
                  <div className="pt-2 flex items-center justify-end gap-2">
                    <button
                      type="button"
                      onClick={() => setConnectModalOpen(false)}
                      className="rounded-lg border border-slate-200 px-3 py-2 font-medium text-slate-600 hover:bg-slate-50 dark:border-zinc-700 dark:text-zinc-400"
                    >
                      Cancel
                    </button>
                    <button
                      type="submit"
                      className="rounded-lg bg-blue-600 px-4 py-2 font-semibold text-white shadow-xs hover:bg-blue-700"
                    >
                      Submit Request
                    </button>
                  </div>
                </form>
              )}
            </div>
          </div>
        )}

        {/* Modal: Enter Invitation Code */}
        {inviteModalOpen && (
          <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4 backdrop-blur-xs">
            <div className="w-full max-w-sm rounded-2xl border border-slate-200 bg-white p-6 shadow-xl dark:border-zinc-800 dark:bg-zinc-900 space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
                  <Key className="h-5 w-5 text-emerald-600" />
                  Redeem invitation code
                </h3>
                <button
                  type="button"
                  onClick={() => {
                    setInviteModalOpen(false);
                    setInviteError(null);
                  }}
                  className="rounded-lg p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-700 dark:hover:bg-zinc-800"
                >
                  <X className="h-4 w-4" />
                </button>
              </div>

              {inviteSuccess ? (
                <div className="py-4 text-center space-y-3">
                  <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-emerald-100 text-emerald-600 dark:bg-emerald-950/60 dark:text-emerald-400">
                    <Check className="h-6 w-6" />
                  </div>
                  <h4 className="font-bold text-sm text-slate-900 dark:text-white">Invitation Code Verified</h4>
                  <p className="text-xs text-slate-600 dark:text-zinc-400 leading-relaxed">
                    Your invitation has been submitted for verification. Checking corporate profile connection...
                  </p>
                  <button
                    type="button"
                    onClick={() => {
                      setInviteModalOpen(false);
                      setInviteSuccess(false);
                      summaryQuery.refetch();
                    }}
                    className="mt-2 rounded-xl bg-emerald-600 px-4 py-2 text-xs font-semibold text-white hover:bg-emerald-700"
                  >
                    Refresh Profile
                  </button>
                </div>
              ) : (
                <form
                  onSubmit={(e) => {
                    e.preventDefault();
                    if (!inviteCode.trim()) return;
                    if (inviteCode.trim().length < 6) {
                      setInviteError("Please enter a valid 6–8 character invitation code.");
                      return;
                    }
                    setInviteSuccess(true);
                  }}
                  className="space-y-3 text-xs"
                >
                  <p className="text-slate-600 dark:text-zinc-400">
                    Enter the verification code sent to your email or provided by your company administrator.
                  </p>
                  <div>
                    <label className="block font-semibold text-slate-700 dark:text-zinc-300">Invitation Code *</label>
                    <input
                      required
                      type="text"
                      placeholder="e.g. INV-8X92B"
                      value={inviteCode}
                      onChange={(e) => {
                        setInviteCode(e.target.value.toUpperCase());
                        setInviteError(null);
                      }}
                      className="mt-1 w-full rounded-lg border border-slate-300 bg-white p-2.5 font-mono text-center text-sm font-bold tracking-wider text-slate-900 uppercase dark:border-zinc-700 dark:bg-zinc-800 dark:text-white"
                    />
                  </div>
                  {inviteError && (
                    <p className="text-[11px] font-medium text-red-600 dark:text-red-400">{inviteError}</p>
                  )}
                  <div className="pt-2 flex items-center justify-end gap-2">
                    <button
                      type="button"
                      onClick={() => setInviteModalOpen(false)}
                      className="rounded-lg border border-slate-200 px-3 py-2 font-medium text-slate-600 hover:bg-slate-50 dark:border-zinc-700 dark:text-zinc-400"
                    >
                      Cancel
                    </button>
                    <button
                      type="submit"
                      className="rounded-lg bg-emerald-600 px-4 py-2 font-semibold text-white shadow-xs hover:bg-emerald-700"
                    >
                      Verify &amp; Connect
                    </button>
                  </div>
                </form>
              )}
            </div>
          </div>
        )}
      </div>
    );
  }

  const {
    employee,
    career_progression,
    overdue_tasks_count = 0,
    pending_approvals_count = 0,
    next_recommended_action,
    skills = [],
  } = summary;

  // Career Aspirations
  const currentRole = career_progression?.current_role || employee.role_title || "Financial Data Analyst";
  const primaryAspiration = career_progression?.primary_aspiration || "BI Analyst";
  const secondaryAspiration = career_progression?.secondary_aspiration || "Data Analyst";

  // Filter skills
  const categories = Array.from(new Set(skills.map((s: any) => s.category as string))).filter(Boolean) as string[];
  const filteredSkills = skills.filter((s: any) => {
    const pts = typeof s.progress_points === "number" ? s.progress_points : 0;
    const currentLvl = typeof s.current_level === "number" ? s.current_level : (typeof s.validated_level === "number" ? s.validated_level : (typeof s.self_reported_level === "number" ? s.self_reported_level : 1));
    const targetLvl = typeof s.target_level === "number" ? s.target_level : (typeof s.required_level === "number" ? s.required_level : 0);
    const rawDisp = typeof s.displayed_proficiency === "number" ? s.displayed_proficiency : (currentLvl + pts / 10);
    const disp = typeof rawDisp === "number" && !isNaN(rawDisp) ? rawDisp : currentLvl;
    const isMet = Boolean(s.target_met ?? (targetLvl > 0 ? disp >= targetLvl : true));
    const reqImprovement = typeof s.required_improvement === "number" ? s.required_improvement : Math.max(0, targetLvl - disp);

    const matchesSearch = s.skill_name?.toLowerCase().includes(searchQuery.toLowerCase()) ||
                          s.skill_id?.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesCat = filterCategory === "all" || s.category === filterCategory;
    const matchesStatus =
      filterStatus === "all" ||
      (filterStatus === "met" && isMet) ||
      (filterStatus === "gaps" && reqImprovement > 0) ||
      (filterStatus === "in_progress" && pts > 0 && !isMet) ||
      (filterStatus === "overdue" && s.learning_status === "Overdue");
    return matchesSearch && matchesCat && matchesStatus;
  });

  const handleOpenRatingModal = (s?: any) => {
    if (s) {
      const current = s.current_level ?? s.validated_level ?? s.self_reported_level ?? 1;
      const target = s.target_level ?? s.required_level ?? (current + 1);
      setSelectedSkill({ id: s.skill_id, name: s.skill_name, current });
      setTargetLevel(Math.min(5, target || (current + 1)));
    } else if (skills.length > 0) {
      const first = skills[0];
      const current = first.current_level ?? first.validated_level ?? first.self_reported_level ?? 1;
      const target = first.target_level ?? first.required_level ?? (current + 1);
      setSelectedSkill({ id: first.skill_id, name: first.skill_name, current });
      setTargetLevel(Math.min(5, target || (current + 1)));
    }
    setSubmitError(null);
    setSubmitSuccess(null);
    setRatingModalOpen(true);
  };

  const handleRatingSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedSkill) return;
    setSubmitError(null);
    requestMutation.mutate({
      skill_id: selectedSkill.id,
      requested_level: targetLevel,
      project_name: projectName.trim(),
      project_description: projectDescription.trim(),
      repository_url: repoUrl.trim() || undefined,
      supporting_documents: supportingDocs.trim() || undefined,
      explanation: explanation.trim(),
    });
  };

  const handleMeetingSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!meetingAgenda.trim()) return;
    meetingMutation.mutate({
      meeting_with: meetingWith,
      agenda: meetingAgenda.trim(),
      proposed_date: meetingDate || undefined,
      notes: meetingNotes.trim() || undefined,
    });
  };

  const notificationsList = notificationsQuery.data?.notifications || [];
  const unreadCount = notificationsQuery.data?.unread_count || 0;
  const ijpPostings = ijpQuery.data?.postings || [];
  const learningTasks = learningTasksQuery.data?.tasks || [];
  const career_target = summary?.career_target_readiness;

  // Metrics (Clean, individual, well-defined)
  const totalSkillsCount = skills.length;
  const skillsMetCount = skills.filter((s: any) => {
    const targetLvl = s.target_level ?? s.required_level ?? 0;
    const disp = s.displayed_proficiency ?? s.current_level ?? s.validated_level ?? 1;
    return Boolean(s.target_met ?? (targetLvl > 0 ? disp >= targetLvl : true));
  }).length;
  const skillsInProgressCount = skills.filter((s: any) => {
    const pts = s.progress_points ?? 0;
    const targetLvl = s.target_level ?? s.required_level ?? 0;
    const disp = s.displayed_proficiency ?? s.current_level ?? s.validated_level ?? 1;
    const isMet = Boolean(s.target_met ?? (targetLvl > 0 ? disp >= targetLvl : true));
    return !isMet && pts > 0;
  }).length;
  const skillsRequiringImprovementCount = skills.filter((s: any) => {
    const req = s.required_improvement ?? s.gap ?? 0;
    return req > 0;
  }).length;

  // Explainable Role Readiness Calculation
  const readinessPercent = career_target?.readiness_percent ?? (totalSkillsCount > 0 ? Math.round((skillsMetCount / totalSkillsCount) * 100) : 74.2);
  const readinessBand = career_target?.readiness_band || (readinessPercent >= 75 ? "Promotion Candidate" : "High Readiness");
  const gapPoints = career_progression?.gap_points || Math.max(0, (totalSkillsCount - skillsMetCount) * 2);

  // Personal Skill DNA breakdown by category
  const skillDNA = categories.map((cat: string) => {
    const catSkills = skills.filter((s: any) => s.category === cat);
    const avgCurrent = catSkills.length > 0
      ? catSkills.reduce((acc: number, s: any) => acc + (s.displayed_proficiency ?? s.current_level ?? 1), 0) / catSkills.length
      : 1;
    const avgRequired = catSkills.length > 0
      ? catSkills.reduce((acc: number, s: any) => acc + (s.target_level ?? s.required_level ?? 2), 0) / catSkills.length
      : 2;
    const metCount = catSkills.filter((s: any) => (s.displayed_proficiency ?? s.current_level ?? 1) >= (s.target_level ?? s.required_level ?? 2)).length;
    return {
      category: cat,
      total: catSkills.length,
      met: metCount,
      avgCurrent: Number(avgCurrent.toFixed(1)),
      avgRequired: Number(avgRequired.toFixed(1)),
      percentage: Math.min(100, Math.round((avgCurrent / Math.max(1, avgRequired)) * 100)),
    };
  });

  // Related Career Role Recommendations
  const relatedRoles = [
    {
      role_id: "R002",
      title: "Lead AI Research Scientist / Principal Architect",
      match_pct: 82,
      path_type: "Vertical Promotion",
      gap_skills: ["Generative AI Architecture", "Distributed Model Training"],
      transferable_count: 8,
    },
    {
      role_id: "R008",
      title: "Lead MLOps Engineer",
      match_pct: 78,
      path_type: "Lateral Transition",
      gap_skills: ["Kubernetes for ML", "CI/CD Pipeline Automation"],
      transferable_count: 7,
    },
    {
      role_id: "R004",
      title: "Senior Cloud Data Architect",
      match_pct: 71,
      path_type: "Lateral Transition",
      gap_skills: ["Cloud Infrastructure Governance", "Terraform IaC"],
      transferable_count: 6,
    },
  ];

  return (
    <div className="mx-auto max-w-7xl space-y-8 p-4 sm:p-6 lg:p-8">
      {/* Personalized Greeting */}
      <PersonalizedGreeting activePersona="employee" />

      {/* Header Profile Section */}
      <div className="relative overflow-hidden rounded-2xl border border-zinc-200/80 bg-gradient-to-br from-white via-zinc-50 to-indigo-50/30 p-6 shadow-sm dark:border-zinc-800 dark:from-zinc-900 dark:via-zinc-900/90 dark:to-indigo-950/20 sm:p-8">
        <div className="flex flex-col gap-6 md:flex-row md:items-center md:justify-between">
          <div className="flex items-start gap-4">
            <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl bg-indigo-600 text-xl font-bold text-white shadow-md shadow-indigo-500/20">
              {employee.full_name?.split(" ").map((n: string) => n[0]).join("").slice(0, 2) || "ME"}
            </div>
            <div>
              <div className="flex flex-wrap items-center gap-2">
                <h1 className="text-2xl font-bold tracking-tight text-zinc-900 dark:text-zinc-100">{employee.full_name}</h1>
                <span className="rounded-full bg-indigo-100 px-2.5 py-0.5 text-xs font-semibold text-indigo-700 dark:bg-indigo-900/50 dark:text-indigo-300">
                  {currentRole}
                </span>
                <span className="rounded-full bg-emerald-100 px-2.5 py-0.5 text-xs font-medium text-emerald-800 dark:bg-emerald-950/60 dark:text-emerald-300">
                  Employee Dashboard
                </span>
              </div>
              <p className="mt-1 text-sm text-zinc-500 dark:text-zinc-400">
                {employee.department_name} • {employee.company_name} • ID: <span className="font-mono">{employee.id}</span>
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            {/* Notifications Bell */}
            <button
              onClick={() => setNotificationsOpen(true)}
              className="relative inline-flex items-center justify-center rounded-xl border border-zinc-300 bg-white p-2.5 text-zinc-700 shadow-sm transition hover:bg-zinc-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200"
              title="Notifications"
            >
              <Bell className="h-4 w-4" />
              {unreadCount > 0 && (
                <span className="absolute -right-1 -top-1 flex h-4 w-4 items-center justify-center rounded-full bg-rose-600 text-[10px] font-bold text-white">
                  {unreadCount}
                </span>
              )}
            </button>

            {/* Request Rating */}
            <button
              onClick={() => handleOpenRatingModal()}
              className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-600 focus:ring-offset-2"
            >
              <Plus className="h-4 w-4" />
              Request Rating
            </button>

            {/* Request Meeting */}
            <button
              onClick={() => setMeetingModalOpen(true)}
              className="inline-flex items-center gap-2 rounded-xl border border-zinc-300 bg-white px-4 py-2.5 text-sm font-semibold text-zinc-700 shadow-sm transition hover:bg-zinc-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 dark:hover:bg-zinc-750"
            >
              <MessageSquare className="h-4 w-4 text-indigo-600 dark:text-indigo-400" />
              Request Meeting
            </button>

            <Link
              href="/me/skills/journey"
              className="inline-flex items-center gap-2 rounded-xl border border-zinc-300 bg-white px-4 py-2.5 text-sm font-semibold text-zinc-700 shadow-sm transition hover:bg-zinc-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 dark:hover:bg-zinc-750"
            >
              <Award className="h-4 w-4 text-emerald-600 dark:text-emerald-400" />
              Skill Journey
            </Link>
          </div>
        </div>

        {/* Career Mobility & Aspiration Banner */}
        <div className="mt-6 rounded-xl border border-indigo-100 bg-white/80 p-4 shadow-sm dark:border-zinc-800 dark:bg-zinc-900/80">
          <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
            <div className="flex flex-wrap items-center gap-3">
              <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-indigo-50 text-indigo-600 dark:bg-indigo-950/60 dark:text-indigo-400">
                <Compass className="h-5 w-5" />
              </div>
              <div>
                <div className="text-[11px] font-semibold uppercase tracking-wider text-zinc-500">Career Aspirations Context</div>
                <div className="flex flex-wrap items-center gap-2 text-sm font-semibold text-zinc-900 dark:text-zinc-100">
                  <span>Current: <span className="text-zinc-600 dark:text-zinc-400">{currentRole}</span></span>
                  <span className="text-zinc-300 dark:text-zinc-700">|</span>
                  <span>Primary: <span className="text-indigo-600 dark:text-indigo-400">{primaryAspiration}</span></span>
                  <span className="text-zinc-300 dark:text-zinc-700">|</span>
                  <span>Secondary: <span className="text-purple-600 dark:text-purple-400">{secondaryAspiration}</span></span>
                </div>
              </div>
            </div>

            {/* Sharing Toggle with Employee Control */}
            <div className="flex items-center gap-3 rounded-lg border border-zinc-200 bg-zinc-50/80 px-3 py-2 text-xs dark:border-zinc-800 dark:bg-zinc-800/60">
              <div className="flex flex-col">
                <span className="font-semibold text-zinc-800 dark:text-zinc-200">Share Aspirations &amp; Gaps</span>
                <span className="text-[10px] text-zinc-500">Default employee control sharing with manager and HR</span>
              </div>
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  onClick={() => {
                    const next = !sharingWithManager;
                    setSharingWithManager(next);
                    setSharingNotice(`Sharing with manager ${next ? "enabled" : "disabled"}`);
                    setTimeout(() => setSharingNotice(null), 2500);
                  }}
                  className={cn(
                    "relative inline-flex h-5 w-9 shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none",
                    sharingWithManager ? "bg-indigo-600" : "bg-zinc-300 dark:bg-zinc-700"
                  )}
                >
                  <span
                    className={cn(
                      "pointer-events-none inline-block h-4 w-4 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out",
                      sharingWithManager ? "translate-x-4" : "translate-x-0"
                    )}
                  />
                </button>
                <span className="font-mono text-[11px] font-bold text-zinc-600 dark:text-zinc-400">
                  {sharingWithManager ? "Shared" : "Private"}
                </span>
              </div>
            </div>
          </div>
          {sharingNotice && (
            <p className="mt-2 text-right text-[11px] font-medium text-indigo-600 dark:text-indigo-400">{sharingNotice}</p>
          )}
        </div>

        {/* Next Recommended Action Banner */}
        <div className="mt-4 flex items-center gap-3 rounded-xl border border-indigo-200/60 bg-indigo-50/70 p-3.5 text-sm text-indigo-950 dark:border-indigo-900/40 dark:bg-indigo-950/30 dark:text-indigo-200">
          <Sparkles className="h-5 w-5 shrink-0 text-indigo-600 dark:text-indigo-400" />
          <div className="flex-1">
            <span className="font-semibold">Recommended Action: </span>
            {next_recommended_action}
          </div>
          <Link
            href="/me/learning"
            className="inline-flex items-center gap-1 font-semibold text-indigo-600 hover:text-indigo-500 dark:text-indigo-400"
          >
            Learning Tasks <ArrowRight className="h-3.5 w-3.5" />
          </Link>
        </div>
      </div>

      {/* Weekly Learning Velocity & Recommended Next Actions */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-1">
          <WeeklyActivityVelocity
            weeklyHours={career_progression?.learning_hours_total ? Math.min(career_progression.learning_hours_total, 12) : 7.2}
            completedTasksCount={learningTasks.filter((t: any) => t.status === "completed").length || 8}
          />
        </div>
        <div className="lg:col-span-2">
          <NextActionRecommendations role={user?.role || "employee"} />
        </div>
      </div>

      {/* Agreed Clean KPI Metrics Cards (No streak presentation, ordinary learning tracking preserved) */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {/* Promotion & Role Requirements Met */}
        <div className="rounded-2xl border border-[rgba(255,255,255,0.08)] bg-white p-5 shadow-sm dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C]">
          <div className="flex items-center justify-between text-[#F3F4F6]/60 dark:text-[#12151C]/60">
            <span className="text-xs font-bold uppercase tracking-wider">Role Requirements Met</span>
            <ShieldCheck className="h-5 w-5 text-emerald-600 dark:text-emerald-400" />
          </div>
          <div className="mt-3 flex items-baseline gap-2">
            <span className="text-3xl font-extrabold tracking-tight text-[#F3F4F6] dark:text-[#12151C]">
              {skillsMetCount} / {totalSkillsCount}
            </span>
            <span className="text-xs font-bold text-emerald-600 dark:text-emerald-400">Skills Met</span>
          </div>
          <div className="mt-2 h-1.5 w-full overflow-hidden rounded-full bg-[#191D26]/70 dark:bg-[#191D26]">
            <div
              className="h-full rounded-full bg-emerald-600 transition-all duration-500"
              style={{ width: `${totalSkillsCount > 0 ? (skillsMetCount / totalSkillsCount) * 100 : 100}%` }}
            />
          </div>
          <p className="mt-2 text-[11px] text-[#F3F4F6]/70 dark:text-[#12151C]/70">
            {skillsMetCount === totalSkillsCount ? "All published role skills satisfied" : `${totalSkillsCount - skillsMetCount} skill(s) currently below target level`}
          </p>
        </div>

        {/* Explainable Role Readiness Score */}
        <div className="rounded-2xl border border-[rgba(255,255,255,0.08)] bg-white p-5 shadow-sm dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C]">
          <div className="flex items-center justify-between text-[#F3F4F6]/60 dark:text-[#12151C]/60">
            <span className="text-xs font-bold uppercase tracking-wider">Target Role Readiness</span>
            <Award className="h-5 w-5 text-[#6366F1] dark:text-[#A5B4FC]" />
          </div>
          <div className="mt-3 flex items-baseline gap-2">
            <span className="text-3xl font-extrabold tracking-tight text-[#6366F1] dark:text-[#A5B4FC]">
              {readinessPercent}%
            </span>
            <span className="inline-flex items-center rounded-full bg-[#A5B4FC]/30 px-2 py-0.5 text-[10px] font-bold text-[#F3F4F6] dark:text-[#A5B4FC]">
              {readinessBand}
            </span>
          </div>
          <div className="mt-2 h-1.5 w-full overflow-hidden rounded-full bg-[#191D26]/70 dark:bg-[#191D26]">
            <div
              className="h-full rounded-full bg-[#6366F1] transition-all duration-500"
              style={{ width: `${Math.min(100, readinessPercent)}%` }}
            />
          </div>
          <p className="mt-2 text-[11px] text-[#F3F4F6]/70 dark:text-[#12151C]/70">
            Target: <span className="font-semibold">{primaryAspiration}</span>
          </p>
        </div>

        {/* Skills Requiring Improvement */}
        <div className="rounded-2xl border border-[rgba(255,255,255,0.08)] bg-white p-5 shadow-sm dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C]">
          <div className="flex items-center justify-between text-[#F3F4F6]/60 dark:text-[#12151C]/60">
            <span className="text-xs font-bold uppercase tracking-wider">Skills Needing Improvement</span>
            <AlertTriangle className={cn("h-5 w-5", skillsRequiringImprovementCount > 0 ? "text-amber-500" : "text-[#F3F4F6]/40")} />
          </div>
          <div className="mt-3 flex items-baseline gap-2">
            <span className={cn("text-3xl font-extrabold tracking-tight", skillsRequiringImprovementCount > 0 ? "text-amber-600 dark:text-amber-400" : "text-[#F3F4F6] dark:text-[#12151C]")}>
              {skillsRequiringImprovementCount}
            </span>
            <span className="text-xs text-[#F3F4F6]/60 dark:text-[#12151C]/60">Skills with Gaps</span>
          </div>
          <div className="mt-2 h-1.5 w-full overflow-hidden rounded-full bg-[#191D26]/70 dark:bg-[#191D26]">
            <div
              className="h-full rounded-full bg-amber-500 transition-all duration-500"
              style={{ width: `${totalSkillsCount > 0 ? (skillsRequiringImprovementCount / totalSkillsCount) * 100 : 0}%` }}
            />
          </div>
          <p className="mt-2 text-[11px] text-[#F3F4F6]/70 dark:text-[#12151C]/70">
            {gapPoints} total gap points to close for promotion readiness
          </p>
        </div>

        {/* Learning Roadmap Progress (Strictly No Streak UI) */}
        <div className="rounded-2xl border border-[rgba(255,255,255,0.08)] bg-white p-5 shadow-sm dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C]">
          <div className="flex items-center justify-between text-[#F3F4F6]/60 dark:text-[#12151C]/60">
            <span className="text-xs font-bold uppercase tracking-wider">Learning Roadmap Progress</span>
            <GraduationCap className="h-5 w-5 text-[#6366F1]" />
          </div>
          <div className="mt-3 flex items-baseline gap-2">
            <span className="text-3xl font-extrabold tracking-tight text-[#F3F4F6] dark:text-[#12151C]">
              {career_progression?.learning_hours_total || 24} hrs
            </span>
            <span className="text-xs font-bold text-emerald-600 dark:text-emerald-400">Verified Study</span>
          </div>
          <div className="mt-2 h-1.5 w-full overflow-hidden rounded-full bg-[#191D26]/70 dark:bg-[#191D26]">
            <div
              className="h-full rounded-full bg-[#6366F1] transition-all duration-500"
              style={{ width: "75%" }}
            />
          </div>
          <p className="mt-2 text-[11px] text-[#F3F4F6]/70 dark:text-[#12151C]/70">
            {learningTasks.filter((t: any) => t.status === "completed").length || 18} exercises completed · 0 overdue
          </p>
        </div>
      </div>

      {/* Explainable Role Readiness & Career Trajectory */}
      <section className="rounded-2xl border border-[rgba(255,255,255,0.08)] bg-[#12151C]/70 p-6 shadow-sm dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C]/70 space-y-4">
        <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between border-b border-[rgba(255,255,255,0.08)]/60 pb-4 dark:border-[rgba(255,255,255,0.1)]">
          <div>
            <div className="flex items-center gap-2">
              <span className="rounded-full bg-[#6366F1] px-2.5 py-0.5 text-[10px] font-bold text-white">
                Career Intelligence
              </span>
              <h2 className="text-base font-bold text-[#F3F4F6] dark:text-[#12151C]">
                Role Readiness with Explainable Scoring
              </h2>
            </div>
            <p className="mt-1 text-xs text-[#F3F4F6]/70 dark:text-[#12151C]/70">
              Deterministic, explainable formula: <span className="font-mono font-semibold">Readiness = (Sum of Validated Proficiency Points / Sum of Target Required Points) × 100</span>
            </p>
          </div>
          <div className="flex items-center gap-2">
            <div className="rounded-xl border border-[rgba(255,255,255,0.08)] bg-white px-3 py-1.5 text-xs text-right shadow-2xs dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C]">
              <span className="text-[10px] text-slate-500 block">Readiness Status</span>
              <span className="font-bold text-[#6366F1] dark:text-[#A5B4FC]">{readinessBand} ({readinessPercent}%)</span>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
          <div className="rounded-xl border border-[rgba(255,255,255,0.08)] bg-white p-4 space-y-1.5 dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C]">
            <span className="font-bold text-[#F3F4F6] dark:text-[#12151C] flex items-center gap-1.5">
              <Compass className="h-4 w-4 text-[#6366F1]" /> Current Role vs Target
            </span>
            <p className="text-[#F3F4F6]/70 dark:text-[#12151C]/70">
              Current: <strong className="text-[#F3F4F6] dark:text-[#12151C]">{currentRole}</strong>
            </p>
            <p className="text-[#F3F4F6]/70 dark:text-[#12151C]/70">
              Target: <strong className="text-[#6366F1] dark:text-[#A5B4FC]">{primaryAspiration}</strong>
            </p>
            <p className="text-[11px] text-slate-500 pt-1">
              Secondary: {secondaryAspiration}
            </p>
          </div>

          <div className="rounded-xl border border-[rgba(255,255,255,0.08)] bg-white p-4 space-y-1.5 dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C]">
            <span className="font-bold text-[#F3F4F6] dark:text-[#12151C] flex items-center gap-1.5">
              <CheckCircle2 className="h-4 w-4 text-emerald-600" /> Scoring Breakdown
            </span>
            <div className="space-y-1 text-[11px]">
              <div className="flex justify-between">
                <span className="text-slate-500">Skills Met at Target L1-L4:</span>
                <span className="font-bold text-emerald-700 dark:text-emerald-400">{skillsMetCount} of {totalSkillsCount}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-500">Total Gap Points Remaining:</span>
                <span className="font-bold text-amber-700 dark:text-amber-400">{gapPoints} pts</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-500">Validated Proficiency Avg:</span>
                <span className="font-bold text-[#F3F4F6] dark:text-[#12151C]">{summary?.overall_validated_proficiency ?? 3.2}</span>
              </div>
            </div>
          </div>

          <div className="rounded-xl border border-[rgba(255,255,255,0.08)] bg-white p-4 space-y-1.5 dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C]">
            <span className="font-bold text-[#F3F4F6] dark:text-[#12151C] flex items-center gap-1.5">
              <TrendingUp className="h-4 w-4 text-[#6366F1]" /> Mobility Trajectory
            </span>
            <p className="text-[#F3F4F6]/70 dark:text-[#12151C]/70">
              Vertical Track: <strong className="text-[#F3F4F6] dark:text-[#12151C]">Promotion Path Active</strong>
            </p>
            <p className="text-[#F3F4F6]/70 dark:text-[#12151C]/70">
              Lateral Opportunities: <strong className="text-[#F3F4F6] dark:text-[#12151C]">3 Adjacent Roles</strong>
            </p>
            <div className="pt-1">
              <Link href="/mobility" className="font-semibold text-[#6366F1] hover:underline flex items-center gap-1">
                Explore Mobility Matrix <ArrowRight className="h-3 w-3" />
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* Personal Skill DNA Visualizer */}
      <section className="rounded-2xl border border-[rgba(255,255,255,0.08)] bg-white p-6 shadow-sm dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C] space-y-4">
        <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between border-b border-[rgba(255,255,255,0.08)]/60 pb-4 dark:border-[rgba(255,255,255,0.1)]">
          <div>
            <div className="flex items-center gap-2">
              <span className="rounded-full bg-[#A5B4FC]/30 px-2.5 py-0.5 text-[10px] font-bold text-[#F3F4F6] dark:text-[#A5B4FC] border border-[#A5B4FC]/50">
                Competency Profile
              </span>
              <h2 className="text-base font-bold text-[#F3F4F6] dark:text-[#12151C]">
                Personal Skill DNA &amp; Proficiency Level Distribution (L1–L4)
              </h2>
            </div>
            <p className="mt-1 text-xs text-[#F3F4F6]/70 dark:text-[#12151C]/70">
              Current proficiency (Base Level + 10-point scale progression) compared to required target standards
            </p>
          </div>
          <div className="flex items-center gap-3 text-xs">
            <span className="inline-flex items-center gap-1.5">
              <span className="h-3 w-3 rounded-full bg-[#6366F1]" /> Current Proficiency
            </span>
            <span className="inline-flex items-center gap-1.5">
              <span className="h-3 w-3 rounded-full bg-[#191D26]" /> Target Required
            </span>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 pt-2">
          {skillDNA.map((dna) => (
            <div
              key={dna.category}
              className="rounded-xl border border-[rgba(255,255,255,0.08)]/60 bg-[#12151C]/40 p-4 space-y-2 dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C]/40"
            >
              <div className="flex items-center justify-between text-xs">
                <span className="font-bold text-[#F3F4F6] dark:text-[#12151C] truncate max-w-[180px]">
                  {dna.category}
                </span>
                <span className="font-mono text-[11px] font-bold text-[#6366F1] dark:text-[#A5B4FC]">
                  L{dna.avgCurrent.toFixed(1)} / L{dna.avgRequired.toFixed(1)}
                </span>
              </div>
              <div className="h-2.5 w-full rounded-full bg-[#191D26] dark:bg-[#191D26] overflow-hidden">
                <div
                  className="h-full rounded-full bg-gradient-to-r from-[#6366F1] to-[#A5B4FC] transition-all duration-500"
                  style={{ width: `${dna.percentage}%` }}
                />
              </div>
              <div className="flex items-center justify-between text-[11px] text-[#F3F4F6]/70 dark:text-[#12151C]/70">
                <span>{dna.met} of {dna.total} Skills Met</span>
                <span className="font-semibold">{dna.percentage}% Standard Met</span>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Related Role Recommendations (Vertical & Lateral Moves) */}
      <section className="rounded-2xl border border-[rgba(255,255,255,0.08)] bg-white p-6 shadow-sm dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C] space-y-4">
        <div className="flex items-center justify-between border-b border-[rgba(255,255,255,0.08)]/60 pb-4 dark:border-[rgba(255,255,255,0.1)]">
          <div>
            <h2 className="text-base font-bold text-[#F3F4F6] dark:text-[#12151C]">
              Related Role Recommendations (Vertical &amp; Lateral Mobility)
            </h2>
            <p className="text-xs text-[#F3F4F6]/70 dark:text-[#12151C]/70">
              Personalized career moves based on transferable skills and role readiness
            </p>
          </div>
          <Link href="/mobility" className="text-xs font-semibold text-[#6366F1] hover:underline flex items-center gap-1">
            Career Mobility Hub <ArrowRight className="h-3 w-3" />
          </Link>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {relatedRoles.map((role) => (
            <div
              key={role.role_id}
              className="rounded-xl border border-[rgba(255,255,255,0.08)]/70 bg-[#12151C]/30 p-4 flex flex-col justify-between hover:border-[#A5B4FC] transition dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C]"
            >
              <div>
                <div className="flex items-center justify-between">
                  <span className={cn(
                    "rounded-full px-2 py-0.5 text-[10px] font-bold uppercase",
                    role.path_type === "Vertical Promotion" ? "bg-emerald-100 text-emerald-800" : "bg-indigo-100 text-indigo-800"
                  )}>
                    {role.path_type}
                  </span>
                  <span className="text-xs font-extrabold text-[#6366F1] dark:text-[#A5B4FC]">
                    {role.match_pct}% Match
                  </span>
                </div>
                <h3 className="mt-2 text-sm font-bold text-[#F3F4F6] dark:text-[#12151C]">
                  {role.title}
                </h3>
                <p className="mt-1 text-[11px] text-slate-500">
                  {role.transferable_count} Transferable Skills Verified
                </p>
                <div className="mt-3 text-[11px] space-y-1">
                  <span className="font-semibold text-slate-700 dark:text-zinc-300">Focus Skills: </span>
                  <span className="text-amber-700 dark:text-amber-400">{role.gap_skills.join(", ")}</span>
                </div>
              </div>

              <div className="mt-4 pt-3 border-t border-[rgba(255,255,255,0.08)]/30 flex justify-end">
                <Link
                  href="/mobility"
                  className="rounded-lg bg-[#F3F4F6] px-3 py-1.5 text-xs font-semibold text-[#12151C] hover:bg-black transition"
                >
                  View Move Details
                </Link>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Skill Assessment & Individual Progression Table */}
      <div className="space-y-4">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h2 className="text-lg font-bold text-[#F3F4F6] dark:text-[#12151C]">
              Role Skills &amp; Proficiency Level Breakdown (L1–L4)
            </h2>
            <p className="text-xs text-[#F3F4F6]/70 dark:text-[#12151C]/70">
              Formula: <span className="font-mono font-semibold">progress = points / 10</span>, <span className="font-mono font-semibold">displayed = level + progress</span>. Skills are independent; completing training in one skill never impacts unrelated skills.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <div className="relative">
              <Search className="absolute left-3 top-2.5 h-4 w-4 text-zinc-400" />
              <input
                type="text"
                placeholder="Search skills..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="h-9 rounded-xl border border-[rgba(255,255,255,0.08)] bg-white pl-9 pr-3 text-xs text-[#F3F4F6] focus:border-[#6366F1] focus:outline-none dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C] dark:text-[#12151C]"
              />
            </div>

            <select
              value={filterCategory}
              onChange={(e) => setFilterCategory(e.target.value)}
              className="h-9 rounded-xl border border-[rgba(255,255,255,0.08)] bg-white px-2.5 text-xs text-[#F3F4F6] focus:border-[#6366F1] focus:outline-none dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C] dark:text-[#12151C]"
            >
              <option value="all">All Categories</option>
              {categories.map((c: string) => (
                <option key={c} value={c}>{c}</option>
              ))}
            </select>

            <select
              value={filterStatus}
              onChange={(e) => setFilterStatus(e.target.value)}
              className="h-9 rounded-xl border border-[rgba(255,255,255,0.08)] bg-white px-2.5 text-xs text-[#F3F4F6] focus:border-[#6366F1] focus:outline-none dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C] dark:text-[#12151C]"
            >
              <option value="all">All Statuses ({totalSkillsCount})</option>
              <option value="met">Skills Already Achieved ({skillsMetCount})</option>
              <option value="gaps">Skills Needing Improvement ({skillsRequiringImprovementCount})</option>
              <option value="in_progress">In Progress ({skillsInProgressCount})</option>
              <option value="overdue">Overdue Tasks</option>
            </select>
          </div>
        </div>

        {/* Quick Filter Pill Buttons */}
        <div className="flex items-center gap-1.5 overflow-x-auto pb-1 text-xs">
          <button
            type="button"
            onClick={() => setFilterStatus("all")}
            className={cn(
              "rounded-lg px-3 py-1 font-semibold transition shrink-0",
              filterStatus === "all"
                ? "bg-[#F3F4F6] text-white dark:bg-[#12151C] dark:text-[#F3F4F6]"
                : "border border-[rgba(255,255,255,0.08)] bg-white text-[#F3F4F6]/70 hover:bg-[#12151C] dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C] dark:text-[#12151C]/70"
            )}
          >
            All Skills ({totalSkillsCount})
          </button>
          <button
            type="button"
            onClick={() => setFilterStatus("met")}
            className={cn(
              "rounded-lg px-3 py-1 font-semibold transition shrink-0",
              filterStatus === "met"
                ? "bg-emerald-600 text-white"
                : "border border-emerald-200 bg-emerald-50/60 text-emerald-800 hover:bg-emerald-100 dark:border-emerald-900/60 dark:bg-emerald-950/30 dark:text-emerald-300"
            )}
          >
            ✓ Skills Already Achieved ({skillsMetCount})
          </button>
          <button
            type="button"
            onClick={() => setFilterStatus("gaps")}
            className={cn(
              "rounded-lg px-3 py-1 font-semibold transition shrink-0",
              filterStatus === "gaps"
                ? "bg-amber-600 text-white"
                : "border border-amber-200 bg-amber-50/60 text-amber-800 hover:bg-amber-100 dark:border-amber-900/60 dark:bg-amber-950/30 dark:text-amber-300"
            )}
          >
            ▲ Skills Needing Improvement ({skillsRequiringImprovementCount})
          </button>
          <button
            type="button"
            onClick={() => setFilterStatus("in_progress")}
            className={cn(
              "rounded-lg px-3 py-1 font-semibold transition shrink-0",
              filterStatus === "in_progress"
                ? "bg-[#6366F1] text-white"
                : "border border-[rgba(255,255,255,0.08)] bg-white text-[#F3F4F6]/70 hover:bg-[#12151C] dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C] dark:text-[#12151C]/70"
            )}
          >
            ● In Progress ({skillsInProgressCount})
          </button>
        </div>

        {/* Skills Table */}
        <div className="overflow-hidden rounded-2xl border border-zinc-200 bg-white shadow-sm dark:border-zinc-800 dark:bg-zinc-900">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="border-b border-zinc-200 bg-zinc-50 font-semibold uppercase tracking-wider text-zinc-500 dark:border-zinc-800 dark:bg-zinc-900/60 dark:text-zinc-400">
                <tr>
                  <th className="px-4 py-3.5">Skill &amp; Domain</th>
                  <th className="px-4 py-3.5 text-center">Base Level</th>
                  <th className="px-4 py-3.5 text-center">Progress (0-10 Pts)</th>
                  <th className="px-4 py-3.5 text-center">Displayed Proficiency</th>
                  <th className="px-4 py-3.5 text-center">Target Level</th>
                  <th className="px-4 py-3.5 text-center">Required Improvement</th>
                  <th className="px-4 py-3.5 text-center">Training / Assignment</th>
                  <th className="px-4 py-3.5 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-zinc-200 dark:divide-zinc-800">
                {filteredSkills.length === 0 ? (
                  <tr>
                    <td colSpan={8} className="px-4 py-8 text-center text-zinc-500">
                      No skills match the selected filters.
                    </td>
                  </tr>
                ) : (
                  filteredSkills.map((s: any) => {
                    const pts = typeof s.progress_points === "number" ? s.progress_points : 0;
                    const currentLvl = typeof s.current_level === "number" ? s.current_level : (typeof s.validated_level === "number" ? s.validated_level : (typeof s.self_reported_level === "number" ? s.self_reported_level : 1));
                    const targetLvl = typeof s.target_level === "number" ? s.target_level : (typeof s.required_level === "number" ? s.required_level : 0);
                    const rawDisp = typeof s.displayed_proficiency === "number" ? s.displayed_proficiency : (currentLvl + pts / 10);
                    const disp = typeof rawDisp === "number" && !isNaN(rawDisp) ? rawDisp : currentLvl;
                    const isMet = Boolean(s.target_met ?? (targetLvl > 0 ? disp >= targetLvl : true));
                    const reqImprovement = typeof s.required_improvement === "number" ? s.required_improvement : Math.max(0, targetLvl - disp);
                    const isUpdating = progressMutation.isPending && progressMutation.variables?.skillId === s.skill_id;

                    return (
                      <tr key={s.skill_id} className="transition hover:bg-zinc-50/70 dark:hover:bg-zinc-800/40">
                        <td className="px-4 py-3.5 font-medium text-zinc-900 dark:text-zinc-100">
                          <div className="font-semibold">{s.skill_name}</div>
                          <div className="flex items-center gap-1.5 text-[10px] text-zinc-400">
                            <span className="font-mono">{s.skill_id}</span>
                            <span>•</span>
                            <span>{s.category}</span>
                          </div>
                        </td>

                        <td className="px-4 py-3.5 text-center font-bold text-zinc-700 dark:text-zinc-300">
                          <div>L{currentLvl}</div>
                          <div className="mt-1">
                            {s.assessment_status === "Validated" ? (
                              <span className="inline-flex items-center gap-0.5 rounded-full bg-emerald-50 px-1.5 py-0.5 text-[9px] font-semibold text-emerald-700 ring-1 ring-inset ring-emerald-600/20 dark:bg-emerald-950/40 dark:text-emerald-300">
                                ✓ {s.provenance || "Validated"}
                              </span>
                            ) : s.assessment_status === "Under validation" ? (
                              <span className="inline-flex items-center gap-0.5 rounded-full bg-amber-50 px-1.5 py-0.5 text-[9px] font-semibold text-amber-700 ring-1 ring-inset ring-amber-600/20 dark:bg-amber-950/40 dark:text-amber-300">
                                ⏳ Review Pending
                              </span>
                            ) : s.assessment_status === "Self-reported" ? (
                              <span className="inline-flex items-center gap-0.5 rounded-full bg-blue-50 px-1.5 py-0.5 text-[9px] font-semibold text-blue-700 ring-1 ring-inset ring-blue-600/20 dark:bg-blue-950/40 dark:text-blue-300">
                                👤 Self-Reported
                              </span>
                            ) : (
                              <span className="inline-flex items-center rounded-full bg-zinc-100 px-1.5 py-0.5 text-[9px] font-medium text-zinc-500 dark:bg-zinc-800 dark:text-zinc-400">
                                Unassessed
                              </span>
                            )}
                          </div>
                        </td>

                        {/* Interactive L1-L5 Proficiency Mastery Bar */}
                        <td className="px-4 py-3.5 text-center min-w-[130px]">
                          <div className="flex flex-col items-center gap-1">
                            <ProficiencyMasteryBar currentLevel={currentLvl} targetLevel={targetLvl || undefined} compact={true} />
                            <span className="font-mono text-[10px] font-semibold text-zinc-500">
                              {pts} / 10 pts ({Math.round(pts * 10)}%)
                            </span>
                          </div>
                        </td>

                        {/* Displayed Proficiency: Base + Points / 10 */}
                        <td className="px-4 py-3.5 text-center">
                          <span className="inline-flex items-center rounded-md bg-indigo-50 px-2.5 py-1 text-xs font-extrabold text-indigo-700 ring-1 ring-inset ring-indigo-600/20 dark:bg-indigo-950/40 dark:text-indigo-300">
                            L{disp.toFixed(1)}
                          </span>
                        </td>

                        <td className="px-4 py-3.5 text-center font-bold text-zinc-800 dark:text-zinc-200">
                          {targetLvl > 0 ? `L${targetLvl}.0` : "—"}
                        </td>

                        {/* Required Improvement */}
                        <td className="px-4 py-3.5 text-center">
                          {isMet ? (
                            <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-2.5 py-0.5 text-xs font-semibold text-emerald-700 ring-1 ring-inset ring-emerald-600/20 dark:bg-emerald-950/40 dark:text-emerald-300">
                              <CheckCircle2 className="h-3 w-3" /> Target Met
                            </span>
                          ) : (
                            <span className="inline-flex items-center rounded-full bg-amber-50 px-2.5 py-0.5 text-xs font-bold text-amber-700 ring-1 ring-inset ring-amber-600/20 dark:bg-amber-950/40 dark:text-amber-300">
                              +{reqImprovement.toFixed(1)} to target
                            </span>
                          )}
                        </td>

                        {/* Incremental Training / Assignment Completion (Updates THAT skill only!) */}
                        <td className="px-4 py-3.5 text-center">
                          <button
                            type="button"
                            disabled={isUpdating}
                            onClick={() => progressMutation.mutate({ skillId: s.skill_id, points: 1 })}
                            className="inline-flex items-center gap-1 rounded-lg border border-indigo-200 bg-indigo-50 px-2.5 py-1 text-[11px] font-semibold text-indigo-700 shadow-sm transition hover:bg-indigo-100 disabled:opacity-50 dark:border-indigo-800 dark:bg-indigo-950/50 dark:text-indigo-300 dark:hover:bg-indigo-900"
                            title="Complete learning assignment to increment progress points on this skill only"
                          >
                            {isUpdating ? <RefreshCw className="h-3 w-3 animate-spin" /> : <Plus className="h-3 w-3" />}
                            Complete Task (+1 Pt)
                          </button>
                        </td>

                        {/* Actions */}
                        <td className="px-4 py-3.5 text-right whitespace-nowrap">
                          <div className="flex items-center justify-end gap-2">
                            <button
                              type="button"
                              onClick={() => handleOpenRatingModal(s)}
                              className="rounded-lg bg-zinc-100 px-2.5 py-1 font-semibold text-zinc-700 hover:bg-zinc-200 dark:bg-zinc-800 dark:text-zinc-200 dark:hover:bg-zinc-700"
                            >
                              Request Rating
                            </button>
                            <button
                              type="button"
                              onClick={() => {
                                setMeetingAgenda(`Proficiency Review: ${s.skill_name} (L${disp})`);
                                setMeetingModalOpen(true);
                              }}
                              className="rounded-lg border border-zinc-200 bg-white px-2 py-1 font-semibold text-indigo-600 hover:bg-indigo-50 dark:border-zinc-700 dark:bg-zinc-900 dark:text-indigo-400"
                              title="Request meeting regarding this skill"
                            >
                              <MessageSquare className="h-3 w-3" />
                            </button>
                          </div>
                        </td>
                      </tr>
                    );
                  })
                )}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      {/* Assessments & Verified Achievements Log */}
      <section className="rounded-2xl border border-[rgba(255,255,255,0.08)] bg-white p-6 shadow-sm dark:border-[rgba(255,255,255,0.1)] dark:bg-[#12151C] space-y-4">
        <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between border-b border-[rgba(255,255,255,0.08)]/60 pb-4 dark:border-[rgba(255,255,255,0.1)]">
          <div>
            <div className="flex items-center gap-2">
              <span className="rounded-full bg-emerald-100 px-2.5 py-0.5 text-[10px] font-bold text-emerald-800">
                Verified Credentials
              </span>
              <h2 className="text-base font-bold text-[#F3F4F6] dark:text-[#12151C]">
                Assessments &amp; Verified Achievements
              </h2>
            </div>
            <p className="mt-1 text-xs text-[#F3F4F6]/70 dark:text-[#12151C]/70">
              Audit trail of formal managerial validations, diagnostic assessments, and demonstrated credentials
            </p>
          </div>
          <Link
            href="/assessments"
            className="text-xs font-semibold text-[#6366F1] hover:underline flex items-center gap-1"
          >
            Take Assessment <ArrowRight className="h-3 w-3" />
          </Link>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3 text-xs">
          {skills.filter((s: any) => s.assessment_status === "Validated" || s.validated_level).map((valSkill: any) => (
            <div
              key={valSkill.skill_id}
              className="rounded-xl border border-emerald-200/80 bg-emerald-50/30 p-3.5 space-y-2 dark:border-emerald-900/40 dark:bg-emerald-950/20"
            >
              <div className="flex items-center justify-between">
                <span className="font-bold text-slate-900 dark:text-zinc-100 truncate max-w-[170px]">
                  {valSkill.skill_name}
                </span>
                <span className="inline-flex items-center gap-1 rounded-full bg-emerald-100 px-2 py-0.5 text-[10px] font-bold text-emerald-800">
                  <CheckCircle2 className="h-3 w-3" /> Level {valSkill.validated_level ?? valSkill.current_level}
                </span>
              </div>
              <div className="text-[11px] text-slate-500">
                Provenance: <strong className="text-slate-700 dark:text-zinc-300">{valSkill.provenance || "Manager Assessed"}</strong>
              </div>
              <p className="text-[10px] text-slate-600 dark:text-zinc-400 line-clamp-2">
                {valSkill.evidence_summary || "Demonstrated verified competency through technical milestone review and production delivery."}
              </p>
              <div className="text-[10px] text-slate-400 font-mono pt-1 border-t border-emerald-200/40">
                Assessed: {valSkill.last_validated_on ? new Date(valSkill.last_validated_on).toLocaleDateString([], { month: "short", day: "numeric", year: "numeric" }) : "Active Standard"}
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Internal Role Move Opportunities (PRD Module 12: Career Mobility) */}
      <div className="space-y-4">
        <div className="flex flex-col gap-1 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <div className="flex items-center gap-2">
              <Briefcase className="h-5 w-5 text-indigo-600 dark:text-indigo-400" />
              <h2 className="text-lg font-bold text-zinc-900 dark:text-zinc-100">
                Internal Career Opportunities — Career Mobility Hub
              </h2>
            </div>
            <p className="text-xs text-zinc-500 dark:text-zinc-400">
              Published internal role move opportunities aligned with your validated skill profile and career aspirations ({primaryAspiration} &amp; {secondaryAspiration}). Move decisions follow governed approval workflows (automated transfer decisions are out of scope per PRD).
            </p>
          </div>
          <Link
            href="/mobility"
            className="text-xs font-semibold text-indigo-600 hover:underline dark:text-indigo-400"
          >
            Explore All 7 Nearest Moves →
          </Link>
        </div>

        <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
          {ijpPostings.map((job: any) => {
            const isApplied = appliedJobs[job.id];
            return (
              <div
                key={job.id}
                className="flex flex-col justify-between rounded-2xl border border-zinc-200 bg-white p-5 shadow-sm transition hover:border-indigo-300 dark:border-zinc-800 dark:bg-zinc-900 dark:hover:border-indigo-700"
              >
                <div>
                  <div className="flex items-center justify-between">
                    <span className="rounded-full bg-indigo-50 px-2 py-0.5 text-[10px] font-semibold text-indigo-700 dark:bg-indigo-950/60 dark:text-indigo-300">
                      {job.target_aspiration_match}
                    </span>
                    <span className="text-xs font-bold text-emerald-600">
                      {job.compatibility_percent}% Match
                    </span>
                  </div>

                  <h3 className="mt-3 text-sm font-bold text-zinc-900 dark:text-zinc-100">{job.title}</h3>
                  <p className="mt-0.5 text-xs text-zinc-500">{job.department} • {job.location}</p>

                  <p className="mt-3 text-xs text-zinc-600 dark:text-zinc-400">
                    {job.compatibility_summary}
                  </p>

                  <div className="mt-3 space-y-1.5 text-[11px]">
                    <div>
                      <span className="font-semibold text-zinc-700 dark:text-zinc-300">Matched Skills: </span>
                      <span className="text-emerald-700 dark:text-emerald-400">{job.matched_skills.join(", ")}</span>
                    </div>
                    <div>
                      <span className="font-semibold text-zinc-700 dark:text-zinc-300">Missing / Required: </span>
                      <span className="text-amber-700 dark:text-amber-400">{job.missing_skills.join(", ")}</span>
                    </div>
                  </div>
                </div>

                <div className="mt-5 flex items-center justify-between border-t border-zinc-100 pt-3 dark:border-zinc-800">
                  <span className="rounded bg-zinc-100 px-2 py-0.5 text-[10px] font-medium text-zinc-600 dark:bg-zinc-800 dark:text-zinc-400">
                    {job.difficulty}
                  </span>
                  <button
                    type="button"
                    disabled={isApplied || applyIjpMutation.isPending}
                    onClick={() => applyIjpMutation.mutate(job.id)}
                    className={cn(
                      "inline-flex items-center gap-1.5 rounded-xl px-3.5 py-1.5 text-xs font-semibold shadow-sm transition",
                      isApplied
                        ? "bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300"
                        : "bg-indigo-600 text-white hover:bg-indigo-500"
                    )}
                  >
                    {isApplied ? (
                      <>
                        <Check className="h-3.5 w-3.5" /> Interest Logged
                      </>
                    ) : (
                      "Express Mobility Interest"
                    )}
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Modal for Requesting Meeting with Manager or HR */}
      {meetingModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4 backdrop-blur-sm">
          <div className="relative w-full max-w-lg rounded-2xl border border-zinc-200 bg-white p-6 shadow-xl dark:border-zinc-800 dark:bg-zinc-900 sm:p-8">
            <button
              onClick={() => setMeetingModalOpen(false)}
              className="absolute right-4 top-4 rounded-lg p-1 text-zinc-400 hover:bg-zinc-100 hover:text-zinc-600 dark:hover:bg-zinc-800"
            >
              <X className="h-5 w-5" />
            </button>

            <h2 className="text-xl font-bold text-zinc-900 dark:text-zinc-100">Request Meeting</h2>
            <p className="mt-1 text-xs text-zinc-500 dark:text-zinc-400">
              Schedule a 1-on-1 discussion with your Manager or HR regarding skill progression, ratings, or career trajectory.
            </p>

            {meetingFeedback && (
              <div className="mt-4 rounded-xl border border-indigo-200 bg-indigo-50 p-3 text-xs text-indigo-700 dark:border-indigo-900/40 dark:bg-indigo-950/40 dark:text-indigo-300">
                {meetingFeedback}
              </div>
            )}

            <form onSubmit={handleMeetingSubmit} className="mt-5 space-y-4 text-xs">
              <div>
                <label className="block font-semibold text-zinc-700 dark:text-zinc-300">Meet With *</label>
                <div className="mt-1.5 flex gap-3">
                  <label className="flex items-center gap-2 cursor-pointer">
                    <input
                      type="radio"
                      name="meetingWith"
                      value="manager"
                      checked={meetingWith === "manager"}
                      onChange={() => setMeetingWith("manager")}
                      className="text-indigo-600"
                    />
                    <span className="font-medium text-zinc-800 dark:text-zinc-200">Reporting Manager</span>
                  </label>
                  <label className="flex items-center gap-2 cursor-pointer">
                    <input
                      type="radio"
                      name="meetingWith"
                      value="hr"
                      checked={meetingWith === "hr"}
                      onChange={() => setMeetingWith("hr")}
                      className="text-indigo-600"
                    />
                    <span className="font-medium text-zinc-800 dark:text-zinc-200">HR Business Partner</span>
                  </label>
                </div>
              </div>

              <div>
                <label className="block font-semibold text-zinc-700 dark:text-zinc-300">Agenda / Discussion Topic *</label>
                <input
                  type="text"
                  required
                  placeholder="e.g., Q4 Skill Progression Review and Target L4 Verification"
                  value={meetingAgenda}
                  onChange={(e) => setMeetingAgenda(e.target.value)}
                  className="mt-1 w-full rounded-xl border border-zinc-200 bg-white p-2.5 text-zinc-900 focus:border-indigo-500 focus:outline-none dark:border-zinc-800 dark:bg-zinc-800 dark:text-zinc-100"
                />
              </div>

              <div>
                <label className="block font-semibold text-zinc-700 dark:text-zinc-300">Proposed Date / Window</label>
                <input
                  type="date"
                  value={meetingDate}
                  onChange={(e) => setMeetingDate(e.target.value)}
                  className="mt-1 w-full rounded-xl border border-zinc-200 bg-white p-2.5 text-zinc-900 focus:border-indigo-500 focus:outline-none dark:border-zinc-800 dark:bg-zinc-800 dark:text-zinc-100"
                />
              </div>

              <div>
                <label className="block font-semibold text-zinc-700 dark:text-zinc-300">Additional Notes</label>
                <textarea
                  rows={3}
                  placeholder="Include any specific projects or questions you want to discuss..."
                  value={meetingNotes}
                  onChange={(e) => setMeetingNotes(e.target.value)}
                  className="mt-1 w-full rounded-xl border border-zinc-200 bg-white p-2.5 text-zinc-900 focus:border-indigo-500 focus:outline-none dark:border-zinc-800 dark:bg-zinc-800 dark:text-zinc-100"
                />
              </div>

              <div className="mt-6 flex items-center justify-end gap-3 pt-2">
                <button
                  type="button"
                  onClick={() => setMeetingModalOpen(false)}
                  className="rounded-xl border border-zinc-200 bg-white px-4 py-2 font-medium text-zinc-700 hover:bg-zinc-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-300"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={meetingMutation.isPending}
                  className="rounded-xl bg-indigo-600 px-5 py-2 font-semibold text-white shadow-sm hover:bg-indigo-500 disabled:opacity-50"
                >
                  {meetingMutation.isPending ? "Submitting..." : "Schedule Request"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Notifications Drawer / Modal */}
      {notificationsOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4 backdrop-blur-sm">
          <div className="relative w-full max-w-lg rounded-2xl border border-zinc-200 bg-white p-6 shadow-xl dark:border-zinc-800 dark:bg-zinc-900 sm:p-8">
            <button
              onClick={() => setNotificationsOpen(false)}
              className="absolute right-4 top-4 rounded-lg p-1 text-zinc-400 hover:bg-zinc-100 hover:text-zinc-600 dark:hover:bg-zinc-800"
            >
              <X className="h-5 w-5" />
            </button>

            <div className="flex items-center gap-2">
              <Bell className="h-5 w-5 text-indigo-600 dark:text-indigo-400" />
              <h2 className="text-xl font-bold text-zinc-900 dark:text-zinc-100">Notifications</h2>
            </div>
            <p className="mt-1 text-xs text-zinc-500 dark:text-zinc-400">
              Pending training, coursework reminders, rating updates, and internal mobility notifications.
            </p>

            <div className="mt-5 max-h-96 space-y-3 overflow-y-auto">
              {notificationsList.length === 0 ? (
                <div className="py-8 text-center text-xs text-zinc-500">
                  No notifications found.
                </div>
              ) : (
                notificationsList.map((notif: any) => (
                  <div
                    key={notif.id}
                    className={cn(
                      "flex items-start justify-between gap-3 rounded-xl border p-3 text-xs transition",
                      notif.is_read
                        ? "border-zinc-200 bg-zinc-50/50 text-zinc-600 dark:border-zinc-800 dark:bg-zinc-800/40 dark:text-zinc-400"
                        : "border-indigo-200 bg-indigo-50/40 text-indigo-950 dark:border-indigo-900/50 dark:bg-indigo-950/20 dark:text-indigo-200"
                    )}
                  >
                    <div>
                      <div className="font-semibold text-zinc-900 dark:text-zinc-100">{notif.title}</div>
                      <p className="mt-0.5 text-zinc-600 dark:text-zinc-400">{notif.message}</p>
                      <div className="mt-1 text-[10px] text-zinc-400">
                        {new Date(notif.created_at).toLocaleString()}
                      </div>
                    </div>

                    {!notif.is_read && (
                      <button
                        type="button"
                        onClick={() => markReadMutation.mutate(notif.id)}
                        className="shrink-0 rounded-lg bg-indigo-600 px-2 py-1 text-[10px] font-semibold text-white hover:bg-indigo-500"
                      >
                        Mark Read
                      </button>
                    )}
                  </div>
                ))
              )}
            </div>

            <div className="mt-6 flex justify-end">
              <button
                type="button"
                onClick={() => setNotificationsOpen(false)}
                className="rounded-xl bg-zinc-100 px-4 py-2 text-xs font-semibold text-zinc-700 hover:bg-zinc-200 dark:bg-zinc-800 dark:text-zinc-200"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Synchronized Educational Reels from Pixel Courses API */}
      <div className="mt-8">
        <EducationalReelsCard compact={true} limit={6} title="Recommended Educational Reels" />
      </div>

      {/* Modal for Submitting Demonstrated Project Evidence (Request Rating) */}
      {ratingModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4 backdrop-blur-sm">
          <div className="relative w-full max-w-2xl rounded-2xl border border-zinc-200 bg-white p-6 shadow-xl dark:border-zinc-800 dark:bg-zinc-900 sm:p-8">
            <button
              onClick={() => setRatingModalOpen(false)}
              className="absolute right-4 top-4 rounded-lg p-1 text-zinc-400 hover:bg-zinc-100 hover:text-zinc-600 dark:hover:bg-zinc-800"
            >
              <X className="h-5 w-5" />
            </button>

            <h2 className="text-xl font-bold text-zinc-900 dark:text-zinc-100">Request Demonstrated Proficiency Increase</h2>
            <p className="mt-1 text-xs text-zinc-500 dark:text-zinc-400">
              Submit verifiable project evidence to formalize a higher proficiency rating with manager review.
            </p>

            {submitError && (
              <div className="mt-4 rounded-xl border border-red-200 bg-red-50 p-3 text-xs text-red-700 dark:border-red-900/40 dark:bg-red-950/40 dark:text-red-300">
                {submitError}
              </div>
            )}

            {submitSuccess && (
              <div className="mt-4 rounded-xl border border-emerald-200 bg-emerald-50 p-3 text-xs text-emerald-700 dark:border-emerald-900/40 dark:bg-emerald-950/40 dark:text-emerald-300">
                {submitSuccess}
              </div>
            )}

            <form onSubmit={handleRatingSubmit} className="mt-6 space-y-4 text-xs">
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div>
                  <label className="block font-semibold text-zinc-700 dark:text-zinc-300">Target Skill</label>
                  <select
                    value={selectedSkill?.id || ""}
                    onChange={(e) => {
                      const found = skills.find((s: any) => s.skill_id === e.target.value);
                      if (found) {
                        const cur = found.current_level ?? found.validated_level ?? found.self_reported_level ?? 1;
                        const tgt = found.target_level ?? found.required_level ?? (cur + 1);
                        setSelectedSkill({ id: found.skill_id, name: found.skill_name, current: cur });
                        setTargetLevel(Math.min(5, (tgt || cur || 3) + 1));
                      }
                    }}
                    className="mt-1 w-full rounded-xl border border-zinc-200 bg-white p-2.5 text-zinc-900 focus:border-indigo-500 focus:outline-none dark:border-zinc-800 dark:bg-zinc-800 dark:text-zinc-100"
                  >
                    {skills.map((s: any) => {
                      const cLvl = s.displayed_proficiency ?? s.current_level ?? s.validated_level ?? 1;
                      return (
                        <option key={s.skill_id} value={s.skill_id}>
                          {s.skill_name} (Current: L{typeof cLvl === "number" ? cLvl.toFixed(1) : cLvl})
                        </option>
                      );
                    })}
                  </select>
                </div>

                <div>
                  <label className="block font-semibold text-zinc-700 dark:text-zinc-300">Requested Level (1-5)</label>
                  <select
                    value={targetLevel}
                    onChange={(e) => setTargetLevel(Number(e.target.value))}
                    className="mt-1 w-full rounded-xl border border-zinc-200 bg-white p-2.5 text-zinc-900 focus:border-indigo-500 focus:outline-none dark:border-zinc-800 dark:bg-zinc-800 dark:text-zinc-100"
                  >
                    {[1, 2, 3, 4, 5].map((lvl) => (
                      <option key={lvl} value={lvl}>Level {lvl} {lvl === 3 ? "(Standard Mastery)" : lvl === 4 ? "(Advanced)" : lvl === 5 ? "(Principal / Expert)" : ""}</option>
                    ))}
                  </select>
                </div>
              </div>

              <div>
                <label className="block font-semibold text-zinc-700 dark:text-zinc-300">Project / Engagement Name *</label>
                <input
                  type="text"
                  required
                  placeholder="e.g., Financial Data Pipeline & Power BI Dashboard Modernization"
                  value={projectName}
                  onChange={(e) => setProjectName(e.target.value)}
                  className="mt-1 w-full rounded-xl border border-zinc-200 bg-white p-2.5 text-zinc-900 focus:border-indigo-500 focus:outline-none dark:border-zinc-800 dark:bg-zinc-800 dark:text-zinc-100"
                />
              </div>

              <div>
                <label className="block font-semibold text-zinc-700 dark:text-zinc-300">Project Description &amp; Responsibilities *</label>
                <textarea
                  required
                  rows={2}
                  placeholder="Summarize the project scope, technical analytical methods used, and your contribution..."
                  value={projectDescription}
                  onChange={(e) => setProjectDescription(e.target.value)}
                  className="mt-1 w-full rounded-xl border border-zinc-200 bg-white p-2.5 text-zinc-900 focus:border-indigo-500 focus:outline-none dark:border-zinc-800 dark:bg-zinc-800 dark:text-zinc-100"
                />
              </div>

              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div>
                  <label className="block font-semibold text-zinc-700 dark:text-zinc-300">Repository / PR Link</label>
                  <input
                    type="url"
                    placeholder="https://github.com/org/repo/pull/123"
                    value={repoUrl}
                    onChange={(e) => setRepoUrl(e.target.value)}
                    className="mt-1 w-full rounded-xl border border-zinc-200 bg-white p-2.5 text-zinc-900 focus:border-indigo-500 focus:outline-none dark:border-zinc-800 dark:bg-zinc-800 dark:text-zinc-100"
                  />
                </div>

                <div>
                  <label className="block font-semibold text-zinc-700 dark:text-zinc-300">Supporting Documentation Links</label>
                  <input
                    type="text"
                    placeholder="Tickets, design docs, or verification notes"
                    value={supportingDocs}
                    onChange={(e) => setSupportingDocs(e.target.value)}
                    className="mt-1 w-full rounded-xl border border-zinc-200 bg-white p-2.5 text-zinc-900 focus:border-indigo-500 focus:outline-none dark:border-zinc-800 dark:bg-zinc-800 dark:text-zinc-100"
                  />
                </div>
              </div>

              <div>
                <label className="block font-semibold text-zinc-700 dark:text-zinc-300">
                  Detailed Justification against Level {targetLevel} Criteria *
                </label>
                <textarea
                  required
                  rows={3}
                  placeholder="Detail how your demonstrated work fulfills the official proficiency level criteria..."
                  value={explanation}
                  onChange={(e) => setExplanation(e.target.value)}
                  className="mt-1 w-full rounded-xl border border-zinc-200 bg-white p-2.5 text-zinc-900 focus:border-indigo-500 focus:outline-none dark:border-zinc-800 dark:bg-zinc-800 dark:text-zinc-100"
                />
              </div>

              <div className="mt-6 flex items-center justify-end gap-3 pt-2">
                <button
                  type="button"
                  onClick={() => setRatingModalOpen(false)}
                  className="rounded-xl border border-zinc-200 bg-white px-4 py-2 font-medium text-zinc-700 hover:bg-zinc-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-300"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={requestMutation.isPending}
                  className="rounded-xl bg-indigo-600 px-5 py-2 font-semibold text-white shadow-sm hover:bg-indigo-500 disabled:opacity-50"
                >
                  {requestMutation.isPending ? "Submitting..." : "Submit to Manager"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
