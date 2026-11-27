"use client";

import { useMotion } from "./MotionProvider";
import { cn } from "@/components/lib/utils";

interface ProgressRingProps {
  progress: number; // 0 to 100
  size?: number;
  strokeWidth?: number;
  color?: string;
  trackColor?: string;
  showLabel?: boolean;
  label?: string;
  className?: string;
}

export function ProgressRing({
  progress,
  size = 64,
  strokeWidth = 6,
  color = "var(--rsf-accent)",
  trackColor = "var(--rsf-muted)",
  showLabel = true,
  label,
  className,
}: ProgressRingProps) {
  const { reducedMotion } = useMotion();
  const radius = (size - strokeWidth) / 2;
  const circumference = radius * 2 * Math.PI;
  const clampedProgress = Math.min(100, Math.max(0, progress));
  const strokeDashoffset = circumference - (clampedProgress / 100) * circumference;

  return (
    <div
      className={cn("relative inline-flex items-center justify-center", className)}
      style={{ width: size, height: size }}
      role="progressbar"
      aria-valuenow={clampedProgress}
      aria-valuemin={0}
      aria-valuemax={100}
    >
      <svg width={size} height={size} className="-rotate-90 transform">
        {/* Track circle */}
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          stroke={trackColor}
          strokeWidth={strokeWidth}
          fill="none"
        />
        {/* Progress circle */}
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          stroke={color}
          strokeWidth={strokeWidth}
          strokeDasharray={circumference}
          strokeDashoffset={strokeDashoffset}
          strokeLinecap="round"
          fill="none"
          style={{
            transition: reducedMotion ? "none" : "stroke-dashoffset 400ms cubic-bezier(0.16, 1, 0.3, 1)",
          }}
        />
      </svg>
      {showLabel && (
        <span className="absolute text-xs font-bold font-mono text-[var(--rsf-text-primary)]">
          {label !== undefined ? label : `${Math.round(clampedProgress)}%`}
        </span>
      )}
    </div>
  );
}
