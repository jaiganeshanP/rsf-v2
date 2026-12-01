"use client";

import React, { forwardRef, type ButtonHTMLAttributes, type ReactNode } from "react";
import { Loader2 } from "lucide-react";
import { cn } from "@/components/lib/utils";

export interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "secondary" | "outline" | "ghost" | "destructive";
  size?: "sm" | "md" | "lg" | "icon";
  isLoading?: boolean;
  leftIcon?: ReactNode;
  rightIcon?: ReactNode;
}

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  (
    {
      className,
      variant = "primary",
      size = "md",
      isLoading = false,
      leftIcon,
      rightIcon,
      disabled,
      children,
      ...props
    },
    ref
  ) => {
    const baseStyles =
      "inline-flex items-center justify-center font-semibold tracking-[-0.01em] transition-all duration-200 ease-out focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--rsf-accent)] focus-visible:ring-offset-2 disabled:opacity-50 disabled:pointer-events-none select-none cursor-pointer active:scale-[0.985]";

    const variantStyles = {
      primary:
        "bg-[var(--rsf-accent)] text-[var(--rsf-accent-fg)] hover:bg-[var(--rsf-accent-hover)] border border-[var(--rsf-accent-border)] shadow-[0_1px_2px_rgba(48,41,37,0.10),inset_0_1px_0_rgba(255,255,255,0.38)] hover:shadow-[0_6px_16px_-4px_rgba(140,94,53,0.28),inset_0_1px_0_rgba(255,255,255,0.45)]",
      secondary:
        "bg-[var(--rsf-card)] text-[var(--rsf-text-primary)] hover:bg-[var(--rsf-surface-elevated)] border border-[var(--rsf-border)] shadow-[0_1px_2px_rgba(48,41,37,0.04)] hover:border-[var(--rsf-accent-border)]",
      outline:
        "bg-transparent text-[var(--rsf-text-primary)] hover:bg-[var(--rsf-accent-soft)] border border-[var(--rsf-border)] hover:border-[var(--rsf-accent-border)]",
      ghost:
        "bg-transparent text-[var(--rsf-text-secondary)] hover:text-[var(--rsf-text-primary)] hover:bg-[var(--rsf-accent-soft)] border border-transparent",
      destructive:
        "bg-[var(--rsf-danger)] text-white hover:opacity-90 border border-transparent shadow-xs",
    };

    const sizeStyles = {
      sm: "h-8 px-3 text-xs rounded-lg gap-1.5",
      md: "h-10 px-4 text-sm rounded-[10px] gap-2",
      lg: "h-11 px-5 text-base rounded-xl gap-2.5",
      icon: "h-9 w-9 p-0 rounded-[10px] justify-center",
    };

    return (
      <button
        ref={ref}
        disabled={disabled || isLoading}
        className={cn(baseStyles, variantStyles[variant], sizeStyles[size], className)}
        {...props}
      >
        {isLoading ? (
          <Loader2 className="h-4 w-4 animate-spin shrink-0 text-current" />
        ) : (
          leftIcon
        )}
        {children}
        {!isLoading && rightIcon}
      </button>
    );
  }
);

Button.displayName = "Button";
