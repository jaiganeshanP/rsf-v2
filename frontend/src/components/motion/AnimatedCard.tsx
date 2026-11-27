"use client";

import React, { type HTMLAttributes } from "react";
import { useMotion } from "./MotionProvider";
import { cn } from "@/components/lib/utils";

interface AnimatedCardProps extends HTMLAttributes<HTMLDivElement> {
  interactive?: boolean;
  bordered?: boolean;
}

export function AnimatedCard({
  children,
  interactive = false,
  bordered = true,
  className,
  ...props
}: AnimatedCardProps) {
  const { reducedMotion } = useMotion();

  return (
    <div
      className={cn(
        "rounded-2xl bg-[var(--rsf-card)] p-5",
        bordered && "border border-[var(--rsf-border)]",
        "shadow-xs",
        interactive &&
          !reducedMotion &&
          "transition-all duration-200 hover:-translate-y-0.5 hover:shadow-md hover:border-[var(--rsf-accent-border)] active:scale-[0.99] cursor-pointer",
        className
      )}
      {...props}
    >
      {children}
    </div>
  );
}
