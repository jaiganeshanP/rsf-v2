import { Skeleton } from "./Skeleton";
import { SkeletonCard } from "./SkeletonCard";
import { SkeletonTable } from "./SkeletonTable";
import { cn } from "@/components/lib/utils";

interface SkeletonDashboardProps {
  className?: string;
  metricCardsCount?: number;
  hasTable?: boolean;
}

export function SkeletonDashboard({
  className,
  metricCardsCount = 4,
  hasTable = true,
}: SkeletonDashboardProps) {
  return (
    <div className={cn("space-y-6 p-6 max-w-7xl mx-auto", className)} aria-busy="true">
      {/* Header Banner Skeleton */}
      <div className="rounded-2xl border border-[var(--rsf-border)] bg-[var(--rsf-card)] p-6 space-y-3">
        <div className="flex items-center justify-between">
          <div className="space-y-2">
            <Skeleton className="h-7 w-64" />
            <Skeleton className="h-4 w-96" />
          </div>
          <Skeleton className="h-10 w-32 rounded-lg" />
        </div>
      </div>

      {/* Metrics Row Skeleton */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {Array.from({ length: metricCardsCount }).map((_, i) => (
          <SkeletonCard key={i} rows={2} />
        ))}
      </div>

      {/* Main Content Area */}
      {hasTable && <SkeletonTable columns={5} rows={5} />}
    </div>
  );
}
