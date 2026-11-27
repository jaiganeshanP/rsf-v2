"use client";

import React, { useRef } from "react";

export interface Card3DLiftProps extends React.HTMLAttributes<HTMLDivElement> {
  children: React.ReactNode;
  className?: string;
  tilt?: boolean;
  maxTilt?: number;
  as?: "div" | "article" | "section";
}

/**
 * Reusable Card3DLift component providing a premium, subtle 3D hover/lift effect.
 * Uses high-performance transform transitions and direct DOM perspective manipulation
 * on mouse move without triggering React re-renders.
 */
export function Card3DLift({
  children,
  className = "",
  tilt = true,
  maxTilt = 3.5,
  as: Component = "div",
  onMouseMove,
  onMouseLeave,
  style,
  ...props
}: Card3DLiftProps) {
  const cardRef = useRef<HTMLDivElement | null>(null);

  const handleMouseMove = (e: React.MouseEvent<HTMLDivElement>) => {
    onMouseMove?.(e);

    // Skip tilt on reduced motion or touch devices
    if (!tilt || typeof window === "undefined") return;
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    if (window.matchMedia("(hover: none)").matches) return;

    const el = cardRef.current;
    if (!el) return;

    const rect = el.getBoundingClientRect();
    const x = e.clientX - rect.left - rect.width / 2;
    const y = e.clientY - rect.top - rect.height / 2;

    const rotateY = ((x / (rect.width / 2)) * maxTilt).toFixed(2);
    const rotateX = (-(y / (rect.height / 2)) * maxTilt).toFixed(2);

    el.style.transform = `perspective(800px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) translateY(-6.5px) scale(1.035)`;
  };

  const handleMouseLeave = (e: React.MouseEvent<HTMLDivElement>) => {
    onMouseLeave?.(e);
    const el = cardRef.current;
    if (el) {
      el.style.transform = "";
    }
  };

  return (
    <Component
      ref={cardRef}
      onMouseMove={handleMouseMove}
      onMouseLeave={handleMouseLeave}
      className={`rsf-card-lift ${className}`.trim()}
      style={style}
      {...props}
    >
      {children}
    </Component>
  );
}

export default Card3DLift;
