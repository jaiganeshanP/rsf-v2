"use client";

import Link from "next/link";
import {
  CheckCircle2,
  Clock,
  CircleDot,
  GraduationCap,
  Sparkles,
  ArrowRight,
  BookOpen,
  Target,
  Compass,
} from "lucide-react";
import type { FresherMilestone } from "./types";

interface FresherJourneyViewProps {
  milestones: FresherMilestone[];
}

export function FresherJourneyView({ milestones }: FresherJourneyViewProps) {
  return (
    <div className="space-y-6">
      {/* Hero Diagnostic Callout Banner */}
      <div className="rounded-2xl border-2 border-[#E6BE8A] bg-gradient-to-r from-[#F8F3EE] via-white to-[#EAE1D9]/60 p-6 shadow-sm dark:border-[#D4A76C] dark:from-[#26211e] dark:via-[#1c1816] dark:to-[#26211e]">
        <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
          <div className="max-w-xl">
            <div className="inline-flex items-center gap-1.5 rounded-full bg-[#E6BE8A]/30 border border-[#D4A76C] px-2.5 py-0.5 text-xs font-bold text-[#302925] dark:text-[#E6BE8A] mb-2">
              <GraduationCap className="h-3.5 w-3.5 text-[#C77D57]" />
              <span>Step 1: Calibrate Your Baseline</span>
            </div>
            <h3 className="text-lg font-black text-[#332C2A] dark:text-[#F8F3EE]">
              Start Your Foundational Diagnostic Skill Assessment
            </h3>
            <p className="mt-1 text-xs text-[#665851] dark:text-[#C4B5AA] leading-relaxed">
              No preparation required. Gauge your initial awareness (L1) and operational proficiency (L2) to generate a personalized 90-day learning roadmap tailored to your entry-level role.
            </p>
          </div>

          <Link
            href="/assessments"
            className="inline-flex shrink-0 items-center justify-center gap-2 rounded-xl bg-[#C77D57] hover:bg-[#B88273] px-5 py-3 text-sm font-bold text-white shadow-md shadow-[#C77D57]/25 transition hover:scale-[1.02] active:scale-[0.98] cursor-pointer"
          >
            <span>Launch Diagnostic</span>
            <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
      </div>

      {/* 90-Day Milestone Tracker */}
      <div className="rounded-2xl border border-[#D8C9BE] bg-[#F8F3EE] p-6 shadow-2xs dark:border-[#423a35] dark:bg-[#26211e]">
        <div className="flex items-center justify-between mb-5">
          <div>
            <h3 className="text-base font-bold text-[#332C2A] dark:text-[#F8F3EE]">
              Your First 90-Days Learning Journey
            </h3>
            <p className="text-xs text-[#665851] dark:text-[#C4B5AA]">
              Step-by-step milestones to advance from entry onboarding to independently verified competence.
            </p>
          </div>
          <span className="text-xs font-bold text-[#C77D57] dark:text-[#E6BE8A] bg-[#E6BE8A]/20 px-3 py-1 rounded-full border border-[#D4A76C]/50">
            Phase 1 Active
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {milestones.map((ms, idx) => {
            const isCompleted = ms.status === "completed";
            const isInProgress = ms.status === "in_progress";

            return (
              <div
                key={ms.id}
                className={`relative flex flex-col justify-between rounded-xl p-4 border transition-all ${
                  isInProgress
                    ? "border-2 border-[#C77D57] bg-white shadow-sm dark:bg-[#1c1816] dark:border-[#C77D57]"
                    : isCompleted
                    ? "border-emerald-300 bg-emerald-50/40 dark:border-emerald-900/60 dark:bg-emerald-950/20"
                    : "border-[#D8C9BE]/80 bg-[#EAE1D9]/40 opacity-75 dark:border-[#423a35] dark:bg-[#1c1816]/40"
                }`}
              >
                <div>
                  {/* Status Indicator */}
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-[11px] font-extrabold text-[#A89A91] uppercase tracking-wider">
                      {ms.dayRange}
                    </span>

                    {isCompleted ? (
                      <span className="inline-flex items-center gap-1 text-[10px] font-bold text-emerald-800 bg-emerald-100/80 px-2 py-0.5 rounded-full dark:text-emerald-300 dark:bg-emerald-900/50">
                        <CheckCircle2 className="h-3 w-3" />
                        Done
                      </span>
                    ) : isInProgress ? (
                      <span className="inline-flex items-center gap-1 text-[10px] font-bold text-[#C77D57] bg-[#C77D57]/15 px-2 py-0.5 rounded-full">
                        <CircleDot className="h-3 w-3 animate-pulse" />
                        In Progress
                      </span>
                    ) : (
                      <span className="inline-flex items-center gap-1 text-[10px] font-medium text-slate-500 bg-slate-100 px-2 py-0.5 rounded-full dark:bg-zinc-800 dark:text-zinc-400">
                        <Clock className="h-3 w-3" />
                        Upcoming
                      </span>
                    )}
                  </div>

                  <h4 className="text-xs font-bold text-[#332C2A] dark:text-[#F8F3EE]">
                    {ms.title}
                  </h4>
                  <p className="mt-1 text-[11px] text-[#665851] dark:text-[#C4B5AA] leading-relaxed">
                    {ms.description}
                  </p>
                </div>

                <div className="mt-3 pt-2.5 border-t border-[#D8C9BE]/50 dark:border-[#423a35]/50">
                  <Link
                    href={ms.route}
                    className={`inline-flex items-center gap-1 text-[11px] font-bold transition-colors ${
                      isInProgress
                        ? "text-[#C77D57] hover:underline dark:text-[#E6BE8A]"
                        : "text-[#665851] hover:text-[#332C2A] dark:text-[#C4B5AA] dark:hover:text-[#F8F3EE]"
                    }`}
                  >
                    <span>{ms.actionText}</span>
                    <ArrowRight className="h-3 w-3" />
                  </Link>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
