"use client";

import React, { Suspense, useState, useEffect } from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useAuth } from "@/lib/auth-context";
import { api, getAuthToken, API_BASE } from "@/lib/api";
import { useQuery } from "@tanstack/react-query";
import { InternalJobApplications } from "@/components/mobility/InternalJobApplications";
import dynamic from "next/dynamic";
import {
  Compass,
  ArrowRight,
  CheckCircle2,
  AlertTriangle,
  Clock,
  Sparkles,
  GitFork,
  BookOpen,
  Share2,
  UserCheck,
  ShieldAlert,
  Target,
  Layers,
  RefreshCw,
  Briefcase,
} from "lucide-react";

const InternalTalentMatchingView = dynamic(
  () => import("@/components/mobility/InternalTalentMatchingView").then((module) => module.InternalTalentMatchingView),
  { loading: () => <p role="status" className="p-4 text-sm text-slate-500">Loading talent matching…</p> },
);

interface RoleOption {
  id: string;
  job_title: string;
  job_family: string;
  career_level: string;
  company_id: string;
}

interface ComparisonSkill {
  skill_id: string;
  skill_name: string;
  category: string;
  source_required_level: number;
  target_required_level: number;
  difference: number;
  is_shared: boolean;
  is_new: boolean;
  requirement_type: string;
}

interface RoleComparison {
  source_role_id: string;
  source_role_name: string;
  target_role_id: string;
  target_role_name: string;
  target_skills_count: number;
  shared_skills_count: number;
  new_skills_count: number;
  higher_level_skills_count: number;
  level_points_to_close: number;
  skill_overlap_percent: number;
  difficulty: "Low" | "Medium" | "High";
  movement_type: string;
  level_change: number;
  has_defined_path: boolean;
  path_id: string | null;
  path_status: string | null;
  skills: ComparisonSkill[];
}

interface ReadinessSkill {
  skill_id: string;
  skill_name: string;
  category: string;
  required_level: number;
  employee_level: number | null;
  gap: number | null;
  is_met: boolean;
  provenance: string | null;
  assessment_date: string | null;
}

interface EmployeeReadiness {
  employee_id: string;
  employee_name: string;
  current_role_id: string;
  current_role_title: string;
  target_role_id: string;
  target_role_title: string;
  target_skills_count: number;
  skills_met_count: number;
  share_met_percent: number;
  gap_points: number;
  readiness_band: "Ready now" | "Ready in 6-12 months" | "Ready in 12-24 months" | "Long-term / stretch";
  has_defined_path: boolean;
  path_id: string | null;
  path_status: string | null;
  count_self_assessed_used: boolean;
  skills: ReadinessSkill[];
}

interface Aspiration {
  id: string;
  employee_id: string;
  employee_name: string;
  target_role_id: string;
  target_role_title: string;
  aspiration_type: "PRIMARY" | "SECONDARY";
  shared_with_manager: boolean;
  notes: string | null;
  readiness: EmployeeReadiness | null;
}

interface CareerPathItem {
  id: string;
  company_id: string;
  from_role_id: string;
  from_role_title: string;
  to_role_id: string;
  to_role_title: string;
  movement_type: string;
  level_change: number;
  typical_months_in_role: number | null;
  approval_required: boolean;
  status: string;
  version: number;
  review_flag: boolean;
  archived_reason: string | null;
}

interface MoveDecision {
  id: string;
  company_id: string;
  employee_id: string;
  employee_name: string;
  from_role_id: string;
  from_role_title: string;
  to_role_id: string;
  to_role_title: string;
  career_path_id: string | null;
  decision_status: string;
  is_skip_level_or_track_change: boolean;
  readiness_percentage: number | null;
  readiness_band: string | null;
  effective_date: string | null;
  notes: string | null;
}

type MobilityTab = "options" | "matching" | "comparator" | "team" | "governance";

function CareerMobilityContent() {
  const { user, isLoading: authLoading, hasPermission } = useAuth();
  const router = useRouter();
  const searchParams = useSearchParams();
  const tabParam = searchParams.get("tab");
  const employeeIdParam = searchParams.get("employee_id") || "";
  const returnToParam = searchParams.get("return_to");
  const isMatchingQuery = tabParam === "matching" || Boolean(employeeIdParam);

  const [activeTab, setActiveTab] = useState<MobilityTab>(
    isMatchingQuery ? "matching" : "options"
  );
  const [roles, setRoles] = useState<RoleOption[]>([]);
  const [actionAdvisory, setActionAdvisory] = useState<string | null>(null);
  const [redirectPlanningUrl, setRedirectPlanningUrl] = useState<string | null>(null);

  const isManagerOrAbove = Boolean(
    user &&
      (user.role === "manager" ||
        user.role === "dept_head" ||
        user.role === "hr_admin" ||
        user.role === "org_admin" ||
        user.role === "super_admin" ||
        user.role === "platform_admin" ||
        user.role === "admin" ||
        hasPermission("org:team:read") ||
        hasPermission("assessment:validate"))
  );
  const isHROrAdmin = Boolean(
    user &&
      (user.role === "hr_admin" ||
        user.role === "org_admin" ||
        user.role === "super_admin" ||
        user.role === "platform_admin" ||
        user.role === "admin" ||
        hasPermission("org:read_all"))
  );
  const isMatchingAuthorized = Boolean(
    user &&
      ["super_admin", "platform_admin", "org_admin", "hr_admin", "manager"].includes(
        user.role
      )
  );

  // Sync URL query params -> activeTab so tab=matching activates automatically on navigation & refresh
  useEffect(() => {
    if (tabParam === "matching" || Boolean(employeeIdParam)) {
      setActiveTab("matching");
    } else if (tabParam === "comparator" || tabParam === "team" || tabParam === "governance" || tabParam === "options") {
      setActiveTab(tabParam);
    }
  }, [tabParam, employeeIdParam]);

  // Only enforce role-based tab fallback after auth state finishes loading
  useEffect(() => {
    if (authLoading || !user) return;
    if (activeTab === "team" && !isManagerOrAbove) {
      setActiveTab("options");
    }
    if (activeTab === "governance" && !isHROrAdmin) {
      setActiveTab("options");
    }
  }, [activeTab, authLoading, user, isManagerOrAbove, isHROrAdmin]);
  const [aspirations, setAspirations] = useState<Aspiration[]>([]);
  const [paths, setPaths] = useState<CareerPathItem[]>([]);
  const [decisions, setDecisions] = useState<MoveDecision[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [notification, setNotification] = useState<string | null>(null);
  const [moveActionError, setMoveActionError] = useState<string | null>(null);
  const [moveActionPending, setMoveActionPending] = useState(false);
  const [aspirationsLoaded, setAspirationsLoaded] = useState<boolean>(false);

  // Comparator states
  const [sourceRoleId, setSourceRoleId] = useState("");
  const [targetRoleId, setTargetRoleId] = useState("");
  const [comparison, setComparison] = useState<RoleComparison | null>(null);
  const [comparing, setComparing] = useState<boolean>(false);

  // Modal states
  const [showAspirationModal, setShowAspirationModal] = useState<boolean>(false);
  const [aspirationTargetRole, setAspirationTargetRole] = useState<string>("");
  const [aspirationType, setAspirationType] = useState<"PRIMARY" | "SECONDARY">("PRIMARY");
  const [aspirationNotes, setAspirationNotes] = useState<string>("");
  const [aspirationShare, setAspirationShare] = useState<boolean>(false);

  // Propose Move modal
  const [showMoveModal, setShowMoveModal] = useState<boolean>(false);
  const [moveEmployeeId, setMoveEmployeeId] = useState<string>("");
  const [moveToRoleId, setMoveToRoleId] = useState("");
  const [moveNotes, setMoveNotes] = useState<string>("");

  const apiBase = API_BASE;
  const currentProfile = useQuery({
    queryKey: ["mobility-current-profile", user?.id],
    queryFn: () => api.me.getSummary(),
    enabled: Boolean(user?.employee_id && activeTab === "options"),
    retry: false,
  });

  const getAuthHeaders = (): Record<string, string> => {
    const token = getAuthToken();
    const headers: Record<string, string> = {};
    if (token) {
      headers["Authorization"] = `Bearer ${token}`;
    }
    return headers;
  };

  const loadInitialData = async (skipPersonalAspirations = false) => {
    setLoading(true);
    try {
      // 1. Load roles
      const rolesRes = await fetch(`${apiBase}/api/v1/org/roles`, {
        headers: getAuthHeaders(),
      });
      if (rolesRes.ok) {
        const rolesData:RoleOption[] = (await rolesRes.json()).map((role:RoleOption & {role_id?:string})=>({...role,id:role.role_id || role.id}));
        setRoles(rolesData);
        if (rolesData.length >= 2) {
          setSourceRoleId(rolesData[0].id);
          setTargetRoleId(rolesData[1].id);
        }

        // Context-preserving parameter handling
        if (typeof window !== "undefined") {
          const params = new URLSearchParams(window.location.search);
          const rName = params.get("role");
          const rId = params.get("role_id");
          const action = params.get("action");
          if (rId || rName) {
            const matched = rolesData.find(
              (r) => (rId && r.id === rId) || (rName && r.job_title?.toLowerCase() === rName.toLowerCase())
            );
            if (matched) {
              setTargetRoleId(matched.id);
            }
          }
          if (action === "create_ijp") {
            setActionAdvisory(
              `Workforce Demand & IJP Governance Advisory: Internal Job Postings require authorized unfulfilled demand from an active workforce plan. To model, verify, or authorize demand for ${rName || rId || "this role"}, proceed to Strategic Workforce Planning.`
            );
            setRedirectPlanningUrl(`/planning?role_id=${encodeURIComponent(rId || "")}&role=${encodeURIComponent(rName || "")}&action=create_ijp`);
          }
        }
      }

      // 2. Load aspirations only outside selected-employee matching context
      if (!skipPersonalAspirations) {
        try {
          const aspRes = await fetch(`${apiBase}/api/v1/mobility/aspirations`, {
            headers: getAuthHeaders(),
          });
          if (aspRes.ok) {
            const aspData = await aspRes.json();
            setAspirations(aspData);
          }
        } finally {
          setAspirationsLoaded(true);
        }
      }

      // 3. Load career paths
      const pathsRes = await fetch(`${apiBase}/api/v1/mobility/paths`, {
        headers: getAuthHeaders(),
      });
      if (pathsRes.ok) {
        const pathsData = await pathsRes.json();
        setPaths(pathsData);
      }

      // 4. Load decisions
      const decRes = await fetch(`${apiBase}/api/v1/mobility/decisions`, {
        headers: getAuthHeaders(),
      });
      if (decRes.ok) {
        const decData = await decRes.json();
        setDecisions(decData);
      }
    } catch (err) {
      console.error("Error loading mobility data:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadInitialData(isMatchingQuery);
  }, []);

  useEffect(() => {
    if (activeTab !== "matching" && !aspirationsLoaded) {
      void loadInitialData(false);
    }
  }, [activeTab, aspirationsLoaded]);

  const handleSelectTab = (nextTab: MobilityTab) => {
    setActiveTab(nextTab);
    if (nextTab === "matching") {
      const qs = new URLSearchParams();
      qs.set("tab", "matching");
      if (employeeIdParam) qs.set("employee_id", employeeIdParam);
      if (returnToParam) qs.set("return_to", returnToParam);
      router.replace(`/mobility?${qs.toString()}`);
    } else if (isMatchingQuery) {
      router.replace("/mobility");
    }
  };

  const handleSelectEmployee = (nextEmployeeId: string) => {
    const qs = new URLSearchParams();
    qs.set("tab", "matching");
    if (nextEmployeeId) {
      qs.set("employee_id", nextEmployeeId);
    }
    router.replace(`/mobility?${qs.toString()}`);
  };

  const runComparison = async (sId: string, tId: string) => {
    if (!sId || !tId || sId === tId) return;
    setComparing(true);
    try {
      const res = await fetch(`${apiBase}/api/v1/mobility/compare?source_role_id=${sId}&target_role_id=${tId}`, {
        headers: getAuthHeaders(),
      });
      if (res.ok) {
        const data = await res.json();
        setComparison(data);
      }
    } catch (err) {
      console.error("Failed to compare roles:", err);
    } finally {
      setComparing(false);
    }
  };

  useEffect(() => {
    if (sourceRoleId && targetRoleId && sourceRoleId !== targetRoleId) {
      runComparison(sourceRoleId, targetRoleId);
    }
  }, [sourceRoleId, targetRoleId]);

  const handleCreateAspiration = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await fetch(`${apiBase}/api/v1/mobility/aspirations`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...getAuthHeaders(),
        },
        body: JSON.stringify({
          target_role_id: aspirationTargetRole,
          aspiration_type: aspirationType,
          shared_with_manager: aspirationShare,
          notes: aspirationNotes,
        }),
      });
      if (res.ok) {
        setShowAspirationModal(false);
        setAspirationNotes("");
        setNotification("Career aspiration saved successfully!");
        setTimeout(() => setNotification(null), 4000);
        loadInitialData();
      }
    } catch (err) {
      console.error("Failed to save aspiration:", err);
    }
  };

  const handleToggleShare = async (aspirationId: string, currentShared: boolean) => {
    try {
      const res = await fetch(`${apiBase}/api/v1/mobility/aspirations/${aspirationId}/share?shared=${!currentShared}`, {
        method: "POST",
        headers: getAuthHeaders(),
      });
      if (res.ok) {
        setNotification(
          !currentShared
            ? "Aspiration shared with your manager."
            : "Aspiration set to private. Manager cannot view this move."
        );
        setTimeout(() => setNotification(null), 4000);
        loadInitialData();
      }
    } catch (err) {
      console.error("Failed to toggle share:", err);
    }
  };

  const handleCreateLearningPlan = async (aspirationId: string) => {
    try {
      const res = await fetch(`${apiBase}/api/v1/mobility/aspirations/${aspirationId}/create-learning-plan`, {
        method: "POST",
        headers: getAuthHeaders(),
      });
      if (res.ok) {
        const data = await res.json();
        setNotification(`Learning roadmap generated! Plan ID: ${data.plan_uid} (${data.total_estimated_hours}h estimated).`);
        setTimeout(() => setNotification(null), 6000);
      }
    } catch (err) {
      console.error("Failed to create learning plan:", err);
    }
  };

  const handleProposeMove = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await fetch(`${apiBase}/api/v1/mobility/decisions`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...getAuthHeaders(),
        },
        body: JSON.stringify({
          employee_id: moveEmployeeId,
          to_role_id: moveToRoleId,
          notes: moveNotes,
        }),
      });
      if (res.ok) {
        setShowMoveModal(false);
        setMoveNotes("");
        setNotification("Career move proposed and sent to the governance queue!");
        setTimeout(() => setNotification(null), 5000);
        loadInitialData();
      }
    } catch (err) {
      console.error("Failed to propose move:", err);
    }
  };

  const handleDecisionAction = async (decisionId: string, action: "RECOMMEND" | "APPROVE" | "REJECT") => {
    setMoveActionError(null);
    setMoveActionPending(true);
    try {
      const res = await fetch(`${apiBase}/api/v1/mobility/decisions/${decisionId}/action`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...getAuthHeaders(),
        },
        body: JSON.stringify({
          action,
          notes: `Action ${action} executed by reviewer`,
        }),
      });
      if (res.ok) {
        setNotification(`Decision updated: ${action} recorded successfully.`);
        setTimeout(() => setNotification(null), 4000);
        loadInitialData();
      } else {
        const problem = await res.json().catch(() => ({}));
        setMoveActionError(typeof problem.detail === "string" ? problem.detail : "Could not record the decision. Try again.");
      }
    } catch (err) {
      setMoveActionError(err instanceof Error ? err.message : "Could not record the decision. Try again.");
    } finally {
      setMoveActionPending(false);
    }
  };

  const getDifficultyBadge = (diff: "Low" | "Medium" | "High") => {
    switch (diff) {
      case "Low":
        return <span className="px-2.5 py-1 text-xs font-semibold rounded-full bg-emerald-50 text-emerald-800 border border-emerald-200">Low Difficulty</span>;
      case "Medium":
        return <span className="px-2.5 py-1 text-xs font-semibold rounded-full bg-amber-50 text-amber-800 border border-amber-200">Medium Difficulty</span>;
      case "High":
        return <span className="px-2.5 py-1 text-xs font-semibold rounded-full bg-rose-50 text-rose-800 border border-rose-200">High Difficulty</span>;
    }
  };

  const getBandBadge = (band: string) => {
    switch (band) {
      case "Ready now":
        return <span className="px-3 py-1 text-xs font-bold rounded-full bg-emerald-50 text-emerald-800 border border-emerald-200">Ready Now (&ge; 90%)</span>;
      case "Ready in 6-12 months":
        return <span className="px-3 py-1 text-xs font-bold rounded-full bg-blue-50 dark:bg-blue-900/30 text-blue-700 dark:text-blue-300 border border-blue-200 dark:border-blue-800/60">6-12 Months (&ge; 70%)</span>;
      case "Ready in 12-24 months":
        return <span className="px-3 py-1 text-xs font-bold rounded-full bg-purple-50 dark:bg-purple-900/30 text-purple-700 dark:text-purple-300 border border-purple-200 dark:border-purple-800/60">12-24 Months (&ge; 50%)</span>;
      default:
        return <span className="px-3 py-1 text-xs font-bold rounded-full bg-slate-100 text-slate-700 border border-slate-300">Long-term / Stretch</span>;
    }
  };

  return (
    <div className="min-w-0 flex flex-col">
      <div className="flex-1 max-w-7xl w-full mx-auto px-4 py-8">
        {/* Page Title & Badges */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-200 pb-6 mb-8">
          <div>
            <div className="flex flex-wrap items-center gap-3 mb-2">
              <div className="p-2.5 bg-indigo-50 rounded-xl border border-indigo-200 text-indigo-700">
                <Compass className="w-6 h-6" />
              </div>
              <h1 className="text-2xl md:text-3xl font-extrabold tracking-tight text-slate-900">
                Career Mobility Hub
              </h1>
              <span className="px-2.5 py-0.5 text-xs font-semibold rounded bg-indigo-50 text-indigo-700 border border-indigo-200">
                Competency-Based Pathways
              </span>
            </div>
            <p className="text-sm text-slate-600 max-w-2xl">
              Transparent, competency-based career pathing, lateral progression, and human-governed role mobility using the Role Skill Framework as the authoritative language.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            {activeTab !== "matching" && (
              <button
                onClick={() => setShowAspirationModal(true)}
                className="inline-flex items-center gap-2 px-4 py-2 text-sm font-semibold rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white shadow-sm transition-all cursor-pointer"
              >
                <Target className="w-4 h-4" />
                Set Aspiration
              </button>
            )}
            {activeTab !== "matching" && isManagerOrAbove && (
              <button
                onClick={() => setShowMoveModal(true)}
                className="inline-flex items-center gap-2 px-4 py-2 text-sm font-semibold rounded-lg bg-slate-50 hover:bg-slate-200 dark:hover:bg-[var(--rsf-border)] text-slate-900 border border-slate-300 transition-all cursor-pointer"
              >
                <GitFork className="w-4 h-4" />
                Propose Move
              </button>
            )}
          </div>
        </div>

        {/* Workforce Demand & Governance Advisory */}
        {actionAdvisory && (
          <div className="mb-6 p-4 rounded-xl border border-indigo-200 bg-indigo-50/90 dark:border-indigo-900/60 dark:bg-indigo-950/40 text-xs text-indigo-950 dark:text-indigo-200 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 shadow-xs">
            <div className="flex items-center gap-2.5">
              <Sparkles className="w-5 h-5 text-indigo-600 shrink-0" />
              <span>{actionAdvisory}</span>
            </div>
            {redirectPlanningUrl && (
              <Link
                href={redirectPlanningUrl}
                className="px-3.5 py-1.5 rounded-lg bg-indigo-600 text-white font-semibold hover:bg-indigo-700 shrink-0 text-center shadow-xs"
              >
                Open Workforce Planning →
              </Link>
            )}
          </div>
        )}

        {/* Global Toast Notification */}
        {notification && (
          <div className="mb-6 p-4 rounded-xl bg-indigo-50 border border-indigo-200 text-indigo-700 flex items-center justify-between shadow-sm animate-fade-in">
            <div className="flex items-center gap-3">
              <Sparkles className="w-5 h-5 text-indigo-700 shrink-0" />
              <p className="text-sm font-medium">{notification}</p>
            </div>
            <button
              onClick={() => setNotification(null)}
              className="text-xs text-indigo-700 hover:text-indigo-700 cursor-pointer"
            >
              Dismiss
            </button>
          </div>
        )}

        {/* Navigation Tabs */}
        <div className="flex flex-wrap gap-1 border border-slate-200 mb-6 bg-white p-1 rounded-xl">
          {!isMatchingQuery && (
            <button
              onClick={() => handleSelectTab("options")}
              className={`flex-1 min-w-[140px] py-2.5 px-3 rounded-lg text-sm font-semibold transition-all cursor-pointer flex items-center justify-center gap-2 ${
                activeTab === "options"
                  ? "bg-indigo-600 text-white shadow-sm"
                  : "text-slate-600 hover:text-slate-900 dark:hover:text-slate-100 hover:bg-slate-100 dark:hover:bg-[var(--rsf-muted)]"
              }`}
            >
              <Target className="w-4 h-4" />
              My Career Options
            </button>
          )}
          {(isMatchingAuthorized || activeTab === "matching") && (
            <button
              onClick={() => handleSelectTab("matching")}
              className={`flex-1 min-w-[160px] py-2.5 px-3 rounded-lg text-sm font-semibold transition-all cursor-pointer flex items-center justify-center gap-2 ${
                activeTab === "matching"
                  ? "bg-indigo-600 text-white shadow-sm"
                  : "text-slate-600 hover:text-slate-900 dark:hover:text-slate-100 hover:bg-slate-100 dark:hover:bg-[var(--rsf-muted)]"
              }`}
            >
              <Briefcase className="w-4 h-4" />
              Internal Talent Matching
            </button>
          )}
          <button
            onClick={() => handleSelectTab("comparator")}
            className={`flex-1 min-w-[140px] py-2.5 px-3 rounded-lg text-sm font-semibold transition-all cursor-pointer flex items-center justify-center gap-2 ${
              activeTab === "comparator"
                ? "bg-indigo-600 text-white shadow-sm"
                : "text-slate-600 hover:text-slate-900 dark:hover:text-slate-100 hover:bg-slate-100 dark:hover:bg-[var(--rsf-muted)]"
            }`}
          >
            <GitFork className="w-4 h-4" />
            Path Comparator
          </button>
          {isManagerOrAbove && (
            <button
              onClick={() => handleSelectTab("team")}
              className={`flex-1 min-w-[140px] py-2.5 px-3 rounded-lg text-sm font-semibold transition-all cursor-pointer flex items-center justify-center gap-2 ${
                activeTab === "team"
                  ? "bg-indigo-600 text-white shadow-sm"
                  : "text-slate-600 hover:text-slate-900 dark:hover:text-slate-100 hover:bg-slate-100 dark:hover:bg-[var(--rsf-muted)]"
              }`}
            >
              <UserCheck className="w-4 h-4" />
              Team Mobility
            </button>
          )}
          {isHROrAdmin && (
            <button
              onClick={() => handleSelectTab("governance")}
              className={`flex-1 min-w-[140px] py-2.5 px-3 rounded-lg text-sm font-semibold transition-all cursor-pointer flex items-center justify-center gap-2 ${
                activeTab === "governance"
                  ? "bg-indigo-600 text-white shadow-sm"
                  : "text-slate-600 hover:text-slate-900 dark:hover:text-slate-100 hover:bg-slate-100 dark:hover:bg-[var(--rsf-muted)]"
              }`}
            >
              <ShieldAlert className="w-4 h-4" />
              Governance Queue
            </button>
          )}
        </div>

        {/* INTERNAL TALENT MATCHING (Employee-to-Vacancy HR/Manager Flow) */}
        {activeTab === "matching" && (
          <InternalTalentMatchingView
            employeeId={employeeIdParam}
            returnTo={returnToParam}
            isAuthorized={authLoading ? true : isMatchingAuthorized}
            onSelectEmployee={handleSelectEmployee}
          />
        )}
        {activeTab === "matching" && user && !employeeIdParam &&
          ["hr_admin", "org_admin", "platform_admin", "super_admin"].includes(user.role) && (
            <InternalJobApplications userId={user.id} />
          )}

        {/* TAB 1: MY CAREER OPTIONS */}
        {activeTab === "options" && (
          <div className="space-y-8">
            {/* Header / Intro banner */}
            <div className="p-6 rounded-2xl bg-white border border-slate-200 flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
              <div>
                <span className="text-xs font-semibold uppercase tracking-wider text-indigo-700">Current Role Profile</span>
                <h2 className="text-xl font-bold text-slate-900 mt-1">
                  {currentProfile.data?.employee?.role_title ?? (currentProfile.isFetching ? "Loading role…" : "No role assignment available")}
                </h2>
                <p className="text-sm text-slate-600 mt-0.5">Assigned Employee: {user?.full_name || user?.email || "Select an employee"}</p>
              </div>
              <div className="grid w-full grid-cols-3 md:w-auto divide-x divide-[var(--rsf-border)] bg-slate-50 p-3 rounded-xl border border-slate-200">
                <div className="text-center px-1 sm:px-3">
                  <div className="text-lg font-bold text-slate-900">12</div>
                  <div className="text-xs text-slate-600">Active Skills</div>
                </div>
                <div className="text-center px-1 sm:px-3">
                  <div className="text-lg font-bold text-emerald-800">6</div>
                  <div className="text-xs text-slate-600">Assessed</div>
                </div>
                <div className="text-center px-1 sm:px-3">
                  <div className="text-lg font-bold text-indigo-700">{aspirations.length}</div>
                  <div className="text-xs text-slate-600">Target Aspirations</div>
                </div>
              </div>
            </div>

            {/* Aspirations Cards Grid */}
            <div className="space-y-6">
              <div className="flex items-center justify-between">
                <h3 className="text-lg font-bold text-slate-900 flex items-center gap-2">
                  <Target className="w-5 h-5 text-indigo-700" />
                  Recorded Career Aspirations (Max 2)
                </h3>
                <span className="text-xs text-slate-600">Private by default &bull; Employee-controlled sharing with management</span>
              </div>

              {aspirations.length === 0 ? (
                <div className="p-8 text-center rounded-2xl border border-dashed border-slate-200 bg-slate-50">
                  <Target className="w-8 h-8 text-slate-600 mx-auto mb-2" />
                  <p className="text-slate-600 text-sm">No career aspirations recorded yet.</p>
                  <button
                    onClick={() => setShowAspirationModal(true)}
                    className="mt-3 px-4 py-1.5 text-xs font-semibold rounded-lg bg-indigo-600 text-white cursor-pointer"
                  >
                    Add Target Role
                  </button>
                </div>
              ) : (
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                  {aspirations.map((asp) => {
                    const r = asp.readiness;
                    return (
                      <div
                        key={asp.id}
                        className="p-6 rounded-2xl bg-white border border-slate-200 shadow-sm flex flex-col justify-between space-y-6"
                      >
                        <div>
                          {/* Header of aspiration card */}
                          <div className="flex items-start justify-between gap-4 mb-4">
                            <div>
                              <div className="flex items-center gap-2 mb-1">
                                <span
                                  className={`px-2 py-0.5 text-xs font-bold rounded uppercase ${
                                    asp.aspiration_type === "PRIMARY"
                                      ? "bg-indigo-50 text-indigo-700 border border-indigo-200"
                                      : "bg-slate-100 text-slate-700 border border-slate-300"
                                  }`}
                                >
                                  {asp.aspiration_type}
                                </span>
                                {r?.has_defined_path ? (
                                  <span className="inline-flex items-center gap-1 px-2 py-0.5 text-xs font-medium rounded bg-emerald-50 text-emerald-800 border border-emerald-200">
                                    <CheckCircle2 className="w-3 h-3" /> Defined Path
                                  </span>
                                ) : (
                                  <span className="inline-flex items-center gap-1 px-2 py-0.5 text-xs font-medium rounded bg-amber-50 text-amber-800 border border-amber-200">
                                    <AlertTriangle className="w-3 h-3" /> No Defined Path
                                  </span>
                                )}
                              </div>
                              <h4 className="text-xl font-bold text-slate-900">{asp.target_role_title}</h4>
                              {asp.notes && <p className="text-xs text-slate-600 mt-1 italic">&ldquo;{asp.notes}&rdquo;</p>}
                            </div>

                            <button
                              onClick={() => handleToggleShare(asp.id, asp.shared_with_manager)}
                              className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium border transition-colors cursor-pointer ${
                                asp.shared_with_manager
                                  ? "bg-emerald-50 text-emerald-800 border-emerald-200"
                                  : "bg-slate-100 text-slate-600 border-slate-300 hover:text-slate-900 dark:hover:text-slate-100"
                              }`}
                              title="Toggle sharing with manager"
                            >
                              <Share2 className="w-3.5 h-3.5" />
                              {asp.shared_with_manager ? "Shared with Manager" : "Private (Not Shared)"}
                            </button>
                          </div>

                          {/* Readiness gauge and summary strip */}
                          {r && (
                            <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 space-y-3 mb-4">
                              <div className="flex items-center justify-between">
                                <span className="text-xs font-medium text-slate-600">Career Readiness Score</span>
                                {getBandBadge(r.readiness_band)}
                              </div>

                              <div className="flex items-center gap-4">
                                <div className="text-3xl font-extrabold text-slate-900">
                                  {r.share_met_percent}%
                                </div>
                                <div className="flex-1">
                                  <div className="w-full bg-slate-100 h-2.5 rounded-full overflow-hidden">
                                    <div
                                      className="bg-gradient-to-r from-indigo-500 to-emerald-400 h-full rounded-full transition-all duration-500"
                                      style={{ width: `${Math.min(100, r.share_met_percent)}%` }}
                                    />
                                  </div>
                                </div>
                              </div>

                              <div className="grid grid-cols-3 gap-2 pt-2 border-t border-slate-200 text-xs text-slate-700 text-center">
                                <div>
                                  <span className="block text-slate-600 text-[11px]">Skills Met</span>
                                  <span className="font-semibold text-emerald-800">{r.skills_met_count} / {r.target_skills_count}</span>
                                </div>
                                <div>
                                  <span className="block text-slate-600 text-[11px]">Gap Points</span>
                                  <span className="font-semibold text-amber-800">{r.gap_points} pts</span>
                                </div>
                                <div>
                                  <span className="block text-slate-600 text-[11px]">Verified Priority</span>
                                  <span className="font-semibold text-indigo-700">Anti-Degrade</span>
                                </div>
                              </div>
                            </div>
                          )}

                          {/* CM-11 No defined path warning notice */}
                          {r && !r.has_defined_path && (
                            <div className="p-3 rounded-lg bg-amber-50 border border-amber-200 text-amber-800 text-xs flex items-start gap-2 mb-4">
                              <AlertTriangle className="w-4 h-4 text-amber-800 shrink-0 mt-0.5" />
                              <p>
                                <strong>No defined path between roles:</strong> Skill comparison and readiness are displayed dynamically. Discuss this potential move with your manager to establish a tailored progression pathway.
                              </p>
                            </div>
                          )}

                          {/* Skill Gap Breakdown Accordion / Table */}
                          {r && (
                            <div className="space-y-2">
                              <span className="text-xs font-semibold text-slate-700 uppercase tracking-wider">
                                Required Skill Coverage ({r.target_skills_count} Skills)
                              </span>
                              <div className="max-h-48 overflow-y-auto space-y-1.5 pr-1">
                                {r.skills.map((sk) => (
                                  <div
                                    key={sk.skill_id}
                                    className={`p-2 rounded-lg text-xs flex items-center justify-between border ${
                                      sk.is_met
                                        ? "bg-emerald-50 border-emerald-200 text-slate-700"
                                        : "bg-slate-50 border-slate-200 text-slate-700"
                                    }`}
                                  >
                                    <div className="flex items-center gap-2">
                                      {sk.is_met ? (
                                        <CheckCircle2 className="w-4 h-4 text-emerald-800 shrink-0" />
                                      ) : (
                                        <Clock className="w-4 h-4 text-amber-800 shrink-0" />
                                      )}
                                      <span className="font-medium text-slate-900">{sk.skill_name}</span>
                                    </div>
                                    <div className="flex items-center gap-3">
                                      <span className="text-slate-600">
                                        Req: <strong className="text-slate-900">L{sk.required_level}</strong>
                                      </span>
                                      <span className="text-slate-600">
                                        Have:{" "}
                                        <strong className={sk.employee_level ? "text-slate-900" : "text-slate-600"}>
                                          {sk.employee_level ? `L${sk.employee_level}` : "NOT ASSESSED"}
                                        </strong>
                                      </span>
                                      {sk.gap === null ? (
                                        <span className="text-slate-600">Placement required</span>
                                      ) : sk.gap > 0 ? (
                                        <span className="px-1.5 py-0.5 rounded bg-rose-50 text-rose-800 font-bold">
                                          -{sk.gap}
                                        </span>
                                      ) : (
                                        <span className="px-1.5 py-0.5 rounded bg-emerald-50 text-emerald-800 font-bold">
                                          Met
                                        </span>
                                      )}
                                    </div>
                                  </div>
                                ))}
                              </div>
                            </div>
                          )}
                        </div>

                        {/* Hand-off to Development Planning (CM-15) */}
                        <div className="pt-4 border-t border-slate-200 flex items-center justify-between">
                          <button
                            onClick={() => handleCreateLearningPlan(asp.id)}
                            className="inline-flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-semibold bg-indigo-600 hover:bg-indigo-700 text-white shadow-md transition-all cursor-pointer"
                          >
                            <BookOpen className="w-4 h-4" />
                            Create 3-Stage Development Plan from Gaps
                          </button>
                        </div>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>
          </div>
        )}

        {/* TAB 2: ROLE PATH COMPARATOR (CM-05, CM-06) */}
        {activeTab === "comparator" && (
          <div className="space-y-6">
            <div className="p-6 rounded-2xl bg-white border border-slate-200 shadow-sm">
              <h3 className="text-lg font-bold text-slate-900 mb-2 flex items-center gap-2">
                <GitFork className="w-5 h-5 text-indigo-700" />
                Role-to-Role Skill Comparator & Difficulty Engine
              </h3>
              <p className="text-sm text-slate-600 mb-6">
                Compare any two published job roles inside the organisation on-demand. Evaluates shared skills, required level points to close, and classifies move difficulty.
              </p>

              {/* Selectors */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6 p-4 rounded-xl bg-slate-50 border border-slate-200">
                <div>
                  <label className="block text-xs font-semibold text-slate-600 uppercase tracking-wider mb-2">
                    Source Role (From)
                  </label>
                  <select
                    value={sourceRoleId}
                    onChange={(e) => setSourceRoleId(e.target.value)}
                    className="w-full px-3 py-2.5 rounded-lg bg-white border border-slate-300 text-slate-900 text-sm focus:outline-none focus:border-indigo-600"
                  >
                    {roles.map((r) => (
                      <option key={r.id} value={r.id}>
                        {r.job_title} ({r.career_level}) &bull; {r.job_family}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-600 uppercase tracking-wider mb-2">
                    Target Role (To)
                  </label>
                  <select
                    value={targetRoleId}
                    onChange={(e) => setTargetRoleId(e.target.value)}
                    className="w-full px-3 py-2.5 rounded-lg bg-white border border-slate-300 text-slate-900 text-sm focus:outline-none focus:border-indigo-600"
                  >
                    {roles.map((r) => (
                      <option key={r.id} value={r.id}>
                        {r.job_title} ({r.career_level}) &bull; {r.job_family}
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              {/* Comparison Output */}
              {comparing ? (
                <div className="py-12 text-center text-slate-600">
                  <RefreshCw className="w-6 h-6 animate-spin mx-auto mb-2 text-indigo-700" />
                  Calculating Section 16.4 path metrics...
                </div>
              ) : comparison ? (
                <div className="mt-8 space-y-6">
                  {/* Summary Metric Strip */}
                  <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
                    <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-200 text-center">
                      <span className="block text-[11px] font-medium text-slate-600">Difficulty</span>
                      <div className="mt-1">{getDifficultyBadge(comparison.difficulty)}</div>
                    </div>

                    <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-200 text-center">
                      <span className="block text-[11px] font-medium text-slate-600">Skill Overlap</span>
                      <span className="text-lg font-extrabold text-slate-900">{comparison.skill_overlap_percent}%</span>
                    </div>

                    <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-200 text-center">
                      <span className="block text-[11px] font-medium text-slate-600">Shared Skills</span>
                      <span className="text-lg font-bold text-emerald-800">{comparison.shared_skills_count} / {comparison.target_skills_count}</span>
                    </div>

                    <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-200 text-center">
                      <span className="block text-[11px] font-medium text-slate-600">New Skills</span>
                      <span className="text-lg font-bold text-amber-800">{comparison.new_skills_count}</span>
                    </div>

                    <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-200 text-center">
                      <span className="block text-[11px] font-medium text-slate-600">Points to Close</span>
                      <span className="text-lg font-bold text-indigo-700">{comparison.level_points_to_close} pts</span>
                    </div>

                    <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-200 text-center">
                      <span className="block text-[11px] font-medium text-slate-600">Movement Type</span>
                      <span className="text-xs font-semibold uppercase text-slate-900 mt-1 block">
                        {comparison.movement_type.replace(/_/g, " ")}
                      </span>
                    </div>
                  </div>

                  {/* Defined Path Status */}
                  <div className="flex items-center justify-between p-4 rounded-xl bg-slate-50 border border-slate-200">
                    <div className="flex items-center gap-3">
                      {comparison.has_defined_path ? (
                        <div className="flex items-center gap-2 text-emerald-800 text-sm font-semibold">
                          <CheckCircle2 className="w-5 h-5" />
                          Official Career Path Defined ({comparison.path_id})
                        </div>
                      ) : (
                        <div className="flex items-center gap-2 text-amber-800 text-sm font-semibold">
                          <AlertTriangle className="w-5 h-5" />
                          No Defined Path &bull; Spontaneous / Cross-Functional Move
                        </div>
                      )}
                    </div>
                    <span className="text-xs text-slate-600">
                      Calculated from latest role mappings &bull; Active mappings only
                    </span>
                  </div>

                  {/* Detailed Skill Comparison Table (CM-06) */}
                  <div className="rounded-xl border border-slate-200 overflow-x-auto">
                    <table className="w-full text-left text-sm text-slate-700">
                      <thead className="bg-slate-50 text-xs font-semibold uppercase text-slate-600 border-b border-slate-200">
                        <tr>
                          <th className="py-3 px-4">Target Role Skill</th>
                          <th className="py-3 px-4">Category</th>
                          <th className="py-3 px-4 text-center">Source Role</th>
                          <th className="py-3 px-4 text-center">Target Role</th>
                          <th className="py-3 px-4 text-center">Level Delta</th>
                          <th className="py-3 px-4">Classification</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-200 bg-slate-50">
                        {comparison.skills.map((sk) => (
                          <tr key={sk.skill_id} className="hover:bg-slate-50 dark:hover:bg-[var(--rsf-muted)]">
                            <td className="py-3 px-4 font-medium text-slate-900">{sk.skill_name}</td>
                            <td className="py-3 px-4 text-xs text-slate-600">{sk.category}</td>
                            <td className="py-3 px-4 text-center font-mono">
                              {sk.source_required_level > 0 ? `L${sk.source_required_level}` : <span className="text-slate-500">—</span>}
                            </td>
                            <td className="py-3 px-4 text-center font-mono text-indigo-700 font-bold">
                              L{sk.target_required_level}
                            </td>
                            <td className="py-3 px-4 text-center font-mono">
                              {sk.difference > 0 ? (
                                <span className="px-2 py-0.5 rounded bg-rose-50 text-rose-800 font-bold">
                                  +{sk.difference}
                                </span>
                              ) : (
                                <span className="px-2 py-0.5 rounded bg-emerald-50 text-emerald-800 font-bold">
                                  0
                                </span>
                              )}
                            </td>
                            <td className="py-3 px-4 text-xs">
                              {sk.is_shared ? (
                                <span className="text-emerald-800 font-medium">Shared Competency</span>
                              ) : (
                                <span className="text-amber-800 font-medium">New Competency (Full Level Points)</span>
                              )}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              ) : null}
            </div>
          </div>
        )}

        {/* TAB 3: TEAM MOBILITY (Manager View - Section 16.8) */}
        {activeTab === "team" && (
          <div className="space-y-6">
            <div className="p-6 rounded-2xl bg-white border border-slate-200 shadow-sm">
              <div className="flex items-center justify-between mb-4">
                <div>
                  <h3 className="text-lg font-bold text-slate-900 flex items-center gap-2">
                    <UserCheck className="w-5 h-5 text-indigo-700" />
                    Team Career Mobility & Shared Aspirations
                  </h3>
                  <p className="text-sm text-slate-600">
                    Direct reports who have explicitly chosen to share their career aspirations with management.
                  </p>
                </div>
                <button
                  onClick={() => setShowMoveModal(true)}
                  className="px-4 py-2 text-xs font-semibold rounded-lg bg-indigo-600 text-white cursor-pointer"
                >
                  Propose Move for Report
                </button>
              </div>

              {aspirations.filter((a) => a.shared_with_manager).length === 0 ? (
                <div className="p-10 text-center rounded-2xl border border-dashed border-slate-200 bg-slate-50 mt-6">
                  <UserCheck className="w-9 h-9 text-indigo-600 mx-auto mb-2" />
                  <h4 className="text-sm font-bold text-slate-900">No Shared Career Aspirations Yet</h4>
                  <p className="text-xs text-slate-600 max-w-md mx-auto mt-1">
                    Direct reports have not yet shared their target career roles with management. Aspirations remain private under employee control until voluntarily shared.
                  </p>
                  <div className="mt-4 flex items-center justify-center gap-3">
                    <button
                      onClick={() => setShowMoveModal(true)}
                      className="px-4 py-2 text-xs font-semibold rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white shadow-sm cursor-pointer"
                    >
                      Propose Career Move for Report
                    </button>
                    <button
                      onClick={() => setActiveTab("comparator")}
                      className="px-4 py-2 text-xs font-semibold rounded-lg border border-slate-300 bg-white text-slate-700 hover:bg-slate-50 cursor-pointer"
                    >
                      Compare Progression Paths
                    </button>
                  </div>
                </div>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mt-6">
                  {aspirations
                    .filter((a) => a.shared_with_manager)
                    .map((asp) => (
                      <div key={asp.id} className="p-5 rounded-xl bg-slate-50 border border-slate-200 space-y-4">
                        <div className="flex items-start justify-between">
                          <div>
                            <span className="text-xs text-slate-600 font-medium">{asp.employee_name} ({asp.employee_id})</span>
                            <h4 className="text-base font-bold text-slate-900 mt-0.5">Target: {asp.target_role_title}</h4>
                            <span className="inline-block mt-1 px-2 py-0.5 text-[11px] rounded bg-indigo-50 text-indigo-700 border border-indigo-200">
                              {asp.aspiration_type}
                            </span>
                          </div>
                          {asp.readiness && getBandBadge(asp.readiness.readiness_band)}
                        </div>

                        {asp.readiness && (
                          <div className="p-3 rounded-lg bg-slate-50 border border-slate-200 text-xs flex items-center justify-between">
                            <div>
                              <span className="text-slate-600">Readiness:</span>{" "}
                              <strong className="text-slate-900">{asp.readiness.share_met_percent}%</strong>
                            </div>
                            <div>
                              <span className="text-slate-600">Skills Met:</span>{" "}
                              <strong className="text-emerald-800">
                                {asp.readiness.skills_met_count}/{asp.readiness.target_skills_count}
                              </strong>
                            </div>
                            <div>
                              <span className="text-slate-600">Remaining Gap:</span>{" "}
                              <strong className="text-amber-800">{asp.readiness.gap_points} pts</strong>
                            </div>
                          </div>
                        )}

                        <div className="flex items-center gap-2 pt-2 border-t border-slate-200">
                          <button
                            onClick={() => {
                              setMoveEmployeeId(asp.employee_id);
                              setMoveToRoleId(asp.target_role_id);
                              setShowMoveModal(true);
                            }}
                            className="w-full py-2 text-xs font-semibold rounded-lg bg-slate-50 hover:bg-slate-200 dark:hover:bg-[var(--rsf-border)] text-slate-900 border border-slate-300 cursor-pointer"
                          >
                            Endorse Career Move to {asp.target_role_title}
                          </button>
                        </div>
                      </div>
                    ))}
                </div>
              )}
            </div>
          </div>
        )}

        {/* TAB 4: GOVERNANCE & PATH LIBRARY (CM-01, CM-16) */}
        {activeTab === "governance" && (
          <div className="space-y-8">
            {/* Move Decisions Approval Queue (CM-16) */}
            <div className="p-6 rounded-2xl bg-white border border-slate-200 shadow-sm">
              <div className="flex items-center justify-between mb-4">
                <div>
                  <h3 className="text-lg font-bold text-slate-900 flex items-center gap-2">
                    <ShieldAlert className="w-5 h-5 text-indigo-700" />
                    Official Career Move Decision Queue
                  </h3>
                  <p className="text-sm text-slate-600">
                    Strict human approval workflow. Readiness never promotes an employee automatically without documented approval.
                  </p>
                </div>
              </div>

              {decisions.length === 0 ? (
                <div className="py-12 px-6 text-center rounded-2xl border border-dashed border-slate-200 bg-slate-50">
                  <CheckCircle2 className="w-9 h-9 text-emerald-600 mx-auto mb-2" />
                  <h4 className="text-sm font-bold text-slate-900">Governance Queue is Clear</h4>
                  <p className="text-xs text-slate-600 max-w-md mx-auto mt-1">
                    All formal role promotions and lateral transitions have been evaluated. No pending move decisions currently require review.
                  </p>
                  <div className="mt-4 flex items-center justify-center gap-3">
                    <button
                      onClick={() => setActiveTab("comparator")}
                      className="px-4 py-2 text-xs font-semibold rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white shadow-sm cursor-pointer"
                    >
                      Open Path Comparator
                    </button>
                  </div>
                </div>
              ) : (
                <div className="divide-y divide-slate-200 rounded-xl border border-slate-200 overflow-hidden bg-slate-50">
                  {moveActionError && <p role="alert" className="p-3 text-sm text-rose-700">{moveActionError}</p>}
                  {moveActionPending && <p role="status" className="p-3 text-sm motion-safe:animate-pulse">Saving decision…</p>}
                  {decisions.map((dec) => (
                    <div key={dec.id} data-testid={`move-decision-${dec.id}`} className="p-4 flex flex-col md:flex-row md:items-center justify-between gap-4">
                      <div>
                        <div className="flex items-center gap-2 mb-1">
                          <span className="text-xs font-bold text-indigo-700 font-mono">{dec.id}</span>
                          <span className="px-2 py-0.5 text-xs font-bold rounded bg-slate-100 text-slate-700 border border-slate-300">
                            {dec.decision_status}
                          </span>
                          {dec.is_skip_level_or_track_change && (
                            <span className="px-2 py-0.5 text-xs font-bold rounded bg-rose-50 text-rose-800 border border-rose-200">
                              Requires Exec Approval (Skip-level)
                            </span>
                          )}
                        </div>
                        <div className="text-sm font-semibold text-slate-900">
                          {dec.employee_name} &bull; {dec.from_role_title} <ArrowRight className="inline w-3.5 h-3.5 mx-1" /> {dec.to_role_title}
                        </div>
                        <div className="text-xs text-slate-600 mt-1">
                          Readiness: {dec.readiness_percentage}% &bull; Band: {dec.readiness_band || "Evaluated"}
                        </div>
                      </div>

                      <div className="flex items-center gap-2">
                        {dec.decision_status === "PROPOSED" && (
                          <button
                            onClick={() => handleDecisionAction(dec.id, "RECOMMEND")}
                            disabled={moveActionPending}
                            className="px-3 py-1.5 text-xs font-semibold rounded-lg bg-blue-600 hover:bg-blue-500 text-white cursor-pointer"
                          >
                            Recommend
                          </button>
                        )}
                        {isHROrAdmin && !["APPROVED", "REJECTED"].includes(dec.decision_status) && (
                          <button
                            onClick={() => handleDecisionAction(dec.id, "APPROVE")}
                            disabled={moveActionPending}
                            className="px-3 py-1.5 text-xs font-semibold rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white cursor-pointer"
                          >
                            Approve Move
                          </button>
                        )}
                        {!["APPROVED", "REJECTED"].includes(dec.decision_status) && (
                          <button
                            onClick={() => handleDecisionAction(dec.id, "REJECT")}
                            disabled={moveActionPending}
                            className="px-3 py-1.5 text-xs font-semibold rounded-lg bg-rose-50 text-rose-800 border border-rose-200 hover:bg-rose-50 dark:hover:bg-rose-900/30 cursor-pointer"
                          >
                            Reject
                          </button>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Official Career Paths Library (CM-01) */}
            <div className="p-6 rounded-2xl bg-white border border-slate-200 shadow-sm">
              <h3 className="text-lg font-bold text-slate-900 mb-4 flex items-center gap-2">
                <Layers className="w-5 h-5 text-indigo-700" />
                Published Career Paths Library
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {paths.map((p) => (
                  <div key={p.id} className="p-4 rounded-xl bg-slate-50 border border-slate-200 flex flex-col justify-between">
                    <div>
                      <div className="flex items-center justify-between text-xs text-slate-600 mb-2">
                        <span className="font-mono text-indigo-700">{p.id}</span>
                        <span className="px-2 py-0.5 rounded bg-emerald-50 text-emerald-800 font-semibold border border-emerald-200">
                          {p.status}
                        </span>
                      </div>
                      <div className="text-sm font-bold text-slate-900">
                        {p.from_role_title} <ArrowRight className="inline w-3 h-3 mx-1 text-slate-600" /> {p.to_role_title}
                      </div>
                      <div className="text-xs text-slate-600 mt-2 space-y-1">
                        <div>Movement: <strong className="text-slate-700 capitalize">{p.movement_type.replace(/_/g, " ")}</strong></div>
                        <div>Typical Tenure: <strong className="text-slate-700">{p.typical_months_in_role || 18} months</strong></div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Set Aspiration Modal (CM-08) */}
      {showAspirationModal && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center p-4 z-50">
          <div className="bg-white border border-slate-200 rounded-2xl max-w-md w-full max-h-full overflow-y-auto p-6 shadow-2xl">
            <h3 className="text-lg font-bold text-slate-900 mb-4 flex items-center gap-2">
              <Target className="w-5 h-5 text-indigo-700" />
              Set Career Target Aspiration
            </h3>
            <form onSubmit={handleCreateAspiration} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-600 uppercase mb-1">Target Role</label>
                <select
                  value={aspirationTargetRole}
                  onChange={(e) => setAspirationTargetRole(e.target.value)}
                  required
                  className="w-full px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 text-sm focus:outline-none focus:border-indigo-600"
                >
                  <option value="">Select a published role...</option>
                  {roles.map((r) => (
                    <option key={r.id} value={r.id}>
                      {r.job_title} ({r.career_level})
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-600 uppercase mb-1">Aspiration Type</label>
                <div className="flex gap-3">
                  <label className="flex items-center gap-2 text-xs text-slate-700 cursor-pointer">
                    <input
                      type="radio"
                      name="aspType"
                      value="PRIMARY"
                      checked={aspirationType === "PRIMARY"}
                      onChange={() => setAspirationType("PRIMARY")}
                    />
                    Primary Goal
                  </label>
                  <label className="flex items-center gap-2 text-xs text-slate-700 cursor-pointer">
                    <input
                      type="radio"
                      name="aspType"
                      value="SECONDARY"
                      checked={aspirationType === "SECONDARY"}
                      onChange={() => setAspirationType("SECONDARY")}
                    />
                    Secondary Goal
                  </label>
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-600 uppercase mb-1">Notes / Objectives</label>
                <textarea
                  value={aspirationNotes}
                  onChange={(e) => setAspirationNotes(e.target.value)}
                  placeholder="Why are you targeting this role?"
                  rows={3}
                  className="w-full px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 text-xs focus:outline-none focus:border-indigo-600"
                />
              </div>

              <div className="flex items-center gap-2 p-3 rounded-lg bg-slate-50 border border-slate-200">
                <input
                  type="checkbox"
                  id="shareCheck"
                  checked={aspirationShare}
                  onChange={(e) => setAspirationShare(e.target.checked)}
                  className="rounded border-slate-300 accent-[var(--rsf-accent)] focus:ring-indigo-600/20"
                />
                <label htmlFor="shareCheck" className="text-xs text-slate-700 cursor-pointer">
                  Share this aspiration with my manager
                </label>
              </div>

              <div className="flex justify-end gap-3 pt-2">
                <button
                  type="button"
                  onClick={() => setShowAspirationModal(false)}
                  className="px-4 py-2 text-xs font-semibold rounded-lg bg-slate-100 text-slate-700 cursor-pointer"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 text-xs font-semibold rounded-lg bg-indigo-600 text-white cursor-pointer"
                >
                  Save Aspiration
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Propose Move Modal */}
      {showMoveModal && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center p-4 z-50">
          <div className="bg-white border border-slate-200 rounded-2xl max-w-md w-full max-h-full overflow-y-auto p-6 shadow-2xl">
            <h3 className="text-lg font-bold text-slate-900 mb-4 flex items-center gap-2">
              <GitFork className="w-5 h-5 text-indigo-700" />
              Propose Official Career Move
            </h3>
            <form onSubmit={handleProposeMove} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-600 uppercase mb-1">Target Role</label>
                <select
                  value={moveToRoleId}
                  onChange={(e) => setMoveToRoleId(e.target.value)}
                  required
                  className="w-full px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 text-sm focus:outline-none focus:border-indigo-600"
                >
                  {roles.map((r) => (
                    <option key={r.id} value={r.id}>
                      {r.job_title} ({r.career_level})
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-600 uppercase mb-1">Justification & Notes</label>
                <textarea
                  value={moveNotes}
                  onChange={(e) => setMoveNotes(e.target.value)}
                  placeholder="Rationale, readiness context, business endorsement..."
                  rows={3}
                  className="w-full px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 text-xs focus:outline-none focus:border-indigo-600"
                />
              </div>

              <div className="p-3 rounded-lg bg-slate-50 border border-slate-200 text-xs text-slate-600">
                <p>
                  <strong>Governance Policy:</strong> This action submits a formal move proposal. Role assignment updates only after authorized HR administrator review and approval.
                </p>
              </div>

              <div className="flex justify-end gap-3 pt-2">
                <button
                  type="button"
                  onClick={() => setShowMoveModal(false)}
                  className="px-4 py-2 text-xs font-semibold rounded-lg bg-slate-100 text-slate-700 cursor-pointer"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 text-xs font-semibold rounded-lg bg-indigo-600 text-white cursor-pointer"
                >
                  Submit Proposal
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

export default function CareerMobilityPage() {
  return (
    <Suspense
      fallback={
        <div className="p-8 text-center text-xs text-slate-600">
          Loading Career Mobility Hub...
        </div>
      }
    >
      <CareerMobilityContent />
    </Suspense>
  );
}
