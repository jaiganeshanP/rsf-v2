"use client";

import React, { forwardRef, type ButtonHTMLAttributes } from "react";
import { Loader2 } from "lucide-react";
import { useMotion } from "./MotionProvider";
import { cn } from "@/components/lib/utils";

export interface LoadingButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  loading?: boolean;
  loadingText?: string;
  variant?: "primary" | "secondary" | "outline" | "ghost" | "danger";
  size?: "sm" | "md" | "lg";
  icon?: React.ReactNode;
}

export const LoadingButton = forwardRef<HTMLButtonElement, LoadingButtonProps>(
  (
    {
      children,
      loading = false,
      loadingText,
      disabled,
      variant = "primary",
      size = "md",
      icon,
      className,
      ...props
    },
    ref
  ) => {
    const { reducedMotion } = useMotion();

    const variantStyles = {
      primary:
        "bg-[var(--rsf-accent)] text-[#302925] border border-[var(--rsf-accent-border)] hover:bg-[var(--rsf-accent-hover)] shadow-xs",
      secondary:
        "bg-[var(--rsf-card)] text-[var(--rsf-text-primary)] border border-[var(--rsf-border)] hover:bg-[var(--rsf-muted)] hover:border-[var(--rsf-accent-border)]",
      outline:
        "bg-transparent text-[var(--rsf-text-primary)] border border-[var(--rsf-border)] hover:bg-[var(--rsf-accent-soft)] hover:border-[var(--rsf-accent-border)]",
      ghost:
        "bg-transparent text-[var(--rsf-text-secondary)] border border-transparent hover:bg-[var(--rsf-accent-soft)] hover:text-[var(--rsf-text-primary)]",
      danger:
        "bg-rose-600 text-white border border-rose-700 hover:bg-rose-700 shadow-xs",
    };

    const sizeStyles = {
      sm: "h-8 px-3 text-xs gap-1.5 rounded-lg",
      md: "h-9.5 px-4 text-xs font-semibold gap-2 rounded-lg",
      lg: "h-11 px-5 text-sm font-semibold gap-2.5 rounded-xl",
    };

    return (
      <button
        ref={ref}
        disabled={disabled || loading}
        aria-busy={loading}
        className={cn(
          "relative inline-flex items-center justify-center font-semibold select-none cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--rsf-accent)] focus-visible:ring-offset-1 disabled:opacity-50 disabled:cursor-not-allowed disabled:pointer-events-none",
          !reducedMotion && "transition-all duration-150 active:scale-[0.98]",
          variantStyles[variant],
          sizeStyles[size],
          className
        )}
        {...props}
      >
        {loading && (
          <Loader2
            className={cn(
              "h-4 w-4 animate-spin shrink-0",
              variant === "primary" ? "text-[#302925]" : "text-current"
            )}
            aria-hidden="true"
          />
        )}
        {!loading && icon && <span className="shrink-0">{icon}</span>}
        <span>{loading ? loadingText || children : children}</span>
      </button>
    );
  }
);

LoadingButton.displayName = "LoadingButton";
