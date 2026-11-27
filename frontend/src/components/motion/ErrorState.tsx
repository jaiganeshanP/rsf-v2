"use client";

import { AlertTriangle, WifiOff, RotateCcw } from "lucide-react";
import { useMotion } from "./MotionProvider";
import { cn } from "@/components/lib/utils";

interface ErrorStateProps {
  title?: string;
  message?: string;
  onRetry?: () => void;
  showOfflineNotice?: boolean;
  preservedInputNote?: boolean;
  className?: string;
}

export function ErrorState({
  title = "Operation Could Not Be Completed",
  message = "An error occurred while connecting to the backend services. Your form inputs and current state have been preserved.",
  onRetry,
  showOfflineNotice = true,
  preservedInputNote = true,
  className,
}: ErrorStateProps) {
  const { isOnline, reducedMotion } = useMotion();

  return (
    <div
      className={cn(
        "rounded-2xl border border-rose-300 bg-rose-50/70 p-6 text-center dark:border-rose-900/60 dark:bg-rose-950/20 space-y-4 shadow-sm",
        !reducedMotion && "animate-in fade-in duration-200",
        className
      )}
      role="alert"
    >
      <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-rose-100 text-rose-600 dark:bg-rose-900/40 dark:text-rose-400">
        {!isOnline && showOfflineNotice ? (
          <WifiOff className="h-6 w-6" />
        ) : (
          <AlertTriangle className="h-6 w-6" />
        )}
      </div>

      <div className="max-w-md mx-auto space-y-1">
        <h3 className="text-sm font-bold text-rose-900 dark:text-rose-200">
          {!isOnline && showOfflineNotice ? "Network Connection Lost" : title}
        </h3>
        <p className="text-xs text-rose-700 dark:text-rose-300 leading-relaxed">
          {!isOnline && showOfflineNotice
            ? "You appear to be offline. Please check your internet connection before retrying."
            : message}
        </p>
        {preservedInputNote && (
          <p className="text-[11px] font-medium text-rose-600/80 dark:text-rose-400/80 pt-1">
            ✓ Your entered inputs and drafted changes have been safely preserved.
          </p>
        )}
      </div>

      {onRetry && (
        <div className="pt-2">
          <button
            type="button"
            onClick={onRetry}
            className="rsf-btn bg-rose-600 text-white hover:bg-rose-700 shadow-xs text-xs gap-1.5"
          >
            <RotateCcw className="h-3.5 w-3.5" />
            <span>Retry Request</span>
          </button>
        </div>
      )}
    </div>
  );
}
