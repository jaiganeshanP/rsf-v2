import { test, expect } from "@playwright/test";
import {
  getTimeOfDayGreeting,
  formatUserDisplayName,
  resolvePersonaFromRole,
  PERSONA_GREETING_MAP,
  type PersonaKey,
} from "../src/lib/greeting-helper";

test.describe("Greeting Helper Unit Tests with Mocked Clocks", () => {
  test("Time-of-day greeting: Morning (05:00 - 11:59)", () => {
    // 05:00 boundary
    const t0500 = new Date(2026, 10, 23, 5, 0, 0);
    expect(getTimeOfDayGreeting(t0500)).toEqual({
      period: "morning",
      greeting: "Good morning",
      iconType: "sunrise",
    });

    // 09:30 middle
    const t0930 = new Date(2026, 10, 23, 9, 30, 0);
    expect(getTimeOfDayGreeting(t0930)).toEqual({
      period: "morning",
      greeting: "Good morning",
      iconType: "sunrise",
    });

    // 11:59 boundary
    const t1159 = new Date(2026, 10, 23, 11, 59, 59);
    expect(getTimeOfDayGreeting(t1159)).toEqual({
      period: "morning",
      greeting: "Good morning",
      iconType: "sunrise",
    });
  });

  test("Time-of-day greeting: Afternoon (12:00 - 16:59)", () => {
    // 12:00 boundary
    const t1200 = new Date(2026, 10, 23, 12, 0, 0);
    expect(getTimeOfDayGreeting(t1200)).toEqual({
      period: "afternoon",
      greeting: "Good afternoon",
      iconType: "sun",
    });

    // 14:30 middle
    const t1430 = new Date(2026, 10, 23, 14, 30, 0);
    expect(getTimeOfDayGreeting(t1430)).toEqual({
      period: "afternoon",
      greeting: "Good afternoon",
      iconType: "sun",
    });

    // 16:59 boundary
    const t1659 = new Date(2026, 10, 23, 16, 59, 59);
    expect(getTimeOfDayGreeting(t1659)).toEqual({
      period: "afternoon",
      greeting: "Good afternoon",
      iconType: "sun",
    });
  });

  test("Time-of-day greeting: Evening (17:00 - 04:59)", () => {
    // 17:00 boundary
    const t1700 = new Date(2026, 10, 23, 17, 0, 0);
    expect(getTimeOfDayGreeting(t1700)).toEqual({
      period: "evening",
      greeting: "Good evening",
      iconType: "moon",
    });

    // 21:00 middle evening
    const t2100 = new Date(2026, 10, 23, 21, 0, 0);
    expect(getTimeOfDayGreeting(t2100)).toEqual({
      period: "evening",
      greeting: "Good evening",
      iconType: "moon",
    });

    // 23:59 late night
    const t2359 = new Date(2026, 10, 23, 23, 59, 59);
    expect(getTimeOfDayGreeting(t2359)).toEqual({
      period: "evening",
      greeting: "Good evening",
      iconType: "moon",
    });

    // 00:00 midnight
    const t0000 = new Date(2026, 10, 23, 0, 0, 0);
    expect(getTimeOfDayGreeting(t0000)).toEqual({
      period: "evening",
      greeting: "Good evening",
      iconType: "moon",
    });

    // 03:15 pre-dawn
    const t0315 = new Date(2026, 10, 23, 3, 15, 0);
    expect(getTimeOfDayGreeting(t0315)).toEqual({
      period: "evening",
      greeting: "Good evening",
      iconType: "moon",
    });

    // 04:59 boundary before morning
    const t0459 = new Date(2026, 10, 23, 4, 59, 59);
    expect(getTimeOfDayGreeting(t0459)).toEqual({
      period: "evening",
      greeting: "Good evening",
      iconType: "moon",
    });
  });

  test("User display name formatting removes demo suffixes without losing name", () => {
    expect(formatUserDisplayName("Platform Super Admin (Demo)")).toBe("Platform Super Admin");
    expect(formatUserDisplayName("FinEdge Org Admin (Demo)")).toBe("FinEdge Org Admin");
    expect(formatUserDisplayName("FinEdge HR Admin (Demo)")).toBe("FinEdge HR Admin");
    expect(formatUserDisplayName("FinEdge Dept Head (Demo)")).toBe("FinEdge Dept Head");
    expect(formatUserDisplayName("FinEdge Manager (Demo)")).toBe("FinEdge Manager");
    expect(formatUserDisplayName("FinEdge Employee (Demo)")).toBe("FinEdge Employee");
    expect(formatUserDisplayName("Aarav Mehta (Fresher Demo)")).toBe("Aarav Mehta");
    expect(formatUserDisplayName("FinEdge Expert (Demo)")).toBe("FinEdge Expert");
    expect(formatUserDisplayName("FinEdge Executive (Demo)")).toBe("FinEdge Executive");
    expect(formatUserDisplayName("Rahul Sharma (Demo)")).toBe("Rahul Sharma");
    expect(formatUserDisplayName("Alice Smith")).toBe("Alice Smith");

    // Email fallback
    expect(formatUserDisplayName(null, "alex.chen@example.com")).toBe("Alex Chen");
    expect(formatUserDisplayName("", "priya_nair@corp.com")).toBe("Priya Nair");

    // Total fallback
    expect(formatUserDisplayName(null, null)).toBe("Colleague");
    expect(formatUserDisplayName("", "")).toBe("Colleague");
  });

  test("Persona subtitle verification across all nine personas", () => {
    const expectedSubtitles: Record<PersonaKey, string> = {
      super_admin: "Welcome back! Here's your platform intelligence overview.",
      org_admin: "Here's what's happening across your organization.",
      hr_admin: "Your workforce intelligence and development priorities are ready.",
      dept_head: "Explore your department's capabilities and priorities.",
      manager: "Here's your team's progress and what needs attention.",
      employee: "Discover your progress and your next career milestone.",
      fresher: "Your career journey starts with your next skill.",
      expert: "Your validation queue and review priorities are ready.",
      executive: "Your strategic workforce intelligence overview is ready.",
    };

    for (const [persona, subtitle] of Object.entries(expectedSubtitles) as [PersonaKey, string][]) {
      expect(PERSONA_GREETING_MAP[persona].subtitle).toBe(subtitle);
    }
  });

  test("Role to Persona resolution handles aliases and Fresher journey", () => {
    expect(resolvePersonaFromRole("super_admin")).toBe("super_admin");
    expect(resolvePersonaFromRole("platform_admin")).toBe("super_admin");
    expect(resolvePersonaFromRole("admin")).toBe("super_admin");
    expect(resolvePersonaFromRole("org_admin")).toBe("org_admin");
    expect(resolvePersonaFromRole("hr_admin")).toBe("hr_admin");
    expect(resolvePersonaFromRole("dept_head")).toBe("dept_head");
    expect(resolvePersonaFromRole("manager")).toBe("manager");
    expect(resolvePersonaFromRole("expert")).toBe("expert");
    expect(resolvePersonaFromRole("executive")).toBe("executive");
    expect(resolvePersonaFromRole("analyst")).toBe("executive");
    expect(resolvePersonaFromRole("employee")).toBe("employee");

    // Fresher journey overrides role
    expect(resolvePersonaFromRole("employee", true)).toBe("fresher");
  });
});
