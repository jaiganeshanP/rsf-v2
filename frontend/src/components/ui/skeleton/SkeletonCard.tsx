import { Skeleton } from "./Skeleton";
import { cn } from "@/components/lib/utils";

interface SkeletonCardProps {
  className?: string;
  hasHeader?: boolean;
  rows?: number;
}

export function SkeletonCard({ className, hasHeader = true, rows = 3 }: SkeletonCardProps) {
  return (
    <div
      className={cn(
        "rounded-2xl border border-[var(--rsf-border)] bg-[var(--rsf-card)] p-5 shadow-sm space-y-4",
        className
      )}
      aria-busy="true"
      aria-live="polite"
    >
      {hasHeader && (
        <div className="flex items-center justify-between">
          <div className="space-y-1.5 flex-1">
            <Skeleton className="h-4 w-1/3" />
            <Skeleton className="h-3 w-1/4" />
          </div>
          <Skeleton className="h-8 w-8 rounded-full" />
        </div>
      )}
      <div className="space-y-2.5 pt-1">
        {Array.from({ length: rows }).map((_, i) => (
          <Skeleton
            key={i}
            className="h-3 w-full"
            style={{ width: i === rows - 1 ? "60%" : "100%" }}
          />
        ))}
      </div>
    </div>
  );
}
