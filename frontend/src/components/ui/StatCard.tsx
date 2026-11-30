"use client";

import React, { type ReactNode } from "react";
import { TrendingUp, TrendingDown } from "lucide-react";
import { cn } from "@/components/lib/utils";

export interface StatCardProps {
  label: string;
  value: string | number;
  change?: string | number;
  trend?: "up" | "down" | "neutral";
  helperText?: string;
  icon?: ReactNode;
  className?: string;
  onClick?: () => void;
}

export function StatCard({
  label,
  value,
  change,
  trend = "neutral",
  helperText,
  icon,
  className,
  onClick,
}: StatCardProps) {
  return (
    <div
      onClick={onClick}
      className={cn(
        "rounded-card border border-[var(--rsf-border)] bg-[var(--rsf-card)] p-5 shadow-xs transition-all duration-180",
        onClick && "cursor-pointer rsf-card-lift",
        className
      )}
    >
      <div className="flex items-center justify-between">
        <span className="text-xs font-bold text-[var(--rsf-text-secondary)] uppercase tracking-wider">
          {label}
        </span>
        {icon && (
          <div className="flex h-8 w-8 items-center justify-center rounded-control bg-[var(--rsf-accent-soft)] text-[var(--rsf-accent-text)]">
            {icon}
          </div>
        )}
      </div>

      <div className="mt-3 flex items-baseline gap-2.5">
        <span className="text-2xl font-black tracking-tight text-[var(--rsf-text-primary)]">
          {value}
        </span>
        {change !== undefined && (
          <span
            className={cn(
              "inline-flex items-center gap-0.5 text-xs font-bold px-1.5 py-0.5 rounded",
              trend === "up" && "bg-[var(--rsf-success-surface)] text-[var(--rsf-success-text)]",
              trend === "down" && "bg-[var(--rsf-danger-surface)] text-[var(--rsf-danger-text)]",
              trend === "neutral" && "bg-[var(--rsf-muted)] text-[var(--rsf-text-secondary)]"
            )}
          >
            {trend === "up" && <TrendingUp className="h-3 w-3" />}
            {trend === "down" && <TrendingDown className="h-3 w-3" />}
            {change}
          </span>
        )}
      </div>

      {helperText && (
        <p className="mt-1.5 text-xs text-[var(--rsf-text-secondary)] leading-normal">{helperText}</p>
      )}
    </div>
  );
}
