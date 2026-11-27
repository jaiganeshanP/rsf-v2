import { SkeletonCard, SkeletonTable } from "@/components/ui/skeleton";

export default function MeLoading() {
  return (
    <div className="space-y-6 animate-pulse" aria-busy="true">
      {/* Profile Header Skeleton */}
      <div className="rounded-2xl border border-[var(--rsf-border)] bg-[var(--rsf-card)] p-6 space-y-4">
        <div className="flex items-center gap-4">
          <div className="h-16 w-16 rounded-full bg-[var(--rsf-muted)]" />
          <div className="space-y-2 flex-1">
            <div className="h-6 w-48 rounded bg-[var(--rsf-muted)]" />
            <div className="h-4 w-72 rounded bg-[var(--rsf-muted)]/70" />
          </div>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <SkeletonCard rows={2} />
        <SkeletonCard rows={2} />
        <SkeletonCard rows={2} />
        <SkeletonCard rows={2} />
      </div>

      {/* Skills Matrix / Table */}
      <SkeletonTable columns={4} rows={6} />
    </div>
  );
}
