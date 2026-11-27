"use client";
import { useEffect, useRef, useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useAuth } from "@/lib/auth-context";
import { getAuthToken } from "@/lib/api";
import {
  BookOpen, Download, Upload, Plus, Search, Filter, Layers,
  ShieldCheck, CheckCircle2, Tag, X, ExternalLink, Edit3,
  Archive, RefreshCw, Building2, Sparkles, AlertCircle
} from "lucide-react";
type Skill = {
    id: string;
    name: string;
    definition: string;
    category: string;
    skill_type: string;
    status: string;
    library_archived: boolean;
    match_type?: "canonical" | "alias" | "possible";
    company_id?: string | null;
    roles_mapped: number;
    archived_mappings: number;
    aliases: string[];
    version: number;
    scope: string;
    editable: boolean;
    related_skills?: string[];
    parent_skill_id?: string;
    assessment_criteria?: string;
    proficiency_definitions?: string;
    source?: string;
    source_type?: string;
    source_reference?: string;
    source_evidence?: string;
    review_date?: string;
    proficiency_levels?: Record<string, string>;
    assessment_evidence?: string[];
    assessment_methods?: string[];
    assessment_outcomes?: string[];
    distinct_reason_category?: string;
    history?: {
        kind: string;
        date: string;
        pixel_id?: string;
        reason: string;
        definition?: string;
        before?: unknown;
        after?: unknown;
    }[];
    mappings?: {
        pixel_id: string;
        role_id: string;
        status: string;
        reason?: string;
    }[];
};
async function request<T>(path: string, body?: unknown, method = "GET"): Promise<T> {
    const response = await fetch(`/api/v1/skills${path}`, { method, headers: { Authorization: `Bearer ${getAuthToken()}`, "Content-Type": "application/json" }, ...(body ? { body: JSON.stringify(body) } : {}) });
    const data = await response.json();
    if (!response.ok)
        throw new Error(typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail));
    return data;
}
const empty = {
    name: "", definition: "", category: "Technical", skill_type: "Technical", aliases: [] as string[], related_skills: [] as string[], parent_skill_id: "",
    assessment_criteria: "", proficiency_definitions: "", source: "", source_type: "", source_reference: "", source_evidence: "", review_date: "", distinct_reason: "", distinct_reason_category: "",
    proficiency_levels: { L1: "", L2: "", L3: "", L4: "", L5: "" }, assessment_evidence: [] as string[], assessment_methods: [] as string[], assessment_outcomes: [] as string[],
};
type FormOptions = { categories:string[]; skill_types:string[]; source_types:string[]; distinct_reason_options:string[]; assessment_methods:string[]; skills:Pick<Skill,"id"|"name"|"scope"|"status"|"company_id"|"roles_mapped"|"archived_mappings">[] };
export default function SkillsPage() {
    const { user, isLoading, hasPermission } = useAuth();
    const client = useQueryClient();
    const [scope, setScope] = useState("master");
    const [notice, setNotice] = useState("");
    const [importPreview, setImportPreview] = useState<{batch_uid:string; total_rows:number; valid_rows:number; duplicate_rows:number; error_rows:number; duplicates:{row_number:number;name:string;canonical_skill_id:string|null;status:string}[]; errors:{row_number:number;error:string}[]; preview_rows:{name:string;category:string}[]}|null>(null);
    const [confirmedImport, setConfirmedImport] = useState<string|null>(null);
    const [q, setQ] = useState("");
    const [archived, setArchived] = useState(false);
    const [category, setCategory] = useState("");
    const [type, setType] = useState("");
    const [selected, setSelected] = useState<string | null>(null);
    const [editing, setEditing] = useState<string | null>(null);
    const [form, setForm] = useState(empty);
    const [originalName, setOriginalName] = useState("");
    const [companyCreation, setCompanyCreation] = useState(false);
    const [targetCompany, setTargetCompany] = useState("");
    const [relatedCandidate, setRelatedCandidate] = useState("");
    const [relationshipSearch, setRelationshipSearch] = useState("");
    const [aliasCandidate, setAliasCandidate] = useState("");
    const [aliasProposal, setAliasProposal] = useState<{ id: string; name: string } | null>(null);
    const [evidenceCandidate, setEvidenceCandidate] = useState("");
    const [outcomeCandidate, setOutcomeCandidate] = useState("");
    const [formOptions, setFormOptions] = useState<{ data: FormOptions | null; isPending: boolean; error: Error | null }>({ data: null, isPending: false, error: null });
    const [checkingIdentity, setCheckingIdentity] = useState(false);
    const [identityError, setIdentityError] = useState("");
    const aliasQuery = form.aliases.join(",");
    useEffect(() => {
        if (!editing || !form.name.trim()) { setMatches([]); setCheckingIdentity(false); return; }
        let active = true;
        const controller = new AbortController();
        setCheckingIdentity(true); setIdentityError(""); setMatches([]);
        const timer = setTimeout(async () => {
            try {
                const response = await fetch("/api/v1/skills/validate-duplicate", {method:"POST", signal:controller.signal,
                    headers:{Authorization:`Bearer ${getAuthToken()}`,"Content-Type":"application/json"},
                    body:JSON.stringify({name:form.name,aliases:aliasQuery.split(",").filter(Boolean),company_id:targetCompany || undefined})});
                const data = await response.json();
                if (!response.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Skill identity search failed");
                if (active) setMatches(data.matches.filter((match:Skill) => match.id !== editing));
            } catch (error) { if (active) setIdentityError((error as Error).message); }
            finally { if (active) setCheckingIdentity(false); }
        }, 300);
        return () => { active=false; clearTimeout(timer); controller.abort(); };
    }, [editing, form.name, aliasQuery, targetCompany]);

    const platform = user?.role === "platform_admin" || user?.role === "super_admin";
    const companies = useQuery({
        queryKey: ["skill-library-companies", user?.id],
        enabled: platform && companyCreation && editing === "new",
        queryFn: async () => {
            const response = await fetch("/api/v1/org/companies", {
                headers: { Authorization: `Bearer ${getAuthToken()}` },
            });
            if (!response.ok) throw new Error("Could not load companies.");
            return response.json() as Promise<{ id: string; name: string }[]>;
        },
    });
    const [error, setError] = useState("");
    const [saving, setSaving] = useState(false);
    const [matches, setMatches] = useState<Skill[]>([]);
    const canWrite = hasPermission("data_mgmt:write");
    const allowed = hasPermission("data_mgmt:read");
    const params = new URLSearchParams({ scope, q, include_archived: String(archived), category, skill_type: type }).toString();
    const list = useQuery({ queryKey: ["skill-library", user?.id, params], queryFn: () => request<{
            items: Skill[];
            total: number;
            active_count: number;
            categories: string[];
            types: string[];
        }>(`?${params}`), enabled: allowed });
    useEffect(() => {
        if (!allowed || !editing) {
            setFormOptions({ data: null, isPending: false, error: null });
            return;
        }
        const controller = new AbortController();
        setFormOptions(current => ({ data: current.data, isPending: true, error: null }));
        fetch("/api/v1/skills/form-options?include_archived=true", {
            headers: { Authorization: `Bearer ${getAuthToken()}` }, signal: controller.signal,
        }).then(async response => {
            const data = await response.json() as FormOptions | { detail?: string };
            if (!response.ok) throw new Error("detail" in data ? data.detail || "Could not load approved form options." : "Could not load approved form options.");
            if (!controller.signal.aborted) setFormOptions({ data: data as FormOptions, isPending: false, error: null });
        }).catch(error => {
            if (!controller.signal.aborted) setFormOptions({ data: null, isPending: false, error: error as Error });
        });
        return () => controller.abort();
    }, [allowed, editing, user?.id]);
    const relationshipTerm = relationshipSearch.trim();
    const relationshipResults = useQuery({
        queryKey: ["skill-relationship-options", user?.id, relationshipTerm],
        queryFn: () => request<FormOptions>(`/form-options?${new URLSearchParams({ include_archived: "true", q: relationshipTerm })}`),
        enabled: allowed && Boolean(editing && relationshipTerm),
    });
    const detail = useQuery({ queryKey: ["skill-detail", user?.id, selected, scope], queryFn: () => request<Skill>(`/${selected}?scope=${scope}`), enabled: allowed && !!selected });
    const editorRef = useRef<HTMLElement>(null);
    const detailRef = useRef<HTMLElement>(null);
    useEffect(() => {
        if (editing) editorRef.current?.scrollIntoView({ block: "start" });
        else if (selected) detailRef.current?.scrollIntoView({ block: "start" });
    }, [editing, selected]);
    async function download(format: string) { try {
        const r = await fetch(`/api/v1/skills/export?${params}&format=${format}`, { headers: { Authorization: `Bearer ${getAuthToken()}` } });
        if (!r.ok)
            throw new Error("Export failed");
        const url = URL.createObjectURL(await r.blob());
        const a = document.createElement("a");
        a.href = url;
        a.download = `skills.${format}`;
        a.click();
        URL.revokeObjectURL(url);
    }
    catch (e) {
        setError((e as Error).message);
    } }
    function edit(skill?: Skill, company = true) {
        setCompanyCreation(company); setOriginalName(skill?.editable ? skill.name : ""); setTargetCompany(skill?.editable ? skill.company_id ?? "" : ""); setEditing(skill?.editable ? skill.id : "new");
        setForm({ ...empty, ...skill, name: skill && !skill.editable ? `${skill.name} (company)` : skill?.name || "", aliases: skill?.aliases || [], related_skills: skill?.related_skills || [], parent_skill_id: skill?.parent_skill_id || "", review_date: skill?.review_date || "", distinct_reason: "", proficiency_levels: { ...empty.proficiency_levels, ...skill?.proficiency_levels }, assessment_evidence: skill?.assessment_evidence || [], assessment_methods: skill?.assessment_methods || [], assessment_outcomes: skill?.assessment_outcomes || [] });
        setError(""); setMatches([]); setRelatedCandidate(""); setRelationshipSearch(""); setAliasCandidate(""); setEvidenceCandidate(""); setOutcomeCandidate("");
    }
    function openMatchingSkill(skill: Skill, proposeAlias = false) {
        setAliasProposal(proposeAlias ? { id: skill.id, name: form.name.trim() } : null);
        setSelected(skill.id);
        setEditing(null);
    }

    async function confirmAlias(skill: Skill, name: string) {
        setSaving(true);
        setError("");
        try {
            if (skill.editable) {
                await request(`/${skill.id}`, { ...skill, aliases: [...skill.aliases, name] }, "PUT");
                setNotice("Alias added to the existing skill.");
                await client.invalidateQueries({ queryKey: ["skill-library"] });
                await client.invalidateQueries({ queryKey: ["skill-detail"] });
            } else {
                await request(`/${skill.id}/update-request`, {
                    reason: `Request to add "${name}" as an alias for ${skill.name}.`,
                }, "POST");
                setNotice("Alias request saved for library review.");
            }
            setAliasProposal(null);
        } catch (error) {
            setError((error as Error).message);
        } finally {
            setSaving(false);
        }
    }

    async function save() { setSaving(true); setError(""); try {
        const candidates = form.name.trim() !== originalName
            ? (await request<{ matches: Skill[] }>("/validate-duplicate", { name: form.name, aliases:form.aliases, company_id: targetCompany || undefined }, "POST")).matches
            : [];
        const others = candidates.filter(s => s.id !== editing);
        setMatches(others);
        if (others.length)
            throw new Error("Possible duplicate: Use Existing Skill for confirmed duplicates, or Request Distinct Skill for review.");
        const s = await request<Skill>(editing === "new" ? (targetCompany ? `?company_id=${encodeURIComponent(targetCompany)}` : "") : `/${editing}`, { ...form, parent_skill_id: form.parent_skill_id || null, review_date: form.review_date || null }, editing === "new" ? "POST" : "PUT");
        if (editing === "new") {
            setArchived(true);
            setQ(s.name);
            setCategory("");
            setType("");
        }
        setNotice(editing === "new" ? "Skill created." : "Skill updated.");
        setEditing(null);
        setSelected(s.id);
        await client.invalidateQueries({ queryKey: ["skill-library"] });
        await client.invalidateQueries({ queryKey: ["skill-detail"] });
    }
    catch (e) {
        setError((e as Error).message);
    }
    finally {
        setSaving(false);
    } }
    async function requestDistinct() {
        if (!form.distinct_reason.trim()) { setError("Justification is required for a distinct skill request."); return; }
        setSaving(true); setError("");
        try {
            const result = await request<{request_id:string}>("/distinct-requests", {...form,company_id:targetCompany || undefined,parent_skill_id:form.parent_skill_id || null,review_date:form.review_date || null}, "POST");
            setNotice(`Distinct skill request ${result.request_id} pending platform review. No Skill ID has been created.`);
            setEditing(null);
        } catch (error) { setError((error as Error).message); }
        finally { setSaving(false); }
    }
    async function changeArchive(skill: Skill) {
        const archive = !skill.library_archived;
        if (archive && !window.confirm(`Archive "${skill.name}" from the Skill Library?`))
            return;
        setSaving(true);
        setNotice("");
        setError("");
        try {
            await request(`/${skill.id}/archive`, { archived: archive }, "PATCH");
            setNotice(archive ? "Skill archived." : "Skill restored.");
            await Promise.all([
                client.invalidateQueries({ queryKey: ["skill-library"] }),
                client.invalidateQueries({ queryKey: ["skill-detail"] }),
            ]);
        } catch (err) {
            setError((err as Error).message);
        } finally {
            setSaving(false);
        }
    }
    if (isLoading)
        return <p>Loading…</p>;
    if (!allowed)
        return <p role="alert">Sign in with an authorised HR or Admin account to view the Skill Library.</p>;
    const inputClass = "rounded-xl border border-slate-200 bg-slate-50/70 px-3 py-2 text-xs font-medium text-slate-800 outline-none focus:border-indigo-500 focus:bg-white dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 dark:focus:bg-zinc-900 transition-all";
    const s = detail.data;
    const relationshipOptions = (relationshipTerm ? relationshipResults.data : formOptions.data)?.skills
        .filter(skill => skill.id !== editing) ?? [];
    return <div className="space-y-6">
      {/* Header Section */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between border-b border-slate-200 pb-6 dark:border-zinc-800">
        <div>
          <div className="flex items-center gap-2.5 mb-1">
            <div className="p-2.5 bg-indigo-50 text-indigo-600 rounded-xl border border-indigo-200 dark:bg-indigo-950/50 dark:border-indigo-800/60 dark:text-indigo-400">
              <BookOpen className="w-6 h-6" />
            </div>
            <h1 aria-label="Skill Library" className="text-2xl md:text-3xl font-extrabold tracking-tight text-slate-900 dark:text-zinc-100">
              Skill Library &amp; Taxonomy
            </h1>
            <span className="rounded-full bg-indigo-100 px-2.5 py-0.5 text-xs font-bold text-indigo-700 dark:bg-indigo-900/60 dark:text-indigo-300">
              Master Governance
            </span>
          </div>
          <p className="text-xs text-slate-600 dark:text-zinc-400 max-w-2xl">
            Centralized repository of master skill definitions, approved aliases, multi-level proficiencies, and active role mapping lineage.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => download("csv")}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-700 shadow-2xs hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 cursor-pointer"
          >
            <Download className="h-3.5 w-3.5 text-slate-500" />
            Export CSV
          </button>
          <button
            type="button"
            onClick={() => download("xlsx")}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-700 shadow-2xs hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 cursor-pointer"
          >
            <Download className="h-3.5 w-3.5 text-slate-500" />
            Export Excel
          </button>
          {hasPermission("data_mgmt:write") && (
            <label className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-700 shadow-2xs hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 cursor-pointer">
              <Upload className="h-3.5 w-3.5 text-slate-500" />
              <span>Import File</span>
              <input
                className="hidden"
                aria-label="Import skills"
                type="file"
                accept=".csv,.xlsx"
                onChange={async (e) => {
                  const file = e.target.files?.[0];
                  if (!file) return;
                  setError("");
                  try {
                    const body = new FormData();
                    body.append("file", file);
                    const r = await fetch("/api/v1/skills/import", {
                      method: "POST",
                      headers: { Authorization: `Bearer ${getAuthToken()}` },
                      body,
                    });
                    const data = await r.json();
                    if (!r.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Import failed");
                    setImportPreview(data);
                    setNotice("Import preview ready. No skills have been saved.");
                    await client.invalidateQueries({ queryKey: ["skill-library"] });
                  } catch (err) {
                    setError((err as Error).message);
                  }
                  e.target.value = "";
                }}
              />
            </label>
          )}
          {canWrite && (
            <>
              <button
                type="button"
                aria-label="Create company skill"
                className="inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-3.5 py-2 text-xs font-semibold text-white shadow-xs hover:bg-indigo-500 cursor-pointer"
                onClick={() => edit()}
              >
                <Plus className="h-3.5 w-3.5" />
                Create Company Skill
              </button>
              {platform && (
                <button
                  type="button"
                  className="inline-flex items-center gap-1.5 rounded-xl border border-indigo-200 bg-indigo-50 px-3.5 py-2 text-xs font-semibold text-indigo-700 hover:bg-indigo-100 dark:border-indigo-800 dark:bg-indigo-950/60 dark:text-indigo-300 cursor-pointer"
                  onClick={() => edit(undefined, false)}
                >
                  <Plus className="h-3.5 w-3.5" />
                  Create Master Skill
                </button>
              )}
            </>
          )}
        </div>
      </div>

      {/* 4 Quick Stat Cards */}
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-2xs dark:border-zinc-800 dark:bg-zinc-900">
          <div className="flex items-center justify-between text-slate-500 dark:text-zinc-400">
            <span className="text-xs font-semibold uppercase tracking-wider">Active Mapped Skills</span>
            <ShieldCheck className="h-4 w-4 text-emerald-600 dark:text-emerald-400" />
          </div>
          <div className="mt-2 text-xl sm:text-2xl font-black text-slate-900 dark:text-zinc-100" data-testid="active-skill-count">
            {list.data?.active_count ?? "…"} active skills
          </div>
          <p className="mt-0.5 text-[11px] text-slate-500 dark:text-zinc-400">Linked to active roles</p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-2xs dark:border-zinc-800 dark:bg-zinc-900">
          <div className="flex items-center justify-between text-slate-500 dark:text-zinc-400">
            <span className="text-xs font-semibold uppercase tracking-wider">Total in View</span>
            <BookOpen className="h-4 w-4 text-indigo-600 dark:text-indigo-400" />
          </div>
          <div className="mt-2 text-xl sm:text-2xl font-black text-indigo-600 dark:text-indigo-400">
            {list.data?.total ?? 0}
          </div>
          <p className="mt-0.5 text-[11px] text-slate-500 dark:text-zinc-400">Filtered definitions</p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-2xs dark:border-zinc-800 dark:bg-zinc-900">
          <div className="flex items-center justify-between text-slate-500 dark:text-zinc-400">
            <span className="text-xs font-semibold uppercase tracking-wider">Library Scope</span>
            <Building2 className="h-4 w-4 text-blue-600 dark:text-blue-400" />
          </div>
          <div className="mt-2 text-base font-bold text-slate-900 dark:text-zinc-100 capitalize">
            {scope === "master" ? "Master Library" : "My Organisation"}
          </div>
          <p className="mt-0.5 text-[11px] text-slate-500 dark:text-zinc-400">
            {scope === "master" ? "All companies catalog" : "Tenant-scoped skills"}
          </p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-2xs dark:border-zinc-800 dark:bg-zinc-900">
          <div className="flex items-center justify-between text-slate-500 dark:text-zinc-400">
            <span className="text-xs font-semibold uppercase tracking-wider">Categories</span>
            <Layers className="h-4 w-4 text-purple-600 dark:text-purple-400" />
          </div>
          <div className="mt-2 text-xl sm:text-2xl font-black text-purple-600 dark:text-purple-400">
            {list.data?.categories?.length ?? 0}
          </div>
          <p className="mt-0.5 text-[11px] text-slate-500 dark:text-zinc-400">Distinct skill clusters</p>
        </div>
      </div>

      {/* Search & Filter Console Card */}
      <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm dark:border-zinc-800 dark:bg-zinc-900 flex flex-wrap items-center gap-4 text-xs">
        <label className="flex flex-col gap-1">
          <span className="font-semibold text-slate-600 dark:text-zinc-400">Library View</span>
          <select
            className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-1.5 font-medium text-slate-800 outline-none focus:border-indigo-500 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200"
            value={scope}
            onChange={(e) => setScope(e.target.value)}
          >
            <option value="master">Master library (all companies)</option>
            <option value="organisation">My organisation</option>
          </select>
        </label>

        <label className="flex flex-col gap-1 min-w-[200px] flex-1">
          <span className="font-semibold text-slate-600 dark:text-zinc-400">Search Skills</span>
          <div className="relative">
            <Search className="absolute left-2.5 top-2 h-3.5 w-3.5 text-slate-400" />
            <input
              className="w-full rounded-xl border border-slate-200 bg-slate-50 py-1.5 pl-8 pr-3 font-medium text-slate-800 outline-none focus:border-indigo-500 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200"
              value={q}
              onChange={(e) => setQ(e.target.value)}
              placeholder="Name, acronym, or synonym…"
            />
          </div>
        </label>

        <label className="flex flex-col gap-1">
          <span className="font-semibold text-slate-600 dark:text-zinc-400">Category</span>
          <select
            aria-label="Category"
            className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-1.5 font-medium text-slate-800 outline-none focus:border-indigo-500 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200"
            value={category}
            onChange={(e) => setCategory(e.target.value)}
          >
            <option value="">All categories</option>
            {list.data?.categories.map((c) => (
              <option key={c}>{c}</option>
            ))}
          </select>
        </label>

        <label className="flex flex-col gap-1">
          <span className="font-semibold text-slate-600 dark:text-zinc-400">Type</span>
          <select
            aria-label="Type"
            className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-1.5 font-medium text-slate-800 outline-none focus:border-indigo-500 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200"
            value={type}
            onChange={(e) => setType(e.target.value)}
          >
            <option value="">All types</option>
            {list.data?.types.map((t) => (
              <option key={t}>{t}</option>
            ))}
          </select>
        </label>

        <label className="flex items-center gap-2 pt-4 cursor-pointer font-medium text-slate-700 dark:text-zinc-300">
          <input
            type="checkbox"
            className="rounded text-indigo-600"
            checked={archived}
            onChange={(e) => setArchived(e.target.checked)}
          />
          Include Archived
        </label>
      </div>
    {notice && (
      <div role="status" className="flex items-center gap-2 rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-2.5 text-xs font-semibold text-emerald-800 dark:border-emerald-900/50 dark:bg-emerald-950/40 dark:text-emerald-300">
        <CheckCircle2 className="h-4 w-4 shrink-0 text-emerald-600 dark:text-emerald-400" />
        <span>{notice}</span>
      </div>
    )}

    {importPreview && (
      <section aria-label="Skill import preview" className="space-y-4 rounded-2xl border border-indigo-200 bg-indigo-50/40 p-5 dark:border-indigo-900/60 dark:bg-indigo-950/20">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-bold text-slate-900 dark:text-zinc-100 flex items-center gap-2">
            <Upload className="h-5 w-5 text-indigo-600" />
            Review Skill Import
          </h2>
          <span className="rounded-full bg-indigo-100 px-3 py-1 text-xs font-bold text-indigo-700 dark:bg-indigo-900 dark:text-indigo-300">
            Preview Mode
          </span>
        </div>
        <p className="text-xs text-slate-600 dark:text-zinc-400">
          {importPreview.total_rows} rows · {importPreview.valid_rows} new skills · {importPreview.duplicate_rows} duplicates · {importPreview.error_rows} conflicts / errors. Existing canonical skills are reused; their definitions and IDs are preserved.
        </p>
        <div className="space-y-2 max-h-48 overflow-y-auto text-xs">
          {importPreview.duplicates.map((d, i) => (
            <p key={i} className="text-amber-800 dark:text-amber-300">
              Row {d.row_number}: {d.name} — use existing {d.canonical_skill_id || "record in this file"} ({d.status})
            </p>
          ))}
          {importPreview.errors.map((e, i) => (
            <p role="alert" key={i} className="font-semibold text-rose-600 dark:text-rose-400">
              Row {e.row_number}: {e.error}
            </p>
          ))}
          {importPreview.preview_rows.map((r, i) => (
            <p key={i} className="text-slate-600 dark:text-zinc-400">
              Insert: <strong>{r.name}</strong> · {r.category} · ID generated on confirmation
            </p>
          ))}
        </div>
        <div className="flex items-center gap-3 pt-2">
          <button
            className="inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-4 py-2 text-xs font-semibold text-white shadow-xs hover:bg-indigo-500 disabled:opacity-50 cursor-pointer"
            disabled={saving || importPreview.error_rows > 0}
            onClick={async () => {
              setSaving(true);
              setError("");
              try {
                const uid = importPreview.batch_uid;
                const result = await request<{ imported: number }>(`/import/${uid}/confirm`, {}, "POST");
                setConfirmedImport(uid);
                setImportPreview(null);
                setNotice(`${result.imported} skills imported. Enable Include Archived to see unmapped skills.`);
                await client.invalidateQueries({ queryKey: ["skill-library"] });
              } catch (e) {
                setError((e as Error).message);
              } finally {
                setSaving(false);
              }
            }}
          >
            Confirm Import
          </button>
          <button
            className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-300 cursor-pointer"
            onClick={() => setImportPreview(null)}
          >
            Cancel Import
          </button>
        </div>
      </section>
    )}

    {confirmedImport && (
      <div className="flex items-center justify-between rounded-xl border border-amber-200 bg-amber-50 p-4 text-xs font-medium text-amber-900 dark:border-amber-900/60 dark:bg-amber-950/40 dark:text-amber-300">
        <span>A recent skill batch import was committed.</span>
        <button
          className="rounded-lg bg-amber-600 px-3 py-1.5 font-bold text-white hover:bg-amber-500 cursor-pointer"
          onClick={async () => {
            try {
              await request(`/import/${confirmedImport}/rollback`, {}, "POST");
              setConfirmedImport(null);
              setNotice("Import rolled back. Audit history retained.");
              await client.invalidateQueries({ queryKey: ["skill-library"] });
            } catch (e) {
              setError((e as Error).message);
            }
          }}
        >
          Roll back last import
        </button>
      </div>
    )}

    {(list.error || detail.error || error) && (
      <div role="alert" className="flex items-center gap-2 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-xs font-semibold text-rose-800 dark:border-rose-900/50 dark:bg-rose-950/40 dark:text-rose-300">
        <AlertCircle className="h-4 w-4 shrink-0 text-rose-600 dark:text-rose-400" />
        <span>{error || list.error?.message || detail.error?.message}</span>
      </div>
    )}

    {editing && (
      <section ref={editorRef} aria-label="Skill editor" className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-zinc-800 dark:bg-zinc-900 space-y-6">
        <div className="border-b border-slate-100 pb-4 dark:border-zinc-800 flex items-center justify-between">
          <div>
            <h2 className="text-xl font-bold text-slate-900 dark:text-zinc-100 flex items-center gap-2">
              <Edit3 className="h-5 w-5 text-indigo-600" />
              {editing === "new" ? (companyCreation ? "Create Company Skill" : "Create Master Skill") : "Edit Skill Definition"}
            </h2>
            <p className="mt-1 text-xs text-slate-500 dark:text-zinc-400">
              Fields use the authorised Skill Library taxonomy. IDs are assigned only after server-side identity checks pass.
            </p>
          </div>
          <button
            type="button"
            onClick={() => setEditing(null)}
            className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-100 hover:text-slate-600 dark:hover:bg-zinc-800 dark:hover:text-zinc-200 cursor-pointer"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <form className="space-y-6" onSubmit={e => { e.preventDefault(); if (!saving) void save(); }}>
          {(formOptions.isPending || (platform && companyCreation && editing === "new" && companies.isPending)) && (
            <p role="status" className="text-xs text-slate-500 animate-pulse">Loading approved form options…</p>
          )}
          {formOptions.error && (
            <p role="alert" className="text-xs font-semibold text-rose-600">Could not load approved form options: {formOptions.error.message}</p>
          )}
          {platform && editing === "new" && companyCreation && (
            <label className="flex flex-col gap-1.5 text-xs font-semibold text-slate-700 dark:text-zinc-300">
              Company
              <select aria-label="Company" className={inputClass} required value={targetCompany} onChange={e => setTargetCompany(e.target.value)}>
                <option value="">Select a company</option>
                {companies.data?.map(company => (
                  <option key={company.id} value={company.id}>{company.name}</option>
                ))}
              </select>
              {companies.error && <span role="alert" className="text-xs text-rose-600">{companies.error.message}</span>}
            </label>
          )}

          <div className="grid gap-4 sm:grid-cols-2">
            <label className="flex flex-col gap-1.5 text-xs font-semibold text-slate-700 dark:text-zinc-300">
              Skill Name
              <input aria-label="name" name="name" className={inputClass} required value={form.name} onChange={e => setForm({...form, name: e.target.value})} />
              <span className="text-[11px] font-normal text-slate-500 dark:text-zinc-400">Searches canonical names, aliases, archives and permitted scopes after you pause typing.</span>
            </label>
            <label className="flex flex-col gap-1.5 text-xs font-semibold text-slate-700 dark:text-zinc-300">
              Category
              <select aria-label="Category" className={inputClass} required value={form.category} onChange={e => setForm({...form, category: e.target.value})}>
                {formOptions.data?.categories.map(option => (
                  <option key={option} value={option}>{option}</option>
                ))}
              </select>
            </label>
            <label className="flex flex-col gap-1.5 text-xs font-semibold text-slate-700 dark:text-zinc-300">
              Skill Type
              <select aria-label="Skill Type" className={inputClass} required value={form.skill_type} onChange={e => setForm({...form, skill_type: e.target.value})}>
                {formOptions.data?.skill_types.map(option => (
                  <option key={option} value={option}>{option}</option>
                ))}
              </select>
            </label>
            <label className="flex flex-col gap-1.5 text-xs font-semibold text-slate-700 dark:text-zinc-300 sm:col-span-2">
              Definition
              <textarea aria-label="definition" name="definition" rows={3} className={inputClass} required value={form.definition} onChange={e => setForm({...form, definition: e.target.value})} />
            </label>
          </div>

          <section className="space-y-4 rounded-xl border border-slate-200 bg-slate-50/50 p-4 dark:border-zinc-800 dark:bg-zinc-800/40" aria-label="Relationships">
            <div>
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-zinc-300">Relationships & Hierarchy</h3>
              <p className="text-[11px] text-slate-500 dark:text-zinc-400">Select existing Skill IDs; parent and related skills are validated against your authorised tenant scope.</p>
            </div>
            <label className="flex flex-col gap-1 text-xs font-semibold text-slate-700 dark:text-zinc-300">
              Search existing skills
              <input aria-label="Search existing skills" className={inputClass} value={relationshipSearch} onChange={e => setRelationshipSearch(e.target.value)} placeholder="Skill ID or name" />
            </label>
            {relationshipTerm && relationshipResults.isFetching && <p role="status" className="text-xs text-slate-500">Searching existing skills…</p>}
            {relationshipResults.isError && <p role="alert" className="text-xs text-rose-600">Unable to search existing skills.</p>}
            <label className="flex flex-col gap-1 text-xs font-semibold text-slate-700 dark:text-zinc-300">
              Parent Skill
              <select aria-label="Parent Skill" className={inputClass} value={form.parent_skill_id} onChange={e => setForm({...form, parent_skill_id: e.target.value})}>
                <option value="">No parent skill</option>
                {form.parent_skill_id && !relationshipOptions.some(skill => skill.id === form.parent_skill_id) && (
                  <option value={form.parent_skill_id}>{form.parent_skill_id}</option>
                )}
                {relationshipOptions.map(skill => (
                  <option key={skill.id} value={skill.id}>{skill.id} · {skill.name} · {skill.status}</option>
                ))}
              </select>
            </label>
            <div className="flex flex-wrap gap-2">
              {form.related_skills.map(id => (
                <span className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-50 px-2.5 py-1 text-xs font-medium text-indigo-700 dark:bg-indigo-950 dark:text-indigo-300" key={id}>
                  {id}
                  <button type="button" aria-label={`Remove related ${id}`} className="hover:text-rose-600 cursor-pointer" onClick={() => setForm({...form, related_skills: form.related_skills.filter(value => value !== id)})}>×</button>
                </span>
              ))}
            </div>
            <div className="flex gap-2">
              <select aria-label="Add Related Skill" className={`${inputClass} flex-1`} value={relatedCandidate} onChange={e => setRelatedCandidate(e.target.value)}>
                <option value="">Select related skill</option>
                {relationshipOptions.filter(skill => skill.id !== form.parent_skill_id && !form.related_skills.includes(skill.id)).map(skill => (
                  <option key={skill.id} value={skill.id}>{skill.id} · {skill.name} · {skill.status}</option>
                ))}
              </select>
              <button
                type="button"
                disabled={!relatedCandidate}
                className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 cursor-pointer"
                onClick={() => {
                  setForm({...form, related_skills: [...form.related_skills, relatedCandidate]});
                  setRelatedCandidate("");
                }}
              >
                Add related skill
              </button>
            </div>
          </section>

          <section className="space-y-4 rounded-xl border border-slate-200 bg-slate-50/50 p-4 dark:border-zinc-800 dark:bg-zinc-800/40" aria-label="Aliases">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-zinc-300">Approved Aliases</h3>
            <div className="flex flex-wrap gap-2">
              {form.aliases.map(alias => (
                <span className="inline-flex items-center gap-1.5 rounded-lg bg-slate-200/80 px-2.5 py-1 text-xs font-medium text-slate-800 dark:bg-zinc-700 dark:text-zinc-200" key={alias}>
                  {alias}
                  <button type="button" aria-label={`Remove alias ${alias}`} className="hover:text-rose-600 cursor-pointer" onClick={() => setForm({...form, aliases: form.aliases.filter(value => value !== alias)})}>×</button>
                </span>
              ))}
            </div>
            <div className="flex gap-2">
              <input aria-label="Add Alias" placeholder="e.g. JS, ES6..." className={`${inputClass} flex-1`} value={aliasCandidate} onChange={e => setAliasCandidate(e.target.value)} />
              <button
                type="button"
                disabled={!aliasCandidate.trim() || form.aliases.includes(aliasCandidate.trim())}
                className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 cursor-pointer"
                onClick={() => {
                  setForm({...form, aliases: [...form.aliases, aliasCandidate.trim()]});
                  setAliasCandidate("");
                }}
              >
                Add alias
              </button>
            </div>
          </section>

          <section className="space-y-4 rounded-xl border border-slate-200 bg-slate-50/50 p-4 dark:border-zinc-800 dark:bg-zinc-800/40" aria-label="Proficiency definitions">
            <div>
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-zinc-300">Proficiency Definitions (Approved L1–L5 Scale)</h3>
              <p className="text-[11px] text-slate-500 dark:text-zinc-400">Describe observable performance for each level. If you define one level, define all five.</p>
            </div>
            <div className="grid gap-3 md:grid-cols-2">
              {(["L1", "L2", "L3", "L4", "L5"] as const).map(level => (
                <label key={level} className="flex flex-col gap-1 text-xs font-semibold text-slate-700 dark:text-zinc-300">
                  <span className="flex items-center gap-1.5">
                    <span className="rounded bg-indigo-100 px-1.5 py-0.5 text-[10px] font-bold text-indigo-700 dark:bg-indigo-950 dark:text-indigo-300">{level}</span>
                    Level {level.slice(1)} Standard
                  </span>
                  <textarea aria-label={`${level} Definition`} rows={2} className={inputClass} value={form.proficiency_levels[level]} onChange={e => setForm({...form, proficiency_levels: {...form.proficiency_levels, [level]: e.target.value}})} />
                </label>
              ))}
            </div>
          </section>

          <section className="space-y-4 rounded-xl border border-slate-200 bg-slate-50/50 p-4 dark:border-zinc-800 dark:bg-zinc-800/40" aria-label="Assessment criteria">
            <div>
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-zinc-300">Assessment Criteria</h3>
              <p className="text-[11px] text-slate-500 dark:text-zinc-400">Capture evidence, approved methods and measurable outcomes.</p>
            </div>
            <fieldset>
              <legend className="text-xs font-semibold text-slate-600 dark:text-zinc-400 mb-2">Approved Assessment Methods</legend>
              <div className="flex flex-wrap gap-3">
                {formOptions.data?.assessment_methods.map(method => (
                  <label key={method} className="flex items-center gap-1.5 text-xs text-slate-700 dark:text-zinc-300 cursor-pointer">
                    <input type="checkbox" className="rounded text-indigo-600" checked={form.assessment_methods.includes(method)} onChange={e => setForm({...form, assessment_methods: e.target.checked ? [...form.assessment_methods, method] : form.assessment_methods.filter(value => value !== method)})} />
                    {method}
                  </label>
                ))}
              </div>
            </fieldset>

            <div className="space-y-2">
              <span className="text-xs font-semibold text-slate-600 dark:text-zinc-400">Assessment Evidence Artifacts</span>
              <div className="flex flex-wrap gap-2">
                {form.assessment_evidence.map(value => (
                  <span className="inline-flex items-center gap-1 rounded bg-slate-200/80 px-2.5 py-1 text-xs text-slate-800 dark:bg-zinc-700 dark:text-zinc-200" key={value}>
                    {value}
                    <button type="button" aria-label={`Remove evidence ${value}`} className="ml-1 text-slate-500 hover:text-rose-600 cursor-pointer" onClick={() => setForm({...form, assessment_evidence: form.assessment_evidence.filter(item => item !== value)})}>×</button>
                  </span>
                ))}
              </div>
              <div className="flex gap-2">
                <input aria-label="Add Evidence" placeholder="e.g. Code Review, Project Portfolio" className={`${inputClass} flex-1`} value={evidenceCandidate} onChange={e => setEvidenceCandidate(e.target.value)} />
                <button type="button" disabled={!evidenceCandidate.trim()} className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 cursor-pointer" onClick={() => { setForm({...form, assessment_evidence: [...form.assessment_evidence, evidenceCandidate.trim()]}); setEvidenceCandidate(""); }}>Add evidence</button>
              </div>
            </div>

            <div className="space-y-2">
              <span className="text-xs font-semibold text-slate-600 dark:text-zinc-400">Measurable Outcomes</span>
              <div className="flex flex-wrap gap-2">
                {form.assessment_outcomes.map(value => (
                  <span className="inline-flex items-center gap-1 rounded bg-slate-200/80 px-2.5 py-1 text-xs text-slate-800 dark:bg-zinc-700 dark:text-zinc-200" key={value}>
                    {value}
                    <button type="button" aria-label={`Remove outcome ${value}`} className="ml-1 text-slate-500 hover:text-rose-600 cursor-pointer" onClick={() => setForm({...form, assessment_outcomes: form.assessment_outcomes.filter(item => item !== value)})}>×</button>
                  </span>
                ))}
              </div>
              <div className="flex gap-2">
                <input aria-label="Add Measurable Outcome" placeholder="e.g. Produces scalable API endpoints" className={`${inputClass} flex-1`} value={outcomeCandidate} onChange={e => setOutcomeCandidate(e.target.value)} />
                <button type="button" disabled={!outcomeCandidate.trim()} className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 cursor-pointer" onClick={() => { setForm({...form, assessment_outcomes: [...form.assessment_outcomes, outcomeCandidate.trim()]}); setOutcomeCandidate(""); }}>Add outcome</button>
              </div>
            </div>
          </section>

          <section className="grid gap-3 rounded-xl border border-slate-200 bg-slate-50/50 p-4 dark:border-zinc-800 dark:bg-zinc-800/40 sm:grid-cols-2" aria-label="Source evidence">
            <h3 className="col-span-full text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-zinc-300">Source Evidence</h3>
            <label className="flex flex-col gap-1 text-xs font-semibold text-slate-700 dark:text-zinc-300">
              Source Type
              <select aria-label="Source Type" className={inputClass} value={form.source_type} onChange={e => setForm({...form, source_type: e.target.value})}>
                <option value="">Not recorded</option>
                {formOptions.data?.source_types.map(option => (
                  <option key={option} value={option}>{option}</option>
                ))}
              </select>
            </label>
            <label className="flex flex-col gap-1 text-xs font-semibold text-slate-700 dark:text-zinc-300">
              Reference URL or document
              <input aria-label="Source Reference" className={inputClass} placeholder="https://… or document:…" value={form.source_reference} onChange={e => setForm({...form, source_reference: e.target.value})} />
            </label>
            <label className="flex flex-col gap-1 text-xs font-semibold text-slate-700 dark:text-zinc-300 sm:col-span-2">
              Evidence
              <textarea aria-label="Source Evidence" rows={2} className={inputClass} value={form.source_evidence} onChange={e => setForm({...form, source_evidence: e.target.value})} />
            </label>
            <label className="flex flex-col gap-1 text-xs font-semibold text-slate-700 dark:text-zinc-300">
              Review Date
              <input aria-label="Review Date" className={inputClass} type="date" value={form.review_date} onChange={e => setForm({...form, review_date: e.target.value})} />
            </label>
          </section>

          <section aria-label="Skill identity matches" aria-live="polite" className="space-y-3">
            {checkingIdentity && <p className="text-xs text-slate-500 animate-pulse">Checking existing skill identities…</p>}
            {identityError && <p role="alert" className="text-xs font-semibold text-rose-600">{identityError}</p>}
            {!checkingIdentity && form.name.trim() && !identityError && matches.length === 0 && (
              <p className="text-xs text-emerald-600 dark:text-emerald-400 flex items-center gap-1.5">
                <CheckCircle2 className="h-3.5 w-3.5" />
                No existing equivalent found. The backend checks again before assigning an ID.
              </p>
            )}
            {matches.map(m => (
              <div key={m.id} className="rounded-xl border border-amber-200 bg-amber-50/50 p-4 space-y-2 dark:border-amber-900/60 dark:bg-amber-950/20 text-xs">
                <p className="font-bold text-amber-900 dark:text-amber-200">
                  {m.name} · {m.id} · {m.scope} · {m.status}
                </p>
                <p className="text-slate-600 dark:text-zinc-400">
                  {m.match_type === "possible" ? "Similar skill — review required" : "Confirmed existing skill"} · {m.roles_mapped} active mappings · {m.archived_mappings} archived mappings
                </p>
                {m.mappings?.map(mapping => (
                  <p key={mapping.pixel_id} className="text-slate-500 dark:text-zinc-400">
                    {mapping.pixel_id} · {mapping.role_id} · {mapping.status}
                  </p>
                ))}
                <div className="flex flex-wrap gap-2 pt-1">
                  <button type="button" className="rounded-lg bg-amber-600 px-3 py-1.5 font-bold text-white hover:bg-amber-500 cursor-pointer" onClick={() => openMatchingSkill(m)}>
                    Use Existing Skill
                  </button>
                  {m.match_type !== "possible" && editing === "new" && (
                    <>
                      <button type="button" className="rounded-lg border border-amber-300 bg-white px-3 py-1.5 font-semibold text-amber-800 hover:bg-amber-50 dark:border-amber-700 dark:bg-zinc-800 dark:text-amber-200 cursor-pointer" onClick={() => openMatchingSkill(m, true)}>
                        Add as alias
                      </button>
                      <button type="button" className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 font-semibold text-slate-700 hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 cursor-pointer" onClick={() => {
                        setForm({ ...form, name: "" });
                        editorRef.current?.querySelector<HTMLInputElement>('input[name="name"]')?.focus();
                      }}>
                        Create a genuinely different skill
                      </button>
                      <button type="button" className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 font-semibold text-slate-700 hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 cursor-pointer" onClick={() => openMatchingSkill(m)}>
                        Request library update
                      </button>
                    </>
                  )}
                </div>
              </div>
            ))}

            {matches.length > 0 && matches.every(m => m.match_type === "possible") && (
              <section className="space-y-3 rounded-xl border border-slate-200 bg-slate-50/70 p-4 dark:border-zinc-800 dark:bg-zinc-800/40">
                <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-zinc-300">Request Distinct Skill</h3>
                <label className="flex flex-col gap-1 text-xs font-semibold text-slate-700 dark:text-zinc-300">
                  Reason category
                  <select aria-label="Distinct Reason Category" className={inputClass} value={form.distinct_reason_category} onChange={e => setForm({...form, distinct_reason_category: e.target.value})}>
                    <option value="">Select an approved reason</option>
                    {formOptions.data?.distinct_reason_options.map(option => (
                      <option key={option} value={option}>{option}</option>
                    ))}
                  </select>
                </label>
                <label className="flex flex-col gap-1 text-xs font-semibold text-slate-700 dark:text-zinc-300">
                  Justification
                  <textarea aria-label="Distinct Reason" rows={2} className={inputClass} required value={form.distinct_reason} onChange={e => setForm({...form, distinct_reason: e.target.value})} />
                </label>
                <button
                  type="button"
                  disabled={saving || checkingIdentity || !form.distinct_reason.trim() || !form.distinct_reason_category}
                  className="rounded-xl bg-indigo-600 px-4 py-2 text-xs font-bold text-white shadow-xs hover:bg-indigo-500 disabled:opacity-50 cursor-pointer"
                  onClick={() => void requestDistinct()}
                >
                  Request Distinct Skill
                </button>
              </section>
            )}
          </section>

          <div className="flex items-center gap-3 border-t border-slate-100 pt-4 dark:border-zinc-800">
            <button
              aria-label="Save skill"
              className="inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-5 py-2.5 text-xs font-bold text-white shadow-xs hover:bg-indigo-500 disabled:opacity-50 cursor-pointer"
              disabled={saving || checkingIdentity || !!identityError || formOptions.isPending || matches.length > 0}
              type="submit"
            >
              {saving ? "Saving…" : "Save Skill"}
            </button>
            <button
              type="button"
              disabled={saving}
              onClick={() => setEditing(null)}
              className="rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 cursor-pointer"
            >
              Cancel
            </button>
          </div>
        </form>
      </section>
    )}

    {selected && (
      <section ref={detailRef} aria-label="Skill details" className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-zinc-800 dark:bg-zinc-900 space-y-5">
        <div className="flex items-start justify-between border-b border-slate-100 pb-4 dark:border-zinc-800">
          <div>
            <div className="flex items-center gap-2 mb-1">
              <span className="rounded-md bg-indigo-50 px-2 py-0.5 text-xs font-bold text-indigo-700 dark:bg-indigo-950 dark:text-indigo-300">
                {s?.id}
              </span>
              <span className="rounded-md bg-slate-100 px-2 py-0.5 text-xs font-semibold text-slate-600 dark:bg-zinc-800 dark:text-zinc-400">
                v{s?.version}
              </span>
              <span className="rounded-md bg-emerald-50 px-2 py-0.5 text-xs font-semibold text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300">
                {s?.status}
              </span>
            </div>
            <h2 className="text-2xl font-black text-slate-900 dark:text-zinc-100">{s?.name}</h2>
            <p className="text-xs text-slate-500 dark:text-zinc-400 capitalize">Scope: {s?.scope}</p>
          </div>
          <button
            onClick={() => setSelected(null)}
            className="rounded-xl border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 cursor-pointer"
          >
            Close Details
          </button>
        </div>

        {detail.isPending ? (
          <p className="text-xs text-slate-500 animate-pulse">Loading definition and history…</p>
        ) : s && (
          <>
            <div className="rounded-xl bg-slate-50/75 p-4 dark:bg-zinc-800/40 space-y-1">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500 dark:text-zinc-400">Definition</h3>
              <p data-testid="skill-definition" className="text-sm font-medium text-slate-800 dark:text-zinc-200 leading-relaxed">
                {s.definition}
              </p>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 text-xs">
              <div className="rounded-xl border border-slate-100 bg-slate-50/50 p-3 dark:border-zinc-800 dark:bg-zinc-800/30">
                <span className="text-[10px] font-bold uppercase text-slate-400 block mb-0.5">Category &amp; Type</span>
                <span className="font-semibold text-slate-800 dark:text-zinc-200">{s.category} ({s.skill_type})</span>
              </div>
              <div className="rounded-xl border border-slate-100 bg-slate-50/50 p-3 dark:border-zinc-800 dark:bg-zinc-800/30">
                <span className="text-[10px] font-bold uppercase text-slate-400 block mb-0.5">Approved Aliases</span>
                <span className="font-semibold text-slate-800 dark:text-zinc-200">{s.aliases.join(", ") || "None recorded"}</span>
              </div>
              <div className="rounded-xl border border-slate-100 bg-slate-50/50 p-3 dark:border-zinc-800 dark:bg-zinc-800/30">
                <span className="text-[10px] font-bold uppercase text-slate-400 block mb-0.5">Roles Mapped</span>
                <span className="font-semibold text-slate-800 dark:text-zinc-200">{s.roles_mapped} active · {s.archived_mappings} archived</span>
              </div>
              <div className="rounded-xl border border-slate-100 bg-slate-50/50 p-3 dark:border-zinc-800 dark:bg-zinc-800/30">
                <span className="text-[10px] font-bold uppercase text-slate-400 block mb-0.5">Parent Skill</span>
                <span className="font-semibold text-slate-800 dark:text-zinc-200">{s.parent_skill_id || "None"}</span>
              </div>
              <div className="rounded-xl border border-slate-100 bg-slate-50/50 p-3 dark:border-zinc-800 dark:bg-zinc-800/30 sm:col-span-2">
                <span className="text-[10px] font-bold uppercase text-slate-400 block mb-0.5">Related Skills</span>
                <span className="font-semibold text-slate-800 dark:text-zinc-200">{s.related_skills?.join(", ") || "None recorded"}</span>
              </div>
            </div>

            {aliasProposal?.id === s.id && (
              <section aria-label="Alias confirmation" className="space-y-3 rounded-xl border border-amber-200 bg-amber-50/60 p-4 dark:border-amber-900/60 dark:bg-amber-950/30">
                <h3 className="text-xs font-bold uppercase tracking-wider text-amber-900 dark:text-amber-200">Add {aliasProposal.name} as an alias</h3>
                {[s.name, ...s.aliases].some(value => value.toLowerCase() === aliasProposal.name.toLowerCase()) ? (
                  <p className="text-xs text-amber-800 dark:text-amber-300">This name already identifies {s.name}.</p>
                ) : (
                  <button
                    type="button"
                    disabled={saving}
                    className="rounded-xl bg-amber-600 px-4 py-2 text-xs font-bold text-white hover:bg-amber-500 cursor-pointer"
                    onClick={() => void confirmAlias(s, aliasProposal.name)}
                  >
                    {s.editable ? "Confirm Alias" : "Submit Alias Request"}
                  </button>
                )}
                <button
                  type="button"
                  onClick={() => setAliasProposal(null)}
                  className="ml-3 text-xs font-semibold text-slate-600 hover:text-slate-900 dark:text-zinc-400 dark:hover:text-zinc-200"
                >
                  Cancel alias
                </button>
              </section>
            )}

            <div className="flex flex-wrap items-center gap-3 pt-2">
              {hasPermission("data_mgmt:write") && (
                <button
                  className="rounded-xl bg-indigo-600 px-4 py-2 text-xs font-semibold text-white shadow-xs hover:bg-indigo-500 cursor-pointer"
                  onClick={() => edit(s)}
                >
                  {s.editable ? "Edit Skill" : "Request Company-Specific Skill"}
                </button>
              )}
              {hasPermission("data_mgmt:write") && (
                <form
                  className="flex flex-wrap items-center gap-2"
                  onSubmit={async (e) => {
                    e.preventDefault();
                    const data = new FormData(e.currentTarget);
                    try {
                      await request(`/${s.id}/update-request`, { reason: data.get("reason") }, "POST");
                      setNotice("Library update request saved for review.");
                    } catch (err) {
                      setError((err as Error).message);
                    }
                  }}
                >
                  <label className="flex items-center gap-2 text-xs text-slate-600 dark:text-zinc-400">
                    Propose Update:
                    <input name="reason" placeholder="Reason for library update…" required className={inputClass} />
                  </label>
                  <button className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 cursor-pointer">
                    Request Update
                  </button>
                </form>
              )}
            </div>

            <div className="space-y-3 pt-4 border-t border-slate-100 dark:border-zinc-800">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500 dark:text-zinc-400">Version History</h3>
              <ol data-testid="skill-history" className="space-y-3">
                {s.history?.map((h, i) => (
                  <li key={i} className="rounded-xl border border-slate-100 bg-slate-50/50 p-3.5 text-xs dark:border-zinc-800 dark:bg-zinc-800/30">
                    <div className="flex items-center justify-between mb-1">
                      <span className="font-bold text-slate-900 dark:text-zinc-100">{h.kind}</span>
                      <span className="text-slate-400 text-[11px]">{h.date} {h.pixel_id && <code>{h.pixel_id}</code>}</span>
                    </div>
                    <p className="text-slate-600 dark:text-zinc-400">{h.reason}</p>
                    {h.definition && <p className="mt-1 text-slate-500 dark:text-zinc-400 italic">{h.definition}</p>}
                    {Boolean(h.before || h.after) && (
                      <details className="mt-2 text-slate-500">
                        <summary className="cursor-pointer font-semibold hover:text-indigo-600">Version diff details</summary>
                        <pre className="mt-1 overflow-auto rounded-lg bg-slate-100 p-2 text-[10px] dark:bg-zinc-900">
                          {JSON.stringify({ before: h.before, after: h.after }, null, 2)}
                        </pre>
                      </details>
                    )}
                  </li>
                ))}
              </ol>
            </div>
          </>
        )}
      </section>
    )}

    {list.isPending ? (
      <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center text-xs text-slate-500 shadow-2xs dark:border-zinc-800 dark:bg-zinc-900">
        <RefreshCw className="mx-auto mb-2 h-6 w-6 animate-spin text-indigo-600" />
        Loading skills…
      </div>
    ) : (
      <div className="space-y-3">
        <div className="flex items-center justify-between text-xs text-slate-500 dark:text-zinc-400 px-1">
          <span className="font-semibold">{list.data?.total ?? 0} skills found</span>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white shadow-2xs dark:border-zinc-800 dark:bg-zinc-900 overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="bg-slate-50/75 dark:bg-zinc-800/50 text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-zinc-400 border-b border-slate-200 dark:border-zinc-800">
                  {["Skill", "Category / Type", "Status", "Roles Mapped", "Archived Mappings", ...(canWrite ? ["Actions"] : [])].map(x => (
                    <th className="p-3.5" key={x}>{x}</th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-zinc-800/60 text-xs">
                {list.data?.items.map(skill => (
                  <tr key={skill.id} className="hover:bg-indigo-50/20 dark:hover:bg-indigo-950/20 transition-colors">
                    <td className="p-3.5">
                      <button className="text-left font-bold text-indigo-600 hover:text-indigo-500 dark:text-indigo-400 cursor-pointer" onClick={() => setSelected(skill.id)}>
                        {skill.name}
                      </button>
                      <div className="mt-0.5 text-[11px] text-slate-400">
                        {skill.id} · <span className="capitalize">{skill.scope}</span> · v{skill.version}
                      </div>
                    </td>
                    <td className="p-3.5">
                      <span className="font-semibold text-slate-800 dark:text-zinc-200">{skill.category}</span>
                      <div className="text-[11px] text-slate-400">{skill.skill_type}</div>
                    </td>
                    <td className="p-3.5">
                      <span className={`inline-flex items-center rounded-full px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider ${
                        skill.status.toLowerCase() === "active"
                          ? "bg-emerald-50 text-emerald-700 dark:bg-emerald-950/60 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800/60"
                          : "bg-slate-100 text-slate-600 dark:bg-zinc-800 dark:text-zinc-400 border border-slate-200 dark:border-zinc-700"
                      }`}>
                        {skill.status}
                      </span>
                    </td>
                    <td className="p-3.5 font-semibold text-slate-700 dark:text-zinc-300">
                      {skill.roles_mapped}
                    </td>
                    <td className="p-3.5 text-slate-500 dark:text-zinc-400">
                      {skill.archived_mappings}
                    </td>
                    {canWrite && (
                      <td className="p-3.5">
                        {skill.editable && (
                          <div className="flex flex-wrap items-center gap-1.5">
                            <button
                              className="rounded-lg border border-slate-200 bg-white px-2.5 py-1 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 cursor-pointer"
                              disabled={saving}
                              onClick={() => edit(skill)}
                            >
                              Edit
                            </button>
                            <button
                              className="rounded-lg border border-slate-200 bg-white px-2.5 py-1 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-800 dark:text-zinc-200 cursor-pointer disabled:opacity-50"
                              disabled={saving || (!skill.library_archived && skill.roles_mapped > 0)}
                              title={!skill.library_archived && skill.roles_mapped > 0 ? "Archive the active role mappings first" : undefined}
                              onClick={() => changeArchive(skill)}
                            >
                              {skill.library_archived ? "Restore" : "Archive"}
                            </button>
                          </div>
                        )}
                      </td>
                    )}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {list.data?.items.length === 0 && (
            <div className="p-8 text-center text-xs text-slate-500">
              <p>No skills found.</p>
              <p className="mt-1 text-[11px] text-slate-400">No skills match the current search and filters.</p>
            </div>
          )}
        </div>
      </div>
    )}
  </div>;
}
