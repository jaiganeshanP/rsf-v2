"use client";

import { Sparkles, Check, AlertCircle, Loader2 } from "lucide-react";
import { useMotion } from "./MotionProvider";
import { cn } from "@/components/lib/utils";

export interface AIStage {
  id: string;
  label: string;
  detail?: string;
}

interface AIProcessingAnimationProps {
  currentStageIndex: number;
  stages: AIStage[];
  title?: string;
  subtitle?: string;
  error?: string | null;
  onRetry?: () => void;
  onCancel?: () => void;
  className?: string;
}

export function AIProcessingAnimation({
  currentStageIndex,
  stages,
  title = "AI Role Architecture Synthesis",
  subtitle = "Synthesizing competencies from verified multi-company taxonomy",
  error = null,
  onRetry,
  onCancel,
  className,
}: AIProcessingAnimationProps) {
  const { reducedMotion } = useMotion();
  const isComplete = currentStageIndex >= stages.length && !error;
  const progressPercent = Math.min(
    100,
    Math.round(((currentStageIndex + (isComplete ? 1 : 0.5)) / stages.length) * 100)
  );

  return (
    <div
      className={cn(
        "relative overflow-hidden rounded-2xl border border-[var(--rsf-border)] bg-[var(--rsf-card)] p-6 shadow-md space-y-6",
        className
      )}
      role="region"
      aria-live="polite"
    >
      {/* Background Breathing Orb Aura */}
      {!reducedMotion && !error && !isComplete && (
        <div
          className="absolute -top-16 -right-16 h-48 w-48 rounded-full bg-[var(--rsf-accent)]/15 blur-3xl pointer-events-none animate-pulse"
          style={{ animationDuration: "3s" }}
        />
      )}

      {/* Header with Breathing Orb Icon */}
      <div className="relative flex items-center justify-between border-b border-[var(--rsf-border)]/60 pb-4">
        <div className="flex items-center gap-3.5">
          <div className="relative flex h-11 w-11 shrink-0 items-center justify-center rounded-2xl bg-[var(--rsf-accent)]/20 text-[var(--rsf-accent-text)]">
            {!reducedMotion && !error && !isComplete && (
              <span className="absolute inline-flex h-full w-full rounded-2xl bg-[var(--rsf-accent)] opacity-40 animate-ping" />
            )}
            <Sparkles className="relative h-5 w-5" />
          </div>
          <div>
            <h3 className="text-sm font-bold text-[var(--rsf-text-primary)]">
              {error ? "Synthesis Halted" : isComplete ? "Synthesis Complete" : title}
            </h3>
            <p className="text-xs text-[var(--rsf-text-secondary)]">
              {error ? "Backend processing failed" : isComplete ? "All 5 levels and rubrics established" : subtitle}
            </p>
          </div>
        </div>
        <span className="font-mono text-xs font-bold text-[var(--rsf-accent-text)]">
          {error ? "Error" : `${progressPercent}%`}
        </span>
      </div>

      {/* Progress Track */}
      <div className="h-2 w-full rounded-full bg-[var(--rsf-muted)] overflow-hidden">
        <div
          className={cn(
            "h-full transition-all duration-300 ease-out",
            error ? "bg-rose-500" : "bg-[var(--rsf-accent)]"
          )}
          style={{ width: `${progressPercent}%` }}
        />
      </div>

      {/* Stages List */}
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
                "flex items-start gap-3 rounded-xl p-2.5 transition-colors",
                isCurrent && "bg-[var(--rsf-accent-soft)]/50 border border-[var(--rsf-accent-border)]/40",
                isFailed && "bg-rose-50 dark:bg-rose-950/20 border border-rose-200"
              )}
            >
              <div className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full">
                {isDone ? (
                  <div className="flex h-5 w-5 items-center justify-center rounded-full bg-emerald-600 text-white shadow-xs">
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
                    isDone && "text-[var(--rsf-text-primary)] font-semibold",
                    isCurrent && "text-[var(--rsf-accent-text)] font-bold",
                    isFailed && "text-rose-600 dark:text-rose-400 font-bold",
                    isPending && "text-[var(--rsf-text-secondary)]/60"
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

      {/* Action Footer */}
      {(error || onCancel) && (
        <div className="flex items-center justify-end gap-2 pt-2 border-t border-[var(--rsf-border)]/50">
          {onCancel && !isComplete && (
            <button
              type="button"
              onClick={onCancel}
              className="rsf-btn rsf-btn-ghost text-xs"
            >
              Cancel Operation
            </button>
          )}
          {error && onRetry && (
            <button
              type="button"
              onClick={onRetry}
              className="rsf-btn rsf-btn-primary text-xs"
            >
              Retry Step
            </button>
          )}
        </div>
      )}
    </div>
  );
}
