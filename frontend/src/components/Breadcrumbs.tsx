"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Fragment } from "react";
import { ChevronRight, Home } from "lucide-react";

const ROUTE_LABELS: Record<string, string> = {
  admin: "Administration",
  health: "System Health",
  org: "Organization",
  manage: "Setup & Manage",
  manager: "Manager Portal",
  me: "My Profile",
  mobility: "Career Mobility",
  intelligence: "Workforce Intelligence",
  planning: "Workforce Planning",
  skills: "Skill Library",
  frameworks: "Framework Change Management",
  sources: "Evidence Sources",
  evolution: "Framework Evolution",
  learning: "Learning",
  tasks: "Learning Tasks",
  streaks: "Learning Tasks",
  validation: "Validation Requests",
  assessments: "Skill Assessments",
  "data-management": "Data Management",
  "market-data": "Market Intelligence",
  gaps: "Skill Gaps",
  preview: "Profile Preview",
  roles: "Role Specification",
};

export function Breadcrumbs() {
  const pathname = usePathname();

  // Omit on root and standalone auth routes
  if (
    !pathname ||
    pathname === "/" ||
    pathname === "/login" ||
    pathname === "/signup" ||
    pathname === "/forgot-password"
  ) {
    return null;
  }

  const rawSegments = pathname.split("/").filter(Boolean);
  if (rawSegments.length === 0) return null;

  const items = rawSegments.map((segment, index) => {
    const href = "/" + rawSegments.slice(0, index + 1).join("/");
    const isLast = index === rawSegments.length - 1;

    // Friendly label from dictionary or formatted segment
    let label = ROUTE_LABELS[segment.toLowerCase()];
    if (!label) {
      // If segment is an ID (e.g. EMP-101 or UUID), format cleanly
      if (segment.length > 20) {
        label = segment.slice(0, 8) + "…";
      } else {
        label = decodeURIComponent(segment)
          .replace(/[-_]/g, " ")
          .replace(/\b\w/g, (c) => c.toUpperCase());
      }
    }

    return { label, href, isLast };
  });

  return (
    <nav
      aria-label="Breadcrumb"
      className="mb-5 flex flex-wrap items-center gap-1.5 text-xs text-slate-500 dark:text-zinc-400"
    >
      <Link
        href="/"
        className="inline-flex items-center gap-1 rounded-md px-1.5 py-0.5 font-medium transition hover:bg-slate-100 hover:text-slate-900 dark:hover:bg-zinc-800 dark:hover:text-white"
        aria-label="Back to Home"
      >
        <Home className="h-3.5 w-3.5" />
        <span className="hidden sm:inline">Home</span>
      </Link>

      {items.map((item) => (
        <Fragment key={item.href}>
          <ChevronRight className="h-3 w-3 shrink-0 text-slate-400 dark:text-zinc-600" />
          {item.isLast ? (
            <span
              className="max-w-[220px] truncate rounded-md bg-slate-100/80 px-2 py-0.5 font-semibold text-slate-900 dark:bg-zinc-800 dark:text-zinc-100"
              aria-current="page"
              title={item.label}
            >
              {item.label}
            </span>
          ) : (
            <Link
              href={item.href}
              className="max-w-[160px] truncate rounded-md px-1.5 py-0.5 font-medium transition hover:bg-slate-100 hover:text-slate-900 dark:hover:bg-zinc-800 dark:hover:text-white"
              title={item.label}
            >
              {item.label}
            </Link>
          )}
        </Fragment>
      ))}
    </nav>
  );
}
