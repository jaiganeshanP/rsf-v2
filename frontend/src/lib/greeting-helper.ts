import type { LucideIcon } from "lucide-react";
import { Sunrise, Sun, Moon } from "lucide-react";

export type PersonaKey =
  | "super_admin"
  | "org_admin"
  | "hr_admin"
  | "dept_head"
  | "manager"
  | "employee"
  | "fresher"
  | "expert"
  | "executive";

export interface PersonaGreetingConfig {
  key: PersonaKey;
  title: string;
  subtitle: string;
  badge: string;
}

export const PERSONA_GREETING_MAP: Record<PersonaKey, PersonaGreetingConfig> = {
  super_admin: {
    key: "super_admin",
    title: "Super Admin Command Center",
    subtitle: "Welcome back! Here's your platform intelligence overview.",
    badge: "Platform Super Admin",
  },
  org_admin: {
    key: "org_admin",
    title: "Organisation Administration",
    subtitle: "Here's what's happening across your organization.",
    badge: "Organisation Admin",
  },
  hr_admin: {
    key: "hr_admin",
    title: "People & Talent Operations",
    subtitle: "Your workforce intelligence and development priorities are ready.",
    badge: "HR Administrator",
  },
  dept_head: {
    key: "dept_head",
    title: "Department Leadership Cockpit",
    subtitle: "Explore your department's capabilities and priorities.",
    badge: "Department Head",
  },
  manager: {
    key: "manager",
    title: "Team Performance & Coaching Hub",
    subtitle: "Here's your team's progress and what needs attention.",
    badge: "Team Manager",
  },
  employee: {
    key: "employee",
    title: "Personal Growth & Skills Cockpit",
    subtitle: "Discover your progress and your next career milestone.",
    badge: "Professional Track",
  },
  fresher: {
    key: "fresher",
    title: "Fresher Launchpad & Onboarding",
    subtitle: "Your career journey starts with your next skill.",
    badge: "New Hire Journey",
  },
  expert: {
    key: "expert",
    title: "Technical Review & Validation Queue",
    subtitle: "Your validation queue and review priorities are ready.",
    badge: "Expert Reviewer",
  },
  executive: {
    key: "executive",
    title: "Executive Workforce Intelligence",
    subtitle: "Your strategic workforce intelligence overview is ready.",
    badge: "Executive Leadership",
  },
};

/**
 * Determine time-of-day greeting based on local time.
 * - Morning: 05:00–11:59 ("Good morning")
 * - Afternoon: 12:00–16:59 ("Good afternoon")
 * - Evening: 17:00–04:59 ("Good evening")
 */
export function getTimeOfDayGreeting(date: Date = new Date()): {
  period: "morning" | "afternoon" | "evening";
  greeting: string;
  iconType: "sunrise" | "sun" | "moon";
} {
  const hours = date.getHours();

  if (hours >= 5 && hours < 12) {
    return {
      period: "morning",
      greeting: "Good morning",
      iconType: "sunrise",
    };
  }

  if (hours >= 12 && hours < 17) {
    return {
      period: "afternoon",
      greeting: "Good afternoon",
      iconType: "sun",
    };
  }

  return {
    period: "evening",
    greeting: "Good evening",
    iconType: "moon",
  };
}

/**
 * Clean and format the authenticated user's display name.
 * Handles parenthetical suffixes (e.g. "(Demo)", "(Fresher Demo)"),
 * falls back to clean email local-part or "Colleague".
 */
const KNOWN_PERSONA_NAMES: Record<string, string> = {
  "superadmin@platform.demo": "Platform Super Admin",
  "orgadmin@finedge.demo": "FinEdge Org Admin",
  "hr@finedge.demo": "FinEdge HR Admin",
  "head.dataanalytics@finedge.demo": "FinEdge Dept Head",
  "manager.dataanalytics@finedge.demo": "FinEdge Manager",
  "employee@finedge.demo": "FinEdge Employee",
  "fresher@finedge.demo": "Aarav Mehta",
  "expert@finedge.demo": "FinEdge Expert",
  "executive@finedge.demo": "FinEdge Executive",
};

export function formatUserDisplayName(fullName?: string | null, email?: string | null): string {
  if (email && KNOWN_PERSONA_NAMES[email.toLowerCase()]) {
    return KNOWN_PERSONA_NAMES[email.toLowerCase()];
  }
  if (fullName && fullName.trim()) {
    const clean = fullName.replace(/\s*\([^)]*\)/g, "").trim();
    if (clean) return clean;
  }
  if (email && email.trim()) {
    const localPart = email.split("@")[0].trim();
    return localPart
      .split(/[._-]/)
      .filter(Boolean)
      .map((p) => p.charAt(0).toUpperCase() + p.slice(1))
      .join(" ");
  }
  return "Colleague";
}

/**
 * Resolve persona key from role and fresher journey toggle state or user indicators.
 */
export function resolvePersonaFromRole(
  role?: string | null,
  isFresher = false,
  user?: { email?: string | null; full_name?: string | null; company_id?: string | null; employee_id?: string | null } | null
): PersonaKey {
  // CRITICAL REQUIREMENT: An organization-created employee (with company_id or employee_id)
  // must NEVER enter the fresher journey under any circumstances.
  const isSeededNewHire = Boolean(user?.email?.toLowerCase().includes("fresher"));
  const isOrgEmployee = Boolean(user && (user.company_id || user.employee_id)) && !isSeededNewHire;

  // If user is explicitly in an organization, fresher is forbidden
  if (isOrgEmployee) {
    switch (role) {
      case "super_admin":
      case "platform_admin":
      case "admin":
        return "super_admin";
      case "org_admin":
        return "org_admin";
      case "hr_admin":
        return "hr_admin";
      case "dept_head":
        return "dept_head";
      case "manager":
        return "manager";
      case "expert":
        return "expert";
      case "executive":
      case "analyst":
        return "executive";
      case "employee":
      default:
        return "employee";
    }
  }

  // For non-org users or standalone unattached users, allow fresher detection or toggle
  const isFresherDetected =
    isFresher ||
    Boolean(
      user?.email?.toLowerCase().includes("fresher") ||
      user?.full_name?.toLowerCase().includes("fresher") ||
      (typeof window !== "undefined" && localStorage.getItem("rsf_fresher_journey") === "true" && role === "employee")
    );

  if (isFresherDetected && (role === "employee" || !role)) {
    return "fresher";
  }

  switch (role) {
    case "super_admin":
    case "platform_admin":
    case "admin":
      return "super_admin";
    case "org_admin":
      return "org_admin";
    case "hr_admin":
      return "hr_admin";
    case "dept_head":
      return "dept_head";
    case "manager":
      return "manager";
    case "expert":
      return "expert";
    case "executive":
    case "analyst":
      return "executive";
    case "employee":
    default:
      return "employee";
  }
}
