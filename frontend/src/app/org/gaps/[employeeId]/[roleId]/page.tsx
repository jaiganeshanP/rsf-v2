"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useState, type FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api, type LearningPlanDetailsOut, type AdaptiveGapItemOut } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { ProficiencyBadgeTooltip } from "@/components/ProficiencyBadgeTooltip";
import { SkillCompetenciesModal } from "@/components/SkillCompetenciesModal";
import {
  BookOpen,
  Compass,
  CheckCircle2,
  Sparkles,
  ArrowRight,
  Briefcase,
} from "lucide-react";

export default function EmployeeGapPage() {
  const params = useParams<{ employeeId: string; roleId: string }>();
  const employeeId = params?.employeeId || "";
  const roleId = params?.roleId || "";
  const { user, hasPermission } = useAuth();
  const queryClient = useQueryClient();

  const [selectedSkillId, setSelectedSkillId] = useState<string | null>(null);
  const [formSkillId, setFormSkillId] = useState("");
  const [formLevel, setFormLevel] = useState(3);
  const [formProvenance, setFormProvenance] = useState<
    "Validated" | "Manager assessed" | "Self-assessed" | "Unknown"
  >(hasPermission("assessment:validate") ? "Validated" : "Self-assessed");
  const [formAssessor, setFormAssessor] = useState("");
  const [formEvidence, setFormEvidence] = useState("");
  const [formMsg, setFormMsg] = useState<string | null>(null);

  const gapsQuery = useQuery({
    queryKey: ["org-gaps", employeeId, roleId],
    queryFn: () => api.org.getEmployeeGaps(employeeId, roleId),
    enabled: Boolean(user && employeeId && roleId),
  });

  const historyQuery = useQuery({
    queryKey: ["org-assessment-history", employeeId, selectedSkillId],
    queryFn: () => api.org.getAssessmentHistory(employeeId, selectedSkillId ?? ""),
    enabled: Boolean(user && employeeId && selectedSkillId),
  });

  const readinessQuery = useQuery({
    queryKey: ["org-readiness", employeeId, roleId],
    queryFn: () => api.org.getCareerReadiness(employeeId, roleId),
    enabled: Boolean(user && employeeId && roleId),
  });

  const [dailyMins, setDailyMins] = useState(30);
  const [activePlan, setActivePlan] = useState<LearningPlanDetailsOut | null>(null);
  const [competencySkill, setCompetencySkill] = useState<{
    id: string;
    name: string;
    current: number | null;
    required: number;
  } | null>(null);
  const [hideCompletedRoadmap, setHideCompletedRoadmap] = useState<boolean>(false);

  // Load existing roadmap for this employee and role if available
  useQuery({
    queryKey: ["learning-roadmaps", employeeId, roleId, hideCompletedRoadmap],
    queryFn: async () => {
      try {
        const list = await api.learning.listRoadmaps(employeeId);
        const match =
          list.find((p) => p.target_role_id === roleId && p.is_active_primary) ||
          list.find((p) => p.target_role_id === roleId);
        if (match) {
          const details = await api.learning.getRoadmap(match.id, hideCompletedRoadmap);
          setActivePlan(details);
          return details;
        }
      } catch {
        // Silently continue if no roadmap exists yet
      }
      return null;
    },
    enabled: Boolean(user && employeeId && roleId),
  });

  const roadmapMutation = useMutation({
    mutationFn: () =>
      api.learning.generateRoadmap({
        target_role_id: roleId,
        employee_id: employeeId,
        daily_commitment_minutes: dailyMins,
      }),
    onSuccess: (resData) => {
      setActivePlan(resData);
      void queryClient.invalidateQueries({ queryKey: ["learning-roadmaps", employeeId] });
    },
  });

  const createMutation = useMutation({
    mutationFn: api.org.createAssessment,
    onSuccess: () => {
      setFormMsg("Assessment recorded.");
      setFormEvidence("");
      void queryClient.invalidateQueries({ queryKey: ["org-gaps", employeeId, roleId] });
      if (selectedSkillId) {
        void queryClient.invalidateQueries({
          queryKey: ["org-assessment-history", employeeId, selectedSkillId],
        });
      }
    },
    onError: (err) => {
      setFormMsg(err instanceof Error ? err.message : "Failed to record assessment");
    },
  });

  if (!user) {
    return (
      <div className="rounded-xl border border-slate-200 bg-white p-8 text-center text-sm">
        <p className="text-slate-700">Sign in to view employee skill gap analysis.</p>
        <Link
          href="/login"
          className="mt-3 inline-block rounded-lg bg-indigo-600 px-4 py-2 font-semibold text-white"
        >
          Sign in
        </Link>
      </div>
    );
  }

  if (gapsQuery.isLoading) {
    return <p className="text-sm text-slate-600">Loading gap analysis…</p>;
  }

  if (gapsQuery.isError || !gapsQuery.data) {
    return (
      <div role="alert" className="rounded-xl border border-red-200 bg-red-50 p-6 text-sm text-red-900">
        {gapsQuery.error instanceof Error ? gapsQuery.error.message : "Unable to load gap analysis"}
      </div>
    );
  }

  const data = gapsQuery.data;
  const canValidate = hasPermission("assessment:validate");

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    const targetSkill = formSkillId || data.items[0]?.skill_id;
    if (!targetSkill) return;
    createMutation.mutate({
      employee_id: data.employee.employee_id,
      skill_id: targetSkill,
      assessed_level: formLevel,
      provenance: canValidate ? formProvenance : "Self-assessed",
      assessor_name: formAssessor.trim() || null,
      evidence: formEvidence.trim() || null,
      source_system: "manual",
    });
  };

  return (
    <div className="space-y-6">
      <div>
        <Link href="/org" className="text-xs font-medium text-indigo-700 hover:underline">
          ← Back to Organization Portal
        </Link>
      </div>

      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <span className="rounded bg-slate-100 px-2 py-0.5 font-mono text-xs font-semibold text-slate-700">
                {data.employee.employee_id}
              </span>
              {data.employee.is_synthetic_demo && (
                <span className="rounded-full border border-amber-300 bg-amber-50 px-2.5 py-0.5 text-xs font-semibold text-amber-900">
                  Demo data
                </span>
              )}
              <span className="rounded-full bg-slate-100 px-2.5 py-0.5 text-xs text-slate-700">
                {data.archived_excluded_count} archived skill(s) excluded
              </span>
            </div>
            <h1 className="mt-2 text-2xl font-bold text-slate-900">
              {data.employee.full_name} vs {data.role.job_title} ({data.role.role_id})
            </h1>
            <p className="mt-1 text-sm text-slate-600">
              {data.role.company_name} · {data.role.department_name}
            </p>
          </div>

          <div className="flex flex-col items-end gap-2">
            <span className="rounded-lg border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs font-semibold text-slate-900">
              Status: {data.summary.role_match_status}
            </span>
            <Link
              href={`/mobility?tab=matching&employee_id=${encodeURIComponent(data.employee.employee_id)}&return_to=${encodeURIComponent(`/org/gaps/${data.employee.employee_id}/${data.role.role_id}`)}`}
              className="inline-flex items-center gap-1.5 rounded-lg bg-emerald-600 px-3 py-1.5 text-xs font-semibold text-white shadow-sm hover:bg-emerald-700 transition"
            >
              <Briefcase className="h-3.5 w-3.5" />
              <span>Match Internal Vacancies</span>
            </Link>
          </div>
        </div>

        <dl className="mt-5 grid grid-cols-2 gap-4 border-t border-slate-100 pt-4 text-xs sm:grid-cols-4">
          <div>
            <dt className="text-slate-500">Assessment Coverage</dt>
            <dd className="text-xl font-bold text-slate-900">
              {data.summary.assessment_coverage_percent}%
            </dd>
            <dd className="text-slate-500">
              {data.summary.assessed_skills_count} / {data.summary.total_required_skills} assessed
            </dd>
          </div>
          <div>
            <dt className="text-slate-500">Assessed Match Rate</dt>
            <dd className="text-xl font-bold text-slate-900">
              {data.summary.assessed_match_rate_percent === null ||
              data.summary.assessed_match_rate_percent === undefined
                ? "—"
                : `${data.summary.assessed_match_rate_percent}%`}
            </dd>
            <dd className="text-slate-500">{data.summary.met_skills_count} met</dd>
          </div>
          <div>
            <dt className="text-slate-500">Demonstrated Coverage</dt>
            <dd className="text-xl font-bold text-indigo-700">
              {data.summary.demonstrated_coverage_percent}%
            </dd>
            <dd className="text-slate-500">Official meets / all required</dd>
          </div>
          <div>
            <dt className="text-slate-500">Gaps / Not Assessed</dt>
            <dd className="text-xl font-bold text-rose-700">
              {data.summary.below_requirement_count} gaps ·{" "}
              <span className="text-slate-600">{data.summary.not_assessed_count} unassessed</span>
            </dd>
          </div>
        </dl>

        <div className="mt-4 rounded-xl border border-indigo-200 bg-indigo-50/60 p-4 text-xs">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <div className="flex items-center gap-2">
                <span className="font-semibold text-indigo-900">
                  Career Planning &amp; Promotion Pathway
                </span>
                <span className="rounded bg-indigo-200/80 px-2 py-0.5 text-[10px] font-bold text-indigo-950 uppercase">
                  Growth Horizon
                </span>
              </div>
              <p className="mt-1 text-slate-600">
                To advance toward the next seniority milestone, prioritize closing the{" "}
                <strong className="text-slate-900">
                  {data.summary.below_requirement_count} active skill gaps
                </strong>{" "}
                and completing evaluations for{" "}
                <strong className="text-slate-900">
                  {data.summary.not_assessed_count} unassessed competencies
                </strong>.
              </p>
            </div>
            <div className="text-right shrink-0">
              <span className="text-[11px] text-slate-500">Promotion Readiness:</span>
              <p className="text-lg font-bold text-indigo-700">
                {data.summary.demonstrated_coverage_percent}%
              </p>
            </div>
          </div>
        </div>
      </section>

      {readinessQuery.data && (
        <section className="rounded-xl border border-indigo-200 bg-gradient-to-br from-indigo-50/70 via-white to-white p-6 shadow-sm">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <div className="flex items-center gap-2">
                <span className="text-xs font-bold uppercase tracking-wider text-indigo-700">Official Readiness Indicator</span>
                <span className={`rounded-full px-2.5 py-0.5 text-xs font-bold ${
                  readinessQuery.data.readiness_level === "Job-Ready" ? "bg-emerald-100 text-emerald-800" :
                  readinessQuery.data.readiness_level === "High Potential" ? "bg-indigo-100 text-indigo-800" :
                  readinessQuery.data.readiness_level === "Assessment Incomplete" ? "bg-rose-100 text-rose-800" :
                  "bg-amber-100 text-amber-800"
                }`}>
                  {readinessQuery.data.readiness_level}
                </span>
              </div>
              <p className="mt-1 text-sm font-semibold text-slate-900">{readinessQuery.data.recommended_action}</p>
            </div>
            <div className="text-right">
              <span className="text-xs text-slate-500">Mandatory Coverage:</span>
              <p className="text-2xl font-black text-indigo-700">{readinessQuery.data.mandatory_coverage_percent}%</p>
            </div>
          </div>
          {readinessQuery.data.unassessed_warning && (
            <div className="mt-3 rounded-lg border border-amber-200 bg-amber-50 p-3 text-xs text-amber-900">
              ⚠️ {readinessQuery.data.unassessed_warning}
            </div>
          )}
        </section>
      )}

      <section className="overflow-x-auto rounded-xl border border-slate-200 bg-white shadow-sm">
        <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
          <thead className="bg-slate-50 font-semibold text-slate-700">
            <tr>
              <th className="px-4 py-3">Skill</th>
              <th className="px-4 py-3">Required</th>
              <th className="px-4 py-3">Demonstrated Level</th>
              <th className="px-4 py-3">Status &amp; Adaptive Progression</th>
              <th className="px-4 py-3">Unverified Assessment</th>
              <th className="px-4 py-3 text-right">Competencies &amp; Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200">
            {data.items.map((item) => {
              const typedItem = item as unknown as AdaptiveGapItemOut;
              return (
                <tr key={typedItem.pixel_id} className="hover:bg-slate-50 transition-colors">
                  <td className="px-4 py-3">
                    <p className="font-semibold text-slate-900">{typedItem.skill_name}</p>
                    <p className="font-mono text-[11px] text-slate-500">
                      {typedItem.pixel_id} · {typedItem.requirement_type}
                    </p>
                  </td>
                  <td className="px-4 py-3 font-medium text-slate-900">
                    <ProficiencyBadgeTooltip
                      level={typedItem.required_level}
                      proficiencyName={typedItem.required_proficiency_name}
                      roleName={data.role.job_title}
                      skillName={typedItem.skill_name}
                      variant="pill"
                      align="left"
                    />
                  </td>
                  <td className="px-4 py-3">
                    {typedItem.status === "not_assessed" || typedItem.actual_level === null || typedItem.actual_level === undefined ? (
                      <div className="space-y-0.5">
                        <span className="inline-flex items-center gap-1 rounded border border-dashed border-slate-300 bg-slate-50 px-2 py-0.5 font-medium text-slate-600">
                          Not assessed (—)
                        </span>
                        <p className="text-[10px] text-slate-400">Never assumed L0</p>
                      </div>
                    ) : (
                      <div>
                        <ProficiencyBadgeTooltip
                          level={typedItem.actual_level}
                          proficiencyName={typedItem.actual_proficiency_name ?? undefined}
                          roleName={data.role.job_title}
                          skillName={typedItem.skill_name}
                          provenance={typedItem.official_provenance ?? undefined}
                          variant="status"
                          statusType={
                            typedItem.status === "meets_requirement" || typedItem.status === "exceeds_requirement"
                              ? "meets"
                              : "gap"
                          }
                          align="left"
                        />
                        <p className="mt-0.5 text-[11px] text-slate-500">
                          {typedItem.official_provenance} · {typedItem.official_assessed_on}
                        </p>
                      </div>
                    )}
                  </td>
                  <td className="px-4 py-3">
                    {typedItem.status === "meets_requirement" ? (
                      <div className="space-y-0.5">
                        <span className="inline-flex items-center gap-1 rounded-full bg-emerald-100 px-2.5 py-0.5 text-xs font-bold text-emerald-800">
                          <CheckCircle2 className="h-3 w-3" />
                          <span>Requirement Met</span>
                        </span>
                        <p className="text-[10px] text-emerald-700">Compulsory beginner training skipped</p>
                      </div>
                    ) : typedItem.status === "exceeds_requirement" ? (
                      <div className="space-y-0.5">
                        <span className="inline-flex items-center gap-1 rounded-full bg-purple-100 px-2.5 py-0.5 text-xs font-bold text-purple-800">
                          <Sparkles className="h-3 w-3" />
                          <span>Requirement Exceeded (+{Math.abs(typedItem.gap_levels || 0)})</span>
                        </span>
                        <p className="text-[10px] text-purple-700">Advanced mastery optional</p>
                      </div>
                    ) : typedItem.status === "not_assessed" ? (
                      <div className="space-y-0.5">
                        <span className="inline-flex items-center gap-1 rounded-full bg-slate-200 px-2.5 py-0.5 text-xs font-bold text-slate-700">
                          <span>Not Assessed</span>
                        </span>
                        <p className="text-[10px] text-slate-500">Placement assessment recommended</p>
                      </div>
                    ) : (
                      <div className="space-y-1">
                        <div className="flex items-center gap-1.5 flex-wrap">
                          <span className="rounded-full bg-amber-100 px-2 py-0.5 text-xs font-bold text-amber-900">
                            Upgrade Needed (-{typedItem.gap_levels})
                          </span>
                          <span className="font-mono text-xs font-semibold text-indigo-700 bg-indigo-50 px-2 py-0.5 rounded border border-indigo-200">
                            {typedItem.progression_label || `L${(typedItem.actual_level || 0) + 1} → L${typedItem.required_level}`}
                          </span>
                        </div>
                        {typedItem.skip_message && (
                          <p className="text-[10px] text-slate-500 italic">{typedItem.skip_message}</p>
                        )}
                      </div>
                    )}
                  </td>
                  <td className="px-4 py-3">
                    {typedItem.self_assessed_label ? (
                      <div className="space-y-0.5">
                        <span className="inline-block rounded border border-amber-300 bg-amber-50 px-2 py-0.5 text-[11px] font-medium text-amber-900">
                          {typedItem.self_assessed_label}
                        </span>
                        <p className="text-[10px] text-amber-700">Pending verified assessment</p>
                      </div>
                    ) : typedItem.unverified_level ? (
                      <div className="space-y-0.5">
                        <span className="inline-block rounded border border-amber-300 bg-amber-50 px-2 py-0.5 text-[11px] font-medium text-amber-900">
                          Self-assessed L{typedItem.unverified_level}, pending verification
                        </span>
                        <p className="text-[10px] text-amber-700">Pending verified assessment</p>
                      </div>
                    ) : (
                      <span className="text-slate-400">None</span>
                    )}
                  </td>
                  <td className="px-4 py-3 text-right">
                    <div className="flex items-center justify-end gap-2 flex-wrap">
                      <button
                        type="button"
                        onClick={() =>
                          setCompetencySkill({
                            id: typedItem.skill_id,
                            name: typedItem.skill_name,
                            current: typedItem.actual_level ?? null,
                            required: typedItem.required_level,
                          })
                        }
                        className="inline-flex items-center gap-1 rounded bg-slate-100 px-2 py-1 text-[11px] font-semibold text-slate-700 hover:bg-slate-200"
                      >
                        <BookOpen className="h-3 w-3 text-indigo-600" />
                        <span>Competencies</span>
                      </button>
                      {typedItem.status === "not_assessed" ? (
                        <Link
                          href="/assessments"
                          className="inline-flex items-center gap-1 rounded bg-indigo-600 px-2 py-1 text-[11px] font-semibold text-white hover:bg-indigo-700"
                        >
                          <Compass className="h-3 w-3" />
                          <span>Placement</span>
                        </Link>
                      ) : typedItem.status === "below_requirement" ? (
                        <Link
                          href="/learning/tasks"
                          className="inline-flex items-center gap-1 rounded bg-indigo-50 px-2 py-1 text-[11px] font-semibold text-indigo-700 hover:bg-indigo-100 border border-indigo-200"
                        >
                          <span>Start L{typedItem.next_recommended_level || typedItem.required_level}</span>
                          <ArrowRight className="h-3 w-3" />
                        </Link>
                      ) : null}
                      <button
                        type="button"
                        onClick={() => setSelectedSkillId(typedItem.skill_id)}
                        className="text-[11px] font-semibold text-indigo-600 hover:underline"
                      >
                        History
                      </button>
                    </div>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </section>

      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h2 className="text-base font-bold text-slate-900">Personalised Learning Roadmap</h2>
            <p className="text-xs text-slate-500">Structured multi-stage study plan derived from transparent gap analysis</p>
          </div>
          <div className="flex items-center gap-3">
            {activePlan && (
              <button
                type="button"
                onClick={() => {
                  const nextVal = !hideCompletedRoadmap;
                  setHideCompletedRoadmap(nextVal);
                  if (activePlan) {
                    void api.learning.getRoadmap(activePlan.id, nextVal).then(setActivePlan);
                  }
                }}
                className={`inline-flex items-center gap-1.5 rounded-lg border px-3 py-1.5 text-xs font-medium transition ${
                  hideCompletedRoadmap
                    ? "border-indigo-300 bg-indigo-50 text-indigo-700"
                    : "border-slate-300 bg-white text-slate-700 hover:bg-slate-50"
                }`}
              >
                <span>{hideCompletedRoadmap ? "Show Completed Skills" : "Hide Completed Skills"}</span>
              </button>
            )}
            <label className="text-xs font-medium text-slate-600">Daily Commitment:</label>
            <select
              value={dailyMins}
              onChange={(e) => setDailyMins(Number(e.target.value))}
              className="rounded-lg border border-slate-300 bg-white px-2 py-1 text-xs font-semibold text-slate-700"
            >
              <option value={15}>15 mins / day</option>
              <option value={30}>30 mins / day</option>
              <option value={45}>45 mins / day</option>
              <option value={60}>60 mins / day</option>
            </select>
            <button
              onClick={() => roadmapMutation.mutate()}
              disabled={roadmapMutation.isPending}
              className="rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white shadow-sm hover:bg-indigo-700 disabled:opacity-50"
            >
              {roadmapMutation.isPending ? "Generating..." : "Generate Roadmap"}
            </button>
          </div>
        </div>

        {activePlan && (
          <div className="mt-6 space-y-6">
            <div className="rounded-xl border border-indigo-100 bg-indigo-50/50 p-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <h3 className="text-sm font-bold text-slate-900">{activePlan.title}</h3>
                  <p className="mt-0.5 text-xs text-slate-600">
                    Est. {activePlan.total_estimated_hours} hours · Target Date: {activePlan.target_completion_date ?? "Ongoing"} · {activePlan.daily_commitment_minutes}m/day
                  </p>
                </div>
                <div className="text-right">
                  <span className="text-xs font-medium text-slate-500">Progress:</span>
                  <span className="ml-2 font-mono text-base font-bold text-indigo-700">{activePlan.progress_percent}%</span>
                </div>
              </div>
            </div>

            {Object.entries(activePlan.stages).map(([stageName, items]) => (
              items.length > 0 && (
                <div key={stageName} className="space-y-3">
                  <div className="flex items-center gap-2 border-b border-slate-100 pb-2">
                    <span className="rounded bg-slate-100 px-2 py-0.5 font-mono text-xs font-bold text-slate-700">{stageName}</span>
                    <span className="text-xs text-slate-500">({items.length} competency items)</span>
                  </div>
                  <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                    {items.map((item) => (
                      <div key={item.id} className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
                        <div className="flex items-start justify-between">
                          <h4 className="font-semibold text-slate-900 text-xs">{item.skill_name}</h4>
                          <div className="flex items-center gap-1.5">
                            <span className={`rounded-full px-2 py-0.5 text-[10px] font-bold ${
                              item.status === "completed" ? "bg-emerald-50 text-emerald-800" :
                              item.status === "in_progress" ? "bg-indigo-50 text-indigo-800" :
                              item.status === "skipped" ? "bg-slate-100 text-slate-600" :
                              "bg-amber-50 text-amber-800"
                            }`}>{item.status}</span>
                            {item.status === "completed" && (
                              <button
                                type="button"
                                onClick={async () => {
                                  if (!activePlan) return;
                                  await api.learning.toggleHideItem(activePlan.id, item.id, !item.is_hidden);
                                  const updated = await api.learning.getRoadmap(activePlan.id, hideCompletedRoadmap);
                                  setActivePlan(updated);
                                }}
                                title={item.is_hidden ? "Unhide this completed skill" : "Hide this completed skill"}
                                className="text-[10px] font-medium text-slate-400 hover:text-slate-700 underline"
                              >
                                {item.is_hidden ? "Unhide" : "Hide"}
                              </button>
                            )}
                          </div>
                        </div>
                        <div className="mt-2 text-[11px] text-slate-600">
                          {item.current_level ? `L${item.current_level}` : "NOT ASSESSED"} → L{item.target_level} {item.gap === null ? "(Placement required)" : `(Gap: ${item.gap})`}
                        </div>
                        <div className="mt-1 text-[11px] text-slate-500">
                          Est: {item.estimated_hours}h · Done: {item.completed_hours}h
                        </div>
                        {item.resource && (
                          <div className="mt-2 border-t border-slate-100 pt-2">
                            <span className="text-[10px] font-medium text-slate-400">Curated Resource:</span>
                            <p className="truncate text-xs font-medium text-indigo-600">{item.resource.title}</p>
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              )
            ))}
          </div>
        )}
      </section>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm text-xs">
          <h2 className="text-sm font-semibold text-slate-900">Record New Assessment</h2>
          {formMsg && (
            <p className="mt-2 rounded bg-slate-100 p-2 font-medium text-slate-800">{formMsg}</p>
          )}
          <form onSubmit={handleSubmit} className="mt-3 space-y-3">
            <div>
              <label htmlFor="asm-skill" className="block font-medium text-slate-700">
                Skill
              </label>
              <select
                id="asm-skill"
                value={formSkillId || data.items[0]?.skill_id || ""}
                onChange={(e) => setFormSkillId(e.target.value)}
                className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-slate-900"
              >
                {data.items.map((i) => (
                  <option key={i.skill_id} value={i.skill_id}>
                    {i.skill_name} ({i.skill_id})
                  </option>
                ))}
              </select>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label htmlFor="asm-level" className="block font-medium text-slate-700">
                  Level (1–5)
                </label>
                <select
                  id="asm-level"
                  value={formLevel}
                  onChange={(e) => setFormLevel(Number(e.target.value))}
                  className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-slate-900"
                >
                  {[1, 2, 3, 4, 5].map((l) => (
                    <option key={l} value={l}>
                      Level {l}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label htmlFor="asm-prov" className="block font-medium text-slate-700">
                  Provenance (required)
                </label>
                <select
                  id="asm-prov"
                  value={canValidate ? formProvenance : "Self-assessed"}
                  disabled={!canValidate}
                  onChange={(e) =>
                    setFormProvenance(
                      e.target.value as
                        | "Validated"
                        | "Manager assessed"
                        | "Self-assessed"
                        | "Unknown"
                    )
                  }
                  className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-slate-900 disabled:bg-slate-100"
                >
                  <option value="Validated">Validated</option>
                  <option value="Manager assessed">Manager assessed</option>
                  <option value="Self-assessed">Self-assessed</option>
                  <option value="Unknown">Unknown</option>
                </select>
              </div>
            </div>
            {canValidate && (
              <div>
                <label htmlFor="asm-assessor" className="block font-medium text-slate-700">
                  Assessor Name (optional)
                </label>
                <input
                  id="asm-assessor"
                  type="text"
                  value={formAssessor}
                  onChange={(e) => setFormAssessor(e.target.value)}
                  className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-slate-900"
                />
              </div>
            )}
            <div>
              <label htmlFor="asm-evidence" className="block font-medium text-slate-700">
                Evidence / Note (optional)
              </label>
              <input
                id="asm-evidence"
                type="text"
                value={formEvidence}
                onChange={(e) => setFormEvidence(e.target.value)}
                className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-slate-900"
              />
            </div>
            <button
              type="submit"
              disabled={createMutation.isPending}
              className="rounded-lg bg-indigo-600 px-4 py-2 font-semibold text-white hover:bg-indigo-700"
            >
              {createMutation.isPending ? "Saving..." : "Submit Assessment"}
            </button>
          </form>
        </section>

        <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm text-xs">
          <h2 className="text-sm font-semibold text-slate-900">
            Assessment History {selectedSkillId ? `(${selectedSkillId})` : ""}
          </h2>
          {!selectedSkillId ? (
            <p className="mt-3 text-slate-500">
              Select &ldquo;History&rdquo; on any skill row to inspect chronological provenance
              events (newest first).
            </p>
          ) : historyQuery.isLoading ? (
            <p className="mt-3 text-slate-500">Loading history…</p>
          ) : historyQuery.data ? (
            <div className="mt-3 space-y-2">
              {historyQuery.data.items.length === 0 ? (
                <p className="text-slate-500">No assessment events recorded for this skill.</p>
              ) : (
                historyQuery.data.items.map((h) => (
                  <div
                    key={h.assessment_uid}
                    className="rounded-lg border border-slate-200 bg-slate-50 p-3"
                  >
                    <div className="flex justify-between items-center font-semibold text-slate-900">
                      <div className="flex items-center gap-2">
                        <ProficiencyBadgeTooltip
                          level={h.assessed_level}
                          proficiencyName={h.proficiency_name}
                          provenance={h.provenance}
                          variant="pill"
                          align="left"
                        />
                        <span className="text-slate-600 font-normal">· {h.provenance}</span>
                      </div>
                      <span className="text-slate-500 font-mono text-[11px]">{h.assessed_on}</span>
                    </div>
                    {h.assessor_name && (
                      <p className="mt-0.5 text-slate-600">Assessor: {h.assessor_name}</p>
                    )}
                    {h.evidence && <p className="mt-0.5 text-slate-600">Evidence: {h.evidence}</p>}
                  </div>
                ))
              )}
            </div>
          ) : null}
        </section>
      </div>

      {competencySkill && (
        <SkillCompetenciesModal
          skillId={competencySkill.id}
          skillName={competencySkill.name}
          currentLevel={competencySkill.current}
          requiredLevel={competencySkill.required}
          onClose={() => setCompetencySkill(null)}
        />
      )}
    </div>
  );
}

