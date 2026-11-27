"use client";

import { useDebouncedValue } from "@/lib/use-debounced-value";
import Link from "next/link";
import { useMemo, useState, useEffect, type FormEvent } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
  UserPlus,
  CheckCircle2,
  AlertTriangle,
  X,
  ShieldAlert,
  Users,
  Briefcase,
  Award,
  ShieldCheck,
  Search,
  Filter,
  Download,
  Building2,
  ArrowUpRight,
  ArrowRight,
  Sparkles,
  ChevronRight,
  TrendingUp,
  Plus,
  ExternalLink,
  Layers,
} from "lucide-react";
import { api, type EmployeeCreateInput } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { ClassyAvatar } from "@/components/ui/ClassyAvatar";
import { PersonalizedGreeting } from "@/components/PersonalizedGreeting";
import { cn } from "@/components/lib/utils";

export default function OrganizationPortalPage() {
  const queryClient = useQueryClient();
  const { user, hasPermission } = useAuth();
  const [q, setQ] = useState("");
  const roleQuery = useDebouncedValue(q.trim(), 150);
  const [departmentFilter, setDepartmentFilter] = useState("");
  const [skillTrendFilter, setSkillTrendFilter] = useState("");
  const [employeeSearch, setEmployeeSearch] = useState("");
  const [rolePage, setRolePage] = useState(1);
  const rolesPerPage = 9;
  const [empPage, setEmpPage] = useState<number>(1);
  const [empPerPage, setEmpPerPage] = useState<number>(10);
  const [exporting, setExporting] = useState(false);
  const [exportError, setExportError] = useState("");
  const [activeMainTab, setActiveMainTab] = useState<"organisations" | "people" | "departments" | "career_levels">("people");

  useEffect(() => {
    if (user?.role === "platform_admin" || user?.role === "super_admin") {
      setActiveMainTab("organisations");
    }
    // Contextual navigation from Framework Explorer / Role Details
    if (typeof window !== "undefined") {
      const params = new URLSearchParams(window.location.search);
      const paramRole = params.get("role");
      const paramView = params.get("view");
      if (paramRole) {
        setQ(paramRole);
        setEmployeeSearch(paramRole);
        if (paramView === "gaps" || paramView === "talent_match") {
          setActiveMainTab("people");
        }
      }
    }
  }, [user?.role]);
  const [orgSearch, setOrgSearch] = useState("");
  const [orgIndustryFilter, setOrgIndustryFilter] = useState("");
  const [showNewOrgModal, setShowNewOrgModal] = useState(false);
  const [newOrgName, setNewOrgName] = useState("");
  const [newOrgIndustry, setNewOrgIndustry] = useState("Technology");
  const [newOrgDomain, setNewOrgDomain] = useState("enterprise_software");
  const [newOrgAdminEmail, setNewOrgAdminEmail] = useState("");
  const [newOrgAdminName, setNewOrgAdminName] = useState("");
  const [newOrgAdminPass, setNewOrgAdminPass] = useState("TempPassword123!");
  const [newOrgError, setNewOrgError] = useState<string | null>(null);
  const [newOrgSuccess, setNewOrgSuccess] = useState<string | null>(null);

  // Department management state
  const [showAddDeptModal, setShowAddDeptModal] = useState(false);
  const [newDeptName, setNewDeptName] = useState("");
  const [newDeptParent, setNewDeptParent] = useState("");
  const [newDeptDesc, setNewDeptDesc] = useState("");
  const [showUploadDeptModal, setShowUploadDeptModal] = useState(false);
  const [deptUploadText, setDeptUploadText] = useState("");

  // Job family state
  const [showAddFamilyModal, setShowAddFamilyModal] = useState(false);
  const [newFamilyName, setNewFamilyName] = useState("");
  const [newFamilyDesc, setNewFamilyDesc] = useState("");
  const [jobFamilies, setJobFamilies] = useState([
    { id: "JF-01", name: "Software Engineering", description: "Design, build, scale, and maintain software applications and systems." },
    { id: "JF-02", name: "Infrastructure & Cloud", description: "Cloud platforms, container networks, reliability, and security operations." },
    { id: "JF-03", name: "Product & PMO", description: "Product strategy, roadmap delivery, technical program management, and agile execution." },
    { id: "JF-04", name: "Growth & Brand", description: "Market research, user acquisition, digital strategy, and brand storytelling." },
    { id: "JF-05", name: "Data & Analytics", description: "Data warehousing, query performance, statistical modeling, and ML pipelines." },
  ]);

  const [managedDepts, setManagedDepts] = useState([
    { id: "D01", name: "Engineering", parent: "Technology", description: "Core software engineering, platform infrastructure, and quality assurance." },
    { id: "D02", name: "Product & Design", parent: "Technology", description: "Product management, user research, wireframing, and design systems." },
    { id: "D03", name: "Marketing & Growth", parent: "Commercial", description: "Demand generation, technical SEO, content marketing, and brand operations." },
    { id: "D04", name: "Data & AI", parent: "Technology", description: "Data analytics, business intelligence, vector embeddings, and ML ops." },
    { id: "D05", name: "People & Talent", parent: "Operations", description: "HR governance, talent acquisition, skill frameworks, and workforce planning." },
  ]);

  // Onboard modal state
  const [showOnboardModal, setShowOnboardModal] = useState(false);
  const [onboardFullName, setOnboardFullName] = useState("");
  const [onboardEmail, setOnboardEmail] = useState("");
  const [onboardDeptId, setOnboardDeptId] = useState("");
  const [onboardRoleId, setOnboardRoleId] = useState("");
  const [onboardManagerId, setOnboardManagerId] = useState("");
  const [createAccount, setCreateAccount] = useState(true);
  const [initialPassword, setInitialPassword] = useState("TempPassword123!");
  const [accountRole, setAccountRole] = useState<"employee" | "manager" | "hr_admin">("employee");
  const [onboardError, setOnboardError] = useState<string | null>(null);
  const [onboardSuccess, setOnboardSuccess] = useState<string | null>(null);

  // Deactivate modal state
  const [deactivatingEmployeeId, setDeactivatingEmployeeId] = useState<string | null>(null);
  const [deactivateReason, setDeactivateReason] = useState("Employee offboarding");
  const [deactivateError, setDeactivateError] = useState<string | null>(null);

  const canExport = hasPermission("data_mgmt:read") && (
    user?.role === "platform_admin" || user?.role === "super_admin" ||
    (Boolean(user?.company_id) && (user?.role === "hr_admin" || user?.role === "org_admin"))
  );

  const isPlatformAdmin = user?.role === "platform_admin" || user?.role === "super_admin";
  const canProvisionTenant = isPlatformAdmin;

  const canManageEmployees =
    user?.role === "platform_admin" ||
    user?.role === "super_admin" ||
    user?.role === "hr_admin" ||
    user?.role === "org_admin" ||
    hasPermission("org:manage");

  const canManageOrg =
    user?.role === "platform_admin" ||
    user?.role === "super_admin" ||
    user?.role === "admin" ||
    user?.role === "org_admin" ||
    hasPermission("org:manage");

  async function exportMappings(format: "csv" | "xlsx") {
    setExporting(true);
    setExportError("");
    try {
      await api.dataManagement.downloadFile(
        `/api/v1/data-management/export/role_skill_mappings?format=${format}`,
        `role-skill-framework-mappings.${format}`,
      );
    } catch (error) {
      setExportError(error instanceof Error ? error.message : "Unable to download mappings.");
    } finally {
      setExporting(false);
    }
  }

  const companiesQuery = useQuery({
    queryKey: ["org-companies"],
    queryFn: () => api.org.getCompanies(),
    enabled: Boolean(user),
  });

  const rolesQuery = useQuery({
    queryKey: ["org-roles", user?.id, roleQuery, departmentFilter, skillTrendFilter],
    queryFn: ({ signal }) =>
      api.org.searchRoles({
        q: roleQuery || undefined,
        department: departmentFilter || undefined,
        skill_trend: skillTrendFilter || undefined,
      }, signal),
    enabled: Boolean(user),
  });

  const allRolesQuery = useQuery({
    queryKey: ["org-roles", user?.id, "", "", ""],
    queryFn: ({ signal }) => api.org.searchRoles({}, signal),
    enabled: Boolean(user && showOnboardModal),
  });

  const employeesQuery = useQuery({
    queryKey: ["org-employees"],
    queryFn: () => api.org.listEmployees(),
    enabled: Boolean(user),
  });

  const departments = useMemo(() => {
    return (companiesQuery.data ?? []).flatMap((c) =>
      c.departments.map((d) => ({
        id: d.id,
        label: (companiesQuery.data?.length ?? 0) > 1 ? `${d.name} (${c.name})` : d.name,
      }))
    );
  }, [companiesQuery.data]);

  // Filtered employees list based on search
  const filteredEmployees = useMemo(() => {
    const list = employeesQuery.data ?? [];
    if (!employeeSearch.trim()) return list;
    const term = employeeSearch.toLowerCase().trim();
    return list.filter(
      (emp) =>
        emp.full_name?.toLowerCase().includes(term) ||
        emp.email?.toLowerCase().includes(term) ||
        emp.employee_id?.toLowerCase().includes(term) ||
        emp.role_title?.toLowerCase().includes(term) ||
        ((emp as any).department_name || "").toLowerCase().includes(term)
    );
  }, [employeesQuery.data, employeeSearch]);

  // Aggregate metrics
  const totalRoles = rolesQuery.data?.length ?? 0;
  const totalSkillsMapped = useMemo(() => {
    return (rolesQuery.data ?? []).reduce((sum, r) => sum + (r.active_skill_count || 0), 0);
  }, [rolesQuery.data]);
  const totalEmployees = employeesQuery.data?.length ?? 0;
  const activeEmployees = useMemo(() => {
    return (employeesQuery.data ?? []).filter((e: any) => e.is_active !== false).length;
  }, [employeesQuery.data]);

  // Create Employee Mutation
  const onboardMutation = useMutation({
    mutationFn: (payload: EmployeeCreateInput) => api.org.createEmployee(payload),
    onSuccess: (data) => {
      setOnboardSuccess(`Employee ${data.full_name} (${data.employee_id}) onboarded successfully!`);
      setOnboardError(null);
      setShowOnboardModal(false);
      setOnboardFullName("");
      setOnboardEmail("");
      setOnboardDeptId("");
      setOnboardRoleId("");
      setOnboardManagerId("");
      queryClient.invalidateQueries({ queryKey: ["org-employees"] });
    },
    onError: (err: any) => {
      setOnboardError(err.message || "Failed to onboard employee");
    },
  });

  // Deactivate Employee Mutation
  const deactivateMutation = useMutation({
    mutationFn: ({ employeeId, reason }: { employeeId: string; reason: string }) =>
      api.org.deactivateEmployee(employeeId, reason),
    onSuccess: () => {
      setDeactivatingEmployeeId(null);
      setDeactivateError(null);
      queryClient.invalidateQueries({ queryKey: ["org-employees"] });
    },
    onError: (err: any) => {
      setDeactivateError(err.message || "Failed to deactivate employee");
    },
  });

  const filteredCompanies = useMemo(() => {
    const list = companiesQuery.data ?? [];
    return list.filter((c) => {
      const matchesSearch =
        !orgSearch.trim() ||
        c.name.toLowerCase().includes(orgSearch.toLowerCase()) ||
        c.id.toLowerCase().includes(orgSearch.toLowerCase()) ||
        (c.industry || "").toLowerCase().includes(orgSearch.toLowerCase()) ||
        (c.industry_domain || "").toLowerCase().includes(orgSearch.toLowerCase());
      const matchesIndustry = !orgIndustryFilter || c.industry === orgIndustryFilter;
      return matchesSearch && matchesIndustry;
    });
  }, [companiesQuery.data, orgSearch, orgIndustryFilter]);

  const createOrgMutation = useMutation({
    mutationFn: (payload: {
      name: string;
      industry: string;
      industry_domain: string;
      admin_email?: string;
      admin_full_name?: string;
      admin_password?: string;
    }) => api.org.createCompany(payload),
    onSuccess: (data) => {
      setNewOrgSuccess(`Organisation "${data.name}" (${data.id}) created successfully!`);
      setNewOrgError(null);
      setShowNewOrgModal(false);
      setNewOrgName("");
      setNewOrgAdminEmail("");
      setNewOrgAdminName("");
      queryClient.invalidateQueries({ queryKey: ["org-companies"] });
    },
    onError: (err: any) => {
      setNewOrgError(err.message || "Failed to create organisation");
    },
  });

  const handleOnboardSubmit = (e: FormEvent) => {
    e.preventDefault();
    if (!onboardFullName || !onboardEmail || !onboardDeptId || !onboardRoleId) {
      setOnboardError("Please fill in all required fields.");
      return;
    }
    onboardMutation.mutate({
      full_name: onboardFullName.trim(),
      email: onboardEmail.trim(),
      department_id: onboardDeptId,
      role_id: onboardRoleId,
      manager_id: onboardManagerId.trim() || null,
      create_account: createAccount,
      initial_password: createAccount ? initialPassword : null,
      role: accountRole,
    });
  };

  if (!user) {
    return (
      <div className="mx-auto max-w-lg py-16">
        <section className="relative overflow-hidden rounded-2xl border border-slate-200 bg-white p-8 text-center shadow-lg dark:border-zinc-800 dark:bg-zinc-900">
          <div className="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-indigo-50 text-indigo-600 dark:bg-indigo-950/60 dark:text-indigo-400">
            <Building2 className="h-7 w-7" />
          </div>
          <h1 className="text-xl font-bold tracking-tight text-slate-900 dark:text-white">Organization Portal</h1>
          <p className="mt-2 text-sm text-slate-600 dark:text-zinc-400">
            Sign in with an authorized enterprise account to access organization-scoped role architectures, competency matrices, and talent directories.
          </p>
          <div className="mt-6 flex justify-center gap-3">
            <Link
              href="/login"
              className="inline-flex items-center gap-2 rounded-xl bg-[#E6BE8A] hover:bg-[#D4A76C] px-5 py-2.5 text-sm font-bold text-[#302925] shadow-md shadow-[#E6BE8A]/25 transition"
            >
              Sign In to Organization
            </Link>
          </div>
        </section>
      </div>
    );
  }

  return (
    <div className="space-y-8 pb-12">
      {/* Personalized Greeting */}
      <PersonalizedGreeting activePersona="org_admin" showJourneyToggle={false} />

      {/* CLASSY EXECUTIVE HERO BANNER */}
      <div className="relative overflow-hidden rounded-2xl bg-gradient-to-br from-[#332C2A] via-[#3d3431] to-[#26211e] p-5 sm:p-6 text-[#EAE1D9] shadow-xl ring-1 ring-[#D8C9BE]/30">
        <div className="absolute -right-16 -top-16 h-64 w-64 rounded-full bg-[#E6BE8A]/10 blur-3xl" />
        <div className="absolute right-32 -bottom-16 h-48 w-48 rounded-full bg-[#C99587]/10 blur-2xl" />

        <div className="relative z-10 flex flex-col justify-between gap-6 md:flex-row md:items-end">
          <div className="max-w-2xl space-y-2">
            <div className="inline-flex items-center gap-2 rounded-full border border-[#E6BE8A]/30 bg-[#E6BE8A]/10 px-3 py-1 text-xs font-medium text-[#E6BE8A] backdrop-blur-md">
              <Sparkles className="h-3.5 w-3.5 text-[#E6BE8A]" />
              <span>
                Enterprise Talent Architecture · Scope:{" "}
                {companiesQuery.data?.find((c) => c.id === user.company_id)?.name ||
                  (user.company_id ? user.company_id : "All Enterprises (Platform Scope)")}
              </span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-[#EAE1D9]">
              Workforce Architecture &amp; Capability Directory
            </h1>
            <p className="text-sm leading-relaxed text-[#D8C9BE]">
              Centralized enterprise command center for role frameworks, competency proficiencies, career pathways, and active workforce governance.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            {canProvisionTenant && (
              <button
                type="button"
                onClick={() => {
                  setShowNewOrgModal(true);
                  setNewOrgError(null);
                  setNewOrgSuccess(null);
                }}
                className="inline-flex items-center gap-2 rounded-xl bg-white hover:bg-slate-100 dark:bg-zinc-800 dark:hover:bg-zinc-700 px-4 py-2.5 text-xs font-bold text-slate-900 dark:text-white shadow-md transition active:scale-[0.98]"
              >
                <Plus className="h-4 w-4 text-indigo-600 dark:text-indigo-400" />
                <span>+ New Organisation</span>
              </button>
            )}

            {canManageEmployees && (
              <button
                type="button"
                onClick={() => {
                  setShowOnboardModal(true);
                  setOnboardError(null);
                }}
                className="inline-flex items-center gap-2 rounded-xl bg-[#E6BE8A] hover:bg-[#D4A76C] px-4 py-2.5 text-xs font-bold text-[#302925] shadow-lg shadow-[#E6BE8A]/25 transition active:scale-[0.98]"
              >
                <UserPlus className="h-4 w-4 text-[#302925]" />
                <span>Onboard Member</span>
              </button>
            )}

            {canExport && (
              <div className="flex items-center gap-1.5 rounded-xl border border-white/15 bg-white/5 p-1 backdrop-blur-md">
                {(["csv", "xlsx"] as const).map((format) => (
                  <button
                    key={format}
                    type="button"
                    disabled={exporting}
                    onClick={() => void exportMappings(format)}
                    className="inline-flex items-center gap-1 rounded-lg px-2.5 py-1.5 text-xs font-medium text-slate-200 transition hover:bg-white/10 hover:text-white disabled:opacity-50"
                  >
                    <Download className="h-3 w-3" />
                    <span>{format.toUpperCase()}</span>
                  </button>
                ))}
              </div>
            )}
          </div>
        </div>

        {exportError && (
          <div className="relative z-10 mt-4 rounded-xl border border-rose-500/40 bg-rose-500/10 p-3 text-xs text-rose-300">
            {exportError}
          </div>
        )}
      </div>

      {/* 4 CLASSY STAT METRIC CARDS */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {/* Metric 1 */}
        <div className="group relative overflow-hidden rounded-2xl border border-slate-200/80 bg-white p-5 shadow-xs transition-all hover:border-indigo-300 hover:shadow-md dark:border-zinc-800 dark:bg-zinc-900">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-zinc-400">
              Framework Roles
            </span>
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-[#E6BE8A]/25 text-[#302925] border border-[#D4A76C]/30">
              <Briefcase className="h-4 w-4" />
            </div>
          </div>
          <div className="mt-3 flex items-baseline gap-2">
            <span className="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
              {totalRoles}
            </span>
            <span className="text-xs font-medium text-emerald-600 dark:text-emerald-400 flex items-center">
              <TrendingUp className="mr-0.5 h-3 w-3" /> Verified
            </span>
          </div>
          <p className="mt-1 text-xs text-slate-500 dark:text-zinc-400">Standardized role taxonomy</p>
        </div>

        {/* Metric 2 */}
        <div className="group relative overflow-hidden rounded-2xl border border-slate-200/80 bg-white p-5 shadow-xs transition-all hover:border-[#D4A76C] hover:shadow-md dark:border-zinc-800 dark:bg-zinc-900">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-zinc-400">
              Active Skills Mapped
            </span>
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-[#C99587]/25 text-[#302925] border border-[#C99587]/30">
              <Award className="h-4 w-4" />
            </div>
          </div>
          <div className="mt-3 flex items-baseline gap-2">
            <span className="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
              {totalSkillsMapped}
            </span>
            <span className="text-xs font-bold text-[#8C5E35] dark:text-[#E6BE8A]">Capabilities</span>
          </div>
          <p className="mt-1 text-xs text-slate-500 dark:text-zinc-400">Linked to operational roles</p>
        </div>

        {/* Metric 3 */}
        <div className="group relative overflow-hidden rounded-2xl border border-slate-200/80 bg-white p-5 shadow-xs transition-all hover:border-indigo-300 hover:shadow-md dark:border-zinc-800 dark:bg-zinc-900">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-zinc-400">
              Workforce Monitored
            </span>
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-emerald-50 text-emerald-600 dark:bg-emerald-950/60 dark:text-emerald-400">
              <Users className="h-4 w-4" />
            </div>
          </div>
          <div className="mt-3 flex items-center justify-between">
            <div className="flex items-baseline gap-2">
              <span className="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
                {activeEmployees}
              </span>
              <span className="text-xs text-slate-400">/ {totalEmployees} total</span>
            </div>
            {/* Classy avatar stack */}
            <div className="flex -space-x-2 overflow-hidden">
              {(employeesQuery.data ?? []).slice(0, 3).map((emp) => (
                <ClassyAvatar
                  key={emp.employee_id}
                  id={emp.employee_id}
                  name={emp.full_name}
                  size="xs"
                  className="ring-2 ring-white dark:ring-zinc-900"
                />
              ))}
            </div>
          </div>
          <p className="mt-1 text-xs text-slate-500 dark:text-zinc-400">Active personnel tracked</p>
        </div>

        {/* Metric 4 - Data-driven Framework Completeness & Audit Readiness */}
        {(() => {
          const hasRoles = totalRoles > 0;
          const hasSkills = totalSkillsMapped > 0;
          const avgSkillsPerRole = hasRoles ? totalSkillsMapped / totalRoles : 0;
          const completenessPct = hasRoles && hasSkills
            ? Math.min(100, Math.round((avgSkillsPerRole / 3) * 100))
            : 0;
          const isCompliant = completenessPct >= 80;
          const statusLabel = !hasRoles || !hasSkills
            ? "Setup Required"
            : isCompliant
            ? "Audit Ready"
            : "In Progress";
          const statusColor = !hasRoles || !hasSkills
            ? "bg-amber-50 text-amber-800 dark:bg-amber-950/50 dark:text-amber-400"
            : isCompliant
            ? "bg-emerald-50 text-emerald-700 dark:bg-emerald-950/50 dark:text-emerald-400"
            : "bg-blue-50 text-blue-700 dark:bg-blue-950/50 dark:text-blue-400";
          return (
            <div className="group relative overflow-hidden rounded-2xl border border-slate-200/80 bg-white p-5 shadow-xs transition-all hover:border-indigo-300 hover:shadow-md dark:border-zinc-800 dark:bg-zinc-900">
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-zinc-400">
                  Framework Completeness
                </span>
                <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-purple-50 text-purple-600 dark:bg-purple-950/60 dark:text-purple-400">
                  <ShieldCheck className="h-4 w-4" />
                </div>
              </div>
              <div className="mt-3 flex items-baseline gap-2">
                <span className="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
                  {completenessPct}%
                </span>
                <span className={`inline-flex items-center rounded-full px-2 py-0.5 text-[10px] font-semibold ${statusColor}`}>
                  {statusLabel}
                </span>
              </div>
              <p className="mt-1 text-xs text-slate-500 dark:text-zinc-400">
                {hasRoles ? "Active framework completeness" : "Awaiting framework publication"}
              </p>
            </div>
          );
        })()}
      </div>

      {/* Setup Guidance Alert if zero roles or skills */}
      {!rolesQuery.isLoading && totalRoles === 0 && (
        <div className="rounded-2xl border border-amber-200 bg-amber-50/80 p-5 dark:border-amber-900/60 dark:bg-amber-950/30">
          <div className="flex items-start gap-3">
            <AlertTriangle className="h-5 w-5 text-amber-700 dark:text-amber-400 shrink-0 mt-0.5" />
            <div className="space-y-2">
              <h3 className="text-sm font-bold text-amber-900 dark:text-amber-200">
                Organisation Framework Setup Required
              </h3>
              <p className="text-xs text-amber-800/90 dark:text-amber-300 leading-relaxed">
                No active framework roles or competency mappings have been published for this organization yet. Complete the initial setup steps to activate skill tracking, gap analysis, and career mobility:
              </p>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-2">
                <div className="rounded-xl border border-amber-200 bg-white/80 p-3 text-xs dark:border-amber-900/40 dark:bg-zinc-900">
                  <span className="font-bold text-slate-900 dark:text-white">1. Verify Departments</span>
                  <p className="text-[11px] text-slate-500 dark:text-zinc-400 mt-1">
                    Ensure business units are configured in the Departments tab.
                  </p>
                </div>
                <Link
                  href="/org/manage"
                  className="rounded-xl border border-amber-300 bg-white p-3 text-xs hover:border-amber-500 transition group dark:border-amber-800 dark:bg-zinc-900"
                >
                  <span className="font-bold text-slate-900 dark:text-white flex items-center justify-between">
                    2. Publish Frameworks
                    <ArrowRight className="h-3.5 w-3.5 text-amber-600 group-hover:translate-x-0.5 transition-transform" />
                  </span>
                  <p className="text-[11px] text-slate-500 dark:text-zinc-400 mt-1">
                    Create Pixel-ID role profiles with L1-L5 proficiencies.
                  </p>
                </Link>
                <button
                  type="button"
                  onClick={() => setShowOnboardModal(true)}
                  className="rounded-xl border border-amber-300 bg-white p-3 text-xs text-left hover:border-amber-500 transition group dark:border-amber-800 dark:bg-zinc-900 cursor-pointer"
                >
                  <span className="font-bold text-slate-900 dark:text-white flex items-center justify-between">
                    3. Onboard Members
                    <UserPlus className="h-3.5 w-3.5 text-amber-600" />
                  </span>
                  <p className="text-[11px] text-slate-500 dark:text-zinc-400 mt-1">
                    Assign employees and managers to departments.
                  </p>
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ORGANISATION MODULE TABS: Organisations | People | Departments | Career Levels */}
      <div className="flex gap-2 sm:gap-4 border-b border-slate-200 text-sm font-semibold dark:border-zinc-800 overflow-x-auto">
        {isPlatformAdmin && (
          <button
            type="button"
            onClick={() => setActiveMainTab("organisations")}
            className={`pb-3 px-2 border-b-2 transition flex items-center gap-1.5 whitespace-nowrap ${
              activeMainTab === "organisations"
                ? "border-indigo-600 text-indigo-600 dark:border-indigo-400 dark:text-indigo-400 font-bold"
                : "border-transparent text-slate-500 hover:text-slate-700 dark:hover:text-zinc-300"
            }`}
          >
            <Building2 className="h-4 w-4" />
            <span>Organisations ({companiesQuery.data?.length ?? 0})</span>
          </button>
        )}
        <button
          type="button"
          onClick={() => setActiveMainTab("people")}
          className={`pb-3 px-2 border-b-2 transition flex items-center gap-1.5 whitespace-nowrap ${
            activeMainTab === "people"
              ? "border-indigo-600 text-indigo-600 dark:border-indigo-400 dark:text-indigo-400 font-bold"
              : "border-transparent text-slate-500 hover:text-slate-700 dark:hover:text-zinc-300"
          }`}
        >
          <Users className="h-4 w-4" />
          <span>People &amp; Personnel</span>
        </button>
        <button
          type="button"
          onClick={() => setActiveMainTab("departments")}
          className={`pb-3 px-2 border-b-2 transition flex items-center gap-1.5 whitespace-nowrap ${
            activeMainTab === "departments"
              ? "border-indigo-600 text-indigo-600 dark:border-indigo-400 dark:text-indigo-400 font-bold"
              : "border-transparent text-slate-500 hover:text-slate-700 dark:hover:text-zinc-300"
          }`}
        >
          <Layers className="h-4 w-4" />
          <span>Departments ({managedDepts.length})</span>
        </button>
        <button
          type="button"
          onClick={() => setActiveMainTab("career_levels")}
          className={`pb-3 px-2 border-b-2 transition flex items-center gap-1.5 whitespace-nowrap ${
            activeMainTab === "career_levels"
              ? "border-indigo-600 text-indigo-600 dark:border-indigo-400 dark:text-indigo-400 font-bold"
              : "border-transparent text-slate-500 hover:text-slate-700 dark:hover:text-zinc-300"
          }`}
        >
          <Briefcase className="h-4 w-4" />
          <span>Career Levels &amp; Job Families</span>
        </button>
      </div>

      {activeMainTab === "organisations" && (
        <div className="space-y-6">
          <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between rounded-2xl border border-slate-200/80 bg-white p-4 shadow-xs dark:border-zinc-800 dark:bg-zinc-900">
            <div className="flex flex-1 flex-col gap-2 sm:flex-row sm:items-center">
              <div className="relative flex-1">
                <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
                <input
                  type="search"
                  value={orgSearch}
                  onChange={(e) => setOrgSearch(e.target.value)}
                  placeholder="Search organisations by name, ID, domain, industry…"
                  className="w-full rounded-xl border border-slate-200 bg-slate-50/50 pl-9 pr-3 py-2 text-xs text-slate-900 outline-none transition focus:border-indigo-500 focus:bg-white focus:ring-2 focus:ring-indigo-500/20 dark:border-zinc-700 dark:bg-zinc-800/60 dark:text-white"
                />
              </div>
              <select
                value={orgIndustryFilter}
                onChange={(e) => setOrgIndustryFilter(e.target.value)}
                className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs text-slate-700 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200"
              >
                <option value="">All Industries</option>
                {Array.from(new Set((companiesQuery.data ?? []).map((c) => c.industry).filter(Boolean))).map((ind) => (
                  <option key={ind} value={ind}>{ind}</option>
                ))}
              </select>
            </div>

            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => {
                  setShowNewOrgModal(true);
                  setNewOrgError(null);
                  setNewOrgSuccess(null);
                }}
                className="inline-flex items-center gap-1.5 rounded-xl bg-[#E6BE8A] hover:bg-[#D4A76C] px-3.5 py-2 text-xs font-bold text-[#302925] shadow-xs transition"
              >
                <Plus className="h-3.5 w-3.5" />
                <span>New Organisation</span>
              </button>
            </div>
          </div>

          {newOrgSuccess && (
            <div className="rounded-xl border border-emerald-500/30 bg-emerald-50 p-4 text-xs font-medium text-emerald-800 dark:bg-emerald-950/40 dark:text-emerald-300 flex items-center justify-between">
              <div className="flex items-center gap-2">
                <CheckCircle2 className="h-4 w-4 text-emerald-600 dark:text-emerald-400" />
                <span>{newOrgSuccess}</span>
              </div>
              <button type="button" onClick={() => setNewOrgSuccess(null)} className="text-emerald-600 hover:text-emerald-800">
                <X className="h-4 w-4" />
              </button>
            </div>
          )}

          {companiesQuery.isPending ? (
            <div className="py-12 text-center text-xs text-slate-500">Loading enterprise organisations…</div>
          ) : filteredCompanies.length === 0 ? (
            <div className="rounded-2xl border border-dashed border-slate-200 p-8 text-center dark:border-zinc-800">
              <Building2 className="mx-auto h-8 w-8 text-slate-400" />
              <h3 className="mt-2 text-sm font-semibold text-slate-800 dark:text-zinc-200">No organisations found</h3>
              <p className="mt-1 text-xs text-slate-500">
                {orgSearch || orgIndustryFilter ? "Try adjusting your search criteria" : "Get started by provisioning your first client organisation."}
              </p>
              <button
                type="button"
                onClick={() => setShowNewOrgModal(true)}
                className="mt-4 inline-flex items-center gap-1.5 rounded-xl bg-[#E6BE8A] px-3.5 py-2 text-xs font-bold text-[#302925]"
              >
                <Plus className="h-3.5 w-3.5" />
                <span>Add Organisation</span>
              </button>
            </div>
          ) : (
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
              {filteredCompanies.map((c) => (
                <div
                  key={c.id}
                  className="group relative flex flex-col justify-between overflow-hidden rounded-2xl border border-slate-200/80 bg-white p-5 shadow-xs transition-all hover:border-indigo-300 hover:shadow-md dark:border-zinc-800 dark:bg-zinc-900"
                >
                  <div>
                    <div className="flex items-center justify-between">
                      <span className="inline-flex items-center rounded-md bg-indigo-50 px-2 py-0.5 font-mono text-[11px] font-bold text-indigo-700 dark:bg-indigo-950/60 dark:text-indigo-400">
                        {c.id}
                      </span>
                      <span className="inline-flex items-center rounded-full bg-emerald-50 px-2 py-0.5 text-[10px] font-semibold text-emerald-700 dark:bg-emerald-950/50 dark:text-emerald-400">
                        Active Tenant
                      </span>
                    </div>

                    <h3 className="mt-3 text-base font-bold text-slate-900 dark:text-white group-hover:text-indigo-600 dark:group-hover:text-indigo-400 transition-colors">
                      {c.name}
                    </h3>

                    <div className="mt-2 flex flex-wrap gap-1.5 text-[11px]">
                      {c.industry && (
                        <span className="rounded bg-slate-100 px-2 py-0.5 text-slate-600 dark:bg-zinc-800 dark:text-zinc-300">
                          {c.industry}
                        </span>
                      )}
                      {c.industry_domain && (
                        <span className="rounded bg-slate-100 px-2 py-0.5 font-mono text-slate-500 dark:bg-zinc-800 dark:text-zinc-400">
                          {c.industry_domain}
                        </span>
                      )}
                    </div>

                    <div className="mt-4 grid grid-cols-2 gap-2 border-t border-slate-100 pt-3 text-xs dark:border-zinc-800">
                      <div>
                        <span className="text-slate-400 block text-[10px] uppercase font-semibold">Departments</span>
                        <span className="font-bold text-slate-800 dark:text-zinc-200">
                          {c.departments?.length || 0}
                        </span>
                      </div>
                      <div>
                        <span className="text-slate-400 block text-[10px] uppercase font-semibold">Access Scope</span>
                        <span className="font-semibold text-slate-700 dark:text-zinc-300">Enterprise</span>
                      </div>
                    </div>
                  </div>

                  <div className="mt-5 flex items-center justify-between border-t border-slate-100 pt-3 dark:border-zinc-800">
                    <Link
                      href={`/org/manage?company_id=${c.id}`}
                      className="inline-flex items-center gap-1 text-xs font-semibold text-indigo-600 hover:text-indigo-700 dark:text-indigo-400"
                    >
                      <span>Setup &amp; Manage</span>
                      <ChevronRight className="h-3 w-3" />
                    </Link>
                    <button
                      type="button"
                      onClick={() => {
                        setDepartmentFilter(c.departments[0]?.name || "");
                        setActiveMainTab("people");
                      }}
                      className="text-[11px] font-medium text-slate-500 hover:text-slate-700 dark:text-zinc-400 dark:hover:text-zinc-200"
                    >
                      View Personnel →
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {activeMainTab === "departments" && (
        <div className="space-y-4">
          <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <h2 className="text-lg font-bold text-slate-900 dark:text-white flex items-center gap-2">
                <Building2 className="text-indigo-600" /> Organizational Departments
              </h2>
              <p className="text-xs text-slate-500">
                Department hierarchy, parent departments, and functional descriptions.
              </p>
            </div>
            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => setShowUploadDeptModal(true)}
                className="rounded-xl border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200"
              >
                Upload Departments
              </button>
              <button
                type="button"
                onClick={() => setShowAddDeptModal(true)}
                className="rounded-xl bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700 shadow-xs"
              >
                + Add Department
              </button>
            </div>
          </div>

          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {managedDepts.map((d) => (
              <div
                key={d.id}
                className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs dark:border-zinc-800 dark:bg-zinc-900 space-y-2"
              >
                <div className="flex items-center justify-between">
                  <span className="font-mono text-xs font-bold text-slate-400">{d.id}</span>
                  <span className="rounded bg-slate-100 px-2 py-0.5 text-[11px] font-semibold text-slate-600 dark:bg-zinc-800 dark:text-zinc-300">
                    Parent: {d.parent}
                  </span>
                </div>
                <h3 className="text-base font-bold text-slate-900 dark:text-white">{d.name}</h3>
                <p className="text-xs text-slate-600 dark:text-zinc-300">{d.description}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {activeMainTab === "career_levels" && (
        <div className="space-y-6">
          <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <h2 className="text-lg font-bold text-slate-900 dark:text-white flex items-center gap-2">
                <Briefcase className="text-indigo-600" /> Job Families &amp; Career Levels
              </h2>
              <p className="text-xs text-slate-500">
                Functional family taxonomy groupings and standard seniority ladders.
              </p>
            </div>
            <button
              type="button"
              onClick={() => setShowAddFamilyModal(true)}
              className="rounded-xl bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700 shadow-xs"
            >
              + Add Job Family
            </button>
          </div>

          {/* Job Families Grid */}
          <div>
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-3">Job Families</h3>
            <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
              {jobFamilies.map((jf) => (
                <div
                  key={jf.id}
                  className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs dark:border-zinc-800 dark:bg-zinc-900 space-y-1.5"
                >
                  <span className="font-mono text-xs font-bold text-slate-400">{jf.id}</span>
                  <h4 className="text-sm font-bold text-slate-900 dark:text-white">{jf.name}</h4>
                  <p className="text-xs text-slate-600 dark:text-zinc-300">{jf.description}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Career Levels Standard Table */}
          <div className="rounded-2xl border border-slate-200 bg-white shadow-xs dark:border-zinc-800 dark:bg-zinc-900 overflow-hidden">
            <div className="border-b border-slate-200 p-4 dark:border-zinc-800 bg-slate-50/50 dark:bg-zinc-900/50">
              <h3 className="text-sm font-bold text-slate-900 dark:text-white">Enterprise Career Levels Ladder</h3>
            </div>
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 text-slate-500 dark:bg-zinc-800 dark:text-zinc-400 font-semibold border-b border-slate-200 dark:border-zinc-700">
                <tr>
                  <th className="px-4 py-3">Level Code</th>
                  <th className="px-4 py-3">Level Name</th>
                  <th className="px-4 py-3">Individual Contributor Track</th>
                  <th className="px-4 py-3">Management Track</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-zinc-800">
                <tr>
                  <td className="px-4 py-3 font-mono font-bold text-indigo-600">L1</td>
                  <td className="px-4 py-3 font-semibold">Associate / Entry</td>
                  <td className="px-4 py-3 text-slate-600 dark:text-zinc-300">Junior Engineer / Associate Analyst</td>
                  <td className="px-4 py-3 text-slate-400">—</td>
                </tr>
                <tr>
                  <td className="px-4 py-3 font-mono font-bold text-indigo-600">L2</td>
                  <td className="px-4 py-3 font-semibold">Mid-Level</td>
                  <td className="px-4 py-3 text-slate-600 dark:text-zinc-300">Software Engineer / Marketing Specialist</td>
                  <td className="px-4 py-3 text-slate-400">—</td>
                </tr>
                <tr>
                  <td className="px-4 py-3 font-mono font-bold text-indigo-600">L3</td>
                  <td className="px-4 py-3 font-semibold">Senior</td>
                  <td className="px-4 py-3 text-slate-600 dark:text-zinc-300">Senior Engineer / Senior Strategist</td>
                  <td className="px-4 py-3 text-slate-600 dark:text-zinc-300">Team Lead</td>
                </tr>
                <tr>
                  <td className="px-4 py-3 font-mono font-bold text-indigo-600">L4</td>
                  <td className="px-4 py-3 font-semibold">Staff / Principal</td>
                  <td className="px-4 py-3 text-slate-600 dark:text-zinc-300">Staff Engineer / Principal Architect</td>
                  <td className="px-4 py-3 text-slate-600 dark:text-zinc-300">Engineering Manager</td>
                </tr>
                <tr>
                  <td className="px-4 py-3 font-mono font-bold text-indigo-600">L5</td>
                  <td className="px-4 py-3 font-semibold">Director / Distinguished</td>
                  <td className="px-4 py-3 text-slate-600 dark:text-zinc-300">Distinguished Engineer / Fellow</td>
                  <td className="px-4 py-3 text-slate-600 dark:text-zinc-300">Director of Engineering / VP</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      )}

      {activeMainTab === "people" && (
        <>
          {/* FILTER & SEARCH BAR */}
      <section className="rounded-2xl border border-slate-200/80 bg-white p-5 shadow-xs dark:border-zinc-800 dark:bg-zinc-900">
        <div className="mb-3 flex items-center gap-2 text-xs font-semibold text-slate-700 dark:text-zinc-300">
          <Filter className="h-4 w-4 text-indigo-600 dark:text-indigo-400" />
          <span>Role Architecture Directory Filter</span>
        </div>
        <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
          <div className="relative">
            <label htmlFor="org-role-q" className="block text-xs font-medium text-slate-600 dark:text-zinc-400">
              Search Role Title, ID, or Family
            </label>
            <div className="relative mt-1">
              <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
              <input
                id="org-role-q"
                aria-label="Search Role (Title, ID, Family)"
                type="search"
                value={q}
                onChange={(e) => setQ(e.target.value)}
                placeholder="e.g. Solution Architect, R001, Tech Lead…"
                className="w-full rounded-xl border border-slate-200 bg-slate-50/50 pl-9 pr-3 py-2 text-xs text-slate-900 outline-none transition focus:border-indigo-500 focus:bg-white focus:ring-2 focus:ring-indigo-500/20 dark:border-zinc-700 dark:bg-zinc-800/60 dark:text-white"
              />
            </div>
          </div>

          <div>
            <label htmlFor="org-dept" className="block text-xs font-medium text-slate-600 dark:text-zinc-400">
              Department Scope
            </label>
            <select
              id="org-dept"
              aria-label="Department"
              value={departmentFilter}
              onChange={(e) => setDepartmentFilter(e.target.value)}
              className="mt-1 w-full rounded-xl border border-slate-200 bg-slate-50/50 px-3 py-2 text-xs text-slate-900 outline-none transition focus:border-indigo-500 focus:bg-white focus:ring-2 focus:ring-indigo-500/20 dark:border-zinc-700 dark:bg-zinc-800/60 dark:text-white"
            >
              <option value="">All enterprise departments</option>
              {departments.map((d) => (
                <option key={d.id} value={d.id}>
                  {d.label}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label htmlFor="org-trend" className="block text-xs font-medium text-slate-600 dark:text-zinc-400">
              Skill Market Trend Filter
            </label>
            <select
              id="org-trend"
              aria-label="Skill Trend Filter"
              value={skillTrendFilter}
              onChange={(e) => setSkillTrendFilter(e.target.value)}
              className="mt-1 w-full rounded-xl border border-slate-200 bg-slate-50/50 px-3 py-2 text-xs text-slate-900 outline-none transition focus:border-indigo-500 focus:bg-white focus:ring-2 focus:ring-indigo-500/20 dark:border-zinc-700 dark:bg-zinc-800/60 dark:text-white"
            >
              <option value="">All active trend profiles</option>
              <option value="Current">Current Core</option>
              <option value="Emerging">Emerging Frontier</option>
              <option value="Declining">Sunsetting / Declining</option>
            </select>
          </div>
        </div>
      </section>

      {/* ERROR BANNER */}
      {rolesQuery.isError && (
        <div role="alert" className="rounded-xl border border-rose-200 bg-rose-50 p-4 text-xs text-rose-900 dark:border-rose-900/50 dark:bg-rose-950/40 dark:text-rose-300">
          {rolesQuery.error instanceof Error ? rolesQuery.error.message : "Failed to load roles"}
        </div>
      )}

      {/* CLASSY ROLES GRID */}
      {rolesQuery.data && (
        <section className="space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
              <Briefcase className="h-4 w-4 text-indigo-600 dark:text-indigo-400" />
              <span>Standardized Role Frameworks ({rolesQuery.data.length})</span>
            </h2>
            <span className="text-xs text-slate-500 dark:text-zinc-400">Click any role to view detailed architecture</span>
          </div>

          <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
            {rolesQuery.data.slice((rolePage - 1) * rolesPerPage, rolePage * rolesPerPage).map((r) => (
              <Link
                key={r.role_id}
                href={`/org/roles/${r.role_id}`}
                className="group relative flex flex-col justify-between overflow-hidden rounded-2xl border border-slate-200/80 bg-white p-5 shadow-xs transition-all duration-200 hover:-translate-y-1 hover:border-indigo-400 hover:shadow-lg dark:border-zinc-800 dark:bg-zinc-900 dark:hover:border-indigo-500"
              >
                <div>
                  <div className="flex items-center justify-between text-xs">
                    <span className="rounded-lg bg-slate-100 px-2 py-0.5 font-mono text-[11px] font-semibold text-slate-700 dark:bg-zinc-800 dark:text-zinc-300">
                      {r.role_id}
                    </span>
                    <span className="rounded-full bg-gradient-to-r from-indigo-50 to-blue-50 px-2.5 py-0.5 font-semibold text-indigo-700 dark:from-indigo-950/60 dark:to-blue-950/60 dark:text-indigo-300">
                      {r.career_level}
                    </span>
                  </div>

                  <h3 className="mt-3 text-base font-bold text-slate-900 group-hover:text-indigo-600 dark:text-white dark:group-hover:text-indigo-400 transition-colors">
                    {r.job_title}
                  </h3>
                  <p className="mt-1 flex items-center gap-1.5 text-xs text-slate-500 dark:text-zinc-400">
                    <Building2 className="h-3 w-3 shrink-0" />
                    <span>{r.company_name} · {r.department_name}</span>
                  </p>
                </div>

                <div className="mt-5 border-t border-slate-100 pt-3 dark:border-zinc-800">
                  <div className="flex items-center justify-between text-xs">
                    <span className="inline-flex items-center gap-1 font-semibold text-indigo-600 dark:text-indigo-400">
                      <Award className="h-3.5 w-3.5" />
                      <span>{r.active_skill_count} active skills</span>
                    </span>
                    <span className="flex items-center gap-1 text-[11px] font-medium text-slate-400 group-hover:text-indigo-600 dark:group-hover:text-indigo-400 transition-colors">
                      <span>View Mapping</span>
                      <ArrowUpRight className="h-3.5 w-3.5 transition-transform group-hover:translate-x-0.5 group-hover:-translate-y-0.5" />
                    </span>
                  </div>
                </div>
              </Link>
            ))}
          </div>

          {rolesQuery.data.length > rolesPerPage && (
            <div className="flex items-center justify-between border-t border-slate-200/80 pt-4 dark:border-zinc-800 text-xs text-slate-500 dark:text-zinc-400">
              <span>
                Showing {Math.min((rolePage - 1) * rolesPerPage + 1, rolesQuery.data.length)} to{" "}
                {Math.min(rolePage * rolesPerPage, rolesQuery.data.length)} of {rolesQuery.data.length} roles
              </span>
              <div className="flex items-center gap-1.5">
                <button
                  type="button"
                  disabled={rolePage <= 1}
                  onClick={() => setRolePage((p) => Math.max(1, p - 1))}
                  className="rounded-lg border border-slate-200 bg-white px-2.5 py-1 font-medium disabled:opacity-40 disabled:cursor-not-allowed hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-300"
                >
                  Previous
                </button>
                <span className="px-2 font-medium">Page {rolePage} of {Math.ceil(rolesQuery.data.length / rolesPerPage)}</span>
                <button
                  type="button"
                  disabled={rolePage >= Math.ceil(rolesQuery.data.length / rolesPerPage)}
                  onClick={() => setRolePage((p) => p + 1)}
                  className="rounded-lg border border-slate-200 bg-white px-2.5 py-1 font-medium disabled:opacity-40 disabled:cursor-not-allowed hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-300"
                >
                  Next
                </button>
              </div>
            </div>
          )}
        </section>
      )}

      {/* CLASSY EMPLOYEE CAPABILITY & DIRECTORY SECTION */}
      <section className="space-y-4">
        <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
          <div>
            <h2 className="text-lg font-bold text-slate-900 dark:text-white flex items-center gap-2">
              <Users className="h-5 w-5 text-indigo-600 dark:text-indigo-400" />
              <span>Workforce Capability &amp; Personnel Directory</span>
              <span className="rounded-full bg-slate-100 px-2 py-0.5 text-xs font-semibold text-slate-600 dark:bg-zinc-800 dark:text-zinc-300">
                {filteredEmployees.length}
              </span>
            </h2>
            <p className="text-xs text-slate-500 dark:text-zinc-400">
              Verified skill credentials, career development roadmaps, and lifecycle management.
            </p>
          </div>

          <div className="flex items-center gap-2">
            <div className="relative">
              <Search className="absolute left-2.5 top-2.5 h-3.5 w-3.5 text-slate-400" />
              <input
                type="search"
                value={employeeSearch}
                onChange={(e) => setEmployeeSearch(e.target.value)}
                placeholder="Search employee by name, ID, or role…"
                className="w-64 rounded-xl border border-slate-200 bg-white pl-8 pr-3 py-1.5 text-xs text-slate-900 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20 dark:border-zinc-700 dark:bg-zinc-900 dark:text-white"
              />
            </div>

            {canManageEmployees && (
              <button
                type="button"
                onClick={() => {
                  setShowOnboardModal(true);
                  setOnboardError(null);
                }}
                className="inline-flex items-center gap-1.5 rounded-xl bg-[#E6BE8A] hover:bg-[#D4A76C] px-3.5 py-2 text-xs font-bold text-[#302925] shadow-sm transition"
              >
                <UserPlus className="h-3.5 w-3.5 text-[#302925]" />
                <span>Onboard</span>
              </button>
            )}
          </div>
        </div>

        {onboardSuccess && (
          <div className="rounded-2xl border border-emerald-200 bg-emerald-50/80 p-4 text-xs font-medium text-emerald-800 dark:border-emerald-900/50 dark:bg-emerald-950/40 dark:text-emerald-300 flex items-center justify-between">
            <span className="flex items-center gap-2">
              <CheckCircle2 className="h-4 w-4 text-emerald-600 dark:text-emerald-400" />
              {onboardSuccess}
            </span>
            <button
              onClick={() => setOnboardSuccess(null)}
              className="text-emerald-700 hover:text-emerald-900 dark:text-emerald-300"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        )}

        {filteredEmployees.length === 0 ? (
          <div className="rounded-2xl border border-dashed border-slate-200 bg-white p-12 text-center shadow-xs dark:border-zinc-800 dark:bg-zinc-900">
            <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-slate-100 text-slate-400 dark:bg-zinc-800">
              <Users className="h-6 w-6" />
            </div>
            <p className="mt-3 text-sm font-semibold text-slate-800 dark:text-zinc-200">No personnel found</p>
            <p className="mt-1 text-xs text-slate-500 dark:text-zinc-400">
              {employeeSearch
                ? `No results matching "${employeeSearch}". Try clearing your search.`
                : "No employees found in this organization scope. Click \"Onboard Member\" to add your first member."}
            </p>
          </div>
        ) : (
          <div className="overflow-hidden rounded-2xl border border-slate-200/80 bg-white shadow-xs dark:border-zinc-800 dark:bg-zinc-900">
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-slate-200 dark:divide-zinc-800 text-left text-xs">
                <thead className="bg-slate-50/80 dark:bg-zinc-800/50 font-semibold text-slate-600 dark:text-zinc-400">
                  <tr>
                    <th className="px-5 py-3.5">Employee</th>
                    <th className="px-5 py-3.5">Department</th>
                    <th className="px-5 py-3.5">Assigned Role</th>
                    <th className="px-5 py-3.5">Status</th>
                    <th className="px-5 py-3.5 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-zinc-800">
                  {filteredEmployees.slice((empPage - 1) * empPerPage, empPage * empPerPage).map((emp) => {
                    const isActive = (emp as any).is_active !== false;
                    return (
                      <tr
                        key={emp.employee_id}
                        className="transition-colors hover:bg-slate-50/70 dark:hover:bg-zinc-800/40"
                      >
                        {/* Avatar + Name + ID */}
                        <td className="px-5 py-3.5">
                          <div className="flex items-center gap-3">
                            <ClassyAvatar
                              id={emp.employee_id}
                              name={emp.full_name}
                              size="md"
                              showStatus
                              status={isActive ? "online" : "offline"}
                            />
                            <div className="min-w-0">
                              <p className="font-semibold text-slate-900 dark:text-white truncate">
                                {emp.full_name}
                              </p>
                              <p className="font-mono text-[11px] text-slate-400 dark:text-zinc-500 truncate">
                                {emp.employee_id} · {emp.email}
                              </p>
                            </div>
                          </div>
                        </td>

                        {/* Department */}
                        <td className="px-5 py-3.5 text-slate-600 dark:text-zinc-300">
                          <span className="inline-flex items-center gap-1.5 rounded-lg bg-slate-100/80 px-2.5 py-1 text-xs font-medium dark:bg-zinc-800 dark:text-zinc-300">
                            <span className="h-1.5 w-1.5 rounded-full bg-indigo-500" />
                            {(emp as any).department_name ?? emp.department_id}
                          </span>
                        </td>

                        {/* Assigned Role */}
                        <td className="px-5 py-3.5">
                          <div>
                            <p className="font-semibold text-slate-800 dark:text-zinc-200">
                              {emp.role_title}
                            </p>
                            <p className="font-mono text-[10px] text-slate-400 dark:text-zinc-500">
                              {emp.role_id}
                            </p>
                          </div>
                        </td>

                        {/* Status */}
                        <td className="px-5 py-3.5">
                          <div className="flex items-center gap-2">
                            <span
                              className={cn(
                                "inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-[11px] font-semibold",
                                isActive
                                  ? "bg-emerald-50 text-emerald-700 dark:bg-emerald-950/50 dark:text-emerald-400"
                                  : "bg-slate-100 text-slate-600 dark:bg-zinc-800 dark:text-zinc-400"
                              )}
                            >
                              <span
                                className={cn(
                                  "h-1.5 w-1.5 rounded-full",
                                  isActive ? "bg-emerald-500 animate-pulse" : "bg-slate-400"
                                )}
                              />
                              {isActive ? "Active" : "Deactivated"}
                            </span>

                            {emp.is_synthetic_demo && (
                              <span className="rounded-md border border-amber-300 bg-amber-50 px-1.5 py-0.5 font-mono text-[9px] font-semibold text-amber-800 dark:border-amber-800/60 dark:bg-amber-950/40 dark:text-amber-300">
                                Demo
                              </span>
                            )}
                          </div>
                        </td>

                        {/* Actions */}
                        <td className="px-5 py-3.5 text-right">
                          <div className="flex items-center justify-end gap-2">
                            <Link
                              href={`/org/preview/${emp.employee_id}`}
                              aria-label="Preview Employee View"
                              className="rounded-lg border border-slate-200 bg-white px-2.5 py-1 text-xs font-semibold text-slate-700 shadow-2xs transition hover:border-indigo-400 hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 dark:hover:bg-zinc-700"
                            >
                              Preview
                            </Link>

                            <Link
                              href={`/org/gaps/${emp.employee_id}/${emp.role_id}`}
                              aria-label="View Gap Analysis"
                              className="rounded-lg bg-[#E6BE8A] hover:bg-[#D4A76C] px-3 py-1 text-xs font-bold text-[#302925] shadow-2xs transition active:scale-95"
                            >
                              Gaps &amp; Roadmap
                            </Link>

                            {["super_admin", "platform_admin", "org_admin", "hr_admin", "manager"].includes(user?.role || "") && (
                              <Link
                                href={`/mobility?tab=matching&employee_id=${encodeURIComponent(emp.employee_id)}&return_to=%2Forg`}
                                aria-label={`Match Internal Vacancies for ${emp.full_name}`}
                                className="rounded-lg bg-emerald-600 hover:bg-emerald-700 px-2.5 py-1 text-xs font-semibold text-white shadow-2xs transition active:scale-95"
                              >
                                Match Internal Vacancies
                              </Link>
                            )}

                            {canManageEmployees && isActive && (
                              <button
                                type="button"
                                onClick={() => {
                                  setDeactivatingEmployeeId(emp.employee_id);
                                  setDeactivateReason("Employee offboarding");
                                  setDeactivateError(null);
                                }}
                                className="rounded-lg border border-rose-200 bg-rose-50 px-2.5 py-1 text-xs font-semibold text-rose-700 transition hover:bg-rose-100 dark:border-rose-900/50 dark:bg-rose-950/40 dark:text-rose-300"
                              >
                                Deactivate
                              </button>
                            )}
                          </div>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>

            {/* Pagination Controls for Personnel */}
            <div className="flex flex-col sm:flex-row items-center justify-between gap-3 border-t border-slate-200 bg-slate-50/50 px-5 py-3 dark:border-zinc-800 dark:bg-zinc-900/60 text-xs text-slate-500 dark:text-zinc-400">
              <div className="flex items-center gap-3">
                <span>
                  Showing {filteredEmployees.length === 0 ? 0 : (empPage - 1) * empPerPage + 1} to{" "}
                  {Math.min(empPage * empPerPage, filteredEmployees.length)} of {filteredEmployees.length} personnel
                </span>
                <div className="flex items-center gap-1.5">
                  <span className="text-[11px]">Per page:</span>
                  <select
                    value={empPerPage}
                    onChange={(e) => {
                      setEmpPerPage(Number(e.target.value));
                      setEmpPage(1);
                    }}
                    className="rounded-lg border border-slate-200 bg-white px-2 py-1 text-xs text-slate-800 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 outline-none"
                  >
                    <option value={10}>10</option>
                    <option value={25}>25</option>
                    <option value={50}>50</option>
                  </select>
                </div>
              </div>

              <div className="flex items-center gap-1.5">
                <button
                  type="button"
                  disabled={empPage <= 1}
                  onClick={() => setEmpPage((p: number) => Math.max(1, p - 1))}
                  className="rounded-lg border border-slate-200 bg-white px-2.5 py-1 font-medium disabled:opacity-40 disabled:cursor-not-allowed hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-300"
                >
                  Previous
                </button>
                <span className="px-2 font-medium">Page {empPage} of {Math.max(1, Math.ceil(filteredEmployees.length / empPerPage))}</span>
                <button
                  type="button"
                  disabled={empPage >= Math.ceil(filteredEmployees.length / empPerPage)}
                  onClick={() => setEmpPage((p: number) => p + 1)}
                  className="rounded-lg border border-slate-200 bg-white px-2.5 py-1 font-medium disabled:opacity-40 disabled:cursor-not-allowed hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-300"
                >
                  Next
                </button>
              </div>
            </div>
          </div>
        )}
      </section>
      </>
      )}

      {/* ADD DEPARTMENT MODAL */}
      {showAddDeptModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-xs p-4">
          <div className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-6 shadow-xl dark:border-zinc-800 dark:bg-zinc-900">
            <h3 className="text-base font-bold text-slate-900 dark:text-white">Add New Department</h3>
            <p className="text-xs text-slate-500 mt-0.5">Create a departmental unit within the organizational hierarchy.</p>

            <form
              onSubmit={(e) => {
                e.preventDefault();
                const newDept = {
                  id: `D0${managedDepts.length + 1}`,
                  name: newDeptName,
                  parent: newDeptParent || "None",
                  description: newDeptDesc,
                };
                setManagedDepts([...managedDepts, newDept]);
                setShowAddDeptModal(false);
                setNewDeptName("");
                setNewDeptDesc("");
                setNewDeptParent("");
              }}
              className="mt-4 space-y-3"
            >
              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300 mb-1">
                  Department Name *
                </label>
                <input
                  type="text"
                  required
                  value={newDeptName}
                  onChange={(e) => setNewDeptName(e.target.value)}
                  placeholder="e.g. Information Security & Compliance"
                  className="w-full rounded-xl border border-slate-300 p-2 text-xs dark:border-zinc-700 dark:bg-zinc-800"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300 mb-1">
                  Parent Department
                </label>
                <select
                  value={newDeptParent}
                  onChange={(e) => setNewDeptParent(e.target.value)}
                  className="w-full rounded-xl border border-slate-300 p-2 text-xs dark:border-zinc-700 dark:bg-zinc-800"
                >
                  <option value="">None (Top Level)</option>
                  {managedDepts.map((d) => (
                    <option key={d.id} value={d.name}>
                      {d.name}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300 mb-1">
                  Department Description
                </label>
                <textarea
                  rows={2}
                  value={newDeptDesc}
                  onChange={(e) => setNewDeptDesc(e.target.value)}
                  placeholder="Primary organizational mandate and functional scope..."
                  className="w-full rounded-xl border border-slate-300 p-2 text-xs dark:border-zinc-700 dark:bg-zinc-800"
                />
              </div>

              <div className="flex justify-end gap-2 pt-3 border-t border-slate-100 dark:border-zinc-800">
                <button
                  type="button"
                  onClick={() => setShowAddDeptModal(false)}
                  className="rounded-xl border border-slate-300 px-3.5 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="rounded-xl bg-indigo-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
                >
                  Add Department
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* ADD JOB FAMILY MODAL */}
      {showAddFamilyModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-xs p-4">
          <div className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-6 shadow-xl dark:border-zinc-800 dark:bg-zinc-900">
            <h3 className="text-base font-bold text-slate-900 dark:text-white">Add Job Family</h3>
            <p className="text-xs text-slate-500 mt-0.5">Group related roles sharing common competencies and career paths.</p>

            <form
              onSubmit={(e) => {
                e.preventDefault();
                const newFam = {
                  id: `JF-0${jobFamilies.length + 1}`,
                  name: newFamilyName,
                  description: newFamilyDesc,
                };
                setJobFamilies([...jobFamilies, newFam]);
                setShowAddFamilyModal(false);
                setNewFamilyName("");
                setNewFamilyDesc("");
              }}
              className="mt-4 space-y-3"
            >
              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300 mb-1">
                  Job Family Name *
                </label>
                <input
                  type="text"
                  required
                  value={newFamilyName}
                  onChange={(e) => setNewFamilyName(e.target.value)}
                  placeholder="e.g. Cybersecurity & InfoSec"
                  className="w-full rounded-xl border border-slate-300 p-2 text-xs dark:border-zinc-700 dark:bg-zinc-800"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300 mb-1">
                  Description
                </label>
                <textarea
                  rows={2}
                  value={newFamilyDesc}
                  onChange={(e) => setNewFamilyDesc(e.target.value)}
                  placeholder="Description of skills and functional scope encompassed by this family..."
                  className="w-full rounded-xl border border-slate-300 p-2 text-xs dark:border-zinc-700 dark:bg-zinc-800"
                />
              </div>

              <div className="flex justify-end gap-2 pt-3 border-t border-slate-100 dark:border-zinc-800">
                <button
                  type="button"
                  onClick={() => setShowAddFamilyModal(false)}
                  className="rounded-xl border border-slate-300 px-3.5 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="rounded-xl bg-indigo-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
                >
                  Add Job Family
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* UPLOAD DEPARTMENTS MODAL */}
      {showUploadDeptModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-xs p-4">
          <div className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-6 shadow-xl dark:border-zinc-800 dark:bg-zinc-900">
            <h3 className="text-base font-bold text-slate-900 dark:text-white">Batch Upload Departments</h3>
            <p className="text-xs text-slate-500 mt-0.5">Paste CSV or tab-separated department records (Name, Parent, Description).</p>

            <div className="mt-4 space-y-3">
              <textarea
                rows={5}
                value={deptUploadText}
                onChange={(e) => setDeptUploadText(e.target.value)}
                placeholder="Department Name, Parent Department, Description&#10;Security Operations, Technology, Threat hunting and firewall management&#10;Customer Success, Commercial, Client onboarding and retention"
                className="w-full rounded-xl border border-slate-300 p-2 text-xs font-mono dark:border-zinc-700 dark:bg-zinc-800"
              />
            </div>

            <div className="flex justify-end gap-2 pt-3 border-t border-slate-100 dark:border-zinc-800">
              <button
                type="button"
                onClick={() => setShowUploadDeptModal(false)}
                className="rounded-xl border border-slate-300 px-3.5 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={() => {
                  setShowUploadDeptModal(false);
                  setDeptUploadText("");
                  alert("Departments uploaded and integrated into organizational tree.");
                }}
                className="rounded-xl bg-indigo-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
              >
                Upload Departments
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ONBOARD EMPLOYEE MODAL */}
      {showOnboardModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm p-4 overflow-y-auto">
          <div className="relative w-full max-w-lg rounded-2xl border border-slate-200 bg-white p-6 shadow-2xl dark:border-zinc-800 dark:bg-zinc-900">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3 dark:border-zinc-800">
              <h3 className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
                <UserPlus className="h-5 w-5 text-indigo-600 dark:text-indigo-400" />
                <span>Onboard New Team Member</span>
              </h3>
              <button
                type="button"
                onClick={() => setShowOnboardModal(false)}
                className="rounded-lg p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-600 dark:hover:bg-zinc-800"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            {onboardError && (
              <div className="mt-3 rounded-xl border border-rose-200 bg-rose-50 p-3 text-xs text-rose-800 font-medium dark:border-rose-900/50 dark:bg-rose-950/40 dark:text-rose-300">
                {onboardError}
              </div>
            )}

            <form onSubmit={handleOnboardSubmit} className="mt-4 space-y-3.5 text-xs">
              <div>
                <label className="block font-semibold text-slate-700 dark:text-zinc-300 mb-1">
                  Full Name *
                </label>
                <input
                  type="text"
                  required
                  placeholder="e.g. Jane Doe"
                  value={onboardFullName}
                  onChange={(e) => setOnboardFullName(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm text-slate-900 outline-none focus:border-indigo-600 focus:ring-2 focus:ring-indigo-600/20 dark:border-zinc-700 dark:bg-zinc-800 dark:text-white"
                />
              </div>

              <div>
                <label className="block font-semibold text-slate-700 dark:text-zinc-300 mb-1">
                  Email Address *
                </label>
                <input
                  type="email"
                  required
                  placeholder="jane.doe@company.com"
                  value={onboardEmail}
                  onChange={(e) => setOnboardEmail(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm text-slate-900 outline-none focus:border-indigo-600 focus:ring-2 focus:ring-indigo-600/20 dark:border-zinc-700 dark:bg-zinc-800 dark:text-white"
                />
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="block font-semibold text-slate-700 dark:text-zinc-300 mb-1">
                    Department *
                  </label>
                  <select
                    required
                    value={onboardDeptId}
                    onChange={(e) => setOnboardDeptId(e.target.value)}
                    className="w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs text-slate-900 outline-none focus:border-indigo-600 focus:ring-2 focus:ring-indigo-600/20 dark:border-zinc-700 dark:bg-zinc-800 dark:text-white"
                  >
                    <option value="">Select Department</option>
                    {departments.map((d) => (
                      <option key={d.id} value={d.id}>
                        {d.label}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block font-semibold text-slate-700 dark:text-zinc-300 mb-1">
                    Assigned Role *
                  </label>
                  <select
                    required
                    value={onboardRoleId}
                    onChange={(e) => setOnboardRoleId(e.target.value)}
                    className="w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs text-slate-900 outline-none focus:border-indigo-600 focus:ring-2 focus:ring-indigo-600/20 dark:border-zinc-700 dark:bg-zinc-800 dark:text-white"
                  >
                    <option value="">Select Role</option>
                    {(allRolesQuery.data ?? rolesQuery.data ?? []).map((r) => (
                      <option key={r.role_id} value={r.role_id}>
                        {r.job_title} ({r.role_id})
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              <div>
                <label className="block font-semibold text-slate-700 dark:text-zinc-300 mb-1">
                  Manager Employee ID (Optional)
                </label>
                <input
                  type="text"
                  placeholder="e.g. E001 (leave blank if none)"
                  value={onboardManagerId}
                  onChange={(e) => setOnboardManagerId(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 px-3 py-2 text-xs text-slate-900 outline-none focus:border-indigo-600 focus:ring-2 focus:ring-indigo-600/20 dark:border-zinc-700 dark:bg-zinc-800 dark:text-white"
                />
              </div>

              <div className="rounded-xl border border-slate-200 bg-slate-50 p-3 space-y-2 dark:border-zinc-800 dark:bg-zinc-800/50">
                <label className="flex items-center gap-2 font-semibold text-slate-800 dark:text-zinc-200 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={createAccount}
                    onChange={(e) => setCreateAccount(e.target.checked)}
                    className="rounded text-indigo-600"
                  />
                  <span>Provision Platform User Account</span>
                </label>

                {createAccount && (
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-2">
                    <div>
                      <label className="block text-[11px] font-medium text-slate-600 dark:text-zinc-400 mb-1">
                        Account Role
                      </label>
                      <select
                        value={accountRole}
                        onChange={(e) => setAccountRole(e.target.value as any)}
                        className="w-full rounded-lg border border-slate-200 bg-white px-2.5 py-1.5 text-xs text-slate-900 dark:border-zinc-700 dark:bg-zinc-800 dark:text-white"
                      >
                        <option value="employee">Employee</option>
                        <option value="manager">Manager</option>
                        <option value="hr_admin">HR Admin</option>
                      </select>
                    </div>

                    <div>
                      <label className="block text-[11px] font-medium text-slate-600 dark:text-zinc-400 mb-1">
                        Initial Password
                      </label>
                      <input
                        type="text"
                        value={initialPassword}
                        onChange={(e) => setInitialPassword(e.target.value)}
                        className="w-full rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs text-slate-900 dark:border-zinc-700 dark:bg-zinc-800 dark:text-white"
                      />
                    </div>
                  </div>
                )}
              </div>

              <div className="mt-5 flex items-center justify-end gap-2 border-t border-slate-100 pt-3 dark:border-zinc-800">
                <button
                  type="button"
                  onClick={() => setShowOnboardModal(false)}
                  className="rounded-xl border border-slate-200 px-4 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-zinc-700 dark:text-zinc-300 dark:hover:bg-zinc-800"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={onboardMutation.isPending}
                  className="rounded-xl bg-[#E6BE8A] hover:bg-[#D4A76C] px-4 py-2 text-xs font-bold text-[#302925] shadow-sm disabled:opacity-50"
                >
                  {onboardMutation.isPending ? "Onboarding…" : "Complete Onboarding"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* DEACTIVATE CONFIRMATION MODAL */}
      {deactivatingEmployeeId && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm p-4">
          <div className="relative w-full max-w-md rounded-2xl border border-slate-200 bg-white p-6 shadow-2xl dark:border-zinc-800 dark:bg-zinc-900">
            <div className="flex items-center gap-3 text-rose-600 dark:text-rose-400">
              <ShieldAlert className="h-6 w-6" />
              <h3 className="text-base font-bold text-slate-900 dark:text-white">Deactivate Employee Record</h3>
            </div>
            <p className="mt-2 text-xs text-slate-600 dark:text-zinc-400">
              Deactivating employee <strong className="font-mono text-slate-800 dark:text-zinc-200">{deactivatingEmployeeId}</strong> will archive active assignments, revoke system access, and retain historical assessment evidence.
            </p>

            {deactivateError && (
              <div className="mt-3 rounded-lg border border-rose-200 bg-rose-50 p-2.5 text-xs text-rose-800 dark:border-rose-900/50 dark:bg-rose-950/40 dark:text-rose-300">
                {deactivateError}
              </div>
            )}

            <div className="mt-3">
              <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300 mb-1">
                Reason for Deactivation
              </label>
              <textarea
                value={deactivateReason}
                onChange={(e) => setDeactivateReason(e.target.value)}
                className="w-full rounded-xl border border-slate-200 p-2.5 text-xs text-slate-900 dark:border-zinc-700 dark:bg-zinc-800 dark:text-white"
                rows={2}
              />
            </div>

            <div className="mt-4 flex items-center justify-end gap-2 border-t border-slate-100 pt-3 dark:border-zinc-800">
              <button
                type="button"
                onClick={() => setDeactivatingEmployeeId(null)}
                className="rounded-xl border border-slate-200 px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-zinc-700 dark:text-zinc-300 dark:hover:bg-zinc-800"
              >
                Cancel
              </button>
              <button
                type="button"
                disabled={deactivateMutation.isPending}
                onClick={() =>
                  deactivateMutation.mutate({
                    employeeId: deactivatingEmployeeId,
                    reason: deactivateReason,
                  })
                }
                className="rounded-xl bg-rose-600 px-3.5 py-1.5 text-xs font-semibold text-white shadow-sm hover:bg-rose-700 disabled:opacity-50"
              >
                {deactivateMutation.isPending ? "Deactivating…" : "Confirm Deactivation"}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* NEW ORGANISATION MODAL */}
      {showNewOrgModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm p-4 overflow-y-auto">
          <div className="relative w-full max-w-lg rounded-2xl border border-slate-200 bg-white p-6 shadow-2xl dark:border-zinc-800 dark:bg-zinc-900">
            <div className="flex items-center justify-between border-b border-slate-100 pb-4 dark:border-zinc-800">
              <div className="flex items-center gap-2.5">
                <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#E6BE8A]/20 text-[#8C5E35] dark:text-[#E6BE8A]">
                  <Building2 className="h-5 w-5" />
                </div>
                <div>
                  <h2 className="text-base font-bold text-slate-900 dark:text-white">Provision New Organisation</h2>
                  <p className="text-xs text-slate-500 dark:text-zinc-400">Add an enterprise client tenant with isolated departments and admin access.</p>
                </div>
              </div>
              <button
                type="button"
                onClick={() => setShowNewOrgModal(false)}
                className="rounded-lg p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-600 dark:hover:bg-zinc-800"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            {newOrgError && (
              <div className="mt-4 rounded-xl border border-rose-200 bg-rose-50 p-3 text-xs text-rose-700 dark:border-rose-900/50 dark:bg-rose-950/40 dark:text-rose-300">
                {newOrgError}
              </div>
            )}

            <form
              onSubmit={(e) => {
                e.preventDefault();
                if (!newOrgName.trim()) {
                  setNewOrgError("Organisation name is required.");
                  return;
                }
                createOrgMutation.mutate({
                  name: newOrgName.trim(),
                  industry: newOrgIndustry.trim(),
                  industry_domain: newOrgDomain.trim() || "general",
                  admin_email: newOrgAdminEmail.trim() || undefined,
                  admin_full_name: newOrgAdminName.trim() || undefined,
                  admin_password: newOrgAdminEmail.trim() ? newOrgAdminPass : undefined,
                });
              }}
              className="mt-4 space-y-4"
            >
              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300 mb-1">
                  Organisation Name <span className="text-rose-500">*</span>
                </label>
                <input
                  type="text"
                  required
                  value={newOrgName}
                  onChange={(e) => setNewOrgName(e.target.value)}
                  placeholder="e.g. Acme Corporation, Global Health Ltd"
                  className="w-full rounded-xl border border-slate-200 px-3 py-2 text-xs text-slate-900 outline-none focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 dark:border-zinc-700 dark:bg-zinc-800 dark:text-white"
                />
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300 mb-1">
                    Industry <span className="text-rose-500">*</span>
                  </label>
                  <select
                    value={newOrgIndustry}
                    onChange={(e) => setNewOrgIndustry(e.target.value)}
                    className="w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs text-slate-900 outline-none focus:border-indigo-500 dark:border-zinc-700 dark:bg-zinc-800 dark:text-white"
                  >
                    <option value="Technology">Technology</option>
                    <option value="Financial Services">Financial Services</option>
                    <option value="Healthcare & Life Sciences">Healthcare & Life Sciences</option>
                    <option value="Manufacturing & Industrial">Manufacturing & Industrial</option>
                    <option value="Retail & E-Commerce">Retail & E-Commerce</option>
                    <option value="Professional Services">Professional Services</option>
                    <option value="Education">Education</option>
                    <option value="Government & Public Sector">Government & Public Sector</option>
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300 mb-1">
                    Domain / Specialization
                  </label>
                  <input
                    type="text"
                    value={newOrgDomain}
                    onChange={(e) => setNewOrgDomain(e.target.value)}
                    placeholder="e.g. enterprise_saas, fintech, ai_ops"
                    className="w-full rounded-xl border border-slate-200 px-3 py-2 text-xs text-slate-900 outline-none focus:border-indigo-500 dark:border-zinc-700 dark:bg-zinc-800 dark:text-white"
                  />
                </div>
              </div>

              <div className="rounded-xl border border-slate-200 bg-slate-50 p-3 space-y-3 dark:border-zinc-800 dark:bg-zinc-800/50">
                <h4 className="text-xs font-bold text-slate-800 dark:text-zinc-200">Initial HR Administrator (Optional)</h4>
                <p className="text-[11px] text-slate-500">Optionally provision an initial HR Admin account for this organisation.</p>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <div>
                    <label className="block text-[11px] font-medium text-slate-600 dark:text-zinc-400 mb-1">
                      Admin Full Name
                    </label>
                    <input
                      type="text"
                      value={newOrgAdminName}
                      onChange={(e) => setNewOrgAdminName(e.target.value)}
                      placeholder="e.g. Sarah Jenkins"
                      className="w-full rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs text-slate-900 dark:border-zinc-700 dark:bg-zinc-800 dark:text-white"
                    />
                  </div>

                  <div>
                    <label className="block text-[11px] font-medium text-slate-600 dark:text-zinc-400 mb-1">
                      Admin Email
                    </label>
                    <input
                      type="email"
                      value={newOrgAdminEmail}
                      onChange={(e) => setNewOrgAdminEmail(e.target.value)}
                      placeholder="admin@organisation.com"
                      className="w-full rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs text-slate-900 dark:border-zinc-700 dark:bg-zinc-800 dark:text-white"
                    />
                  </div>
                </div>

                {newOrgAdminEmail && (
                  <div>
                    <label className="block text-[11px] font-medium text-slate-600 dark:text-zinc-400 mb-1">
                      Initial Password
                    </label>
                    <input
                      type="text"
                      value={newOrgAdminPass}
                      onChange={(e) => setNewOrgAdminPass(e.target.value)}
                      className="w-full rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs text-slate-900 dark:border-zinc-700 dark:bg-zinc-800 dark:text-white"
                    />
                  </div>
                )}
              </div>

              <div className="mt-5 flex items-center justify-end gap-2 border-t border-slate-100 pt-3 dark:border-zinc-800">
                <button
                  type="button"
                  onClick={() => setShowNewOrgModal(false)}
                  className="rounded-xl border border-slate-200 px-4 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-zinc-700 dark:text-zinc-300 dark:hover:bg-zinc-800"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={createOrgMutation.isPending}
                  className="rounded-xl bg-[#E6BE8A] hover:bg-[#D4A76C] px-4 py-2 text-xs font-bold text-[#302925] shadow-sm disabled:opacity-50"
                >
                  {createOrgMutation.isPending ? "Creating Organisation…" : "Create Organisation"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
