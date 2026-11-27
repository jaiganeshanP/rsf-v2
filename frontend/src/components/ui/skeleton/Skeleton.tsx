import { type HTMLAttributes } from "react";
import { cn } from "@/components/lib/utils";

export interface SkeletonProps extends HTMLAttributes<HTMLDivElement> {
  className?: string;
}

export function Skeleton({ className, ...props }: SkeletonProps) {
  return (
    <div
      className={cn("rsf-skeleton", className)}
      aria-hidden="true"
      {...props}
    />
  );
}
