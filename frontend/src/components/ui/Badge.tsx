"use client";

import React, { type HTMLAttributes, type ReactNode } from "react";
import { cn } from "@/components/lib/utils";

export interface BadgeProps extends HTMLAttributes<HTMLSpanElement> {
  variant?: "default" | "secondary" | "success" | "warning" | "danger" | "info" | "outline";
  size?: "sm" | "md";
  icon?: ReactNode;
}

export function Badge({
  className,
  variant = "default",
  size = "md",
  icon,
  children,
  ...props
}: BadgeProps) {
  const variantStyles = {
    default: "bg-[var(--rsf-accent-soft)] text-[var(--rsf-accent-text)] border-[var(--rsf-accent-border)]",
    secondary: "bg-[var(--rsf-muted)] text-[var(--rsf-text-primary)] border-[var(--rsf-border)]",
    success: "bg-[var(--rsf-success-surface)] text-[var(--rsf-success-text)] border-[var(--rsf-success)]/40",
    warning: "bg-[var(--rsf-warning-surface)] text-[var(--rsf-warning-text)] border-[var(--rsf-warning)]/40",
    danger: "bg-[var(--rsf-danger-surface)] text-[var(--rsf-danger-text)] border-[var(--rsf-danger)]/40",
    info: "bg-[var(--rsf-info-surface)] text-[var(--rsf-info-text)] border-[var(--rsf-info)]/40",
    outline: "bg-transparent text-[var(--rsf-text-secondary)] border-[var(--rsf-border)]",
  };

  const sizeStyles = {
    sm: "px-2 py-0.5 text-[11px] gap-1 rounded",
    md: "px-2.5 py-1 text-xs gap-1.5 rounded-md",
  };

  return (
    <span
      className={cn(
        "inline-flex items-center font-medium border select-none transition-colors",
        variantStyles[variant],
        sizeStyles[size],
        className
      )}
      {...props}
    >
      {icon}
      {children}
    </span>
  );
}
