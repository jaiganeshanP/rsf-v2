"use client";

import React from "react";
import { FolderSearch, Plus, ArrowRight } from "lucide-react";
import { useMotion } from "./MotionProvider";
import { cn } from "@/components/lib/utils";

interface EmptyStateProps {
  icon?: React.ReactNode;
  title: string;
  description: string;
  actionLabel?: string;
  onAction?: () => void;
  actionHref?: string;
  className?: string;
}

export function EmptyState({
  icon,
  title,
  description,
  actionLabel,
  onAction,
  actionHref,
  className,
}: EmptyStateProps) {
  const { reducedMotion } = useMotion();

  return (
    <div
      className={cn(
        "flex flex-col items-center justify-center rounded-2xl border border-dashed border-[var(--rsf-border)] bg-[var(--rsf-card)]/50 p-8 text-center space-y-4 shadow-2xs",
        !reducedMotion && "animate-in fade-in duration-200",
        className
      )}
      role="region"
      aria-label={title}
    >
      <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-[var(--rsf-accent-soft)] text-[var(--rsf-accent-text)] shadow-xs">
        {icon || <FolderSearch className="h-7 w-7" />}
      </div>

      <div className="max-w-md space-y-1">
        <h3 className="text-sm font-bold text-[var(--rsf-text-primary)]">{title}</h3>
        <p className="text-xs text-[var(--rsf-text-secondary)] leading-relaxed">
          {description}
        </p>
      </div>

      {actionLabel && (
        <div className="pt-2">
          {actionHref ? (
            <a href={actionHref} className="rsf-btn rsf-btn-primary text-xs gap-1.5">
              <span>{actionLabel}</span>
              <ArrowRight className="h-3.5 w-3.5" />
            </a>
          ) : (
            <button
              type="button"
              onClick={onAction}
              className="rsf-btn rsf-btn-primary text-xs gap-1.5"
            >
              <span>{actionLabel}</span>
              <Plus className="h-3.5 w-3.5" />
            </button>
          )}
        </div>
      )}
    </div>
  );
}
