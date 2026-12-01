"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useRef, useState, type ReactNode } from "react";
import {
  Award, BarChart3, BookOpen, Briefcase, Building2, CheckSquare, ChevronRight,
  ClipboardCheck, Compass, Database, FileText, GitBranch, Globe, Layers,
  LineChart, PanelLeftClose, Search, Settings2, ShieldCheck, Sparkles,
  Users, X, type LucideIcon,
} from "lucide-react";
import { useAuth } from "@/lib/auth-context";
import { Header } from "@/components/Header";
import { CinematicAtmosphere } from "@/components/CinematicAtmosphere";
import { BrandLogo } from "@/components/BrandLogo";
import { Breadcrumbs } from "@/components/Breadcrumbs";
import { CommandPalette } from "@/components/CommandPalette";
import { NavigationProgressBar } from "@/components/NavigationProgressBar";
import { KeyboardShortcutsModal } from "@/components/ui/KeyboardShortcutsModal";
import { PageTransition, AnimatedToastContainer } from "@/components/motion";
import { ClassyAvatar } from "@/components/ui/ClassyAvatar";
import { cn } from "@/components/lib/utils";

interface NavigationItem {
  label: string;
  href: string;
  icon: LucideIcon;
  group: string;
  visible: boolean;
}

export function ApplicationShell({ children }: { children: ReactNode }) {
  const { user, hasPermission, isLoading } = useAuth();
  const pathname = usePathname();
  const router = useRouter();
  const [hydrated, setHydrated] = useState(false);
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [mobileScreen, setMobileScreen] = useState(false);
  const [searchOpen, setSearchOpen] = useState(false);
  const [cmdOpen, setCmdOpen] = useState(false);
  const [query, setQuery] = useState("");
  const sidebarRef = useRef<HTMLElement>(null);
  const searchRef = useRef<HTMLInputElement>(null);

  // Client-side authentication guard for protected routes
  useEffect(() => {
    if (isLoading || !hydrated) return;
    const isPublic =
      pathname === "/" ||
      pathname === "/demo" ||
      pathname === "/login" ||
      pathname === "/signup" ||
      pathname === "/forgot-password" ||
      pathname.startsWith("/frameworks/") ||
      pathname.startsWith("/skills");
    if (!user && !isPublic) {
      router.replace(`/login?from=${encodeURIComponent(pathname)}`);
    }
  }, [user, isLoading, hydrated, pathname, router]);
  const hasEmployee = Boolean(user?.employee_id);
  const isEmployee = user?.role === "employee";
  const isDeptHead = user?.role === "dept_head";
  const isManager = user?.role === "manager";
  const isHR = user?.role === "hr_admin";
  const isPlatformAdmin = user?.role === "admin" || user?.role === "super_admin" || user?.role === "platform_admin";
  const isOrgAdmin = user?.role === "org_admin";
  const isValidator = user?.role === "expert" || hasPermission("library:review");
  const isExecutive = user?.role === "executive" || user?.role === "analyst";
  const hasSupportAccess = hasPermission("support:framework_read") || hasPermission("support:read");

  let items: NavigationItem[] = [];

  if (isEmployee) {
    items = [
      { label: "Welcome Hub", href: "/welcome", icon: Sparkles, group: "My Growth", visible: true },
      { label: "My Skills & Gaps", href: "/me", icon: Award, group: "My Growth", visible: true },
      { label: "Development Plan", href: "/learning/tasks", icon: CheckSquare, group: "My Growth", visible: true },
      { label: "Skill Assessments", href: "/assessments", icon: ClipboardCheck, group: "My Growth", visible: true },
      { label: "Career Navigator", href: "/mobility", icon: Compass, group: "My Growth", visible: true },
      { label: "Career Intelligence", href: "/career-intelligence", icon: Sparkles, group: "My Growth", visible: true },
      { label: "Resume Studio", href: "/resume-studio", icon: FileText, group: "My Growth", visible: true },
      { label: "My Aspirations & Moves", href: "/me/career", icon: Sparkles, group: "My Growth", visible: true },
      { label: "Validation Requests", href: "/learning/validation", icon: ShieldCheck, group: "My Growth", visible: true },
    ];
  } else if (isPlatformAdmin) {
    items = [
      { label: "Welcome Hub", href: "/welcome", icon: Sparkles, group: "Administration", visible: true },
      { label: "Overview", href: "/admin", icon: ShieldCheck, group: "Administration", visible: true },
      { label: "Organisations", href: "/org", icon: Building2, group: "Administration", visible: true },
      { label: "Global Skill Library", href: "/skills", icon: BookOpen, group: "Governance", visible: true },
      { label: "Framework Management", href: "/framework-management", icon: Layers, group: "Governance", visible: user?.role !== "admin" && hasPermission("data_mgmt:read") },
      { label: "Library Approvals", href: "/library/approvals", icon: CheckSquare, group: "Governance", visible: true },
      { label: "External Sources", href: "/sources", icon: Globe, group: "Governance", visible: true },
      { label: "Platform Governance", href: "/approvals", icon: ShieldCheck, group: "Administration", visible: true },
      { label: "System Health", href: "/admin/health", icon: LineChart, group: "Administration", visible: true },
    ];
  } else if (isDeptHead) {
    items = [
      { label: "Welcome Hub", href: "/welcome", icon: Sparkles, group: "Department", visible: true },
      { label: "Department Overview", href: "/manager", icon: Users, group: "Department", visible: true },
      { label: "Department Roles", href: "/roles", icon: Briefcase, group: "Department", visible: true },
      { label: "Framework Proposals", href: "/org/manage", icon: Settings2, group: "Governance", visible: true },
      { label: "Department Skills & Gaps", href: "/org", icon: Building2, group: "Workforce", visible: true },
      { label: "Development Priorities", href: "/learning/tasks", icon: CheckSquare, group: "Workforce", visible: true },
      { label: "Career Mobility", href: "/mobility", icon: Compass, group: "Workforce", visible: true },
      { label: "Workforce Plan", href: "/planning", icon: LineChart, group: "Workforce", visible: true },
      { label: "Evolution Reviews", href: "/evolution", icon: GitBranch, group: "Governance", visible: true },
    ];
  } else if (isHR || isOrgAdmin) {
    items = [
      { label: "Welcome Hub", href: "/welcome", icon: Sparkles, group: "Overview", visible: true },
      { label: "Home", href: "/", icon: Layers, group: "Overview", visible: true },
      isHR
        ? { label: "Role Explorer", href: "/roles", icon: Compass, group: "Job & Skills", visible: true }
        : { label: "Job Architecture", href: "/roles", icon: Briefcase, group: "Job & Skills", visible: true },
      { label: "Framework Change Management", href: "/org/manage", icon: Settings2, group: "Job & Skills", visible: true },
      { label: "Skill Library", href: "/skills", icon: BookOpen, group: "Job & Skills", visible: true },
      { label: "Organisation", href: "/org", icon: Building2, group: "Organisation", visible: true },
      { label: "Employees & Skills", href: "/org", icon: Users, group: "People", visible: true },
      { label: "Skill Assessments", href: "/assessments", icon: ClipboardCheck, group: "People", visible: true },
      { label: "Career Mobility", href: "/mobility", icon: Compass, group: "Workforce", visible: true },
      { label: "Workforce Intelligence", href: "/intelligence", icon: Sparkles, group: "Workforce", visible: true },
      { label: "Workforce Planning", href: "/planning", icon: LineChart, group: "Workforce", visible: true },
      { label: "Approvals Inbox", href: "/org/manage", icon: ShieldCheck, group: "Governance", visible: true },
    ];
  } else if (isManager) {
    items = [
      { label: "Welcome Hub", href: "/welcome", icon: Sparkles, group: "Team Management", visible: true },
      { label: "Home & My Team", href: "/manager", icon: Users, group: "Team Management", visible: true },
      { label: "Skill Assessments", href: "/assessments", icon: ClipboardCheck, group: "Team Management", visible: true },
      { label: "Team Skill Gaps", href: "/org", icon: Building2, group: "Team Management", visible: true },
      { label: "Development Plans", href: "/learning/tasks", icon: CheckSquare, group: "Team Management", visible: true },
      { label: "Career Paths", href: "/mobility", icon: Compass, group: "Team Management", visible: true },
      { label: "Published Roles", href: "/roles", icon: Briefcase, group: "Team Management", visible: true },
      { label: "Approvals & Proposals", href: "/org/manage", icon: ShieldCheck, group: "Governance", visible: true },
      ...(hasEmployee ? [
        { label: "My Growth Dashboard", href: "/me", icon: Sparkles, group: "Personal", visible: true },
        { label: "Career Intelligence", href: "/career-intelligence", icon: Sparkles, group: "Personal", visible: true },
        { label: "Resume Studio", href: "/resume-studio", icon: FileText, group: "Personal", visible: true },
      ] : []),
    ];
  } else if (isValidator) {
    items = [
      { label: "Welcome Hub", href: "/welcome", icon: Sparkles, group: "Reviews", visible: true },
      { label: "Review Queue", href: "/approvals", icon: ShieldCheck, group: "Reviews", visible: true },
      { label: "Evidence Reviews", href: "/learning/validation", icon: CheckSquare, group: "Reviews", visible: true },
      { label: "Assessment Reviews", href: "/assessments", icon: ClipboardCheck, group: "Reviews", visible: true },
      { label: "Proficiency Decisions", href: "/proficiency", icon: Award, group: "Governance", visible: true },
      { label: "Evolution Reviews", href: "/evolution", icon: GitBranch, group: "Governance", visible: true },
      { label: "Evidence Sources", href: "/sources", icon: Globe, group: "Governance", visible: true },
    ];
  } else if (isExecutive) {
    items = [
      { label: "Welcome Hub", href: "/welcome", icon: Sparkles, group: "Overview", visible: true },
      { label: "Workforce Intelligence", href: "/intelligence", icon: Sparkles, group: "Workforce", visible: true },
      { label: "Workforce Planning", href: "/planning", icon: LineChart, group: "Workforce", visible: true },
      { label: "Job Architecture", href: "/roles", icon: Briefcase, group: "Job & Skills", visible: true },
      { label: "Skill Library", href: "/skills", icon: BookOpen, group: "Job & Skills", visible: true },
      { label: "Role Evolution", href: "/evolution", icon: GitBranch, group: "Workforce", visible: true },
      { label: "Career Mobility", href: "/mobility", icon: Compass, group: "Workforce", visible: true },
      { label: "Organisation Overview", href: "/org", icon: Building2, group: "Organisation", visible: true },
    ];
  } else {
    items = [
      { label: "Welcome Hub", href: "/welcome", icon: Sparkles, group: "Career Start", visible: true },
      ...(hasSupportAccess
        ? [{ label: "Role Frameworks (Read-Only)", href: "/", icon: Layers, group: "Workspace", visible: true }]
        : []),
      { label: "Trending Roles", href: "/roles", icon: Briefcase, group: "Career Start", visible: true },
      { label: "Skill Library", href: "/skills", icon: BookOpen, group: "Career Start", visible: true },
      { label: "Career Navigator", href: "/mobility", icon: Compass, group: "Career Start", visible: true },
      { label: "Career Intelligence", href: "/career-intelligence", icon: Sparkles, group: "Career Start", visible: true },
      { label: "Resume Studio", href: "/resume-studio", icon: FileText, group: "Career Start", visible: true },
      { label: "My Growth", href: "/me", icon: Sparkles, group: "Personal", visible: hasEmployee },
    ];
  }
  const active = items.filter(item => item.href === "/" ? pathname === "/" || pathname.startsWith("/frameworks/") : pathname === item.href || pathname.startsWith(`${item.href}/`))
    .sort((a, b) => b.href.length - a.href.length)[0];
  const filtered = items.filter(item => item.label.toLowerCase().includes(query.trim().toLowerCase()));
  const authPage = ["/login", "/signup", "/forgot-password"].includes(pathname);
  const showSidebar = Boolean(user) && !authPage;

  useEffect(() => {
    setHydrated(true);
    const mobile = window.matchMedia("(max-width: 767px)");
    const updateScreen = () => setMobileScreen(mobile.matches);
    updateScreen();
    mobile.addEventListener("change", updateScreen);
    try { setCollapsed(localStorage.getItem("rsf-sidebar-collapsed") === "true"); } catch { /* Storage is optional. */ }
    return () => mobile.removeEventListener("change", updateScreen);
  }, []);
  useEffect(() => { setMobileOpen(false); }, [pathname]);
  useEffect(() => { if (searchOpen) searchRef.current?.focus(); }, [searchOpen, collapsed]);
  useEffect(() => {
    if (!mobileOpen) return;
    const previousFocus = document.activeElement as HTMLElement | null;
    const previousOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    sidebarRef.current?.querySelector<HTMLButtonElement>("button")?.focus();
    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape") { setMobileOpen(false); return; }
      if (event.key !== "Tab") return;
      const focusable = Array.from(sidebarRef.current?.querySelectorAll<HTMLElement>('a[href], button, input') || []).filter(element => element.getClientRects().length > 0);
      const first = focusable[0], last = focusable[focusable.length - 1];
      if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last?.focus(); }
      else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first?.focus(); }
    };
    const desktop = window.matchMedia("(min-width: 768px)");
    const closeOnDesktop = () => { if (desktop.matches) setMobileOpen(false); };
    desktop.addEventListener("change", closeOnDesktop);
    document.addEventListener("keydown", onKey);
    return () => {
      document.body.style.overflow = previousOverflow;
      document.removeEventListener("keydown", onKey);
      desktop.removeEventListener("change", closeOnDesktop);
      previousFocus?.focus();
    };
  }, [mobileOpen]);

  const toggleCollapsed = () => {
    setSearchOpen(false);
    setQuery("");
    setCollapsed(previous => {
      try { localStorage.setItem("rsf-sidebar-collapsed", String(!previous)); } catch { /* Storage is optional. */ }
      return !previous;
    });
  };
  const toggleSidebar = () => {
    if (window.matchMedia("(min-width: 768px)").matches) toggleCollapsed();
    else setMobileOpen(previous => !previous);
  };

  if (pathname === "/demo") return children;

  return <div className="rsf-cinematic-shell flex min-h-dvh">
    <CinematicAtmosphere viewport />
    {showSidebar && <>
      {mobileOpen && <button type="button" tabIndex={-1} aria-label="Close sidebar overlay" className="fixed inset-0 z-40 bg-black/45 backdrop-blur-sm md:hidden" onClick={() => setMobileOpen(false)} />}
      <aside ref={sidebarRef} id="application-sidebar" aria-label="Application sidebar" role={mobileOpen ? "dialog" : undefined} aria-modal={mobileOpen || undefined}
        className={cn("fixed inset-y-0 left-0 z-50 flex w-72 shrink-0 flex-col border-r border-[#D8C9BE]/30 bg-[var(--rsf-sidebar)] text-[var(--rsf-sidebar-fg)] md:sticky md:top-0 md:z-40 md:h-dvh md:translate-x-0 motion-safe:transition-[width,transform] motion-safe:duration-200 shadow-md", mobileOpen ? "flex translate-x-0" : "hidden -translate-x-full md:flex", collapsed ? "md:w-[76px]" : "md:w-[268px]")}>
        <div className="flex h-16 shrink-0 items-center justify-between gap-1 px-4">
          <Link id="tour-brand" href={user?.role === "employee" ? "/assessments" : "/"} aria-label="Role Skill Framework" className={cn("flex min-w-0 items-center gap-2.5 rounded-lg focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#E6BE8A]", collapsed && "md:hidden")}>
            <BrandLogo variant="mark" size="sm" alt="" priority />
            <span className="text-[15px] font-bold leading-tight tracking-tight text-[#EAE1D9]">Role Skill Framework</span>
          </Link>
          <button type="button" onClick={toggleCollapsed} aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"} aria-expanded={!collapsed} className="hidden h-9 w-9 shrink-0 items-center justify-center rounded-lg text-[#EAE1D9]/70 hover:bg-white/10 hover:text-white focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#E6BE8A] md:flex cursor-pointer"><PanelLeftClose size={19}/></button>
          <button type="button" aria-label="Close sidebar" onClick={() => setMobileOpen(false)} className="flex h-9 w-9 items-center justify-center rounded-lg hover:bg-white/10 text-[#EAE1D9]/70 hover:text-white md:hidden cursor-pointer"><X size={20}/></button>
        </div>
        <div className="px-3 pb-2">
          {searchOpen ? <div className="relative"><Search size={16} className="absolute left-3 top-3 text-[#EAE1D9]/50"/><input ref={searchRef} aria-label="Search navigation" placeholder="Find a page…" value={query} onChange={event => setQuery(event.target.value)} onKeyDown={event => { if (event.key === "Escape") { setSearchOpen(false); setQuery(""); } }} className="h-10 w-full rounded-xl border border-[#D8C9BE]/30 bg-white/10 pl-9 pr-3 text-sm outline-none focus:border-[#E6BE8A] focus:ring-2 focus:ring-[#E6BE8A]/20 text-[#EAE1D9] placeholder:text-[#EAE1D9]/40"/></div>
            : <button type="button" onClick={() => setCmdOpen(true)} aria-label="Quick search and commands" className={cn("flex h-10 w-full items-center justify-between rounded-xl border border-white/10 bg-white/5 px-3 text-sm text-[#EAE1D9]/70 hover:bg-white/10 hover:text-white transition cursor-pointer", collapsed && "md:justify-center md:px-0")}><div className="flex items-center gap-2.5 min-w-0"><Search size={17} className="shrink-0 text-[#E6BE8A]"/><span className={collapsed ? "md:hidden" : ""}>Search pages</span></div><kbd className={cn("hidden rounded bg-white/10 px-1.5 py-0.5 text-[10px] font-mono font-semibold text-[#EAE1D9]/70 sm:inline-block", collapsed && "md:hidden")}>⌘K</kbd></button>}
        </div>
        <nav id="tour-nav-dock" aria-label="Role navigation" className="min-h-0 flex-1 overflow-y-auto px-3 pb-5">
          {(() => {
            const GROUP_ORDER = [
              "Overview",
              "My Growth",
              "Team Management",
              "Department",
              "Organisation",
              "Job & Skills",
              "People",
              "Workforce",
              "Governance",
              "Administration",
              "Reviews",
              "Career Start",
              "Workspace",
              "Personal",
            ];
            const availableGroups = Array.from(new Set(filtered.map(item => item.group)));
            const orderedGroups = GROUP_ORDER.filter(g => availableGroups.includes(g)).concat(
              availableGroups.filter(g => !GROUP_ORDER.includes(g))
            );
            return orderedGroups.map(group => {
              const links = filtered.filter(item => item.group === group);
              if (!links.length) return null;
              return (
                <div key={group} className="mb-4">
                  <p className={cn("px-3 pb-1.5 pt-2 text-[11px] font-semibold uppercase tracking-wider text-[#C99587]", collapsed && "md:hidden")}>{group}</p>
                  <div className="space-y-0.5">{links.map(item => {
                    const Icon = item.icon;
                    const isCurrent = active?.href === item.href;
                    return (
                      <Link key={`${item.href}-${item.label}`} href={item.href} title={item.label} aria-label={item.label} aria-current={isCurrent ? "page" : undefined}
                        className={cn("group flex min-h-10 items-center gap-3 rounded-xl px-3 py-2 text-[13px] leading-5 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#E6BE8A] transition-all duration-150",
                          isCurrent
                            ? "bg-[#E6BE8A] font-bold text-[#302925] shadow-sm ring-1 ring-[#D4A76C]"
                            : "text-[#EAE1D9]/85 hover:bg-white/10 hover:text-white",
                          collapsed && "md:justify-center md:px-0")}>
                        <Icon size={18} strokeWidth={isCurrent ? 2.2 : 1.7} className={cn("shrink-0 transition-colors", isCurrent ? "text-[#302925]" : "text-[#E6BE8A]/80 group-hover:text-white")}/><span className={cn("min-w-0 flex-1 break-words", collapsed && "md:hidden")}>{item.label}</span>
                        {isCurrent && <ChevronRight size={13} className={cn("shrink-0 text-[#302925]", collapsed && "md:hidden")}/>}
                      </Link>
                    );
                  })}</div>
                </div>
              );
            });
          })()}
          {!filtered.length && <p className="px-3 py-6 text-sm text-[#EAE1D9]/60">No matching pages.</p>}
        </nav>
        <div className={cn("mx-3 mb-3 shrink-0 rounded-2xl border border-white/10 bg-white/5 p-2.5 shadow-xs", collapsed ? "md:flex md:justify-center md:px-0 md:bg-transparent md:border-0" : "")}>
          <div className={cn("flex items-center gap-3", collapsed && "md:justify-center")}>
            <ClassyAvatar
              id={user?.id || user?.email || "user"}
              name={user?.full_name || user?.email}
              size="sm"
              showStatus
              status="online"
            />
            <div className={cn("min-w-0 flex-1", collapsed && "md:hidden")}>
              <p className="truncate text-xs font-bold text-[#EAE1D9]">{user?.full_name || user?.email}</p>
              <p className="truncate text-[10px] font-medium capitalize text-[#E6BE8A]">{user?.role?.replaceAll("_", " ")} workspace</p>
            </div>
          </div>
        </div>
      </aside>
    </>}
    <div className="min-w-0 flex-1">
      <NavigationProgressBar />
      <Header title={showSidebar ? active?.label || "Workspace" : "Role Skill Framework"} onToggleSidebar={showSidebar ? toggleSidebar : undefined} sidebarExpanded={mobileScreen ? mobileOpen : !collapsed}/>
      <main inert={mobileOpen ? true : undefined} aria-busy={!hydrated} className="mx-auto w-full min-w-0 max-w-7xl px-4 py-8 sm:px-6">
        <Breadcrumbs />
        <PageTransition>{children}</PageTransition>
      </main>
      <CommandPalette open={cmdOpen} onOpenChange={setCmdOpen} />
      <KeyboardShortcutsModal />
      <AnimatedToastContainer />
    </div>
  </div>;
}
