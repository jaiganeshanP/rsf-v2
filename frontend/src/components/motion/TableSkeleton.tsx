"use client";

import { SkeletonLoader } from "./SkeletonLoader";
import { cn } from "@/components/lib/utils";

interface TableSkeletonProps {
  columns?: number;
  rows?: number;
  className?: string;
  hasFilters?: boolean;
}

export function TableSkeleton({
  columns = 5,
  rows = 6,
  className,
  hasFilters = true,
}: TableSkeletonProps) {
  return (
    <div
      className={cn(
        "w-full rounded-2xl border border-[var(--rsf-border)] bg-[var(--rsf-card)] overflow-hidden shadow-xs",
        className
      )}
      aria-busy="true"
    >
      {hasFilters && (
        <div className="border-b border-[var(--rsf-border)]/60 bg-[var(--rsf-muted)]/30 px-6 py-4 flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <SkeletonLoader variant="text" className="h-5 w-32" />
            <SkeletonLoader variant="rectangular" className="h-5 w-16 rounded-full" />
          </div>
          <div className="flex items-center gap-3">
            <SkeletonLoader variant="rectangular" className="h-9 w-52 rounded-lg" />
            <SkeletonLoader variant="rectangular" className="h-9 w-24 rounded-lg" />
          </div>
        </div>
      )}
      <div className="p-4 space-y-3.5">
        {Array.from({ length: rows }).map((_, rIdx) => (
          <div
            key={rIdx}
            className="flex items-center gap-4 py-2 border-b border-[var(--rsf-border)]/30 last:border-0"
          >
            {Array.from({ length: columns }).map((_, cIdx) => (
              <SkeletonLoader
                key={cIdx}
                variant="text"
                className={cn(
                  "h-4",
                  cIdx === 0 ? "w-1/4" : cIdx === columns - 1 ? "w-20 ml-auto" : "flex-1"
                )}
              />
            ))}
          </div>
        ))}
      </div>
    </div>
  );
}
