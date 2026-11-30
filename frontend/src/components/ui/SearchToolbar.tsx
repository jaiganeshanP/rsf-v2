"use client";

import React, { type ReactNode } from "react";
import { Search } from "lucide-react";
import { cn } from "@/components/lib/utils";

export interface SearchToolbarProps {
  query: string;
  onQueryChange: (val: string) => void;
  placeholder?: string;
  filters?: ReactNode;
  actions?: ReactNode;
  className?: string;
}

export function SearchToolbar({
  query,
  onQueryChange,
  placeholder = "Search…",
  filters,
  actions,
  className,
}: SearchToolbarProps) {
  return (
    <div className={cn("flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between mb-4", className)}>
      <div className="flex flex-1 flex-wrap items-center gap-3">
        <div className="relative min-w-[240px] max-w-sm flex-1">
          <Search className="absolute left-3 top-2.5 h-4 w-4 text-[var(--rsf-text-secondary)] pointer-events-none" />
          <input
            type="text"
            value={query}
            onChange={(e) => onQueryChange(e.target.value)}
            placeholder={placeholder}
            aria-label={placeholder}
            className="h-9 w-full rounded-control border border-[var(--rsf-border)] bg-[var(--rsf-muted)] pl-9 pr-3 text-sm text-[var(--rsf-text-primary)] placeholder:text-[var(--rsf-text-secondary)]/60 focus:border-[var(--rsf-accent-hover)] focus:outline-none focus:ring-2 focus:ring-[var(--rsf-accent-soft)] transition-colors"
          />
        </div>
        {filters}
      </div>

      {actions && (
        <div className="flex items-center gap-2 shrink-0">
          {actions}
        </div>
      )}
    </div>
  );
}
