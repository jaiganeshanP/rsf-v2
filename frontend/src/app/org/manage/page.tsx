"use client";

import { useState, useEffect, type FormEvent } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import {
  ArrowRight,
  ShieldAlert,
  Building2,
  Plus,
  Users,
  Settings2,
  CheckCircle2,
  ChevronRight,
  Layers,
  X,
  ExternalLink,
} from "lucide-react";
import { useAuth } from "@/lib/auth-context";
import { api as rsfApi, getAuthToken } from "@/lib/api";
import { useMotion } from "@/components/motion/MotionProvider";

type Department = {
  id: string;
  name: string;
  parent_department_id: string | null;
  is_active: boolean;
};

type MappingDraft = {
  id: string;
  pixel_id: string;
  status: "Draft" | "Withdrawn" | "Published" | "Changes Requested";
  required_level: number;
  reason: string;
  authored_by: number | null;
};

type Proposal = {
  id: string;
  pixel_id: string | null;
  batch_uid?: string | null;
  status: string;
  reason: string;
  review_reason?: string | null;
  before: { required_level?: number; requirement_type?: string; importance?: string };
  proposed: { required_level?: number; requirement_type?: string; importance?: string; rows?: number; new_roles?: number; new_skills?: number };
};

async function orgApi<T>(path: string, body?: unknown): Promise<T> {
  const r = await fetch(`/api/v1/org${path}`, {
    method: body ? "POST" : "GET",
    headers: {
      Authorization: `Bearer ${getAuthToken()}`,
      "Content-Type": "application/json",
    },
    ...(body ? { body: JSON.stringify(body) } : {}),
  });
  const data = await r.json();
  if (!r.ok) {
    throw new Error(typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail));
  }
  return data;
}

export default function OrganisationManagement() {
  const { user, isLoading, hasPermission } = useAuth();
  const { addToast } = useMotion();
  const client = useQueryClient();
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [pixel, setPixel] = useState("");
  const [accountRole, setAccountRole] = useState("hr_admin");
  const [createProfile, setCreateProfile] = useState(false);

  // Company management state
  const [selectedCompanyId, setSelectedCompanyId] = useState<string>("");
  const [importBatch, setImportBatch] = useState("");
  const [reviewing, setReviewing] = useState(false);
  const [showNewOrgModal, setShowNewOrgModal] = useState(false);
  const [newOrgName, setNewOrgName] = useState("");
  const [newOrgIndustry, setNewOrgIndustry] = useState("Technology");
  const [newOrgDomain, setNewOrgDomain] = useState("enterprise_software");
  const [newOrgAdminEmail, setNewOrgAdminEmail] = useState("");
  const [newOrgAdminName, setNewOrgAdminName] = useState("");
  const [newOrgAdminPass, setNewOrgAdminPass] = useState("TempPassword123!");
  const [newOrgError, setNewOrgError] = useState<string | null>(null);

  const setup = hasPermission("org:manage");
  const canPropose = hasPermission("mapping:propose");
  const isPlatformAdmin = user?.role === "platform_admin" || user?.role === "super_admin";

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    setPixel(params.get("pixel_id") || "");
    setImportBatch(params.get("batch_uid") || "");
    const paramCid = params.get("company_id");
    if (paramCid) {
      setSelectedCompanyId(paramCid);
    } else if (user?.company_id) {
      setSelectedCompanyId(user.company_id);
    }
  }, [user?.company_id]);

  const companiesQuery = useQuery({
    queryKey: ["org-companies"],
    queryFn: () => rsfApi.org.getCompanies(),
    enabled: Boolean(user),
  });

  useEffect(() => {
    const fallback = user?.company_id || companiesQuery.data?.[0]?.id;
    if (fallback) setSelectedCompanyId((selected) => selected || fallback);
  }, [companiesQuery.data, user?.company_id]);

  const effectiveCompanyId = isPlatformAdmin ? selectedCompanyId : user?.company_id || selectedCompanyId;

  const depts = useQuery({
    queryKey: ["managed-departments", user?.id, effectiveCompanyId],
    queryFn: () =>
      orgApi<Department[]>(`/departments${effectiveCompanyId ? `?company_id=${effectiveCompanyId}` : ""}`),
    enabled: setup && Boolean(effectiveCompanyId),
  });

  const jobRoles = useQuery({
    queryKey: ["member-job-roles", user?.id],
    queryFn: () => rsfApi.org.searchRoles({}),
    enabled: setup && Boolean(effectiveCompanyId) && createProfile,
  });

  const drafts = useQuery({
    queryKey: ["mapping-drafts", user?.id],
    queryFn: () => orgApi<MappingDraft[]>("/mapping-drafts"),
    enabled: canPropose,
  });

  const proposals = useQuery({
    queryKey: ["mapping-proposals", user?.id, "review", importBatch],
    queryFn: () => orgApi<Proposal[]>(`/mapping-proposals${importBatch ? `?batch_uid=${encodeURIComponent(importBatch)}` : ""}`),
    enabled: canPropose,
  });

  const createCompanyMutation = useMutation({
    mutationFn: (payload: {
      name: string;
      industry: string;
      industry_domain: string;
      admin_email?: string;
      admin_full_name?: string;
      admin_password?: string;
    }) => rsfApi.org.createCompany(payload),
    onSuccess: (data) => {
      setNotice(`Organisation "${data.name}" (${data.id}) registered successfully!`);
      setNewOrgError(null);
      setShowNewOrgModal(false);
      setNewOrgName("");
      setNewOrgAdminEmail("");
      setNewOrgAdminName("");
      setSelectedCompanyId(data.id);
      client.invalidateQueries({ queryKey: ["org-companies"] });
      client.invalidateQueries({ queryKey: ["managed-departments"] });
    },
    onError: (err: any) => {
      setNewOrgError(err.message || "Failed to create organisation");
    },
  });

  async function submit(
    e: FormEvent<HTMLFormElement>,
    path: string,
    convert?: (f: FormData) => unknown
  ) {
    e.preventDefault();
    setError("");
    setNotice("");
    const form = e.currentTarget;
    const f = new FormData(form);
    const reviewingMapping = path.startsWith("/mapping-proposals/") && path.endsWith("/review");
    if (reviewingMapping) setReviewing(true);
    try {
      const saved = await orgApi<{ employee_id?: string; status?: string }>(
        path,
        convert ? convert(f) : Object.fromEntries(f)
      );
      form.reset();
      if (path.startsWith("/members")) {
        setAccountRole("hr_admin");
        setCreateProfile(false);
      }
      setNotice(reviewingMapping
        ? saved.status === "Published" ? "Mapping approved and published." : "Mapping returned with changes requested."
        : path.startsWith("/members") && saved.employee_id
          ? `Saved successfully. Employee ID: ${saved.employee_id}`
          : "Saved successfully."
      );
      await client.invalidateQueries({ queryKey: ["managed-departments"] });
      await client.invalidateQueries({ queryKey: ["mapping-proposals"] });
      await client.invalidateQueries({ queryKey: ["mapping-drafts"] });
      if (reviewingMapping) {
        addToast({ type: "success", title: saved.status === "Published" ? "Framework changes published" : "Changes requested" });
        await client.invalidateQueries({ queryKey: ["dm-history"] });
        await client.invalidateQueries({ queryKey: ["dataset-records"] });
        await client.invalidateQueries({ queryKey: ["org-role-detail"] });
        await client.invalidateQueries({ queryKey: ["org-roles"] });
        await client.invalidateQueries({ queryKey: ["app-roles-list"] });
        await client.invalidateQueries({ queryKey: ["member-job-roles"] });
      }
    } catch (err) {
      setError((err as Error).message);
      if (reviewingMapping) addToast({ type: "error", title: "Review decision failed", description: (err as Error).message });
    } finally {
      if (reviewingMapping) setReviewing(false);
    }
  }

  const input =
    "block w-full rounded-xl border border-slate-200 bg-white p-2.5 text-xs text-slate-900 outline-none transition focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 dark:border-zinc-700 dark:bg-zinc-800 dark:text-white";

  if (isLoading) return <p className="p-6 text-sm text-slate-500">Loading…</p>;

  if (!canPropose && !setup) {
    return (
      <div className="mx-auto max-w-lg py-16 text-center space-y-4">
        <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-amber-50 text-amber-600 dark:bg-amber-950/60 dark:text-amber-400 border border-amber-200 dark:border-amber-800">
          <ShieldAlert className="h-7 w-7" />
        </div>
        <h2 className="text-xl font-bold text-slate-900 dark:text-white">Access Restricted</h2>
        <p className="text-sm text-slate-600 dark:text-zinc-400">
          You don&apos;t have access to Organisation Management. Mappings and governance reviews require manager or administrative permissions.
        </p>
        <div className="pt-2">
          <Link
            href={user?.role === "employee" ? "/me" : user?.role === "manager" ? "/manager" : "/"}
            className="inline-flex items-center gap-2 rounded-xl bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-blue-700 transition"
          >
            <span>Go to {user?.role === "employee" ? "My Growth" : "Dashboard"}</span>
            <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
      </div>
    );
  }

  const activeCompanyName =
    companiesQuery.data?.find((c) => c.id === effectiveCompanyId)?.name ||
    user?.company_id ||
    "Platform administration";

  return (
    <div className="space-y-8 pb-16">
      {/* HEADER HERO */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between rounded-2xl bg-gradient-to-r from-slate-900 via-slate-800 to-indigo-950 p-6 text-white shadow-lg">
        <div>
          <div className="inline-flex items-center gap-1.5 rounded-full bg-white/10 px-3 py-1 text-xs font-medium text-slate-200">
            <Building2 className="h-3.5 w-3.5 text-[#E6BE8A]" />
            <span>Company: {effectiveCompanyId ? `${activeCompanyName} (${effectiveCompanyId})` : "Platform administration"}</span>
          </div>
          <h1 className="mt-2 text-2xl font-bold tracking-tight text-white sm:text-3xl">
            Organisation setup &amp; reviews
          </h1>
          <p className="mt-1 text-xs text-slate-300">
            Enterprise structure, department hierarchies, member onboarding, and governed framework change proposals.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          {(isPlatformAdmin || setup) && (
            <button
              type="button"
              onClick={() => {
                setShowNewOrgModal(true);
                setNewOrgError(null);
              }}
              className="inline-flex items-center gap-1.5 rounded-xl bg-[#E6BE8A] hover:bg-[#D4A76C] px-4 py-2.5 text-xs font-bold text-[#302925] shadow-md transition"
            >
              <Plus className="h-4 w-4" />
              <span>+ Add Organisation</span>
            </button>
          )}
          <Link
            href="/org"
            className="inline-flex items-center gap-1.5 rounded-xl border border-white/20 bg-white/10 px-4 py-2.5 text-xs font-semibold text-white hover:bg-white/20 transition"
          >
            <span>Organisations Directory</span>
            <ChevronRight className="h-3.5 w-3.5" />
          </Link>
        </div>
      </div>

      {error && (
        <div role="alert" className="rounded-xl border border-rose-200 bg-rose-50 p-3 text-xs font-medium text-rose-800 dark:border-rose-900/40 dark:bg-rose-950/40 dark:text-rose-300">
          {error}
        </div>
      )}
      {notice && (
        <div role="status" className="flex items-center gap-2 rounded-xl border border-emerald-200 bg-emerald-50 p-3 text-xs font-medium text-emerald-800 dark:border-emerald-900/40 dark:bg-emerald-950/40 dark:text-emerald-300">
          <CheckCircle2 aria-hidden="true" className="h-4 w-4 motion-safe:animate-[bounce_600ms_ease-out_1]" />
          {notice}
        </div>
      )}

      {/* SECTION 1: ORGANISATION SETUP & DEPARTMENTS */}
      {setup && (
        <div className="space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 border-b border-slate-200 pb-3 dark:border-zinc-800">
            <div>
              <h2 className="text-lg font-bold text-slate-900 dark:text-white flex items-center gap-2">
                <Building2 className="h-5 w-5 text-indigo-600 dark:text-indigo-400" />
                <span>Enterprise Organisation Setup</span>
              </h2>
              <p className="text-xs text-slate-500">
                Configure departments and user accounts for the active client organisation.
              </p>
            </div>

            {/* If Platform Admin, provide company selector */}
            {isPlatformAdmin && companiesQuery.data && (
              <div className="flex items-center gap-2">
                <span className="text-xs font-semibold text-slate-600 dark:text-zinc-400">Target Organisation:</span>
                <select
                  value={effectiveCompanyId}
                  onChange={(e) => setSelectedCompanyId(e.target.value)}
                  className="rounded-xl border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-slate-900 shadow-xs dark:border-zinc-700 dark:bg-zinc-800 dark:text-white"
                >
                  {companiesQuery.data.map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.name} ({c.id})
                    </option>
                  ))}
                </select>
              </div>
            )}
          </div>

          <div className="grid gap-6 lg:grid-cols-2">
            {/* Departments */}
            <section className="space-y-4 rounded-2xl border border-slate-200/80 bg-white p-5 shadow-xs dark:border-zinc-800 dark:bg-zinc-900">
              <div className="flex items-center justify-between">
                <h2 className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
                  <Layers className="h-4 w-4 text-indigo-600 dark:text-indigo-400" />
                  <span>Departments ({depts.data?.length ?? 0})</span>
                </h2>
                <span className="text-[11px] font-mono text-slate-400">{effectiveCompanyId}</span>
              </div>

              <ul className="max-h-48 overflow-y-auto divide-y divide-slate-100 rounded-xl border border-slate-100 p-2 text-xs dark:divide-zinc-800 dark:border-zinc-800">
                {depts.isPending ? (
                  <li className="p-2 text-slate-400">Loading departments…</li>
                ) : depts.data?.length === 0 ? (
                  <li className="p-2 text-slate-400">No departments configured yet.</li>
                ) : (
                  depts.data?.map((d) => (
                    <li key={d.id} className="flex items-center justify-between py-1.5 px-2">
                      <span className="font-medium text-slate-800 dark:text-zinc-200">{d.name}</span>
                      <span className="text-[11px] text-slate-400">
                        {d.parent_department_id
                          ? ` · Parent: ${depts.data?.find((p) => p.id === d.parent_department_id)?.name || d.parent_department_id}`
                          : " · Top-level"}
                        {!d.is_active && " · Archived"}
                      </span>
                    </li>
                  ))
                )}
              </ul>

              <form
                className="space-y-3 pt-2"
                onSubmit={(e) =>
                  submit(e, effectiveCompanyId ? `/departments?company_id=${effectiveCompanyId}` : "/departments", (f) => ({
                    name: f.get("name"),
                    parent_department_id: f.get("parent_department_id") || null,
                  }))
                }
              >
                <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300">
                  Department name
                  <input name="name" required className={`${input} mt-1`} placeholder="e.g. Data Analytics" />
                </label>
                <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300">
                  Parent department
                  <select name="parent_department_id" className={`${input} mt-1`}>
                    <option value="">None (Top-level)</option>
                    {depts.data
                      ?.filter((d) => d.is_active)
                      .map((d) => (
                        <option value={d.id} key={d.id}>
                          {d.name}
                        </option>
                      ))}
                  </select>
                </label>
                <button
                  type="submit"
                  className="rounded-xl bg-slate-900 px-4 py-2 text-xs font-bold text-white shadow-xs hover:bg-slate-800 dark:bg-white dark:text-slate-900 dark:hover:bg-slate-100 transition"
                >
                  Add department
                </button>
              </form>
            </section>

            {/* Create Organisation Account */}
            <section className="space-y-4 rounded-2xl border border-slate-200/80 bg-white p-5 shadow-xs dark:border-zinc-800 dark:bg-zinc-900">
              <div className="flex items-center justify-between">
                <h2 className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
                  <Users className="h-4 w-4 text-indigo-600 dark:text-indigo-400" />
                  <span>Create organisation account</span>
                </h2>
                <span className="text-[11px] font-mono text-slate-400">{effectiveCompanyId}</span>
              </div>

              <form
                className="space-y-3"
                onSubmit={(event) =>
                  submit(
                    event,
                    effectiveCompanyId ? `/members?company_id=${effectiveCompanyId}` : "/members",
                    (fields) => ({
                      email: fields.get("email"),
                      full_name: fields.get("full_name"),
                      password: fields.get("password"),
                      role: accountRole,
                      employee_id: createProfile ? null : fields.get("employee_id") || null,
                      job_role_id: createProfile ? fields.get("job_role_id") : null,
                      manager_id: createProfile ? fields.get("manager_id") || null : null,
                    })
                  )
                }
              >
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300">
                    Full name
                    <input className={`${input} mt-1`} name="full_name" required minLength={2} maxLength={255} placeholder="Alex Chen" />
                  </label>
                  <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300">
                    Email
                    <input className={`${input} mt-1`} name="email" type="email" required maxLength={255} placeholder="alex@company.com" />
                  </label>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300">
                    Initial password
                    <input className={`${input} mt-1`} name="password" type="password" required minLength={8} maxLength={128} defaultValue="TempPassword123!" />
                  </label>
                  <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300">
                    Account role
                    <select
                      className={`${input} mt-1`}
                      value={accountRole}
                      onChange={(event) => {
                        setAccountRole(event.target.value);
                        setCreateProfile(false);
                      }}
                    >
                      <option value="hr_admin">HR Admin</option>
                      <option value="manager">Manager</option>
                      <option value="employee">Employee</option>
                    </select>
                  </label>
                </div>

                {accountRole === "employee" && (
                  <label className="flex items-center gap-2 pt-1 text-xs text-slate-700 dark:text-zinc-300 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={createProfile}
                      onChange={(event) => setCreateProfile(event.target.checked)}
                      className="rounded text-indigo-600"
                    />
                    <span>Create a new employee profile</span>
                  </label>
                )}

                {createProfile ? (
                  <div className="space-y-3 rounded-xl border border-slate-100 bg-slate-50/50 p-3 dark:border-zinc-800 dark:bg-zinc-800/40">
                    <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300">
                      Job role
                      <select className={`${input} mt-1`} name="job_role_id" required defaultValue="">
                        <option value="">{jobRoles.isPending ? "Loading job roles…" : "Choose a job role"}</option>
                        {jobRoles.data?.map((role) => (
                          <option key={role.role_id} value={role.role_id}>
                            {role.job_title} ({role.role_id})
                          </option>
                        ))}
                      </select>
                    </label>
                    {jobRoles.isError && <p role="alert" className="text-xs text-rose-500">Unable to load organisation job roles.</p>}
                    <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300">
                      Manager employee ID (optional)
                      <input className={`${input} mt-1`} name="manager_id" maxLength={32} placeholder="E001" />
                    </label>
                  </div>
                ) : (
                  <label className="block text-xs font-semibold text-slate-700 dark:text-zinc-300">
                    Employee ID (if assigned)
                    <input className={`${input} mt-1`} name="employee_id" maxLength={32} placeholder="e.g. E001" />
                  </label>
                )}

                <button
                  type="submit"
                  className="rounded-xl bg-[#E6BE8A] hover:bg-[#D4A76C] px-4 py-2 text-xs font-bold text-[#302925] shadow-xs transition"
                >
                  Create account
                </button>
              </form>
            </section>
          </div>
        </div>
      )}

      {/* SECTION 2: FRAMEWORK MAPPING & GOVERNANCE REVIEWS */}
      <section className="space-y-6 rounded-2xl border border-slate-200/80 bg-white p-6 shadow-sm dark:border-zinc-800 dark:bg-zinc-900">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b border-slate-100 pb-4 dark:border-zinc-800">
          <div>
            <div className="flex items-center gap-2">
              <span className="rounded-full bg-indigo-50 px-2.5 py-0.5 text-xs font-bold text-indigo-700 dark:bg-indigo-950 dark:text-indigo-400">
                Governance &amp; Approvals
              </span>
              <h2 className="text-lg font-bold text-slate-900 dark:text-white">Role-Skill Framework Proposals &amp; Lifecycle</h2>
            </div>
            <p className="mt-1 text-xs text-slate-500">
              Published requirements stay in effect until an authorised reviewer approves. Propose scope changes or manage drafts below.
            </p>
          </div>
          <Link
            href="/approvals"
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 px-3.5 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-zinc-700 dark:text-zinc-200 dark:hover:bg-zinc-800 transition"
          >
            <span>Platform Approvals Inbox</span>
            <ExternalLink className="h-3.5 w-3.5" />
          </Link>
        </div>

        {canPropose && (
          <div className="rounded-xl border border-slate-100 bg-slate-50/50 p-4 dark:border-zinc-800 dark:bg-zinc-800/40 space-y-3">
            <h3 className="text-sm font-bold text-slate-900 dark:text-white">Propose mapping change</h3>
            <p className="text-xs text-slate-500">
              Published requirements stay in effect until an authorised reviewer approves. Managers can propose changes for assigned team roles.
            </p>
            <form
              className="grid gap-3 sm:grid-cols-2"
              onSubmit={(e) =>
                submit(e, `/mappings/${encodeURIComponent(pixel)}/proposals`, (f) => ({
                  required_level: Number(f.get("required_level")),
                  requirement_type: f.get("requirement_type"),
                  importance: f.get("importance"),
                  reason: f.get("reason"),
                }))
              }
            >
              <label className="text-xs font-medium text-slate-700 dark:text-zinc-300">
                Mapping Pixel ID
                <input
                  required
                  className={`${input} mt-1`}
                  value={pixel}
                  onChange={(e) => setPixel(e.target.value)}
                  placeholder="PX-R001-S002"
                />
              </label>
              <label className="text-xs font-medium text-slate-700 dark:text-zinc-300">
                Required proficiency
                <select className={`${input} mt-1`} name="required_level">
                  {[1, 2, 3, 4, 5].map((l) => (
                    <option value={l} key={l}>
                      L{l}
                    </option>
                  ))}
                </select>
              </label>
              <label className="text-xs font-medium text-slate-700 dark:text-zinc-300">
                Requirement type
                <select className={`${input} mt-1`} name="requirement_type">
                  {["Mandatory", "Preferred", "Optional", "Developmental"].map((t) => (
                    <option key={t}>{t}</option>
                  ))}
                </select>
              </label>
              <label className="text-xs font-medium text-slate-700 dark:text-zinc-300">
                Importance
                <select className={`${input} mt-1`} name="importance">
                  {["Critical", "High", "Medium", "Low"].map((t) => (
                    <option key={t}>{t}</option>
                  ))}
                </select>
              </label>
              <label className="sm:col-span-2 text-xs font-medium text-slate-700 dark:text-zinc-300">
                Reason
                <textarea required minLength={3} className={`${input} mt-1`} name="reason" rows={2} />
              </label>
              <div>
                <button
                  type="submit"
                  className="rounded-xl bg-indigo-600 px-4 py-2 text-xs font-semibold text-white shadow-xs hover:bg-indigo-700 transition"
                >
                  Submit for review
                </button>
              </div>
            </form>
          </div>
        )}

        {canPropose && (
          <section className="space-y-3 rounded-xl border border-slate-100 bg-slate-50/50 p-4 dark:border-zinc-800 dark:bg-zinc-800/40" aria-labelledby="mapping-drafts-heading">
            <h2 id="mapping-drafts-heading" className="text-sm font-bold text-slate-900 dark:text-white">
              Mapping drafts
            </h2>
            <p className="text-xs text-slate-500">Drafts stay out of the published framework. Withdraw a draft to close it and retain its history.</p>
            <form
              className="grid gap-3 sm:grid-cols-2"
              onSubmit={(event) =>
                submit(event, "/mapping-drafts", (fields) => ({
                  ...Object.fromEntries(fields),
                  role_id: String(fields.get("role_id")).trim(),
                  skill_id: String(fields.get("skill_id")).trim(),
                  required_level: Number(fields.get("required_level")),
                }))
              }
            >
              <label className="text-xs font-medium text-slate-700 dark:text-zinc-300">
                Draft role ID
                <input className={`${input} mt-1`} name="role_id" required maxLength={32} placeholder="R020" />
              </label>
              <label className="text-xs font-medium text-slate-700 dark:text-zinc-300">
                Draft skill ID
                <input className={`${input} mt-1`} name="skill_id" required maxLength={32} placeholder="S001" />
              </label>
              <label className="text-xs font-medium text-slate-700 dark:text-zinc-300">
                Draft proficiency
                <select className={`${input} mt-1`} name="required_level">
                  {[1, 2, 3, 4, 5].map((level) => (
                    <option key={level} value={level}>
                      L{level}
                    </option>
                  ))}
                </select>
              </label>
              <label className="text-xs font-medium text-slate-700 dark:text-zinc-300">
                Draft requirement type
                <select className={`${input} mt-1`} name="requirement_type">
                  {["Mandatory", "Preferred", "Optional", "Developmental"].map((type) => (
                    <option key={type}>{type}</option>
                  ))}
                </select>
              </label>
              <label className="text-xs font-medium text-slate-700 dark:text-zinc-300">
                Draft importance
                <select className={`${input} mt-1`} name="importance">
                  {["Critical", "High", "Medium", "Low"].map((importance) => (
                    <option key={importance}>{importance}</option>
                  ))}
                </select>
              </label>
              <label className="sm:col-span-2 text-xs font-medium text-slate-700 dark:text-zinc-300">
                Draft reason
                <input className={`${input} mt-1`} name="reason" required minLength={3} maxLength={2000} />
              </label>
              <div>
                <button
                  type="submit"
                  className="rounded-xl bg-slate-900 px-4 py-2 text-xs font-bold text-white shadow-xs hover:bg-slate-800 dark:bg-white dark:text-slate-900 transition"
                >
                  Save mapping draft
                </button>
              </div>
            </form>
            {drafts.isPending && <p role="status" className="text-xs text-slate-400">Loading mapping drafts…</p>}
            {drafts.isError && <p role="alert" className="text-xs text-rose-500">Unable to load mapping drafts.</p>}
            {drafts.data?.length === 0 && <p className="text-xs text-slate-400">No mapping drafts yet.</p>}
            {drafts.data?.map((draft) => (
              <article className="space-y-2 rounded-xl border border-slate-200 bg-white p-3 dark:border-zinc-700 dark:bg-zinc-800" key={draft.id}>
                <h3 className="font-semibold text-xs text-slate-900 dark:text-white">
                  {draft.pixel_id} · {draft.status}
                </h3>
                <p className="text-xs text-slate-600 dark:text-zinc-300">
                  L{draft.required_level} · {draft.reason}
                </p>
                {draft.status === "Draft" && (user?.role !== "manager" || draft.authored_by === user.id) && (
                  <form onSubmit={(event) => submit(event, `/mapping-drafts/${draft.id}/withdraw`)}>
                    <button className="rounded-lg border border-slate-200 px-3 py-1 text-xs font-medium hover:bg-slate-50 dark:border-zinc-700">
                      Withdraw draft
                    </button>
                  </form>
                )}
              </article>
            ))}
          </section>
        )}

        {hasPermission("archive:write") && (
          <section className="space-y-3 rounded-xl border border-slate-100 bg-slate-50/50 p-4 dark:border-zinc-800 dark:bg-zinc-800/40">
            <h2 className="text-sm font-bold text-slate-900 dark:text-white">Mapping lifecycle</h2>
            <form
              className="mt-3 grid gap-3 sm:grid-cols-2"
              onSubmit={(e) => {
                const f = new FormData(e.currentTarget);
                const action = String(f.get("action"));
                return submit(
                  e,
                  `/role-skill-mappings/${encodeURIComponent(String(f.get("pixel_id")))}/${action}`,
                  (fd) => ({
                    reason: fd.get("reason"),
                    ...(action === "archive"
                      ? {
                          reason_category: fd.get("reason_category"),
                          confirm_last_active: fd.get("confirm_last_active") === "on",
                        }
                      : {}),
                  })
                );
              }}
            >
              <label className="text-xs font-medium text-slate-700 dark:text-zinc-300">
                Lifecycle Pixel ID
                <input required className={`${input} mt-1`} name="pixel_id" defaultValue={pixel} />
              </label>
              <label className="text-xs font-medium text-slate-700 dark:text-zinc-300">
                Lifecycle action
                <select name="action" className={`${input} mt-1`}>
                  <option value="archive">Archive</option>
                  <option value="restore">Restore</option>
                </select>
              </label>
              <label className="text-xs font-medium text-slate-700 dark:text-zinc-300">
                Archive reason category
                <select className={`${input} mt-1`} name="reason_category">
                  {["End of life", "Replaced by successor", "Regulation change", "No demand"].map((r) => (
                    <option key={r}>{r}</option>
                  ))}
                </select>
              </label>
              <label className="text-xs font-medium text-slate-700 dark:text-zinc-300">
                Lifecycle reason
                <input name="reason" required minLength={3} className={`${input} mt-1`} />
              </label>
              <label className="flex items-center gap-2 sm:col-span-2 text-xs text-slate-700 dark:text-zinc-300 cursor-pointer">
                <input name="confirm_last_active" type="checkbox" className="rounded text-indigo-600" />
                <span>Confirm removal of the role’s last active mapping</span>
              </label>
              <div>
                <button
                  type="submit"
                  className="rounded-xl bg-slate-900 px-4 py-2 text-xs font-bold text-white shadow-xs hover:bg-slate-800 dark:bg-white dark:text-slate-900 transition"
                >
                  Apply lifecycle change
                </button>
              </div>
            </form>
          </section>
        )}

        <section id="mapping-review" className="scroll-mt-24 space-y-4 rounded-xl border border-slate-100 bg-slate-50/50 p-4 dark:border-zinc-800 dark:bg-zinc-800/40">
          <h2 className="text-sm font-bold text-slate-900 dark:text-white">Mapping review queue</h2>
          {importBatch && (
            <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-slate-500">
              <p>Import {importBatch} · <button type="button" className="underline" onClick={() => setImportBatch("")}>Show all proposals</button></p>
              {isPlatformAdmin && (
                <Link className="font-semibold underline" href={`/framework-management?company_id=${encodeURIComponent(effectiveCompanyId)}`}>Back to import history</Link>
              )}
            </div>
          )}
          {proposals.data?.length === 0 && <p className="text-xs text-slate-400">No mapping proposals.</p>}
          {proposals.data?.map((p) => (
            <article className="rounded-xl border border-slate-200 bg-white p-3 dark:border-zinc-700 dark:bg-zinc-800 space-y-2" key={p.id}>
              <h3 className="font-semibold text-xs text-slate-900 dark:text-white">
                {p.batch_uid ? `Company framework ${p.batch_uid}` : p.pixel_id} · {p.status}
              </h3>
              <p className="text-xs text-slate-600 dark:text-zinc-300">
                {p.batch_uid
                  ? `${p.proposed.rows} requirement rows · ${p.proposed.new_roles} new roles · ${p.proposed.new_skills} new skills`
                  : `${p.before.required_level ? `L${p.before.required_level} → ` : "New mapping · "}L${p.proposed.required_level} · ${p.proposed.requirement_type} · ${p.proposed.importance}`}
              </p>
              <p className="text-xs text-slate-500 italic">{p.reason}</p>
              {p.review_reason && <p className="text-xs text-slate-600 dark:text-zinc-300">Review note · {p.review_reason}</p>}
              {p.batch_uid && hasPermission("mapping:approve") && (
                <button type="button" className="text-xs font-semibold text-indigo-600 underline dark:text-indigo-300" onClick={async () => {
                  try {
                    await rsfApi.dataManagement.downloadFile(`/api/v1/org/mapping-proposals/${p.id}/import.csv`, `${p.batch_uid}_review.csv`);
                  } catch (cause) {
                    setError(cause instanceof Error ? cause.message : "Could not download the review details.");
                  }
                }}>Download review details</button>
              )}
              {hasPermission("mapping:approve") && p.status === "In Review" &&
                (!p.batch_uid || (hasPermission("org:manage") && hasPermission("data_mgmt:write"))) && (
                <form
                  className="mt-3 flex flex-wrap gap-3 items-end"
                  onSubmit={(e) =>
                    submit(e, `/mapping-proposals/${p.id}/review`, (f) => ({
                      approve: f.get("decision") === "approve",
                      reason: f.get("reason"),
                    }))
                  }
                >
                  <label className="text-xs font-medium text-slate-700 dark:text-zinc-300">
                    Review reason
                    <input className={`${input} mt-1`} name="reason" required minLength={3} />
                  </label>
                  <label className="text-xs font-medium text-slate-700 dark:text-zinc-300">
                    Decision
                    <select className={`${input} mt-1`} name="decision">
                      <option value="approve">Approve and publish</option>
                      <option value="reject">Request changes</option>
                    </select>
                  </label>
                  <button
                    type="submit"
                    disabled={reviewing}
                    className="rounded-xl bg-emerald-600 hover:bg-emerald-700 px-4 py-2 text-xs font-bold text-white shadow-xs transition disabled:opacity-60"
                  >
                    {reviewing ? "Recording decision…" : "Record decision"}
                  </button>
                </form>
              )}
            </article>
          ))}
        </section>
      </section>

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
                createCompanyMutation.mutate({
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
                  className={input}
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
                    className={input}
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
                    className={input}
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
                      className={input}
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
                      className={input}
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
                      className={input}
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
                  disabled={createCompanyMutation.isPending}
                  className="rounded-xl bg-[#E6BE8A] hover:bg-[#D4A76C] px-4 py-2 text-xs font-bold text-[#302925] shadow-sm disabled:opacity-50"
                >
                  {createCompanyMutation.isPending ? "Creating Organisation…" : "Create Organisation"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
