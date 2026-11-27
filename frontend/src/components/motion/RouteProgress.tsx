"use client";

import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { useMotion } from "./MotionProvider";

export function RouteProgress() {
  const pathname = usePathname();
  const { reducedMotion } = useMotion();
  const [active, setActive] = useState(false);
  const [widthPercent, setWidthPercent] = useState(0);

  useEffect(() => {
    setActive(true);
    setWidthPercent(25);

    const step1 = setTimeout(() => setWidthPercent(70), 80);
    const step2 = setTimeout(() => {
      setWidthPercent(100);
      setTimeout(() => {
        setActive(false);
        setWidthPercent(0);
      }, 180);
    }, 220);

    return () => {
      clearTimeout(step1);
      clearTimeout(step2);
    };
  }, [pathname]);

  if (!active && widthPercent === 0) return null;

  return (
    <div
      className="fixed top-0 left-0 right-0 z-[100] h-[2.5px] pointer-events-none"
      role="progressbar"
      aria-label="Navigation progress"
      aria-valuenow={widthPercent}
      aria-valuemin={0}
      aria-valuemax={100}
    >
      <div
        className="h-full bg-gradient-to-r from-[var(--rsf-accent)] via-[var(--rsf-secondary)] to-[var(--rsf-accent-hover)] transition-all ease-out"
        style={{
          width: `${widthPercent}%`,
          transitionDuration: reducedMotion ? "0ms" : "200ms",
          opacity: widthPercent === 100 ? 0 : 1,
        }}
      />
    </div>
  );
}
