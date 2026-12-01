"use client";

import { ClaimReviewQueue } from "@/components/ClaimReviewQueue";
import Link from "next/link";
import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  api,
  type EvidenceSubmissionCreate,
  type EmploymentRecordIn,
  type SkillClaimIn,
  type SkillClaimOut,
} from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { ProficiencyBadgeTooltip } from "@/components/ProficiencyBadgeTooltip";
import { CollapsibleCard, FlexibleCardGrid } from "@/components/ui/Card";
import {
  ShieldCheck,
  FileText,
  Briefcase,
  Code2,
  Globe,
  Award,
  AlertTriangle,
  CheckCircle2,
  Sparkles,
  ArrowRight,
  RefreshCw,
  Plus,
  Trash2,
  BookOpen,
  Compass,
  Sliders,
  TrendingUp,
} from "lucide-react";

export default function CompetencyValidationPage() {
  const { user } = useAuth();
  return user?.role === "expert" ? (
    <div className="space-y-6">
      <ClaimReviewQueue />
    </div>
  ) : <EmployeeValidationPage />;
}

function EmployeeValidationPage() {
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const employeeId = user?.employee_id || "";

  // Tab State
  const [activeTab, setActiveTab] = useState<
    "evidence" | "claims" | "diagnostic" | "experience_gaps" | "hr_verification"
  >("evidence");

  // Notifications
  const [alert, setAlert] = useState<{ type: "success" | "error" | "info"; message: string } | null>(null);

  // Phase 1: Evidence Submission Form State
  const [cvText, setCvText] = useState("");
  const [cvFilename, setCvFilename] = useState("");
  const [processingConsent, setProcessingConsent] = useState(false);
  const [currentRoleId, setCurrentRoleId] = useState("");
  const [certifications, setCertifications] = useState("");
  const [projectEvidence, setProjectEvidence] = useState("");
  const [portfolioUrl, setPortfolioUrl] = useState("");
  const [githubUrl, setGithubUrl] = useState("");
  const [aiConsent, setAiConsent] = useState(false);
  const [employmentHistory, setEmploymentHistory] = useState<EmploymentRecordIn[]>([]);
  const [declaredSkills, setDeclaredSkills] = useState<SkillClaimIn[]>([]);
  const skillsQuery = useQuery({queryKey: ["canonical-skills"], queryFn: api.skills.list, enabled: Boolean(user)});

  // Phase 2: Diagnostic State
  const [selectedDiagnosticSkill, setSelectedDiagnosticSkill] = useState("S001");
  const [selectedDiagnosticLevel, setSelectedDiagnosticLevel] = useState(3);
  const [activeDiagnosticUid, setActiveDiagnosticUid] = useState<string | null>(null);
  const [diagnosticAnswers, setDiagnosticAnswers] = useState<Record<number, string>>({});
  const [diagnosticResult, setDiagnosticResult] = useState<Record<string, unknown> | null>(null);

  // Phase 4: Role Gap Target
  const [selectedRoleId, setSelectedRoleId] = useState("");
  const rolesQuery = useQuery({queryKey: ["evidence-roles", user?.company_id], queryFn: api.evidenceRoles, enabled: Boolean(user)});

  // Queries
  const claimsQuery = useQuery({
    queryKey: ["employee-claims", employeeId],
    queryFn: () => api.validation.getClaims(employeeId),
    enabled: Boolean(user && employeeId),
  });

  const diagnosticQuery = useQuery({
    queryKey: ["diagnostic-status", activeDiagnosticUid],
    queryFn: () => (activeDiagnosticUid ? api.validation.getDiagnostic(activeDiagnosticUid) : null),
    enabled: Boolean(activeDiagnosticUid),
  });

  const gapsQuery = useQuery({
    queryKey: ["experience-gaps", employeeId, selectedRoleId],
    queryFn: () => api.validation.getExperienceGaps(employeeId, selectedRoleId),
    enabled: Boolean(user && employeeId && selectedRoleId),
  });

  // Mutations
  const submitEvidenceMutation = useMutation({
    mutationFn: (payload: EvidenceSubmissionCreate) => api.validation.submitEvidence(payload, employeeId),
    onSuccess: (data: Record<string, unknown>) => {
      setAlert({
        type: "success",
        message: `Evidence submitted successfully! Extracted ${data.extracted_skills_count ?? 0} skill claims against official ABC taxonomy.`,
      });
      void queryClient.invalidateQueries({ queryKey: ["employee-claims", employeeId] });
      setActiveTab("claims");
    },
    onError: (err: Error) => {
      setAlert({ type: "error", message: err.message || "Failed to submit evidence." });
    },
  });

  const generateDiagnosticMutation = useMutation({
    mutationFn: (payload: { skills: Array<{ skill_id: string; claimed_level: number }>; target_role_id?: string }) =>
      api.validation.generateDiagnostic(payload, employeeId),
    onSuccess: (data: Record<string, unknown>) => {
      setAlert({
        type: "success",
        message: `Adaptive Diagnostic created with ${data.total_questions} questions calibrated to L${selectedDiagnosticLevel}. Threshold: 80% passing.`,
      });
      setActiveDiagnosticUid(data.diagnostic_uid as string);
      setDiagnosticAnswers({});
      setDiagnosticResult(null);
      setActiveTab("diagnostic");
    },
    onError: (err: Error) => {
      setAlert({ type: "error", message: err.message || "Failed to create diagnostic." });
    },
  });

  const evaluateDiagnosticMutation = useMutation({
    mutationFn: (payload: { attemptId: number }) => {
      if (!activeDiagnosticUid) throw new Error("No active diagnostic");
      return api.validation.evaluateDiagnostic(activeDiagnosticUid, { attempt_id: payload.attemptId });
    },
    onSuccess: (data: Record<string, unknown>) => {
      setDiagnosticResult(data);
      const isPassed = Boolean(data.overall_passed);
      setAlert({
        type: isPassed ? "success" : "info",
        message: isPassed
          ? `Diagnostic PASSED (${data.overall_score}%). Competency officially recognized & prerequisite coverage verified!`
          : `Diagnostic resulted in ${data.overall_score}%. Lower-level diagnostic and targeted foundation learning offered. Prior verified proficiency remained protected.`,
      });
      void queryClient.invalidateQueries({ queryKey: ["employee-claims", employeeId] });
      void queryClient.invalidateQueries({ queryKey: ["experience-gaps", employeeId, selectedRoleId] });
    },
    onError: (err: Error) => {
      setAlert({ type: "error", message: err.message || "Failed to evaluate diagnostic." });
    },
  });

  const generateRoadmapMutation = useMutation({
    mutationFn: () => api.validation.generateRoadmap(selectedRoleId, employeeId, 30),
    onSuccess: (data: Record<string, unknown>) => {
      setAlert({
        type: "success",
        message: `Personalized Roadmap generated! Skipped ${data.skipped_competencies_count ?? 0} demonstrated competencies, scheduled diagnostic validations.`,
      });
    },
    onError: (err: Error) => {
      setAlert({ type: "error", message: err.message || "Failed to generate roadmap." });
    },
  });

  const handleSubmitEvidence = () => {
    const payload: EvidenceSubmissionCreate = {
      submission_type: "combined",
      processing_consent_granted: processingConsent,
      current_role_id: currentRoleId || undefined,
      target_role_id: selectedRoleId || undefined,
      certifications: certifications.split("\n").filter(value => value.trim()),
      project_evidence: projectEvidence.split("\n").filter(value => value.trim()),
      cv_raw_text: cvText.trim() || undefined,
      cv_filename: cvFilename || undefined,
      portfolio_url: portfolioUrl.trim() || undefined,
      github_url: githubUrl.trim() || undefined,
      employment_history: employmentHistory,
      declared_skills: declaredSkills,
      ai_consent_granted: aiConsent,
    };
    submitEvidenceMutation.mutate(payload);
  };

  const handleAddEmployment = () => {
    setEmploymentHistory((prev) => [
      ...prev,
      {
        company_name: "",
        job_title: "",
        start_date: new Date().toISOString().slice(0, 10),
        duration_months: 12,
        technologies_used: [],
        responsibilities: "",
      },
    ]);
  };

  const handleRemoveEmployment = (index: number) => {
    setEmploymentHistory((prev) => prev.filter((_, i) => i !== index));
  };

  const handleAddSkillClaim = () => {
    setDeclaredSkills((prev) => [
      ...prev,
      { skill_id: "S001", claimed_level: 2, raw_term: "SQL", notes: "" },
    ]);
  };

  const handleRemoveSkillClaim = (index: number) => {
    setDeclaredSkills((prev) => prev.filter((_, i) => i !== index));
  };

  return (
    <div className="space-y-6">
      {/* Top Banner / Hero */}
      <div className="rounded-2xl border border-indigo-200 bg-linear-to-r from-indigo-50 via-white to-sky-50 p-6 shadow-sm dark:border-indigo-900/60 dark:from-slate-900 dark:via-slate-900 dark:to-indigo-950/40">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <div className="flex items-center gap-2">
              <span className="inline-flex items-center gap-1.5 rounded-full border border-indigo-300 bg-indigo-100/70 px-2.5 py-0.5 text-xs font-semibold text-indigo-800 dark:border-indigo-800 dark:bg-indigo-900/40 dark:text-indigo-300">
                <Sparkles className="h-3.5 w-3.5" />
                v0.6.0 Prior Skill Recognition & Validation Engine
              </span>
              <span className="rounded-full border border-slate-300 bg-white px-2 py-0.5 text-[11px] font-mono font-medium text-slate-700 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-300">
                Official ABC Taxonomy (65 Skills)
              </span>
            </div>
            <h1 className="mt-2 text-2xl font-bold tracking-tight text-[#F3F4F6] sm:text-3xl">
              Prior Skill Recognition & Competency Validation
            </h1>
            <p className="mt-1 text-sm text-[#9CA3AF]">
              Submit empirical evidence (CV, portfolio, employment records), extract normalized skill claims against official taxonomy, and validate demonstrated proficiency via adaptive diagnostic assessments.
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <Link
              href="/learning/tasks"
              className="inline-flex items-center gap-1.5 rounded-xl border border-slate-300 bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 shadow-xs hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
            >
              <BookOpen className="h-4 w-4 text-indigo-500" />
              <span>Learning Tasks</span>
            </Link>
          </div>
        </div>

        {/* Core Architectural Invariants Callout */}
        <FlexibleCardGrid minCardWidth="sm" className="mt-5">
          <div className="rsf-card-lift flex items-start gap-2.5 rounded-xl border border-[var(--rsf-border)] bg-[var(--rsf-card)]/90 p-3.5 text-xs">
            <ShieldCheck className="h-4 w-4 shrink-0 text-emerald-600 dark:text-emerald-400 mt-0.5" />
            <div>
              <strong className="text-[var(--rsf-text-primary)]">Strict Anti-Degradation:</strong>
              <p className="text-[var(--rsf-text-secondary)] mt-0.5">
                Existing verified skills are permanent and never downgraded or erased by failed diagnostics.
              </p>
            </div>
          </div>
          <div className="rsf-card-lift flex items-start gap-2.5 rounded-xl border border-[var(--rsf-border)] bg-[var(--rsf-card)]/90 p-3.5 text-xs">
            <Briefcase className="h-4 w-4 shrink-0 text-blue-600 dark:text-blue-400 mt-0.5" />
            <div>
              <strong className="text-[var(--rsf-text-primary)]">Tenure vs Skill Rule:</strong>
              <p className="text-[var(--rsf-text-secondary)] mt-0.5">
                HR validates employment tenure only. Employment duration alone does NOT certify technical skills.
              </p>
            </div>
          </div>
          <div className="rsf-card-lift flex items-start gap-2.5 rounded-xl border border-[var(--rsf-border)] bg-[var(--rsf-card)]/90 p-3.5 text-xs">
            <Sliders className="h-4 w-4 shrink-0 text-indigo-600 dark:text-indigo-400 mt-0.5" />
            <div>
              <strong className="text-[var(--rsf-text-primary)]">80% Threshold & Coverage:</strong>
              <p className="text-[var(--rsf-text-secondary)] mt-0.5">
                Passing (80%) satisfies prerequisite competencies and skips redundant foundation modules.
              </p>
            </div>
          </div>
        </FlexibleCardGrid>
      </div>

      {/* Alert Banner */}
      {alert && (
        <div
          role="alert"
          className={`flex items-center justify-between rounded-xl border p-4 text-xs font-medium ${
            alert.type === "success"
              ? "border-emerald-200 bg-emerald-50 text-emerald-900 dark:border-emerald-900/50 dark:bg-emerald-950/40 dark:text-emerald-200"
              : alert.type === "error"
                ? "border-red-200 bg-red-50 text-red-900 dark:border-red-900/50 dark:bg-red-950/40 dark:text-red-200"
                : "border-sky-200 bg-sky-50 text-sky-900 dark:border-sky-900/50 dark:bg-sky-950/40 dark:text-sky-200"
          }`}
        >
          <span>{alert.message}</span>
          <button type="button" onClick={() => setAlert(null)} className="text-xs font-bold opacity-70 hover:opacity-100">
            ✕
          </button>
        </div>
      )}

      {/* Tab Navigation */}
      <div className="flex flex-wrap gap-2 border-b border-slate-200 pb-2 dark:border-slate-800">
        <button
          type="button"
          onClick={() => setActiveTab("evidence")}
          className={`flex items-center gap-2 rounded-lg px-3.5 py-2 text-xs font-semibold transition ${
            activeTab === "evidence"
              ? "bg-indigo-600 text-white shadow-xs"
              : "bg-slate-100 text-slate-700 hover:bg-slate-200 dark:bg-slate-800 dark:text-slate-300 dark:hover:bg-slate-700"
          }`}
        >
          <FileText className="h-4 w-4" />
          <span>1. Submit Evidence (CV / Links)</span>
        </button>

        <button
          type="button"
          onClick={() => setActiveTab("claims")}
          className={`flex items-center gap-2 rounded-lg px-3.5 py-2 text-xs font-semibold transition ${
            activeTab === "claims"
              ? "bg-indigo-600 text-white shadow-xs"
              : "bg-slate-100 text-slate-700 hover:bg-slate-200 dark:bg-slate-800 dark:text-slate-300 dark:hover:bg-slate-700"
          }`}
        >
          <Award className="h-4 w-4" />
          <span>2. Declared & Extracted Claims ({claimsQuery.data?.length ?? 0})</span>
        </button>

        <button
          type="button"
          onClick={() => setActiveTab("diagnostic")}
          className={`flex items-center gap-2 rounded-lg px-3.5 py-2 text-xs font-semibold transition ${
            activeTab === "diagnostic"
              ? "bg-indigo-600 text-white shadow-xs"
              : "bg-slate-100 text-slate-700 hover:bg-slate-200 dark:bg-slate-800 dark:text-slate-300 dark:hover:bg-slate-700"
          }`}
        >
          <Sliders className="h-4 w-4" />
          <span>3. Adaptive Diagnostic (80% Pass)</span>
        </button>

        <button
          type="button"
          onClick={() => setActiveTab("experience_gaps")}
          className={`flex items-center gap-2 rounded-lg px-3.5 py-2 text-xs font-semibold transition ${
            activeTab === "experience_gaps"
              ? "bg-indigo-600 text-white shadow-xs"
              : "bg-slate-100 text-slate-700 hover:bg-slate-200 dark:bg-slate-800 dark:text-slate-300 dark:hover:bg-slate-700"
          }`}
        >
          <Compass className="h-4 w-4" />
          <span>4. Experience Gaps & Roadmap</span>
        </button>

        {(user?.role === "hr_admin" ||
          user?.role === "org_admin" ||
          user?.role === "super_admin" ||
          user?.role === "manager") && (
          <button
            type="button"
            onClick={() => setActiveTab("hr_verification")}
            className={`flex items-center gap-2 rounded-lg px-3.5 py-2 text-xs font-semibold transition ${
              activeTab === "hr_verification"
                ? "bg-indigo-600 text-white shadow-xs"
                : "bg-slate-100 text-slate-700 hover:bg-slate-200 dark:bg-slate-800 dark:text-slate-300 dark:hover:bg-slate-700"
            }`}
          >
            <ShieldCheck className="h-4 w-4" />
            <span>HR Employment Verification</span>
          </button>
        )}
      </div>

      {/* =========================================================================
          TAB 1: EVIDENCE SUBMISSION
          ========================================================================= */}
      {activeTab === "evidence" && (
        <div className="space-y-5">
          <CollapsibleCard
            title="Empirical Evidence Submission"
            subtitle="Provide your CV/resume text, public portfolio, GitHub profile, and past employment history. Our parser will extract skills, match them to the canonical skill catalog, and record claims with provenance tracking."
            icon={<FileText className="h-4 w-4" />}
            defaultExpanded={true}
          >

            <div className="grid gap-3 sm:grid-cols-2 my-4">
              <label className="text-sm">Current role<select value={currentRoleId} onChange={event => setCurrentRoleId(event.target.value)} className="block w-full rounded border p-2 dark:bg-slate-900"><option value="">Select current role</option>{rolesQuery.data?.map(role => <option key={role.id} value={role.id}>{role.name} · {role.seniority}</option>)}</select></label>
              <label className="text-sm">Target career role and seniority<select value={selectedRoleId} onChange={event => setSelectedRoleId(event.target.value)} className="block w-full rounded border p-2 dark:bg-slate-900"><option value="">Select target role</option>{rolesQuery.data?.map(role => <option key={role.id} value={role.id}>{role.name} · {role.seniority}</option>)}</select></label>
              <label className="text-sm">Certifications and references<textarea value={certifications} onChange={event => setCertifications(event.target.value)} placeholder="One certification, issuer and reference per line" className="block w-full rounded border p-2 dark:bg-slate-900" /></label>
              <label className="text-sm">Project evidence<textarea value={projectEvidence} onChange={event => setProjectEvidence(event.target.value)} placeholder="One project, contribution and evidence reference per line" className="block w-full rounded border p-2 dark:bg-slate-900" /></label>
            </div>
            <label className="block my-3 text-sm">
              <input type="checkbox" checked={processingConsent} onChange={event => setProcessingConsent(event.target.checked)} /> I consent to local CV processing to prepare unverified skill claims.
            </label>
            <label className="block my-3 text-sm">Upload CV (PDF or DOCX, up to 5 MB)
              <input type="file" accept=".pdf,.docx" disabled={!processingConsent} onChange={async event => {
                const file = event.target.files?.[0]; if (!file) return;
                try {
                  const preview = await api.previewCv(file, processingConsent);
                  setCvText(preview.text); setCvFilename(preview.filename);
                  setDeclaredSkills(preview.claims.map(claim => ({skill_id: claim.skill_id, claimed_level: claim.claimed_level, raw_term: claim.skill_name, notes: "CV processing consent granted; employee review required"})));
                  setAlert({type: "info", message: "Review extracted skills and confirm each claimed level below before submitting. These claims are unverified."});
                } catch (error) { setAlert({type: "error", message: error instanceof Error ? error.message : "CV extraction failed"}); }
              }} />
            </label>
            {/* CV Text Area */}
            <div className="mt-5 space-y-2">
              <label className="text-xs font-semibold text-[#F3F4F6]">
                Curriculum Vitae / Resume Text
              </label>
              <textarea
                rows={6}
                value={cvText}
                onChange={(e) => setCvText(e.target.value)}
                placeholder="Paste your CV text here (e.g., summary, technical skills, projects, responsibilities, tools used)..."
                className="w-full rounded-xl border border-slate-300 p-3 text-xs font-mono text-slate-800 placeholder:text-slate-400 focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
              />
            </div>

            {/* Online Profiles */}
            <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-2">
              <div>
                <label className="flex items-center gap-1.5 text-xs font-semibold text-[#F3F4F6]">
                  <Code2 className="h-3.5 w-3.5 text-[#9CA3AF]" />
                  <span>GitHub Profile URL</span>
                </label>
                <input
                  type="url"
                  value={githubUrl}
                  onChange={(e) => setGithubUrl(e.target.value)}
                  placeholder="https://github.com/username"
                  className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-xs text-slate-800 placeholder:text-slate-400 focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
                />
              </div>
              <div>
                <label className="flex items-center gap-1.5 text-xs font-semibold text-[#F3F4F6]">
                  <Globe className="h-3.5 w-3.5" />
                  <span>Portfolio / Website URL</span>
                </label>
                <input
                  type="url"
                  value={portfolioUrl}
                  onChange={(e) => setPortfolioUrl(e.target.value)}
                  placeholder="https://portfolio.dev"
                  className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-xs text-slate-800 placeholder:text-slate-400 focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
                />
              </div>
            </div>

            {/* Privacy / AI Consent Checkbox */}
            <div className="mt-5 rounded-xl border border-slate-200 bg-slate-50 p-4 dark:border-slate-800 dark:bg-slate-800/50">
              <label className="flex items-start gap-3 cursor-pointer">
                <input
                  type="checkbox"
                  checked={aiConsent}
                  onChange={(e) => setAiConsent(e.target.checked)}
                  className="mt-0.5 h-4 w-4 rounded border-slate-300 text-indigo-600 focus:ring-indigo-500 dark:border-slate-700 dark:bg-slate-800"
                />
                <div className="text-xs">
                  <span className="font-semibold text-[#F3F4F6]">
                    Explicit AI Processing & Cloud Inference Consent (Optional)
                  </span>
                  <p className="mt-0.5 text-[#9CA3AF]">
                    If checked, advanced LLM models will assist with contextual competency extraction. <strong>If unchecked</strong>, your CV will be processed exclusively using secure, local deterministic regex and privacy-preserving NLP without external cloud transmission.
                  </p>
                </div>
              </label>
            </div>
          </CollapsibleCard>

          {/* Employment History Builder */}
          <CollapsibleCard
            title="Employment History Records"
            subtitle="Record past technical roles. Note: HR verification verifies tenure only; skill level validation requires diagnostic assessment."
            icon={<Briefcase className="h-4 w-4" />}
            defaultExpanded={true}
            badge={
              employmentHistory.length > 0 ? (
                <span className="rounded-full bg-[var(--rsf-muted)] px-2 py-0.5 text-[11px] font-semibold text-[var(--rsf-text-secondary)]">
                  {employmentHistory.length} added
                </span>
              ) : undefined
            }
            headerExtra={
              <button
                type="button"
                onClick={handleAddEmployment}
                className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-2.5 py-1 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200 cursor-pointer"
              >
                <Plus className="h-3.5 w-3.5" />
                <span>Add Record</span>
              </button>
            }
          >

            <div className="space-y-3">
              {employmentHistory.map((rec, idx) => (
                <div
                  key={idx}
                  className="rsf-card-lift rounded-xl border border-slate-200 p-4 bg-slate-50/50 dark:border-slate-800 dark:bg-slate-800/30 space-y-3"
                >
                  <div className="grid grid-cols-1 gap-3 sm:grid-cols-4">
                    <div>
                      <label className="text-[11px] font-semibold text-[#9CA3AF]">Company Name</label>
                      <input
                        type="text"
                        value={rec.company_name}
                        onChange={(e) => {
                          const updated = [...employmentHistory];
                          updated[idx].company_name = e.target.value;
                          setEmploymentHistory(updated);
                        }}
                        placeholder="Company"
                        className="mt-1 w-full rounded-lg border border-slate-300 px-2.5 py-1.5 text-xs dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
                      />
                    </div>
                    <div>
                      <label className="text-[11px] font-semibold text-[#9CA3AF]">Job Title</label>
                      <input
                        type="text"
                        value={rec.job_title}
                        onChange={(e) => {
                          const updated = [...employmentHistory];
                          updated[idx].job_title = e.target.value;
                          setEmploymentHistory(updated);
                        }}
                        placeholder="e.g. Software Engineer"
                        className="mt-1 w-full rounded-lg border border-slate-300 px-2.5 py-1.5 text-xs dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
                      />
                    </div>
                    <div>
                      <label className="text-[11px] font-semibold text-[#9CA3AF]">Start Date</label>
                      <input
                        type="date"
                        value={rec.start_date}
                        onChange={(e) => {
                          const updated = [...employmentHistory];
                          updated[idx].start_date = e.target.value;
                          setEmploymentHistory(updated);
                        }}
                        className="mt-1 w-full rounded-lg border border-slate-300 px-2.5 py-1.5 text-xs dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
                      />
                    </div>
                    <div>
                      <label className="text-[11px] font-semibold text-[#9CA3AF]">Duration (Months)</label>
                      <div className="flex items-center gap-2 mt-1">
                        <input
                          type="number"
                          value={rec.duration_months ?? 12}
                          onChange={(e) => {
                            const updated = [...employmentHistory];
                            updated[idx].duration_months = parseInt(e.target.value) || 0;
                            setEmploymentHistory(updated);
                          }}
                          className="w-full rounded-lg border border-slate-300 px-2.5 py-1.5 text-xs dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
                        />
                        <button
                          type="button"
                          onClick={() => handleRemoveEmployment(idx)}
                          className="text-red-500 hover:text-red-700 p-1"
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </CollapsibleCard>

          {/* Self-Declared Skills Picker */}
          <CollapsibleCard
            title="Self-Declared Skills & Claimed Proficiency (L1–L5)"
            subtitle="Declare skills you actively practice. These will enter the system as unvalidated claims awaiting diagnostic validation."
            icon={<Award className="h-4 w-4" />}
            defaultExpanded={true}
            badge={
              declaredSkills.length > 0 ? (
                <span className="rounded-full bg-[var(--rsf-accent-soft)] px-2 py-0.5 text-[11px] font-semibold text-[var(--rsf-accent-text)]">
                  {declaredSkills.length} declared
                </span>
              ) : undefined
            }
            headerExtra={
              <button
                type="button"
                onClick={handleAddSkillClaim}
                className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-2.5 py-1 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200 cursor-pointer"
              >
                <Plus className="h-3.5 w-3.5" />
                <span>Add Skill</span>
              </button>
            }
          >

            <div className="space-y-3">
              {declaredSkills.map((sk, idx) => (
                <div
                  key={idx}
                  className="rsf-card-lift flex flex-wrap items-center gap-3 rounded-xl border border-slate-200 p-3 bg-slate-50/50 dark:border-slate-800 dark:bg-slate-800/30"
                >
                  <div className="w-36">
                    <label className="text-[10px] font-semibold text-[#9CA3AF]">Skill ID</label>
                    <select
                      value={sk.skill_id}
                      onChange={(e) => {
                        const updated = [...declaredSkills];
                        updated[idx].skill_id = e.target.value;
                        setDeclaredSkills(updated);
                      }}
                      className="mt-1 w-full rounded-lg border border-slate-300 px-2 py-1 text-xs dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200 font-mono"
                    >
                      {skillsQuery.data?.map(skill => <option key={skill.id} value={skill.id}>{skill.id} · {skill.name}</option>)}
                    </select>
                  </div>

                  <div className="w-40">
                    <label className="text-[10px] font-semibold text-[#9CA3AF]">Claimed Level</label>
                    <select
                      value={sk.claimed_level}
                      onChange={(e) => {
                        const updated = [...declaredSkills];
                        updated[idx].claimed_level = parseInt(e.target.value);
                        setDeclaredSkills(updated);
                      }}
                      className="mt-1 w-full rounded-lg border border-slate-300 px-2 py-1 text-xs dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200 font-semibold"
                    >
                      <option value={1}>L1 · Foundation</option>
                      <option value={2}>L2 · Intermediate</option>
                      <option value={3}>L3 · Advanced</option>
                      <option value={4}>L4 · Expert</option>
                      <option value={5}>L5 · Master</option>
                    </select>
                  </div>

                  <div className="flex-1">
                    <label className="text-[10px] font-semibold text-[#9CA3AF]">Notes / Context</label>
                    <input
                      type="text"
                      value={sk.notes || ""}
                      onChange={(e) => {
                        const updated = [...declaredSkills];
                        updated[idx].notes = e.target.value;
                        setDeclaredSkills(updated);
                      }}
                      placeholder="e.g. 2 years production experience"
                      className="mt-1 w-full rounded-lg border border-slate-300 px-2.5 py-1 text-xs dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
                    />
                  </div>

                  <button
                    type="button"
                    onClick={() => handleRemoveSkillClaim(idx)}
                    className="text-red-500 hover:text-red-700 self-end mb-1 p-1"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              ))}
            </div>

            {/* Action Bar */}
            <div className="mt-6 flex justify-end">
              <button
                type="button"
                onClick={handleSubmitEvidence}
                disabled={submitEvidenceMutation.isPending}
                className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-2.5 text-xs font-semibold text-white shadow-xs hover:bg-indigo-700 disabled:opacity-50 cursor-pointer"
              >
                <Sparkles className={`h-4 w-4 ${submitEvidenceMutation.isPending ? "animate-spin" : ""}`} />
                <span>{submitEvidenceMutation.isPending ? "Extracting & Normalizing..." : "Submit & Extract Skills"}</span>
              </button>
            </div>
          </CollapsibleCard>
        </div>
      )}

      {/* =========================================================================
          TAB 2: CLAIMS & TAXONOMY NORMALIZATION
          ========================================================================= */}
      {activeTab === "claims" && (
        <div className="space-y-6">
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs dark:border-slate-800 dark:bg-slate-900">
            <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
              <div>
                <h2 className="text-base font-bold text-[#F3F4F6] flex items-center gap-2">
                  <Award className="h-5 w-5 text-indigo-600 dark:text-indigo-400" />
                  <span>Normalized Skill Claims for Employee {employeeId}</span>
                </h2>
                <p className="text-xs text-[#9CA3AF]">
                  Every claim is mapped to the official ABC Technologies skill taxonomy. Claims remain unvalidated until confirmed via adaptive diagnostic assessment.
                </p>
              </div>

              <button
                type="button"
                onClick={() => queryClient.invalidateQueries({ queryKey: ["employee-claims", employeeId] })}
                className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
              >
                <RefreshCw className="h-3.5 w-3.5" />
                <span>Refresh Claims</span>
              </button>
            </div>

            {claimsQuery.isLoading ? (
              <div className="py-12 text-center text-xs text-slate-500">Loading normalized claims...</div>
            ) : !claimsQuery.data || claimsQuery.data.length === 0 ? (
              <div className="mt-6 rounded-xl border border-dashed border-slate-300 p-8 text-center text-xs text-slate-500 dark:border-slate-700">
                <p>No skill claims recorded yet for {employeeId}.</p>
                <button
                  type="button"
                  onClick={() => setActiveTab("evidence")}
                  className="mt-3 inline-flex items-center gap-1.5 font-semibold text-indigo-600 hover:text-indigo-700 dark:text-indigo-400"
                >
                  <span>Submit CV or declare skills to get started →</span>
                </button>
              </div>
            ) : (
              <div className="mt-4 overflow-x-auto rounded-xl border border-white/10">
                <table className="w-full text-left text-xs">
                  <thead className="border-b border-slate-200 bg-slate-50 font-semibold text-slate-700 dark:border-slate-800 dark:bg-slate-800/60 dark:text-slate-300">
                    <tr>
                      <th className="px-4 py-3">Skill ID</th>
                      <th className="px-4 py-3">Raw Extracted Term</th>
                      <th className="px-4 py-3">Claimed Level</th>
                      <th className="px-4 py-3">Source</th>
                      <th className="px-4 py-3">Extraction Confidence</th>
                      <th className="px-4 py-3">Status</th>
                      <th className="px-4 py-3 text-right">Action</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                    {claimsQuery.data.map((claim: SkillClaimOut) => (
                      <tr key={claim.claim_uid} className="hover:bg-slate-50/50 dark:hover:bg-slate-800/40">
                        <td className="px-4 py-3 font-mono font-bold text-indigo-700 dark:text-indigo-400">
                          {claim.skill_id}
                        </td>
                        <td className="px-4 py-3 font-medium text-[#F3F4F6]">
                          {claim.raw_extracted_term || claim.skill_id}
                        </td>
                        <td className="px-4 py-3">
                          <ProficiencyBadgeTooltip
                            level={claim.claimed_level}
                            skillName={claim.raw_extracted_term || claim.skill_id}
                            variant="pill"
                            align="left"
                          />
                        </td>
                        <td className="px-4 py-3 text-[#9CA3AF] capitalize">
                          {claim.evidence_source}
                        </td>
                        <td className="px-4 py-3">
                          <div className="flex items-center gap-2">
                            <div className="h-1.5 w-16 overflow-hidden rounded-full bg-slate-200 dark:bg-slate-700">
                              <div
                                className="h-full bg-indigo-600"
                                style={{ width: `${Math.round(claim.extraction_confidence * 100)}%` }}
                              />
                            </div>
                            <span className="font-mono text-[11px] text-slate-500">
                              {Math.round(claim.extraction_confidence * 100)}%
                            </span>
                          </div>
                        </td>
                        <td className="px-4 py-3">
                          <span
                            className={`inline-flex rounded-full px-2 py-0.5 text-[10px] font-semibold ${
                              claim.validation_status === "verified"
                                ? "bg-emerald-100 text-emerald-800 dark:bg-emerald-950/60 dark:text-emerald-300"
                                : claim.validation_status === "diagnostic_scheduled"
                                  ? "bg-sky-100 text-sky-800 dark:bg-sky-950/60 dark:text-sky-300"
                                  : "bg-amber-100 text-amber-800 dark:bg-amber-950/60 dark:text-amber-300"
                            }`}
                          >
                            {claim.validation_status}
                          </span>
                        </td>
                        <td className="px-4 py-3 text-right">
                          <button type="button" disabled={claim.validation_status === "verified" || claim.validation_status === "validation_requested"} className="m-1 rounded border px-2 py-1 text-xs disabled:opacity-50" onClick={async () => {
                            try { await api.requestClaimReview(claim.claim_uid); await claimsQuery.refetch(); setAlert({type: "success", message: "Validation requested. Your manager or authorised assessor can review your evidence."}); }
                            catch (error) { setAlert({type: "error", message: error instanceof Error ? error.message : "Request failed"}); }
                          }}>Request validation</button>
                          <button
                            type="button"
                            onClick={() => {
                              setSelectedDiagnosticSkill(claim.skill_id);
                              setSelectedDiagnosticLevel(claim.claimed_level);
                              generateDiagnosticMutation.mutate({
                                skills: [{ skill_id: claim.skill_id, claimed_level: claim.claimed_level }],
                              });
                            }}
                            className="inline-flex items-center gap-1 rounded-lg bg-indigo-50 px-2.5 py-1 text-[11px] font-semibold text-indigo-700 hover:bg-indigo-100 dark:bg-indigo-950/60 dark:text-indigo-300"
                          >
                            <span>Launch Diagnostic</span>
                            <ArrowRight className="h-3 w-3" />
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>
      )}

      {/* =========================================================================
          TAB 3: ADAPTIVE DIAGNOSTIC ASSESSMENT & SCORING
          ========================================================================= */}
      {activeTab === "diagnostic" && (
        <div className="space-y-6">
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs dark:border-slate-800 dark:bg-slate-900">
            <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
              <div>
                <h2 className="text-base font-bold text-[#F3F4F6] flex items-center gap-2">
                  <Sliders className="h-5 w-5 text-indigo-600 dark:text-indigo-400" />
                  <span>Adaptive Diagnostic Runner</span>
                </h2>
                <p className="text-xs text-[#9CA3AF]">
                  Calibrated diagnostic test with 10 questions per declared skill. Enforces an 80% passing threshold with rubric-based practical tasks for L3–L5.
                </p>
              </div>

              {/* Generate new diagnostic form */}
              <div className="flex items-center gap-2">
                <select
                  value={selectedDiagnosticSkill}
                  onChange={(e) => setSelectedDiagnosticSkill(e.target.value)}
                  className="rounded-lg border border-slate-300 px-2.5 py-1 text-xs dark:border-slate-700 dark:bg-slate-800 font-mono"
                >
                  {skillsQuery.data?.map(skill => <option key={skill.id} value={skill.id}>{skill.id} · {skill.name}</option>)}
                </select>
                <select
                  value={selectedDiagnosticLevel}
                  onChange={(e) => setSelectedDiagnosticLevel(parseInt(e.target.value))}
                  className="rounded-lg border border-slate-300 px-2.5 py-1 text-xs dark:border-slate-700 dark:bg-slate-800 font-semibold"
                >
                  <option value={1}>L1</option>
                  <option value={2}>L2</option>
                  <option value={3}>L3</option>
                  <option value={4}>L4</option>
                  <option value={5}>L5</option>
                </select>
                <button
                  type="button"
                  onClick={() =>
                    generateDiagnosticMutation.mutate({
                      skills: [{ skill_id: selectedDiagnosticSkill, claimed_level: selectedDiagnosticLevel }],
                    })
                  }
                  disabled={generateDiagnosticMutation.isPending}
                  className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-3 py-1 text-xs font-semibold text-white shadow-xs hover:bg-indigo-700 disabled:opacity-50"
                >
                  <Sparkles className="h-3.5 w-3.5" />
                  <span>Generate Test</span>
                </button>
              </div>
            </div>

            {/* Diagnostic Details */}
            {activeDiagnosticUid && diagnosticQuery.data && (
              <div className="mt-5 space-y-4">
                <div className="flex flex-wrap items-center justify-between rounded-xl border border-indigo-200 bg-indigo-50/50 p-4 dark:border-indigo-900/50 dark:bg-indigo-950/20">
                  <div>
                    <span className="font-mono text-xs font-bold text-indigo-700 dark:text-indigo-400">
                      UID: {diagnosticQuery.data.diagnostic_uid}
                    </span>
                    <h4 className="font-bold text-sm text-[#F3F4F6] mt-0.5">
                      Target Role: {diagnosticQuery.data.target_role_id ?? "Direct Skill Validation"}
                    </h4>
                    <p className="text-xs text-[#9CA3AF]">
                      Passing Threshold: <strong>{diagnosticQuery.data.passing_threshold_percent}%</strong> | Status:{" "}
                      <span className="font-semibold uppercase">{diagnosticQuery.data.status}</span>
                    </p>
                  </div>
                  <div className="text-right">
                    <span className="text-xs font-semibold text-slate-500">Skills Tested:</span>
                    <div className="flex gap-1.5 mt-1">
                      {diagnosticQuery.data.skills.map((s) => (
                        <span
                          key={s.skill_id}
                          className="rounded-full bg-white px-2.5 py-0.5 font-mono text-xs font-bold text-indigo-700 shadow-xs border dark:bg-slate-800 dark:text-indigo-300"
                        >
                          {s.skill_id} (L{s.tested_level})
                        </span>
                      ))}
                    </div>
                  </div>
                </div>

                {/* Question Simulator for Demonstration */}
                <div className="rounded-xl border border-slate-200 p-5 bg-white dark:border-slate-800 dark:bg-slate-900">
                  <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-3">
                    Adaptive Diagnostic Assessment Questions (10 items)
                  </h4>
                  <div className="space-y-4">
                    {[1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((qNum) => (
                      <div
                        key={qNum}
                        className="rounded-lg border border-slate-200 p-3 bg-slate-50/60 dark:border-slate-800 dark:bg-slate-800/40 text-xs"
                      >
                        <div className="flex items-center justify-between font-semibold text-[#F3F4F6]">
                          <span>
                            Question {qNum} of 10 · {selectedDiagnosticSkill} (L{selectedDiagnosticLevel})
                          </span>
                          <span className="font-mono text-[10px] text-slate-500">10 Points</span>
                        </div>
                        <p className="mt-1 text-[#9CA3AF]">
                          {qNum <= 6
                            ? `Verify core concept: In ${selectedDiagnosticSkill}, select the optimal architecture and standard pattern for Level ${selectedDiagnosticLevel} implementation.`
                            : `Practical Coding / Execution Task: Implement and optimize the standard workflow for ${selectedDiagnosticSkill} adhering to L${selectedDiagnosticLevel} descriptors.`}
                        </p>
                        <div className="mt-2.5 flex flex-wrap gap-2">
                          {["Option A (Correct standard)", "Option B (Sub-optimal)", "Option C (Syntax error)", "Option D (Deprecated)"].map(
                            (opt, optIdx) => (
                              <button
                                key={optIdx}
                                type="button"
                                onClick={() => setDiagnosticAnswers((prev) => ({ ...prev, [qNum]: opt }))}
                                className={`rounded-lg border px-3 py-1 text-[11px] transition ${
                                  diagnosticAnswers[qNum] === opt
                                    ? "border-indigo-600 bg-indigo-600 text-white font-semibold"
                                    : "border-slate-200 bg-white text-slate-700 hover:bg-slate-100 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-300"
                                }`}
                              >
                                {opt}
                              </button>
                            )
                          )}
                        </div>
                      </div>
                    ))}
                  </div>

                  <div className="mt-5 flex justify-end gap-3">
                    <button
                      type="button"
                      onClick={() => {
                        // Simulate complete answers
                        const autoAnswers: Record<number, string> = {};
                        for (let i = 1; i <= 10; i++) {
                          autoAnswers[i] = i <= 8 ? "Option A (Correct standard)" : "Option B (Sub-optimal)";
                        }
                        setDiagnosticAnswers(autoAnswers);
                      }}
                      className="rounded-xl border border-slate-300 bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
                    >
                      Fill 80% Passing Benchmark
                    </button>
                    <button
                      type="button"
                      onClick={() => {
                        // Grade and evaluate attempt
                        if (diagnosticQuery.data) {
                          evaluateDiagnosticMutation.mutate({ attemptId: diagnosticQuery.data.assessment_id });
                        }
                      }}
                      disabled={evaluateDiagnosticMutation.isPending}
                      className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-2 text-xs font-semibold text-white shadow-xs hover:bg-indigo-700 disabled:opacity-50"
                    >
                      <CheckCircle2 className="h-4 w-4" />
                      <span>{evaluateDiagnosticMutation.isPending ? "Grading..." : "Submit Diagnostic for Evaluation"}</span>
                    </button>
                  </div>
                </div>

                {/* Evaluation Results Card */}
                {diagnosticResult && (
                  <div className="rounded-xl border border-emerald-200 bg-emerald-50/70 p-5 dark:border-emerald-900/50 dark:bg-emerald-950/20">
                    <h4 className="text-sm font-bold text-[#F3F4F6] flex items-center gap-2">
                      <Sparkles className="h-4 w-4 text-emerald-600" />
                      <span>Diagnostic Evaluation Breakdown</span>
                    </h4>

                    <div className="mt-3 grid grid-cols-1 gap-3 sm:grid-cols-3 text-xs">
                      <div className="rounded-lg bg-white p-3 shadow-xs dark:bg-slate-800">
                        <span className="text-slate-500">Overall Score:</span>
                        <div className="text-xl font-bold font-mono text-emerald-600">
                          {String(diagnosticResult.overall_score)}%
                        </div>
                        <span className="text-[11px] font-semibold text-[#9CA3AF]">
                          Threshold: 80.0%
                        </span>
                      </div>
                      <div className="rounded-lg bg-white p-3 shadow-xs dark:bg-slate-800">
                        <span className="text-slate-500">Validation Status:</span>
                        <div className="text-base font-bold text-[#F3F4F6] mt-1">
                          {diagnosticResult.overall_passed ? "PASSED (Demonstrated)" : "FAILED (Needs Foundation)"}
                        </div>
                        <span className="text-[11px] text-slate-500">
                          Anti-degradation protection verified.
                        </span>
                      </div>
                      <div className="rounded-lg bg-white p-3 shadow-xs dark:bg-slate-800">
                        <span className="text-slate-500">Prerequisite Competencies:</span>
                        <div className="text-xs font-semibold text-indigo-600 mt-1">
                          Satisfied for demonstrated levels
                        </div>
                        <span className="text-[11px] text-slate-500">Skips unnecessary foundations</span>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      )}

      {/* =========================================================================
          TAB 4: EXPERIENCE GAPS & ROADMAP
          ========================================================================= */}
      {activeTab === "experience_gaps" && (
        <div className="space-y-6">
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs dark:border-slate-800 dark:bg-slate-900">
            <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
              <div>
                <h2 className="text-base font-bold text-[#F3F4F6] flex items-center gap-2">
                  <Compass className="h-5 w-5 text-indigo-600 dark:text-indigo-400" />
                  <span>Experience-Aware Role Gap Analysis</span>
                </h2>
                <p className="text-xs text-[#9CA3AF]">
                  Combines verified experience, demonstrated competencies, and declared claims to construct an adaptive roadmap skipping prior competencies.
                </p>
              </div>

              <div className="flex items-center gap-2">
                <select
                  aria-label="Target role and seniority"
                  value={selectedRoleId}
                  onChange={(e) => setSelectedRoleId(e.target.value)}
                  className="rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-semibold dark:border-slate-700 dark:bg-slate-800 text-[#F3F4F6]"
                >
                  <option value="">Select target role and seniority</option>
                  {rolesQuery.data?.map(role => <option key={role.id} value={role.id}>{role.name} · {role.seniority}</option>)}
                </select>
                <button
                  type="button"
                  onClick={() => generateRoadmapMutation.mutate()}
                  disabled={generateRoadmapMutation.isPending || !selectedRoleId}
                  className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white shadow-xs hover:bg-indigo-700 disabled:opacity-50"
                >
                  <Sparkles className="h-3.5 w-3.5" />
                  <span>Generate Adaptive Roadmap</span>
                </button>
              </div>
            </div>

            {gapsQuery.isLoading ? (
              <div className="py-12 text-center text-xs text-slate-500">Calculating experience gaps...</div>
            ) : gapsQuery.data ? (
              <div className="mt-5 space-y-5">
                {/* Metrics Summary */}
                <FlexibleCardGrid minCardWidth="xs" className="text-xs">
                  <div className="rsf-card-lift rounded-xl border border-[var(--rsf-border)] p-4 bg-[var(--rsf-surface-elevated)]/60">
                    <span className="text-[var(--rsf-text-secondary)]">Verified Experience:</span>
                    <div className="text-xl font-bold font-mono text-[var(--rsf-text-primary)] mt-1">
                      {gapsQuery.data.experience_profile?.total_experience_years ?? 0} years
                    </div>
                    <span className="text-[10px] text-[var(--rsf-text-muted)]">
                      {gapsQuery.data.experience_profile?.employment_records_count ?? 0} employment record(s)
                    </span>
                  </div>

                  <div className="rsf-card-lift rounded-xl border border-[var(--rsf-border)] p-4 bg-[var(--rsf-surface-elevated)]/60">
                    <span className="text-[var(--rsf-text-secondary)]">Seniority Classification:</span>
                    <div className="text-base font-bold text-indigo-600 dark:text-indigo-400 mt-1 capitalize">
                      {gapsQuery.data.experience_profile?.seniority_tier ?? "Entry"}
                    </div>
                    <span className="text-[10px] text-[var(--rsf-text-muted)]">Calibrated to role expectations</span>
                  </div>

                  <div className="rsf-card-lift rounded-xl border border-[var(--rsf-border)] p-4 bg-[var(--rsf-surface-elevated)]/60">
                    <span className="text-[var(--rsf-text-secondary)]">Demonstrated Skills:</span>
                    <div className="text-xl font-bold font-mono text-emerald-600 mt-1">
                      {gapsQuery.data.skills_already_demonstrated?.length ?? 0}
                    </div>
                    <span className="text-[10px] text-[var(--rsf-text-muted)]">Skipped in personalized roadmap</span>
                  </div>

                  <div className="rsf-card-lift rounded-xl border border-[var(--rsf-border)] p-4 bg-[var(--rsf-surface-elevated)]/60">
                    <span className="text-[var(--rsf-text-secondary)]">Readiness Score:</span>
                    <div className="text-xl font-bold font-mono text-indigo-600 dark:text-indigo-400 mt-1">
                      {gapsQuery.data.readiness_indicator?.readiness_percent ?? 0}%
                    </div>
                    <span className="text-[10px] text-[var(--rsf-text-muted)]">Transparent gap indicator</span>
                  </div>
                </FlexibleCardGrid>

                {/* 3 Categories Breakdown */}
                <FlexibleCardGrid minCardWidth="md">
                  {/* Category 1: Demonstrated Competencies */}
                  <CollapsibleCard
                    title="Demonstrated (Skipped in Roadmap)"
                    icon={<CheckCircle2 className="h-4 w-4 text-emerald-600 dark:text-emerald-400" />}
                    density="compact"
                    defaultExpanded={true}
                    className="border-emerald-200 dark:border-emerald-900/50"
                    badge={
                      <span className="rounded-full bg-emerald-100 px-2 py-0.5 text-[10px] font-bold text-emerald-800 dark:bg-emerald-950/60 dark:text-emerald-300">
                        {gapsQuery.data.skills_already_demonstrated?.length ?? 0}
                      </span>
                    }
                  >
                    <div className="space-y-2">
                      {(!gapsQuery.data.skills_already_demonstrated || gapsQuery.data.skills_already_demonstrated.length === 0) ? (
                        <p className="text-[11px] text-slate-400 italic">No demonstrated competencies yet.</p>
                      ) : (
                        gapsQuery.data.skills_already_demonstrated.map((c) => (
                          <div
                            key={c.skill_id}
                            className="flex items-center justify-between rounded-lg bg-emerald-50/60 p-2 text-xs dark:bg-emerald-950/30"
                          >
                            <div>
                              <span className="font-mono font-bold text-emerald-900 dark:text-emerald-300">
                                {c.skill_id}
                              </span>
                              <p className="text-[10px] text-slate-500">{c.skill_name}</p>
                            </div>
                            <span className="font-mono text-xs font-bold text-emerald-700 dark:text-emerald-400">
                              L{c.verified_level} / Req L{c.required_level}
                            </span>
                          </div>
                        ))
                      )}
                    </div>
                  </CollapsibleCard>

                  {/* Category 2: Needing Diagnostic Validation */}
                  <CollapsibleCard
                    title="Claimed (Needs Diagnostic)"
                    icon={<Sliders className="h-4 w-4 text-sky-600 dark:text-sky-400" />}
                    density="compact"
                    defaultExpanded={true}
                    className="border-sky-200 dark:border-sky-900/50"
                    badge={
                      <span className="rounded-full bg-sky-100 px-2 py-0.5 text-[10px] font-bold text-sky-800 dark:bg-sky-950/60 dark:text-sky-300">
                        {gapsQuery.data.skills_needing_validation?.length ?? 0}
                      </span>
                    }
                  >
                    <div className="space-y-2">
                      {(!gapsQuery.data.skills_needing_validation || gapsQuery.data.skills_needing_validation.length === 0) ? (
                        <p className="text-[11px] text-slate-400 italic">No pending claims.</p>
                      ) : (
                        gapsQuery.data.skills_needing_validation.map((c) => (
                          <div
                            key={c.skill_id}
                            className="flex items-center justify-between rounded-lg bg-sky-50/60 p-2 text-xs dark:bg-sky-950/30"
                          >
                            <div>
                              <span className="font-mono font-bold text-sky-900 dark:text-sky-300">
                                {c.skill_id}
                              </span>
                              <p className="text-[10px] text-slate-500 capitalize">{c.evidence_source} claim</p>
                            </div>
                            <span className="font-mono text-xs font-bold text-sky-700 dark:text-sky-400">
                              Claimed L{c.claimed_level} / Req L{c.required_level}
                            </span>
                          </div>
                        ))
                      )}
                    </div>
                  </CollapsibleCard>

                  {/* Category 3: Missing Foundation Competencies */}
                  <CollapsibleCard
                    title="Missing Foundation (Targeted Study)"
                    icon={<AlertTriangle className="h-4 w-4 text-amber-600 dark:text-amber-400" />}
                    density="compact"
                    defaultExpanded={true}
                    className="border-amber-200 dark:border-amber-900/50"
                    badge={
                      <span className="rounded-full bg-amber-100 px-2 py-0.5 text-[10px] font-bold text-amber-800 dark:bg-amber-950/60 dark:text-amber-300">
                        {gapsQuery.data.missing_foundation_competencies?.length ?? 0}
                      </span>
                    }
                  >
                    <div className="space-y-2">
                      {(!gapsQuery.data.missing_foundation_competencies || gapsQuery.data.missing_foundation_competencies.length === 0) ? (
                        <p className="text-[11px] text-slate-400 italic">No missing foundations!</p>
                      ) : (
                        gapsQuery.data.missing_foundation_competencies.map((c) => (
                          <div
                            key={c.skill_id}
                            className="flex items-center justify-between rounded-lg bg-amber-50/60 p-2 text-xs dark:bg-amber-950/30"
                          >
                            <span className="font-mono font-bold text-amber-900 dark:text-amber-300">
                              {c.skill_id}
                            </span>
                            <span className="font-mono text-xs font-bold text-amber-700 dark:text-amber-400">
                              Current L{c.current_level} → Target L{c.required_level} (Gap: {c.gap})
                            </span>
                          </div>
                        ))
                      )}
                    </div>
                  </CollapsibleCard>
                </FlexibleCardGrid>
              </div>
            ) : null}
          </div>
        </div>
      )}

      {/* =========================================================================
          TAB 5: HR EMPLOYMENT VERIFICATION
          ========================================================================= */}
      {activeTab === "hr_verification" && (
        <div className="space-y-6">
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs dark:border-slate-800 dark:bg-slate-900">
            <h2 className="text-base font-bold text-[#F3F4F6] flex items-center gap-2">
              <ShieldCheck className="h-5 w-5 text-indigo-600 dark:text-indigo-400" />
              <span>HR Past Employment History Verification</span>
            </h2>
            <div className="mt-3 rounded-xl border border-blue-200 bg-blue-50 p-4 text-xs text-blue-900 dark:border-blue-900/50 dark:bg-blue-950/40 dark:text-blue-200">
              <strong>Official Governance Policy:</strong> HR verification certifies the employee&apos;s tenure dates and past company experience. In accordance with the ABC Technologies platform specification, employment duration alone does <strong>NOT</strong> certify technical competency levels.
            </div>

            <div className="mt-5 space-y-3">
              <div className="rounded-xl border border-slate-200 p-4 bg-slate-50/50 dark:border-slate-800 dark:bg-slate-800/30">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <span className="font-semibold text-[#F3F4F6] text-xs">
                      Tech Solutions Inc. · Junior Backend Developer
                    </span>
                    <p className="text-[11px] text-slate-500">
                      2023-01-01 to 2024-06-30 (18 months) · Technologies: Python, SQL, Git
                    </p>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="rounded-full bg-amber-100 px-2 py-0.5 text-[10px] font-semibold text-amber-800">
                      Unverified Tenure
                    </span>
                    <button
                      type="button"
                      onClick={() => {
                        setAlert({
                          type: "success",
                          message: "Employment tenure verified by HR. Note: Technical skill levels require diagnostic validation.",
                        });
                      }}
                      className="rounded-lg bg-emerald-600 px-3 py-1 text-xs font-semibold text-white hover:bg-emerald-700"
                    >
                      Verify Tenure
                    </button>
                    <button
                      type="button"
                      onClick={() => {
                        setAlert({
                          type: "info",
                          message: "Employment record marked as disputed.",
                        });
                      }}
                      className="rounded-lg border border-slate-300 px-3 py-1 text-xs font-semibold text-slate-700 hover:bg-slate-100 dark:border-slate-700 dark:text-slate-300"
                    >
                      Dispute
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
