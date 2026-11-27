"use client";

import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState,
} from "react";

export interface TourStep {
  id: string;
  targetId?: string;
  title: string;
  description: string;
  badge?: string;
  category: string;
  route?: string;
}

export const TOUR_STEPS: TourStep[] = [
  {
    id: "welcome",
    targetId: "tour-brand",
    category: "Overview",
    badge: "Step 1 of 8",
    title: "Welcome to Role Skill Framework (RSF)",
    description:
      "RSF is an enterprise-grade AI skill intelligence platform. It standardizes competency frameworks across 18 IT domains and non-IT roles, backed by verified job-description evidence and multi-factor reliability auditing.",
  },
  {
    id: "dock",
    targetId: "tour-nav-dock",
    category: "Navigation",
    badge: "Step 2 of 8",
    title: "Your Workspace Sidebar",
    description:
      "Use the collapsible sidebar or search to explore your authorised RSF portals: Role Generator for framework design, Market Data for uploaded JDs, Global Sources for web crawlers, Organization Portal for employee skill gaps, and Admin Portal for framework approvals.",
  },
  {
    id: "theming",
    targetId: "tour-theme-controls",
    category: "Customization",
    badge: "Step 3 of 8",
    title: "Adaptive Theme & Dark Mode",
    description:
      "Switch instantly between soft sage light mode and deep obsidian dark mode. Click 'Theme' to customize surface tones (Obsidian, Paper, Mist, Sand), 6 distinct accent colorways, and border corner styles.",
  },
  {
    id: "pathways",
    targetId: "tour-pathways",
    category: "Framework Architecture",
    badge: "Step 4 of 8",
    title: "Fresher vs. Experienced Pathways",
    description:
      "Select 'Fresher Pathway' to include 16 Common Foundational skills (LSRW, Aptitude, Digital & Workplace Literacy) alongside role-specific skills. Or select 'Experienced' to calibrate depth for Junior, Mid, Senior, or Lead seniority.",
  },
  {
    id: "role-search",
    targetId: "tour-role-search",
    category: "Role Generation",
    badge: "Step 5 of 8",
    title: "Natural Language Role Search & Shorthands",
    description:
      "Type any job role or shorthand abbreviation (e.g., 'JR' for Junior roles, 'SR', 'FULL STACK', 'CNC'). RSF features typo tolerance, instant Knowledge Base autocomplete, and dynamic framework synthesis for unmapped roles.",
  },
  {
    id: "domain-stacks",
    targetId: "tour-domain-stacks",
    category: "Taxonomy & Stacks",
    badge: "Step 6 of 8",
    title: "18 IT Domains & Multi-Stack Specialization",
    description:
      "Filter hierarchically through 18 standard IT domains (Software Engineering, Data Science, Cloud/DevOps, AI, etc.) and toggle multi-stack specializations like MERN, Java Full Stack, or Spring Boot.",
  },
  {
    id: "context-filters",
    targetId: "tour-context-filters",
    category: "Evidence Filters",
    badge: "Step 7 of 8",
    title: "Temporal & Geographical Calibration",
    description:
      "Calibrate evidence by geography (Global, North America, EMEA, APAC), configure P1 vs P2 observation date windows, and filter by skill trend momentum (Emerging, Growing, Stable, or Declining).",
  },
  {
    id: "career-planning",
    targetId: "tour-quick-presets",
    category: "Career & Org Tools",
    badge: "Step 8 of 8",
    title: "Career Planning Roadmap & Org Gaps",
    description:
      "Jumpstart with 1-click presets for career progression (e.g. Full Stack → Lead Architect), test level transitions in the Career Planning Roadmap, or audit team competency gaps in the Organization Portal.",
  },
];

interface TourContextValue {
  isOpen: boolean;
  currentStepIndex: number;
  currentStep: TourStep;
  totalSteps: number;
  startTour: (fromIndex?: number) => void;
  nextStep: () => void;
  prevStep: () => void;
  skipTour: () => void;
  goToStep: (index: number) => void;
}

const TourContext = createContext<TourContextValue | null>(null);

export function TourProvider({ children }: { children: React.ReactNode }) {
  const [isOpen, setIsOpen] = useState(false);
  const [currentStepIndex, setCurrentStepIndex] = useState(0);

  const startTour = useCallback((fromIndex = 0) => {
    setCurrentStepIndex(Math.max(0, Math.min(fromIndex, TOUR_STEPS.length - 1)));
    setIsOpen(true);
  }, []);

  const skipTour = useCallback(() => {
    setIsOpen(false);
    if (typeof window !== "undefined") {
      try {
        localStorage.setItem("rsf_tour_dismissed", "true");
      } catch {
        // ignore localStorage access issues
      }
    }
  }, []);

  const nextStep = useCallback(() => {
    setCurrentStepIndex((prev) => {
      if (prev >= TOUR_STEPS.length - 1) {
        skipTour();
        return prev;
      }
      return prev + 1;
    });
  }, [skipTour]);

  const prevStep = useCallback(() => {
    setCurrentStepIndex((prev) => Math.max(0, prev - 1));
  }, []);

  const goToStep = useCallback((index: number) => {
    if (index >= 0 && index < TOUR_STEPS.length) {
      setCurrentStepIndex(index);
    }
  }, []);

  // Keyboard navigation: Escape to skip, ArrowRight to next, ArrowLeft to prev
  useEffect(() => {
    if (!isOpen) return;

    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        e.preventDefault();
        skipTour();
      } else if (e.key === "ArrowRight") {
        e.preventDefault();
        nextStep();
      } else if (e.key === "ArrowLeft") {
        e.preventDefault();
        prevStep();
      }
    };

    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [isOpen, skipTour, nextStep, prevStep]);

  const currentStep = TOUR_STEPS[currentStepIndex] ?? TOUR_STEPS[0];

  return (
    <TourContext.Provider
      value={{
        isOpen,
        currentStepIndex,
        currentStep,
        totalSteps: TOUR_STEPS.length,
        startTour,
        nextStep,
        prevStep,
        skipTour,
        goToStep,
      }}
    >
      {children}
    </TourContext.Provider>
  );
}

export function useTour() {
  const ctx = useContext(TourContext);
  if (!ctx) {
    throw new Error("useTour must be used within a TourProvider");
  }
  return ctx;
}

