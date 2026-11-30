"use client";

import React, { type ReactNode } from "react";
import Link from "next/link";
import { BrandLogo } from "@/components/BrandLogo";
import { ShieldCheck, Sparkles, Layers, Award } from "lucide-react";
import { cn } from "@/components/lib/utils";

export interface AuthLayoutProps {
  children: ReactNode;
  title: string;
  subtitle: string;
  className?: string;
}

export function AuthLayout({ children, title, subtitle, className }: AuthLayoutProps) {
  return (
    <div className="relative min-h-[calc(100vh-4rem)] flex items-center justify-center p-4 sm:p-6 lg:p-8">
      {/* Subtle classical grid */}
      <div
        className="absolute inset-0 pointer-events-none opacity-20"
        style={{
          backgroundImage:
            "radial-gradient(circle at 1px 1px, rgba(48, 41, 37, 0.12) 1px, transparent 0)",
          backgroundSize: "24px 24px",
        }}
      />

      <div className="relative z-10 w-full max-w-5xl grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
        {/* Left column: Authentication form (Max 400px width on desktop) */}
        <div className="lg:col-span-5 flex justify-center">
          <div className="w-full max-w-[400px] rounded-2xl border border-[var(--rsf-border)] bg-[var(--rsf-card)] p-6 sm:p-8 shadow-xl">
            <div className="mb-6 flex items-center justify-between">
              <Link href="/" aria-label="Role Skill Framework Home" className="inline-block">
                <BrandLogo variant="mark" size="sm" priority />
              </Link>
              <span className="text-[11px] font-bold tracking-wider text-[var(--rsf-accent-text)] uppercase bg-[var(--rsf-accent-soft)] px-2 py-0.5 rounded border border-[var(--rsf-accent-border)]">
                Enterprise AI
              </span>
            </div>

            <div className="mb-6">
              <h1 className="text-xl font-bold tracking-tight text-[var(--rsf-text-primary)] sm:text-2xl">
                {title}
              </h1>
              <p className="mt-1 text-xs text-[var(--rsf-text-secondary)] leading-relaxed">
                {subtitle}
              </p>
            </div>

            <div className={cn("space-y-4", className)}>
              {children}
            </div>
          </div>
        </div>

        {/* Right column: Product information panel */}
        <div className="hidden lg:flex lg:col-span-7 flex-col justify-center pl-4 lg:pl-8 space-y-6">
          <div className="space-y-3">
            <div className="inline-flex items-center gap-2 rounded-full border border-[var(--rsf-accent-border)] bg-[var(--rsf-accent-soft)] px-3 py-1 text-xs font-semibold text-[var(--rsf-accent-text)]">
              <Sparkles className="h-3.5 w-3.5 text-[var(--rsf-accent-hover)]" />
              <span>Standardized Role Skill Framework Architecture</span>
            </div>
            <h2 className="text-3xl font-extrabold tracking-tight text-[var(--rsf-text-primary)] leading-tight">
              Human-Designed Workforce Intelligence &amp; Skill Verification
            </h2>
            <p className="text-sm text-[var(--rsf-text-secondary)] leading-relaxed max-w-lg">
              Generate standardized, evidence-aware role frameworks. Seamlessly calibrate job architecture across domains, calculate skill gaps with L1–L5 proficiency matrices, and govern enterprise talent mobility.
            </p>
          </div>

          <div className="grid grid-cols-2 gap-4 pt-2">
            <div className="rounded-xl border border-[var(--rsf-border)] bg-[var(--rsf-card)]/80 p-4 backdrop-blur-xs shadow-xs">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-[var(--rsf-accent-soft)] text-[var(--rsf-accent-text)] mb-2.5">
                <ShieldCheck className="h-4 w-4" />
              </div>
              <h3 className="text-xs font-bold text-[var(--rsf-text-primary)]">Maker-Checker Governance</h3>
              <p className="mt-1 text-[11px] text-[var(--rsf-text-secondary)] leading-relaxed">
                Multi-tenant access isolation with strict segregation of duties for framework revisions.
              </p>
            </div>

            <div className="rounded-xl border border-[var(--rsf-border)] bg-[var(--rsf-card)]/80 p-4 backdrop-blur-xs shadow-xs">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 mb-2.5">
                <Award className="h-4 w-4" />
              </div>
              <h3 className="text-xs font-bold text-[var(--rsf-text-primary)]">Tripartite Proficiency</h3>
              <p className="mt-1 text-[11px] text-[var(--rsf-text-secondary)] leading-relaxed">
                Validated L1–L5 proficiency scoring anchored with verifiable portfolio and assessment rubrics.
              </p>
            </div>

            <div className="rounded-xl border border-[var(--rsf-border)] bg-[var(--rsf-card)]/80 p-4 backdrop-blur-xs shadow-xs">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-sky-500/15 text-sky-600 dark:text-sky-400 mb-2.5">
                <Layers className="h-4 w-4" />
              </div>
              <h3 className="text-xs font-bold text-[var(--rsf-text-primary)]">9 Personas &amp; 19 Modules</h3>
              <p className="mt-1 text-[11px] text-[var(--rsf-text-secondary)] leading-relaxed">
                Tailored workflows from fresher career navigator to executive workforce planning.
              </p>
            </div>

            <div className="rounded-xl border border-[var(--rsf-border)] bg-[var(--rsf-card)]/80 p-4 backdrop-blur-xs shadow-xs">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-amber-500/15 text-amber-600 dark:text-amber-400 mb-2.5">
                <Sparkles className="h-4 w-4" />
              </div>
              <h3 className="text-xs font-bold text-[var(--rsf-text-primary)]">Database-First AI Engine</h3>
              <p className="mt-1 text-[11px] text-[var(--rsf-text-secondary)] leading-relaxed">
                Robust Ollama &amp; OpenRouter fallback with immutable database audit trails.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
