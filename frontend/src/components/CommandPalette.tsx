"use client";

import { useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import {
  Award,
  BookOpen,
  Building2,
  CheckSquare,
  ClipboardCheck,
  Clock,
  Compass,
  Database,
  Flame,
  Globe,
  History,
  Keyboard,
  Layers,
  LineChart,
  LogOut,
  Moon,
  Search,
  Settings2,
  ShieldCheck,
  Sparkles,
  Sun,
  Users,
  type LucideIcon,
} from "lucide-react";
import { useAuth } from "@/lib/auth-context";
import { useTheme } from "@/lib/theme-context";
import { useTour } from "@/lib/tour-context";

interface CommandItem {
  id: string;
  title: string;
  subtitle?: string;
  icon: LucideIcon;
  category: "Recent" | "Navigation" | "Actions" | "Administration";
  keywords?: string[];
  action: () => void;
}

interface CommandPaletteProps {
  open?: boolean;
  onOpenChange?: (open: boolean) => void;
}

export function CommandPalette({ open: controlledOpen, onOpenChange }: CommandPaletteProps) {
  const [internalOpen, setInternalOpen] = useState(false);
  const isOpen = controlledOpen !== undefined ? controlledOpen : internalOpen;
  const setOpen = (val: boolean) => {
    if (onOpenChange) onOpenChange(val);
    else setInternalOpen(val);
  };

  const [query, setQuery] = useState("");
  const [selectedIndex, setSelectedIndex] = useState(0);
  const [recentPages, setRecentPages] = useState<{ path: string; title: string }[]>([]);
  const inputRef = useRef<HTMLInputElement>(null);
  const router = useRouter();
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const { startTour } = useTour();

  // Load recent pages on open
  useEffect(() => {
    if (isOpen && typeof window !== "undefined") {
      try {
        const stored = localStorage.getItem("rsf_recent_pages");
        if (stored) {
          setRecentPages(JSON.parse(stored).slice(0, 4));
        }
      } catch {}
    }
  }, [isOpen]);

  // Global Cmd+K / Ctrl+K listener
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setOpen(!isOpen);
      } else if (e.key === "Escape" && isOpen) {
        e.preventDefault();
        setOpen(false);
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [isOpen]);

  // Focus input when opened
  useEffect(() => {
    if (isOpen) {
      setQuery("");
      setSelectedIndex(0);
      setTimeout(() => inputRef.current?.focus(), 50);
      document.body.style.overflow = "hidden";
    } else {
      document.body.style.overflow = "";
    }
    return () => {
      document.body.style.overflow = "";
    };
  }, [isOpen]);

  const navigate = (path: string, title?: string) => {
    setOpen(false);
    if (typeof window !== "undefined" && title) {
      try {
        const stored = localStorage.getItem("rsf_recent_pages");
        const list = stored ? JSON.parse(stored) : [];
        const updated = [{ path, title }, ...list.filter((x: any) => x.path !== path)].slice(0, 6);
        localStorage.setItem("rsf_recent_pages", JSON.stringify(updated));
      } catch {}
    }
    router.push(path);
  };

  // Curated Command Palette Items
  const items: CommandItem[] = [
    // Recent pages (when no query)
    ...(!query.trim()
      ? recentPages.map((rec) => ({
          id: `recent-${rec.path}`,
          title: rec.title,
          subtitle: `Recently Visited • ${rec.path}`,
          icon: History,
          category: "Recent" as const,
          keywords: ["recent", "history", rec.path],
          action: () => navigate(rec.path, rec.title),
        }))
      : []),
    // Navigation
    {
      id: "nav-frameworks",
      title: "Framework Change Management",
      subtitle: "Browse IT domains, technology stacks, and competencies",
      icon: Layers,
      category: "Navigation",
      keywords: ["taxonomy", "domains", "roles", "frameworks", "home"],
      action: () => navigate("/"),
    },
    {
      id: "nav-me",
      title: "My Growth & Skills",
      subtitle: "Personal benchmark, skill radar, and development goals",
      icon: Award,
      category: "Navigation",
      keywords: ["profile", "me", "radar", "benchmarks", "learning"],
      action: () => navigate("/me"),
    },
    {
      id: "nav-mobility",
      title: "Career Mobility Hub",
      subtitle: "Explore progression pathways, aspirations, and role comparisons",
      icon: Compass,
      category: "Navigation",
      keywords: ["mobility", "aspirations", "career", "transitions", "comparator"],
      action: () => navigate("/mobility"),
    },
    {
      id: "nav-manager",
      title: "Manager Portal",
      subtitle: "Direct-report skill heatmaps, tasks, and proficiency reviews",
      icon: Users,
      category: "Navigation",
      keywords: ["manager", "team", "reports", "approvals", "matrix"],
      action: () => navigate("/manager"),
    },
    {
      id: "nav-org",
      title: "Organization Roles & Gaps",
      subtitle: "Workforce directory, role coverage, and capability gaps",
      icon: Building2,
      category: "Navigation",
      keywords: ["organization", "roles", "employees", "gaps", "departments"],
      action: () => navigate("/org"),
    },
    {
      id: "nav-intelligence",
      title: "Talent Intelligence",
      subtitle: "Enterprise telemetry, skill distributions, and analytics",
      icon: Sparkles,
      category: "Navigation",
      keywords: ["intelligence", "analytics", "trends", "metrics", "workforce"],
      action: () => navigate("/intelligence"),
    },
    {
      id: "nav-planning",
      title: "Workforce Planning",
      subtitle: "Strategic hiring, skill surplus/deficit forecasting",
      icon: LineChart,
      category: "Navigation",
      keywords: ["planning", "headcount", "strategy", "forecasting"],
      action: () => navigate("/planning"),
    },
    {
      id: "nav-skills",
      title: "Skill Library",
      subtitle: "Search verified skills, proficiency criteria, and evidence sources",
      icon: BookOpen,
      category: "Navigation",
      keywords: ["skills", "library", "competencies", "search"],
      action: () => navigate("/skills"),
    },
    {
      id: "nav-assessments",
      title: "Skill Assessments",
      subtitle: "Take placement assessments and objective skill evaluations",
      icon: ClipboardCheck,
      category: "Navigation",
      keywords: ["assessments", "quiz", "tests", "evaluations", "quizzes"],
      action: () => navigate("/assessments"),
    },
    {
      id: "nav-sources",
      title: "Evidence Sources",
      subtitle: "Official skill evidence, curriculum catalogs, and standards",
      icon: Globe,
      category: "Navigation",
      keywords: ["sources", "evidence", "github", "certifications"],
      action: () => navigate("/sources"),
    },
    {
      id: "nav-admin",
      title: "Platform Administration",
      subtitle: "RBAC governance, tenant configuration, and security",
      icon: ShieldCheck,
      category: "Administration",
      keywords: ["admin", "governance", "roles", "security"],
      action: () => navigate("/admin"),
    },
    {
      id: "nav-health",
      title: "System Health Telemetry",
      subtitle: "Service ping, database connections, and latency metrics",
      icon: ShieldCheck,
      category: "Administration",
      keywords: ["health", "status", "uptime", "telemetry", "database"],
      action: () => navigate("/admin/health"),
    },

    // Actions
    {
      id: "action-theme",
      title: theme === "dark" ? "Switch to Light Mode" : "Switch to Dark Mode",
      subtitle: "Toggle visual color theme appearance",
      icon: theme === "dark" ? Sun : Moon,
      category: "Actions",
      keywords: ["theme", "dark", "light", "mode", "color"],
      action: () => {
        toggleTheme();
        setOpen(false);
      },
    },
    {
      id: "action-tour",
      title: "Start Guided Tour",
      subtitle: "Interactive walkthrough of platform navigation and tools",
      icon: Compass,
      category: "Actions",
      keywords: ["tour", "guide", "tutorial", "help"],
      action: () => {
        setOpen(false);
        startTour(0);
      },
    },
    {
      id: "action-shortcuts",
      title: "Keyboard Shortcuts Guide",
      subtitle: "View comprehensive keyboard accelerators & shortcuts (?)",
      icon: Keyboard,
      category: "Actions",
      keywords: ["keyboard", "shortcuts", "hotkeys", "help", "?"],
      action: () => {
        setOpen(false);
        window.dispatchEvent(new KeyboardEvent("keydown", { key: "?" }));
      },
    },
    {
      id: "action-logout",
      title: "Sign Out",
      subtitle: user ? `Currently signed in as ${user.full_name || user.email}` : "Exit session",
      icon: LogOut,
      category: "Actions",
      keywords: ["logout", "exit", "sign out"],
      action: () => {
        setOpen(false);
        logout();
      },
    },
  ];

  // Filter based on query
  const filteredItems = items.filter((item) => {
    if (!query.trim()) return true;
    const q = query.toLowerCase();
    const matchesTitle = item.title.toLowerCase().includes(q);
    const matchesSubtitle = item.subtitle?.toLowerCase().includes(q);
    const matchesCategory = item.category.toLowerCase().includes(q);
    const matchesKeywords = item.keywords?.some((k) => k.toLowerCase().includes(q));
    return matchesTitle || matchesSubtitle || matchesCategory || matchesKeywords;
  });

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (filteredItems.length === 0) return;

    if (e.key === "ArrowDown") {
      e.preventDefault();
      setSelectedIndex((prev) => (prev + 1) % filteredItems.length);
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      setSelectedIndex((prev) => (prev - 1 + filteredItems.length) % filteredItems.length);
    } else if (e.key === "Enter") {
      e.preventDefault();
      filteredItems[selectedIndex]?.action();
    }
  };

  if (!isOpen) return null;

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label="Command Palette"
      className="fixed inset-0 z-50 flex items-start justify-center pt-16 sm:pt-24 px-4 bg-black/50 backdrop-blur-sm animate-in fade-in duration-150"
      onClick={() => setOpen(false)}
    >
      <div
        className="w-full max-w-2xl overflow-hidden rounded-2xl border border-slate-200/90 bg-white/95 shadow-2xl backdrop-blur-md dark:border-zinc-800 dark:bg-zinc-900/95 transition-all text-slate-800 dark:text-zinc-200"
        onClick={(e) => e.stopPropagation()}
        onKeyDown={handleKeyDown}
      >
        {/* Search Input Bar */}
        <div className="flex items-center border-b border-slate-200 px-4 py-3.5 dark:border-zinc-800">
          <Search className="h-5 w-5 shrink-0 text-slate-400 dark:text-zinc-500" />
          <input
            ref={inputRef}
            type="text"
            value={query}
            onChange={(e) => {
              setQuery(e.target.value);
              setSelectedIndex(0);
            }}
            placeholder="Type a command, page name, or search keyword…"
            className="ml-3 w-full bg-transparent text-sm font-medium outline-none placeholder:text-slate-400 dark:placeholder:text-zinc-500 text-slate-900 dark:text-white"
          />
          <kbd className="hidden sm:inline-flex items-center gap-1 rounded bg-slate-100 px-2 py-0.5 text-[10px] font-mono font-semibold text-slate-600 dark:bg-zinc-800 dark:text-zinc-400">
            ESC
          </kbd>
        </div>

        {/* Results List */}
        <div className="max-h-96 overflow-y-auto p-2">
          {filteredItems.length === 0 ? (
            <div className="py-12 text-center text-xs text-slate-500 dark:text-zinc-400">
              <p className="font-semibold text-slate-700 dark:text-zinc-300">No matching commands</p>
              <p className="mt-1">Try searching for &quot;mobility&quot;, &quot;manager&quot;, &quot;skills&quot;, or &quot;theme&quot;.</p>
            </div>
          ) : (
            <div className="space-y-1">
              {filteredItems.map((item, idx) => {
                const Icon = item.icon;
                const isSelected = idx === selectedIndex;
                return (
                  <button
                    key={item.id}
                    type="button"
                    onClick={item.action}
                    onMouseEnter={() => setSelectedIndex(idx)}
                    className={`flex w-full items-center justify-between rounded-xl px-3 py-2.5 text-left text-xs transition cursor-pointer ${
                      isSelected
                        ? "bg-[#E6BE8A]/20 text-[#302925] dark:text-[#EAE1D9] ring-1 ring-[#D4A76C]"
                        : "hover:bg-slate-50 text-slate-700 dark:text-zinc-300 dark:hover:bg-zinc-800/60"
                    }`}
                  >
                    <div className="flex items-center gap-3 min-w-0">
                      <div
                        className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-lg ${
                          isSelected
                            ? "bg-[#E6BE8A] text-[#302925]"
                            : "bg-slate-100 text-slate-600 dark:bg-zinc-800 dark:text-zinc-400"
                        }`}
                      >
                        <Icon size={16} />
                      </div>
                      <div className="min-w-0">
                        <div className="font-semibold truncate text-slate-900 dark:text-white">
                          {item.title}
                        </div>
                        {item.subtitle && (
                          <div className="text-[11px] text-slate-500 dark:text-zinc-400 truncate">
                            {item.subtitle}
                          </div>
                        )}
                      </div>
                    </div>
                    <span className="shrink-0 rounded bg-slate-100 px-2 py-0.5 text-[10px] font-medium text-slate-500 dark:bg-zinc-800 dark:text-zinc-400">
                      {item.category}
                    </span>
                  </button>
                );
              })}
            </div>
          )}
        </div>

        {/* Footer shortcuts */}
        <div className="flex items-center justify-between border-t border-slate-200 bg-slate-50/80 px-4 py-2 text-[11px] text-slate-500 dark:border-zinc-800 dark:bg-zinc-900/60 dark:text-zinc-400">
          <div className="flex items-center gap-2">
            <span>Navigate: <kbd className="font-mono font-semibold">↑</kbd> <kbd className="font-mono font-semibold">↓</kbd></span>
            <span>Select: <kbd className="font-mono font-semibold">↵</kbd></span>
          </div>
          <div>
            <span>Role Skill Framework Command Engine</span>
          </div>
        </div>
      </div>
    </div>
  );
}
