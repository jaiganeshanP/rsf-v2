"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import {
  X,
  BookOpen,
  Award,
  CheckCircle2,
  Clock,
  Target,
  FileCode2,
  Sparkles,
} from "lucide-react";

interface SkillCompetenciesModalProps {
  skillId: string;
  skillName: string;
  currentLevel?: number | null;
  requiredLevel: number;
  onClose: () => void;
}

const LEVEL_NAMES: Record<number, string> = {
  1: "Awareness",
  2: "Foundational",
  3: "Competent",
  4: "Advanced",
  5: "Expert",
};

export function SkillCompetenciesModal({
  skillId,
  skillName,
  currentLevel,
  requiredLevel,
  onClose,
}: SkillCompetenciesModalProps) {
  const [selectedLevel, setSelectedLevel] = useState<number>(() => {
    if (currentLevel && currentLevel < requiredLevel) {
      return currentLevel + 1;
    }
    return Math.min(requiredLevel, 5);
  });

  const { data: competencies, isLoading, isError } = useQuery({
    queryKey: ["skill-competencies", skillId],
    queryFn: () => api.skills.getCompetencies(skillId),
  });

  const activeComp = competencies?.find((c) => c.level === selectedLevel);

  return (
    <div
      role="dialog"
      aria-modal="true"
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 p-4 backdrop-blur-xs animate-in fade-in duration-150"
    >
      <div className="relative flex max-h-[90vh] w-full max-w-3xl flex-col rounded-2xl border border-slate-200 bg-white shadow-2xl dark:border-slate-800 dark:bg-slate-900 overflow-hidden">
        {/* Header */}
        <div className="flex items-center justify-between border-b border-slate-200 px-6 py-4 dark:border-slate-800 bg-slate-50 dark:bg-slate-900/50">
          <div>
            <div className="flex items-center gap-2">
              <span className="font-mono text-xs font-semibold text-indigo-600 dark:text-indigo-400">
                {skillId}
              </span>
              <span className="text-slate-300 dark:text-slate-700">·</span>
              <span className="text-xs text-slate-500">Official Competency Matrix</span>
            </div>
            <h2 className="mt-0.5 text-lg font-bold text-slate-900 dark:text-white">
              {skillName}
            </h2>
          </div>
          <button
            onClick={onClose}
            className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-200 hover:text-slate-700 dark:hover:bg-slate-800 dark:hover:text-slate-200"
            aria-label="Close dialog"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Level Tabs */}
        <div className="flex border-b border-slate-200 bg-slate-100/70 px-6 dark:border-slate-800 dark:bg-slate-950/40 overflow-x-auto">
          {[1, 2, 3, 4, 5].map((lvl) => {
            const isDemonstrated = currentLevel !== null && currentLevel !== undefined && lvl <= currentLevel;
            const isRequired = lvl === requiredLevel;
            const isNext = currentLevel ? lvl === currentLevel + 1 : lvl === 1;

            return (
              <button
                key={lvl}
                onClick={() => setSelectedLevel(lvl)}
                className={`relative flex items-center gap-2 border-b-2 px-4 py-3 text-xs font-bold transition-all whitespace-nowrap ${
                  selectedLevel === lvl
                    ? "border-indigo-600 text-indigo-600 dark:border-indigo-400 dark:text-indigo-400 bg-white dark:bg-slate-900"
                    : "border-transparent text-slate-600 hover:text-slate-900 dark:text-slate-400 dark:hover:text-white"
                }`}
              >
                <span>L{lvl} · {LEVEL_NAMES[lvl]}</span>
                {isDemonstrated && (
                  <span className="rounded bg-emerald-100 px-1.5 py-0.2 font-mono text-[9px] font-bold text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300">
                    Done
                  </span>
                )}
                {isRequired && !isDemonstrated && (
                  <span className="rounded bg-amber-100 px-1.5 py-0.2 font-mono text-[9px] font-bold text-amber-800 dark:bg-amber-950 dark:text-amber-300">
                    Target
                  </span>
                )}
                {isNext && !isDemonstrated && (
                  <span className="rounded bg-indigo-100 px-1.5 py-0.2 font-mono text-[9px] font-bold text-indigo-800 dark:bg-indigo-950 dark:text-indigo-300">
                    Next
                  </span>
                )}
              </button>
            );
          })}
        </div>

        {/* Content Body */}
        <div className="flex-1 overflow-y-auto p-6 space-y-5">
          {isLoading ? (
            <div className="py-12 text-center text-xs text-slate-500">
              Loading competency framework…
            </div>
          ) : isError || !activeComp ? (
            <div className="py-12 text-center text-xs text-rose-500">
              Unable to load competency breakdown for Level {selectedLevel}.
            </div>
          ) : (
            <>
              {/* Level Status Callout */}
              <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border p-4 text-xs font-medium ${
                currentLevel && selectedLevel <= currentLevel
                  ? 'border-emerald-200 bg-emerald-50 text-emerald-900 dark:border-emerald-900 dark:bg-emerald-950/40 dark:text-emerald-200'
                  : selectedLevel === requiredLevel
                  ? 'border-amber-200 bg-amber-50 text-amber-900 dark:border-amber-900 dark:bg-amber-950/40 dark:text-amber-200'
                  : 'border-slate-200 bg-slate-50 text-slate-800 dark:border-slate-800 dark:bg-slate-800/40 dark:text-slate-200'
              }">
                <div className="flex items-center gap-2">
                  <Target className="h-4 w-4 shrink-0 text-indigo-600 dark:text-indigo-400" />
                  <span>
                    Level {selectedLevel}: <strong>{LEVEL_NAMES[selectedLevel]}</strong>
                    {currentLevel && selectedLevel <= currentLevel ? (
                      <span className="ml-2 font-normal text-emerald-700 dark:text-emerald-300">
                        (Already verified · Compulsory learning skipped)
                      </span>
                    ) : selectedLevel === requiredLevel ? (
                      <span className="ml-2 font-normal text-amber-700 dark:text-amber-300">
                        (Official required benchmark for target role)
                      </span>
                    ) : null}
                  </span>
                </div>
                <div className="flex items-center gap-1.5 text-slate-600 dark:text-slate-400 font-mono text-[11px]">
                  <Clock className="h-3.5 w-3.5" />
                  <span>Est. Effort: <strong>{activeComp.estimated_learning_hours} hrs</strong></span>
                </div>
              </div>

              {/* Learning Outcomes */}
              <div className="space-y-2">
                <h4 className="flex items-center gap-2 text-xs font-bold text-slate-900 dark:text-white uppercase tracking-wider">
                  <BookOpen className="h-3.5 w-3.5 text-indigo-600 dark:text-indigo-400" />
                  <span>Specific Learning Outcomes</span>
                </h4>
                <ul className="space-y-1.5 pl-5 list-disc text-xs text-slate-700 dark:text-slate-300 leading-relaxed">
                  {activeComp.learning_outcomes.map((outcome, idx) => (
                    <li key={idx}>{outcome}</li>
                  ))}
                </ul>
              </div>

              {/* Concepts & Subskills */}
              <div className="space-y-2">
                <h4 className="flex items-center gap-2 text-xs font-bold text-slate-900 dark:text-white uppercase tracking-wider">
                  <Sparkles className="h-3.5 w-3.5 text-indigo-600 dark:text-indigo-400" />
                  <span>Concepts &amp; Subskills</span>
                </h4>
                <div className="flex flex-wrap gap-1.5">
                  {activeComp.concepts_and_subskills.map((c, idx) => (
                    <span
                      key={idx}
                      className="rounded-md border border-slate-200 bg-slate-50 px-2 py-1 font-mono text-[11px] text-slate-800 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
                    >
                      {c}
                    </span>
                  ))}
                </div>
              </div>

              {/* Practical Exercises */}
              <div className="space-y-2">
                <h4 className="flex items-center gap-2 text-xs font-bold text-slate-900 dark:text-white uppercase tracking-wider">
                  <FileCode2 className="h-3.5 w-3.5 text-indigo-600 dark:text-indigo-400" />
                  <span>Practical Exercises &amp; Work Tasks</span>
                </h4>
                <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2">
                  {activeComp.practical_exercises.map((ex, idx) => (
                    <div
                      key={idx}
                      className="rounded-xl border border-slate-200 bg-white p-3.5 shadow-2xs dark:border-slate-800 dark:bg-slate-900/80 space-y-1"
                    >
                      <div className="flex items-center justify-between">
                        <strong className="text-xs text-slate-900 dark:text-white">{ex.title}</strong>
                        <span className="rounded bg-indigo-50 px-1.5 py-0.2 font-mono text-[9px] font-semibold text-indigo-700 dark:bg-indigo-950 dark:text-indigo-300">
                          {ex.task_type}
                        </span>
                      </div>
                      <p className="text-[11px] text-slate-600 dark:text-slate-400 leading-snug">
                        {ex.description}
                      </p>
                    </div>
                  ))}
                </div>
              </div>

              {/* Expected Performance */}
              <div className="rounded-xl border border-slate-200 bg-slate-50 p-4 dark:border-slate-800 dark:bg-slate-800/40 space-y-1">
                <span className="text-[10px] font-bold text-slate-500 uppercase tracking-wider">
                  Expected Performance
                </span>
                <p className="text-xs text-slate-800 dark:text-slate-200 italic leading-relaxed">
                  &ldquo;{activeComp.expected_performance}&rdquo;
                </p>
              </div>

              {/* Assessment Criteria & Evidence */}
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div className="space-y-2">
                  <h4 className="flex items-center gap-2 text-xs font-bold text-slate-900 dark:text-white uppercase tracking-wider">
                    <CheckCircle2 className="h-3.5 w-3.5 text-emerald-600" />
                    <span>Assessment Criteria</span>
                  </h4>
                  <ul className="space-y-1 pl-4 list-disc text-xs text-slate-700 dark:text-slate-300">
                    {activeComp.assessment_criteria.map((crit, idx) => (
                      <li key={idx}>{crit}</li>
                    ))}
                  </ul>
                </div>

                <div className="space-y-2">
                  <h4 className="flex items-center gap-2 text-xs font-bold text-slate-900 dark:text-white uppercase tracking-wider">
                    <Award className="h-3.5 w-3.5 text-amber-600" />
                    <span>Evidence of Proficiency</span>
                  </h4>
                  <p className="rounded-lg bg-amber-50/60 p-2.5 text-xs text-amber-950 dark:bg-amber-950/20 dark:text-amber-200 border border-amber-200/60 dark:border-amber-900/60 leading-snug">
                    {activeComp.evidence_of_proficiency}
                  </p>
                </div>
              </div>
            </>
          )}
        </div>

        {/* Footer */}
        <div className="flex items-center justify-end border-t border-slate-200 px-6 py-3 bg-slate-50 dark:border-slate-800 dark:bg-slate-900/50">
          <button
            onClick={onClose}
            className="rounded-lg bg-slate-200 px-4 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-300 dark:bg-slate-800 dark:text-slate-300 dark:hover:bg-slate-700"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
}
export default SkillCompetenciesModal;

