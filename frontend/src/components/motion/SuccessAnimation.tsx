"use client";

import { useMotion } from "./MotionProvider";
import { cn } from "@/components/lib/utils";

interface SuccessAnimationProps {
  size?: number;
  strokeWidth?: number;
  message?: string;
  className?: string;
}

export function SuccessAnimation({
  size = 56,
  strokeWidth = 4,
  message,
  className,
}: SuccessAnimationProps) {
  const { reducedMotion } = useMotion();

  return (
    <div
      className={cn("flex flex-col items-center justify-center p-4 space-y-3", className)}
      role="status"
      aria-live="polite"
    >
      <div
        className="relative flex items-center justify-center rounded-full bg-emerald-500/15"
        style={{ width: size, height: size }}
      >
        <svg
          width={size}
          height={size}
          viewBox="0 0 52 52"
          className="text-emerald-600 dark:text-emerald-400"
        >
          {/* Outer circle */}
          <circle
            cx="26"
            cy="26"
            r="23"
            fill="none"
            stroke="currentColor"
            strokeWidth={strokeWidth}
            className={cn(!reducedMotion && "animate-in zoom-in-50 duration-300")}
            strokeDasharray="145"
            strokeDashoffset="0"
          />
          {/* Animated checkmark */}
          <path
            fill="none"
            stroke="currentColor"
            strokeWidth={strokeWidth}
            strokeLinecap="round"
            strokeLinejoin="round"
            d="M14 27l8 8 16-16"
            className={cn(!reducedMotion && "animate-in fade-in duration-300 delay-150")}
          />
        </svg>
      </div>

      {message && (
        <p className="text-xs font-bold text-[var(--rsf-text-primary)] text-center animate-in fade-in duration-200">
          {message}
        </p>
      )}
    </div>
  );
}
