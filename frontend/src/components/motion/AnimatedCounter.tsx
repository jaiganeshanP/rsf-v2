"use client";

import { useEffect, useState } from "react";
import { useMotion } from "./MotionProvider";

interface AnimatedCounterProps {
  value: number;
  duration?: number; // milliseconds
  formatter?: (val: number) => string;
  className?: string;
}

export function AnimatedCounter({
  value,
  duration = 800,
  formatter = (v) => Math.round(v).toLocaleString(),
  className,
}: AnimatedCounterProps) {
  const { reducedMotion } = useMotion();
  const [displayValue, setDisplayValue] = useState(reducedMotion ? value : 0);

  useEffect(() => {
    if (reducedMotion) {
      setDisplayValue(value);
      return;
    }

    let startTimestamp: number | null = null;
    const startValue = 0;
    const endValue = value;

    const step = (timestamp: number) => {
      if (!startTimestamp) startTimestamp = timestamp;
      const progress = Math.min((timestamp - startTimestamp) / duration, 1);
      // Ease out quad
      const easedProgress = 1 - (1 - progress) * (1 - progress);
      setDisplayValue(startValue + (endValue - startValue) * easedProgress);

      if (progress < 1) {
        requestAnimationFrame(step);
      }
    };

    requestAnimationFrame(step);
  }, [value, duration, reducedMotion]);

  return <span className={className}>{formatter(displayValue)}</span>;
}
