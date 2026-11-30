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
      "inline-flex items-center justify-center font-semibold transition-all duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--rsf-accent)] focus-visible:ring-offset-2 disabled:opacity-50 disabled:pointer-events-none select-none cursor-pointer active:scale-[0.98]";

    const variantStyles = {
      primary:
        "bg-[var(--rsf-accent)] text-[var(--rsf-accent-fg)] hover:bg-[var(--rsf-accent-hover)] border border-[var(--rsf-accent-border)] shadow-xs",
      secondary:
        "bg-[var(--rsf-card)] text-[var(--rsf-text-primary)] hover:bg-[var(--rsf-muted)] border border-[var(--rsf-border)] shadow-2xs",
      outline:
        "bg-transparent text-[var(--rsf-text-primary)] hover:bg-[var(--rsf-accent-soft)] border border-[var(--rsf-border)]",
      ghost:
        "bg-transparent text-[var(--rsf-text-secondary)] hover:text-[var(--rsf-text-primary)] hover:bg-[var(--rsf-accent-soft)] border border-transparent",
      destructive:
        "bg-[var(--rsf-danger)] text-white hover:opacity-90 border border-transparent shadow-xs",
    };

    const sizeStyles = {
      sm: "h-8 px-2.5 text-xs rounded-control gap-1.5",
      md: "h-9 px-3.5 text-sm rounded-control gap-2",
      lg: "h-11 px-5 text-base rounded-control gap-2.5",
      icon: "h-9 w-9 p-0 rounded-control justify-center",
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
