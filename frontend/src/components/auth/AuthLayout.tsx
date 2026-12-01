"use client";

import React, { type ReactNode } from "react";
import Link from "next/link";
import { motion } from "framer-motion";
import { ShieldCheck, Layers, Award, Database } from "lucide-react";
import { BrandLogo } from "@/components/BrandLogo";
import { useMotion, MOTION_EASINGS } from "@/components/motion";
import { cn } from "@/components/lib/utils";

export interface AuthLayoutProps {
  children: ReactNode;
  title: string;
  subtitle: string;
  className?: string;
}

const CAPABILITIES = [
  {
    icon: ShieldCheck,
    title: "Maker-Checker Governance",
    description:
      "Multi-tenant access isolation with strict segregation of duties for framework revisions.",
  },
  {
    icon: Award,
    title: "Tripartite Proficiency",
    description:
      "Validated L1–L5 proficiency scoring anchored with verifiable portfolio and assessment rubrics.",
  },
  {
    icon: Layers,
    title: "9 Personas & 19 Modules",
    description:
      "Tailored workflows from fresher career navigator to executive workforce planning.",
  },
  {
    icon: Database,
    title: "Database-First Engine",
    description:
      "Deterministic persistence with resilient model fallback and immutable audit trails.",
  },
] as const;

const ARCHITECTURE_METRICS = [
  { value: "L1–L5", label: "Proficiency Scale" },
  { value: "9", label: "Role Personas" },
  { value: "19", label: "Integrated Modules" },
  { value: "Audit-Ready", label: "Tenant Isolation" },
] as const;

export function AuthLayout({ children, title, subtitle, className }: AuthLayoutProps) {
  const { reducedMotion } = useMotion();

  return (
    <div className="relative min-h-[calc(100vh-4rem)] flex items-center justify-center overflow-hidden px-4 py-8 sm:px-6 lg:px-10">
      {/* Soft warm atmospheric illumination */}
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-0"
        style={{
          backgroundImage: [
            "radial-gradient(60% 55% at 15% 15%, rgba(230, 190, 138, 0.16) 0%, transparent 70%)",
            "radial-gradient(50% 50% at 88% 82%, rgba(201, 149, 135, 0.11) 0%, transparent 70%)",
          ].join(", "),
        }}
      />

      <div className="relative z-10 w-full max-w-[1120px] grid grid-cols-1 lg:grid-cols-12 gap-10 xl:gap-14 items-center">
        {/* Left column: Authentication card */}
        <motion.div
          initial={reducedMotion ? false : { opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.35, ease: MOTION_EASINGS.easeOutCubic }}
          className="lg:col-span-5 flex justify-center"
        >
          <div className="w-full max-w-[432px] rounded-[22px] border border-[var(--rsf-border)]/90 bg-[var(--rsf-card)] p-6 sm:p-8 shadow-[0_24px_48px_-18px_rgba(48,41,37,0.12),0_4px_12px_-4px_rgba(48,41,37,0.05)] dark:shadow-[0_24px_48px_-16px_rgba(0,0,0,0.55)] ring-1 ring-inset ring-white/70 dark:ring-white/[0.06]">
            <div className="mb-6 flex items-center justify-between border-b border-[var(--rsf-border)]/60 pb-4">
              <Link
                href="/"
                aria-label="Role Skill Framework Home"
                className="inline-flex items-center gap-2.5 group focus-visible:rounded-lg"
              >
                <BrandLogo
                  variant="mark"
                  size="sm"
                  priority
                  className="transition-transform duration-200 group-hover:scale-[1.03]"
                />
                <span className="text-[13px] font-semibold tracking-[-0.01em] text-[var(--rsf-text-primary)]">
                  Role Skill Framework
                </span>
              </Link>
              <span className="inline-flex items-center gap-1.5 text-[11px] font-medium text-[var(--rsf-text-muted)]">
                <span className="h-1.5 w-1.5 rounded-full bg-[var(--rsf-accent-hover)]" />
                Workspace
              </span>
            </div>

            <div className="mb-6">
              <h1 className="text-[22px] sm:text-2xl font-semibold tracking-[-0.02em] text-[var(--rsf-text-primary)]">
                {title}
              </h1>
              <p className="mt-1.5 text-[13px] text-[var(--rsf-text-secondary)] leading-relaxed">
                {subtitle}
              </p>
            </div>

            <div className={cn("space-y-4", className)}>{children}</div>
          </div>
        </motion.div>

        {/* Right column: Editorial product overview */}
        <motion.div
          initial={reducedMotion ? false : { opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4, delay: 0.06, ease: MOTION_EASINGS.easeOutCubic }}
          className="hidden lg:flex lg:col-span-7 flex-col justify-center space-y-7 pl-2 xl:pl-6"
        >
          <div className="space-y-3.5">
            <div className="inline-flex items-center gap-2.5 text-[11px] font-semibold uppercase tracking-[0.14em] text-[var(--rsf-accent-text)]">
              <span className="h-[1.5px] w-6 bg-[var(--rsf-accent-hover)] rounded-full" />
              <span>Workforce Architecture Platform</span>
            </div>
            <h2 className="text-3xl xl:text-[36px] font-semibold tracking-[-0.025em] text-[var(--rsf-text-primary)] leading-[1.15]">
              Standardized Role Frameworks &amp; Verified Skill Mobility
            </h2>
            <p className="text-[14.5px] text-[var(--rsf-text-secondary)] leading-relaxed max-w-xl">
              Calibrate job architecture across domains, measure skill gaps with L1–L5 proficiency matrices, and govern enterprise talent mobility in one unified workspace.
            </p>
          </div>

          <div className="grid grid-cols-2 gap-3.5">
            {CAPABILITIES.map((item) => {
              const Icon = item.icon;
              return (
                <div
                  key={item.title}
                  className="group rounded-2xl border border-[var(--rsf-border)]/80 bg-[var(--rsf-card)]/75 p-[18px] transition-all duration-200 hover:-translate-y-0.5 hover:border-[var(--rsf-accent-border)] hover:bg-[var(--rsf-card)] hover:shadow-[0_12px_24px_-12px_rgba(48,41,37,0.12)]"
                >
                  <div className="mb-3 flex h-8 w-8 items-center justify-center rounded-[10px] border border-[var(--rsf-border)] bg-[var(--rsf-surface-elevated)] text-[var(--rsf-accent-foreground)] transition-colors duration-200 group-hover:border-[var(--rsf-accent-border)] group-hover:bg-[var(--rsf-accent-soft)]">
                    <Icon className="h-4 w-4" strokeWidth={1.9} />
                  </div>
                  <h3 className="text-[13px] font-semibold tracking-[-0.01em] text-[var(--rsf-text-primary)]">
                    {item.title}
                  </h3>
                  <p className="mt-1 text-[12px] text-[var(--rsf-text-secondary)] leading-relaxed">
                    {item.description}
                  </p>
                </div>
              );
            })}
          </div>

          <div className="grid grid-cols-4 gap-4 border-t border-[var(--rsf-border)]/75 pt-5">
            {ARCHITECTURE_METRICS.map((metric) => (
              <div key={metric.label}>
                <div className="text-[15px] font-semibold tracking-[-0.01em] text-[var(--rsf-text-primary)] tabular-nums">
                  {metric.value}
                </div>
                <div className="mt-0.5 text-[11px] text-[var(--rsf-text-muted)]">
                  {metric.label}
                </div>
              </div>
            ))}
          </div>
        </motion.div>
      </div>
    </div>
  );
}
