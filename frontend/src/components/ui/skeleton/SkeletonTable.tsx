import { Skeleton } from "./Skeleton";
import { cn } from "@/components/lib/utils";

interface SkeletonTableProps {
  columns?: number;
  rows?: number;
  className?: string;
  showHeader?: boolean;
}

export function SkeletonTable({
  columns = 5,
  rows = 6,
  className,
  showHeader = true,
}: SkeletonTableProps) {
  return (
    <div
      className={cn(
        "w-full rounded-2xl border border-[var(--rsf-border)] bg-[var(--rsf-card)] overflow-hidden shadow-sm",
        className
      )}
      aria-busy="true"
      aria-live="polite"
    >
      {showHeader && (
        <div className="border-b border-[var(--rsf-border)] bg-[var(--rsf-muted)]/50 px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Skeleton className="h-5 w-32" />
            <Skeleton className="h-4 w-16 rounded-full" />
          </div>
          <div className="flex items-center gap-2">
            <Skeleton className="h-8 w-48 rounded-lg" />
            <Skeleton className="h-8 w-20 rounded-lg" />
          </div>
        </div>
      )}
      <div className="p-4 space-y-3">
        {Array.from({ length: rows }).map((_, rowIndex) => (
          <div
            key={rowIndex}
            className="flex items-center gap-4 py-2 border-b border-[var(--rsf-border)]/40 last:border-0"
          >
            {Array.from({ length: columns }).map((_, colIndex) => (
              <Skeleton
                key={colIndex}
                className={cn(
                  "h-4",
                  colIndex === 0
                    ? "w-1/4"
                    : colIndex === columns - 1
                    ? "w-20 ml-auto"
                    : "flex-1"
                )}
              />
            ))}
          </div>
        ))}
      </div>
    </div>
  );
}
