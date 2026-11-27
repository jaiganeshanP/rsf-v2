"use client";

import {
  ShieldCheck,
  Building2,
  Users,
  Briefcase,
  UserCheck,
  GraduationCap,
  FileCheck2,
  LineChart,
  Eye,
} from "lucide-react";
import type { PersonaKey } from "./types";

interface PersonaRoleSelectorProps {
  currentRole: string;
  activePersona: PersonaKey;
  onSelectPersona: (persona: PersonaKey) => void;
}

const PERSONA_OPTIONS: Array<{
  key: PersonaKey;
  label: string;
  icon: typeof ShieldCheck;
}> = [
  { key: "super_admin", label: "Super Admin", icon: ShieldCheck },
  { key: "org_admin", label: "Org Admin", icon: Building2 },
  { key: "hr_admin", label: "HR Admin", icon: Users },
  { key: "dept_head", label: "Dept Head", icon: Briefcase },
  { key: "manager", label: "Manager", icon: Users },
  { key: "employee", label: "Employee", icon: UserCheck },
  { key: "fresher", label: "Fresher", icon: GraduationCap },
  { key: "expert", label: "Expert Reviewer", icon: FileCheck2 },
  { key: "executive", label: "Executive / Analyst", icon: LineChart },
];

export function PersonaRoleSelector({
  currentRole,
  activePersona,
  onSelectPersona,
}: PersonaRoleSelectorProps) {
  return (
    <div className="rounded-2xl border border-[#D8C9BE] bg-[#F8F3EE]/80 p-3 shadow-2xs backdrop-blur-xs dark:border-[#423a35] dark:bg-[#26211e]/90">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 px-1 mb-2">
        <div className="flex items-center gap-2">
          <Eye className="h-3.5 w-3.5 text-[#C77D57]" />
          <span className="text-xs font-bold text-[#332C2A] dark:text-[#F8F3EE]">
            Persona Dashboard Views
          </span>
          <span className="text-[10px] text-[#665851] dark:text-[#A89A91]">
            (Logged in as: <strong className="text-[#332C2A] dark:text-[#E6BE8A]">{currentRole}</strong>)
          </span>
        </div>
        <span className="text-[10px] text-[#A89A91] hidden md:inline">
          Click any persona to inspect role-specific metrics &amp; operational actions
        </span>
      </div>

      <div className="flex items-center gap-1.5 overflow-x-auto pb-1 scrollbar-none text-xs">
        {PERSONA_OPTIONS.map((item) => {
          const Icon = item.icon;
          const isSelected = activePersona === item.key;

          return (
            <button
              key={item.key}
              type="button"
              onClick={() => onSelectPersona(item.key)}
              className={`inline-flex shrink-0 items-center gap-1.5 rounded-xl px-3 py-1.5 font-bold transition-all cursor-pointer ${
                isSelected
                  ? "bg-[#332C2A] text-[#F8F3EE] shadow-sm shadow-[#332C2A]/20 dark:bg-[#E6BE8A] dark:text-[#302925]"
                  : "bg-white/80 text-[#665851] hover:bg-[#E6BE8A]/20 hover:text-[#332C2A] border border-[#D8C9BE]/70 dark:bg-[#1c1816]/70 dark:border-[#423a35] dark:text-[#C4B5AA] dark:hover:text-[#F8F3EE]"
              }`}
            >
              <Icon className={`h-3.5 w-3.5 ${isSelected ? "text-[#E6BE8A] dark:text-[#302925]" : "text-[#C77D57]"}`} />
              <span>{item.label}</span>
            </button>
          );
        })}
      </div>
    </div>
  );
}
