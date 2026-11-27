"use client";

import { FileText, CheckCircle2, AlertCircle, X, RotateCcw } from "lucide-react";
import { cn } from "@/components/lib/utils";

export interface UploadProgressProps {
  fileName: string;
  fileSize?: string;
  progress: number; // 0 to 100
  status: "uploading" | "validating" | "success" | "error";
  errorMessage?: string;
  onCancel?: () => void;
  onRetry?: () => void;
  className?: string;
}

export function UploadProgress({
  fileName,
  fileSize,
  progress,
  status,
  errorMessage,
  onCancel,
  onRetry,
  className,
}: UploadProgressProps) {
  const isDone = status === "success";
  const isError = status === "error";

  return (
    <div
      className={cn(
        "rounded-xl border border-[var(--rsf-border)] bg-[var(--rsf-card)] p-4 shadow-xs space-y-3",
        isError && "border-rose-300 dark:border-rose-900/50 bg-rose-50/50 dark:bg-rose-950/20",
        className
      )}
    >
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div
            className={cn(
              "flex h-9 w-9 items-center justify-center rounded-lg text-white",
              isDone
                ? "bg-emerald-600"
                : isError
                ? "bg-rose-600"
                : "bg-[var(--rsf-accent)] text-[#302925]"
            )}
          >
            {isDone ? (
              <CheckCircle2 className="h-5 w-5" />
            ) : isError ? (
              <AlertCircle className="h-5 w-5" />
            ) : (
              <FileText className="h-5 w-5" />
            )}
          </div>
          <div>
            <p className="text-xs font-bold text-[var(--rsf-text-primary)] truncate max-w-xs">
              {fileName}
            </p>
            <p className="text-[11px] text-[var(--rsf-text-secondary)]">
              {status === "uploading"
                ? `Uploading ${fileSize ? `(${fileSize})` : ""}…`
                : status === "validating"
                ? "Validating schema & duplicate rows…"
                : status === "success"
                ? "Upload & validation complete"
                : errorMessage || "Upload failed"}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <span className="text-xs font-mono font-bold text-[var(--rsf-accent-text)]">
            {isDone ? "100%" : isError ? "Failed" : `${Math.round(progress)}%`}
          </span>
          {status === "uploading" && onCancel && (
            <button
              type="button"
              onClick={onCancel}
              className="text-[var(--rsf-text-secondary)] hover:text-[var(--rsf-text-primary)]"
              aria-label="Cancel upload"
            >
              <X className="h-4 w-4" />
            </button>
          )}
          {isError && onRetry && (
            <button
              type="button"
              onClick={onRetry}
              className="inline-flex items-center gap-1 text-xs font-semibold text-rose-600 hover:text-rose-700"
            >
              <RotateCcw className="h-3.5 w-3.5" />
              <span>Retry</span>
            </button>
          )}
        </div>
      </div>

      {/* Progress Line */}
      <div className="h-1.5 w-full rounded-full bg-[var(--rsf-muted)] overflow-hidden">
        <div
          className={cn(
            "h-full transition-all duration-200 ease-out",
            isDone ? "bg-emerald-600" : isError ? "bg-rose-500" : "bg-[var(--rsf-accent)]"
          )}
          style={{ width: `${progress}%` }}
        />
      </div>
    </div>
  );
}
