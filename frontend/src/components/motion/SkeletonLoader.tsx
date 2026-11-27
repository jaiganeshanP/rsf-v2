"use client";

import { type HTMLAttributes } from "react";
import { cn } from "@/components/lib/utils";

export interface SkeletonLoaderProps extends HTMLAttributes<HTMLDivElement> {
  variant?: "text" | "rectangular" | "circular";
  width?: string | number;
  height?: string | number;
}

export function SkeletonLoader({
  variant = "rectangular",
  width,
  height,
  className,
  style,
  ...props
}: SkeletonLoaderProps) {
  const variantClasses = {
    text: "h-3.5 w-full rounded",
    rectangular: "w-full rounded-xl",
    circular: "rounded-full",
  };

  return (
    <div
      className={cn("rsf-skeleton", variantClasses[variant], className)}
      style={{
        width,
        height,
        ...style,
      }}
      aria-hidden="true"
      {...props}
    />
  );
}
