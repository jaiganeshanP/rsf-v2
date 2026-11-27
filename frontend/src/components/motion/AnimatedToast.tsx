"use client";

import { useEffect } from "react";
import { CheckCircle2, AlertCircle, Info, AlertTriangle, X } from "lucide-react";
import { useMotion } from "./MotionProvider";
import { cn } from "@/components/lib/utils";

export function AnimatedToastContainer() {
  const { toasts, removeToast } = useMotion();

  if (toasts.length === 0) return null;

  return (
    <div
      className="fixed bottom-4 right-4 z-[9999] flex flex-col gap-2.5 max-w-sm w-full pointer-events-none"
      role="region"
      aria-label="Notifications"
    >
      {toasts.map((toast) => (
        <ToastItem key={toast.id} toast={toast} onDismiss={() => removeToast(toast.id)} />
      ))}
    </div>
  );
}

function ToastItem({
  toast,
  onDismiss,
}: {
  toast: {
    id: string;
    title: string;
    description?: string;
    type: "success" | "error" | "info" | "warning";
    duration?: number;
  };
  onDismiss: () => void;
}) {
  const duration = toast.duration ?? 4000;

  useEffect(() => {
    const timer = setTimeout(onDismiss, duration);
    return () => clearTimeout(timer);
  }, [duration, onDismiss]);

  const icons = {
    success: <CheckCircle2 className="h-5 w-5 text-emerald-600 dark:text-emerald-400" />,
    error: <AlertCircle className="h-5 w-5 text-rose-600 dark:text-rose-400" />,
    info: <Info className="h-5 w-5 text-[var(--rsf-accent-text)]" />,
    warning: <AlertTriangle className="h-5 w-5 text-amber-600 dark:text-amber-400" />,
  };

  const borders = {
    success: "border-emerald-300 dark:border-emerald-900/60 bg-[var(--rsf-card)]",
    error: "border-rose-300 dark:border-rose-900/60 bg-[var(--rsf-card)]",
    info: "border-[var(--rsf-accent-border)] bg-[var(--rsf-card)]",
    warning: "border-amber-300 dark:border-amber-900/60 bg-[var(--rsf-card)]",
  };

  return (
    <div
      className={cn(
        "pointer-events-auto flex items-start gap-3 rounded-xl border p-4 shadow-lg motion-safe:animate-in motion-safe:slide-in-from-bottom-3 duration-200 ease-out",
        borders[toast.type]
      )}
      role="status"
    >
      <div className="shrink-0 mt-0.5">{icons[toast.type]}</div>
      <div className="flex-1 space-y-0.5">
        <h4 className="text-xs font-bold text-[var(--rsf-text-primary)]">{toast.title}</h4>
        {toast.description && (
          <p className="text-[11px] text-[var(--rsf-text-secondary)]">{toast.description}</p>
        )}
      </div>
      <button
        type="button"
        onClick={onDismiss}
        className="text-[var(--rsf-text-secondary)] hover:text-[var(--rsf-text-primary)]"
        aria-label="Dismiss toast"
      >
        <X className="h-4 w-4" />
      </button>
    </div>
  );
}
