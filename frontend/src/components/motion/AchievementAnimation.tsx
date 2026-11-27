"use client";

import { Award, Sparkles, CheckCircle2 } from "lucide-react";
import { useMotion } from "./MotionProvider";
import { cn } from "@/components/lib/utils";

interface AchievementAnimationProps {
  title: string;
  badge: string;
  description: string;
  onDismiss?: () => void;
  className?: string;
}

export function AchievementAnimation({
  title,
  badge,
  description,
  onDismiss,
  className,
}: AchievementAnimationProps) {
  const { reducedMotion } = useMotion();

  return (
    <div
      className={cn(
        "relative overflow-hidden rounded-2xl border-2 border-[var(--rsf-accent-border)] bg-[var(--rsf-card)] p-6 shadow-xl space-y-4",
        !reducedMotion && "animate-in zoom-in-95 duration-250 ease-out",
        className
      )}
      role="alertdialog"
      aria-label={title}
    >
      {/* Background radial glow */}
      {!reducedMotion && (
        <div className="absolute -top-12 -right-12 h-36 w-36 rounded-full bg-[var(--rsf-accent)]/20 blur-2xl pointer-events-none" />
      )}

      <div className="flex items-start gap-4">
        <div className="relative flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl bg-[var(--rsf-accent)] text-[#302925] shadow-md">
          <Award className="h-7 w-7" />
          <Sparkles className="absolute -top-1.5 -right-1.5 h-4 w-4 text-amber-500 animate-bounce" />
        </div>
        <div className="flex-1 space-y-1">
          <div className="flex items-center gap-2">
            <span className="rounded-full bg-[var(--rsf-accent-soft)] px-2.5 py-0.5 text-[10px] font-bold text-[var(--rsf-accent-text)]">
              {badge}
            </span>
            <span className="text-[10px] font-semibold text-emerald-600 dark:text-emerald-400 flex items-center gap-1">
              <CheckCircle2 className="h-3 w-3" /> Verified Outcome
            </span>
          </div>
          <h3 className="text-base font-extrabold text-[var(--rsf-text-primary)]">
            {title}
          </h3>
          <p className="text-xs text-[var(--rsf-text-secondary)] leading-relaxed">
            {description}
          </p>
        </div>
      </div>

      {onDismiss && (
        <div className="flex justify-end pt-2 border-t border-[var(--rsf-border)]/50">
          <button
            type="button"
            onClick={onDismiss}
            className="rsf-btn rsf-btn-primary text-xs"
          >
            Claim Milestone
          </button>
        </div>
      )}
    </div>
  );
}
