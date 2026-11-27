"use client";

import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";

export function NavigationProgressBar() {
  const pathname = usePathname();
  const [loading, setLoading] = useState(false);
  const [progress, setProgress] = useState(0);

  useEffect(() => {
    // When pathname changes, briefly animate the top progress bar to 100% and vanish
    setLoading(true);
    setProgress(30);

    const midTimer = setTimeout(() => {
      setProgress(75);
    }, 100);

    const finishTimer = setTimeout(() => {
      setProgress(100);
      setTimeout(() => {
        setLoading(false);
        setProgress(0);
      }, 200);
    }, 250);

    return () => {
      clearTimeout(midTimer);
      clearTimeout(finishTimer);
    };
  }, [pathname]);

  if (!loading && progress === 0) return null;

  return (
    <div
      id="rsf-nav-progress"
      style={{
        transform: `scaleX(${progress / 100})`,
        transition: "transform 200ms cubic-bezier(0.16, 1, 0.3, 1), opacity 150ms ease",
        opacity: progress === 100 ? 0 : 1,
      }}
      aria-hidden="true"
    />
  );
}
