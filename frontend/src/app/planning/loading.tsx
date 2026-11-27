import { SkeletonCard, SkeletonTable } from "@/components/ui/skeleton";

export default function PlanningLoading() {
  return (
    <div className="space-y-6 animate-pulse" aria-busy="true">
      <div className="rounded-2xl border border-[var(--rsf-border)] bg-[var(--rsf-card)] p-6 space-y-3">
        <div className="h-7 w-64 rounded-md bg-[var(--rsf-muted)]" />
        <div className="h-4 w-80 rounded-md bg-[var(--rsf-muted)]/70" />
      </div>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <SkeletonCard rows={2} />
        <SkeletonCard rows={2} />
        <SkeletonCard rows={2} />
        <SkeletonCard rows={2} />
      </div>
      <SkeletonTable columns={5} rows={5} />
    </div>
  );
}
