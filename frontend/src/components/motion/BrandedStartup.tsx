"use client";

import { Sparkles } from "lucide-react";
import { BrandLogo } from "@/components/BrandLogo";
import { useMotion } from "./MotionProvider";
import { cn } from "@/components/lib/utils";

interface BrandedStartupProps {
  message?: string;
  className?: string;
}

export function BrandedStartup({
  message = "Initializing Role Skill Framework…",
  className,
}: BrandedStartupProps) {
  const { reducedMotion } = useMotion();

  return (
    <div
      className={cn(
        "flex min-h-[50vh] flex-col items-center justify-center p-8 space-y-4",
        className
      )}
      role="status"
      aria-live="polite"
    >
      <div className="relative flex items-center justify-center">
        {!reducedMotion && (
          <span
            className="absolute h-20 w-20 rounded-full bg-[var(--rsf-accent)]/20 blur-xl animate-pulse"
            style={{ animationDuration: "2s" }}
          />
        )}
        <div className="relative rounded-2xl border border-[var(--rsf-border)] bg-[var(--rsf-card)] p-4 shadow-md">
          <BrandLogo size="md" />
        </div>
      </div>

      <div className="flex items-center gap-2 text-xs font-semibold text-[var(--rsf-text-secondary)]">
        <Sparkles className="h-4 w-4 animate-spin text-[var(--rsf-accent-text)]" style={{ animationDuration: "3s" }} />
        <span>{message}</span>
      </div>
    </div>
  );
}
