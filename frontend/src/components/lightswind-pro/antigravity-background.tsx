"use client";

import { useEffect, useRef } from "react";

export interface AntigravityBackgroundProps {
  /** Total particles arranged across concentric rings (default 150). */
  particleCount?: number;
  /** Number of concentric circular rings (default 3). */
  ringCount?: number;
  /** Optional wrapper classes. */
  className?: string;
  /** Skip animation when OS reduced motion is enabled (default false so background stays visible). */
  respectReducedMotion?: boolean;
}

interface RingParticle {
  ringIndex: number;
  angle: number;
  angularSpeed: number;
  radiusRatio: number;
  x: number;
  y: number;
  vx: number;
  vy: number;
  size: number;
  alpha: number;
  colorOffset: number;
}

const LIGHT_COLORS = ["#2563eb", "#0284c7", "#0d9488"];
const DARK_COLORS = ["#60a5fa", "#38bdf8", "#2dd4bf"];

/**
 * AntigravityBackground: concentric ring-particle canvas reacting to pointer movement
 * with physics-based radial dispersion and smooth orbital restoration.
 */
export default function AntigravityBackground({
  particleCount = 150,
  ringCount = 3,
  className = "",
  respectReducedMotion = false,
}: AntigravityBackgroundProps) {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    if (respectReducedMotion && window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      return;
    }

    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    let width = window.innerWidth;
    let height = window.innerHeight;
    let rafId = 0;

    const pointer = { x: -9999, y: -9999, active: false };

    const safeRings = Math.max(1, ringCount);
    const particles: RingParticle[] = Array.from({ length: Math.max(1, particleCount) }, (_, i) => {
      const ringIndex = i % safeRings;
      const ringRatio = 0.22 + (ringIndex / Math.max(1, safeRings - 1 || 1)) * 0.42;
      const angle = (i / particleCount) * Math.PI * 2 + ringIndex * 0.45;
      return {
        ringIndex,
        angle,
        angularSpeed: (0.0014 + ringIndex * 0.0005) * (ringIndex % 2 === 0 ? 1 : -1),
        radiusRatio: ringRatio,
        x: width / 2,
        y: height / 2,
        vx: 0,
        vy: 0,
        size: 2.2 + (i % 4) * 0.7,
        alpha: 0.45 + (ringIndex % 2) * 0.2,
        colorOffset: i % 3,
      };
    });

    const resize = () => {
      width = Math.max(1, window.innerWidth);
      height = Math.max(1, window.innerHeight);
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.floor(width * dpr);
      canvas.height = Math.floor(height * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    };
    resize();

    // Seed initial particle positions directly onto their concentric rings
    const initCx = width / 2;
    const initCy = height / 2;
    const initBase = Math.max(width, height) * 0.52;
    for (const p of particles) {
      const r = initBase * p.radiusRatio;
      p.x = initCx + Math.cos(p.angle) * r;
      p.y = initCy + Math.sin(p.angle) * r;
    }

    const onMouseMove = (e: MouseEvent) => {
      pointer.x = e.clientX;
      pointer.y = e.clientY;
      pointer.active = true;
    };

    const onMouseLeave = () => {
      pointer.active = false;
    };

    const tick = () => {
      ctx.clearRect(0, 0, width, height);
      const cx = width / 2;
      const cy = height / 2;
      const ringBase = Math.max(width, height) * 0.52;
      const isDark = document.documentElement.classList.contains("dark");
      const palette = isDark ? DARK_COLORS : LIGHT_COLORS;

      // Subtle concentric orbital guide rings
      ctx.save();
      ctx.strokeStyle = isDark ? "rgba(96, 165, 250, 0.14)" : "rgba(37, 99, 235, 0.10)";
      ctx.lineWidth = 1;
      for (let ringIdx = 0; ringIdx < safeRings; ringIdx++) {
        const ringRatio = 0.22 + (ringIdx / Math.max(1, safeRings - 1 || 1)) * 0.42;
        ctx.beginPath();
        ctx.arc(cx, cy, ringBase * ringRatio, 0, Math.PI * 2);
        ctx.stroke();
      }
      ctx.restore();

      for (const p of particles) {
        p.angle += p.angularSpeed;
        const targetR = ringBase * p.radiusRatio;
        const targetX = cx + Math.cos(p.angle) * targetR;
        const targetY = cy + Math.sin(p.angle) * targetR;

        // Spring pull back toward circular orbit
        p.vx += (targetX - p.x) * 0.045;
        p.vy += (targetY - p.y) * 0.045;

        // Mouse repulsion physics dispersion
        if (pointer.active) {
          const dx = p.x - pointer.x;
          const dy = p.y - pointer.y;
          const distSq = dx * dx + dy * dy;
          const repelRadius = 180;
          if (distSq > 0.1 && distSq < repelRadius * repelRadius) {
            const dist = Math.sqrt(distSq);
            const force = ((repelRadius - dist) / repelRadius) * 3.4;
            p.vx += (dx / dist) * force;
            p.vy += (dy / dist) * force;
          }
        }

        p.vx *= 0.86;
        p.vy *= 0.86;
        p.x += p.vx;
        p.y += p.vy;

        const baseAlpha = isDark ? Math.min(0.85, p.alpha + 0.16) : p.alpha;
        if (p.size >= 3.2) {
          ctx.beginPath();
          ctx.arc(p.x, p.y, p.size * 2.1, 0, Math.PI * 2);
          ctx.globalAlpha = baseAlpha * 0.22;
          ctx.fillStyle = palette[p.colorOffset];
          ctx.fill();
        }

        ctx.beginPath();
        ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
        ctx.globalAlpha = baseAlpha;
        ctx.fillStyle = palette[p.colorOffset];
        ctx.fill();
      }
      ctx.globalAlpha = 1;
      rafId = window.requestAnimationFrame(tick);
    };

    window.addEventListener("resize", resize);
    window.addEventListener("mousemove", onMouseMove, { passive: true });
    window.addEventListener("mouseleave", onMouseLeave);
    rafId = window.requestAnimationFrame(tick);

    return () => {
      window.cancelAnimationFrame(rafId);
      window.removeEventListener("resize", resize);
      window.removeEventListener("mousemove", onMouseMove);
      window.removeEventListener("mouseleave", onMouseLeave);
    };
  }, [particleCount, ringCount, respectReducedMotion]);

  return (
    <canvas
      ref={canvasRef}
      aria-hidden="true"
      className={`pointer-events-none fixed inset-0 z-0 h-full w-full ${className}`.trim()}
    />
  );
}

