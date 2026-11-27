"use client";

import Link from "next/link";
import { ArrowRight, Compass, ShieldCheck, Layers, GitBranch } from "lucide-react";
import type { PersonaDrilldownItem } from "./types";

interface PersonaDrilldownGridProps {
  items: PersonaDrilldownItem[];
  isLoading?: boolean;
}

export function PersonaDrilldownGrid({ items, isLoading }: PersonaDrilldownGridProps) {
  if (isLoading || !items || items.length === 0) {
    return null;
  }

  const getBadgeStyle = (variant?: string) => {
    switch (variant) {
      case "success":
        return "bg-emerald-50 text-emerald-800 dark:bg-emerald-950/40 dark:text-emerald-300 border-emerald-200 dark:border-emerald-800";
      case "warning":
        return "bg-amber-50 text-amber-800 dark:bg-amber-950/40 dark:text-amber-300 border-amber-200 dark:border-amber-800";
      case "info":
        return "bg-blue-50 text-blue-800 dark:bg-blue-950/40 dark:text-blue-300 border-blue-200 dark:border-blue-800";
      default:
        return "bg-[#EAE1D9]/60 text-[#332C2A] dark:bg-[#302a26] dark:text-[#F8F3EE] border-[#D8C9BE] dark:border-[#423a35]";
    }
  };

  return (
    <section aria-label="Deep-Dive Workspaces and Drill-Downs" className="space-y-3">
      <div className="flex items-center justify-between px-1">
        <h2 className="text-base font-bold text-[#332C2A] dark:text-[#F8F3EE]">
          Connected Governance &amp; Deep-Dive Workspaces
        </h2>
        <span className="text-[11px] font-semibold text-[#665851] dark:text-[#C4B5AA]">
          Direct operational modules
        </span>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3.5">
        {items.map((item) => {
          const Icon = item.icon;
          return (
            <Link
              key={item.id}
              href={item.href}
              className="group rounded-2xl border border-[#D8C9BE] bg-white p-4 shadow-2xs hover:border-[#C77D57] hover:shadow-sm dark:border-[#423a35] dark:bg-[#1c1816] transition flex flex-col justify-between"
            >
              <div>
                <div className="flex items-center justify-between gap-2 mb-2">
                  <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-[#E6BE8A]/30 text-[#C77D57] group-hover:bg-[#E6BE8A] group-hover:text-[#302925] transition dark:bg-[#E6BE8A]/20 dark:text-[#E6BE8A]">
                    <Icon className="h-4 w-4" />
                  </div>

                  {item.badge && (
                    <span
                      className={`text-[10px] font-bold px-2 py-0.5 rounded-md border ${getBadgeStyle(
                        item.badgeVariant
                      )}`}
                    >
                      {item.badge}
                    </span>
                  )}
                </div>

                <h3 className="text-xs sm:text-sm font-bold text-[#332C2A] dark:text-[#F8F3EE] group-hover:text-[#C77D57] transition">
                  {item.title}
                </h3>
                <p className="text-[11px] text-[#665851] dark:text-[#C4B5AA] mt-1 line-clamp-2 leading-relaxed">
                  {item.description}
                </p>
              </div>

              <div className="mt-4 pt-2.5 border-t border-[#D8C9BE]/50 dark:border-[#423a35]/50 flex items-center justify-between">
                <div>
                  <span className="font-mono text-xs font-bold text-[#332C2A] dark:text-[#F8F3EE]">
                    {item.statValue}
                  </span>
                  <span className="text-[10px] text-[#665851] dark:text-[#C4B5AA] ml-1">
                    {item.statLabel}
                  </span>
                </div>
                <div className="h-6 w-6 rounded-lg bg-[#F8F3EE] flex items-center justify-center text-[#C77D57] group-hover:bg-[#E6BE8A] group-hover:text-[#302925] transition dark:bg-[#26211e]">
                  <ArrowRight className="h-3 w-3" />
                </div>
              </div>
            </Link>
          );
        })}
      </div>
    </section>
  );
}
