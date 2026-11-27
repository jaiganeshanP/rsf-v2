"use client";

import { usePathname } from "next/navigation";
import { type ReactNode } from "react";
import { useMotion } from "./MotionProvider";
import { cn } from "@/components/lib/utils";

interface PageTransitionProps {
  children: ReactNode;
  className?: string;
}

export function PageTransition({ children, className }: PageTransitionProps) {
  const pathname = usePathname();
  const { reducedMotion } = useMotion();

  if (reducedMotion) {
    return <div className={cn("w-full", className)}>{children}</div>;
  }

  return (
    <div
      key={pathname}
      className={cn(
        "w-full animate-in fade-in-50 slide-in-from-bottom-2 duration-200 ease-out fill-mode-both",
        className
      )}
    >
      {children}
    </div>
  );
}
