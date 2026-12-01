"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { getAuthToken } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { StatusBadge } from "@/components/ui/StatusBadge";

interface ExtractedSkill {
  canonical_id: string;
  name: string;
  raw_mentions: string[];
  evidence?: string;
  evidence_records?: Array<{ filename: string; snippet: string }>;
  verified: boolean;
}

interface CVExtractionData {
  personal_info: { full_name: string; email: string; phone: string; location: string };
  summary: string;
  education: Array<{ entry: string; evidence?: string }>;
  skills: ExtractedSkill[];
  previous_job_titles: string[];
  employment_history: Array<{ title: string; company: string; duration: string; responsibilities: string[] }>;
  years_of_experience: number;
  projects: Array<{ entry: string }>;
  internships: Array<{ entry: string }>;
  certifications: Array<{ entry: string }>;
  achievements: Array<{ entry: string }>;
  portfolio_links: string[];
}

interface RecommendedRole {
  role_id: string;
  role_name: string;
  technology_specific_title: string;
  seniority: string;
  compatibility_score: number;
  market_attractiveness_score: number;
  explanation: string;
  matching_skills: string[];
  missing_skills: string[];
  market_trends: {
    demand_level: string;
    evidence_status: string;
    recent_job_posting_evidence: string | null;
    trending_skills: string[];
    mandatory_skills: string[];
    preferred_skills: string[];
    experience_requirements: string;
    data_freshness: string;
    future_outlook: string;
  };
  journey_links: {
    view_role_framework: string;
    view_skill_gaps: string;
    explore_career_path: string;
    fulfil_my_gap: string;
    create_tailored_cv: string;
    explore_career_opportunities: string;
  };
}

export default function CareerIntelligencePage() {
  const { user } = useAuth();
  const [consent, setConsent] = useState(true);
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [extractionId, setExtractionId] = useState<string | null>(null);
  const [extractionStatus, setExtractionStatus] = useState<string>("");
  const [deduplicatedNotice, setDeduplicatedNotice] = useState(false);
  const [extracted, setExtracted] = useState<CVExtractionData | null>(null);
  const [canonicalSkills, setCanonicalSkills] = useState<ExtractedSkill[]>([]);

  const [manualSkills, setManualSkills] = useState("Python, SQL, React");
  const [yearsExp, setYearsExp] = useState("0");
  const [isFresher, setIsFresher] = useState(true);
  const [preferences, setPreferences] = useState("");
  const [recommendations, setRecommendations] = useState<RecommendedRole[]>([]);
  const [currentTargetName, setCurrentTargetName] = useState<string | null>(null);
  const [statusMessage, setStatusMessage] = useState("");
  const [errorMessage, setErrorMessage] = useState("");

  const authHeaders = (json = true): HeadersInit => {
    const token = getAuthToken();
    const h: Record<string, string> = {};
    if (token) h.Authorization = `Bearer ${token}`;
    if (json) h["Content-Type"] = "application/json";
    return h;
  };

  const loadRecommendations = React.useCallback(async (
    skillsList: string[],
    yoe: number,
    prevTitles: string[],
    fresherFlag: boolean,
    prefs: string[]
  ) => {
    setErrorMessage("");
    const token = getAuthToken();
    const h: Record<string, string> = { "Content-Type": "application/json" };
    if (token) h.Authorization = `Bearer ${token}`;
    const res = await fetch("/api/career-studio/roles/recommend", {
      method: "POST",
      headers: h,
      body: JSON.stringify({
        candidate_skills: skillsList,
        years_of_experience: yoe,
        previous_titles: prevTitles,
        career_preferences: prefs,
        is_fresher: fresherFlag,
        limit: 8,
      }),
    });
    if (res.ok) {
      const data = await res.json();
      setRecommendations(data.recommendations || []);
      setCurrentTargetName(data.current_target_role_name || null);
    }
  }, []);

  useEffect(() => {
    if (!user) return;
    const init = async () => {
      try {
        const token = getAuthToken();
        const h: Record<string, string> = {};
        if (token) h.Authorization = `Bearer ${token}`;
        const [extRes, skillRes] = await Promise.all([
          fetch("/api/career-studio/cv/extractions", { headers: h }),
          fetch("/api/career-studio/cv/skills", { headers: h }),
        ]);
        if (skillRes.ok) {
          const sData = await skillRes.json();
          setCanonicalSkills(sData.skills || []);
        }
        if (extRes.ok) {
          const list = await extRes.json();
          if (list.length > 0) {
            const latest = list[0];
            setExtractionId(latest.id);
            setExtractionStatus(latest.status);
            setExtracted(latest.extracted_json);
            const sNames = (latest.extracted_json?.skills || []).map((s: ExtractedSkill) => s.name);
            const yoe = latest.extracted_json?.years_of_experience ?? 0;
            setYearsExp(String(yoe));
            setIsFresher(yoe < 1);
            await loadRecommendations(sNames, yoe, latest.extracted_json?.previous_job_titles || [], yoe < 1, []);
            return;
          }
        }
        await loadRecommendations(["Python", "SQL", "React"], 0, [], true, []);
      } catch {
        // ignore initial load errors
      }
    };
    void init();
  }, [user, loadRecommendations]);

  const handleUploadCV = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) {
      setErrorMessage("Please select a PDF or DOCX CV file.");
      return;
    }
    if (!consent) {
      setErrorMessage("Consent to local CV processing is required.");
      return;
    }
    setUploading(true);
    setErrorMessage("");
    setStatusMessage("");
    try {
      const form = new FormData();
      form.append("file", file);
      form.append("consent", String(consent));
      const res = await fetch("/api/career-studio/cv/extract", {
        method: "POST",
        headers: authHeaders(false),
        body: form,
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: "CV extraction failed" }));
        throw new Error(err.detail || "CV extraction failed");
      }
      const data = await res.json();
      setExtractionId(data.id);
      setExtractionStatus(data.status);
      setDeduplicatedNotice(Boolean(data.deduplicated));
      setExtracted(data.extracted_json);
      setCanonicalSkills(data.canonical_skills || []);
      const sNames = (data.extracted_json?.skills || []).map((s: ExtractedSkill) => s.name);
      const yoe = data.extracted_json?.years_of_experience ?? 0;
      setYearsExp(String(yoe));
      setIsFresher(yoe < 1);
      setStatusMessage(
        data.deduplicated
          ? "Duplicate CV detected — reused existing extraction without creating duplicate records."
          : "CV extracted for review. Claims remain unverified until confirmed or assessed."
      );
      await loadRecommendations(sNames, yoe, data.extracted_json?.previous_job_titles || [], yoe < 1, []);
    } catch (err) {
      setErrorMessage(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setUploading(false);
    }
  };

  const handleConfirmExtraction = async () => {
    if (!extractionId || !extracted) return;
    const res = await fetch(`/api/career-studio/cv/extractions/${extractionId}`, {
      method: "PUT",
      headers: authHeaders(true),
      body: JSON.stringify({ extracted_json: extracted, status: "confirmed" }),
    });
    if (res.ok) {
      const data = await res.json();
      setExtractionStatus(data.status);
      setCanonicalSkills(data.canonical_skills || []);
      setStatusMessage("Extracted CV profile confirmed and saved.");
      const sNames = (extracted.skills || []).map((s) => s.name);
      await loadRecommendations(sNames, extracted.years_of_experience, extracted.previous_job_titles || [], extracted.years_of_experience < 1, []);
    }
  };

  const handleConfirmTargetRole = async (roleId: string, roleName: string, confirmSwitch: boolean) => {
    const res = await fetch("/api/career-studio/roles/confirm-target", {
      method: "POST",
      headers: authHeaders(true),
      body: JSON.stringify({ role_id: roleId, confirm_switch: confirmSwitch }),
    });
    if (res.ok) {
      const data = await res.json();
      if (data.switched) {
        setCurrentTargetName(data.target_role_name);
        setStatusMessage(`Target role updated to ${roleName}.`);
      } else {
        setStatusMessage(data.message || "Retained existing career target.");
      }
    }
  };

  return (
    <div className="max-w-7xl mx-auto p-6 space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Career Intelligence &amp; Role Matching</h1>
          <p className="text-sm text-muted-foreground">
            Extract &amp; review your CV, explore market-grounded role recommendations, and launch targeted learning or Resume Studio.
          </p>
        </div>
        <div className="flex items-center gap-2">
          {currentTargetName && <StatusBadge status="info" label={`Target: ${currentTargetName}`} />}
          <Link href="/resume-studio">
            <Button variant="outline">Open Resume Studio</Button>
          </Link>
        </div>
      </div>

      {statusMessage && (
        <div className="rounded-lg border border-emerald-300 bg-emerald-50/70 px-4 py-2.5 text-sm text-emerald-900 dark:border-emerald-800 dark:bg-emerald-950/30 dark:text-emerald-200">
          {statusMessage}
        </div>
      )}
      {errorMessage && (
        <div role="alert" className="rounded-lg border border-rose-300 bg-rose-50/70 px-4 py-2.5 text-sm text-rose-900 dark:border-rose-800 dark:bg-rose-950/30 dark:text-rose-200">
          {errorMessage}
        </div>
      )}

      {/* Step 1: Upload CV or Enter Profile Baseline */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card className="p-5 space-y-4">
          <h2 className="text-lg font-semibold">1. Upload Existing CV (Optional)</h2>
          <form onSubmit={handleUploadCV} className="space-y-3">
            <input
              type="file"
              accept=".pdf,.docx"
              aria-label="Upload CV PDF or DOCX"
              onChange={(e) => setFile(e.target.files?.[0] || null)}
              className="block w-full text-sm"
            />
            <label className="flex items-center gap-2 text-xs">
              <input type="checkbox" checked={consent} onChange={(e) => setConsent(e.target.checked)} />
              <span>I consent to local RSF CV parsing (resume claims are never treated as validated competencies).</span>
            </label>
            <Button type="submit" disabled={uploading}>
              {uploading ? "Extracting CV..." : "Extract & Deduplicate CV"}
            </Button>
          </form>

          {extracted && (
            <div className="border-t pt-4 space-y-3 text-sm">
              <div className="flex items-center justify-between">
                <span className="font-semibold">Review Extracted Details</span>
                <StatusBadge status={extractionStatus === "confirmed" ? "success" : "warning"} label={deduplicatedNotice ? `${extractionStatus} (deduplicated)` : extractionStatus} />
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                <Input
                  label="Full Name"
                  value={extracted.personal_info.full_name}
                  onChange={(e: React.ChangeEvent<HTMLInputElement>) =>
                    setExtracted({ ...extracted, personal_info: { ...extracted.personal_info, full_name: e.target.value } })
                  }
                />
                <Input
                  label="Email"
                  value={extracted.personal_info.email}
                  onChange={(e: React.ChangeEvent<HTMLInputElement>) =>
                    setExtracted({ ...extracted, personal_info: { ...extracted.personal_info, email: e.target.value } })
                  }
                />
              </div>
              <div>
                <div className="text-xs font-semibold mb-1">Deduplicated Canonical Skills ({canonicalSkills.length || extracted.skills.length})</div>
                <div className="flex flex-wrap gap-1.5">
                  {(canonicalSkills.length ? canonicalSkills : extracted.skills).map((sk) => (
                    <span
                      key={sk.canonical_id}
                      title={sk.evidence_records?.map((e) => `${e.filename}: ${e.snippet}`).join(" | ") || sk.evidence}
                      className="inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-xs"
                    >
                      {sk.name}
                      {sk.evidence_records && sk.evidence_records.length > 1 && (
                        <span className="text-[10px] opacity-70">({sk.evidence_records.length} evidence)</span>
                      )}
                    </span>
                  ))}
                </div>
              </div>
              <div className="flex items-center gap-2">
                <Button onClick={handleConfirmExtraction}>Confirm Extracted Profile</Button>
                {extractionId && (
                  <Link href={`/resume-studio?extractionId=${encodeURIComponent(extractionId)}`}>
                    <Button variant="outline">Auto-fill Resume Studio from CV</Button>
                  </Link>
                )}
              </div>
            </div>
          )}
        </Card>

        <Card className="p-5 space-y-4">
          <h2 className="text-lg font-semibold">2. Career Baseline &amp; Preferences (No CV Required)</h2>
          <div className="flex items-center gap-2">
            <Button variant={isFresher ? "primary" : "outline"} onClick={() => setIsFresher(true)}>Fresher</Button>
            <Button variant={!isFresher ? "primary" : "outline"} onClick={() => setIsFresher(false)}>Experienced</Button>
          </div>
          <Input
            label="Skills (comma-separated)"
            value={manualSkills}
            onChange={(e: React.ChangeEvent<HTMLInputElement>) => setManualSkills(e.target.value)}
          />
          <div className="grid grid-cols-2 gap-3">
            <Input
              label="Years of Experience"
              type="number"
              value={yearsExp}
              onChange={(e: React.ChangeEvent<HTMLInputElement>) => setYearsExp(e.target.value)}
            />
            <Input
              label="Career Preferences (optional)"
              placeholder="e.g. Backend, Data, Cloud"
              value={preferences}
              onChange={(e: React.ChangeEvent<HTMLInputElement>) => setPreferences(e.target.value)}
            />
          </div>
          <Button
            onClick={() =>
              void loadRecommendations(
                manualSkills.split(",").map((s) => s.trim()).filter(Boolean),
                Number(yearsExp) || 0,
                extracted?.previous_job_titles || [],
                isFresher,
                preferences.split(",").map((s) => s.trim()).filter(Boolean)
              )
            }
          >
            Refresh Role Recommendations
          </Button>
        </Card>
      </div>

      {/* Step 3: Intelligent Role Recommendations & Market Trends */}
      <div className="space-y-4">
        <h2 className="text-lg font-semibold">3. Recommended Roles &amp; Market Evidence</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {recommendations.map((rec) => (
            <Card key={rec.role_id} className="p-5 space-y-3">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <h3 className="text-base font-bold">{rec.technology_specific_title}</h3>
                  <p className="text-xs text-muted-foreground">Seniority: {rec.seniority}</p>
                </div>
                <div className="text-right text-xs space-y-1">
                  <div className="font-semibold">Compatibility: {rec.compatibility_score}%</div>
                  <div className="text-muted-foreground">Market Attractiveness: {rec.market_attractiveness_score}%</div>
                </div>
              </div>

              <p className="text-xs leading-relaxed">{rec.explanation}</p>

              <div className="grid grid-cols-2 gap-2 text-xs">
                <div>
                  <span className="font-semibold">Matched Skills: </span>
                  <span>{rec.matching_skills.join(", ") || "None yet"}</span>
                </div>
                <div>
                  <span className="font-semibold">Missing Skills: </span>
                  <span>{rec.missing_skills.join(", ") || "None"}</span>
                </div>
              </div>

              <div className="rounded-lg border p-3 text-xs space-y-1 bg-muted/20">
                <div className="flex items-center justify-between font-semibold">
                  <span>Market Intelligence</span>
                  <span>{rec.market_trends.evidence_status}</span>
                </div>
                <div>Demand: {rec.market_trends.demand_level}</div>
                <div>Experience Required: {rec.market_trends.experience_requirements}</div>
                <div>Mandatory: {rec.market_trends.mandatory_skills.join(", ") || "—"}</div>
                <div>Outlook: {rec.market_trends.future_outlook}</div>
              </div>

              <div className="flex flex-wrap gap-2 pt-1">
                <Button variant="outline" onClick={() => handleConfirmTargetRole(rec.role_id, rec.role_name, true)}>
                  Set as Target Role
                </Button>
                <Button variant="outline" onClick={() => handleConfirmTargetRole(rec.role_id, rec.role_name, false)}>
                  Retain Existing Target
                </Button>
              </div>

              <div className="flex flex-wrap gap-2 pt-2 border-t text-xs">
                <Link href={rec.journey_links.view_role_framework} className="underline font-medium">View Framework</Link>
                <Link href={rec.journey_links.view_skill_gaps} className="underline font-medium">View Skill Gaps</Link>
                <Link href={rec.journey_links.explore_career_path} className="underline font-medium">Explore Career Path</Link>
                <Link href={rec.journey_links.fulfil_my_gap} className="rounded bg-indigo-600 px-2.5 py-1 font-semibold text-white">
                  Fulfil My Gap
                </Link>
                <Link href={rec.journey_links.create_tailored_cv} className="rounded border px-2.5 py-1 font-semibold">
                  Create Tailored CV
                </Link>
                <Link href={rec.journey_links.explore_career_opportunities} className="underline font-medium">Explore Opportunities</Link>
              </div>
            </Card>
          ))}
        </div>
      </div>
    </div>
  );
}
