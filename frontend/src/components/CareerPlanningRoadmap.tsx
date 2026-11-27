"use client";

import { useMemo, useState } from "react";
import {
  ArrowRight,
  Award,
  ChevronRight,
  Compass,
  Target,
  TrendingUp,
} from "lucide-react";
import type { FrameworkRowOut } from "@/lib/api";
import { ProficiencyBadgeTooltip } from "@/components/ProficiencyBadgeTooltip";

export interface CareerPlanningRoadmapProps {
  rows: FrameworkRowOut[];
  roleName: string;
  domain?: string;
  currentExperienceLevel?: string;
  currentSeniority?: string;
  onFilterSkills?: (skillIds: string[]) => void;
  showSetTarget?: boolean;
}

interface CareerStage {
  id: string;
  tierNumber: number;
  title: string;
  experienceHorizon: string;
  targetLevelMin: number;
  targetLevelMax: number;
  coreFocus: string;
  leadershipScope: string;
}

const CAREER_STAGES: CareerStage[] = [
  {
    id: "junior",
    tierNumber: 1,
    title: "Junior / Associate",
    experienceHorizon: "0 – 2 Years",
    targetLevelMin: 1,
    targetLevelMax: 2,
    coreFocus: "Foundational execution, core syntax, feature implementation, and team agile workflows.",
    leadershipScope: "Individual task execution, learning agility, and code review participation.",
  },
  {
    id: "mid",
    tierNumber: 2,
    title: "Mid-Level Professional",
    experienceHorizon: "2 – 5 Years",
    targetLevelMin: 2,
    targetLevelMax: 3,
    coreFocus: "Autonomous feature delivery, unit & integration testing, API design, and database queries.",
    leadershipScope: "Feature ownership, pull-request reviews, and cross-functional task coordination.",
  },
  {
    id: "senior",
    tierNumber: 3,
    title: "Senior Specialist",
    experienceHorizon: "5 – 8 Years",
    targetLevelMin: 3,
    targetLevelMax: 4,
    coreFocus: "System architecture, fault tolerance, performance profiling, caching, and CI/CD automation.",
    leadershipScope: "Technical module ownership, mentoring junior engineers, and design reviews.",
  },
  {
    id: "lead",
    tierNumber: 4,
    title: "Lead / Principal Architect",
    experienceHorizon: "8+ Years",
    targetLevelMin: 4,
    targetLevelMax: 5,
    coreFocus: "Enterprise system design, distributed scaling, technology strategy, governance, and cloud resilience.",
    leadershipScope: "Department-wide technical vision, hiring bar, roadmap alignment, and executive communication.",
  },
];

export function CareerPlanningRoadmap({
  rows,
  roleName,
  domain,
  currentSeniority,
  onFilterSkills,
  showSetTarget = false,
}: CareerPlanningRoadmapProps) {
  const initialCurrentStage = useMemo(() => {
    const s = (currentSeniority || "").toLowerCase();
    if (s.includes("lead") || s.includes("principal")) return "senior";
    if (s.includes("senior")) return "mid";
    return "junior";
  }, [currentSeniority]);

  const [currentStageId, setCurrentStageId] = useState<string>(initialCurrentStage);
  const [targetStageId, setTargetStageId] = useState<string>("senior");

  const currentStage = useMemo(
    () => CAREER_STAGES.find((s) => s.id === currentStageId) ?? CAREER_STAGES[0],
    [currentStageId],
  );

  const targetStage = useMemo(
    () => CAREER_STAGES.find((s) => s.id === targetStageId) ?? CAREER_STAGES[2],
    [targetStageId],
  );

  // Analyze skills that need level elevation for the target stage
  const progressionAnalysis = useMemo(() => {
    if (!rows || rows.length === 0) {
      return {
        skillsToUpgrade: [],
        readySkills: [],
        totalAssessed: 0,
        readinessPct: 100,
        bridgeSkills: [],
      };
    }

    const currentBenchmark = currentStage.targetLevelMin;
    const targetBenchmark = targetStage.targetLevelMax;

    const parseNumLevel = (r: FrameworkRowOut) => {
      if (typeof r.required_proficiency === "number" && !isNaN(r.required_proficiency)) {
        return r.required_proficiency;
      }
      const match = String(r.required_level || "").match(/\d+/);
      return match ? parseInt(match[0], 10) : 2;
    };

    const skillsToUpgrade = rows
      .filter((r) => parseNumLevel(r) < targetBenchmark)
      .map((r) => {
        const lvl = parseNumLevel(r);
        const delta = Math.max(1, targetBenchmark - Math.max(lvl, currentBenchmark));
        return {
          skill_id: r.skill_id,
          skill_name: r.skill_name,
          category: r.skill_category,
          skill_type: r.skill_type,
          currentReqLevel: lvl,
          targetRequiredLevel: Math.min(5, lvl + delta),
          trendRatio: r.trend_ratio ?? 0,
        };
      })
      .sort((a, b) => (b.trendRatio ?? 0) - (a.trendRatio ?? 0));

    const readySkills = rows.filter((r) => parseNumLevel(r) >= targetBenchmark);
    const total = rows.length;
    const readinessPct = total > 0 ? Math.round((readySkills.length / total) * 100) : 100;

    // Top bridge skills (highest market demand)
    const bridgeSkills = skillsToUpgrade.slice(0, 5);

    return {
      skillsToUpgrade,
      readySkills,
      totalAssessed: total,
      readinessPct,
      bridgeSkills,
    };
  }, [rows, currentStage, targetStage]);

  return (
    <section
      aria-label="Career Planning & Seniority Progression Roadmap"
      className="space-y-4 rounded-xl border border-indigo-200/90 bg-white p-5 shadow-sm text-xs dark:border-slate-800 dark:bg-slate-900"
    >
      {/* Header */}
      <div className="flex flex-wrap items-start justify-between gap-3 border-b border-slate-200 pb-3 dark:border-slate-800">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <span className="inline-flex items-center gap-1.5 rounded-full border border-indigo-200 bg-indigo-50 px-2.5 py-0.5 font-semibold text-indigo-700 dark:border-indigo-800/80 dark:bg-indigo-950/70 dark:text-indigo-300">
              <Compass className="h-3.5 w-3.5" />
              Career Planning Use Case
            </span>
            <span className="rounded-full border border-emerald-200 bg-emerald-50 px-2 py-0.5 font-medium text-emerald-800 dark:border-emerald-800/80 dark:bg-emerald-950/70 dark:text-emerald-300">
              4-Tier Seniority Horizon
            </span>
            {domain && (
              <span className="rounded bg-slate-100 px-2 py-0.5 text-slate-600 dark:bg-slate-800 dark:text-slate-300">
                {domain}
              </span>
            )}
          </div>
          <h2 className="mt-1.5 text-base font-bold tracking-tight text-slate-900 dark:text-white">
            Career Planning &amp; Seniority Progression Roadmap
          </h2>
          <p className="mt-0.5 text-slate-600 dark:text-slate-400">
            Chart skill growth milestones for <strong className="text-slate-900 dark:text-slate-100">{roleName}</strong> from entry-level execution to senior and principal architect leadership.
          </p>
        </div>

        {onFilterSkills && progressionAnalysis.skillsToUpgrade.length > 0 && (
          <button
            type="button"
            onClick={() =>
              onFilterSkills(progressionAnalysis.skillsToUpgrade.map((s) => s.skill_id))
            }
            className="inline-flex items-center gap-1.5 rounded-lg border border-indigo-300 bg-indigo-50 px-3 py-1.5 font-semibold text-indigo-800 transition hover:bg-indigo-100 dark:border-indigo-800 dark:bg-indigo-950 dark:text-indigo-300 dark:hover:bg-indigo-900"
          >
            Highlight {progressionAnalysis.skillsToUpgrade.length} Promotion Skills in Table
          </button>
        )}
      </div>

      {/* 4 Career Stage Cards */}
      <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2 lg:grid-cols-4">
        {CAREER_STAGES.map((stage) => {
          const isCurrent = stage.id === currentStageId;
          const isTarget = stage.id === targetStageId;
          return (
            <div
              key={stage.id}
              className={`rsf-card-lift relative rounded-xl border p-3.5 transition-all ${
                isTarget
                  ? "border-indigo-600 bg-indigo-50/60 ring-2 ring-indigo-600/30 shadow-sm dark:border-indigo-500 dark:bg-indigo-950/60 dark:ring-indigo-500/30"
                  : isCurrent
                    ? "border-emerald-600 bg-emerald-50/40 ring-1 ring-emerald-600/30 dark:border-emerald-500 dark:bg-emerald-950/40 dark:ring-emerald-500/30"
                    : "border-slate-200 bg-slate-50/70 hover:border-slate-300 dark:border-slate-800 dark:bg-slate-800/60 dark:hover:border-slate-700"
              }`}
            >
              <div className="flex items-center justify-between gap-1">
                <span className="font-mono text-[10px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400">
                  Tier 0{stage.tierNumber}
                </span>
                <div className="flex items-center gap-1">
                  {isCurrent && (
                    <span className="rounded bg-emerald-600 px-1.5 py-0.5 font-mono text-[9px] font-bold text-white uppercase shadow-xs">
                      Current
                    </span>
                  )}
                  {isTarget && (
                    <span className="rounded bg-indigo-600 px-1.5 py-0.5 font-mono text-[9px] font-bold text-white uppercase shadow-xs">
                      Target Goal
                    </span>
                  )}
                </div>
              </div>

              <h3 className="mt-1 font-semibold text-slate-900 text-sm dark:text-white">{stage.title}</h3>
              <p className="font-medium text-indigo-700 text-[11px] dark:text-indigo-400">{stage.experienceHorizon}</p>

              <div className="mt-2 space-y-1.5 border-t border-slate-200/80 pt-2 text-[11px] dark:border-slate-700/60">
                <p className="text-slate-600 line-clamp-2 dark:text-slate-300" title={stage.coreFocus}>
                  <strong className="text-slate-800 dark:text-slate-100">Focus:</strong> {stage.coreFocus}
                </p>
                <p className="text-slate-500 line-clamp-2 dark:text-slate-400" title={stage.leadershipScope}>
                  <strong className="text-slate-700 dark:text-slate-200">Scope:</strong> {stage.leadershipScope}
                </p>
              </div>

              <div className="mt-3 flex items-center justify-between pt-1">
                <button
                  type="button"
                  onClick={() => setCurrentStageId(stage.id)}
                  disabled={isCurrent}
                  className={`rounded px-2 py-0.5 text-[10px] font-medium transition ${
                    isCurrent
                      ? "text-emerald-700 font-bold dark:text-emerald-400"
                      : "text-slate-600 hover:text-slate-900 hover:underline dark:text-slate-400 dark:hover:text-slate-200"
                  }`}
                >
                  {isCurrent ? "✓ Set as Current" : "Mark Current"}
                </button>
                {showSetTarget && (
                  <button
                    type="button"
                    onClick={() => setTargetStageId(stage.id)}
                    disabled={isTarget}
                    className={`rounded px-2 py-0.5 text-[10px] font-semibold transition ${
                      isTarget
                        ? "text-indigo-700 font-bold dark:text-indigo-300"
                        : "text-indigo-600 hover:text-indigo-800 hover:underline dark:text-indigo-400 dark:hover:text-indigo-300"
                    }`}
                  >
                    {isTarget ? "★ Active Target" : "Set Target →"}
                  </button>
                )}
              </div>
            </div>
          );
        })}
      </div>

      {/* Interactive Career Transition Simulator */}
      <div className="rounded-xl border border-slate-200 bg-slate-50 p-4 dark:border-slate-800 dark:bg-slate-900/60">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 pb-3 dark:border-slate-800">
          <div className="flex flex-wrap items-center gap-3">
            <div className="flex items-center gap-2">
              <label htmlFor="cp-current-stage" className="font-semibold text-slate-700 dark:text-slate-300">
                Starting Level:
              </label>
              <select
                id="cp-current-stage"
                value={currentStageId}
                onChange={(e) => setCurrentStageId(e.target.value)}
                className="rounded-lg border border-slate-300 bg-white px-2.5 py-1 font-medium text-slate-800 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-100"
              >
                {CAREER_STAGES.map((s) => (
                  <option key={s.id} value={s.id} className="dark:bg-slate-800 dark:text-slate-100">
                    {s.title} ({s.experienceHorizon})
                  </option>
                ))}
              </select>
            </div>

            <ArrowRight className="h-4 w-4 text-slate-400 dark:text-slate-500" />

            <div className="flex items-center gap-2">
              <label htmlFor="cp-target-stage" className="font-semibold text-slate-700 dark:text-slate-300">
                Career Goal:
              </label>
              <select
                id="cp-target-stage"
                value={targetStageId}
                onChange={(e) => setTargetStageId(e.target.value)}
                className="rounded-lg border border-indigo-300 bg-white px-2.5 py-1 font-medium text-slate-800 dark:border-indigo-700 dark:bg-slate-800 dark:text-slate-100"
              >
                {CAREER_STAGES.map((s) => (
                  <option key={s.id} value={s.id} className="dark:bg-slate-800 dark:text-slate-100">
                    {s.title} ({s.experienceHorizon})
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <div>
              <span className="text-[11px] text-slate-500 dark:text-slate-400">Readiness Score:</span>
              <p className="font-bold text-slate-900 dark:text-white">
                {progressionAnalysis.readinessPct}% Target Fit
              </p>
            </div>
            <div className="h-2 w-24 rounded-full bg-slate-200 dark:bg-slate-800">
              <div
                className="h-2 rounded-full bg-indigo-600 transition-all duration-300"
                style={{ width: `${progressionAnalysis.readinessPct}%` }}
              />
            </div>
          </div>
        </div>

        {/* Transition Summary & Key Bridge Skills */}
        <div className="mt-3 grid grid-cols-1 gap-4 lg:grid-cols-12">
          {/* Bridge Skills */}
          <div className="lg:col-span-7 space-y-2">
            <div className="flex items-center justify-between">
              <h4 className="font-semibold text-slate-800 flex items-center gap-1.5 dark:text-slate-200">
                <Target className="h-3.5 w-3.5 text-indigo-600 dark:text-indigo-400" />
                Critical Transition Skills (Ranked by Market Demand)
              </h4>
              <span className="text-[11px] text-slate-500 dark:text-slate-400">
                {progressionAnalysis.skillsToUpgrade.length} skill(s) need level elevation
              </span>
            </div>

            {progressionAnalysis.bridgeSkills.length === 0 ? (
              <p className="rounded-lg border border-emerald-200 bg-emerald-50 p-3 text-emerald-900 dark:border-emerald-800/80 dark:bg-emerald-950/60 dark:text-emerald-300">
                ✓ Full alignment achieved! Your current framework already satisfies or exceeds the
                target requirements for <strong>{targetStage.title}</strong>.
              </p>
            ) : (
              <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
                {progressionAnalysis.bridgeSkills.map((skill) => (
                  <div
                    key={skill.skill_id}
                    className="rsf-card-lift flex items-center justify-between rounded-lg border border-slate-200 bg-white p-2.5 shadow-sm dark:border-slate-800 dark:bg-slate-850 dark:bg-slate-800/90"
                  >
                    <div className="min-w-0 pr-2">
                      <p className="truncate font-semibold text-slate-900 dark:text-white" title={skill.skill_name}>
                        {skill.skill_name}
                      </p>
                      <p className="text-[10px] text-slate-500 dark:text-slate-400 truncate">{skill.category}</p>
                    </div>
                    <div className="shrink-0 text-right">
                      <span className="inline-flex items-center gap-1.5 rounded bg-slate-100 px-1.5 py-0.5 font-mono text-[10px] font-semibold text-slate-700 dark:bg-slate-700/80 dark:text-slate-200">
                        <ProficiencyBadgeTooltip
                          level={skill.currentReqLevel}
                          skillName={skill.skill_name}
                          variant="compact"
                          align="right"
                        />
                        <ChevronRight className="h-2.5 w-2.5 text-slate-400" />
                        <ProficiencyBadgeTooltip
                          level={skill.targetRequiredLevel}
                          skillName={skill.skill_name}
                          variant="compact"
                          align="right"
                        />
                      </span>
                      {skill.trendRatio > 0 && (
                        <p className="mt-0.5 text-[10px] font-medium text-teal-700 dark:text-teal-400 flex items-center justify-end gap-0.5">
                          <TrendingUp className="h-2.5 w-2.5" />
                          {(skill.trendRatio * 100).toFixed(0)}% demand
                        </p>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Structured Quarterly Milestone Action Plan */}
          <div className="rounded-lg border border-slate-200 bg-white p-3.5 lg:col-span-5 space-y-2 dark:border-slate-800 dark:bg-slate-800/90">
            <h4 className="font-semibold text-slate-800 flex items-center gap-1.5 dark:text-slate-200">
              <Award className="h-3.5 w-3.5 text-indigo-600 dark:text-indigo-400" />
              Promotion Milestone Timeline (12 Months)
            </h4>
            <ol className="relative border-l border-slate-200 ml-2 space-y-2.5 pl-3 dark:border-slate-700">
              <li className="relative">
                <span className="absolute -left-4 top-1 h-2 w-2 rounded-full bg-indigo-600" />
                <p className="font-semibold text-slate-800 text-[11px] dark:text-slate-200">
                  Months 1 – 3: Technical Depth &amp; Autonomous Delivery
                </p>
                <p className="text-[10px] text-slate-500 dark:text-slate-400">
                  Master core stack patterns, complete advanced unit/integration testing, and eliminate supervision on key features.
                </p>
              </li>
              <li className="relative">
                <span className="absolute -left-4 top-1 h-2 w-2 rounded-full bg-indigo-400" />
                <p className="font-semibold text-slate-800 text-[11px] dark:text-slate-200">
                  Months 4 – 6: System Design, Performance &amp; DevOps
                </p>
                <p className="text-[10px] text-slate-500 dark:text-slate-400">
                  Lead module refactoring, optimize database query latency, and manage automated deployment pipelines.
                </p>
              </li>
              <li className="relative">
                <span className="absolute -left-4 top-1 h-2 w-2 rounded-full bg-emerald-500" />
                <p className="font-semibold text-slate-800 text-[11px] dark:text-slate-200">
                  Months 7 – 12: Leadership, Architecture &amp; Mentorship
                </p>
                <p className="text-[10px] text-slate-500 dark:text-slate-400">
                  Author Technical Design Documents (TDDs), conduct architectural peer reviews, and mentor onboarding engineers.
                </p>
              </li>
            </ol>
          </div>
        </div>
      </div>
    </section>
  );
}
