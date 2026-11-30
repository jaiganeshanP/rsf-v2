"use client";

import { useState, useEffect, Suspense } from "react";
import { useSearchParams } from "next/navigation";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api, apiFetch, getAuthToken, API_BASE, type UserOut } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { PersonalizedGreeting } from "@/components/PersonalizedGreeting";
import {
  Briefcase,
  Users,
  TrendingUp,
  AlertTriangle,
  CheckCircle2,
  XCircle,
  Clock,
  Sparkles,
  ArrowRight,
  ShieldCheck,
  FileText,
  UserCheck,
  Send,
  Plus,
  UserMinus,
  Calendar,
  AlertCircle,
  Building2,
} from "lucide-react";

const plansPath = "/api/v1/planning/plans";
const field = "rounded-lg border border-slate-300 bg-white p-2 text-sm dark:border-slate-700 dark:bg-slate-800 dark:text-white";
const button = "rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200 dark:hover:bg-slate-700 disabled:opacity-50 cursor-pointer";
const approvalRoles = ["super_admin", "platform_admin", "org_admin", "hr_admin"];
const planningRoles = [...approvalRoles, "manager", "executive", "analyst"];

type PlanSummary = { id: string; name: string; status: string };
type ScenarioComparison = {
  plan_1: PlanSummary;
  plan_2: PlanSummary;
  headcount_delta: number;
  external_hires_delta: number;
};
type Plan = PlanSummary & {
  planning_horizon_months: number;
  total_current_headcount: number;
  total_planned_headcount: number;
  total_external_hires: number;
  simplification_notice: string;
  roles: {
    role_id: string; job_title: string; current_headcount: number; planned_headcount: number;
    confirmed_exits?: number;
    annual_attrition_rate: number; expected_exits: number; external_hires_needed: number;
    net_positions_to_fill?: number;
  }[];
  skills: {
    skill_id: string; skill_name: string; growth_adjustment: number;
    adjusted_planned_demand: number; supply: number; shortfall: number; risk_rating: string; confidence: string;
  }[];
};

type PendingApproval = {
  id: number;
  posting_uid: string;
  company_id: string;
  company_name: string;
  title: string;
  department: string;
  headcount: number;
  source_type: string;
  hiring_justification: string;
  responsibilities: string;
  approval_status: string;
  created_by: string;
  created_at: string;
};

type ResignationItem = {
  id: number;
  resignation_uid: string;
  company_id: string;
  employee_id: string;
  employee_name: string;
  role_id: string;
  role_title: string;
  department_id: string;
  department_name: string;
  resignation_date: string;
  last_working_date: string;
  replacement_deadline: string;
  status: string;
  reason?: string;
  created_at: string;
};

function savePlan(path: string, method: "POST" | "PUT", data?: unknown) {
  return apiFetch<Plan>(path, {
    method,
    headers: { "Content-Type": "application/json" },
    body: data === undefined ? undefined : JSON.stringify(data),
  });
}

function exportPlan(plan: Plan) {
  const url = URL.createObjectURL(new Blob([JSON.stringify(plan, null, 2)], { type: "application/json" }));
  const link = document.createElement("a");
  link.href = url;
  link.download = `${plan.id}.json`;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function Plans({ user, company }: { user: UserOut; company: string }) {
  const [selected, setSelected] = useState("");
  const [comparisonId, setComparisonId] = useState("");
  const [approve, setApprove] = useState(false);
  const [notice, setNotice] = useState<string | null>(null);
  const [executionRole, setExecutionRole] = useState("");

  // Modal state for Create IJP from Plan
  const [ijpModalOpen, setIjpModalOpen] = useState(false);
  const [targetRoleForIjp, setTargetRoleForIjp] = useState<any>(null);
  const [justification, setJustification] = useState("");
  const [responsibilities, setResponsibilities] = useState("");
  const [headcountReq, setHeadcountReq] = useState(1);
  const [submittingIjp, setSubmittingIjp] = useState(false);

  // Modal state for Record Resignation
  const [resignationModalOpen, setResignationModalOpen] = useState(false);
  const [selectedEmpId, setSelectedEmpId] = useState("");
  const todayStr = new Date().toISOString().slice(0, 10);
  const defaultLwd = new Date(Date.now() + 30 * 24 * 60 * 60 * 1000).toISOString().slice(0, 10);
  const [resDate, setResDate] = useState(todayStr);
  const [lwd, setLwd] = useState(defaultLwd);
  const [deadline, setDeadline] = useState(defaultLwd);
  const [resReason, setResReason] = useState("Voluntary career transition with 30-day notice.");
  const [submittingRes, setSubmittingRes] = useState(false);

  // Multi-Factor Succession Decision Engine State
  const [simRole, setSimRole] = useState("R001");
  const [simIncumbentId, setSimIncumbentId] = useState("");
  const [simThreshold, setSimThreshold] = useState(70);
  const [simDeadlineDays, setSimDeadlineDays] = useState(30);
  const [simResults, setSimResults] = useState<any>(null);
  const [simulating, setSimulating] = useState(false);

  // Intelligent Strategic Workforce Allocation Studio State
  const searchParams = useSearchParams();
  const paramShortage = searchParams.get("shortage");
  const paramRoleId = searchParams.get("role_id");
  const paramRoleName = searchParams.get("role");
  const paramDeptId = searchParams.get("department_id");
  const paramAction = searchParams.get("action");
  const [ijpAutoTriggered, setIjpAutoTriggered] = useState(false);
  const [allocTargetHeadcount, setAllocTargetHeadcount] = useState(20);
  const [allocHorizonMonths, setAllocHorizonMonths] = useState(12);
  const [allocObjectives, setAllocObjectives] = useState("Enterprise Platform Expansion, Revenue Growth, AI Transformation");
  const [allocBudgetCap, setAllocBudgetCap] = useState<number | "">("");
  const [allocDeptPriorities, setAllocDeptPriorities] = useState<Record<string, string>>({
    D_ENG: "High",
    D_SALES: "High",
    D_PROD: "Medium",
    D_OPS: "None",
    D_HR: "Low",
  });
  const [allocProjectName, setAllocProjectName] = useState("Cloud Infrastructure Migration");
  const [allocProjectDept, setAllocProjectDept] = useState("D_ENG");
  const [allocProjectHeadcount, setAllocProjectHeadcount] = useState(2);
  const [allocResults, setAllocResults] = useState<any>(null);
  const [computingAlloc, setComputingAlloc] = useState(false);
  const [editedRoleHeadcounts, setEditedRoleHeadcounts] = useState<Record<string, number>>({});
  const [applyingAlloc, setApplyingAlloc] = useState(false);

  useEffect(() => {
    if (paramShortage) {
      setAllocObjectives((prev) =>
        prev.includes(paramShortage) ? prev : `${prev}, Address critical shortage: ${paramShortage}`.replace(/^,\s*/, "")
      );
    }
    if (paramRoleName) {
      setAllocObjectives((prev) =>
        prev.includes(paramRoleName) ? prev : `${prev}, Scale competency capacity for ${paramRoleName}`.replace(/^,\s*/, "")
      );
    }
  }, [paramShortage, paramRoleName]);

  const queryClient = useQueryClient();
  const listKey = ["workforce-plans", user.id, company];
  const listUrl = `${plansPath}?company_id=${encodeURIComponent(company)}`;
  const plans = useQuery({ queryKey: listKey, queryFn: () => apiFetch<PlanSummary[]>(listUrl) });
  const planId = selected || plans.data?.[0]?.id || "";
  const planPath = `${plansPath}/${encodeURIComponent(planId)}`;
  const detail = useQuery({
    queryKey: [...listKey, planId], queryFn: () => apiFetch<Plan>(planPath), enabled: Boolean(planId),
  });
  const plan = detail.data;
  const comparison = useQuery({
    queryKey: [...listKey, "compare", planId, comparisonId],
    queryFn: () => {
      const params = new URLSearchParams({ plan_id_1: planId, plan_id_2: comparisonId });
      return apiFetch<ScenarioComparison>(`${plansPath}/compare?${params}`);
    },
    enabled: Boolean(planId && comparisonId && comparisonId !== planId),
    retry: false,
  });

  // Query company resignations
  const resignationsQuery = useQuery({
    queryKey: ["company-resignations", company],
    queryFn: async () => {
      const token = getAuthToken();
      const res = await fetch(`${API_BASE}/api/v1/planning/resignations?company_id=${encodeURIComponent(company)}`, {
        headers: token ? { Authorization: `Bearer ${token}` } : {},
      });
      if (!res.ok) return [];
      return res.json();
    },
    enabled: Boolean(company),
  });

  // Query company employees for dropdowns
  const companyEmployeesQuery = useQuery({
    queryKey: ["company-employees", company],
    queryFn: async () => {
      const token = getAuthToken();
      const res = await fetch(`${API_BASE}/api/v1/planning/company-employees?company_id=${encodeURIComponent(company)}`, {
        headers: token ? { Authorization: `Bearer ${token}` } : {},
      });
      if (!res.ok) return [];
      return res.json();
    },
    enabled: Boolean(company),
  });

  // Query pending IJP approvals for Platform / Org Admin
  const pendingApprovalsQuery = useQuery({
    queryKey: ["pending-ijp-approvals", company],
    queryFn: async () => {
      const token = getAuthToken();
      const res = await fetch(`${API_BASE}/api/v1/internal-jobs/pending-approvals`, {
        headers: token ? { Authorization: `Bearer ${token}` } : {},
      });
      if (!res.ok) return { pending_approvals: [], total: 0 };
      return res.json();
    },
    enabled: ["super_admin", "platform_admin", "org_admin"].includes(user.role),
  });

  const mutation = useMutation({
    mutationFn: ({ url, method, data }: { url: string; method: "POST" | "PUT"; data?: unknown }) =>
      savePlan(url, method, data),
    onSuccess: (plan) => {
      queryClient.setQueryData([...listKey, plan.id], plan);
      queryClient.setQueryData<PlanSummary[]>(listKey, (items = []) => [
        plan, ...items.filter((item) => item.id !== plan.id),
      ]);
      setSelected(plan.id);
      queryClient.invalidateQueries({ queryKey: [...listKey, "compare"] });
      setApprove(false);
    },
  });
  const execution = useMutation({
    mutationFn: ({ roleId, employeeId, action }: { roleId: string; employeeId: string; action: "reskill" | "redeploy" }) =>
      apiFetch<{ action: string; record_id: string }>(`${planPath}/roles/${encodeURIComponent(roleId)}/actions`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ employee_id: employeeId, action }),
      }),
  });

  const handleOpenIjpModal = (role: any) => {
    setTargetRoleForIjp(role);
    const unfulfilled = role.net_positions_to_fill ?? Math.max(1, role.planned_headcount - role.current_headcount);
    setHeadcountReq(unfulfilled > 0 ? unfulfilled : 1);
    setJustification(`Authorized requisition for ${role.job_title} to meet strategic headcount requirements under ${plan?.name || planId}.`);
    setResponsibilities(`Execute domain deliverables, lead critical technical competencies, and manage operational goals for ${role.job_title}.`);
    setIjpModalOpen(true);
  };

  useEffect(() => {
    if (paramAction === "create_ijp" && !ijpAutoTriggered && plan?.roles) {
      setIjpAutoTriggered(true);
      const targetRole = plan.roles.find(
        (r) =>
          (paramRoleId && r.role_id === paramRoleId) ||
          (paramRoleName && r.job_title?.toLowerCase() === paramRoleName.toLowerCase())
      );
      if (targetRole) {
        const unfulfilled = targetRole.net_positions_to_fill ?? Math.max(0, targetRole.planned_headcount - targetRole.current_headcount);
        if (targetRole.planned_headcount > 0 && unfulfilled > 0) {
          handleOpenIjpModal(targetRole);
        } else {
          setNotice(
            `Workforce Demand Notice: No unfulfilled demand exists for "${targetRole.job_title}" in active plan (${plan.name}). Planned: ${targetRole.planned_headcount}, Current: ${targetRole.current_headcount}. Increase planned headcount or accept strategic allocation to create requisitions.`
          );
        }
      } else if (paramRoleName || paramRoleId) {
        setNotice(
          `Role "${paramRoleName || paramRoleId}" is not yet configured in active plan (${plan.name}). Add the role or accept a strategic allocation to establish demand first.`
        );
      }
    }
  }, [paramAction, paramRoleId, paramRoleName, plan, ijpAutoTriggered]);

  const handleSubmitIjp = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!targetRoleForIjp || !planId) return;
    setSubmittingIjp(true);
    try {
      const token = getAuthToken();
      const res = await fetch(`${API_BASE}/api/v1/internal-jobs/from-plan`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify({
          plan_id: planId,
          role_id: targetRoleForIjp.role_id,
          headcount: headcountReq,
          hiring_justification: justification.trim(),
          responsibilities: responsibilities.trim(),
          location: "Hybrid",
          employment_type: "Full-time",
        }),
      });

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || "Failed to create internal job posting.");
      }

      setNotice(`Internal Job Posting for "${targetRoleForIjp.job_title}" submitted and routed to Platform Admin for authorization.`);
      setIjpModalOpen(false);
      queryClient.invalidateQueries({ queryKey: ["pending-ijp-approvals"] });
    } catch (err: any) {
      setNotice(`Error creating IJP: ${err.message}`);
    } finally {
      setSubmittingIjp(false);
    }
  };

  const handleRecordResignationSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedEmpId) return;
    setSubmittingRes(true);
    try {
      const token = getAuthToken();
      const res = await fetch(`${API_BASE}/api/v1/planning/resignations?company_id=${encodeURIComponent(company)}`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify({
          employee_id: selectedEmpId,
          resignation_date: resDate,
          last_working_date: lwd,
          replacement_deadline: deadline,
          reason: resReason.trim(),
        }),
      });

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || "Failed to record resignation.");
      }

      const resData = await res.json();
      setNotice(`Confirmed resignation recorded for ${resData.employee_name}. Replacement demand has been automatically updated in the workforce plan without artificial target inflation.`);
      setResignationModalOpen(false);
      queryClient.invalidateQueries({ queryKey: ["company-resignations"] });
      queryClient.invalidateQueries({ queryKey: ["company-employees"] });
      queryClient.invalidateQueries({ queryKey: listKey });
    } catch (err: any) {
      setNotice(`Error recording resignation: ${err.message}`);
    } finally {
      setSubmittingRes(false);
    }
  };

  const handleApprovePosting = async (postingId: number) => {
    try {
      const token = getAuthToken();
      const res = await fetch(`${API_BASE}/api/v1/internal-jobs/${postingId}/approve`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify({ admin_comments: "Authorized against workforce plan requirements." }),
      });
      if (res.ok) {
        setNotice("Internal Job Posting successfully approved and published! Notifications dispatched to eligible employees.");
        queryClient.invalidateQueries({ queryKey: ["pending-ijp-approvals"] });
      }
    } catch (err: any) {
      setNotice(`Error approving IJP: ${err.message}`);
    }
  };

  const handleRunSuccessionEval = async () => {
    setSimulating(true);
    try {
      const token = getAuthToken();
      const res = await fetch(`${API_BASE}/api/v1/planning/succession/evaluate?company_id=${encodeURIComponent(company)}`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify({
          role_id: simRole,
          resigning_employee_id: simIncumbentId || null,
          replacement_deadline_days: Number(simDeadlineDays),
          readiness_threshold: Number(simThreshold),
        }),
      });

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || "Succession evaluation failed.");
      }

      const data = await res.json();
      setSimResults(data);
    } catch (err: any) {
      setNotice(`Succession evaluation error: ${err.message}`);
    } finally {
      setSimulating(false);
    }
  };

  const handleRunAllocation = async (customPayload?: any) => {
    setComputingAlloc(true);
    try {
      const token = getAuthToken();
      const payload = customPayload || {
        target_headcount: Number(allocTargetHeadcount),
        planning_horizon_months: Number(allocHorizonMonths),
        business_objectives: allocObjectives.split(",").map(s => s.trim()).filter(Boolean),
        department_priorities: allocDeptPriorities,
        upcoming_projects: allocProjectName ? [{
          name: allocProjectName,
          department_id: allocProjectDept,
          required_headcount: Number(allocProjectHeadcount),
        }] : [],
        budget_constraint: allocBudgetCap ? Number(allocBudgetCap) : undefined,
      };

      const res = await fetch(`${API_BASE}/api/v1/planning/allocation/recommend?company_id=${encodeURIComponent(company)}`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify(payload),
      });

      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || "Workforce allocation calculation failed.");
      }

      const data = await res.json();
      setAllocResults(data);

      const headcounts: Record<string, number> = {};
      data.role_allocations?.forEach((r: any) => {
        headcounts[r.role_id] = r.recommended_planned_headcount;
      });
      setEditedRoleHeadcounts(headcounts);
    } catch (err: any) {
      setNotice(`Allocation error: ${err.message}`);
    } finally {
      setComputingAlloc(false);
    }
  };

  const handleAcceptAllocation = async () => {
    if (!planId) {
      setNotice("No active workforce plan selected to update.");
      return;
    }
    setApplyingAlloc(true);
    try {
      const token = getAuthToken();
      const res = await fetch(`${API_BASE}/api/v1/planning/allocation/accept`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify({
          plan_id: planId,
          role_headcounts: editedRoleHeadcounts,
          notes: `Accepted strategic allocation (Target: ${allocResults?.target_headcount || allocTargetHeadcount} headcount)`,
        }),
      });

      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || "Failed to apply allocation to workforce plan.");
      }

      queryClient.invalidateQueries({ queryKey: listKey });
      queryClient.invalidateQueries({ queryKey: [...listKey, planId] });
      setNotice("Strategic allocation successfully accepted and applied to Workforce Plan role demand rows!");
    } catch (err: any) {
      setNotice(`Apply allocation error: ${err.message}`);
    } finally {
      setApplyingAlloc(false);
    }
  };

  const headcountChange = plan ? plan.total_planned_headcount - plan.total_current_headcount : 0;
  const isPlatformOrOrgAdmin = ["super_admin", "platform_admin", "org_admin"].includes(user.role);
  const isHrOrAdmin = ["super_admin", "platform_admin", "org_admin", "hr_admin"].includes(user.role);

  const activeResignations: ResignationItem[] = resignationsQuery.data || [];

  return (
    <div className="space-y-6">
      <div className="mb-4">
        <PersonalizedGreeting activePersona="executive" showJourneyToggle={false} />
      </div>

      {notice && (
        <div className="rounded-xl border border-emerald-200 bg-emerald-50 p-4 text-sm text-emerald-800 dark:border-emerald-900/60 dark:bg-emerald-950/40 dark:text-emerald-300 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <CheckCircle2 size={16} />
            <span>{notice}</span>
          </div>
          <button onClick={() => setNotice(null)} className="text-xs font-bold underline cursor-pointer">Dismiss</button>
        </div>
      )}

      {/* Strategic Capacity Allocation Architecture & Intelligent Studio */}
      <div className="rounded-2xl border border-indigo-200 bg-white p-6 shadow-sm dark:border-zinc-800 dark:bg-zinc-900 space-y-5">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 border-b border-slate-100 dark:border-zinc-800 pb-4">
          <div className="space-y-1">
            <h3 className="text-base font-bold text-[#F3F4F6] flex items-center gap-2">
              <Sparkles className="w-5 h-5 text-indigo-600 dark:text-indigo-400" />
              Strategic Capacity Allocation Architecture &amp; Intelligent Studio
            </h3>
            <p className="text-xs text-slate-500">
              Recommend organizational headcount distribution across departments and roles based on strategic business objectives, growth priorities, upcoming projects, and budget limits.
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={() => {
                setAllocTargetHeadcount(20);
                setAllocHorizonMonths(12);
                setAllocObjectives("Enterprise Platform Expansion, Revenue Growth, AI Transformation");
                setAllocBudgetCap("");
                setAllocDeptPriorities({
                  D_ENG: "High",
                  D_SALES: "High",
                  D_PROD: "Medium",
                  D_OPS: "None",
                  D_HR: "Low",
                });
                setAllocProjectName("Cloud Infrastructure Migration");
                setAllocProjectDept("D_ENG");
                setAllocProjectHeadcount(2);
                handleRunAllocation({
                  target_headcount: 20,
                  planning_horizon_months: 12,
                  business_objectives: ["Enterprise Platform Expansion", "Revenue Growth", "AI Transformation"],
                  department_priorities: { D_ENG: "High", D_SALES: "High", D_PROD: "Medium", D_OPS: "None", D_HR: "Low" },
                  upcoming_projects: [{ name: "Cloud Infrastructure Migration", department_id: "D_ENG", required_headcount: 2 }],
                });
              }}
              className="rounded-lg bg-indigo-50 hover:bg-indigo-100 text-indigo-700 dark:bg-indigo-950 dark:text-indigo-300 px-3 py-1.5 text-xs font-semibold cursor-pointer"
            >
              Preset: 10 to 20 Growth
            </button>
            <button
              type="button"
              onClick={() => {
                setAllocBudgetCap("");
                setAllocTargetHeadcount(20);
                setAllocObjectives("");
                setAllocDeptPriorities({});
                setAllocProjectName("");
                handleRunAllocation({
                  target_headcount: 20,
                  planning_horizon_months: 12,
                  business_objectives: [],
                  department_priorities: {},
                  upcoming_projects: [],
                });
              }}
              className="rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-700 dark:bg-zinc-800 dark:text-zinc-300 px-3 py-1.5 text-xs font-medium cursor-pointer"
            >
              Preset: Insufficient Info
            </button>
            <button
              type="button"
              onClick={() => {
                setAllocBudgetCap(800000);
                setAllocTargetHeadcount(20);
                setAllocObjectives("Platform Expansion");
                setAllocDeptPriorities({ D_ENG: "High", D_SALES: "High" });
                handleRunAllocation({
                  target_headcount: 20,
                  planning_horizon_months: 12,
                  business_objectives: ["Platform Expansion"],
                  department_priorities: { D_ENG: "High", D_SALES: "High" },
                  upcoming_projects: [],
                  budget_constraint: 800000,
                  estimated_cost_per_head: 100000,
                });
              }}
              className="rounded-lg bg-rose-50 hover:bg-rose-100 text-rose-700 dark:bg-rose-950 dark:text-rose-300 px-3 py-1.5 text-xs font-medium cursor-pointer"
            >
              Preset: Budget Conflict
            </button>
          </div>
        </div>

        {/* Inputs Grid */}
        <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-4 gap-4 text-xs">
          <div>
            <label className="block font-semibold text-[#9CA3AF] mb-1">
              Target Headcount *
            </label>
            <input
              type="number"
              min={1}
              value={allocTargetHeadcount}
              onChange={(e) => setAllocTargetHeadcount(Number(e.target.value))}
              className="w-full rounded-lg border border-slate-300 p-2 text-xs font-bold text-indigo-600 dark:border-zinc-700 dark:bg-zinc-800"
            />
          </div>

          <div>
            <label className="block font-semibold text-[#9CA3AF] mb-1">
              Planning Horizon
            </label>
            <select
              value={allocHorizonMonths}
              onChange={(e) => setAllocHorizonMonths(Number(e.target.value))}
              className="w-full rounded-lg border border-slate-300 p-2 text-xs dark:border-zinc-700 dark:bg-zinc-800"
            >
              <option value={12}>12 Months (Annual)</option>
              <option value={24}>24 Months (2-Year)</option>
              <option value={6}>6 Months (H1)</option>
            </select>
          </div>

          <div className="md:col-span-2">
            <label className="block font-semibold text-[#9CA3AF] mb-1">
              Strategic Business Objectives
            </label>
            <input
              type="text"
              value={allocObjectives}
              onChange={(e) => setAllocObjectives(e.target.value)}
              placeholder="e.g. Expand Enterprise SaaS, Launch AI, Scale Sales"
              className="w-full rounded-lg border border-slate-300 p-2 text-xs dark:border-zinc-700 dark:bg-zinc-800"
            />
          </div>

          <div>
            <label className="block font-semibold text-[#9CA3AF] mb-1">
              Financial Budget Limit ($)
            </label>
            <input
              type="number"
              value={allocBudgetCap}
              onChange={(e) => setAllocBudgetCap(e.target.value ? Number(e.target.value) : "")}
              placeholder="Optional cap (e.g. 1500000)"
              className="w-full rounded-lg border border-slate-300 p-2 text-xs dark:border-zinc-700 dark:bg-zinc-800"
            />
          </div>

          <div>
            <label className="block font-semibold text-[#9CA3AF] mb-1">
              Upcoming Project Workload
            </label>
            <input
              type="text"
              value={allocProjectName}
              onChange={(e) => setAllocProjectName(e.target.value)}
              placeholder="Project Name"
              className="w-full rounded-lg border border-slate-300 p-2 text-xs dark:border-zinc-700 dark:bg-zinc-800"
            />
          </div>

          <div>
            <label className="block font-semibold text-[#9CA3AF] mb-1">
              Project Target Dept &amp; Heads
            </label>
            <div className="flex gap-2">
              <select
                value={allocProjectDept}
                onChange={(e) => setAllocProjectDept(e.target.value)}
                className="w-2/3 rounded-lg border border-slate-300 p-2 text-xs dark:border-zinc-700 dark:bg-zinc-800"
              >
                <option value="D_ENG">Engineering</option>
                <option value="D_SALES">Sales &amp; BD</option>
                <option value="D_PROD">Product &amp; Design</option>
                <option value="D_OPS">Operations</option>
                <option value="D_HR">Human Resources</option>
              </select>
              <input
                type="number"
                min={1}
                max={10}
                value={allocProjectHeadcount}
                onChange={(e) => setAllocProjectHeadcount(Number(e.target.value))}
                className="w-1/3 rounded-lg border border-slate-300 p-2 text-xs dark:border-zinc-700 dark:bg-zinc-800"
              />
            </div>
          </div>

          <div className="flex items-end">
            <button
              type="button"
              onClick={() => handleRunAllocation()}
              disabled={computingAlloc}
              className="w-full inline-flex items-center justify-center gap-1.5 rounded-lg bg-indigo-600 text-white px-4 py-2 text-xs font-semibold hover:bg-indigo-700 disabled:opacity-50 cursor-pointer shadow-xs"
            >
              <Sparkles size={13} />
              {computingAlloc ? "Analyzing Capacity..." : "Generate Strategic Allocation"}
            </button>
          </div>
        </div>

        {/* Department Priorities Row */}
        <div className="pt-2 border-t border-slate-100 dark:border-zinc-800">
          <label className="block text-xs font-bold text-[#F3F4F6] mb-2">
            Department Growth Priorities:
          </label>
          <div className="grid grid-cols-2 sm:grid-cols-5 gap-3 text-xs">
            {[
              { id: "D_ENG", name: "Engineering" },
              { id: "D_SALES", name: "Sales & BD" },
              { id: "D_PROD", name: "Product & Design" },
              { id: "D_OPS", name: "Operations" },
              { id: "D_HR", name: "Human Resources" },
            ].map((dept) => (
              <div key={dept.id} className="p-2.5 rounded-xl border border-slate-200 bg-slate-50 dark:border-zinc-800 dark:bg-zinc-800/60 space-y-1">
                <span className="font-semibold text-[#F3F4F6] block truncate">{dept.name}</span>
                <select
                  value={allocDeptPriorities[dept.id] || "Medium"}
                  onChange={(e) => setAllocDeptPriorities({ ...allocDeptPriorities, [dept.id]: e.target.value })}
                  className="w-full rounded border border-slate-300 p-1 text-[11px] font-semibold dark:border-zinc-700 dark:bg-zinc-900"
                >
                  <option value="High">High Growth (3x)</option>
                  <option value="Medium">Medium (1.5x)</option>
                  <option value="Low">Low (0.5x)</option>
                  <option value="None">None (Zero Growth)</option>
                </select>
              </div>
            ))}
          </div>
        </div>

        {/* Results Studio */}
        {allocResults && (
          <div className="mt-4 pt-4 border-t border-indigo-100 dark:border-zinc-800 space-y-4">
            {/* Status Alert */}
            {allocResults.status === "INSUFFICIENT_INFORMATION" ? (
              <div className="p-4 rounded-xl border border-amber-300 bg-amber-50 dark:border-amber-900/60 dark:bg-amber-950/40 text-amber-900 dark:text-amber-200 text-xs space-y-2">
                <div className="flex items-center gap-2 font-bold text-sm">
                  <AlertCircle size={16} className="text-amber-600" /> Insufficient Business Information State
                </div>
                <p>{allocResults.summary_rationale}</p>
                <ul className="list-disc list-inside space-y-0.5 text-slate-700 dark:text-zinc-300 pt-1">
                  {allocResults.constraint_audit?.map((item: string, idx: number) => (
                    <li key={idx}>{item}</li>
                  ))}
                </ul>
              </div>
            ) : allocResults.status === "BUDGET_CONFLICT" || allocResults.status === "CAPACITY_CONFLICT" ? (
              <div className="p-4 rounded-xl border border-rose-300 bg-rose-50 dark:border-rose-900/60 dark:bg-rose-950/40 text-rose-950 dark:text-rose-200 text-xs space-y-2">
                <div className="flex items-center gap-2 font-bold text-sm">
                  <AlertTriangle size={16} className="text-rose-600" /> Constraint Conflict Detected
                </div>
                {allocResults.constraint_audit?.map((note: string, idx: number) => (
                  <p key={idx} className="font-semibold">{note}</p>
                ))}
                <p className="text-slate-600 dark:text-zinc-300">{allocResults.summary_rationale}</p>
              </div>
            ) : (
              <div className="p-4 rounded-xl border border-emerald-300 bg-emerald-50/70 dark:border-emerald-900/60 dark:bg-emerald-950/30 text-emerald-950 dark:text-emerald-200 text-xs flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                <div className="flex items-center gap-2 font-bold text-sm">
                  <CheckCircle2 size={16} className="text-emerald-600" /> Strategic Capacity Allocation Reconciled &amp; Feasible
                </div>
                <span className="font-semibold text-emerald-800 dark:text-emerald-300">
                  Target: {allocResults.target_headcount} · Net Growth: +{allocResults.net_additional_headcount} · Total Demand: {allocResults.total_positions_to_fill}
                </span>
              </div>
            )}

            {allocResults.status !== "INSUFFICIENT_INFORMATION" && (
              <>
                {/* Metric Summary Cards */}
                <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3 text-xs">
                  <div className="p-3 rounded-xl border border-slate-200 bg-slate-50 dark:border-zinc-800 dark:bg-zinc-800">
                    <p className="text-[11px] text-slate-500">Current Team</p>
                    <p className="text-lg font-bold text-[#F3F4F6]">{allocResults.current_headcount}</p>
                  </div>
                  <div className="p-3 rounded-xl border border-indigo-200 bg-indigo-50 dark:border-indigo-900 dark:bg-indigo-950/40">
                    <p className="text-[11px] text-indigo-700 dark:text-indigo-300 font-semibold">Target Headcount</p>
                    <p className="text-lg font-bold text-indigo-950 dark:text-white">{allocResults.target_headcount}</p>
                  </div>
                  <div className="p-3 rounded-xl border border-slate-200 bg-slate-50 dark:border-zinc-800 dark:bg-zinc-800">
                    <p className="text-[11px] text-slate-500">Net Growth</p>
                    <p className="text-lg font-bold text-indigo-600 dark:text-indigo-400">+{allocResults.net_additional_headcount}</p>
                  </div>
                  <div className="p-3 rounded-xl border border-rose-200 bg-rose-50 dark:border-rose-900 dark:bg-rose-950/40">
                    <p className="text-[11px] text-rose-700 dark:text-rose-300 font-semibold">Replacements</p>
                    <p className="text-lg font-bold text-rose-800 dark:text-rose-200">{allocResults.total_replacement_requirement}</p>
                  </div>
                  <div className="p-3 rounded-xl border border-purple-200 bg-purple-50 dark:border-purple-900 dark:bg-purple-950/40">
                    <p className="text-[11px] text-purple-700 dark:text-purple-300 font-semibold">Internal Mobility</p>
                    <p className="text-lg font-bold text-purple-800 dark:text-purple-200">{allocResults.total_internal_mobility}</p>
                  </div>
                  <div className="p-3 rounded-xl border border-amber-200 bg-amber-50 dark:border-amber-900 dark:bg-amber-950/40">
                    <p className="text-[11px] text-amber-700 dark:text-amber-300 font-semibold">External Hires</p>
                    <p className="text-lg font-bold text-amber-800 dark:text-amber-200">{allocResults.total_external_hires}</p>
                  </div>
                </div>

                {/* Mathematical Decomposition & Proof Card */}
                <div className="rounded-xl bg-slate-50 dark:bg-zinc-800/60 p-3 border border-white/10 text-xs text-slate-700 dark:text-zinc-200 flex flex-col md:flex-row md:items-center md:justify-between gap-3 shadow-xs">
                  <div className="flex items-center gap-2">
                    <span className="px-2 py-0.5 rounded bg-indigo-100 text-indigo-800 dark:bg-indigo-950 dark:text-indigo-300 font-bold text-[11px]">
                      Mathematical Proof
                    </span>
                    <span>
                      Net Growth (+{allocResults.net_additional_headcount}) + Replacements ({allocResults.total_replacement_requirement}) = <strong>{allocResults.total_positions_to_fill} Positions to Fill</strong>. 
                      Minus Internal Mobility ({allocResults.total_internal_mobility}) = <strong>{allocResults.total_external_hires} External Hiring Requisitions</strong>.
                    </span>
                  </div>
                  <div className="text-[11px] font-semibold text-indigo-700 dark:text-indigo-300 shrink-0">
                    Baseline ({allocResults.current_headcount}) + External ({allocResults.total_external_hires}) - Exits ({allocResults.total_replacement_requirement}) = {allocResults.target_headcount} Target Headcount
                  </div>
                </div>

                {/* Department Allocations Table */}
                <div className="space-y-2">
                  <h4 className="text-xs font-bold text-[#F3F4F6] flex items-center gap-1.5">
                    <Building2 size={14} className="text-indigo-600" /> Recommended Department-Wise Allocation
                  </h4>
                  <div className="overflow-x-auto rounded-xl border border-white/10">
                    <table className="w-full text-left text-xs text-slate-600 dark:text-zinc-300">
                      <thead className="bg-slate-50 text-[11px] font-bold uppercase text-slate-700 dark:bg-zinc-800 dark:text-zinc-300">
                        <tr>
                          <th className="p-3">Department</th>
                          <th className="p-3">Priority</th>
                          <th className="p-3 text-center">Current</th>
                          <th className="p-3 text-center">Confirmed Exits</th>
                          <th className="p-3 text-center">Recommended Target</th>
                          <th className="p-3 text-center">Net Growth</th>
                          <th className="p-3 text-center">Replacement</th>
                          <th className="p-3 text-center">Total To Fill</th>
                          <th className="p-3">Strategic Rationale</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-100 dark:divide-zinc-800">
                        {allocResults.department_allocations?.map((d: any) => (
                          <tr key={d.department_id} className="hover:bg-slate-50/50 dark:hover:bg-zinc-850">
                            <td className="p-3 font-bold text-[#F3F4F6]">{d.department_name}</td>
                            <td className="p-3">
                              <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                                d.growth_priority === "High" ? "bg-indigo-100 text-indigo-800 dark:bg-indigo-950 dark:text-indigo-300" :
                                d.growth_priority === "None" ? "bg-slate-100 text-slate-600 dark:bg-zinc-800 dark:text-zinc-400" :
                                "bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-300"
                              }`}>
                                {d.growth_priority}
                              </span>
                            </td>
                            <td className="p-3 text-center font-semibold">{d.current_headcount}</td>
                            <td className="p-3 text-center text-rose-600 font-semibold">{d.confirmed_exits || 0}</td>
                            <td className="p-3 text-center font-bold text-indigo-600 dark:text-indigo-400">{d.recommended_planned_headcount}</td>
                            <td className="p-3 text-center font-semibold">+{d.net_growth}</td>
                            <td className="p-3 text-center font-semibold text-rose-600">{d.replacement_requirement}</td>
                            <td className="p-3 text-center font-bold">{d.total_positions_to_fill}</td>
                            <td className="p-3 text-[11px] text-slate-500 leading-relaxed">{d.business_rationale}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>

                {/* Role Allocation Fine-Tuning & Review Table */}
                <div className="space-y-2">
                  <div className="flex items-center justify-between">
                    <h4 className="text-xs font-bold text-[#F3F4F6] flex items-center gap-1.5">
                      <Users size={14} className="text-indigo-600" /> Role-Wise Recommended Headcount &amp; HR Fine-Tuning
                    </h4>
                    <span className="text-[11px] text-slate-400">HR can adjust recommended targets prior to acceptance</span>
                  </div>

                  <div className="overflow-x-auto rounded-xl border border-white/10">
                    <table className="w-full text-left text-xs text-slate-600 dark:text-zinc-300">
                      <thead className="bg-slate-50 text-[11px] font-bold uppercase text-slate-700 dark:bg-zinc-800 dark:text-zinc-300">
                        <tr>
                          <th className="p-3">Role Title</th>
                          <th className="p-3">Department</th>
                          <th className="p-3 text-center">Current</th>
                          <th className="p-3 text-center">Exits</th>
                          <th className="p-3 text-center">Target Planned</th>
                          <th className="p-3 text-center">Total To Fill</th>
                          <th className="p-3 text-center">Internal Mobility</th>
                          <th className="p-3 text-center">External Hires</th>
                          <th className="p-3">Business Explanation</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-100 dark:divide-zinc-800">
                        {allocResults.role_allocations?.map((r: any) => (
                          <tr key={r.role_id} className="hover:bg-slate-50/50 dark:hover:bg-zinc-850">
                            <td className="p-3 font-bold text-[#F3F4F6]">{r.role_title}</td>
                            <td className="p-3 text-slate-500">{r.department_name}</td>
                            <td className="p-3 text-center">{r.current_headcount}</td>
                            <td className="p-3 text-center text-rose-600 font-semibold">{r.confirmed_exits || 0}</td>
                            <td className="p-3 text-center">
                              <input
                                type="number"
                                min={r.current_headcount - (r.confirmed_exits || 0)}
                                value={editedRoleHeadcounts[r.role_id] ?? r.recommended_planned_headcount}
                                onChange={(e) => {
                                  const val = Number(e.target.value);
                                  setEditedRoleHeadcounts({ ...editedRoleHeadcounts, [r.role_id]: val });
                                }}
                                className="w-16 rounded border border-indigo-300 p-1 text-center font-bold text-indigo-600 dark:border-indigo-700 dark:bg-zinc-900"
                              />
                            </td>
                            <td className="p-3 text-center font-bold text-indigo-600">
                              {Math.max(0, (editedRoleHeadcounts[r.role_id] ?? r.recommended_planned_headcount) - (r.current_headcount - (r.confirmed_exits || 0)))}
                            </td>
                            <td className="p-3 text-center text-purple-700 font-semibold">{r.internal_mobility_target}</td>
                            <td className="p-3 text-center font-semibold text-amber-700">{r.external_hires_target}</td>
                            <td className="p-3 text-[11px] text-slate-500 leading-relaxed">{r.business_rationale}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>

                {/* Internal Mobility & Source Shortage Alerts */}
                {allocResults.internal_mobility_opportunities?.length > 0 && (
                  <div className="space-y-2">
                    <h4 className="text-xs font-bold text-[#F3F4F6] flex items-center gap-1.5">
                      <UserCheck size={14} className="text-purple-600" /> Internal Mobility &amp; Upskilling Opportunities
                    </h4>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                      {allocResults.internal_mobility_opportunities.map((mob: any, idx: number) => (
                        <div key={idx} className="p-3.5 rounded-xl border border-purple-200 bg-purple-50/50 dark:border-purple-900/50 dark:bg-purple-950/30 text-xs space-y-2">
                          <div className="flex items-center justify-between">
                            <span className="font-bold text-[#F3F4F6]">{mob.candidate_name}</span>
                            <span className="px-2 py-0.5 rounded bg-purple-100 text-purple-800 dark:bg-purple-900 dark:text-purple-200 text-[10px] font-bold">
                              {mob.recommendation_type.replace('_', ' ')} · {mob.readiness_percent.toFixed(0)}% Match
                            </span>
                          </div>
                          <p className="text-slate-600 dark:text-zinc-300 text-[11px]">
                            <strong>Transition Pathway:</strong> {mob.source_role_title} ({mob.source_department_name}) → {mob.target_role_title} ({mob.target_department_name})
                          </p>
                          {mob.creates_source_shortage && (
                            <div className="p-2 rounded-lg border border-amber-300 bg-amber-50 dark:border-amber-900 dark:bg-amber-950/60 text-amber-900 dark:text-amber-200 text-[11px] flex items-start gap-1.5 font-medium">
                              <AlertTriangle size={14} className="text-amber-600 shrink-0 mt-0.5" />
                              <span>{mob.source_shortage_warning}</span>
                            </div>
                          )}
                          <p className="text-[11px] text-slate-500 italic">{mob.business_reason}</p>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* HR Acceptance Action Box */}
                <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 p-4 rounded-xl border border-indigo-200 bg-indigo-50/70 dark:border-indigo-900/60 dark:bg-indigo-950/40">
                  <div className="space-y-0.5">
                    <p className="text-xs font-bold text-indigo-950 dark:text-indigo-200">
                      Commit Recommended Allocations to Active Workforce Plan
                    </p>
                    <p className="text-[11px] text-indigo-900/80 dark:text-indigo-300">
                      Populates the planned headcount rows in the Role Demand table below, recalculating net unfulfilled positions and enabling Create IJP.
                    </p>
                  </div>
                  <button
                    type="button"
                    onClick={handleAcceptAllocation}
                    disabled={applyingAlloc || !planId}
                    className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 text-xs font-bold shadow-xs cursor-pointer disabled:opacity-50"
                  >
                    <CheckCircle2 size={14} />
                    {applyingAlloc ? "Updating Plan Demand..." : "Accept & Apply to Workforce Plan"}
                  </button>
                </div>
              </>
            )}
          </div>
        )}
      </div>

      {/* Platform Admin Approvals Queue */}
      {isPlatformOrOrgAdmin && (pendingApprovalsQuery.data?.total || 0) > 0 && (
        <div className="rounded-2xl border border-amber-300 bg-amber-50/70 p-6 shadow-sm dark:border-amber-900/60 dark:bg-amber-950/30">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <ShieldCheck className="w-5 h-5 text-amber-700 dark:text-amber-400" />
              <h3 className="text-base font-bold text-amber-950 dark:text-amber-200">
                Pending IJP Requisitions Awaiting Governance Authorization ({pendingApprovalsQuery.data?.total})
              </h3>
            </div>
            <span className="text-xs font-semibold text-amber-800 dark:text-amber-300">Governance Review Required</span>
          </div>

          <div className="space-y-3">
            {pendingApprovalsQuery.data?.pending_approvals.map((req: PendingApproval) => (
              <div key={req.id} className="rounded-xl border border-amber-200 bg-white p-4 shadow-xs dark:border-zinc-800 dark:bg-zinc-900 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
                <div className="space-y-1">
                  <div className="flex items-center gap-2">
                    <span className="font-bold text-[#F3F4F6] text-sm">{req.title}</span>
                    <span className="rounded bg-slate-100 px-2 py-0.5 text-[11px] font-semibold text-slate-700 dark:bg-slate-800 dark:text-slate-300">
                      {req.department}
                    </span>
                    <span className="rounded bg-indigo-50 px-2 py-0.5 text-[11px] font-bold text-indigo-700 dark:bg-indigo-950 dark:text-indigo-300">
                      Open Positions: {req.headcount}
                    </span>
                  </div>
                  <p className="text-xs text-[#9CA3AF]">
                    <strong>Business Justification:</strong> {req.hiring_justification}
                  </p>
                  <p className="text-[11px] text-slate-400">
                    Originated from Strategic Workforce Planning by {req.created_by} · Requisition Reference: {req.posting_uid}
                  </p>
                </div>

                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => handleApprovePosting(req.id)}
                    className="inline-flex items-center gap-1.5 rounded-lg bg-emerald-600 px-3.5 py-1.5 text-xs font-semibold text-white hover:bg-emerald-700 cursor-pointer shadow-xs"
                  >
                    <CheckCircle2 size={13} /> Authorize &amp; Publish
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Plan Header & Selector */}
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-zinc-800 dark:bg-zinc-900 space-y-4">
        <form className="flex flex-wrap items-end gap-3" onSubmit={(event) => {
          event.preventDefault();
          const form = new FormData(event.currentTarget);
          const name = String(form.get("name")).trim();
          if (name) mutation.mutate({
            url: listUrl, method: "POST", data: {
              name, planning_horizon_months: Number(form.get("months")),
              competent_level_threshold: Number(form.get("level")), readiness_threshold: Number(form.get("readiness")),
            },
          });
        }}>
          <label className="text-xs font-semibold text-[#9CA3AF]">
            Plan Title <input className={field} name="name" maxLength={160} required pattern=".*\S.*" placeholder="FY26 Strategic Capacity Plan" />
          </label>
          <label className="text-xs font-semibold text-[#9CA3AF]">
            Horizon (months) <input className={field} name="months" type="number" min={1} max={60} defaultValue={12} required />
          </label>
          <label className="text-xs font-semibold text-[#9CA3AF]">
            Competency Benchmark <input className={field} name="level" type="number" min={1} max={5} defaultValue={3} required />
          </label>
          <label className="text-xs font-semibold text-[#9CA3AF]">
            Readiness Target (%) <input className={field} name="readiness" type="number" min={0} max={100} step="any" defaultValue={70} required />
          </label>
          <button className={button} disabled={mutation.isPending || plans.isPending}>
            <Plus size={13} className="inline mr-1" /> Create Plan
          </button>
        </form>

        {Boolean(plans.data?.length) && (
          <div className="flex flex-wrap items-center gap-3 pt-2 border-t border-slate-100 dark:border-zinc-800">
            <label className="text-xs font-semibold text-[#9CA3AF]">
              Active Workforce Plan:
            </label>
            <select
              className={field}
              value={planId}
              disabled={mutation.isPending}
              onChange={(event) => {
                setSelected(event.target.value);
                setComparisonId("");
                setExecutionRole("");
                execution.reset();
                setApprove(false);
                mutation.reset();
              }}
            >
              {plans.data?.map((item) => (
                <option key={item.id} value={item.id}>{item.name} · {item.status}</option>
              ))}
            </select>
            {plans.data && plans.data.length > 1 && (
              <label className="flex items-center gap-2 text-xs font-semibold">
                Compare with
                <select className={field} value={comparisonId === planId ? "" : comparisonId}
                  onChange={(event) => setComparisonId(event.target.value)}>
                  <option value="">Select a scenario</option>
                  {plans.data.filter((item) => item.id !== planId).map((item) => (
                    <option key={item.id} value={item.id}>{item.name}</option>
                  ))}
                </select>
              </label>
            )}
          </div>
        )}
        {comparison.isFetching && (
          <p role="status" className="motion-safe:animate-pulse text-sm">Comparing scenarios…</p>
        )}
        {comparison.isError && !comparison.isFetching && (
          <div className="flex items-center gap-3">
            <p role="alert" className="text-sm text-rose-700 dark:text-rose-300">Could not compare scenarios.</p>
            <button type="button" className={button} onClick={() => comparison.refetch()}>Retry comparison</button>
          </div>
        )}
        {comparison.isSuccess && (
          <div role="status" className="space-y-1 text-sm">
            <p className="font-semibold">{comparison.data.plan_2.name} compared with {comparison.data.plan_1.name}</p>
            <p>Planned headcount change {comparison.data.headcount_delta}</p>
            <p>External hiring change {comparison.data.external_hires_delta}</p>
          </div>
        )}
        {mutation.isPending && <p role="status" className="motion-safe:animate-pulse text-sm">Saving workforce plan…</p>}
        {mutation.isError && <p role="alert" className="text-sm text-rose-700 dark:text-rose-300">{mutation.error.message}</p>}
        {mutation.isSuccess && <p role="status" className="text-sm">Workforce plan saved.</p>}
      </div>

      {plan && (
        <div className="space-y-6">
          {/* Active Confirmed Resignations Banner */}
          {activeResignations.length > 0 && (
            <div className="rounded-2xl border border-rose-200 bg-rose-50/60 p-5 dark:border-rose-900/60 dark:bg-rose-950/30 space-y-3">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <UserMinus className="w-5 h-5 text-rose-600 dark:text-rose-400" />
                  <h3 className="text-sm font-bold text-rose-950 dark:text-rose-200">
                    Confirmed Employee Resignations on 30-Day Notice ({activeResignations.length})
                  </h3>
                </div>
                <span className="text-[11px] font-semibold text-rose-700 dark:text-rose-300 bg-rose-100 dark:bg-rose-900/50 px-2 py-0.5 rounded">
                  Replacement Demand Auto-Identified
                </span>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {activeResignations.map((res) => (
                  <div key={res.id} className="rounded-xl border border-rose-200 bg-white p-3 dark:border-zinc-800 dark:bg-zinc-900 flex items-center justify-between">
                    <div className="space-y-0.5 text-xs">
                      <p className="font-bold text-[#F3F4F6]">{res.employee_name} ({res.role_title})</p>
                      <p className="text-slate-500 text-[11px]">
                        Last Working Date: <strong>{res.last_working_date}</strong> · Deadline: <strong>{res.replacement_deadline}</strong>
                      </p>
                    </div>
                    <button
                      type="button"
                      onClick={() => {
                        setSimRole(res.role_id);
                        setSimIncumbentId(res.employee_id);
                        handleRunSuccessionEval();
                      }}
                      className="inline-flex items-center gap-1 rounded-lg bg-indigo-50 hover:bg-indigo-100 text-indigo-700 dark:bg-indigo-950 dark:text-indigo-300 px-3 py-1 text-xs font-semibold cursor-pointer"
                    >
                      <UserCheck size={12} /> Evaluate Succession
                    </button>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Plan KPI Overview */}
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-zinc-800 dark:bg-zinc-900 space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
              <div>
                <h2 className="text-xl font-bold text-[#F3F4F6]">{plan.name}</h2>
                <p className="text-xs text-slate-500 mt-0.5">Status: <strong className="uppercase">{plan.status}</strong> · Horizon: {plan.planning_horizon_months} Months</p>
              </div>

              <div className="flex flex-wrap gap-2">
                {isHrOrAdmin && (
                  <button
                    type="button"
                    onClick={() => setResignationModalOpen(true)}
                    className="rounded-lg bg-rose-600 px-3 py-2 text-xs font-semibold text-white hover:bg-rose-700 shadow-xs cursor-pointer inline-flex items-center gap-1"
                  >
                    <UserMinus size={13} /> Record Confirmed Resignation
                  </button>
                )}
                {plan.status === "Draft" && (
                  <button className={button} disabled={mutation.isPending} onClick={() => mutation.mutate({ url: `${planPath}/calculate`, method: "POST" })}>
                    Recalculate Capacity
                  </button>
                )}
                <button className={button} disabled={mutation.isPending} onClick={() => mutation.mutate({ url: `${planPath}/duplicate`, method: "POST" })}>
                  Duplicate
                </button>
                <button className={button} disabled={mutation.isPending} onClick={() => exportPlan(plan)}>
                  Export JSON
                </button>
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-4 gap-4 pt-2 border-t border-slate-100 dark:border-zinc-800">
              <div className="p-4 rounded-xl bg-slate-50 dark:bg-zinc-800/50">
                <p className="text-xs text-slate-500">Current Team Size</p>
                <p className="text-xl font-bold text-[#F3F4F6] mt-1">{plan.total_current_headcount}</p>
              </div>
              <div className="p-4 rounded-xl bg-slate-50 dark:bg-zinc-800/50">
                <p className="text-xs text-slate-500">Planned Target</p>
                <p className="text-xl font-bold text-indigo-600 dark:text-indigo-400 mt-1">{plan.total_planned_headcount}</p>
              </div>
              <div className="p-4 rounded-xl bg-slate-50 dark:bg-zinc-800/50">
                <p className="text-xs text-slate-500">Confirmed Departures</p>
                <p className="text-xl font-bold text-rose-600 dark:text-rose-400 mt-1">
                  {plan.roles.reduce((total, role) => total + (role.confirmed_exits || 0), 0)}
                </p>
              </div>
              <div className="p-4 rounded-xl bg-slate-50 dark:bg-zinc-800/50">
                <p className="text-xs text-slate-500">Total Positions to Fill</p>
                <p className="text-xl font-bold text-amber-600 dark:text-amber-400 mt-1">
                  {plan.roles.reduce((total, role) => total + (role.net_positions_to_fill || 0), 0)}
                </p>
              </div>
            </div>
          </div>

          {/* Role Demand & Requisitions Table */}
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-zinc-800 dark:bg-zinc-900 space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
              <div>
                <h3 className="text-base font-bold text-[#F3F4F6]">Role Demand &amp; Internal Job Requisitions</h3>
                <p className="text-xs text-slate-500 mt-0.5">
                  Model planned capacity. Create IJPs when positive unfulfilled workforce demand exists (even when external hiring requirements are zero).
                </p>
              </div>
              {isHrOrAdmin && (
                <button
                  type="button"
                  onClick={() => setResignationModalOpen(true)}
                  className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-zinc-800 dark:text-slate-200 cursor-pointer inline-flex items-center gap-1 self-start sm:self-auto"
                >
                  <UserMinus size={13} className="text-rose-600" /> Record Confirmed Resignation
                </button>
              )}
            </div>

            {plan.roles.length === 0 && <p className="text-xs text-slate-400 italic">No roles configured in plan.</p>}

            <div className="space-y-3">
              {plan.roles.map((role) => {
                const unfulfilledDemand = role.net_positions_to_fill !== undefined
                  ? role.net_positions_to_fill
                  : Math.max(0, role.planned_headcount - role.current_headcount);
                const canCreateIjp = unfulfilledDemand > 0 && role.planned_headcount > 0;
                const confirmedExits = role.confirmed_exits || 0;
                const projectedStatExits = Math.max(0, (role.expected_exits || 0) - confirmedExits);

                return (
                  <div
                    key={`${plan.id}-${role.role_id}`}
                    className="rounded-xl border border-slate-200 p-4 dark:border-zinc-800 bg-slate-50/50 dark:bg-zinc-850/50 flex flex-col md:flex-row md:items-center md:justify-between gap-4"
                  >
                    <div className="space-y-1">
                      <div className="flex flex-wrap items-center gap-2">
                        <strong className="text-sm font-bold text-[#F3F4F6]">{role.job_title}</strong>
                        <span className="rounded bg-slate-200 dark:bg-zinc-700 px-2 py-0.5 text-[11px] font-semibold text-slate-700 dark:text-zinc-300">
                          Current: {role.current_headcount}
                        </span>
                        <span className="rounded bg-indigo-100 dark:bg-indigo-950/80 px-2 py-0.5 text-[11px] font-semibold text-indigo-700 dark:text-indigo-300">
                          Planned: {role.planned_headcount}
                        </span>
                        {confirmedExits > 0 && (
                          <span className="rounded bg-rose-100 text-rose-800 dark:bg-rose-950/80 dark:text-rose-300 px-2 py-0.5 text-[11px] font-bold">
                            Confirmed Exits: {confirmedExits}
                          </span>
                        )}
                        <span className={`rounded px-2 py-0.5 text-[11px] font-bold ${
                          unfulfilledDemand > 0 ? "bg-amber-100 text-amber-800 dark:bg-amber-950/80 dark:text-amber-300" : "bg-slate-100 text-slate-600 dark:bg-zinc-800 dark:text-zinc-400"
                        }`}>
                          Unfulfilled Demand: {unfulfilledDemand}
                        </span>
                      </div>
                      <p className="text-xs text-slate-500">
                        Expected Exits: {role.expected_exits} · External Hires Target: {role.external_hires_needed}
                      </p>
                    </div>

                    <div className="flex flex-wrap items-center gap-2">
                      {isHrOrAdmin && plan.status === "Approved" && (
                        <button type="button" className={button} disabled={execution.isPending} onClick={() => {
                          execution.reset();
                          setExecutionRole(role.role_id);
                        }}>
                          Reskill or redeploy
                        </button>
                      )}
                      {isHrOrAdmin && (
                      <button
                        type="button"
                        onClick={() => handleOpenIjpModal(role)}
                        disabled={!canCreateIjp}
                        title={canCreateIjp ? "Create internal job posting requisition" : "Disabled: Planned headcount is zero or no unfulfilled demand exists"}
                        className={`inline-flex items-center gap-1.5 rounded-lg px-3.5 py-1.5 text-xs font-semibold shadow-xs transition ${
                          canCreateIjp
                            ? "bg-indigo-600 text-white hover:bg-indigo-700 cursor-pointer"
                            : "bg-slate-200 text-slate-400 dark:bg-zinc-800 dark:text-zinc-600 cursor-not-allowed"
                        }`}
                      >
                        <Briefcase size={13} /> Create IJP
                      </button>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
            {executionRole && plan.status === "Approved" && isHrOrAdmin && (
              <form className="space-y-2 rounded-xl border p-4" onSubmit={(event) => {
                event.preventDefault();
                const data = new FormData(event.currentTarget);
                execution.mutate({
                  roleId: executionRole, employeeId: String(data.get("employee")),
                  action: data.get("action") === "redeploy" ? "redeploy" : "reskill",
                });
              }}>
                <h4 className="text-sm font-semibold">
                  Workforce action for {plan.roles.find((role) => role.role_id === executionRole)?.job_title}
                </h4>
                <div className="flex flex-wrap items-end gap-2">
                  <label className="grid gap-1 text-xs">Employee
                    <select className={field} name="employee" required defaultValue="">
                      <option value="" disabled>Select employee</option>
                      {companyEmployeesQuery.data?.map((employee: { id: string; full_name: string; role_title: string }) => (
                        <option key={employee.id} value={employee.id}>{employee.full_name} · {employee.role_title}</option>
                      ))}
                    </select>
                  </label>
                  <label className="grid gap-1 text-xs">Action
                    <select className={field} name="action">
                      <option value="reskill">Assign gap-based development</option>
                      <option value="redeploy">Propose a governed move</option>
                    </select>
                  </label>
                  <button className={button} disabled={execution.isPending}>Start action</button>
                  <button type="button" className={button} disabled={execution.isPending} onClick={() => setExecutionRole("")}>Close</button>
                </div>
                {execution.isPending && <p role="status" className="text-sm motion-safe:animate-pulse">Starting workforce action…</p>}
                {execution.isError && <p role="alert" className="text-sm text-rose-700">{execution.error.message}</p>}
                {execution.isSuccess && (
                  <p role="status" className="text-sm">
                    {execution.data.action === "reskill" ? "Development plan assigned." : "Move proposal added to the Career Mobility governance queue."}
                  </p>
                )}
              </form>
            )}
          </div>

          {/* 30-Day Resignation & Succession Planning Simulation */}
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-zinc-800 dark:bg-zinc-900 space-y-4">
            <div className="flex items-center gap-2">
              <Clock className="w-5 h-5 text-indigo-600 dark:text-indigo-400" />
              <h3 className="text-base font-bold text-[#F3F4F6]">
                30-Day Employee Resignation &amp; Succession Decision Engine
              </h3>
            </div>
            <p className="text-xs text-slate-500">
              When an employee resigns with a 30-day notice, the system analyzes qualified internal candidates.
              If suitable internal talent exists (≥70% match), internal mobility is recommended; otherwise, external recruitment is advised.
            </p>

            <div className="grid grid-cols-1 sm:grid-cols-4 gap-3">
              <div>
                <label className="block text-xs font-semibold text-[#9CA3AF] mb-1">
                  Target Role:
                </label>
                <select
                  className={`w-full ${field}`}
                  value={simRole}
                  onChange={(e) => setSimRole(e.target.value)}
                >
                  {plan.roles.map((r) => (
                    <option key={r.role_id} value={r.role_id}>{r.job_title}</option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-[#9CA3AF] mb-1">
                  Resigning Incumbent (Excluded):
                </label>
                <select
                  className={`w-full ${field}`}
                  value={simIncumbentId}
                  onChange={(e) => setSimIncumbentId(e.target.value)}
                >
                  <option value="">None / Open Simulation</option>
                  {companyEmployeesQuery.data?.map((emp: any) => (
                    <option key={emp.id} value={emp.id}>{emp.full_name} ({emp.role_title})</option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-[#9CA3AF] mb-1">
                  Replacement Deadline:
                </label>
                <select
                  className={`w-full ${field}`}
                  value={simDeadlineDays}
                  onChange={(e) => setSimDeadlineDays(Number(e.target.value))}
                >
                  <option value={30}>30 Days (Notice Period)</option>
                  <option value={45}>45 Days</option>
                  <option value={60}>60 Days</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-[#9CA3AF] mb-1">
                  Readiness Target (%):
                </label>
                <input
                  type="number"
                  min={10}
                  max={100}
                  value={simThreshold}
                  onChange={(e) => setSimThreshold(Number(e.target.value))}
                  className={`w-full ${field}`}
                />
              </div>
            </div>

            <div className="pt-2">
              <button
                type="button"
                onClick={handleRunSuccessionEval}
                disabled={simulating}
                className="inline-flex items-center gap-1.5 rounded-lg bg-slate-900 dark:bg-white text-white dark:text-slate-900 px-4 py-2 text-xs font-semibold hover:bg-slate-800 dark:hover:bg-zinc-200 cursor-pointer"
              >
                {simulating ? "Evaluating Talent Pool..." : "Run Succession Evaluation"}
              </button>
            </div>

            {simResults && (
              <div className="mt-4 p-5 rounded-xl border border-indigo-200 bg-indigo-50/60 dark:border-indigo-900/60 dark:bg-indigo-950/30 space-y-4">
                <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
                  <div className="flex items-center gap-2 text-indigo-900 dark:text-indigo-300 font-bold text-sm">
                    <UserCheck size={16} /> Decision Recommendation:
                  </div>
                  <span className="rounded-full bg-indigo-600 px-3 py-1 text-xs font-bold text-white shadow-xs">
                    {simResults.primary_recommendation}
                  </span>
                </div>

                <p className="text-xs text-indigo-950 dark:text-indigo-200 leading-relaxed font-semibold">
                  {simResults.recommendation_summary}
                </p>

                {simResults.suitable_candidate && (
                  <div className="rounded-xl border border-indigo-200 bg-white p-4 shadow-xs dark:border-zinc-800 dark:bg-zinc-900 space-y-2">
                    <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-2 dark:border-zinc-800">
                      <div>
                        <span className="font-bold text-[#F3F4F6] text-sm">
                          {simResults.suitable_candidate.name}
                        </span>
                        <span className="text-xs text-slate-500 ml-2">
                          {simResults.suitable_candidate.current_role_title} · {simResults.suitable_candidate.department_name}
                        </span>
                      </div>
                      <span className="rounded bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300 px-2 py-0.5 text-xs font-bold">
                        {simResults.suitable_candidate.recommendation_type.replace('_', ' ')}
                      </span>
                    </div>

                    <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-xs pt-1">
                      <div>
                        <p className="text-slate-400 text-[11px]">Availability</p>
                        <p className="font-bold text-[#F3F4F6]">{simResults.suitable_candidate.availability_status}</p>
                      </div>
                      <div>
                        <p className="text-slate-400 text-[11px]">Verified Readiness</p>
                        <p className="font-bold text-indigo-600 dark:text-indigo-400">{simResults.suitable_candidate.readiness_percent}%</p>
                      </div>
                      <div>
                        <p className="text-slate-400 text-[11px]">Assessment Validation</p>
                        <p className="font-bold text-[#F3F4F6]">{simResults.suitable_candidate.validated_proficiency_share}%</p>
                      </div>
                      <div>
                        <p className="text-slate-400 text-[11px]">Upskilling Lead-Time</p>
                        <p className="font-bold text-[#F3F4F6]">{simResults.suitable_candidate.estimated_upskilling_days} Days</p>
                      </div>
                    </div>

                    <p className="text-xs text-slate-600 dark:text-zinc-300 pt-1">
                      <strong>Business Rationale:</strong> {simResults.suitable_candidate.business_reason}
                    </p>
                    <p className="text-[11px] text-slate-500 italic">
                      <strong>Donor Department Impact:</strong> {simResults.suitable_candidate.donor_department_impact}
                    </p>
                  </div>
                )}

                {/* Candidate Pool Overview */}
                {simResults.all_evaluated_candidates?.length > 0 && (
                  <div className="space-y-2 pt-2 border-t border-indigo-100 dark:border-indigo-900/60">
                    <p className="text-xs font-bold text-[#9CA3AF]">
                      Evaluated Internal Candidate Pool ({simResults.all_evaluated_candidates.length}):
                    </p>
                    <div className="space-y-1.5 max-h-48 overflow-y-auto pr-1">
                      {simResults.all_evaluated_candidates.map((cand: any) => (
                        <div key={cand.employee_id} className="rounded-lg bg-white/70 p-2.5 text-xs dark:bg-zinc-800/60 flex items-center justify-between border border-slate-100 dark:border-zinc-800">
                          <div>
                            <span className="font-bold text-slate-800 dark:text-white">{cand.name}</span>
                            <span className="text-slate-500 ml-1.5">({cand.current_role_title})</span>
                            <span className="ml-2 font-semibold text-indigo-600 dark:text-indigo-400">{cand.readiness_percent}% match</span>
                          </div>
                          <span className={`px-2 py-0.5 rounded text-[11px] font-bold ${
                            cand.recommendation_type === "Internal_Transfer" || cand.recommendation_type === "Promotion"
                              ? "bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300"
                              : cand.recommendation_type === "Upskilling_Bridge"
                              ? "bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-300"
                              : "bg-slate-100 text-slate-600 dark:bg-zinc-700 dark:text-zinc-300"
                          }`}>
                            {cand.recommendation_type.replace('_', ' ')}
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                <p className="text-[11px] text-slate-500 italic">
                  Note: The system provides advisory recommendations only. HR executes authorized transfer or external requisitions manually.
                </p>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Record Confirmed Resignation Modal */}
      {resignationModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-xs p-4 overflow-y-auto">
          <div className="w-full max-w-lg rounded-2xl border border-slate-200 bg-white p-6 shadow-2xl dark:border-zinc-800 dark:bg-zinc-900 my-8 space-y-4">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3 dark:border-zinc-800">
              <h3 className="text-lg font-bold text-[#F3F4F6] flex items-center gap-2">
                <UserMinus className="w-5 h-5 text-rose-600" /> Record Confirmed Resignation
              </h3>
              <button onClick={() => setResignationModalOpen(false)} className="text-slate-400 hover:text-slate-600 cursor-pointer">✕</button>
            </div>

            <form onSubmit={handleRecordResignationSubmit} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-[#9CA3AF] mb-1">
                  Select Resigning Employee *
                </label>
                <select
                  required
                  value={selectedEmpId}
                  onChange={(e) => setSelectedEmpId(e.target.value)}
                  className="w-full rounded-lg border border-slate-300 p-2 text-sm dark:border-zinc-700 dark:bg-zinc-800"
                >
                  <option value="">Choose an employee...</option>
                  {companyEmployeesQuery.data?.map((emp: any) => (
                    <option key={emp.id} value={emp.id}>
                      {emp.full_name} · {emp.role_title} ({emp.department_name})
                    </option>
                  ))}
                </select>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-[#9CA3AF] mb-1">
                    Notice Submission Date *
                  </label>
                  <input
                    type="date"
                    required
                    value={resDate}
                    onChange={(e) => setResDate(e.target.value)}
                    className="w-full rounded-lg border border-slate-300 p-2 text-xs dark:border-zinc-700 dark:bg-zinc-800"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-[#9CA3AF] mb-1">
                    Last Working Date *
                  </label>
                  <input
                    type="date"
                    required
                    value={lwd}
                    onChange={(e) => setLwd(e.target.value)}
                    className="w-full rounded-lg border border-slate-300 p-2 text-xs dark:border-zinc-700 dark:bg-zinc-800"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-[#9CA3AF] mb-1">
                  Replacement Deadline *
                </label>
                <input
                  type="date"
                  required
                  value={deadline}
                  onChange={(e) => setDeadline(e.target.value)}
                  className="w-full rounded-lg border border-slate-300 p-2 text-xs dark:border-zinc-700 dark:bg-zinc-800"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-[#9CA3AF] mb-1">
                  Departure Reason / Notes
                </label>
                <textarea
                  rows={2}
                  value={resReason}
                  onChange={(e) => setResReason(e.target.value)}
                  className="w-full rounded-lg border border-slate-300 p-2 text-xs dark:border-zinc-700 dark:bg-zinc-800"
                />
              </div>

              <p className="text-[11px] text-slate-500 italic">
                Recording a confirmed resignation immediately adjusts unfulfilled replacement demand without requiring artificial planned target increases.
              </p>

              <div className="flex justify-end gap-2 pt-3 border-t border-slate-100 dark:border-zinc-800">
                <button
                  type="button"
                  onClick={() => setResignationModalOpen(false)}
                  className="rounded-lg border border-slate-300 px-4 py-2 text-xs font-medium text-slate-700 hover:bg-slate-50 cursor-pointer"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={submittingRes || !selectedEmpId}
                  className="rounded-lg bg-rose-600 px-4 py-2 text-xs font-semibold text-white hover:bg-rose-700 disabled:opacity-50 cursor-pointer"
                >
                  {submittingRes ? "Recording Departure..." : "Confirm & Update Demand"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Create IJP Modal */}
      {ijpModalOpen && targetRoleForIjp && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-xs p-4 overflow-y-auto">
          <div className="w-full max-w-xl rounded-2xl border border-slate-200 bg-white p-6 shadow-2xl dark:border-zinc-800 dark:bg-zinc-900 my-8 space-y-4">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3 dark:border-zinc-800">
              <h3 className="text-lg font-bold text-[#F3F4F6] flex items-center gap-2">
                <Briefcase className="w-5 h-5 text-indigo-600" /> Create Internal Job Posting (IJP)
              </h3>
              <button onClick={() => setIjpModalOpen(false)} className="text-slate-400 hover:text-slate-600 cursor-pointer">✕</button>
            </div>

            <form onSubmit={handleSubmitIjp} className="space-y-4">
              <div className="rounded-xl bg-slate-50 p-4 dark:bg-zinc-800/60 space-y-2 text-xs">
                <p><strong>Job Role:</strong> {targetRoleForIjp.job_title}</p>
                <p><strong>Workforce Plan:</strong> {plan?.name} ({planId})</p>
                <p><strong>Company Scope:</strong> {company}</p>
              </div>

              <div>
                <label className="block text-xs font-semibold text-[#9CA3AF] mb-1">
                  Required Headcount *
                </label>
                <input
                  type="number"
                  min={1}
                  max={50}
                  value={headcountReq}
                  onChange={(e) => setHeadcountReq(Number(e.target.value))}
                  required
                  className="w-full rounded-lg border border-slate-300 p-2 text-sm dark:border-zinc-700 dark:bg-zinc-800"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-[#9CA3AF] mb-1">
                  Hiring Justification (Mandatory for Governance Review) *
                </label>
                <textarea
                  rows={3}
                  value={justification}
                  onChange={(e) => setJustification(e.target.value)}
                  required
                  placeholder="Explain why this position is being opened and how it connects to plan targets..."
                  className="w-full rounded-lg border border-slate-300 p-2 text-xs dark:border-zinc-700 dark:bg-zinc-800"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-[#9CA3AF] mb-1">
                  Key Responsibilities
                </label>
                <textarea
                  rows={3}
                  value={responsibilities}
                  onChange={(e) => setResponsibilities(e.target.value)}
                  className="w-full rounded-lg border border-slate-300 p-2 text-xs dark:border-zinc-700 dark:bg-zinc-800"
                />
              </div>

              <div className="flex justify-end gap-2 pt-3 border-t border-slate-100 dark:border-zinc-800">
                <button
                  type="button"
                  onClick={() => setIjpModalOpen(false)}
                  className="rounded-lg border border-slate-300 px-4 py-2 text-xs font-medium text-slate-700 hover:bg-slate-50 cursor-pointer"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={submittingIjp || !justification.trim()}
                  className="rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700 disabled:opacity-50 cursor-pointer"
                >
                  {submittingIjp ? "Routing to Admin..." : "Submit for Approval"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

function WorkforcePlanningContent() {
  const { user, isLoading } = useAuth();
  const [selection, setSelection] = useState("");
  const platform = user?.role === "platform_admin" || user?.role === "super_admin";
  const companies = useQuery({ queryKey: ["planning-companies", user?.id], queryFn: api.org.getCompanies, enabled: platform });
  const company = (platform && selection) || user?.company_id || "";

  if (isLoading) return <p className="p-6 text-xs text-slate-400">Loading workforce planning…</p>;
  if (!user || !planningRoles.includes(user.role)) return <p role="alert" className="p-6 text-xs text-rose-500">Workforce planning access is required.</p>;
  return (
    <section className="space-y-4 max-w-6xl mx-auto p-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-[#F3F4F6] flex items-center gap-2">
            <Users className="text-indigo-600 dark:text-indigo-400" /> Strategic Workforce Planning
          </h1>
          <p className="text-xs text-slate-500 mt-0.5">
            Model headcount demand, simulate succession scenarios, and generate governed Internal Job Postings (IJPs).
          </p>
        </div>

        {platform && (
          <label className="text-xs font-semibold text-[#9CA3AF] flex items-center gap-2">
            Tenant:
            <select className={field} value={company} onChange={(event) => setSelection(event.target.value)}>
              <option value="">Select an organization</option>
              {companies.data?.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}
            </select>
          </label>
        )}
      </div>

      {company ? (
        <Plans key={`${user.id}-${company}`} user={user} company={company} />
      ) : (
        <div className="rounded-2xl border border-dashed border-slate-300 p-8 text-center text-xs text-slate-500">
          Please select an organization above to view or model workforce plans.
        </div>
      )}
    </section>
  );
}

export default function WorkforcePlanning() {
  return (
    <Suspense fallback={<div className="p-8 text-center text-xs text-slate-500">Loading workforce planning…</div>}>
      <WorkforcePlanningContent />
    </Suspense>
  );
}
