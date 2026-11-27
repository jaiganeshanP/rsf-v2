"use client";

import Link from "next/link";
import { ArrowRight, BarChart2, PieChart as PieIcon, LineChart as LineIcon, Info } from "lucide-react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from "recharts";
import type { PersonaSupportingChartsConfig, SupportingChartConfig } from "./types";

interface PersonaSupportingChartsProps {
  config: PersonaSupportingChartsConfig | null;
  isLoading?: boolean;
}

function SupportingCard({ chart }: { chart: SupportingChartConfig }) {
  const CustomTooltip = ({ active, payload, label }: any) => {
    if (active && payload && payload.length) {
      return (
        <div className="rounded-xl border border-[#D8C9BE] bg-[#F8F3EE] p-2.5 shadow-md dark:border-[#423a35] dark:bg-[#1c1816] text-xs">
          <p className="font-bold text-[#332C2A] dark:text-[#F8F3EE] mb-1">{label}</p>
          <div className="flex items-center gap-2">
            <span className="text-[#665851] dark:text-[#C4B5AA]">Volume / Score:</span>
            <span className="font-mono font-bold text-[#C77D57]">
              {typeof payload[0].value === "number" ? payload[0].value.toLocaleString() : payload[0].value}
            </span>
          </div>
        </div>
      );
    }
    return null;
  };

  return (
    <div className="rounded-3xl border border-[#D8C9BE] bg-white p-5 shadow-xs dark:border-[#423a35] dark:bg-[#1c1816] flex flex-col justify-between">
      <div>
        <div className="flex items-start justify-between gap-3 border-b border-[#D8C9BE]/60 pb-3 dark:border-[#423a35]/60">
          <div>
            <h3 className="text-sm sm:text-base font-bold text-[#332C2A] dark:text-[#F8F3EE]">
              {chart.title}
            </h3>
            <p className="text-xs text-[#665851] dark:text-[#C4B5AA] mt-0.5">
              {chart.subtitle}
            </p>
          </div>
          {chart.drillDownHref && (
            <Link
              href={chart.drillDownHref}
              className="inline-flex items-center gap-1 rounded-lg px-2 py-1 text-xs font-semibold text-[#C77D57] hover:bg-[#EAE1D9]/40 dark:text-[#E6BE8A] transition cursor-pointer"
            >
              <span>{chart.drillDownLabel || "Inspect"}</span>
              <ArrowRight className="h-3 w-3" />
            </Link>
          )}
        </div>

        {/* Supporting Mini Chart */}
        <div className="h-48 w-full pt-3">
          <ResponsiveContainer width="100%" height="100%">
            {chart.type === "area" ? (
              <AreaChart data={chart.data} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <defs>
                  <linearGradient id={`supportGrad-${chart.title}`} x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#C77D57" stopOpacity={0.4} />
                    <stop offset="95%" stopColor="#C77D57" stopOpacity={0.0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#D8C9BE" opacity={0.3} />
                <XAxis dataKey="name" tickLine={false} tick={{ fontSize: 10, fill: "#665851" }} />
                <YAxis tickLine={false} tick={{ fontSize: 10, fill: "#665851" }} />
                <Tooltip content={<CustomTooltip />} />
                <Area
                  type="monotone"
                  dataKey="value"
                  stroke="#C77D57"
                  strokeWidth={2}
                  fillOpacity={1}
                  fill={`url(#supportGrad-${chart.title})`}
                />
              </AreaChart>
            ) : (
              <BarChart data={chart.data} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#D8C9BE" opacity={0.3} />
                <XAxis dataKey="name" tickLine={false} tick={{ fontSize: 10, fill: "#665851" }} />
                <YAxis tickLine={false} tick={{ fontSize: 10, fill: "#665851" }} />
                <Tooltip content={<CustomTooltip />} />
                <Bar
                  dataKey="value"
                  fill="#E6BE8A"
                  radius={[4, 4, 0, 0]}
                  maxBarSize={32}
                />
              </BarChart>
            )}
          </ResponsiveContainer>
        </div>
      </div>

      {/* Supporting note */}
      <div className="mt-3 pt-3 border-t border-[#D8C9BE]/60 dark:border-[#423a35]/60 flex items-start gap-1.5 text-[11px] text-[#665851] dark:text-[#C4B5AA]">
        <Info className="h-3.5 w-3.5 text-[#C77D57] shrink-0 mt-0.5" />
        <span>{chart.explanation}</span>
      </div>
    </div>
  );
}

export function PersonaSupportingCharts({ config, isLoading }: PersonaSupportingChartsProps) {
  if (isLoading || !config) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="h-64 rounded-3xl border border-[#D8C9BE] bg-[#F8F3EE] p-5 animate-pulse dark:border-[#423a35] dark:bg-[#26211e]" />
        <div className="h-64 rounded-3xl border border-[#D8C9BE] bg-[#F8F3EE] p-5 animate-pulse dark:border-[#423a35] dark:bg-[#26211e]" />
      </div>
    );
  }

  return (
    <section aria-label="Supporting Analytics & Breakdowns" className="grid grid-cols-1 md:grid-cols-2 gap-4">
      <SupportingCard chart={config.chartA} />
      <SupportingCard chart={config.chartB} />
    </section>
  );
}
