"use client";

import { Check, Star } from "lucide-react";
import { cn } from "@/components/lib/utils";

export interface ProficiencyMasteryBarProps {
  currentLevel: number | null;
  targetLevel?: number | null;
  skillName?: string;
  className?: string;
  compact?: boolean;
}

const PROFICIENCY_TIERS = [
  { level: 1, label: "L1 Foundational", desc: "Basic conceptual comprehension and standard tool execution." },
  { level: 2, label: "L2 Working", desc: "Autonomous routine task execution with minimal guidance." },
  { level: 3, label: "L3 Practitioner", desc: "Proficient independent delivery and complex problem resolution." },
  { level: 4, label: "L4 Advanced", desc: "Deep architectural mastery, mentoring, and standard setting." },
  { level: 5, label: "L5 Expert", desc: "Enterprise authority, domain innovation, and strategic leadership." },
];

export function ProficiencyMasteryBar({
  currentLevel = 0,
  targetLevel,
  skillName,
  className,
  compact = false,
}: ProficiencyMasteryBarProps) {
  const current = currentLevel ?? 0;

  return (
    <div className={cn("space-y-1.5", className)}>
      {!compact && skillName && (
        <div className="flex items-center justify-between text-xs">
          <span className="font-semibold text-[var(--rsf-text-primary)]">{skillName}</span>
          <span className="font-mono font-medium text-[var(--rsf-text-secondary)]">
            {current > 0 ? `Level ${current} / 5` : "Unassessed"}
            {targetLevel && targetLevel > current ? ` (Target: L${targetLevel})` : ""}
          </span>
        </div>
      )}

      {/* 5-Step Segmented Bar */}
      <div className="grid grid-cols-5 gap-1.5">
        {PROFICIENCY_TIERS.map((tier) => {
          const isMastered = current >= tier.level;
          const isTarget = targetLevel === tier.level;
          const isNext = current + 1 === tier.level;

          return (
            <div
              key={tier.level}
              title={`${tier.label}: ${tier.desc}`}
              className={cn(
                "group relative h-2.5 rounded-full transition-all duration-200 cursor-help",
                isMastered
                  ? "bg-[var(--rsf-accent)] shadow-xs"
                  : isTarget
                  ? "border border-dashed border-[var(--rsf-accent-border)] bg-[var(--rsf-accent-soft)]"
                  : isNext
                  ? "bg-[var(--rsf-muted)]/90 hover:bg-[var(--rsf-accent-soft)]"
                  : "bg-[var(--rsf-muted)]/50"
              )}
            >
              {isMastered && tier.level === current && (
                <span className="absolute -top-1 -right-0.5 flex h-2 w-2">
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-[var(--rsf-accent)] opacity-75"></span>
                  <span className="relative inline-flex rounded-full h-2 w-2 bg-[var(--rsf-accent-hover)]"></span>
                </span>
              )}
            </div>
          );
        })}
      </div>

      {!compact && (
        <div className="flex items-center justify-between text-[10px] text-[var(--rsf-text-secondary)] pt-0.5">
          <span>L1 Foundational</span>
          <span>L3 Practitioner</span>
          <span>L5 Expert</span>
        </div>
      )}
    </div>
  );
}
