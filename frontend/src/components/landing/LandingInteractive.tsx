"use client";

import { useEffect, useRef, useState, type ReactNode } from "react";

export function Magnetic({
  children,
  className = "",
  strength = 0.25,
}: {
  children: ReactNode;
  className?: string;
  strength?: number;
}) {
  const ref = useRef<HTMLDivElement>(null);

  const handleMouseMove = (e: React.MouseEvent<HTMLDivElement>) => {
    const el = ref.current;
    if (!el) return;
    const r = el.getBoundingClientRect();
    const x = (e.clientX - r.left - r.width / 2) * strength;
    const y = (e.clientY - r.top - r.height / 2) * (strength * 1.4);
    el.style.transform = `translate(${x}px, ${y}px)`;
  };

  const handleMouseLeave = () => {
    const el = ref.current;
    if (!el) return;
    el.style.transform = "";
  };

  return (
    <div
      ref={ref}
      onMouseMove={handleMouseMove}
      onMouseLeave={handleMouseLeave}
      className={`inline-flex shrink-0 transition-transform duration-200 ease-out ${className}`}
    >
      {children}
    </div>
  );
}

export function TiltCard({
  children,
  className = "",
  onClick,
}: {
  children: ReactNode;
  className?: string;
  onClick?: () => void;
}) {
  const cardRef = useRef<HTMLDivElement>(null);
  const [coords, setCoords] = useState<{ x: number; y: number } | null>(null);

  const handleMouseMove = (e: React.MouseEvent<HTMLDivElement>) => {
    const el = cardRef.current;
    if (!el) return;
    const r = el.getBoundingClientRect();
    const x = (e.clientX - r.left) / r.width;
    const y = (e.clientY - r.top) / r.height;
    setCoords({ x: x * 100, y: y * 100 });
    el.style.transform = `perspective(900px) rotateY(${(x - 0.5) * 12}deg) rotateX(${(0.5 - y) * 12}deg) translateZ(6px)`;
  };

  const handleMouseLeave = () => {
    const el = cardRef.current;
    if (!el) return;
    setCoords(null);
    el.style.transform = "";
  };

  return (
    <div
      ref={cardRef}
      onMouseMove={handleMouseMove}
      onMouseLeave={handleMouseLeave}
      onClick={onClick}
      style={{
        transformStyle: "preserve-3d",
        transition: "transform 0.25s ease-out, box-shadow 0.25s ease-out",
      }}
      className={`relative overflow-hidden transition-all duration-200 ${className}`}
    >
      {coords && (
        <div
          className="pointer-events-none absolute inset-0 z-0 opacity-100 transition-opacity duration-200 dark:hidden"
          style={{
            background: `radial-gradient(circle at ${coords.x}% ${coords.y}%, rgba(0, 0, 0, 0.05), transparent 60%)`,
          }}
        />
      )}
      {coords && (
        <div
          className="pointer-events-none absolute inset-0 z-0 hidden opacity-100 transition-opacity duration-200 dark:block"
          style={{
            background: `radial-gradient(circle at ${coords.x}% ${coords.y}%, rgba(255, 255, 255, 0.08), transparent 60%)`,
          }}
        />
      )}
      <div className="relative z-10">{children}</div>
    </div>
  );
}

export function StatNumber({
  value,
  suffix = "",
}: {
  value: number | string;
  suffix?: string;
}) {
  const [display, setDisplay] = useState<number | string>(
    typeof value === "number" ? 0 : value
  );
  const ref = useRef<HTMLSpanElement>(null);
  const doneRef = useRef(false);

  useEffect(() => {
    if (typeof value !== "number") {
      setDisplay(value);
      return;
    }
    const el = ref.current;
    if (!el) return;

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting && !doneRef.current) {
            doneRef.current = true;
            const t0 = performance.now();
            const duration = 1400;
            const step = (now: number) => {
              const progress = Math.min((now - t0) / duration, 1);
              const eased = 1 - Math.pow(1 - progress, 3);
              setDisplay(Math.round(value * eased));
              if (progress < 1) {
                requestAnimationFrame(step);
              } else {
                setDisplay(value);
              }
            };
            requestAnimationFrame(step);
            observer.unobserve(el);
          }
        });
      },
      { threshold: 0.2 }
    );
    observer.observe(el);
    return () => observer.disconnect();
  }, [value]);

  return (
    <span ref={ref}>
      {typeof display === "number" ? display.toLocaleString() : display}
      {suffix}
    </span>
  );
}

