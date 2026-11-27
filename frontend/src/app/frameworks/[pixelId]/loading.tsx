import { SkeletonCard, SkeletonTable } from "@/components/ui/skeleton";

export default function FrameworkDetailLoading() {
  return (
    <div className="space-y-6 animate-pulse" aria-busy="true">
      <div className="rounded-2xl border border-[var(--rsf-border)] bg-[var(--rsf-card)] p-6 space-y-4">
        <div className="flex items-center justify-between">
          <div className="space-y-2">
            <div className="h-7 w-72 rounded-md bg-[var(--rsf-muted)]" />
            <div className="h-4 w-48 rounded-md bg-[var(--rsf-muted)]/70" />
          </div>
          <div className="h-9 w-32 rounded-lg bg-[var(--rsf-muted)]" />
        </div>
      </div>
      <div className="grid grid-cols-1 lg:grid-cols-5 gap-3">
        {Array.from({ length: 5 }).map((_, i) => (
          <SkeletonCard key={i} rows={4} />
        ))}
      </div>
      <SkeletonTable columns={5} rows={6} />
    </div>
  );
}
