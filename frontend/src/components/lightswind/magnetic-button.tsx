"use client";

import { forwardRef, type ButtonHTMLAttributes } from "react";

export type MagneticButtonVariant =
  | "default"
  | "primary"
  | "secondary"
  | "outline"
  | "ghost";
export type MagneticButtonSize = "sm" | "md" | "lg";

export interface MagneticButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: MagneticButtonVariant;
  size?: MagneticButtonSize;
  strength?: number;
}

const VARIANT_CLASSES: Record<MagneticButtonVariant, string> = {
  default:
    "bg-indigo-600 text-white shadow-sm hover:bg-indigo-700 focus-visible:ring-indigo-600",
  primary:
    "bg-[#2563eb] text-white shadow-sm hover:bg-[#1d4ed8] focus-visible:ring-[#2563eb]",
  secondary:
    "bg-teal-600 text-white shadow-sm hover:bg-teal-700 focus-visible:ring-teal-600",
  outline:
    "border border-slate-300 bg-slate-50 text-slate-800 hover:border-indigo-300 hover:bg-indigo-50 focus-visible:ring-indigo-600",
  ghost:
    "bg-transparent text-slate-700 hover:bg-slate-100 focus-visible:ring-indigo-600",
};

const SIZE_CLASSES: Record<MagneticButtonSize, string> = {
  sm: "rounded-lg px-3 py-1.5 text-xs font-medium",
  md: "rounded-lg px-4 py-2 text-xs font-semibold",
  lg: "rounded-lg px-5 py-2.5 text-sm font-semibold",
};

/**
 * Clean stationary button (cursor-pull movement removed).
 */
export const MagneticButton = forwardRef<HTMLButtonElement, MagneticButtonProps>(
  function MagneticButton(
    {
      children,
      variant,
      size,
      className = "",
      disabled,
      strength,
      ...rest
    },
    ref,
  ) {
    void strength;
    const variantCls = variant ? VARIANT_CLASSES[variant] : "";
    const sizeCls = size ? SIZE_CLASSES[size] : "";
    const baseCls =
      "inline-flex items-center justify-center gap-2 focus:outline-none focus-visible:ring-2 disabled:opacity-60";

    return (
      <button
        ref={ref}
        disabled={disabled}
        className={`${variant || size ? `${baseCls} ${variantCls} ${sizeCls} ` : ""}${className}`.trim()}
        {...rest}
      >
        {children}
      </button>
    );
  },
);
