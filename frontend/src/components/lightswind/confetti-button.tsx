"use client";

import React from "react";
import { cn } from "@/components/lib/utils";

const VARIANT_CLASSES = {
  default: "bg-[#2563eb] text-white hover:bg-[#1d4ed8]",
  secondary: "border border-slate-300 bg-slate-100 text-slate-900 hover:bg-slate-200",
  outline: "border border-slate-300 bg-white text-slate-800 hover:bg-slate-50",
  ghost: "hover:bg-slate-100 text-slate-800",
  link: "text-[#2563eb] underline-offset-4 hover:underline",
  gradient: "bg-[#2563eb] text-white hover:bg-[#1d4ed8]",
} as const;

const SIZE_CLASSES = {
  default: "h-10 px-4 py-2 rounded-lg text-sm",
  sm: "h-8 px-3 py-1 rounded-md text-xs",
  lg: "h-12 px-6 py-3 rounded-lg text-base",
  xl: "h-14 px-8 py-4 rounded-xl text-lg",
  icon: "h-10 w-10 rounded-full",
  pill: "h-10 px-6 py-2 rounded-full text-sm",
} as const;

export function confettiButtonVariants({
  variant = "default",
  size = "default",
}: {
  variant?: keyof typeof VARIANT_CLASSES;
  size?: keyof typeof SIZE_CLASSES;
  animation?: string;
} = {}): string {
  return cn(
    "inline-flex items-center justify-center gap-2 font-semibold focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-600 focus-visible:ring-offset-2 disabled:opacity-50 disabled:pointer-events-none",
    VARIANT_CLASSES[variant],
    SIZE_CLASSES[size],
  );
}

export interface ConfettiButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: keyof typeof VARIANT_CLASSES;
  size?: keyof typeof SIZE_CLASSES;
  animation?: string;
  asChild?: boolean;
  icon?: React.ReactNode;
  iconPosition?: "left" | "right";
  loading?: boolean;
  confettiOptions?: Record<string, unknown>;
  autoConfetti?: boolean;
  triggerOnHover?: boolean;
}

/**
 * Clean stationary action button (confetti/bounce animations removed).
 */
const ConfettiButton = React.forwardRef<HTMLButtonElement, ConfettiButtonProps>(
  (
    {
      className,
      variant = "default",
      size = "default",
      children,
      icon,
      iconPosition = "left",
      loading = false,
      disabled,
      ...restProps
    },
    ref,
  ) => {
    const {
      animation: _animation,
      asChild: _asChild,
      confettiOptions: _confettiOptions,
      autoConfetti: _autoConfetti,
      triggerOnHover: _triggerOnHover,
      ...props
    } = restProps;
    void _animation;
    void _asChild;
    void _confettiOptions;
    void _autoConfetti;
    void _triggerOnHover;
    return (
      <button
        ref={ref}
        className={cn(confettiButtonVariants({ variant, size }), className)}
        disabled={loading || disabled}
        {...props}
      >
        {!loading && icon && iconPosition === "left" && <span>{icon}</span>}
        {children}
        {!loading && icon && iconPosition === "right" && <span>{icon}</span>}
      </button>
    );
  },
);

ConfettiButton.displayName = "ConfettiButton";

export { ConfettiButton };
