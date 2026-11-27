"use client";

import Link from "next/link";
import { ArrowRight, Award, Compass, ClipboardCheck, Settings2, Users } from "lucide-react";
import { cn } from "@/components/lib/utils";

interface NextActionItem {
  id: string;
  title: string;
  description: string;
  href: string;
  badge: string;
  icon: typeof Award;
}

interface NextActionRecommendationsProps {
  role?: string;
  className?: string;
}

export function NextActionRecommendations({ role = "employee", className }: NextActionRecommendationsProps) {
  let actions: NextActionItem[] = [];

  if (role === "employee") {
    actions = [
      {
        id: "assess-skill",
        title: "Complete Unassessed Skill Benchmark",
        description: "Validate your primary stack proficiency with a standardized 15-question calibrated MCQ assessment.",
        href: "/assessments",
        badge: "High Impact",
        icon: ClipboardCheck,
      },
      {
        id: "explore-moves",
        title: "Explore Target Role Gap Analysis",
        description: "Compare your current skills with Senior Architect benchmarks and generate a tailored roadmap.",
        href: "/mobility",
        badge: "Career Growth",
        icon: Compass,
      },
      {
        id: "update-tasks",
        title: "Log Learning Velocity Milestones",
        description: "Check off completed daily tasks to maintain your weekly 5-day active development streak.",
        href: "/learning/tasks",
        badge: "Daily Task",
        icon: Award,
      },
    ];
  } else if (role === "manager" || role === "dept_head") {
    actions = [
      {
        id: "endorse-claims",
        title: "Review Team Skill Endorsements",
        description: "Direct reports have submitted validated skill level claims requiring manager sign-off.",
        href: "/manager",
        badge: "Action Required",
        icon: Users,
      },
      {
        id: "plan-skills",
        title: "Examine Team Competency Heatmap",
        description: "Analyze departmental skill coverage gaps and align hiring with quarterly project roadmaps.",
        href: "/org",
        badge: "Workforce",
        icon: Compass,
      },
    ];
  } else {
    actions = [
      {
        id: "maker-checker",
        title: "Maker-Checker Governance Queue",
        description: "Review pending role architecture changes and framework versioning proposals.",
        href: "/org/manage",
        badge: "Governance",
        icon: Settings2,
      },
      {
        id: "intelligence",
        title: "Workforce Capability Diagnostics",
        description: "Inspect enterprise skill distribution benchmarks across active business units.",
        href: "/intelligence",
        badge: "Analytics",
        icon: Compass,
      },
    ];
  }

  return (
    <div className={cn("space-y-3", className)}>
      <div className="flex items-center justify-between">
        <h4 className="text-xs font-bold uppercase tracking-wider text-[var(--rsf-text-secondary)]">
          Recommended Next Actions
        </h4>
        <span className="text-[11px] font-medium text-[var(--rsf-accent-text)]">
          Tailored to your workspace
        </span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
        {actions.map((act) => {
          const Icon = act.icon;
          return (
            <Link
              key={act.id}
              href={act.href}
              className="group flex flex-col justify-between rounded-xl border border-[var(--rsf-border)] bg-[var(--rsf-card)] p-4 transition-all duration-200 hover:-translate-y-0.5 hover:border-[var(--rsf-accent-border)] hover:shadow-sm"
            >
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <span className="inline-flex items-center gap-1 rounded-full bg-[var(--rsf-accent-soft)] px-2 py-0.5 text-[10px] font-bold text-[var(--rsf-accent-text)]">
                    {act.badge}
                  </span>
                  <div className="flex h-7 w-7 items-center justify-center rounded-lg bg-[var(--rsf-muted)] text-[var(--rsf-text-secondary)] transition-colors group-hover:bg-[var(--rsf-accent)] group-hover:text-[#302925]">
                    <Icon className="h-4 w-4" />
                  </div>
                </div>
                <h5 className="text-xs font-bold text-[var(--rsf-text-primary)] group-hover:text-[var(--rsf-accent-text)] transition-colors">
                  {act.title}
                </h5>
                <p className="text-[11px] leading-relaxed text-[var(--rsf-text-secondary)]">
                  {act.description}
                </p>
              </div>

              <div className="mt-3 flex items-center gap-1 text-[11px] font-semibold text-[var(--rsf-accent-text)] pt-2 border-t border-[var(--rsf-border)]/50">
                <span>Proceed</span>
                <ArrowRight className="h-3 w-3 transition-transform group-hover:translate-x-1" />
              </div>
            </Link>
          );
        })}
      </div>
    </div>
  );
}
