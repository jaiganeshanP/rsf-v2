"use client";

import { SkeletonLoader } from "./SkeletonLoader";
import { cn } from "@/components/lib/utils";

interface DashboardSkeletonProps {
  cardsCount?: number;
  hasCharts?: boolean;
  className?: string;
}

export function DashboardSkeleton({
  cardsCount = 4,
  hasCharts = true,
  className,
}: DashboardSkeletonProps) {
  return (
    <div className={cn("space-y-6 w-full animate-pulse", className)} aria-busy="true">
      {/* Banner / Header Skeleton */}
      <div className="rounded-2xl border border-[var(--rsf-border)] bg-[var(--rsf-card)] p-6 space-y-3">
        <div className="flex items-center justify-between">
          <div className="space-y-2">
            <SkeletonLoader variant="text" className="h-7 w-64" />
            <SkeletonLoader variant="text" className="h-4 w-96 opacity-70" />
          </div>
          <SkeletonLoader className="h-10 w-28 rounded-xl" />
        </div>
      </div>

      {/* KPI Cards Row */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {Array.from({ length: cardsCount }).map((_, i) => (
          <div
            key={i}
            className="rounded-2xl border border-[var(--rsf-border)] bg-[var(--rsf-card)] p-5 space-y-3"
          >
            <div className="flex items-center justify-between">
              <SkeletonLoader variant="text" className="h-3 w-24" />
              <SkeletonLoader variant="circular" className="h-8 w-8" />
            </div>
            <SkeletonLoader variant="text" className="h-7 w-20" />
            <SkeletonLoader variant="text" className="h-3 w-36 opacity-70" />
          </div>
        ))}
      </div>

      {/* Charts Section */}
      {hasCharts && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="rounded-2xl border border-[var(--rsf-border)] bg-[var(--rsf-card)] p-6 space-y-4">
            <SkeletonLoader variant="text" className="h-5 w-44" />
            <SkeletonLoader className="h-56 w-full rounded-xl" />
          </div>
          <div className="rounded-2xl border border-[var(--rsf-border)] bg-[var(--rsf-card)] p-6 space-y-4">
            <SkeletonLoader variant="text" className="h-5 w-44" />
            <SkeletonLoader className="h-56 w-full rounded-xl" />
          </div>
        </div>
      )}
    </div>
  );
}
