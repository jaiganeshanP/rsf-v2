"use client";

import Link from "next/link";
import { ArrowRight, Sparkles } from "lucide-react";
import type { PersonaQuickAction } from "./types";

interface PersonaQuickActionsProps {
  actions: PersonaQuickAction[];
}

export function PersonaQuickActions({ actions }: PersonaQuickActionsProps) {
  if (!actions || actions.length === 0) return null;

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-base font-bold text-[#332C2A] dark:text-[#F8F3EE]">
            Operational Workspaces &amp; Quick Actions
          </h2>
          <p className="text-xs text-[#665851] dark:text-[#C4B5AA]">
            Direct role-specific pathways calibrated to your active permissions.
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {actions.map((act) => {
          const Icon = act.icon;
          const isPrimary = Boolean(act.primary);

          return (
            <Link
              key={act.id}
              href={act.href}
              className={`group relative flex flex-col justify-between rounded-2xl p-5 transition-all duration-200 hover:-translate-y-1 focus:outline-none focus-visible:ring-2 focus-visible:ring-[#E6BE8A] cursor-pointer ${
                isPrimary
                  ? "border-2 border-[#D4A76C] bg-gradient-to-br from-[#F8F3EE] via-white to-[#EAE1D9]/50 shadow-md shadow-[#E6BE8A]/15 dark:border-[#E6BE8A] dark:from-[#26211e] dark:via-[#1c1816] dark:to-[#26211e]"
                  : "border border-[#D8C9BE] bg-[#F8F3EE] shadow-2xs hover:border-[#D4A76C] hover:bg-white dark:border-[#423a35] dark:bg-[#26211e] dark:hover:border-[#E6BE8A] dark:hover:bg-[#1c1816]"
              }`}
            >
              <div>
                {/* Header Icon + Badge */}
                <div className="flex items-center justify-between mb-3">
                  <div
                    className={`flex h-10 w-10 items-center justify-center rounded-xl transition-colors ${
                      isPrimary
                        ? "bg-[#E6BE8A] text-[#302925] shadow-xs shadow-[#E6BE8A]/30"
                        : "bg-[#EAE1D9] text-[#332C2A] group-hover:bg-[#E6BE8A] group-hover:text-[#302925] dark:bg-[#1c1816] dark:text-[#E6BE8A]"
                    }`}
                  >
                    <Icon className="h-5 w-5" />
                  </div>

                  {act.badge && (
                    <span className="inline-flex items-center rounded-full bg-[#C77D57] px-2 py-0.5 text-[10px] font-bold text-white shadow-2xs">
                      {act.badge}
                    </span>
                  )}

                  {isPrimary && !act.badge && (
                    <span className="inline-flex items-center gap-1 rounded-full bg-[#E6BE8A]/30 border border-[#D4A76C] px-2 py-0.5 text-[10px] font-bold text-[#302925] dark:text-[#E6BE8A]">
                      <Sparkles className="h-2.5 w-2.5 text-[#C77D57]" />
                      Primary
                    </span>
                  )}
                </div>

                {/* Title & Description */}
                <h3 className="text-sm font-bold text-[#332C2A] dark:text-[#F8F3EE] group-hover:text-[#C77D57] dark:group-hover:text-[#E6BE8A] transition-colors">
                  {act.title}
                </h3>
                <p className="mt-1.5 text-xs text-[#665851] dark:text-[#C4B5AA] leading-relaxed line-clamp-3">
                  {act.description}
                </p>
              </div>

              {/* Action Button Link */}
              <div className="mt-4 pt-3 border-t border-[#D8C9BE]/60 dark:border-[#423a35]/60 flex items-center justify-between text-xs font-bold">
                <span
                  className={
                    isPrimary
                      ? "text-[#C77D57] dark:text-[#E6BE8A]"
                      : "text-[#332C2A] dark:text-[#EAE1D9] group-hover:text-[#C77D57] dark:group-hover:text-[#E6BE8A]"
                  }
                >
                  {act.ctaText || "Launch Workspace"}
                </span>
                <ArrowRight className="h-4 w-4 text-[#A89A91] group-hover:translate-x-1 group-hover:text-[#C77D57] transition-all" />
              </div>
            </Link>
          );
        })}
      </div>
    </div>
  );
}
