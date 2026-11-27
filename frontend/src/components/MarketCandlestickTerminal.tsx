"use client";

import React, { useMemo, useState } from "react";
import {
  TrendingUp,
  TrendingDown,
  Activity,
  CandlestickChart,
  Search,
  LayoutGrid,
  ListOrdered,
  ArrowRight,
  ChevronDown,
  Info,
} from "lucide-react";
import { cn } from "@/components/lib/utils";

export interface CandlestickItem {
  id: string;
  name: string;
  category?: string;
  type?: string;
  open: number | null; // Baseline Demand / P1 %
  high: number | null; // Peak Demand %
  low: number | null; // Floor Demand %
  close: number | null; // Recent Demand / P2 % (or overall demand frequency)
  volume: number; // Total Postings / Mentions count
  trend: "Growing" | "Emerging" | "Stable" | "Declining" | "Insufficient data" | null;
  isBullish?: boolean | null;
  delta?: number | null; // close - open (in percentage points)
  confidence?: number;
  hasSufficientEvidence?: boolean;
}

interface MarketCandlestickTerminalProps {
  title?: string;
  subtitle?: string;
  data: CandlestickItem[];
  totalDatasetPostings?: number;
  allowSkillScopeFilter?: boolean;
  defaultScope?: "all" | "role" | "common" | "top";
  defaultView?: "ranking" | "quadrants" | "comparison" | "candlestick";
  className?: string;
}

export function MarketCandlestickTerminal({
  title = "Market Demand & Skill Intelligence Map",
  subtitle = "Hiring demand share, growth momentum, and verified job-posting volume across roles and skills",
  data,
  totalDatasetPostings = 0,
  allowSkillScopeFilter = true,
  defaultScope = "all",
  defaultView = "ranking",
  className = "",
}: MarketCandlestickTerminalProps) {
  const [activeView, setActiveView] = useState<"ranking" | "quadrants" | "comparison" | "candlestick">(defaultView);
  const [scopeFilter, setScopeFilter] = useState<"all" | "role" | "common" | "top">(defaultScope);
  const [trendFilter, setTrendFilter] = useState<"all" | "growing" | "stable" | "cooling">("all");
  const [sortBy, setSortBy] = useState<"volume" | "growth" | "name">("volume");
  const [searchQuery, setSearchQuery] = useState("");
  const [selectedItemId, setSelectedItemId] = useState<string | null>(null);
  const [displayLimit, setDisplayLimit] = useState(15);

  // Filter items according to scope, trend, and search query
  const filteredData = useMemo(() => {
    let list = [...data];

    // Scope filter
    if (scopeFilter === "role") {
      list = list.filter((item) => item.type === "Role-Specific" || item.type === "Role Segment");
    } else if (scopeFilter === "common") {
      list = list.filter((item) => item.type === "Common Foundational");
    } else if (scopeFilter === "top") {
      list = list.sort((a, b) => b.volume - a.volume).slice(0, 10);
    }

    // Trend filter
    if (trendFilter === "growing") {
      list = list.filter((item) => item.delta != null && item.delta > 0);
    } else if (trendFilter === "stable") {
      list = list.filter((item) => item.delta === 0);
    } else if (trendFilter === "cooling") {
      list = list.filter((item) => item.delta != null && item.delta < 0);
    }

    // Search query
    if (searchQuery.trim()) {
      const q = searchQuery.toLowerCase();
      list = list.filter(
        (item) =>
          item.name.toLowerCase().includes(q) ||
          (item.category && item.category.toLowerCase().includes(q))
      );
    }

    // Sorting
    if (sortBy === "volume") {
      list.sort((a, b) => b.volume - a.volume);
    } else if (sortBy === "growth") {
      list.sort((a, b) => (b.delta ?? -999) - (a.delta ?? -999));
    } else if (sortBy === "name") {
      list.sort((a, b) => a.name.localeCompare(b.name));
    }

    return list;
  }, [data, scopeFilter, trendFilter, searchQuery, sortBy]);

  // Overall Market Statistics
  const stats = useMemo(() => {
    const total = data.length || 1;
    const growingCount = data.filter((d) => d.delta != null && d.delta > 0).length;
    const coolingCount = data.filter((d) => d.delta != null && d.delta < 0).length;
    const stableCount = data.filter((d) => d.delta === 0).length;
    const hasValidTrends = data.some((d) => d.delta != null);
    const growingPercent = Math.round((growingCount / total) * 100);
    const totalVolume = data.reduce((sum, d) => sum + d.volume, 0);
    const maxVolume = Math.max(1, ...data.map((d) => d.volume));

    return {
      total,
      growingCount,
      coolingCount,
      stableCount,
      hasValidTrends,
      growingPercent,
      totalVolume,
      maxVolume,
    };
  }, [data]);

  // Active item for top HUD inspection: defaults to selected, or first item
  const activeItem = useMemo(() => {
    if (selectedItemId) {
      const found = filteredData.find((d) => d.id === selectedItemId);
      if (found) return found;
    }
    return filteredData[0] || data[0] || null;
  }, [selectedItemId, filteredData, data]);

  // Quadrants logic for the 2x2 Market Map
  const quadrants = useMemo(() => {
    if (!filteredData.length) {
      return { stars: [], pillars: [], emerging: [], cooling: [] };
    }
    const medianVolume = stats.maxVolume * 0.35;

    const stars: CandlestickItem[] = []; // High Demand & High Growth
    const pillars: CandlestickItem[] = []; // High Demand & Stable
    const emerging: CandlestickItem[] = []; // Lower Volume & Fast Rising
    const cooling: CandlestickItem[] = []; // Cooling / Niche

    for (const item of filteredData) {
      const isHighVolume = item.volume >= medianVolume || (item.close != null && item.close >= 15);
      const isHighGrowth = item.delta != null && item.delta > 0;

      if (isHighVolume && isHighGrowth) {
        stars.push(item);
      } else if (isHighVolume && !isHighGrowth) {
        pillars.push(item);
      } else if (!isHighVolume && isHighGrowth) {
        emerging.push(item);
      } else {
        cooling.push(item);
      }
    }

    return { stars, pillars, emerging, cooling };
  }, [filteredData, stats.maxVolume]);

  // Candlestick SVG coordinates math for detailed chart
  const candleItems = useMemo(() => {
    return filteredData.slice(0, 20); // Top 20 for clean, readable spacing
  }, [filteredData]);

  const candleMaxVol = useMemo(() => {
    return Math.max(1, ...candleItems.map((d) => d.volume));
  }, [candleItems]);

  const svgHeight = 340;
  const candleAreaHeight = 210;
  const volumeAreaHeight = 60;
  const volumeTop = 250;
  const paddingLeft = 45;
  const paddingRight = 25;
  const paddingTop = 20;

  const getYForPercent = (pct: number | null | undefined) => {
    const val = pct ?? 0;
    const clamped = Math.max(0, Math.min(100, val));
    return paddingTop + candleAreaHeight - (clamped / 100) * candleAreaHeight;
  };

  return (
    <div
      className={cn(
        "rounded-2xl border border-slate-200 bg-white dark:border-slate-800 dark:bg-[#0c1324] text-slate-900 dark:text-white shadow-md overflow-hidden font-sans transition-colors",
        className
      )}
    >
      {/* 1. Header Bar: Title, Live Badge, and Summary Cards */}
      <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-200 dark:border-slate-800 bg-slate-50/80 dark:bg-[#0f182e] px-5 py-4">
        <div className="flex items-center gap-3">
          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-gradient-to-tr from-emerald-500 to-teal-600 text-white shadow-sm ring-2 ring-emerald-500/20">
            <LayoutGrid className="h-5 w-5" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h3 className="text-base font-bold tracking-tight text-slate-900 dark:text-white">
                {title}
              </h3>
              <span className="inline-flex items-center gap-1 rounded-full bg-emerald-100 dark:bg-emerald-950/70 px-2 py-0.5 text-[10px] font-bold text-emerald-800 dark:text-emerald-300 border border-emerald-300 dark:border-emerald-800">
                <span className="h-1.5 w-1.5 rounded-full bg-emerald-500 animate-pulse" />
                Live Market Map
              </span>
            </div>
            <p className="text-xs text-slate-600 dark:text-slate-400 mt-0.5">
              {subtitle}
            </p>
          </div>
        </div>

        {/* Global Summary KPI Chips */}
        <div className="flex flex-wrap items-center gap-2 text-xs">
          <div className="flex items-center gap-1.5 rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900/80 px-3 py-1.5 text-xs shadow-2xs">
            <span className="text-slate-500 dark:text-slate-400">Total Corpus:</span>
            <span className="font-bold text-slate-900 dark:text-white font-mono">
              {totalDatasetPostings.toLocaleString()} JDs
            </span>
          </div>

          {stats.hasValidTrends ? (
            <>
              <div className="flex items-center gap-1.5 rounded-lg border border-emerald-200 dark:border-emerald-800/80 bg-emerald-50 dark:bg-emerald-950/50 px-3 py-1.5 text-xs font-semibold text-emerald-800 dark:text-emerald-300">
                <TrendingUp className="h-3.5 w-3.5" />
                <span>{stats.growingPercent}% Trending Up</span>
              </div>

              <div className="flex items-center gap-1.5 rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-100 dark:bg-slate-900/60 px-3 py-1.5 text-xs font-medium text-slate-700 dark:text-slate-300">
                <span>{stats.stableCount} Core Stable</span>
              </div>
            </>
          ) : (
            <div className="flex items-center gap-1.5 rounded-lg border border-amber-200 dark:border-amber-800/80 bg-amber-50 dark:bg-amber-950/50 px-3 py-1.5 text-xs font-medium text-amber-800 dark:text-amber-300">
              <Info className="h-3.5 w-3.5" />
              <span>{totalDatasetPostings < 30 ? "Insufficient Postings (< 30)" : "No Comparative Period Data"}</span>
            </div>
          )}
        </div>
      </div>

      {/* 2. Interactive Inspector HUD: Selected Item Card */}
      {activeItem && (
        <div className="border-b border-slate-200 dark:border-slate-800 bg-slate-100/60 dark:bg-[#091021] px-5 py-3.5">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div className="space-y-1">
              <div className="flex flex-wrap items-center gap-2">
                <span className="text-sm font-bold text-slate-900 dark:text-white">
                  {activeItem.name}
                </span>
                <span
                  className={cn(
                    "inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[11px] font-semibold border",
                    activeItem.delta != null && activeItem.delta > 0
                      ? "bg-emerald-100 text-emerald-800 border-emerald-300 dark:bg-emerald-950/70 dark:text-emerald-300 dark:border-emerald-800"
                      : activeItem.delta != null && activeItem.delta < 0
                      ? "bg-rose-100 text-rose-800 border-rose-300 dark:bg-rose-950/70 dark:text-rose-300 dark:border-rose-800"
                      : "bg-slate-200 text-slate-800 border-slate-300 dark:bg-slate-800 dark:text-slate-300 dark:border-slate-700"
                  )}
                >
                  {activeItem.delta != null && activeItem.delta > 0 ? (
                    <>
                      <TrendingUp className="h-3 w-3" />
                      <span>Surging Demand (+{activeItem.delta} pp)</span>
                    </>
                  ) : activeItem.delta != null && activeItem.delta < 0 ? (
                    <>
                      <TrendingDown className="h-3 w-3" />
                      <span>Cooling Off ({activeItem.delta} pp)</span>
                    </>
                  ) : activeItem.delta === 0 ? (
                    <span>● Core Foundation (Stable)</span>
                  ) : (
                    <span>● Insufficient Historical Data</span>
                  )}
                </span>
                {activeItem.category && (
                  <span className="text-xs text-slate-500 dark:text-slate-400">
                    · {activeItem.category}
                  </span>
                )}
              </div>
              <p className="text-xs text-slate-600 dark:text-slate-400">
                {activeItem.delta != null && activeItem.delta > 0
                  ? `Demand has grown from ${activeItem.open}% to ${activeItem.close}% across ${activeItem.volume.toLocaleString()} verified job descriptions.`
                  : activeItem.delta != null && activeItem.delta < 0
                  ? `Hiring frequency shifted from ${activeItem.open}% to ${activeItem.close}% across ${activeItem.volume.toLocaleString()} job postings.`
                  : activeItem.delta === 0
                  ? `Stable requirement with ${activeItem.close}% presence across ${activeItem.volume.toLocaleString()} postings.`
                  : activeItem.close != null
                  ? `Verified presence in ${activeItem.close}% of relevant job postings (${activeItem.volume.toLocaleString()} JDs).`
                  : `Insufficient verified posting volume to calculate market demand (${activeItem.volume.toLocaleString()} JDs).`}
              </p>
            </div>

            {/* Quick Inspection Metrics */}
            <div className="flex flex-wrap items-center gap-3 text-xs">
              <div className="rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 px-3 py-1.5 shadow-2xs">
                <span className="text-[10px] uppercase font-semibold text-slate-400 block">Market Demand</span>
                <span className="text-sm font-bold text-slate-900 dark:text-white font-mono">
                  {activeItem.close != null ? `${activeItem.close}%` : "—"}
                </span>
              </div>
              <div className="rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 px-3 py-1.5 shadow-2xs">
                <span className="text-[10px] uppercase font-semibold text-slate-400 block">Baseline (P1)</span>
                <span className="text-sm font-semibold text-slate-700 dark:text-slate-300 font-mono">
                  {activeItem.open != null ? `${activeItem.open}%` : "—"}
                </span>
              </div>
              <div className="rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 px-3 py-1.5 shadow-2xs">
                <span className="text-[10px] uppercase font-semibold text-slate-400 block">Growth Momentum</span>
                <span
                  className={cn(
                    "text-sm font-bold font-mono",
                    activeItem.delta != null && activeItem.delta > 0
                      ? "text-emerald-600 dark:text-emerald-400"
                      : activeItem.delta != null && activeItem.delta < 0
                      ? "text-rose-600 dark:text-rose-400"
                      : "text-slate-600 dark:text-slate-400"
                  )}
                >
                  {activeItem.delta != null
                    ? (activeItem.delta >= 0 ? `+${activeItem.delta} pp` : `${activeItem.delta} pp`)
                    : "—"}
                </span>
              </div>
              <div className="rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 px-3 py-1.5 shadow-2xs">
                <span className="text-[10px] uppercase font-semibold text-slate-400 block">Verified JDs</span>
                <span className="text-sm font-bold text-sky-600 dark:text-sky-400 font-mono">
                  {activeItem.volume.toLocaleString()}
                </span>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* 3. Control Bar: View Switcher, Search, Scope & Trend Filters */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-[#0c1426] px-5 py-2.5 text-xs">
        {/* View Switcher Tabs (Simple & Understandable!) */}
        <div className="flex items-center gap-1 rounded-xl bg-slate-200/80 dark:bg-slate-900/90 p-1 border border-slate-300/80 dark:border-slate-800">
          <button
            type="button"
            onClick={() => setActiveView("ranking")}
            className={cn(
              "flex items-center gap-1.5 rounded-lg px-3 py-1.5 font-semibold text-xs transition-all",
              activeView === "ranking"
                ? "bg-white dark:bg-emerald-600 text-slate-950 dark:text-white shadow-xs"
                : "text-slate-600 dark:text-slate-400 hover:text-slate-950 dark:hover:text-white"
            )}
          >
            <ListOrdered className="h-3.5 w-3.5" />
            <span>Demand Ranking</span>
          </button>

          <button
            type="button"
            onClick={() => setActiveView("quadrants")}
            className={cn(
              "flex items-center gap-1.5 rounded-lg px-3 py-1.5 font-semibold text-xs transition-all",
              activeView === "quadrants"
                ? "bg-white dark:bg-emerald-600 text-slate-950 dark:text-white shadow-xs"
                : "text-slate-600 dark:text-slate-400 hover:text-slate-950 dark:hover:text-white"
            )}
          >
            <LayoutGrid className="h-3.5 w-3.5" />
            <span>Market Map (2×2)</span>
          </button>

          <button
            type="button"
            onClick={() => setActiveView("comparison")}
            className={cn(
              "flex items-center gap-1.5 rounded-lg px-3 py-1.5 font-semibold text-xs transition-all",
              activeView === "comparison"
                ? "bg-white dark:bg-emerald-600 text-slate-950 dark:text-white shadow-xs"
                : "text-slate-600 dark:text-slate-400 hover:text-slate-950 dark:hover:text-white"
            )}
          >
            <Activity className="h-3.5 w-3.5" />
            <span>Growth Momentum</span>
          </button>

          <button
            type="button"
            onClick={() => setActiveView("candlestick")}
            className={cn(
              "flex items-center gap-1.5 rounded-lg px-3 py-1.5 font-semibold text-xs transition-all",
              activeView === "candlestick"
                ? "bg-white dark:bg-slate-800 text-slate-950 dark:text-white shadow-xs"
                : "text-slate-600 dark:text-slate-400 hover:text-slate-950 dark:hover:text-white"
            )}
          >
            <CandlestickChart className="h-3.5 w-3.5" />
            <span>Detailed Trend</span>
          </button>
        </div>

        {/* Search Input */}
        <div className="flex flex-1 max-w-xs items-center gap-2 rounded-xl border border-slate-300 dark:border-slate-800 bg-white dark:bg-slate-900/90 px-3 py-1.5 text-xs shadow-2xs">
          <Search className="h-3.5 w-3.5 text-slate-400" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search role or skill…"
            className="w-full bg-transparent text-xs text-slate-900 dark:text-white placeholder:text-slate-400 focus:outline-none"
          />
          {searchQuery && (
            <button
              type="button"
              onClick={() => setSearchQuery("")}
              className="text-xs text-slate-400 hover:text-slate-900 dark:hover:text-white"
            >
              ✕
            </button>
          )}
        </div>

        {/* Skill Scope Filters (When enabled) */}
        {allowSkillScopeFilter && (
          <div className="flex items-center gap-1 rounded-xl bg-slate-200/80 dark:bg-slate-900/90 p-1 border border-slate-300/80 dark:border-slate-800">
            <button
              type="button"
              onClick={() => setScopeFilter("all")}
              className={cn(
                "rounded-lg px-2.5 py-1 text-[11px] font-semibold transition-all",
                scopeFilter === "all"
                  ? "bg-white dark:bg-slate-800 text-slate-900 dark:text-white shadow-2xs"
                  : "text-slate-500 hover:text-slate-900 dark:text-slate-400 dark:hover:text-white"
              )}
            >
              All Skills
            </button>
            <button
              type="button"
              onClick={() => setScopeFilter("role")}
              className={cn(
                "rounded-lg px-2.5 py-1 text-[11px] font-semibold transition-all",
                scopeFilter === "role"
                  ? "bg-emerald-500 text-white shadow-2xs"
                  : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white"
              )}
            >
              Role-Specific
            </button>
            <button
              type="button"
              onClick={() => setScopeFilter("common")}
              className={cn(
                "rounded-lg px-2.5 py-1 text-[11px] font-semibold transition-all",
                scopeFilter === "common"
                  ? "bg-emerald-500 text-white shadow-2xs"
                  : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white"
              )}
            >
              Foundational
            </button>
            <button
              type="button"
              onClick={() => setScopeFilter("top")}
              className={cn(
                "rounded-lg px-2.5 py-1 text-[11px] font-semibold transition-all",
                scopeFilter === "top"
                  ? "bg-emerald-500 text-white shadow-2xs"
                  : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white"
              )}
            >
              Top 10
            </button>
          </div>
        )}

        {/* Quick Filter: Trend Buttons & Sort Selector */}
        <div className="flex items-center gap-2">
          <div className="flex items-center gap-1 rounded-xl bg-slate-200/80 dark:bg-slate-900/90 p-1 border border-slate-300/80 dark:border-slate-800">
            <button
              type="button"
              onClick={() => setTrendFilter("all")}
              className={cn(
                "rounded-lg px-2.5 py-1 text-[11px] font-semibold transition-all",
                trendFilter === "all"
                  ? "bg-white dark:bg-slate-800 text-slate-900 dark:text-white shadow-2xs"
                  : "text-slate-500 hover:text-slate-900 dark:text-slate-400 dark:hover:text-white"
              )}
            >
              All ({data.length})
            </button>
            <button
              type="button"
              onClick={() => setTrendFilter("growing")}
              className={cn(
                "rounded-lg px-2.5 py-1 text-[11px] font-semibold transition-all",
                trendFilter === "growing"
                  ? "bg-emerald-500 text-white shadow-2xs"
                  : "text-emerald-700 dark:text-emerald-400 hover:text-emerald-900"
              )}
            >
              ▲ Rising
            </button>
            <button
              type="button"
              onClick={() => setTrendFilter("cooling")}
              className={cn(
                "rounded-lg px-2.5 py-1 text-[11px] font-semibold transition-all",
                trendFilter === "cooling"
                  ? "bg-rose-500 text-white shadow-2xs"
                  : "text-rose-700 dark:text-rose-400 hover:text-rose-900"
              )}
            >
              ▼ Cooling
            </button>
          </div>

          <select
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value as "volume" | "growth" | "name")}
            className="rounded-xl border border-slate-300 dark:border-slate-800 bg-white dark:bg-slate-900 px-2.5 py-1.5 text-xs text-slate-700 dark:text-slate-300 focus:outline-none shadow-2xs"
          >
            <option value="volume">Sort by Volume</option>
            <option value="growth">Sort by Growth</option>
            <option value="name">Sort A–Z</option>
          </select>
        </div>
      </div>

      {/* 4. Main Body: Renders based on activeView */}
      <div className="p-5">
        {filteredData.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-16 text-center text-slate-500">
            <Info className="h-8 w-8 text-slate-400 mb-2" />
            <p className="text-sm font-semibold text-slate-700 dark:text-slate-300">
              No matching skills or roles found
            </p>
            <p className="text-xs text-slate-500 mt-1">
              Try adjusting your search query or switching filters.
            </p>
            <button
              type="button"
              onClick={() => {
                setSearchQuery("");
                setTrendFilter("all");
                setScopeFilter("all");
              }}
              className="mt-3 text-xs font-semibold text-emerald-600 hover:underline"
            >
              Clear all filters
            </button>
          </div>
        ) : activeView === "ranking" ? (
          /* VIEW 1: DEMAND RANKING (SIMPLE, INTUITIVE BARS) */
          <div className="space-y-2.5">
            <div className="flex items-center justify-between text-xs text-slate-500 dark:text-slate-400 px-2 pb-1 font-medium">
              <span>Role / Skill Demand Ranking</span>
              <span>Market Demand &amp; Verified Posting Volume</span>
            </div>

            {filteredData.slice(0, displayLimit).map((item, idx) => {
              const isSelected = activeItem?.id === item.id;
              const percentOfMax = stats.maxVolume > 0
                ? Math.min(100, Math.round((item.volume / stats.maxVolume) * 100))
                : 0;

              return (
                <div
                  key={item.id}
                  onClick={() => setSelectedItemId(item.id)}
                  className={cn(
                    "group relative flex flex-wrap items-center justify-between gap-4 rounded-xl border p-3.5 transition-all duration-150 cursor-pointer",
                    isSelected
                      ? "border-emerald-500 bg-emerald-50/50 dark:border-emerald-500/80 dark:bg-emerald-950/20 shadow-xs"
                      : "border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900/60 hover:border-slate-300 dark:hover:border-slate-700 hover:bg-slate-50 dark:hover:bg-slate-900"
                  )}
                >
                  {/* Left: Rank, Name, Category */}
                  <div className="flex items-center gap-3 min-w-[240px] flex-1">
                    <span
                      className={cn(
                        "flex h-6 w-6 shrink-0 items-center justify-center rounded-lg text-xs font-bold font-mono",
                        idx < 3
                          ? "bg-amber-100 text-amber-800 dark:bg-amber-950/80 dark:text-amber-300"
                          : "bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-400"
                      )}
                    >
                      #{idx + 1}
                    </span>
                    <div className="truncate">
                      <div className="flex items-center gap-2">
                        <span className="text-sm font-bold text-slate-900 dark:text-white truncate">
                          {item.name}
                        </span>
                        {item.delta != null && item.delta > 0 && (
                          <span className="inline-flex items-center gap-0.5 rounded px-1.5 py-0.2 text-[10px] font-bold bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300">
                            ▲ +{item.delta} pp
                          </span>
                        )}
                        {item.delta != null && item.delta < 0 && (
                          <span className="inline-flex items-center gap-0.5 rounded px-1.5 py-0.2 text-[10px] font-bold bg-rose-100 text-rose-800 dark:bg-rose-950 dark:text-rose-300">
                            ▼ {item.delta} pp
                          </span>
                        )}
                      </div>
                      {item.category && (
                        <span className="text-xs text-slate-500 dark:text-slate-400">
                          {item.category}
                        </span>
                      )}
                    </div>
                  </div>

                  {/* Right: Visual Progress Bar & Metrics */}
                  <div className="flex items-center gap-4 min-w-[280px]">
                    <div className="flex-1 space-y-1">
                      <div className="flex justify-between items-center text-xs font-semibold">
                        <span className={item.close !== null ? "text-slate-600 dark:text-slate-400" : "text-amber-600 dark:text-amber-400 font-medium"}>
                          {item.close !== null ? `${item.close}% demand` : "Insufficient data"}
                        </span>
                        <span className="font-mono text-slate-900 dark:text-white">
                          {item.volume.toLocaleString()} JDs
                        </span>
                      </div>
                      {item.close !== null ? (
                        <div className="h-2 w-full rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden">
                          <div
                            className={cn(
                              "h-full rounded-full transition-all duration-300",
                              item.volume === 0
                                ? "bg-slate-300 dark:bg-slate-700"
                                : item.delta != null && item.delta > 0
                                ? "bg-gradient-to-r from-emerald-500 to-teal-500"
                                : item.delta != null && item.delta < 0
                                ? "bg-gradient-to-r from-rose-500 to-amber-500"
                                : "bg-slate-400 dark:bg-slate-600"
                            )}
                            style={{
                              width: item.volume === 0 ? "0%" : `${Math.max(6, percentOfMax)}%`
                            }}
                          />
                        </div>
                      ) : (
                        <div className="flex items-center gap-1.5 py-0.5">
                          <span className="text-[11px] text-slate-400 dark:text-slate-500 italic">No market evidence collected</span>
                        </div>
                      )}
                    </div>

                    <button
                      type="button"
                      className="shrink-0 text-slate-400 group-hover:text-emerald-600 dark:group-hover:text-emerald-400 transition-colors"
                      title="Inspect details"
                    >
                      <ArrowRight className="h-4 w-4" />
                    </button>
                  </div>
                </div>
              );
            })}

            {filteredData.length > displayLimit && (
              <div className="pt-2 text-center">
                <button
                  type="button"
                  onClick={() => setDisplayLimit((prev) => prev + 25)}
                  className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 px-4 py-2 text-xs font-semibold text-slate-700 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800 transition shadow-2xs"
                >
                  <span>Show More Roles ({filteredData.length - displayLimit} remaining)</span>
                  <ChevronDown className="h-3.5 w-3.5" />
                </button>
              </div>
            )}
          </div>
        ) : activeView === "quadrants" ? (
          /* VIEW 2: 2x2 MARKET MAP QUADRANTS */
          totalDatasetPostings < 30 || !stats.hasValidTrends ? (
            <div className="rounded-xl border border-amber-300/80 bg-amber-50/50 p-6 text-center text-xs text-amber-900 dark:border-amber-800/80 dark:bg-amber-950/20 dark:text-amber-300">
              <h4 className="text-sm font-bold">Market Demand Quadrants Unavailable</h4>
              <p className="mt-1 text-slate-600 dark:text-slate-400">
                Demand classification into growth quadrants requires at least 30 verified job descriptions with comparative period data.
              </p>
            </div>
          ) : (
          <div className="space-y-4">
            <div className="text-xs text-slate-500 dark:text-slate-400 flex items-center justify-between">
              <span>Interactive 2×2 Market Map: Categorized by Hiring Demand vs Growth Momentum</span>
              <span>Click any card to inspect full details</span>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {/* Quadrant 1: Stars (High Demand & High Growth) */}
              <div className="rounded-xl border border-emerald-300/80 dark:border-emerald-800/80 bg-emerald-50/40 dark:bg-emerald-950/20 p-4 space-y-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="flex h-6 w-6 items-center justify-center rounded-lg bg-emerald-500 text-white text-xs font-bold">
                      🚀
                    </span>
                    <div>
                      <h4 className="text-sm font-bold text-emerald-950 dark:text-emerald-300">
                        High Demand &amp; High Growth
                      </h4>
                      <p className="text-[11px] text-emerald-800/80 dark:text-emerald-400/80">
                        Top market priority — surging in employer demand
                      </p>
                    </div>
                  </div>
                  <span className="rounded-full bg-emerald-100 dark:bg-emerald-900/60 px-2 py-0.5 text-xs font-bold text-emerald-800 dark:text-emerald-300 font-mono">
                    {quadrants.stars.length}
                  </span>
                </div>

                <div className="flex flex-wrap gap-1.5 max-h-64 overflow-y-auto pr-1">
                  {quadrants.stars.map((item) => (
                    <button
                      key={item.id}
                      type="button"
                      onClick={() => setSelectedItemId(item.id)}
                      className={cn(
                        "inline-flex items-center gap-1.5 rounded-lg border px-2.5 py-1 text-xs font-medium transition",
                        activeItem?.id === item.id
                          ? "border-emerald-600 bg-emerald-600 text-white shadow-xs font-bold"
                          : "border-emerald-200 dark:border-emerald-800 bg-white dark:bg-emerald-950/60 text-emerald-950 dark:text-emerald-200 hover:border-emerald-400"
                      )}
                    >
                      <span>{item.name}</span>
                      <span className="font-mono text-[10px] opacity-80">+{item.delta}%</span>
                    </button>
                  ))}
                  {quadrants.stars.length === 0 && (
                    <span className="text-xs text-slate-500 italic">No items currently in this quadrant.</span>
                  )}
                </div>
              </div>

              {/* Quadrant 2: Pillars (High Demand & Stable) */}
              <div className="rounded-xl border border-sky-300/80 dark:border-sky-800/80 bg-sky-50/40 dark:bg-sky-950/20 p-4 space-y-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="flex h-6 w-6 items-center justify-center rounded-lg bg-sky-500 text-white text-xs font-bold">
                      🏛️
                    </span>
                    <div>
                      <h4 className="text-sm font-bold text-sky-950 dark:text-sky-300">
                        Core Pillars (High Volume &amp; Stable)
                      </h4>
                      <p className="text-[11px] text-sky-800/80 dark:text-sky-400/80">
                        Foundational workforce requirements across industries
                      </p>
                    </div>
                  </div>
                  <span className="rounded-full bg-sky-100 dark:bg-sky-900/60 px-2 py-0.5 text-xs font-bold text-sky-800 dark:text-sky-300 font-mono">
                    {quadrants.pillars.length}
                  </span>
                </div>

                <div className="flex flex-wrap gap-1.5 max-h-64 overflow-y-auto pr-1">
                  {quadrants.pillars.map((item) => (
                    <button
                      key={item.id}
                      type="button"
                      onClick={() => setSelectedItemId(item.id)}
                      className={cn(
                        "inline-flex items-center gap-1.5 rounded-lg border px-2.5 py-1 text-xs font-medium transition",
                        activeItem?.id === item.id
                          ? "border-sky-600 bg-sky-600 text-white shadow-xs font-bold"
                          : "border-sky-200 dark:border-sky-800 bg-white dark:bg-sky-950/60 text-sky-950 dark:text-sky-200 hover:border-sky-400"
                      )}
                    >
                      <span>{item.name}</span>
                      <span className="font-mono text-[10px] opacity-80">{item.volume.toLocaleString()} JDs</span>
                    </button>
                  ))}
                  {quadrants.pillars.length === 0 && (
                    <span className="text-xs text-slate-500 italic">No items currently in this quadrant.</span>
                  )}
                </div>
              </div>

              {/* Quadrant 3: Emerging (Lower Volume & Fast Rising) */}
              <div className="rounded-xl border border-amber-300/80 dark:border-amber-800/80 bg-amber-50/40 dark:bg-amber-950/20 p-4 space-y-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="flex h-6 w-6 items-center justify-center rounded-lg bg-amber-500 text-white text-xs font-bold">
                      ⚡
                    </span>
                    <div>
                      <h4 className="text-sm font-bold text-amber-950 dark:text-amber-300">
                        Emerging Capabilities
                      </h4>
                      <p className="text-[11px] text-amber-800/80 dark:text-amber-400/80">
                        Fast-rising niche skills gaining market momentum
                      </p>
                    </div>
                  </div>
                  <span className="rounded-full bg-amber-100 dark:bg-amber-900/60 px-2 py-0.5 text-xs font-bold text-amber-800 dark:text-amber-300 font-mono">
                    {quadrants.emerging.length}
                  </span>
                </div>

                <div className="flex flex-wrap gap-1.5 max-h-64 overflow-y-auto pr-1">
                  {quadrants.emerging.map((item) => (
                    <button
                      key={item.id}
                      type="button"
                      onClick={() => setSelectedItemId(item.id)}
                      className={cn(
                        "inline-flex items-center gap-1.5 rounded-lg border px-2.5 py-1 text-xs font-medium transition",
                        activeItem?.id === item.id
                          ? "border-amber-600 bg-amber-600 text-white shadow-xs font-bold"
                          : "border-amber-200 dark:border-amber-800 bg-white dark:bg-amber-950/60 text-amber-950 dark:text-amber-200 hover:border-amber-400"
                      )}
                    >
                      <span>{item.name}</span>
                      <span className="font-mono text-[10px] opacity-80">▲ +{item.delta}%</span>
                    </button>
                  ))}
                  {quadrants.emerging.length === 0 && (
                    <span className="text-xs text-slate-500 italic">No items currently in this quadrant.</span>
                  )}
                </div>
              </div>

              {/* Quadrant 4: Cooling / Niche */}
              <div className="rounded-xl border border-slate-300 dark:border-slate-800 bg-slate-50 dark:bg-slate-900/40 p-4 space-y-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="flex h-6 w-6 items-center justify-center rounded-lg bg-slate-500 text-white text-xs font-bold">
                      ❄️
                    </span>
                    <div>
                      <h4 className="text-sm font-bold text-slate-900 dark:text-slate-300">
                        Cooling / Mature Niche
                      </h4>
                      <p className="text-[11px] text-slate-500">
                        Established or moderating hiring frequency
                      </p>
                    </div>
                  </div>
                  <span className="rounded-full bg-slate-200 dark:bg-slate-800 px-2 py-0.5 text-xs font-bold text-slate-700 dark:text-slate-300 font-mono">
                    {quadrants.cooling.length}
                  </span>
                </div>

                <div className="flex flex-wrap gap-1.5 max-h-64 overflow-y-auto pr-1">
                  {quadrants.cooling.map((item) => (
                    <button
                      key={item.id}
                      type="button"
                      onClick={() => setSelectedItemId(item.id)}
                      className={cn(
                        "inline-flex items-center gap-1.5 rounded-lg border px-2.5 py-1 text-xs font-medium transition",
                        activeItem?.id === item.id
                          ? "border-slate-700 bg-slate-700 text-white shadow-xs font-bold"
                          : "border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-slate-700 dark:text-slate-300 hover:border-slate-400"
                      )}
                    >
                      <span>{item.name}</span>
                      <span className="font-mono text-[10px] opacity-75">{item.delta}%</span>
                    </button>
                  ))}
                  {quadrants.cooling.length === 0 && (
                    <span className="text-xs text-slate-500 italic">No items currently in this quadrant.</span>
                  )}
                </div>
              </div>
            </div>
          </div>
          )
        ) : activeView === "comparison" ? (
          /* VIEW 3: GROWTH MOMENTUM & COMPARISON (BASELINE VS RECENT) */
          totalDatasetPostings < 30 || !stats.hasValidTrends ? (
            <div className="rounded-xl border border-amber-300/80 bg-amber-50/50 p-6 text-center text-xs text-amber-900 dark:border-amber-800/80 dark:bg-amber-950/20 dark:text-amber-300">
              <h4 className="text-sm font-bold">Period Comparison Unavailable</h4>
              <p className="mt-1 text-slate-600 dark:text-slate-400">
                Comparative analysis requires verified postings across both baseline (P1) and recent (P2) observation windows with sample size ≥ 30.
              </p>
            </div>
          ) : (
          <div className="space-y-3">
            <div className="flex items-center justify-between text-xs text-slate-500 dark:text-slate-400 px-2 pb-1 font-medium">
              <span>Role / Skill</span>
              <div className="flex items-center gap-8">
                <span>Baseline (P1) → Recent (P2)</span>
                <span>Growth Delta</span>
              </div>
            </div>

            {filteredData.slice(0, displayLimit).map((item) => {
              const isSelected = activeItem?.id === item.id;

              return (
                <div
                  key={item.id}
                  onClick={() => setSelectedItemId(item.id)}
                  className={cn(
                    "flex flex-wrap items-center justify-between gap-4 rounded-xl border p-3 transition cursor-pointer",
                    isSelected
                      ? "border-emerald-500 bg-emerald-50/50 dark:border-emerald-500/80 dark:bg-emerald-950/20"
                      : "border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900/60 hover:bg-slate-50 dark:hover:bg-slate-900"
                  )}
                >
                  <div className="min-w-[200px]">
                    <span className="text-sm font-bold text-slate-900 dark:text-white block">
                      {item.name}
                    </span>
                    <span className="text-xs text-slate-500 dark:text-slate-400">
                      {item.volume.toLocaleString()} verified job postings
                    </span>
                  </div>

                  <div className="flex items-center gap-6">
                    {/* Visual Comparison Shift */}
                    {item.open != null && item.close != null ? (
                      <div className="flex items-center gap-2">
                        <span className="font-mono text-xs font-medium text-slate-500">
                          {item.open}%
                        </span>
                        <div className="relative h-2 w-32 rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden">
                          <div
                            className="absolute h-full rounded-full bg-slate-300 dark:bg-slate-700"
                            style={{ width: `${item.open}%` }}
                          />
                          <div
                            className={cn(
                              "absolute h-full rounded-full opacity-80",
                              item.delta != null && item.delta > 0 ? "bg-emerald-500" : "bg-rose-500"
                            )}
                            style={{
                              left: `${Math.min(item.open, item.close)}%`,
                              width: `${Math.abs(item.close - item.open)}%`,
                            }}
                          />
                        </div>
                        <span className="font-mono text-xs font-bold text-slate-900 dark:text-white">
                          {item.close}%
                        </span>
                      </div>
                    ) : (
                      <span className="font-mono text-xs text-slate-400 italic">
                        {item.close != null ? `${item.close}% (no baseline)` : "Insufficient data"}
                      </span>
                    )}

                    {/* Growth Pill */}
                    <span
                      className={cn(
                        "inline-flex w-20 justify-center rounded-lg px-2.5 py-1 text-xs font-bold font-mono border",
                        item.delta != null && item.delta > 0
                          ? "bg-emerald-100 text-emerald-800 border-emerald-300 dark:bg-emerald-950 dark:text-emerald-300 dark:border-emerald-800"
                          : item.delta != null && item.delta < 0
                          ? "bg-rose-100 text-rose-800 border-rose-300 dark:bg-rose-950 dark:text-rose-300 dark:border-rose-800"
                          : "bg-slate-100 text-slate-700 border-slate-300 dark:bg-slate-800 dark:text-slate-300 dark:border-slate-700"
                      )}
                    >
                      {item.delta != null ? (item.delta >= 0 ? `+${item.delta} pp` : `${item.delta} pp`) : "—"}
                    </span>
                  </div>
                </div>
              );
            })}
          </div>
          )
        ) : (
          /* VIEW 4: DETAILED CANDLESTICKS (CLEANED UP, NON-OVERLAPPING) */
          totalDatasetPostings < 30 || !stats.hasValidTrends ? (
            <div className="rounded-xl border border-amber-300/80 bg-amber-50/50 p-6 text-center text-xs text-amber-900 dark:border-amber-800/80 dark:bg-amber-950/20 dark:text-amber-300">
              <h4 className="text-sm font-bold">Candlestick Chart Unavailable</h4>
              <p className="mt-1 text-slate-600 dark:text-slate-400">
                Historical candlestick visualization requires verified baseline (P1) and recent (P2) job postings meeting the minimum sample threshold of 30.
              </p>
            </div>
          ) : (
          <div className="relative p-2 overflow-x-auto">
            <div className="mb-3 flex items-center justify-between text-xs text-slate-500 dark:text-slate-400">
              <span>Detailed Trend &amp; Spread (Showing top 20 roles with full spacing)</span>
              <span>Baseline (P1) vs Recent (P2) demand range</span>
            </div>

            <div style={{ minWidth: `${Math.max(720, candleItems.length * 48)}px` }}>
              <svg
                width="100%"
                height={svgHeight}
                viewBox={`0 0 ${Math.max(720, candleItems.length * 48)} ${svgHeight}`}
                className="overflow-visible select-none"
              >
                <defs>
                  <linearGradient id="bullishGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#10b981" stopOpacity="0.95" />
                    <stop offset="100%" stopColor="#059669" stopOpacity="0.8" />
                  </linearGradient>
                  <linearGradient id="bearishGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#f43f5e" stopOpacity="0.95" />
                    <stop offset="100%" stopColor="#be123c" stopOpacity="0.8" />
                  </linearGradient>
                </defs>

                {/* Y-Axis Grid Lines (0%, 25%, 50%, 75%, 100%) */}
                {[0, 25, 50, 75, 100].map((pct) => {
                  const y = getYForPercent(pct);
                  return (
                    <g key={pct}>
                      <line
                        x1={paddingLeft}
                        y1={y}
                        x2="98%"
                        y2={y}
                        stroke="#334155"
                        strokeDasharray="4 4"
                        strokeWidth={1}
                        strokeOpacity={0.3}
                      />
                      <text
                        x={paddingLeft - 8}
                        y={y + 3}
                        textAnchor="end"
                        fill="#94a3b8"
                        fontSize={10}
                        fontFamily="monospace"
                      >
                        {pct}%
                      </text>
                    </g>
                  );
                })}

                {/* Split line for volume */}
                <line
                  x1={paddingLeft}
                  y1={volumeTop - 10}
                  x2="98%"
                  y2={volumeTop - 10}
                  stroke="#334155"
                  strokeWidth={1}
                  strokeOpacity={0.5}
                />
                <text
                  x={paddingLeft}
                  y={volumeTop - 14}
                  fill="#94a3b8"
                  fontSize={9}
                  fontFamily="monospace"
                  fontWeight="bold"
                >
                  VERIFIED POSTING VOLUME (MAX: {candleMaxVol.toLocaleString()} JDs)
                </text>

                {/* Render Each Candlestick with clean spacing */}
                {candleItems.map((item, index) => {
                  const totalWidth = Math.max(720, candleItems.length * 48);
                  const availableWidth = totalWidth - paddingLeft - paddingRight;
                  const slotWidth = availableWidth / candleItems.length;
                  const x = paddingLeft + index * slotWidth + slotWidth / 2;
                  const candleWidth = Math.max(12, Math.min(22, slotWidth * 0.45));

                  const openY = getYForPercent(item.open);
                  const closeY = getYForPercent(item.close);
                  const highY = getYForPercent(item.high);
                  const lowY = getYForPercent(item.low);

                  const bodyTop = Math.min(openY, closeY);
                  const bodyHeight = Math.max(3, Math.abs(closeY - openY));

                  const isBull = item.delta != null ? item.delta >= 0 : (item.close ?? 0) >= (item.open ?? 0);
                  const candleColor = isBull ? "url(#bullishGrad)" : "url(#bearishGrad)";
                  const wickColor = isBull ? "#10b981" : "#f43f5e";
                  const isHovered = activeItem?.id === item.id;

                  const volHeight = Math.max(3, (item.volume / candleMaxVol) * volumeAreaHeight);
                  const volY = volumeTop + volumeAreaHeight - volHeight;

                  return (
                    <g
                      key={item.id}
                      onClick={() => setSelectedItemId(item.id)}
                      className="cursor-pointer"
                    >
                      {/* Hover column background */}
                      {isHovered && (
                        <rect
                          x={x - slotWidth / 2}
                          y={paddingTop}
                          width={slotWidth}
                          height={svgHeight - paddingTop - 25}
                          fill="#10b981"
                          opacity={0.08}
                          rx={4}
                        />
                      )}

                      {/* Wick */}
                      <line
                        x1={x}
                        y1={highY}
                        x2={x}
                        y2={lowY}
                        stroke={wickColor}
                        strokeWidth={isHovered ? 2.5 : 1.5}
                        strokeLinecap="round"
                      />

                      {/* Candle Body */}
                      <rect
                        x={x - candleWidth / 2}
                        y={bodyTop}
                        width={candleWidth}
                        height={bodyHeight}
                        fill={candleColor}
                        stroke={isHovered ? "#ffffff" : wickColor}
                        strokeWidth={isHovered ? 1.5 : 1}
                        rx={2}
                      />

                      {/* Volume Bar */}
                      <rect
                        x={x - candleWidth / 2}
                        y={volY}
                        width={candleWidth}
                        height={volHeight}
                        fill={isBull ? "#10b981" : "#f43f5e"}
                        opacity={isHovered ? 0.95 : 0.65}
                        rx={1}
                      />

                      {/* Readable X-axis label */}
                      <text
                        x={x}
                        y={svgHeight - 8}
                        textAnchor="end"
                        transform={`rotate(-35, ${x}, ${svgHeight - 8})`}
                        fill={isHovered ? "#10b981" : "#64748b"}
                        fontSize={10}
                        fontWeight={isHovered ? "bold" : "normal"}
                      >
                        {item.name.length > 15 ? `${item.name.slice(0, 14)}…` : item.name}
                      </text>
                    </g>
                  );
                })}
              </svg>
            </div>
          </div>
          )
        )}
      </div>

      {/* 5. Footer: Simple Legend & Item Count */}
      <div className="flex flex-wrap items-center justify-between gap-4 border-t border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-[#0c1426] px-5 py-3 text-xs">
        {stats.hasValidTrends ? (
          <div className="flex flex-wrap items-center gap-4 text-xs text-slate-600 dark:text-slate-400">
            <div className="flex items-center gap-1.5">
              <span className="h-3 w-3 rounded-full bg-emerald-500 inline-block" />
              <span>High Demand &amp; Rising</span>
            </div>
            <div className="flex items-center gap-1.5">
              <span className="h-3 w-3 rounded-full bg-sky-500 inline-block" />
              <span>Core Foundation</span>
            </div>
            <div className="flex items-center gap-1.5">
              <span className="h-3 w-3 rounded-full bg-rose-500 inline-block" />
              <span>Cooling Demand</span>
            </div>
          </div>
        ) : (
          <div className="text-xs text-slate-500 dark:text-slate-400 italic">
            Demand momentum classifications hidden (insufficient comparative postings).
          </div>
        )}

        <div className="font-mono text-xs text-slate-500 dark:text-slate-400">
          Showing <strong className="text-slate-900 dark:text-white">{filteredData.length}</strong> of{" "}
          <strong className="text-slate-900 dark:text-white">{data.length}</strong> items
        </div>
      </div>
    </div>
  );
}
