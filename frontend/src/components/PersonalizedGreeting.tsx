"use client";

import { useEffect, useState, useMemo } from "react";
import {
  Clock,
  Sparkles,
  Building,
  GraduationCap,
  UserCheck,
  Sunrise,
  Sun,
  Moon,
  AlertCircle,
} from "lucide-react";
import type { UserOut } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import {
  PERSONA_GREETING_MAP,
  getTimeOfDayGreeting,
  formatUserDisplayName,
  resolvePersonaFromRole,
  type PersonaKey,
} from "@/lib/greeting-helper";

export interface PersonalizedGreetingProps {
  user?: UserOut | null;
  activePersona?: PersonaKey;
  isFresherJourney?: boolean;
  onToggleFresherJourney?: (enabled: boolean) => void;
  showJourneyToggle?: boolean;
  showTimeBadge?: boolean;
  className?: string;
  mockDate?: Date;
}

export function PersonalizedGreeting({
  user: propUser,
  activePersona: propActivePersona,
  isFresherJourney = false,
  onToggleFresherJourney,
  showJourneyToggle = true,
  showTimeBadge = true,
  className = "",
  mockDate,
}: PersonalizedGreetingProps) {
  const auth = useAuth();
  const user = propUser !== undefined ? propUser : auth.user;
  const isLoading = propUser === undefined && auth.isLoading;

  const [mounted, setMounted] = useState(false);
  const [currentTime, setCurrentTime] = useState<Date>(mockDate || new Date());

  // Determine active persona
  const activePersona: PersonaKey = useMemo(() => {
    if (propActivePersona) return propActivePersona;
    return resolvePersonaFromRole(user?.role, isFresherJourney, user);
  }, [propActivePersona, user?.role, isFresherJourney, user]);

  const greetingInfo = PERSONA_GREETING_MAP[activePersona] || PERSONA_GREETING_MAP.employee;

  // Real-time local clock and greeting refresh
  useEffect(() => {
    setMounted(true);
    if (mockDate) {
      setCurrentTime(mockDate);
      return;
    }

    const timer = setInterval(() => {
      setCurrentTime(new Date());
    }, 15_000);

    return () => clearInterval(timer);
  }, [mockDate]);

  // Derived greeting and icon
  const { greeting, iconType } = useMemo(() => {
    return getTimeOfDayGreeting(mockDate || (mounted ? currentTime : new Date()));
  }, [currentTime, mockDate, mounted]);

  // Derived display name
  const displayName = useMemo(() => {
    return formatUserDisplayName(user?.full_name, user?.email);
  }, [user?.full_name, user?.email]);

  // Derived formatted local time
  const { formattedTime, timeZoneName } = useMemo(() => {
    if (!mounted && !mockDate) {
      return { formattedTime: "", timeZoneName: "" };
    }
    const d = mockDate || currentTime;
    const timeStr = d.toLocaleTimeString([], {
      hour: "2-digit",
      minute: "2-digit",
    });
    const dateStr = d.toLocaleDateString([], {
      weekday: "short",
      month: "short",
      day: "numeric",
    });

    let tz = "Local Time";
    try {
      const resolvedTz = Intl.DateTimeFormat().resolvedOptions().timeZone;
      if (resolvedTz) tz = resolvedTz.replace(/_/g, " ");
    } catch {
      // keep fallback
    }

    return {
      formattedTime: `${dateStr} · ${timeStr}`,
      timeZoneName: tz,
    };
  }, [currentTime, mockDate, mounted]);

  const GreetingIcon = useMemo(() => {
    switch (iconType) {
      case "sunrise":
        return Sunrise;
      case "sun":
        return Sun;
      case "moon":
      default:
        return Moon;
    }
  }, [iconType]);

  // Loading state
  if (isLoading) {
    return (
      <div
        data-testid="personalized-greeting-loading"
        className={`relative overflow-hidden rounded-2xl border border-[#D8C9BE] bg-[#F8F3EE] p-5 sm:p-7 shadow-xs dark:border-[#423a35] dark:bg-[#26211e] animate-pulse ${className}`}
      >
        <div className="flex flex-wrap gap-2 mb-3">
          <div className="h-5 w-28 rounded-full bg-[#EAE1D9] dark:bg-[#302a26]" />
          <div className="h-5 w-36 rounded-full bg-[#EAE1D9] dark:bg-[#302a26]" />
        </div>
        <div className="h-8 w-64 rounded-lg bg-[#EAE1D9] dark:bg-[#302a26] mb-2" />
        <div className="h-4 w-96 max-w-full rounded bg-[#EAE1D9] dark:bg-[#302a26]" />
      </div>
    );
  }

  // Graceful unauthenticated or missing profile state
  if (!user) {
    return (
      <div
        data-testid="personalized-greeting-guest"
        className={`relative overflow-hidden rounded-2xl border border-[#D8C9BE] bg-[#F8F3EE] p-5 sm:p-7 shadow-xs dark:border-[#423a35] dark:bg-[#26211e] ${className}`}
      >
        <div className="flex items-center gap-2 mb-2">
          <span className="inline-flex items-center gap-1.5 rounded-full bg-[#E6BE8A]/25 border border-[#D4A76C] px-3 py-0.5 text-xs font-bold text-[#302925] dark:text-[#E6BE8A]">
            <Sparkles className="h-3 w-3 text-[#C77D57]" />
            Guest Session
          </span>
        </div>
        <h1
          data-testid="greeting-heading"
          className="text-2xl sm:text-3xl font-black tracking-tight text-[#332C2A] dark:text-[#F8F3EE] flex items-center gap-2"
        >
          <GreetingIcon className="h-7 w-7 text-[#C77D57] dark:text-[#E6BE8A] inline-block shrink-0" />
          <span>{greeting}, <span className="text-[#C77D57] dark:text-[#E6BE8A]">Colleague</span>.</span>
        </h1>
        <p
          data-testid="greeting-subtitle"
          className="mt-1 text-sm text-[#665851] dark:text-[#C4B5AA] max-w-2xl leading-relaxed"
        >
          Sign in to access your role-specific dashboard, live metrics, and verified skill frameworks.
        </p>
      </div>
    );
  }

  // Organization employees must NEVER have fresher toggle enabled
  const isOrgEmployee = Boolean(user?.company_id || user?.employee_id || user?.role === "employee");

  const isEmployeeBaseRole =
    !isOrgEmployee && (user.role === "employee" || activePersona === "employee" || activePersona === "fresher");

  const companyDisplayName =
    user.company_id === "C001"
      ? "FinEdge Enterprise"
      : user.company_id === "C002"
      ? "MediCore Health"
      : user.company_id === "C003"
      ? "CloudNova Labs"
      : user.company_id
      ? `Organisation (${user.company_id})`
      : null;

  return (
    <div
      data-testid="personalized-greeting-container"
      className={`relative overflow-hidden rounded-2xl border border-[#D8C9BE] bg-[#F8F3EE] p-5 sm:p-7 shadow-xs dark:border-[#423a35] dark:bg-[#26211e] transition-all ${className}`}
    >
      {/* Decorative gradient blur background */}
      <div className="pointer-events-none absolute -right-16 -top-16 h-56 w-56 rounded-full bg-gradient-to-br from-[#E6BE8A]/25 via-[#C77D57]/10 to-transparent blur-2xl" />

      <div className="relative z-10 flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
        <div>
          {/* Top Metadata Badges */}
          <div className="flex flex-wrap items-center gap-2 mb-2.5">
            <span
              data-testid="greeting-role-badge"
              className="inline-flex items-center gap-1.5 rounded-full bg-[#E6BE8A]/25 border border-[#D4A76C] px-3 py-0.5 text-xs font-bold text-[#302925] dark:text-[#E6BE8A] shadow-2xs"
            >
              <Sparkles className="h-3 w-3 text-[#C77D57]" />
              {greetingInfo.badge}
            </span>

            {companyDisplayName && (
              <span
                data-testid="greeting-company-badge"
                className="inline-flex items-center gap-1.5 rounded-full bg-white/80 border border-[#D8C9BE] px-2.5 py-0.5 text-xs font-medium text-[#665851] dark:bg-[#1c1816]/70 dark:border-[#423a35] dark:text-[#C4B5AA]"
              >
                <Building className="h-3 w-3 text-[#C77D57]" />
                {companyDisplayName}
              </span>
            )}

            {showTimeBadge && formattedTime && (
              <span
                data-testid="greeting-time-badge"
                suppressHydrationWarning
                className="inline-flex items-center gap-1.5 rounded-full bg-white/70 border border-[#D8C9BE] px-2.5 py-0.5 text-[11px] font-medium text-[#665851] dark:bg-[#1c1816]/60 dark:border-[#423a35] dark:text-[#C4B5AA]"
              >
                <Clock className="h-3 w-3 text-[#E6BE8A]" />
                <span suppressHydrationWarning>{formattedTime}</span>
                {timeZoneName && <span className="opacity-70">({timeZoneName})</span>}
              </span>
            )}
          </div>

          {/* Role-Specific Dashboard Heading */}
          <div className="flex items-center gap-2 mb-1">
            <span
              data-testid="greeting-dashboard-title"
              className="text-xs font-bold uppercase tracking-wider text-[#C77D57] dark:text-[#E6BE8A]"
            >
              {greetingInfo.title}
            </span>
          </div>

          {/* Heading with time-aware greeting, greeting icon, and user's actual display name */}
          <h1
            data-testid="greeting-heading"
            suppressHydrationWarning
            className="text-2xl sm:text-3xl font-black tracking-tight text-[#332C2A] dark:text-[#F8F3EE] flex items-center gap-2"
          >
            <GreetingIcon
              data-testid="greeting-icon"
              className="h-7 w-7 text-[#C77D57] dark:text-[#E6BE8A] inline-block shrink-0"
            />
            <span suppressHydrationWarning>
              {greeting},{" "}
              <span data-testid="greeting-user-name" className="text-[#C77D57] dark:text-[#E6BE8A]">
                {displayName}
              </span>
              .
            </span>
          </h1>

          {/* Persona-specific subtitle */}
          <p
            data-testid="greeting-subtitle"
            className="mt-1 text-sm text-[#665851] dark:text-[#C4B5AA] max-w-2xl leading-relaxed"
          >
            {greetingInfo.subtitle}
          </p>
        </div>

        {/* Right side: Optional Employee vs Fresher Journey Switcher */}
        {showJourneyToggle && isEmployeeBaseRole && onToggleFresherJourney && (
          <div className="flex flex-col sm:flex-row items-start sm:items-center gap-2 pt-2 lg:pt-0">
            <div className="flex items-center rounded-xl bg-white/90 p-1 border border-[#D8C9BE] shadow-2xs dark:bg-[#1c1816] dark:border-[#423a35]">
              <button
                type="button"
                data-testid="toggle-professional-journey"
                onClick={() => onToggleFresherJourney(false)}
                className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-bold transition-all cursor-pointer ${
                  !isFresherJourney
                    ? "bg-[#332C2A] text-[#F8F3EE] shadow-sm dark:bg-[#E6BE8A] dark:text-[#302925]"
                    : "text-[#665851] hover:text-[#332C2A] dark:text-[#C4B5AA] dark:hover:text-[#F8F3EE]"
                }`}
              >
                <UserCheck className="h-3.5 w-3.5" />
                <span>Professional</span>
              </button>

              <button
                type="button"
                data-testid="toggle-fresher-journey"
                onClick={() => onToggleFresherJourney(true)}
                className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-bold transition-all cursor-pointer ${
                  isFresherJourney
                    ? "bg-[#C77D57] text-white shadow-sm dark:bg-[#C77D57] dark:text-white"
                    : "text-[#665851] hover:text-[#332C2A] dark:text-[#C4B5AA] dark:hover:text-[#F8F3EE]"
                }`}
              >
                <GraduationCap className="h-3.5 w-3.5" />
                <span>Fresher Journey</span>
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
export default PersonalizedGreeting;
