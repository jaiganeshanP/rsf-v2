"use client";

import { Check, Loader2, AlertCircle, Sparkles } from "lucide-react";
import { cn } from "@/components/lib/utils";

export interface AIProcessingStage {
  id: string;
  label: string;
  detail?: string;
}

export const DEFAULT_FRAMEWORK_STAGES: AIProcessingStage[] = [
  { id: "taxonomy", label: "Analyzing Title & Role Taxonomy", detail: "Resolving domain hierarchy and canonical role title" },
  { id: "matching", label: "Matching Benchmark Skill Competencies", detail: "Vector matching against O*NET and industry standards" },
  { id: "rubric", label: "Synthesizing 5-Level Proficiency Rubric", detail: "Generating L1–L5 behavioral indicators and rubrics" },
  { id: "persistence", label: "Persisting Framework to Catalog", detail: "Securing framework version and Pixel ID in PostgreSQL" },
];

interface AIGenerationFeedbackProps {
  currentStageIndex: number;
  stages?: AIProcessingStage[];
  error?: string | null;
  onRetry?: () => void;
  className?: string;
}

export function AIGenerationFeedback({
  currentStageIndex,
  stages = DEFAULT_FRAMEWORK_STAGES,
  error = null,
  onRetry,
  className,
}: AIGenerationFeedbackProps) {
  const isComplete = currentStageIndex >= stages.length && !error;
  const progressPercent = Math.min(
    100,
    Math.round(((currentStageIndex + (isComplete ? 1 : 0.5)) / stages.length) * 100)
  );

  return (
    <div
      className={cn(
        "rounded-2xl border border-[var(--rsf-border)] bg-[var(--rsf-card)] p-6 shadow-sm space-y-6",
        className
      )}
      role="region"
      aria-live="polite"
    >
      <div className="flex items-center justify-between border-b border-[var(--rsf-border)]/60 pb-4">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[var(--rsf-accent)]/20 text-[var(--rsf-accent-text)]">
            <Sparkles className="h-5 w-5 animate-pulse" />
          </div>
          <div>
            <h3 className="text-sm font-semibold text-[var(--rsf-text-primary)]">
              {error
                ? "Generation Interrupted"
                : isComplete
                ? "Framework Synthesis Complete"
                : "AI Role Architecture Synthesis"}
            </h3>
            <p className="text-xs text-[var(--rsf-text-secondary)]">
              {error
                ? "An error occurred while communicating with the backend"
                : isComplete
                ? "All 5 levels and required competencies persisted"
                : "Processing verifiable role and competency taxonomy"}
            </p>
          </div>
        </div>
        <span className="text-xs font-mono font-bold text-[var(--rsf-accent-text)]">
          {error ? "Error" : `${progressPercent}%`}
        </span>
      </div>

      {/* Progress Bar */}
      <div className="h-2 w-full rounded-full bg-[var(--rsf-muted)] overflow-hidden">
        <div
          className={cn(
            "h-full transition-all duration-300 ease-out",
            error ? "bg-rose-500" : "bg-[var(--rsf-accent)]"
          )}
          style={{ width: `${progressPercent}%` }}
        />
      </div>

      {/* Stage Steps */}
      <div className="space-y-3">
        {stages.map((stage, idx) => {
          const isDone = idx < currentStageIndex;
          const isCurrent = idx === currentStageIndex && !error;
          const isFailed = idx === currentStageIndex && Boolean(error);
          const isPending = idx > currentStageIndex;

          return (
            <div
              key={stage.id}
              className={cn(
                "flex items-start gap-3 rounded-lg p-2.5 transition-colors",
                isCurrent && "bg-[var(--rsf-accent)]/10 border border-[var(--rsf-accent-border)]/30",
                isFailed && "bg-rose-50 dark:bg-rose-950/20 border border-rose-200"
              )}
            >
              <div className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full">
                {isDone ? (
                  <div className="flex h-5 w-5 items-center justify-center rounded-full bg-emerald-500 text-white">
                    <Check className="h-3 w-3 stroke-[3]" />
                  </div>
                ) : isCurrent ? (
                  <Loader2 className="h-5 w-5 animate-spin text-[var(--rsf-accent-text)]" />
                ) : isFailed ? (
                  <AlertCircle className="h-5 w-5 text-rose-500" />
                ) : (
                  <div className="h-2 w-2 rounded-full bg-[var(--rsf-border)]" />
                )}
              </div>
              <div className="flex-1">
                <p
                  className={cn(
                    "text-xs font-medium",
                    isDone && "text-[var(--rsf-text-primary)]",
                    isCurrent && "font-semibold text-[var(--rsf-accent-text)]",
                    isFailed && "font-semibold text-rose-600 dark:text-rose-400",
                    isPending && "text-[var(--rsf-text-secondary)]/70"
                  )}
                >
                  {stage.label}
                </p>
                {stage.detail && (
                  <p className="text-[11px] text-[var(--rsf-text-secondary)] mt-0.5">
                    {stage.detail}
                  </p>
                )}
              </div>
            </div>
          );
        })}
      </div>

      {/* Retry Action */}
      {error && onRetry && (
        <div className="pt-2 flex justify-end">
          <button
            type="button"
            onClick={onRetry}
            className="rsf-btn rsf-btn-primary text-xs"
          >
            Retry Generation
          </button>
        </div>
      )}
    </div>
  );
}
