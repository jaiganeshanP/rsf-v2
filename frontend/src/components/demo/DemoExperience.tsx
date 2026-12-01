"use client";

import { useState } from "react";
import Link from "next/link";
import { ArrowRight, CheckCircle2, Compass, Layers, Sparkles } from "lucide-react";

const SAMPLE_ROLES = [
  {
    id: "role-fullstack",
    title: "Senior Full-Stack Engineer (React / FastAPI)",
    demand: "+14.2%",
    mandatory: ["TypeScript", "React 19", "FastAPI", "PostgreSQL"],
    preferred: ["Docker", "Playwright"],
    gaps: [
      { skill: "PostgreSQL Query Tuning", current: "L2", required: "L4" },
      { skill: "FastAPI Async Patterns", current: "L3", required: "L4" },
    ],
  },
  {
    id: "role-mlops",
    title: "MLOps Platform Engineer (Kubernetes / Python)",
    demand: "+19.8%",
    mandatory: ["Python", "Kubernetes", "CI/CD", "Model Serving"],
    preferred: ["Prometheus", "Terraform"],
    gaps: [
      { skill: "Kubernetes Autoscaling", current: "L1", required: "L4" },
      { skill: "Model Drift Monitoring", current: "L2", required: "L3" },
    ],
  },
];

export function DemoExperience({ fonts }: { fonts: string }) {
  const [selectedId, setSelectedId] = useState(SAMPLE_ROLES[0].id);
  const activeRole = SAMPLE_ROLES.find((r) => r.id === selectedId) ?? SAMPLE_ROLES[0];

  return (
    <div className={`${fonts} min-h-screen bg-[var(--rsf-bg)] text-[var(--rsf-text-primary)] p-6 md:p-10`}>
      <div className="mx-auto max-w-5xl space-y-6">
        <header className="flex flex-wrap items-center justify-between gap-4 border-b border-[var(--rsf-border)] pb-4">
          <div>
            <span className="inline-flex items-center gap-1.5 rounded-full bg-[var(--rsf-accent-soft)] px-3 py-1 text-xs font-semibold text-[var(--rsf-accent-text)]">
              <Sparkles className="h-3.5 w-3.5" /> Interactive RSF Demo
            </span>
            <h1 className="mt-2 text-2xl font-bold tracking-tight">Role Skill Framework Live Preview</h1>
          </div>
          <Link
            href="/roles"
            className="inline-flex items-center gap-2 rounded-lg bg-[var(--rsf-accent)] px-4 py-2 text-sm font-semibold text-[var(--rsf-accent-fg)] hover:bg-[var(--rsf-accent-hover)] transition"
          >
            Start Role Matching <ArrowRight className="h-4 w-4" />
          </Link>
        </header>

        <div className="grid gap-4 md:grid-cols-2">
          {SAMPLE_ROLES.map((role) => {
            const selected = role.id === activeRole.id;
            return (
              <button
                key={role.id}
                type="button"
                onClick={() => setSelectedId(role.id)}
                className={`text-left rounded-xl border p-4 transition ${
                  selected
                    ? "border-[var(--rsf-accent)] bg-[var(--rsf-accent-soft)] ring-2 ring-[var(--rsf-accent)]"
                    : "border-[var(--rsf-border)] bg-[var(--rsf-card)] hover:border-[var(--rsf-accent-border)]"
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="font-semibold text-sm">{role.title}</span>
                  <span className="rounded-full bg-emerald-500/15 px-2 py-0.5 text-xs font-bold text-emerald-600">
                    ▲ {role.demand}
                  </span>
                </div>
              </button>
            );
          })}
        </div>

        <div className="grid gap-6 md:grid-cols-2">
          <section className="rounded-xl border border-[var(--rsf-border)] bg-[var(--rsf-card)] p-5 space-y-3">
            <h2 className="flex items-center gap-2 text-sm font-bold uppercase tracking-wider text-[var(--rsf-text-secondary)]">
              <Layers className="h-4 w-4" /> Framework Competencies
            </h2>
            <div className="space-y-2 text-sm">
              <p className="font-semibold">Mandatory Skills</p>
              <div className="flex flex-wrap gap-2">
                {activeRole.mandatory.map((s) => (
                  <span key={s} className="inline-flex items-center gap-1 rounded-md bg-[var(--rsf-surface-elevated)] px-2.5 py-1 text-xs font-medium">
                    <CheckCircle2 className="h-3 w-3 text-emerald-600" /> {s}
                  </span>
                ))}
              </div>
              <p className="pt-2 font-semibold">Preferred Skills</p>
              <div className="flex flex-wrap gap-2">
                {activeRole.preferred.map((s) => (
                  <span key={s} className="rounded-md border border-[var(--rsf-border)] px-2.5 py-1 text-xs">
                    {s}
                  </span>
                ))}
              </div>
            </div>
          </section>

          <section className="rounded-xl border border-[var(--rsf-border)] bg-[var(--rsf-card)] p-5 space-y-3">
            <h2 className="flex items-center gap-2 text-sm font-bold uppercase tracking-wider text-[var(--rsf-text-secondary)]">
              <Compass className="h-4 w-4" /> Sample Skill Gaps & Roadmap
            </h2>
            <ul className="space-y-2 text-sm">
              {activeRole.gaps.map((g) => (
                <li key={g.skill} className="flex items-center justify-between rounded-lg bg-[var(--rsf-surface-elevated)] px-3 py-2">
                  <span className="font-medium">{g.skill}</span>
                  <span className="font-mono text-xs text-[var(--rsf-accent-text)]">
                    {g.current} → {g.required}
                  </span>
                </li>
              ))}
            </ul>
          </section>
        </div>
      </div>
    </div>
  );
}
