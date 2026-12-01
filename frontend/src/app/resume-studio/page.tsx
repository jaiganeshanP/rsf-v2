"use client";

import React, { Suspense, useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import {
  ArrowDown,
  ArrowUp,
  Columns2,
  Eye,
  FileText,
  Layers,
  ListOrdered,
  PenLine,
  ScanSearch,
  SlidersHorizontal,
  Sparkles,
  UserCheck,
  X,
} from "lucide-react";
import { getAuthToken } from "@/lib/api";
import { Card, CollapsibleCard, FlexibleCardGrid } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { StatusBadge } from "@/components/ui/StatusBadge";

type Track = "fresher" | "experienced";
type CreationMethod = "cv_upload" | "profile_autofill" | "scratch";

interface EmploymentRecord {
  title: string;
  company: string;
  duration: string;
  responsibilities: string[];
}

interface ResumeContent {
  personal_info: { full_name: string; email: string; phone: string; location: string };
  career_objective: string;
  professional_summary: string;
  education: string[];
  technical_skills: string[];
  employment_history: EmploymentRecord[];
  academic_projects: string[];
  projects: string[];
  internships: string[];
  certifications: string[];
  achievements: string[];
  portfolio_links: string[];
  section_order: string[];
}

interface ResumeListItem {
  id: string;
  title: string;
  track: Track;
  creation_method: CreationMethod;
  target_role_id: string | null;
  target_role_name: string | null;
  version_number: number;
  is_finalized: boolean;
  content_json: ResumeContent;
}

interface CVExtractionSummary {
  id: string;
  filename: string;
  status: string;
}

const EMPTY_CONTENT: ResumeContent = {
  personal_info: { full_name: "", email: "", phone: "", location: "" },
  career_objective: "",
  professional_summary: "",
  education: [],
  technical_skills: [],
  employment_history: [],
  academic_projects: [],
  projects: [],
  internships: [],
  certifications: [],
  achievements: [],
  portfolio_links: [],
  section_order: [
    "personal_info",
    "career_objective",
    "education",
    "technical_skills",
    "academic_projects",
    "internships",
    "certifications",
    "achievements",
    "portfolio_links",
  ],
};

function ResumeStudioContent() {
  const searchParams = useSearchParams();
  const urlRoleId = searchParams.get("roleId");
  const urlRoleName = searchParams.get("roleName");
  const urlExtractionId = searchParams.get("extractionId");
  const refreshFromProfile = searchParams.get("refreshFromProfile") === "1";

  const [track, setTrack] = useState<Track>("fresher");
  const [method, setMethod] = useState<CreationMethod>("scratch");
  const [resumeId, setResumeId] = useState<string | null>(null);
  const [resumes, setResumes] = useState<ResumeListItem[]>([]);
  const [extractions, setExtractions] = useState<CVExtractionSummary[]>([]);
  const [selectedExtractionId, setSelectedExtractionId] = useState<string>(urlExtractionId || "");
  const [title, setTitle] = useState(urlRoleName ? `${urlRoleName} Resume` : "My ATS Resume");
  const [targetRoleId, setTargetRoleId] = useState<string | null>(urlRoleId);
  const [targetRoleName, setTargetRoleName] = useState<string | null>(urlRoleName);
  const [isFinalized, setIsFinalized] = useState(false);
  const [versionNumber, setVersionNumber] = useState(1);
  const [content, setContent] = useState<ResumeContent>(EMPTY_CONTENT);
  const [history, setHistory] = useState<ResumeContent[]>([]);
  const [future, setFuture] = useState<ResumeContent[]>([]);
  const [jobDescription, setJobDescription] = useState("");
  const [atsScore, setAtsScore] = useState<Record<string, unknown> | null>(null);
  const [rewriteMsg, setRewriteMsg] = useState<string>("");
  const [statusMsg, setStatusMsg] = useState<string>("");
  const [profileRefreshBanner, setProfileRefreshBanner] = useState<string[] | null>(null);
  const [viewMode, setViewMode] = useState<"split" | "editor" | "preview">("split");
  const [compactCards, setCompactCards] = useState(false);
  const [expandedCards, setExpandedCards] = useState<Record<string, boolean>>({
    setup: true,
    identity: true,
    summary: true,
    credentials: true,
    order: false,
    ats: true,
  });

  const toggleCard = (key: string, next?: boolean) => {
    setExpandedCards((prev) => ({ ...prev, [key]: next !== undefined ? next : !prev[key] }));
  };

  const setAllEditorCards = (open: boolean) => {
    setExpandedCards((prev) => ({
      ...prev,
      identity: open,
      summary: open,
      credentials: open,
      order: open,
      ats: open,
    }));
  };

  const authHeaders = (json = true): HeadersInit => {
    const token = getAuthToken();
    const h: Record<string, string> = {};
    if (token) h.Authorization = `Bearer ${token}`;
    if (json) h["Content-Type"] = "application/json";
    return h;
  };

  useEffect(() => {
    const loadInitial = async () => {
      try {
        const [resList, extList] = await Promise.all([
          fetch("/api/career-studio/resumes", { headers: authHeaders(false) }),
          fetch("/api/career-studio/cv/extractions", { headers: authHeaders(false) }),
        ]);
        if (resList.ok) {
          const data: ResumeListItem[] = await resList.json();
          setResumes(data);
        }
        if (extList.ok) {
          const exts: CVExtractionSummary[] = await extList.json();
          setExtractions(exts);
          if (!selectedExtractionId && exts.length > 0) {
            setSelectedExtractionId(exts[0].id);
          }
        }
        if (refreshFromProfile) {
          const syncRes = await fetch("/api/career-studio/profile-sync", { headers: authHeaders(false) });
          if (syncRes.ok) {
            const syncData = await syncRes.json();
            const names = (syncData.validated_skills || []).map((s: { name: string }) => s.name);
            if (names.length > 0) setProfileRefreshBanner(names);
          }
        }
      } catch {
        // ignore
      }
    };
    void loadInitial();
  }, [refreshFromProfile, selectedExtractionId]);

  const updateContent = (next: ResumeContent) => {
    setHistory((h) => [...h.slice(-19), content]);
    setFuture([]);
    setContent(next);
  };

  const undo = () => {
    if (!history.length) return;
    const prev = history[history.length - 1];
    setHistory(history.slice(0, -1));
    setFuture([content, ...future]);
    setContent(prev);
  };

  const redo = () => {
    if (!future.length) return;
    const next = future[0];
    setFuture(future.slice(1));
    setHistory([...history, content]);
    setContent(next);
  };

  const createResume = async (chosenMethod: CreationMethod, parentVersionId?: string) => {
    setMethod(chosenMethod);
    setStatusMsg("Creating resume...");
    try {
      const res = await fetch("/api/career-studio/resumes", {
        method: "POST",
        headers: authHeaders(true),
        body: JSON.stringify({
          title,
          track,
          creation_method: chosenMethod,
          extraction_id: chosenMethod === "cv_upload" ? (selectedExtractionId || null) : null,
          target_role_id: targetRoleId,
          target_role_name: targetRoleName,
          parent_version_id: parentVersionId || null,
          content_json: parentVersionId ? content : null,
        }),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: "Failed to create resume" }));
        throw new Error(err.detail || "Failed to create resume");
      }
      const data = await res.json();
      setResumeId(data.id);
      setIsFinalized(Boolean(data.is_finalized));
      setVersionNumber(data.version_number || 1);
      setContent(data.content_json);
      setStatusMsg(`Resume v${data.version_number || 1} created.`);
      const listRes = await fetch("/api/career-studio/resumes", { headers: authHeaders(false) });
      if (listRes.ok) setResumes(await listRes.json());
    } catch (err) {
      setStatusMsg(err instanceof Error ? err.message : "Failed to create resume");
    }
  };

  useEffect(() => {
    if (!resumeId || isFinalized) return;
    const timer = setTimeout(async () => {
      try {
        const res = await fetch(`/api/career-studio/resumes/${resumeId}`, {
          method: "PUT",
          headers: authHeaders(true),
          body: JSON.stringify({
            title,
            target_role_id: targetRoleId,
            target_role_name: targetRoleName,
            content_json: content,
          }),
        });
        if (res.ok) setStatusMsg("Auto-saved");
      } catch {
        // ignore transient network errors
      }
    }, 900);
    return () => clearTimeout(timer);
  }, [content, title, resumeId, isFinalized, targetRoleId, targetRoleName]);

  const toggleFinalize = async () => {
    if (!resumeId) return;
    const res = await fetch(`/api/career-studio/resumes/${resumeId}`, {
      method: "PUT",
      headers: authHeaders(true),
      body: JSON.stringify({
        is_finalized: !isFinalized,
        confirm_finalized_update: true,
      }),
    });
    if (res.ok) {
      const data = await res.json();
      setIsFinalized(Boolean(data.is_finalized));
      setStatusMsg(data.is_finalized ? "Resume finalized & protected from auto-overwrite." : "Resume unlocked for editing.");
    }
  };

  const runAtsScore = async () => {
    if (!resumeId) return;
    const res = await fetch(`/api/career-studio/resumes/${resumeId}/ats-score`, {
      method: "POST",
      headers: authHeaders(true),
      body: JSON.stringify({
        target_role_id: targetRoleId,
        job_description: jobDescription,
      }),
    });
    if (res.ok) {
      setAtsScore(await res.json());
    }
  };

  const runAiRewrite = async () => {
    if (!resumeId) return;
    const field = track === "fresher" ? "career_objective" : "professional_summary";
    const original = track === "fresher" ? content.career_objective : content.professional_summary;
    const res = await fetch(`/api/career-studio/resumes/${resumeId}/rewrite`, {
      method: "POST",
      headers: authHeaders(true),
      body: JSON.stringify({
        section_name: field,
        original_text: original,
        target_role: targetRoleName || "",
      }),
    });
    if (res.ok) {
      const data = await res.json();
      if (data.needs_user_input) {
        setRewriteMsg(data.question);
      } else {
        updateContent({ ...content, [field]: data.rewritten_text });
        setRewriteMsg(`Polished via ${data.provider} (${data.latency_ms} ms).`);
      }
    }
  };

  const downloadExport = async (format: "pdf" | "docx") => {
    if (!resumeId) return;
    const res = await fetch(`/api/career-studio/resumes/${resumeId}/export/${format}`, {
      headers: authHeaders(false),
    });
    if (!res.ok) {
      setStatusMsg(`Export ${format.toUpperCase()} failed`);
      return;
    }
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${title || "resume"}.${format}`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  };

  const mergeValidatedSkills = () => {
    if (!profileRefreshBanner) return;
    if (isFinalized) {
      setStatusMsg("Finalized resumes are protected. Create a new version to apply validated skills.");
      return;
    }
    const merged = Array.from(new Set([...content.technical_skills, ...profileRefreshBanner]));
    updateContent({ ...content, technical_skills: merged });
    setProfileRefreshBanner(null);
    setStatusMsg("Validated RSF skills merged into draft resume.");
  };

  const moveSection = (idx: number, dir: -1 | 1) => {
    const order = [...content.section_order];
    const target = idx + dir;
    if (target < 0 || target >= order.length) return;
    [order[idx], order[target]] = [order[target], order[idx]];
    updateContent({ ...content, section_order: order });
  };

  const cardDensity = compactCards ? "compact" : "comfortable";
  const filledIdentityCount = [
    title.trim(),
    content.personal_info.full_name.trim(),
    content.personal_info.email.trim(),
  ].filter(Boolean).length;

  return (
    <div className="max-w-7xl mx-auto p-4 sm:p-6 space-y-5">
      {/* Sticky-feel Action Header Card */}
      <Card density={cardDensity} className="flex flex-wrap items-center justify-between gap-4">
        <div className="min-w-0 flex-1">
          <div className="flex flex-wrap items-center gap-2">
            <h1 className="text-2xl font-bold tracking-tight text-[var(--rsf-text-primary)]">
              ATS Resume Studio
            </h1>
            <StatusBadge
              status="neutral"
              label={track === "fresher" ? "Fresher Track" : "Experienced Track"}
            />
            {statusMsg && <StatusBadge status="info" label={statusMsg} />}
            {resumeId && (
              <StatusBadge
                status={isFinalized ? "success" : "warning"}
                label={isFinalized ? `v${versionNumber} Finalized` : `v${versionNumber} Draft`}
              />
            )}
          </div>
          <p className="mt-1 text-sm text-[var(--rsf-text-secondary)]">
            {targetRoleName
              ? `Tailoring ATS-friendly resume for ${targetRoleName}`
              : "Build an ATS-friendly, single-column resume for fresher or experienced roles without fabricated claims."}
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <Button variant="outline" size="sm" onClick={undo} disabled={!history.length}>Undo</Button>
          <Button variant="outline" size="sm" onClick={redo} disabled={!future.length}>Redo</Button>
          {resumeId && (
            <>
              <Button variant="outline" size="sm" onClick={toggleFinalize}>{isFinalized ? "Unlock" : "Finalize"}</Button>
              <Button variant="outline" size="sm" onClick={() => createResume(method, resumeId)}>New Version</Button>
              <Button variant="outline" size="sm" onClick={() => downloadExport("pdf")}>Export PDF</Button>
              <Button size="sm" onClick={() => downloadExport("docx")}>Export DOCX</Button>
            </>
          )}
        </div>
      </Card>

      {profileRefreshBanner && (
        <Card interactive density="compact" className="border-emerald-400/80 flex flex-wrap items-center justify-between gap-3">
          <div className="text-sm text-[var(--rsf-text-primary)]">
            <strong>Validated Competencies Available:</strong> {profileRefreshBanner.join(", ")}. Offer to refresh your draft resume (finalized resumes are never modified automatically).
          </div>
          <Button size="sm" onClick={mergeValidatedSkills}>Apply to Draft Resume</Button>
        </Card>
      )}

      {/* Setup & 3 Creation Methods (Collapsible & Flexible) */}
      <CollapsibleCard
        title="Workspace Setup & Versions"
        subtitle="Switch track, bootstrap from CV/RSF profile, or jump between saved resume versions."
        icon={<SlidersHorizontal className="h-4 w-4" />}
        density={cardDensity}
        expanded={expandedCards.setup}
        onExpandedChange={(next) => toggleCard("setup", next)}
        badge={
          resumes.length > 0 ? (
            <span className="rounded-full bg-[var(--rsf-accent-soft)] px-2 py-0.5 text-[11px] font-semibold text-[var(--rsf-accent-text)]">
              {resumes.length} saved
            </span>
          ) : undefined
        }
      >
        <div className="flex flex-wrap items-center gap-4">
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-xs font-semibold uppercase tracking-wider text-[var(--rsf-text-secondary)]">Track:</span>
            <Button size="sm" variant={track === "fresher" ? "primary" : "outline"} onClick={() => setTrack("fresher")}>Fresher</Button>
            <Button size="sm" variant={track === "experienced" ? "primary" : "outline"} onClick={() => setTrack("experienced")}>Experienced</Button>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-xs font-semibold uppercase tracking-wider text-[var(--rsf-text-secondary)]">Create via:</span>
            {extractions.length > 0 && (
              <select
                aria-label="Select uploaded CV extraction"
                value={selectedExtractionId}
                onChange={(e) => setSelectedExtractionId(e.target.value)}
                className="rounded-lg border border-[var(--rsf-border)] px-2.5 py-1.5 text-xs bg-[var(--rsf-card)] text-[var(--rsf-text-primary)]"
              >
                {extractions.map((ex) => (
                  <option key={ex.id} value={ex.id}>{ex.filename} ({ex.status})</option>
                ))}
              </select>
            )}
            <Button size="sm" variant={method === "cv_upload" ? "primary" : "outline"} onClick={() => createResume("cv_upload")}>
              Auto-fill from Existing CV
            </Button>
            <Button size="sm" variant={method === "profile_autofill" ? "primary" : "outline"} onClick={() => createResume("profile_autofill")}>
              Auto-fill from RSF Profile
            </Button>
            <Button size="sm" variant={method === "scratch" ? "primary" : "outline"} onClick={() => createResume("scratch")}>
              Create from Scratch
            </Button>
          </div>
          {resumes.length > 0 && (
            <div className="flex flex-wrap items-center gap-2 ml-auto">
              <span className="text-xs font-semibold text-[var(--rsf-text-secondary)]">Saved Versions:</span>
              <select
                aria-label="Load saved resume version"
                value={resumeId || ""}
                onChange={(e) => {
                  const chosen = resumes.find((r) => r.id === e.target.value);
                  if (chosen) {
                    setResumeId(chosen.id);
                    setTitle(chosen.title);
                    setTrack(chosen.track);
                    setIsFinalized(chosen.is_finalized);
                    setVersionNumber(chosen.version_number);
                    setTargetRoleId(chosen.target_role_id);
                    setTargetRoleName(chosen.target_role_name);
                    setContent(chosen.content_json);
                  }
                }}
                className="rounded-lg border border-[var(--rsf-border)] px-2.5 py-1.5 text-xs bg-[var(--rsf-card)] text-[var(--rsf-text-primary)]"
              >
                <option value="">-- Select Resume --</option>
                {resumes.map((r) => (
                  <option key={r.id} value={r.id}>{r.title} (v{r.version_number}{r.is_finalized ? " Finalized" : ""})</option>
                ))}
              </select>
            </div>
          )}
        </div>
      </CollapsibleCard>

      {/* Flexible Layout & Density Toolbar */}
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-[var(--rsf-border)]/80 bg-[var(--rsf-card)] px-4 py-2.5 shadow-2xs">
        <div className="flex flex-wrap items-center gap-1.5">
          <span className="mr-1 text-xs font-semibold text-[var(--rsf-text-secondary)]">View:</span>
          <button
            type="button"
            onClick={() => setViewMode("split")}
            className={`inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1 text-xs font-semibold transition cursor-pointer ${
              viewMode === "split"
                ? "bg-[var(--rsf-accent)] text-[var(--rsf-accent-fg)] shadow-2xs"
                : "text-[var(--rsf-text-secondary)] hover:bg-[var(--rsf-accent-soft)]"
            }`}
          >
            <Columns2 className="h-3.5 w-3.5" />
            <span>Split View</span>
          </button>
          <button
            type="button"
            onClick={() => setViewMode("editor")}
            className={`inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1 text-xs font-semibold transition cursor-pointer ${
              viewMode === "editor"
                ? "bg-[var(--rsf-accent)] text-[var(--rsf-accent-fg)] shadow-2xs"
                : "text-[var(--rsf-text-secondary)] hover:bg-[var(--rsf-accent-soft)]"
            }`}
          >
            <PenLine className="h-3.5 w-3.5" />
            <span>Editor Focus</span>
          </button>
          <button
            type="button"
            onClick={() => setViewMode("preview")}
            className={`inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1 text-xs font-semibold transition cursor-pointer ${
              viewMode === "preview"
                ? "bg-[var(--rsf-accent)] text-[var(--rsf-accent-fg)] shadow-2xs"
                : "text-[var(--rsf-text-secondary)] hover:bg-[var(--rsf-accent-soft)]"
            }`}
          >
            <Eye className="h-3.5 w-3.5" />
            <span>Preview Focus</span>
          </button>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {viewMode !== "preview" && (
            <>
              <button
                type="button"
                onClick={() => setAllEditorCards(true)}
                className="rounded-lg border border-[var(--rsf-border)] px-2.5 py-1 text-xs font-medium text-[var(--rsf-text-secondary)] hover:border-[var(--rsf-accent-border)] hover:text-[var(--rsf-text-primary)] transition cursor-pointer"
              >
                Expand All
              </button>
              <button
                type="button"
                onClick={() => setAllEditorCards(false)}
                className="rounded-lg border border-[var(--rsf-border)] px-2.5 py-1 text-xs font-medium text-[var(--rsf-text-secondary)] hover:border-[var(--rsf-accent-border)] hover:text-[var(--rsf-text-primary)] transition cursor-pointer"
              >
                Collapse All
              </button>
            </>
          )}
          <button
            type="button"
            onClick={() => setCompactCards((v) => !v)}
            className={`rounded-lg border px-2.5 py-1 text-xs font-semibold transition cursor-pointer ${
              compactCards
                ? "border-[var(--rsf-accent-border)] bg-[var(--rsf-accent-soft)] text-[var(--rsf-accent-text)]"
                : "border-[var(--rsf-border)] text-[var(--rsf-text-secondary)] hover:border-[var(--rsf-accent-border)]"
            }`}
          >
            {compactCards ? "Compact Cards" : "Comfortable Cards"}
          </button>
        </div>
      </div>

      {/* Flexible Editor + Live A4 Preview */}
      <div
        className={
          viewMode === "split"
            ? "grid grid-cols-1 lg:grid-cols-2 gap-6 items-start"
            : "grid grid-cols-1 gap-6 items-start"
        }
      >
        {viewMode !== "preview" && (
          <div className="space-y-4">
            {/* Card 1: Identity & Contact */}
            <CollapsibleCard
              title={`Identity & Contact (${track === "fresher" ? "Fresher" : "Experienced"})`}
              subtitle="Document title and header details shown at the top of your ATS resume."
              icon={<UserCheck className="h-4 w-4" />}
              density={cardDensity}
              expanded={expandedCards.identity}
              onExpandedChange={(next) => toggleCard("identity", next)}
              badge={
                <span className="rounded-full bg-[var(--rsf-muted)] px-2 py-0.5 text-[11px] font-semibold text-[var(--rsf-text-secondary)]">
                  {filledIdentityCount}/3 core
                </span>
              }
            >
              <div className="space-y-3">
                <Input
                  label="Resume Title"
                  value={title}
                  onChange={(e: React.ChangeEvent<HTMLInputElement>) => setTitle(e.target.value)}
                />
                <FlexibleCardGrid minCardWidth="xs">
                  <Input
                    label="Full Name"
                    value={content.personal_info.full_name}
                    onChange={(e: React.ChangeEvent<HTMLInputElement>) =>
                      updateContent({ ...content, personal_info: { ...content.personal_info, full_name: e.target.value } })
                    }
                  />
                  <Input
                    label="Email"
                    value={content.personal_info.email}
                    onChange={(e: React.ChangeEvent<HTMLInputElement>) =>
                      updateContent({ ...content, personal_info: { ...content.personal_info, email: e.target.value } })
                    }
                  />
                  <Input
                    label="Phone"
                    value={content.personal_info.phone}
                    onChange={(e: React.ChangeEvent<HTMLInputElement>) =>
                      updateContent({ ...content, personal_info: { ...content.personal_info, phone: e.target.value } })
                    }
                  />
                  <Input
                    label="Location"
                    value={content.personal_info.location}
                    onChange={(e: React.ChangeEvent<HTMLInputElement>) =>
                      updateContent({ ...content, personal_info: { ...content.personal_info, location: e.target.value } })
                    }
                  />
                </FlexibleCardGrid>
              </div>
            </CollapsibleCard>

            {/* Card 2: Objective / Summary */}
            <CollapsibleCard
              title={track === "fresher" ? "Career Objective" : "Professional Summary"}
              subtitle="Concise positioning statement — use AI Rewrite to polish phrasing without inventing claims."
              icon={<Sparkles className="h-4 w-4" />}
              density={cardDensity}
              expanded={expandedCards.summary}
              onExpandedChange={(next) => toggleCard("summary", next)}
              headerExtra={
                <Button variant="outline" size="sm" onClick={runAiRewrite} disabled={!resumeId}>
                  AI Rewrite
                </Button>
              }
            >
              <div className="space-y-2">
                <label className="sr-only">
                  {track === "fresher" ? "Career Objective" : "Professional Summary"}
                </label>
                <textarea
                  className="w-full rounded-xl border border-[var(--rsf-border)] p-3 text-sm bg-[var(--rsf-card)] text-[var(--rsf-text-primary)] focus:border-[var(--rsf-accent-hover)] focus:outline-none focus:ring-2 focus:ring-[var(--rsf-accent-soft)]"
                  rows={3}
                  value={track === "fresher" ? content.career_objective : content.professional_summary}
                  onChange={(e) =>
                    updateContent(
                      track === "fresher"
                        ? { ...content, career_objective: e.target.value }
                        : { ...content, professional_summary: e.target.value }
                    )
                  }
                />
                {rewriteMsg && <p className="text-xs text-[var(--rsf-text-secondary)]">{rewriteMsg}</p>}
              </div>
            </CollapsibleCard>

            {/* Card 3: Skills, Education & Projects */}
            <CollapsibleCard
              title="Skills, Education & Projects"
              subtitle="Add comma-separated items or click skill chips to quickly refine."
              icon={<Layers className="h-4 w-4" />}
              density={cardDensity}
              expanded={expandedCards.credentials}
              onExpandedChange={(next) => toggleCard("credentials", next)}
              badge={
                <span className="rounded-full bg-[var(--rsf-accent-soft)] px-2 py-0.5 text-[11px] font-semibold text-[var(--rsf-accent-text)]">
                  {content.technical_skills.length} skills
                </span>
              }
            >
              <div className="space-y-4">
                <div className="space-y-2">
                  <Input
                    label="Technical Skills (comma-separated)"
                    value={content.technical_skills.join(", ")}
                    onChange={(e: React.ChangeEvent<HTMLInputElement>) =>
                      updateContent({
                        ...content,
                        technical_skills: e.target.value.split(",").map((s) => s.trim()).filter(Boolean),
                      })
                    }
                  />
                  {content.technical_skills.length > 0 && (
                    <div className="flex flex-wrap gap-1.5">
                      {content.technical_skills.map((skill, idx) => (
                        <span
                          key={`${skill}-${idx}`}
                          className="inline-flex items-center gap-1 rounded-full border border-[var(--rsf-border)] bg-[var(--rsf-surface-elevated)] px-2.5 py-0.5 text-xs font-medium text-[var(--rsf-text-primary)] transition hover:border-[var(--rsf-accent-border)]"
                        >
                          <span>{skill}</span>
                          <button
                            type="button"
                            aria-label={`Remove ${skill}`}
                            onClick={() =>
                              updateContent({
                                ...content,
                                technical_skills: content.technical_skills.filter((_, i) => i !== idx),
                              })
                            }
                            className="rounded-full p-0.5 text-[var(--rsf-text-muted)] hover:text-[var(--rsf-danger-text)] cursor-pointer"
                          >
                            <X className="h-3 w-3" />
                          </button>
                        </span>
                      ))}
                    </div>
                  )}
                </div>

                <Input
                  label="Education (comma-separated)"
                  value={content.education.join(", ")}
                  onChange={(e: React.ChangeEvent<HTMLInputElement>) =>
                    updateContent({
                      ...content,
                      education: e.target.value.split(",").map((s) => s.trim()).filter(Boolean),
                    })
                  }
                />

                <Input
                  label={track === "fresher" ? "Academic Projects (comma-separated)" : "Key Projects (comma-separated)"}
                  value={(track === "fresher" ? content.academic_projects : content.projects).join(", ")}
                  onChange={(e: React.ChangeEvent<HTMLInputElement>) => {
                    const arr = e.target.value.split(",").map((s) => s.trim()).filter(Boolean);
                    updateContent(track === "fresher" ? { ...content, academic_projects: arr } : { ...content, projects: arr });
                  }}
                />
              </div>
            </CollapsibleCard>

            {/* Card 4: Section Order */}
            <CollapsibleCard
              title="Section Order"
              subtitle="Reorder how sections appear in your exported single-column resume."
              icon={<ListOrdered className="h-4 w-4" />}
              density={cardDensity}
              expanded={expandedCards.order}
              onExpandedChange={(next) => toggleCard("order", next)}
              badge={
                <span className="rounded-full bg-[var(--rsf-muted)] px-2 py-0.5 text-[11px] font-semibold text-[var(--rsf-text-secondary)]">
                  {content.section_order.length} blocks
                </span>
              }
            >
              <div className="flex flex-wrap gap-2">
                {content.section_order.map((sec, idx) => (
                  <div
                    key={sec}
                    className="rsf-card-lift flex flex-1 min-w-[200px] items-center justify-between gap-2 rounded-xl border border-[var(--rsf-border)] bg-[var(--rsf-surface-elevated)]/60 px-3 py-2 text-xs"
                  >
                    <span className="font-semibold uppercase tracking-wide text-[var(--rsf-text-primary)]">
                      {idx + 1}. {sec.replace(/_/g, " ")}
                    </span>
                    <div className="flex gap-1">
                      <button
                        type="button"
                        aria-label={`Move ${sec.replace(/_/g, " ")} up`}
                        disabled={idx === 0}
                        onClick={() => moveSection(idx, -1)}
                        className="rounded-md border border-[var(--rsf-border)] bg-[var(--rsf-card)] p-1 text-[var(--rsf-text-secondary)] hover:border-[var(--rsf-accent-border)] hover:text-[var(--rsf-text-primary)] disabled:opacity-40 cursor-pointer"
                      >
                        <ArrowUp className="h-3 w-3" />
                      </button>
                      <button
                        type="button"
                        aria-label={`Move ${sec.replace(/_/g, " ")} down`}
                        disabled={idx === content.section_order.length - 1}
                        onClick={() => moveSection(idx, 1)}
                        className="rounded-md border border-[var(--rsf-border)] bg-[var(--rsf-card)] p-1 text-[var(--rsf-text-secondary)] hover:border-[var(--rsf-accent-border)] hover:text-[var(--rsf-text-primary)] disabled:opacity-40 cursor-pointer"
                      >
                        <ArrowDown className="h-3 w-3" />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </CollapsibleCard>

            {/* Card 5: Target Job Description & Transparent ATS Check */}
            <CollapsibleCard
              title="Target Job Description (for Responsible ATS Check)"
              subtitle="Benchmark keyword alignment transparently — missing skills are never auto-inserted."
              icon={<ScanSearch className="h-4 w-4" />}
              density={cardDensity}
              expanded={expandedCards.ats}
              onExpandedChange={(next) => toggleCard("ats", next)}
              badge={
                atsScore ? (
                  <StatusBadge status="info" label={`${String(atsScore.overall_score)} / 100`} />
                ) : undefined
              }
            >
              <div className="space-y-3">
                <textarea
                  className="w-full rounded-xl border border-[var(--rsf-border)] p-3 text-sm bg-[var(--rsf-card)] text-[var(--rsf-text-primary)] focus:border-[var(--rsf-accent-hover)] focus:outline-none focus:ring-2 focus:ring-[var(--rsf-accent-soft)]"
                  rows={3}
                  placeholder="Paste a job description to compare against..."
                  value={jobDescription}
                  onChange={(e) => setJobDescription(e.target.value)}
                />
                <Button onClick={runAtsScore} disabled={!resumeId}>Run Transparent ATS Check</Button>
                {atsScore && (
                  <div className="rounded-xl border border-[var(--rsf-border)] bg-[var(--rsf-surface-elevated)]/60 p-3.5 text-xs space-y-1.5">
                    <div className="font-bold text-[var(--rsf-text-primary)]">
                      Overall Internal ATS Score: {String(atsScore.overall_score)} / 100
                    </div>
                    <div>Matched Skills: {Array.isArray(atsScore.matched_skills) ? atsScore.matched_skills.join(", ") || "None" : "—"}</div>
                    <div>Missing Skills (never auto-inserted): {Array.isArray(atsScore.missing_skills) ? atsScore.missing_skills.join(", ") || "None" : "—"}</div>
                    <div className="text-[var(--rsf-text-secondary)]">{String(atsScore.methodology)}</div>
                  </div>
                )}
              </div>
            </CollapsibleCard>
          </div>
        )}

        {/* Live A4 Preview */}
        {viewMode !== "editor" && (
          <div className={viewMode === "split" ? "lg:sticky lg:top-6" : ""}>
            <Card density={cardDensity} elevated className="space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[var(--rsf-border)]/70 pb-3">
                <div className="flex items-center gap-2">
                  <span className="flex h-8 w-8 items-center justify-center rounded-xl bg-[var(--rsf-accent-soft)] text-[var(--rsf-accent-text)]">
                    <FileText className="h-4 w-4" />
                  </span>
                  <div>
                    <h2 className="text-sm font-bold text-[var(--rsf-text-primary)]">Live A4 Preview</h2>
                    <p className="text-[11px] text-[var(--rsf-text-secondary)]">Single-column ATS layout</p>
                  </div>
                </div>
                <StatusBadge status="neutral" label={title || "Untitled Resume"} />
              </div>

              <div className="rounded-xl bg-white text-black p-6 sm:p-8 min-h-[640px] shadow-sm border border-slate-200 font-sans">
                <div className="max-w-[650px] mx-auto space-y-4 text-sm">
                  <div className="border-b pb-2">
                    <h2 className="text-xl font-bold">{content.personal_info.full_name || "Your Name"}</h2>
                    <p className="text-xs text-gray-600">
                      {[content.personal_info.email, content.personal_info.phone, content.personal_info.location]
                        .filter(Boolean)
                        .join(" | ") || "email@example.com"}
                    </p>
                  </div>
                  {content.section_order.map((sec) => {
                    if (sec === "personal_info") return null;
                    const val = (content as unknown as Record<string, unknown>)[sec];
                    if (!val || (Array.isArray(val) && val.length === 0)) return null;
                    return (
                      <div key={sec} className="space-y-1">
                        <h3 className="text-xs font-bold uppercase tracking-wider border-b border-gray-300 pb-0.5">
                          {sec.replace(/_/g, " ")}
                        </h3>
                        {typeof val === "string" ? (
                          <p className="text-xs leading-relaxed">{val}</p>
                        ) : Array.isArray(val) ? (
                          <ul className="list-disc list-inside text-xs space-y-0.5">
                            {val.map((item, i) => (
                              <li key={i}>{typeof item === "string" ? item : JSON.stringify(item)}</li>
                            ))}
                          </ul>
                        ) : null}
                      </div>
                    );
                  })}
                </div>
              </div>
            </Card>
          </div>
        )}
      </div>
    </div>
  );
}

export default function ResumeStudioPage() {
  return (
    <Suspense fallback={<div className="p-6 text-sm">Loading Resume Studio...</div>}>
      <ResumeStudioContent />
    </Suspense>
  );
}
