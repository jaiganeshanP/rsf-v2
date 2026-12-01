"use client";

import React, { forwardRef, type InputHTMLAttributes, type ReactNode } from "react";
import { cn } from "@/components/lib/utils";

export interface InputProps extends InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  helperText?: string;
  error?: string;
  leftIcon?: ReactNode;
  rightIcon?: ReactNode;
}

export const Input = forwardRef<HTMLInputElement, InputProps>(
  (
    {
      className,
      type = "text",
      label,
      helperText,
      error,
      leftIcon,
      rightIcon,
      id,
      disabled,
      ...props
    },
    ref
  ) => {
    const inputId = id || (label ? label.toLowerCase().replace(/\s+/g, "-") : undefined);

    return (
      <div className="w-full space-y-1.5">
        {label && (
          <label
            htmlFor={inputId}
            className="block text-xs font-semibold text-[var(--rsf-text-secondary)]"
          >
            {label}
            {props.required && <span className="ml-1 text-[var(--rsf-danger)]">*</span>}
          </label>
        )}
        <div className="relative flex items-center">
          {leftIcon && (
            <div className="pointer-events-none absolute left-3 flex items-center text-[var(--rsf-text-secondary)]">
              {leftIcon}
            </div>
          )}
          <input
            id={inputId}
            type={type}
            ref={ref}
            disabled={disabled}
            aria-invalid={Boolean(error)}
            className={cn(
              "h-10 w-full rounded-[10px] border bg-white/80 dark:bg-[var(--rsf-muted)] px-3.5 text-sm text-[var(--rsf-text-primary)] placeholder:text-[var(--rsf-text-muted)]/75 shadow-[inset_0_1px_2px_rgba(48,41,37,0.03)] transition-all duration-200 focus:bg-white/95 dark:focus:bg-[var(--rsf-surface-elevated)] focus:outline-none focus:border-[var(--rsf-accent-hover)] focus:ring-[3px] focus:ring-[var(--rsf-accent-soft)] disabled:cursor-not-allowed disabled:opacity-50",
              error
                ? "border-[var(--rsf-danger)] focus:border-[var(--rsf-danger)] focus:ring-[var(--rsf-danger)]/20"
                : "border-[var(--rsf-border)] hover:border-[var(--rsf-accent-border)]",
              leftIcon ? "pl-9" : "",
              rightIcon ? "pr-10" : "",
              className
            )}
            {...props}
          />
          {rightIcon && (
            <div className="absolute right-3 flex items-center text-[var(--rsf-text-secondary)]">
              {rightIcon}
            </div>
          )}
        </div>
        {error ? (
          <p className="text-xs text-[var(--rsf-danger)]">{error}</p>
        ) : helperText ? (
          <p className="text-xs text-[var(--rsf-text-secondary)]">{helperText}</p>
        ) : null}
      </div>
    );
  }
);

Input.displayName = "Input";
