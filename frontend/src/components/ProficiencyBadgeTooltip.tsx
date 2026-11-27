"use client";

import React from "react";
import {
  PROFICIENCY_LEVELS_MAP,
  parseProficiencyLevel,
} from "@/lib/proficiency";

export interface ProficiencyBadgeTooltipProps {
  level: number | string | null | undefined;
  proficiencyName?: string | null;
  roleName?: string | null;
  skillName?: string | null;
  descriptor?: string | null;
  autonomy?: string | null;
  tagline?: string | null;
  provenance?: string | null;
  variant?: "pill" | "text" | "status" | "compact";
  statusType?: "meets" | "gap" | "neutral";
  align?: "left" | "right";
  className?: string;
}

export function ProficiencyBadgeTooltip({
  level,
  proficiencyName,
  roleName,
  skillName,
  descriptor,
  autonomy,
  tagline,
  provenance,
  variant = "pill",
  statusType,
  align = "left",
  className = "",
}: ProficiencyBadgeTooltipProps) {
  if (level == null || level === "") return <span className="text-xs text-slate-500">Not assessed</span>;
  const lvl = parseProficiencyLevel(level);
  const info = PROFICIENCY_LEVELS_MAP[lvl] || PROFICIENCY_LEVELS_MAP[1];
  const name = proficiencyName || info.name;
  const effectiveTagline = tagline || info.tagline;
  const effectiveAutonomy = autonomy || info.autonomy;
  const effectiveDesc = descriptor || info.description;

  return (
    <div className={`group/prof group/req relative inline-block cursor-help ${className}`}>
      {/* Trigger view based on variant */}
      {variant === "pill" && (
        <span
          className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-xs font-semibold transition-all duration-150 group-hover/prof:scale-105 group-hover/prof:shadow-xs border ${info.pillClasses}`}
        >
          <span className="font-mono text-[10px] font-bold">L{lvl}</span>
          <span>·</span>
          <span>{name}</span>
        </span>
      )}

      {variant === "text" && (
        <span
          className={`inline-flex items-center gap-1 font-semibold text-xs transition-colors group-hover/prof:text-indigo-600 dark:group-hover/prof:text-indigo-400 ${info.accentText}`}
        >
          <span className="font-mono text-[11px] font-bold">L{lvl}</span>
          <span>·</span>
          <span>{name}</span>
        </span>
      )}

      {variant === "status" && (
        <span
          className={`inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-xs font-semibold transition-transform duration-150 group-hover/prof:scale-105 ${
            statusType === "meets"
              ? "bg-emerald-50 text-emerald-800 border border-emerald-200 dark:bg-emerald-950/70 dark:text-emerald-300 dark:border-emerald-800"
              : statusType === "gap"
              ? "bg-rose-50 text-rose-800 border border-rose-200 dark:bg-rose-950/70 dark:text-rose-300 dark:border-rose-800"
              : "bg-slate-100 text-slate-800 border border-slate-200 dark:bg-slate-800 dark:text-slate-200 dark:border-slate-700"
          }`}
        >
          <span>L{lvl}</span>
          <span>({name})</span>
        </span>
      )}

      {variant === "compact" && (
        <span className="inline-flex items-center gap-1 font-medium text-slate-900 transition-colors group-hover/prof:text-indigo-600 dark:text-slate-100 dark:group-hover/prof:text-indigo-400">
          <span className="font-mono text-[11px] font-bold">L{lvl}</span>
          <span>({name})</span>
        </span>
      )}

      {/* Rich Instant Dev Hover Card — NO HTML native title to avoid black tooltip duplicate */}
      <div
        className={`pointer-events-none absolute top-full z-50 mt-1.5 hidden group-hover/prof:block w-72 max-w-[calc(100vw-2rem)] whitespace-normal [overflow-wrap:anywhere] rounded-xl border border-slate-200 bg-white p-3 text-left shadow-2xl dark:border-slate-700 dark:bg-slate-900 animate-in fade-in zoom-in-95 duration-150 ${
          align === "right" ? "right-0" : "left-0"
        }`}
      >
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-1.5 dark:border-slate-800">
          <span className={`min-w-0 font-bold text-xs ${info.accentText}`}>
            L{lvl} · {name} {roleName ? "Required" : "Standard"}
          </span>
          <span className="shrink-0 whitespace-nowrap rounded bg-slate-100 px-1.5 py-0.2 font-mono text-[9px] font-bold text-slate-700 dark:bg-slate-800 dark:text-slate-300">
            {lvl} / 5 Standard
          </span>
        </div>
        <p className="mt-1.5 text-[11px] font-semibold text-slate-900 dark:text-white leading-tight">
          {effectiveTagline}
        </p>
        <p className="mt-1 text-[10px] leading-relaxed text-slate-600 dark:text-slate-400">
          {effectiveDesc}
        </p>
        <div className="mt-2 rounded-md bg-slate-50 p-2 text-[10px] dark:bg-slate-800/80">
          {roleName ? (
            <p className="text-slate-700 dark:text-slate-300 leading-snug">
              <strong className="text-slate-900 dark:text-white">Role Expectation:</strong>{" "}
              Standard requirement for <strong>{roleName}</strong>
              {skillName ? ` in ${skillName}` : ""}.
            </p>
          ) : skillName ? (
            <p className="text-slate-700 dark:text-slate-300 leading-snug">
              <strong className="text-slate-900 dark:text-white">Competency:</strong> Standard benchmark for {skillName}.
            </p>
          ) : null}
          {provenance && (
            <p className="mt-1 text-slate-700 dark:text-slate-300 font-medium">
              <strong>Assessment Provenance:</strong> {provenance}
            </p>
          )}
          <p className="mt-1 text-slate-500 dark:text-slate-400 font-medium">
            <strong>Supervision / Autonomy:</strong> {effectiveAutonomy}
          </p>
        </div>
      </div>
    </div>
  );
}
export default ProficiencyBadgeTooltip;
