"use client";

import Link from "next/link";
import { Sparkles, ShieldCheck, Cpu, ArrowRight, CheckCircle2, AlertTriangle, Lightbulb } from "lucide-react";
import type { PersonaAIInsightItem } from "./types";

interface PersonaAIInsightsProps {
  insights: PersonaAIInsightItem[];
  isLoading?: boolean;
}

export function PersonaAIInsights({ insights, isLoading }: PersonaAIInsightsProps) {
  if (isLoading) {
    return (
      <div className="rounded-3xl border border-[#D8C9BE] bg-white p-6 shadow-xs dark:border-[#423a35] dark:bg-[#1c1816] animate-pulse">
        <div className="h-5 w-48 rounded bg-[#EAE1D9] mb-4 dark:bg-[#302a26]" />
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {[1, 2, 3].map((i) => (
            <div key={i} className="h-36 rounded-2xl bg-[#F8F3EE] dark:bg-[#26211e]" />
          ))}
        </div>
      </div>
    );
  }

  if (!insights || insights.length === 0) {
    return null;
  }

  return (
    <section
      aria-label="AI-Powered Insights and Recommendations"
      className="rounded-3xl border border-[#D8C9BE] bg-white p-5 sm:p-7 shadow-xs dark:border-[#423a35] dark:bg-[#1c1816]"
    >
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-[#D8C9BE]/60 pb-4 dark:border-[#423a35]/60 mb-5">
        <div className="flex items-center gap-2.5">
          <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-[#E6BE8A]/30 text-[#C77D57] dark:bg-[#E6BE8A]/20 dark:text-[#E6BE8A]">
            <Sparkles className="h-4 w-4" />
          </div>
          <div>
            <h2 className="text-base sm:text-lg font-bold text-[#332C2A] dark:text-[#F8F3EE]">
              AI-Powered Signals &amp; Recommendations
            </h2>
            <p className="text-xs text-[#665851] dark:text-[#C4B5AA]">
              Heuristic patterns and actionable next steps derived from verified database telemetry.
            </p>
          </div>
        </div>

        <span className="inline-flex items-center gap-1.5 text-[11px] font-semibold text-[#665851] dark:text-[#C4B5AA] bg-[#F8F3EE] dark:bg-[#26211e] px-2.5 py-1 rounded-lg border border-[#D8C9BE]/60 dark:border-[#423a35]/60">
          <ShieldCheck className="h-3 w-3 text-emerald-600 dark:text-emerald-400" />
          <span>Human-in-the-Loop Governed</span>
        </span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {insights.map((item) => (
          <div
            key={item.id}
            className="rounded-2xl border border-[#D8C9BE]/80 bg-[#F8F3EE]/60 p-4 flex flex-col justify-between dark:border-[#423a35]/80 dark:bg-[#26211e]/40 hover:border-[#C77D57]/60 transition"
          >
            <div>
              {/* Provenance Tag & Confidence Meter */}
              <div className="flex items-center justify-between gap-2 mb-2">
                {item.type === "verified" ? (
                  <span className="inline-flex items-center gap-1 rounded-md bg-emerald-50 px-2 py-0.5 text-[10px] font-bold text-emerald-800 dark:bg-emerald-950/40 dark:text-emerald-300">
                    <ShieldCheck className="h-3 w-3 text-emerald-600" />
                    <span>Verified Signal</span>
                  </span>
                ) : item.type === "ai_assisted" ? (
                  <span className="inline-flex items-center gap-1 rounded-md bg-indigo-50 px-2 py-0.5 text-[10px] font-bold text-indigo-800 dark:bg-indigo-950/40 dark:text-indigo-300">
                    <Cpu className="h-3 w-3 text-indigo-600" />
                    <span>AI Pattern</span>
                  </span>
                ) : (
                  <span className="inline-flex items-center gap-1 rounded-md bg-amber-50 px-2 py-0.5 text-[10px] font-bold text-amber-800 dark:bg-amber-950/40 dark:text-amber-300">
                    <Lightbulb className="h-3 w-3 text-amber-600" />
                    <span>Standard Rule</span>
                  </span>
                )}

                <span className="font-mono text-[11px] font-semibold text-[#665851] dark:text-[#C4B5AA]">
                  {item.confidencePct}% Confidence
                </span>
              </div>

              {/* Title & Narrative */}
              <h3 className="text-xs sm:text-sm font-bold text-[#332C2A] dark:text-[#F8F3EE] mb-1.5">
                {item.title}
              </h3>
              <p className="text-xs text-[#665851] dark:text-[#C4B5AA] leading-relaxed">
                {item.narrative}
              </p>
            </div>

            {/* Action CTA Link */}
            <div className="mt-4 pt-3 border-t border-[#D8C9BE]/60 dark:border-[#423a35]/60 flex items-center justify-between">
              <span className="text-[11px] text-[#665851] dark:text-[#C4B5AA]">
                Recommended Action:
              </span>
              <Link
                href={item.actionHref}
                className="inline-flex items-center gap-1 text-xs font-bold text-[#C77D57] hover:text-[#332C2A] dark:text-[#E6BE8A] dark:hover:text-[#F8F3EE] transition"
              >
                <span>{item.actionLabel}</span>
                <ArrowRight className="h-3 w-3" />
              </Link>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
