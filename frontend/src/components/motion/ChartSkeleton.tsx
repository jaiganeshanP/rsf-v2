"use client";

import { SkeletonLoader } from "./SkeletonLoader";
import { cn } from "@/components/lib/utils";

interface ChartSkeletonProps {
  height?: number;
  title?: string;
  className?: string;
}

export function ChartSkeleton({ height = 280, title, className }: ChartSkeletonProps) {
  return (
    <div
      className={cn(
        "rounded-2xl border border-[var(--rsf-border)] bg-[var(--rsf-card)] p-6 space-y-4 shadow-xs",
        className
      )}
      aria-busy="true"
    >
      <div className="flex items-center justify-between">
        <SkeletonLoader variant="text" className="h-5 w-48" />
        <SkeletonLoader variant="rectangular" className="h-6 w-20 rounded-md" />
      </div>
      <div
        className="w-full flex items-end justify-between gap-3 pt-4 px-2"
        style={{ height }}
      >
        {[40, 65, 30, 85, 55, 90, 45, 70, 60, 80].map((h, i) => (
          <div
            key={i}
            className="flex-1 bg-[var(--rsf-muted)]/60 rounded-t-md animate-pulse"
            style={{ height: `${h}%` }}
          />
        ))}
      </div>
      <div className="flex items-center justify-between pt-2 border-t border-[var(--rsf-border)]/40 text-[10px] text-[var(--rsf-text-secondary)]">
        <span>Historical baseline</span>
        <span>Current cohort projection</span>
      </div>
    </div>
  );
}
