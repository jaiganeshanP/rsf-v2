"use client";

import { useState } from "react";
import Link from "next/link";
import {
  ArrowRight,
  ShieldCheck,
  Sparkles,
  Info,
  Table as TableIcon,
  BarChart3,
  SlidersHorizontal,
  Layers,
} from "lucide-react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  AreaChart,
  Area,
  RadarChart,
  Radar,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
  CartesianGrid,
} from "recharts";
import type { PersonaHeroConfig } from "./types";

interface PersonaHeroVisualizerProps {
  config: PersonaHeroConfig | null;
  isLoading?: boolean;
}

export function PersonaHeroVisualizer({ config, isLoading }: PersonaHeroVisualizerProps) {
  const [activeFilter, setActiveFilter] = useState<string>("all");
  const [showTable, setShowTable] = useState(false);

  if (isLoading || !config) {
    return (
      <div className="rounded-3xl border border-[#D8C9BE] bg-[#F8F3EE] p-6 sm:p-8 animate-pulse dark:border-[#423a35] dark:bg-[#26211e]">
        <div className="flex justify-between items-center mb-6">
          <div className="space-y-2">
            <div className="h-5 w-48 rounded-lg bg-[#EAE1D9] dark:bg-[#302a26]" />
            <div className="h-4 w-72 rounded-lg bg-[#EAE1D9] dark:bg-[#302a26]" />
          </div>
          <div className="h-8 w-24 rounded-lg bg-[#EAE1D9] dark:bg-[#302a26]" />
        </div>
        <div className="h-72 w-full rounded-2xl bg-[#EAE1D9]/60 dark:bg-[#302a26]/60" />
      </div>
    );
  }

  // Filter dataset if applicable
  const displayData =
    config.filterOptions && activeFilter !== "all"
      ? config.data.filter((item) => String(item.category).toLowerCase().includes(activeFilter.toLowerCase()))
      : config.data;

  // Custom Recharts Tooltip styled with RSF Palette
  const CustomTooltip = ({ active, payload, label }: any) => {
    if (active && payload && payload.length) {
      return (
        <div className="rounded-xl border border-[#D8C9BE] bg-[#F8F3EE] p-3 shadow-lg dark:border-[#423a35] dark:bg-[#1c1816] text-xs">
          <p className="font-bold text-[#332C2A] dark:text-[#F8F3EE] mb-1.5 border-b border-[#D8C9BE]/60 pb-1">
            {label}
          </p>
          <div className="space-y-1">
            {payload.map((entry: any, index: number) => (
              <div key={index} className="flex items-center justify-between gap-4">
                <span className="flex items-center gap-1.5 text-[#665851] dark:text-[#C4B5AA]">
                  <span
                    className="inline-block h-2.5 w-2.5 rounded-full"
                    style={{ backgroundColor: entry.color }}
                  />
                  <span>{entry.name}:</span>
                </span>
                <span className="font-mono font-bold text-[#332C2A] dark:text-[#F8F3EE]">
                  {typeof entry.value === "number" ? Number(entry.value).toLocaleString() : entry.value}
                </span>
              </div>
            ))}
          </div>
        </div>
      );
    }
    return null;
  };

  return (
    <section
      aria-label={config.title}
      className="rounded-3xl border border-[#D8C9BE] bg-white p-5 sm:p-7 shadow-xs dark:border-[#423a35] dark:bg-[#1c1816] transition-all"
    >
      {/* 1. Header & Controls */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-[#D8C9BE]/60 pb-5 dark:border-[#423a35]/60">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <span className="inline-flex items-center gap-1 rounded-md bg-[#E6BE8A]/30 px-2 py-0.5 text-[11px] font-bold text-[#C77D57] dark:bg-[#E6BE8A]/20 dark:text-[#E6BE8A]">
              <Layers className="h-3 w-3" />
              <span>{config.badge}</span>
            </span>

            {/* Verified vs Estimated Badge */}
            {config.isVerified ? (
              <span className="inline-flex items-center gap-1 rounded-md bg-emerald-50 px-2 py-0.5 text-[11px] font-semibold text-emerald-800 dark:bg-emerald-950/40 dark:text-emerald-300">
                <ShieldCheck className="h-3 w-3 text-emerald-600 dark:text-emerald-400" />
                <span>Verified Evidence</span>
              </span>
            ) : (
              <span className="inline-flex items-center gap-1 rounded-md bg-amber-50 px-2 py-0.5 text-[11px] font-semibold text-amber-800 dark:bg-amber-950/40 dark:text-amber-300">
                <Sparkles className="h-3 w-3 text-amber-600 dark:text-amber-400" />
                <span>Model / Baseline</span>
              </span>
            )}
          </div>

          <h2 className="text-lg sm:text-xl font-bold text-[#332C2A] dark:text-[#F8F3EE]">
            {config.title}
          </h2>
          <p className="text-xs text-[#665851] dark:text-[#C4B5AA] mt-0.5 max-w-2xl leading-relaxed">
            {config.subtitle}
          </p>
        </div>

        {/* View Toggle & Action Button */}
        <div className="flex flex-wrap items-center gap-2 self-start sm:self-center">
          {config.filterOptions && config.filterOptions.length > 0 && (
            <div className="flex items-center rounded-xl border border-[#D8C9BE] bg-[#F8F3EE] p-0.5 text-xs dark:border-[#423a35] dark:bg-[#26211e]">
              {config.filterOptions.map((opt) => (
                <button
                  key={opt.id}
                  onClick={() => setActiveFilter(opt.id)}
                  className={`rounded-lg px-2.5 py-1 font-semibold transition cursor-pointer ${
                    activeFilter === opt.id
                      ? "bg-white text-[#332C2A] shadow-xs dark:bg-[#1c1816] dark:text-[#F8F3EE]"
                      : "text-[#665851] hover:text-[#332C2A] dark:text-[#C4B5AA] dark:hover:text-[#F8F3EE]"
                  }`}
                >
                  {opt.label}
                </button>
              ))}
            </div>
          )}

          {/* Accessible Table Toggle Button */}
          <button
            onClick={() => setShowTable(!showTable)}
            aria-label={showTable ? "Switch to chart view" : "Switch to accessible table view"}
            className="inline-flex items-center gap-1.5 rounded-xl border border-[#D8C9BE] bg-white px-3 py-1.5 text-xs font-semibold text-[#665851] hover:bg-[#F8F3EE] dark:border-[#423a35] dark:bg-[#26211e] dark:text-[#C4B5AA] transition cursor-pointer"
          >
            {showTable ? <BarChart3 className="h-3.5 w-3.5 text-[#C77D57]" /> : <TableIcon className="h-3.5 w-3.5 text-[#C77D57]" />}
            <span>{showTable ? "Chart View" : "Table View"}</span>
          </button>

          {/* Primary Next Action CTA */}
          <Link
            href={config.nextAction.href}
            className="inline-flex items-center gap-1.5 rounded-xl bg-[#E6BE8A] hover:bg-[#D4A76C] px-3.5 py-1.5 text-xs font-bold text-[#302925] shadow-xs transition hover:scale-[1.02] active:scale-[0.98] cursor-pointer"
          >
            <span>{config.nextAction.label}</span>
            <ArrowRight className="h-3.5 w-3.5" />
          </Link>
        </div>
      </div>

      {/* 2. Interactive Chart Container or Accessible Table */}
      <div className="mt-5">
        {showTable ? (
          /* Accessible Data Table View */
          <div className="overflow-x-auto rounded-2xl border border-[#D8C9BE] bg-[#F8F3EE]/50 dark:border-[#423a35] dark:bg-[#26211e]/40 p-1">
            <table className="w-full text-left text-xs border-collapse">
              <thead>
                <tr className="border-b border-[#D8C9BE] text-[#332C2A] dark:border-[#423a35] dark:text-[#F8F3EE]">
                  <th className="py-2.5 px-3 font-bold">Category / Dimension</th>
                  {config.series.map((s) => (
                    <th key={s.dataKey} className="py-2.5 px-3 font-bold">
                      {s.name}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-[#D8C9BE]/60 dark:divide-[#423a35]/60">
                {displayData.map((row, idx) => (
                  <tr key={idx} className="hover:bg-white/60 dark:hover:bg-[#1c1816]/60 transition">
                    <td className="py-2 px-3 font-semibold text-[#332C2A] dark:text-[#F8F3EE]">
                      {row.category}
                    </td>
                    {config.series.map((s) => (
                      <td key={s.dataKey} className="py-2 px-3 font-mono text-[#665851] dark:text-[#C4B5AA]">
                        {row[s.dataKey] ?? "—"}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          /* Interactive Graphical Chart */
          <div className="h-72 sm:h-80 w-full pt-2">
            <ResponsiveContainer width="100%" height="100%">
              {config.chartType === "area" ? (
                <AreaChart data={displayData} margin={{ top: 10, right: 10, left: -15, bottom: 0 }}>
                  <defs>
                    {config.series.map((s, idx) => (
                      <linearGradient key={idx} id={`gradient-${s.dataKey}`} x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor={s.color} stopOpacity={0.4} />
                        <stop offset="95%" stopColor={s.color} stopOpacity={0.0} />
                      </linearGradient>
                    ))}
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#D8C9BE" opacity={0.4} />
                  <XAxis dataKey="category" tickLine={false} tick={{ fontSize: 11, fill: "#665851" }} />
                  <YAxis tickLine={false} tick={{ fontSize: 11, fill: "#665851" }} />
                  <Tooltip content={<CustomTooltip />} />
                  <Legend iconType="circle" wrapperStyle={{ fontSize: 12, paddingTop: 10 }} />
                  {config.series.map((s) => (
                    <Area
                      key={s.dataKey}
                      type="monotone"
                      dataKey={s.dataKey}
                      name={s.name}
                      stroke={s.color}
                      strokeWidth={2.5}
                      fillOpacity={1}
                      fill={`url(#gradient-${s.dataKey})`}
                    />
                  ))}
                </AreaChart>
              ) : config.chartType === "radar" ? (
                <RadarChart cx="50%" cy="50%" outerRadius="75%" data={displayData}>
                  <PolarGrid stroke="#D8C9BE" opacity={0.5} />
                  <PolarAngleAxis dataKey="category" tick={{ fontSize: 11, fill: "#665851" }} />
                  <PolarRadiusAxis angle={30} domain={[0, 5]} tick={{ fontSize: 10, fill: "#665851" }} />
                  <Tooltip content={<CustomTooltip />} />
                  <Legend iconType="circle" wrapperStyle={{ fontSize: 12, paddingTop: 10 }} />
                  {config.series.map((s) => (
                    <Radar
                      key={s.dataKey}
                      name={s.name}
                      dataKey={s.dataKey}
                      stroke={s.color}
                      fill={s.color}
                      fillOpacity={0.3}
                    />
                  ))}
                </RadarChart>
              ) : (
                /* Bar Chart (Default) */
                <BarChart data={displayData} margin={{ top: 10, right: 10, left: -15, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#D8C9BE" opacity={0.4} />
                  <XAxis dataKey="category" tickLine={false} tick={{ fontSize: 11, fill: "#665851" }} />
                  <YAxis tickLine={false} tick={{ fontSize: 11, fill: "#665851" }} />
                  <Tooltip content={<CustomTooltip />} />
                  <Legend iconType="circle" wrapperStyle={{ fontSize: 12, paddingTop: 10 }} />
                  {config.series.map((s) => (
                    <Bar
                      key={s.dataKey}
                      dataKey={s.dataKey}
                      name={s.name}
                      fill={s.color}
                      radius={[6, 6, 0, 0]}
                      maxBarSize={44}
                    />
                  ))}
                </BarChart>
              )}
            </ResponsiveContainer>
          </div>
        )}
      </div>

      {/* 3. Plain Language Explanation & Methodology Callout */}
      <div className="mt-5 grid grid-cols-1 md:grid-cols-2 gap-3 pt-4 border-t border-[#D8C9BE]/60 dark:border-[#423a35]/60 text-xs">
        <div className="rounded-xl border border-[#D8C9BE]/80 bg-[#F8F3EE] p-3 dark:border-[#423a35] dark:bg-[#26211e]">
          <div className="flex items-center gap-1.5 font-bold text-[#332C2A] dark:text-[#F8F3EE] mb-1">
            <Info className="h-3.5 w-3.5 text-[#C77D57]" />
            <span>How to Interpret This Data</span>
          </div>
          <p className="text-[#665851] dark:text-[#C4B5AA] leading-relaxed">
            {config.explanation}
          </p>
        </div>

        <div className="rounded-xl border border-[#D8C9BE]/80 bg-[#F8F3EE] p-3 dark:border-[#423a35] dark:bg-[#26211e]">
          <div className="flex items-center gap-1.5 font-bold text-[#332C2A] dark:text-[#F8F3EE] mb-1">
            <ShieldCheck className="h-3.5 w-3.5 text-emerald-600 dark:text-emerald-400" />
            <span>Standardized Scale &amp; Verification Rule</span>
          </div>
          <p className="text-[#665851] dark:text-[#C4B5AA] leading-relaxed">
            {config.scaleExplanation}
          </p>
        </div>
      </div>
    </section>
  );
}
