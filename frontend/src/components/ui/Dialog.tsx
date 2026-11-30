"use client";

import React, { useEffect, useRef, type ReactNode } from "react";
import { X } from "lucide-react";
import { cn } from "@/components/lib/utils";

export interface DialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  title: string;
  description?: string;
  children: ReactNode;
  footer?: ReactNode;
  maxWidth?: "sm" | "md" | "lg" | "xl" | "2xl";
}

export function Dialog({
  open,
  onOpenChange,
  title,
  description,
  children,
  footer,
  maxWidth = "md",
}: DialogProps) {
  const dialogRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!open) return;
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") onOpenChange(false);
    };
    document.addEventListener("keydown", handleKeyDown);
    document.body.style.overflow = "hidden";
    return () => {
      document.removeEventListener("keydown", handleKeyDown);
      document.body.style.overflow = "";
    };
  }, [open, onOpenChange]);

  if (!open) return null;

  const maxWidthStyles = {
    sm: "max-w-sm",
    md: "max-w-md",
    lg: "max-w-lg",
    xl: "max-w-xl",
    "2xl": "max-w-2xl",
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      {/* Backdrop */}
      <div
        className="fixed inset-0 bg-black/45 backdrop-blur-xs transition-opacity"
        onClick={() => onOpenChange(false)}
      />

      {/* Dialog Window */}
      <div
        ref={dialogRef}
        role="dialog"
        aria-modal="true"
        aria-labelledby="dialog-title"
        aria-describedby={description ? "dialog-description" : undefined}
        className={cn(
          "relative w-full rounded-card border border-[var(--rsf-border)] bg-[var(--rsf-card)] p-6 text-[var(--rsf-text-primary)] shadow-2xl transition-all duration-200 z-10",
          maxWidthStyles[maxWidth]
        )}
      >
        <div className="flex items-start justify-between pb-3">
          <div>
            <h2 id="dialog-title" className="text-lg font-bold tracking-tight text-[var(--rsf-text-primary)]">
              {title}
            </h2>
            {description && (
              <p id="dialog-description" className="mt-1 text-xs text-[var(--rsf-text-secondary)]">
                {description}
              </p>
            )}
          </div>
          <button
            type="button"
            onClick={() => onOpenChange(false)}
            aria-label="Close dialog"
            className="rounded-control p-1 text-[var(--rsf-text-secondary)] hover:bg-[var(--rsf-accent-soft)] hover:text-[var(--rsf-text-primary)] transition-colors cursor-pointer"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <div className="py-3 text-sm text-[var(--rsf-text-primary)]">{children}</div>

        {footer && (
          <div className="mt-4 flex items-center justify-end gap-3 pt-3 border-t border-[var(--rsf-border)]/60">
            {footer}
          </div>
        )}
      </div>
    </div>
  );
}
