import { SkeletonCard, SkeletonTable } from "@/components/ui/skeleton";

export default function IntelligenceLoading() {
  return (
    <div className="space-y-6 animate-pulse" aria-busy="true">
      <div className="rounded-2xl border border-[var(--rsf-border)] bg-[var(--rsf-card)] p-6 space-y-3">
        <div className="h-7 w-72 rounded-md bg-[var(--rsf-muted)]" />
        <div className="h-4 w-96 rounded-md bg-[var(--rsf-muted)]/70" />
      </div>
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <SkeletonCard rows={3} />
        <SkeletonCard rows={3} />
        <SkeletonCard rows={3} />
      </div>
      <SkeletonTable columns={6} rows={7} />
    </div>
  );
}
