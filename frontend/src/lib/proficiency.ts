export interface ProficiencyDetail {
  level: number;
  name: string;
  tagline: string;
  autonomy: string;
  description: string;
  pillClasses: string;
  activeRing: string;
  accentBg: string;
  accentText: string;
}

export const PROFICIENCY_LEVELS_MAP: Record<number, ProficiencyDetail> = {
  1: {
    level: 1,
    name: "Awareness",
    tagline: "Basic Conceptual Knowledge",
    autonomy: "Guided / Supervised",
    description:
      "Knows definitions, fundamental syntax, and purpose. Works under direct supervision following step-by-step guidance.",
    pillClasses:
      "border-slate-300 bg-slate-100 text-slate-800 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200",
    activeRing: "ring-2 ring-slate-500",
    accentBg: "bg-slate-600",
    accentText: "text-slate-700 dark:text-slate-300",
  },
  2: {
    level: 2,
    name: "Foundational",
    tagline: "Working Operational Knowledge",
    autonomy: "Guided Routine Tasks",
    description:
      "Performs simple tasks and standard procedures with guidance; recognises when assistance is required.",
    pillClasses:
      "border-blue-300 bg-blue-100 text-blue-900 dark:border-blue-800 dark:bg-blue-950/80 dark:text-blue-300",
    activeRing: "ring-2 ring-blue-500",
    accentBg: "bg-blue-600",
    accentText: "text-blue-700 dark:text-blue-300",
  },
  3: {
    level: 3,
    name: "Competent",
    tagline: "Full Applied Mastery (Core Standard)",
    autonomy: "Fully Autonomous",
    description:
      "Thorough end-to-end task execution. Adapts methods to non-standard scenarios, conducts root cause diagnostics autonomously.",
    pillClasses:
      "border-emerald-300 bg-emerald-100 text-emerald-900 dark:border-emerald-800 dark:bg-emerald-950/80 dark:text-emerald-300",
    activeRing: "ring-2 ring-emerald-500",
    accentBg: "bg-emerald-600",
    accentText: "text-emerald-700 dark:text-emerald-300",
  },
  4: {
    level: 4,
    name: "Advanced",
    tagline: "Deep Technical & Design Mastery",
    autonomy: "Technical Lead / Specialist",
    description:
      "Handles multi-system complexity, designs architectures, mentors junior colleagues, and optimizes workflow pipelines.",
    pillClasses:
      "border-indigo-300 bg-indigo-100 text-indigo-900 dark:border-indigo-800 dark:bg-indigo-950/80 dark:text-indigo-300",
    activeRing: "ring-2 ring-indigo-500",
    accentBg: "bg-indigo-600",
    accentText: "text-indigo-700 dark:text-indigo-300",
  },
  5: {
    level: 5,
    name: "Expert",
    tagline: "Authoritative Industry Expert",
    autonomy: "Strategic Authority",
    description:
      "Sets organizational standards, guides enterprise technology decisions, and drives industry-level innovation.",
    pillClasses:
      "border-purple-300 bg-purple-100 text-purple-900 dark:border-purple-800 dark:bg-purple-950/80 dark:text-purple-300",
    activeRing: "ring-2 ring-purple-500",
    accentBg: "bg-purple-600",
    accentText: "text-purple-700 dark:text-purple-300",
  },
};

export const STANDARD_PROFICIENCY_LEVELS = [
  "Awareness",
  "Foundational",
  "Competent",
  "Advanced",
  "Expert",
];

export function parseProficiencyLevel(val: number | string | null | undefined): number {
  if (typeof val === "number" && !isNaN(val)) {
    return Math.max(1, Math.min(5, Math.round(val)));
  }
  if (!val) return 1;
  const raw = String(val).trim().toLowerCase();
  if (
    raw === "foundation" ||
    raw === "awareness" ||
    raw === "basic" ||
    raw === "1" ||
    raw === "l1"
  ) {
    return 1;
  }
  if (
    raw === "foundational" ||
    raw === "proficiency" ||
    raw === "proficient" ||
    raw === "working" ||
    raw === "operational" ||
    raw === "2" ||
    raw === "l2"
  ) {
    return 2;
  }
  if (
    raw === "competent" ||
    raw === "competence" ||
    raw === "intermediate" ||
    raw === "3" ||
    raw === "l3"
  ) {
    return 3;
  }
  if (
    raw === "advance" ||
    raw === "advanced" ||
    raw === "specialist" ||
    raw === "4" ||
    raw === "l4"
  ) {
    return 4;
  }
  if (
    raw === "expert" ||
    raw === "mastery" ||
    raw === "authority" ||
    raw === "5" ||
    raw === "l5"
  ) {
    return 5;
  }
  const match = raw.match(/\b([1-5])\b/);
  if (match) return parseInt(match[1], 10);
  return 1;
}

