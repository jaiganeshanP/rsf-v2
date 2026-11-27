"use client";

import Link from "next/link";
import { ArrowUpRight, AlertCircle, RefreshCw, HelpCircle } from "lucide-react";
import type { PersonaMetric } from "./types";

interface PersonaMetricsGridProps {
  metrics: PersonaMetric[];
  isLoading: boolean;
  isError: boolean;
  onRetry: () => void;
}

export function PersonaMetricsGrid({
  metrics,
  isLoading,
  isError,
  onRetry,
}: PersonaMetricsGridProps) {
  if (isError) {
    return (
      <div className="rounded-2xl border border-red-200/90 bg-red-50/70 p-6 text-center dark:border-red-900/50 dark:bg-red-950/20">
        <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-red-100 text-red-600 dark:bg-red-900/40 dark:text-red-400">
          <AlertCircle className="h-6 w-6" />
        </div>
        <h3 className="mt-3 text-sm font-bold text-red-900 dark:text-red-200">
          Unable to Load Live Metrics
        </h3>
        <p className="mt-1 text-xs text-red-700 dark:text-red-300 max-w-md mx-auto">
          An error occurred while communicating with the telemetry endpoints. You can retry or explore workspace tools below.
        </p>
        <button
          type="button"
          onClick={onRetry}
          className="mt-4 inline-flex items-center gap-1.5 rounded-xl bg-red-600 px-4 py-2 text-xs font-bold text-white shadow-xs hover:bg-red-700 transition cursor-pointer"
        >
          <RefreshCw className="h-3.5 w-3.5" />
          <span>Retry Connection</span>
        </button>
      </div>
    );
  }

  if (isLoading) {
    return (
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {[1, 2, 3, 4].map((i) => (
          <div
            key={i}
            className="animate-pulse rounded-2xl border border-[#D8C9BE]/70 bg-[#F8F3EE]/80 p-5 dark:border-[#423a35] dark:bg-[#26211e]"
          >
            <div className="flex items-center justify-between mb-3">
              <div className="h-4 w-24 rounded-md bg-[#EAE1D9] dark:bg-[#302a26]" />
              <div className="h-8 w-8 rounded-xl bg-[#EAE1D9] dark:bg-[#302a26]" />
            </div>
            <div className="h-8 w-20 rounded-md bg-[#EAE1D9] dark:bg-[#302a26] mb-2" />
            <div className="h-3 w-36 rounded-md bg-[#EAE1D9] dark:bg-[#302a26]" />
          </div>
        ))}
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
      {metrics.map((metric) => {
        const Icon = metric.icon;
        const CardContent = (
          <div className="group relative flex h-full flex-col justify-between rounded-2xl border border-[#D8C9BE] bg-[#F8F3EE] p-5 shadow-2xs transition-all hover:-translate-y-0.5 hover:border-[#D4A76C] hover:shadow-md hover:shadow-[#E6BE8A]/10 dark:border-[#423a35] dark:bg-[#26211e] dark:hover:border-[#E6BE8A]">
            <div>
              {/* Header: Label + Icon */}
              <div className="flex items-start justify-between gap-2">
                <span className="text-xs font-bold text-[#665851] dark:text-[#C4B5AA] line-clamp-1">
                  {metric.label}
                </span>
                <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-[#EAE1D9] text-[#332C2A] group-hover:bg-[#E6BE8A] group-hover:text-[#302925] transition-colors dark:bg-[#1c1816] dark:text-[#E6BE8A]">
                  <Icon className="h-4 w-4" />
                </div>
              </div>

              {/* Primary Value */}
              <div className="mt-3 flex items-baseline gap-2">
                <span className="text-2xl sm:text-3xl font-black tracking-tight text-[#332C2A] dark:text-[#F8F3EE]">
                  {metric.value}
                </span>
                {metric.route && (
                  <ArrowUpRight className="h-4 w-4 text-[#A89A91] group-hover:text-[#C77D57] transition-colors" />
                )}
              </div>
            </div>

            {/* Subtext and Trend Badge */}
            <div className="mt-4 pt-3 border-t border-[#D8C9BE]/60 dark:border-[#423a35]/60 flex items-center justify-between text-xs">
              <span className="text-[11px] text-[#665851] dark:text-[#A89A91] truncate max-w-[170px]">
                {metric.subtext}
              </span>

              {metric.trend && (
                <span
                  className={`inline-flex shrink-0 items-center rounded-full px-2 py-0.5 text-[10px] font-bold ${
                    metric.trend.neutral
                      ? "bg-slate-100 text-slate-700 dark:bg-zinc-800 dark:text-zinc-300"
                      : metric.trend.isPositive
                      ? "bg-emerald-50 text-emerald-800 border border-emerald-200 dark:bg-emerald-950/40 dark:text-emerald-300 dark:border-emerald-900"
                      : "bg-amber-50 text-amber-800 border border-amber-200 dark:bg-amber-950/40 dark:text-amber-300 dark:border-amber-900"
                  }`}
                >
                  {metric.trend.value}
                </span>
              )}
            </div>
          </div>
        );

        if (metric.route) {
          return (
            <Link
              key={metric.id}
              href={metric.route}
              className="block cursor-pointer focus:outline-none focus-visible:ring-2 focus-visible:ring-[#E6BE8A] rounded-2xl"
              aria-label={`View ${metric.label}`}
            >
              {CardContent}
            </Link>
          );
        }

        return <div key={metric.id}>{CardContent}</div>;
      })}
    </div>
  );
}
