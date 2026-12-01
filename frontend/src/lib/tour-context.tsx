"use client";

import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
} from "react";
import { usePathname } from "next/navigation";
import { useAuth } from "@/lib/auth-context";
import { getAuthToken } from "@/lib/api";

export const TOUR_VERSION = "3.0.0";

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
      "RSF standardizes competency frameworks, market-grounded role matching, and ATS-ready career progression across your organization.",
  },
  {
    id: "dock",
    targetId: "tour-nav-dock",
    category: "Navigation",
    badge: "Step 2 of 8",
    title: "Your Workspace Sidebar",
    description:
      "Use the sidebar to jump directly to your authorized portals, Career Intelligence, Learning Paths, and Resume Studio.",
  },
  {
    id: "theming",
    targetId: "tour-theme-controls",
    category: "Customization",
    badge: "Step 3 of 8",
    title: "Adaptive Theme & Quick Tour Controls",
    description:
      "Switch light/dark modes, open Command Palette, or restart this guided tour anytime from the header bar.",
  },
  {
    id: "pathways",
    targetId: "tour-pathways",
    category: "Framework Architecture",
    badge: "Step 4 of 8",
    title: "Fresher vs. Experienced Pathways",
    description:
      "Select Fresher or Experienced levels to calibrate foundational skills and role-specific proficiency expectations.",
  },
  {
    id: "role-search",
    targetId: "tour-role-search",
    category: "Role Generation",
    badge: "Step 5 of 8",
    title: "Role Search & Framework Synthesis",
    description:
      "Search canonical roles or shorthands to inspect mandatory and preferred competencies backed by evidence.",
  },
  {
    id: "domain-stacks",
    targetId: "tour-domain-stacks",
    category: "Taxonomy & Stacks",
    badge: "Step 6 of 8",
    title: "Domains & Technology Stacks",
    description:
      "Explore 18+ IT and enterprise domains with stack-specific skill expectations.",
  },
  {
    id: "context-filters",
    targetId: "tour-context-filters",
    category: "Evidence Filters",
    badge: "Step 7 of 8",
    title: "Market Evidence & Freshness",
    description:
      "Inspect verified market demand, trending skills, and observation windows.",
  },
  {
    id: "career-planning",
    targetId: "tour-quick-presets",
    category: "Career & Org Tools",
    badge: "Step 8 of 8",
    title: "Career Intelligence & Resume Studio",
    description:
      "Launch Career Intelligence to match your profile or CV to roles, close skill gaps, and export ATS-friendly resumes.",
  },
];

export function getPersonaTourSteps(role?: string | null, email?: string | null): TourStep[] {
  const isFresher = role === "fresher" || Boolean(email?.toLowerCase().includes("fresher"));
  const r = isFresher ? "fresher" : (role || "employee").toLowerCase();

  switch (r) {
    case "fresher":
      return [
        { id: "fresher-profile", targetId: "tour-brand", category: "Profile Setup", badge: "Step 1 of 8", title: "Welcome to Your Fresher Career Launchpad", description: "Configure your career preferences or start without an existing CV." },
        { id: "fresher-cv", category: "CV Upload", badge: "Step 2 of 8", title: "Optional CV Extraction", description: "Upload an existing CV in Career Intelligence to extract and review skills with evidence, or build from scratch." },
        { id: "fresher-roles", targetId: "tour-role-search", category: "Recommended Roles", badge: "Step 3 of 8", title: "Role Matching & Compatibility", description: "Compare candidate-role compatibility separately from market attractiveness." },
        { id: "fresher-market", category: "Market Trends", badge: "Step 4 of 8", title: "Verified Market Evidence", description: "Review mandatory, preferred, and trending skills grounded in verified RSF data." },
        { id: "fresher-gaps", category: "Skill Gaps", badge: "Step 5 of 8", title: "Inspect Role Skill Gaps", description: "Identify missing foundational and technical competencies for your target role." },
        { id: "fresher-fulfil", category: "Fulfil My Gap", badge: "Step 6 of 8", title: "Direct Learning Path Handoff", description: "Click Fulfil My Gap on any recommended role or gap item to jump straight into its personalized learning path." },
        { id: "fresher-assess", category: "Learning & Assessment", badge: "Step 7 of 8", title: "Complete Learning & Validate Proficiency", description: "Finish targeted modules and pass assessments to earn validated L1–L5 competency records." },
        { id: "fresher-resume", category: "Resume Studio", badge: "Step 8 of 8", title: "Create Your ATS-Friendly Fresher CV", description: "Auto-fill from your CV or RSF profile, check ATS readiness, and export selectable PDF or DOCX." },
      ];
    case "employee":
      return [
        { id: "emp-profile", targetId: "tour-brand", category: "Profile Setup", badge: "Step 1 of 8", title: "Your Validated Employee Baseline", description: "Review your current role and verified L1–L5 competencies in My Skills & Gaps." },
        { id: "emp-cv", category: "CV Intelligence", badge: "Step 2 of 8", title: "Upload & Deduplicate Your CV", description: "Extract past roles, projects, and skills with canonical IDs and supporting evidence." },
        { id: "emp-roles", category: "Recommended Roles", badge: "Step 3 of 8", title: "Vertical & Lateral Role Matching", description: "Compare compatibility vs. market attractiveness while preserving your chosen career target." },
        { id: "emp-market", category: "Market Trends", badge: "Step 4 of 8", title: "Grounded Market Intelligence", description: "Inspect mandatory/preferred skills and data freshness without fabricated forecasts." },
        { id: "emp-gaps", category: "Skill Gaps", badge: "Step 5 of 8", title: "Target Role Skill Gaps", description: "See exact proficiency deltas against your confirmed target role." },
        { id: "emp-fulfil", category: "Fulfil My Gap", badge: "Step 6 of 8", title: "Personalized Gap Closure", description: "Click Fulfil My Gap to train only on missing skills and proficiency levels." },
        { id: "emp-assess", category: "Assessment & Validation", badge: "Step 7 of 8", title: "Validated Profile Synchronization", description: "Once approved, offer to refresh your career recommendations and draft resumes safely." },
        { id: "emp-resume", category: "Resume Studio", badge: "Step 8 of 8", title: "Role-Specific Tailored Resumes", description: "Manage multiple versions, protect finalized resumes, and export PDF/DOCX." },
      ];
    case "manager":
      return [
        { id: "mgr-team", targetId: "tour-brand", category: "Team Overview", badge: "Step 1 of 4", title: "Manager Team Workspace", description: "Monitor direct reports' skill readiness, learning progress, and pending evaluations." },
        { id: "mgr-eval", category: "Assessments", badge: "Step 2 of 4", title: "Evaluate Candidate Submissions", description: "Review and score team gap assessments to promote verified competencies." },
        { id: "mgr-gaps", category: "Team Gaps", badge: "Step 3 of 4", title: "Team Skill Gap Analytics", description: "Inspect role readiness and assign targeted development priorities." },
        { id: "mgr-personal", category: "Personal Growth", badge: "Step 4 of 4", title: "Career Intelligence & Resume Studio", description: "Access your personal career intelligence, learning paths, and Resume Studio." },
      ];
    case "dept_head":
      return [
        { id: "dh-overview", targetId: "tour-brand", category: "Department", badge: "Step 1 of 4", title: "Department Competency Overview", description: "Track department-wide skill readiness, role coverage, and succession readiness." },
        { id: "dh-roles", category: "Roles", badge: "Step 2 of 4", title: "Department Role Architecture", description: "Review department role frameworks and propose governed taxonomy updates." },
        { id: "dh-plan", category: "Workforce Plan", badge: "Step 3 of 4", title: "Workforce Planning & Mobility", description: "Identify internal talent and manage cross-team career pathways." },
        { id: "dh-evo", category: "Evolution", badge: "Step 4 of 4", title: "Framework Evolution Reviews", description: "Evaluate emerging skill signals before adopting framework changes." },
      ];
    case "hr_admin":
      return [
        { id: "hr-roles", targetId: "tour-brand", category: "Job Architecture", badge: "Step 1 of 4", title: "HR Role Explorer & Action Hub", description: "Inspect role frameworks, find internal talent, and initiate IJP demand." },
        { id: "hr-intel", category: "Workforce Intelligence", badge: "Step 2 of 4", title: "Workforce & Market Intelligence", description: "Analyze verified skill supply, demand gaps, and market evidence." },
        { id: "hr-plan", category: "Workforce Planning", badge: "Step 3 of 4", title: "Governed Workforce Allocation", description: "Simulate headcount, budget constraints, and internal job postings." },
        { id: "hr-mob", category: "Mobility", badge: "Step 4 of 4", title: "Career Mobility & Approvals", description: "Review employee career aspirations and govern internal transfers." },
      ];
    case "org_admin":
      return [
        { id: "oa-org", targetId: "tour-brand", category: "Organisation", badge: "Step 1 of 4", title: "Organisation Administration", description: "Manage departments, employees, role architecture, and company policies." },
        { id: "oa-fw", category: "Frameworks", badge: "Step 2 of 4", title: "Framework Change Management", description: "Review, approve, and publish organization-level competency frameworks." },
        { id: "oa-skills", category: "Skill Library", badge: "Step 3 of 4", title: "Canonical Skill Taxonomy", description: "Maintain standardized skill definitions and aliases across your tenant." },
        { id: "oa-plan", category: "Planning", badge: "Step 4 of 4", title: "Workforce Planning & Readiness", description: "Align hiring and internal mobility with organizational skill targets." },
      ];
    case "expert":
      return [
        { id: "exp-queue", targetId: "tour-brand", category: "Reviews", badge: "Step 1 of 4", title: "Expert Validator Queue", description: "Review pending competency claims, evidence submissions, and assessment rubrics." },
        { id: "exp-prof", category: "Proficiency", badge: "Step 2 of 4", title: "Proficiency Decisions", description: "Calibrate L1–L5 proficiency outcomes with auditable evidence." },
        { id: "exp-evo", category: "Evolution", badge: "Step 3 of 4", title: "Taxonomy & Evolution Governance", description: "Validate emerging skills and role relationship edges." },
        { id: "exp-src", category: "Sources", badge: "Step 4 of 4", title: "Evidence Sources", description: "Audit the market datasets and JD evidence backing skill requirements." },
      ];
    case "executive":
    case "analyst":
      return [
        { id: "exec-intel", targetId: "tour-brand", category: "Intelligence", badge: "Step 1 of 4", title: "Executive Workforce Intelligence", description: "Monitor enterprise readiness, skill concentration risks, and market shifts." },
        { id: "exec-plan", category: "Planning", badge: "Step 2 of 4", title: "Strategic Workforce Planning", description: "Compare build-vs-buy scenarios and budget impact across business units." },
        { id: "exec-evo", category: "Evolution", badge: "Step 3 of 4", title: "Role Evolution & Trends", description: "Track emerging and declining capabilities across your industry." },
        { id: "exec-mob", category: "Mobility", badge: "Step 4 of 4", title: "Internal Mobility Overview", description: "Evaluate succession pipelines and internal fill rates." },
      ];
    case "super_admin":
    case "platform_admin":
    case "admin":
    default:
      return TOUR_STEPS;
  }
}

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
  const { user } = useAuth();
  const pathname = usePathname();
  const [isOpen, setIsOpen] = useState(false);
  const [currentStepIndex, setCurrentStepIndex] = useState(0);
  const initializedForUserRef = useRef<number | null>(null);

  const steps = useMemo(() => getPersonaTourSteps(user?.role, user?.email), [user?.role, user?.email]);

  const syncBackendOnboarding = useCallback(
    async (status: "not_started" | "in_progress" | "completed" | "skipped", stepIndex: number) => {
      const token = getAuthToken();
      if (!token) return;
      try {
        await fetch("/api/career-studio/onboarding", {
          method: "PUT",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify({
            status,
            completed_steps: steps.slice(0, stepIndex + 1).map((s) => s.id),
            tour_version: TOUR_VERSION,
          }),
        });
      } catch {
        // Non-blocking sync
      }
    },
    [steps]
  );

  const persistTourState = useCallback(
    (status: "in_progress" | "completed" | "skipped", stepIndex: number) => {
      if (typeof window === "undefined" || !user?.id) return;
      try {
        localStorage.setItem(
          `rsf_tour_${user.id}`,
          JSON.stringify({
            status,
            currentStep: stepIndex,
            tourVersion: TOUR_VERSION,
            completedAt: status === "completed" ? new Date().toISOString() : null,
          })
        );
      } catch {
        // ignore storage errors
      }
      void syncBackendOnboarding(status, stepIndex);
    },
    [user?.id, syncBackendOnboarding]
  );

  // Auto-launch on first login (never on public pages) and reconcile with PostgreSQL onboarding state
  useEffect(() => {
    const publicPaths = ["/", "/login", "/signup", "/forgot-password", "/demo"];
    if (!user?.id || publicPaths.includes(pathname)) {
      if (publicPaths.includes(pathname)) setIsOpen(false);
      return;
    }
    if (initializedForUserRef.current === user.id) return;
    initializedForUserRef.current = user.id;

    let cancelled = false;

    const initTour = async () => {
      try {
        const raw = localStorage.getItem(`rsf_tour_${user.id}`);
        if (raw) {
          const parsed = JSON.parse(raw);
          if (parsed.tourVersion === TOUR_VERSION && (parsed.status === "completed" || parsed.status === "skipped")) {
            return;
          }
        }
      } catch {
        // ignore
      }

      const token = getAuthToken();
      if (token) {
        try {
          const res = await fetch("/api/career-studio/onboarding", {
            headers: { Authorization: `Bearer ${token}` },
          });
          if (res.ok) {
            const data = await res.json();
            if (cancelled) return;
            if (!data.should_auto_launch && data.tour_version === TOUR_VERSION) {
              localStorage.setItem(
                `rsf_tour_${user.id}`,
                JSON.stringify({
                  status: data.status,
                  currentStep: 0,
                  tourVersion: TOUR_VERSION,
                })
              );
              return;
            }
          }
        } catch {
          // fallback to local open
        }
      }

      if (!cancelled) {
        setCurrentStepIndex(0);
        setIsOpen(true);
      }
    };

    void initTour();
    return () => {
      cancelled = true;
    };
  }, [user?.id, pathname]);

  const startTour = useCallback(
    (fromIndex = 0) => {
      const idx = Math.max(0, Math.min(fromIndex, steps.length - 1));
      setCurrentStepIndex(idx);
      setIsOpen(true);
      persistTourState("in_progress", idx);
    },
    [steps.length, persistTourState]
  );

  const skipTour = useCallback(() => {
    setIsOpen(false);
    persistTourState("skipped", currentStepIndex);
  }, [currentStepIndex, persistTourState]);

  const nextStep = useCallback(() => {
    setCurrentStepIndex((prev) => {
      if (prev >= steps.length - 1) {
        setIsOpen(false);
        persistTourState("completed", prev);
        return prev;
      }
      const next = prev + 1;
      persistTourState("in_progress", next);
      return next;
    });
  }, [steps.length, persistTourState]);

  const prevStep = useCallback(() => {
    setCurrentStepIndex((prev) => Math.max(0, prev - 1));
  }, []);

  const goToStep = useCallback(
    (index: number) => {
      if (index >= 0 && index < steps.length) {
        setCurrentStepIndex(index);
      }
    },
    [steps.length]
  );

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

  const safeIndex = Math.min(currentStepIndex, Math.max(0, steps.length - 1));

  const value = useMemo(
    () => ({
      isOpen,
      currentStepIndex: safeIndex,
      currentStep: steps[safeIndex] || steps[0],
      totalSteps: steps.length,
      startTour,
      nextStep,
      prevStep,
      skipTour,
      goToStep,
    }),
    [isOpen, safeIndex, steps, startTour, nextStep, prevStep, skipTour, goToStep]
  );

  return <TourContext.Provider value={value}>{children}</TourContext.Provider>;
}

export function useTour(): TourContextValue {
  const ctx = useContext(TourContext);
  if (!ctx) {
    throw new Error("useTour must be used within a TourProvider");
  }
  return ctx;
}
