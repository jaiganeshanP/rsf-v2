"use client";

import { Check, Cloud, Loader2 } from "lucide-react";
import { cn } from "@/components/lib/utils";

export type SavingState = "idle" | "saving" | "saved" | "unsaved" | "error";

interface SavingIndicatorProps {
  state: SavingState;
  className?: string;
}

export function SavingIndicator({ state, className }: SavingIndicatorProps) {
  if (state === "idle") return null;

  return (
    <div
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-[11px] font-medium transition-all duration-150",
        state === "saving" && "bg-amber-50 text-amber-800 dark:bg-amber-950/40 dark:text-amber-300",
        state === "saved" && "bg-emerald-50 text-emerald-800 dark:bg-emerald-950/40 dark:text-emerald-300",
        state === "unsaved" && "bg-slate-100 text-slate-700 dark:bg-zinc-800 dark:text-zinc-300",
        state === "error" && "bg-rose-50 text-rose-800 dark:bg-rose-950/40 dark:text-rose-300",
        className
      )}
      role="status"
      aria-live="polite"
    >
      {state === "saving" && (
        <>
          <Loader2 className="h-3 w-3 animate-spin text-amber-600" />
          <span>Saving…</span>
        </>
      )}
      {state === "saved" && (
        <>
          <Check className="h-3 w-3 text-emerald-600 stroke-[2.5]" />
          <span>All changes saved</span>
        </>
      )}
      {state === "unsaved" && (
        <>
          <Cloud className="h-3 w-3 text-slate-500" />
          <span>Unsaved changes</span>
        </>
      )}
      {state === "error" && (
        <>
          <span className="h-1.5 w-1.5 rounded-full bg-rose-600" />
          <span>Failed to save</span>
        </>
      )}
    </div>
  );
}
