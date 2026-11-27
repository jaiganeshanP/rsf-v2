"use client";

import { useEffect, useRef } from "react";

const LABELS = [
  "Python",
  "SQL",
  "React",
  "Audit",
  "SEO",
  "Cloud",
  "Finance",
  "QA",
  "Java",
  "UX",
  "Data",
  "Legal",
  "Ops",
  "AI",
  "Risk",
  "HR",
];

interface Point3D {
  x: number;
  y: number;
  z: number;
  l: string | null;
}

export function SkillSphereCanvas() {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  useEffect(() => {
    const cv = canvasRef.current;
    if (!cv) return;
    const g = cv.getContext("2d");
    if (!g) return;

    let animId: number;
    let W = 0;
    let H = 0;
    const D = Math.min(typeof window !== "undefined" ? window.devicePixelRatio || 1 : 1, 2);

    function resize() {
      if (!cv) return;
      const rect = cv.getBoundingClientRect();
      W = cv.width = (rect.width || window.innerWidth) * D;
      H = cv.height = (rect.height || window.innerHeight) * D;
    }
    resize();
    window.addEventListener("resize", resize);

    const N = 240;
    const pts: Point3D[] = [];
    for (let i = 0; i < N; i++) {
      const y = 1 - (i / (N - 1)) * 2;
      const r = Math.sqrt(Math.max(0, 1 - y * y));
      const t = i * 2.399963;
      pts.push({
        x: Math.cos(t) * r,
        y,
        z: Math.sin(t) * r,
        l: i % 15 === 0 ? LABELS[(i / 15) | 0] || null : null,
      });
    }

    const pairs: [number, number][] = [];
    for (let i = 0; i < N; i++) {
      for (let j = i + 1; j < N; j++) {
        const a = pts[i];
        const b = pts[j];
        const d = Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
        if (d < 0.3) {
          pairs.push([i, j]);
        }
      }
    }

    let px = 0;
    let py = 0;
    const onMouseMove = (e: MouseEvent) => {
      px = e.clientX / window.innerWidth - 0.5;
      py = e.clientY / window.innerHeight - 0.5;
    };
    window.addEventListener("mousemove", onMouseMove);

    let ang = 0;
    let sy = 0;

    const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    function frame() {
      if (!g || !cv) return;
      const currentScroll = typeof window !== "undefined" ? window.scrollY : 0;
      sy += (currentScroll - sy) * 0.08;
      const prog = Math.min(sy / (window.innerHeight || 800), 1.6);

      if (!prefersReducedMotion) {
        ang += 0.0035;
      }

      g.clearRect(0, 0, W, H);
      g.globalAlpha = Math.max(0.18, 1 - prog * 0.55);

      const R = Math.min(W, H) * (0.34 - prog * 0.06);
      const cx = W * (0.68 - prog * 0.18) + px * 40 * D;
      const cy = H * (0.48 + prog * 0.08) + py * 40 * D;

      const ry = ang + px * 0.8 + sy * 0.0015;
      const rx = -0.35 + py * 0.5;
      const cyx = Math.cos(ry);
      const syx = Math.sin(ry);
      const cxx = Math.cos(rx);
      const sxx = Math.sin(rx);

      const P = pts.map((p) => {
        const x1 = p.x * cyx + p.z * syx;
        const z1 = -p.x * syx + p.z * cyx;
        const y2 = p.y * cxx - z1 * sxx;
        const z2 = p.y * sxx + z1 * cxx;
        const f = 1.8 / (2.6 - z2);
        return {
          x: cx + x1 * R * f,
          y: cy + y2 * R * f,
          z: z2,
          f,
          l: p.l,
        };
      });

      const isDark = typeof document !== "undefined" && document.documentElement.classList.contains("dark");

      g.lineWidth = D;
      for (const [i, j] of pairs) {
        const a = P[i];
        const b = P[j];
        const al = ((a.z + b.z) / 2 + 1) / 2 * 0.45 + 0.04;
        g.strokeStyle = isDark
          ? `rgba(148, 163, 184, ${al * 0.45})`
          : `rgba(100, 116, 139, ${al * 0.35})`;
        g.beginPath();
        g.moveTo(a.x, a.y);
        g.lineTo(b.x, b.y);
        g.stroke();
      }

      for (const p of P) {
        const al = (p.z + 1) / 2 * 0.8 + 0.2;
        const s = (1.2 + p.f * 1.6) * D;
        g.fillStyle = isDark
          ? (p.l ? `rgba(248, 250, 252, ${al})` : `rgba(203, 213, 225, ${al * 0.65})`)
          : (p.l ? `rgba(15, 23, 42, ${al})` : `rgba(71, 85, 105, ${al * 0.55})`);
        g.beginPath();
        g.arc(p.x, p.y, p.l ? s * 1.8 : s, 0, Math.PI * 2);
        g.fill();

        if (p.l && p.z > -0.2) {
          g.fillStyle = isDark
            ? `rgba(248, 250, 252, ${al})`
            : `rgba(15, 23, 42, ${al})`;
          g.font = `600 ${12 * D}px Inter, system-ui, sans-serif`;
          g.fillText(p.l, p.x + 8 * D, p.y - 6 * D);
        }
      }

      const gr = g.createRadialGradient(cx, cy, 0, cx, cy, R * 1.15);
      gr.addColorStop(0, isDark ? "rgba(255, 255, 255, 0.03)" : "rgba(0, 0, 0, 0.02)");
      gr.addColorStop(1, "transparent");
      g.fillStyle = gr;
      g.fillRect(0, 0, W, H);

      animId = requestAnimationFrame(frame);
    }

    animId = requestAnimationFrame(frame);

    return () => {
      cancelAnimationFrame(animId);
      window.removeEventListener("resize", resize);
      window.removeEventListener("mousemove", onMouseMove);
    };
  }, []);

  return (
    <canvas
      ref={canvasRef}
      className="pointer-events-none absolute inset-0 h-full w-full opacity-80 transition-opacity duration-700"
      aria-hidden="true"
    />
  );
}

