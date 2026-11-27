"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Bell, Check, Compass, ExternalLink, LogOut, Moon, MoreHorizontal, Palette, Search, Sparkles, Sun, User as UserIcon } from "lucide-react";
import { api } from "@/lib/api";
import { cn } from "@/components/lib/utils";
import { buildAuthRedirectUrl, isSafeAuthRedirect, useAuth } from "@/lib/auth-context";
import { useTour } from "@/lib/tour-context";
import { ACCENT_PRESETS, type CornerStyle, type SurfacePreset, type ThemeMode, useTheme } from "@/lib/theme-context";
import { BrandLogo } from "@/components/BrandLogo";
import { ClassyAvatar } from "@/components/ui/ClassyAvatar";

interface HeaderProps {
  title?: string;
  onToggleSidebar?: () => void;
  sidebarExpanded?: boolean;
}

export function Header({ title = "Role Skill Framework", onToggleSidebar, sidebarExpanded }: HeaderProps) {
  const { user, isLoading, logout, hasPermission } = useAuth();
  const { theme, config, toggleTheme, updateConfig, resetTheme } = useTheme();
  const { startTour } = useTour();
  const queryClient = useQueryClient();
  const [customizerOpen, setCustomizerOpen] = useState(false);
  const [moreOpen, setMoreOpen] = useState(false);
  const [notifsOpen, setNotifsOpen] = useState(false);
  const controlsRef = useRef<HTMLDivElement>(null);

  const notifsQuery = useQuery({
    queryKey: ["user-notifications"],
    queryFn: () => api.getNotifications(),
    enabled: Boolean(user),
    refetchInterval: 30_000,
  });

  const markReadMutation = useMutation({
    mutationFn: (id: number) => api.markNotificationRead(id),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["user-notifications"] }),
  });

  const markAllReadMutation = useMutation({
    mutationFn: () => api.markAllNotificationsRead(),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["user-notifications"] }),
  });

  const notifications = notifsQuery.data?.notifications || [];
  const unreadCount = notifsQuery.data?.unread_count || 0;

  useEffect(() => {
    const close = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        setCustomizerOpen(false);
        setMoreOpen(false);
        setNotifsOpen(false);
      }
    };
    const outside = (event: PointerEvent) => {
      if (controlsRef.current && !controlsRef.current.contains(event.target as Node)) {
        setCustomizerOpen(false);
        setMoreOpen(false);
        setNotifsOpen(false);
      }
    };
    document.addEventListener("keydown", close);
    document.addEventListener("pointerdown", outside);
    return () => {
      document.removeEventListener("keydown", close);
      document.removeEventListener("pointerdown", outside);
    };
  }, []);
  const pathname = usePathname();
  const [authRedirectFrom, setAuthRedirectFrom] = useState<string | null>(null);
  const [authRedirectRole, setAuthRedirectRole] = useState<string | null>(null);

  useEffect(() => {
    if (typeof window === "undefined") {
      setAuthRedirectFrom(null);
      setAuthRedirectRole(null);
      return;
    }
    if (pathname?.startsWith("/frameworks/") && !user) {
      setAuthRedirectFrom(pathname);
      setAuthRedirectRole(new URLSearchParams(window.location.search).get("role"));
      return;
    }
    if (pathname === "/login" || pathname === "/signup") {
      const params = new URLSearchParams(window.location.search);
      const from = params.get("from");
      setAuthRedirectFrom(isSafeAuthRedirect(from) ? from : null);
      setAuthRedirectRole(params.get("role"));
      return;
    }
    setAuthRedirectFrom(null);
    setAuthRedirectRole(null);
  }, [pathname, user]);

  const isEmployeeDashboard = pathname === "/me" || (pathname === "/welcome" && user?.role === "employee");
  const initials = user?.full_name?.split(/\s+/).slice(0, 2).map(part => part[0]?.toUpperCase() || "").join("") || "";

  return (
    <header style={{backgroundColor: "var(--rsf-card)", borderColor: "var(--rsf-border)"}} className="sticky top-0 z-30 border-b backdrop-blur-md transition-colors shadow-2xs">
      <div className="flex h-16 items-center justify-between gap-2 px-4 sm:gap-4 sm:px-6">
        <div className="flex min-w-0 items-center gap-3">
          {onToggleSidebar ? (
            <button
              type="button"
              onClick={onToggleSidebar}
              aria-label="Toggle sidebar"
              aria-expanded={sidebarExpanded}
              aria-controls="application-sidebar"
              className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg transition hover:scale-[1.03] active:scale-[0.98] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#E6BE8A] cursor-pointer"
            >
              <BrandLogo variant="mark" size="sm" alt="" priority />
            </button>
          ) : (
            <Link
              href={user ? "/welcome" : "/"}
              aria-label="Role Skill Framework"
              className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg transition hover:scale-[1.03] active:scale-[0.98] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#E6BE8A] cursor-pointer"
            >
              <BrandLogo variant="mark" size="sm" alt="" priority />
            </Link>
          )}
          <div className="min-w-0">
            <p className="truncate text-sm font-bold tracking-tight text-slate-900 dark:text-zinc-100 max-w-[140px] sm:max-w-[200px] md:max-w-xs">{title}</p>
            <p className="hidden text-[11px] font-medium text-slate-500 dark:text-zinc-400 xl:block truncate">Next-Gen Skill Taxonomy &amp; Workforce Engine</p>
          </div>
        </div>
        <div ref={controlsRef} id="tour-theme-controls" className="relative flex shrink-0 items-center gap-1 sm:gap-1.5 text-xs whitespace-nowrap">
          {/* Unified More / Overflow Menu */}
          <div className="relative">
            <button
              type="button"
              aria-label="More"
              aria-haspopup="menu"
              aria-expanded={moreOpen}
              onClick={() => setMoreOpen(!moreOpen)}
              className="inline-flex h-8 items-center gap-1 rounded-lg border border-slate-200 bg-white px-2 text-slate-700 hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-900 dark:text-zinc-200 dark:hover:bg-zinc-800 transition cursor-pointer"
            >
              <MoreHorizontal size={15} />
              <span className="hidden sm:inline text-xs">More</span>
            </button>
            {moreOpen && (
              <div
                role="menu"
                aria-label="More navigation"
                className="absolute right-0 top-full z-50 mt-1.5 w-52 rounded-xl border border-slate-200 bg-white p-2 shadow-xl dark:border-zinc-700 dark:bg-zinc-900 text-xs animate-in fade-in zoom-in-95 duration-100"
              >
                {user && (
                  <>
                    <Link
                      role="menuitem"
                      href="/welcome"
                      onClick={() => setMoreOpen(false)}
                      className="flex w-full items-center gap-2 rounded-lg px-2.5 py-1.5 text-slate-700 hover:bg-slate-100 dark:text-zinc-200 dark:hover:bg-zinc-800 text-left font-bold cursor-pointer"
                    >
                      <Sparkles className="h-3.5 w-3.5 text-[#C77D57] dark:text-[#E6BE8A]" />
                      <span>Welcome Hub</span>
                    </Link>
                    <div className="my-1 border-t border-slate-100 dark:border-zinc-800" />
                  </>
                )}
                <button
                  type="button"
                  role="menuitem"
                  onClick={() => {
                    setMoreOpen(false);
                    startTour(0);
                  }}
                  className="flex w-full items-center gap-2 rounded-lg px-2.5 py-1.5 text-slate-700 hover:bg-slate-100 dark:text-zinc-200 dark:hover:bg-zinc-800 text-left cursor-pointer"
                >
                  <Compass className="h-3.5 w-3.5 text-emerald-600 dark:text-emerald-400" />
                  <span>Start Tutorial Tour</span>
                </button>
                <button
                  type="button"
                  role="menuitem"
                  onClick={() => {
                    setMoreOpen(false);
                    setCustomizerOpen(true);
                  }}
                  className="flex w-full items-center gap-2 rounded-lg px-2.5 py-1.5 text-slate-700 hover:bg-slate-100 dark:text-zinc-200 dark:hover:bg-zinc-800 text-left cursor-pointer"
                >
                  <Palette className="h-3.5 w-3.5 text-indigo-600 dark:text-indigo-400" />
                  <span>Theme &amp; Accent</span>
                </button>
                {hasPermission("data_mgmt:read") && (
                  <>
                    <div className="my-1 border-t border-slate-100 dark:border-zinc-800" />
                    <Link
                      role="menuitem"
                      href="/skills"
                      onClick={() => setMoreOpen(false)}
                      className="block rounded-lg px-2.5 py-1.5 text-slate-700 hover:bg-slate-100 dark:text-zinc-200 dark:hover:bg-zinc-800"
                    >
                      Skill Library
                    </Link>
                    <Link
                      role="menuitem"
                      href="/data-management"
                      onClick={() => setMoreOpen(false)}
                      className="block rounded-lg px-2.5 py-1.5 text-slate-700 hover:bg-slate-100 dark:text-zinc-200 dark:hover:bg-zinc-800"
                    >
                      Data Management
                    </Link>
                  </>
                )}
              </div>
            )}
          </div>
          {/* Command Palette Shortcut */}
          <button
            type="button"
            onClick={() => window.dispatchEvent(new KeyboardEvent("keydown", { key: "k", metaKey: true }))}
            aria-label="Open command palette (⌘K)"
            title="Command Palette (⌘K)"
            className="hidden sm:inline-flex h-8 items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-2.5 font-medium text-slate-600 transition hover:bg-slate-50 hover:text-slate-900 dark:border-zinc-700 dark:bg-zinc-900 dark:text-zinc-300 dark:hover:bg-zinc-800 cursor-pointer"
          >
            <Search className="h-3.5 w-3.5 text-slate-400 dark:text-zinc-500" />
            <span className="hidden md:inline text-xs text-slate-500 dark:text-zinc-400">Search</span>
            <kbd className="hidden lg:inline-flex items-center rounded bg-slate-100 px-1 py-0.2 text-[9px] font-mono font-semibold text-slate-500 dark:bg-zinc-800 dark:text-zinc-400">
              ⌘K
            </kbd>
          </button>

          {/* Tour Shortcut */}
          <button
            type="button"
            onClick={() => startTour(0)}
            aria-label="Start tutorial tour"
            title="Start tutorial tour"
            className="hidden lg:inline-flex h-8 items-center gap-1 rounded-lg border border-slate-200 bg-white px-2 sm:px-2.5 font-medium text-slate-700 transition hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-900 dark:text-zinc-300 dark:hover:bg-zinc-800 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-600 cursor-pointer"
          >
            <Compass className="h-3.5 w-3.5 text-emerald-600 dark:text-emerald-400" />
            <span className="hidden sm:inline">Tour</span>
          </button>

          {/* Theme Toggle */}
          <button
            type="button"
            onClick={toggleTheme}
            aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} theme`}
            title={theme === "dark" ? "Switch to light mode" : "Switch to dark mode"}
            className="inline-flex h-8 w-8 items-center justify-center rounded-lg border border-slate-200 bg-white text-slate-600 transition hover:bg-slate-50 hover:text-slate-900 dark:border-zinc-700 dark:bg-zinc-900 dark:text-zinc-300 dark:hover:bg-zinc-800 dark:hover:text-white focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-600 cursor-pointer"
          >
            {theme === "dark" ? <Sun className="h-3.5 w-3.5" /> : <Moon className="h-3.5 w-3.5" />}
          </button>

          {/* Theme Customizer Palette */}
          <button
            type="button"
            onClick={() => setCustomizerOpen((o) => !o)}
            aria-expanded={customizerOpen}
            aria-label="Customize theme"
            className="hidden xl:inline-flex h-8 w-8 items-center justify-center rounded-lg border border-slate-200 bg-white text-slate-600 transition hover:bg-slate-50 dark:border-zinc-700 dark:bg-zinc-900 dark:text-zinc-300 dark:hover:bg-zinc-800 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-600 cursor-pointer"
          >
            <Palette className="h-3.5 w-3.5" style={{ color: "var(--rsf-accent-text)" }} />
          </button>

          {/* Notification Bell */}
          {user && (
            <div className="relative">
              <button
                type="button"
                onClick={() => setNotifsOpen((o) => !o)}
                aria-label={`Notifications (${unreadCount} unread)`}
                title="Notifications"
                className="relative inline-flex h-8 w-8 items-center justify-center rounded-lg border border-slate-200 bg-white text-slate-600 transition hover:bg-slate-50 hover:text-slate-900 dark:border-zinc-700 dark:bg-zinc-900 dark:text-zinc-300 dark:hover:bg-zinc-800 cursor-pointer"
              >
                <Bell className="h-3.5 w-3.5" />
                {unreadCount > 0 && (
                  <span className="absolute -top-1 -right-1 flex h-4 min-w-[16px] items-center justify-center rounded-full bg-rose-600 px-1 text-[9px] font-bold text-white shadow-xs">
                    {unreadCount > 9 ? "9+" : unreadCount}
                  </span>
                )}
              </button>

              {notifsOpen && (
                <div
                  role="dialog"
                  aria-label="Notifications"
                  className="absolute right-0 top-full z-50 mt-2 w-80 sm:w-96 rounded-2xl border border-slate-200 bg-white p-4 shadow-2xl dark:border-zinc-800 dark:bg-zinc-900 text-xs animate-in fade-in zoom-in-95 duration-100"
                >
                  <div className="flex items-center justify-between border-b border-slate-100 pb-3 dark:border-zinc-800">
                    <div className="flex items-center gap-2">
                      <Bell className="h-4 w-4 text-indigo-600 dark:text-indigo-400" />
                      <h3 className="font-bold text-slate-900 dark:text-white">Notifications</h3>
                      {unreadCount > 0 && (
                        <span className="rounded-full bg-indigo-50 px-2 py-0.5 text-[10px] font-semibold text-indigo-700 dark:bg-indigo-950 dark:text-indigo-300">
                          {unreadCount} unread
                        </span>
                      )}
                    </div>
                    {unreadCount > 0 && (
                      <button
                        type="button"
                        onClick={() => markAllReadMutation.mutate()}
                        className="text-[11px] font-medium text-indigo-600 hover:underline dark:text-indigo-400 cursor-pointer"
                      >
                        Mark all as read
                      </button>
                    )}
                  </div>

                  <div className="mt-2 max-h-72 overflow-y-auto divide-y divide-slate-100 dark:divide-zinc-800">
                    {notifications.length === 0 ? (
                      <div className="py-8 text-center text-slate-400 dark:text-zinc-500">
                        <p className="font-medium">No notifications</p>
                        <p className="text-[11px] mt-0.5">You are all caught up on alerts and reviews.</p>
                      </div>
                    ) : (
                      notifications.slice(0, 10).map((n) => (
                        <div
                          key={n.id}
                          className={`p-2.5 transition rounded-lg ${
                            !n.is_read ? "bg-indigo-50/50 dark:bg-indigo-950/20 font-medium" : "hover:bg-slate-50 dark:hover:bg-zinc-800/50"
                          }`}
                        >
                          <div className="flex items-start justify-between gap-2">
                            <span className="text-[10px] uppercase font-bold tracking-wider text-slate-400 dark:text-zinc-500">
                              {n.category}
                            </span>
                            {!n.is_read && (
                              <button
                                type="button"
                                title="Mark read"
                                onClick={() => markReadMutation.mutate(n.id)}
                                className="text-slate-400 hover:text-slate-600 dark:hover:text-zinc-300 cursor-pointer"
                              >
                                <Check size={12} />
                              </button>
                            )}
                          </div>
                          <p className="font-semibold text-slate-900 dark:text-white mt-0.5">{n.title}</p>
                          <p className="text-slate-600 dark:text-zinc-400 text-[11px] mt-0.5 leading-snug">{n.message}</p>
                          {n.action_url && (
                            <Link
                              href={n.action_url}
                              onClick={() => {
                                markReadMutation.mutate(n.id);
                                setNotifsOpen(false);
                              }}
                              className="inline-flex items-center gap-1 text-[11px] font-semibold text-indigo-600 hover:underline dark:text-indigo-400 mt-1.5"
                            >
                              <span>View details</span>
                              <ExternalLink size={10} />
                            </Link>
                          )}
                        </div>
                      ))
                    )}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* User Profile Circle Avatar */}
          {!isLoading && user ? (
            <div
              role="group"
              title={user.full_name || user.email}
              aria-label={user.full_name || user.email}
              className="flex items-center gap-2 rounded-full border border-slate-200/80 bg-slate-50/90 py-0.5 pl-0.5 pr-2.5 dark:border-zinc-800 dark:bg-zinc-900/90 shadow-2xs"
            >
              <ClassyAvatar
                id={user.id || user.email}
                name={user.full_name || user.email}
                size="xs"
                showStatus
                status="online"
              />
              <span className="hidden sm:inline text-xs font-semibold text-slate-800 dark:text-zinc-200 max-w-[130px] truncate">
                {user.full_name || user.email}
              </span>
              <button
                type="button"
                onClick={() => void logout()}
                title="Sign out"
                aria-label="Sign out"
                className="inline-flex items-center text-slate-400 hover:text-slate-800 dark:text-zinc-500 dark:hover:text-zinc-200 ml-0.5 cursor-pointer transition-colors"
              >
                <LogOut className="h-3.5 w-3.5" />
              </button>
            </div>
          ) : (
            <div className="flex items-center gap-1.5 sm:gap-2">
              <Link
                href={
                  authRedirectFrom
                    ? buildAuthRedirectUrl("/login", authRedirectFrom, authRedirectRole)
                    : "/login"
                }
                className="inline-flex h-8 items-center justify-center rounded-lg px-2 sm:px-3 text-xs font-semibold text-slate-700 hover:bg-slate-100 hover:text-slate-900 dark:text-zinc-200 dark:hover:bg-zinc-800 transition-colors"
              >
                Log in
              </Link>
              <Link
                href={
                  authRedirectFrom
                    ? buildAuthRedirectUrl("/signup", authRedirectFrom, authRedirectRole)
                    : "/signup"
                }
                className="inline-flex h-8 items-center justify-center rounded-lg bg-gradient-to-r from-blue-600 to-indigo-600 px-2.5 sm:px-3.5 text-xs font-semibold text-white shadow-sm shadow-blue-500/25 hover:from-blue-700 hover:to-indigo-700 hover:shadow-md transition-all active:scale-[0.98]"
              >
                Get Started
              </Link>
            </div>
          )}

          {/* Theme Customizer Dropdown */}
          {customizerOpen && (
            <div
              role="dialog"
              aria-label="Theme customizer"
              style={{
                backgroundColor: "var(--rsf-card)",
                borderColor: "var(--rsf-border)",
              }}
              className="absolute right-0 top-11 z-50 w-[22rem] max-w-[calc(100vw-2rem)] rounded-xl border p-4 shadow-xl text-xs"
            >
              <div className="flex items-center justify-between border-b border-slate-200 pb-2">
                <span className="font-semibold text-slate-900 dark:text-white">
                  Appearance Settings
                </span>
                <button
                  type="button"
                  onClick={resetTheme}
                  className="text-[11px] font-medium text-indigo-700 dark:text-indigo-400 hover:underline cursor-pointer"
                >
                  Reset
                </button>
              </div>

              <div className="mt-3 space-y-3">
                <div>
                  <span className="block text-[11px] font-medium text-slate-600 dark:text-zinc-400">
                    Appearance Mode
                  </span>
                  <div className="mt-1.5 grid grid-cols-3 gap-1.5">
                    {(["light", "dark", "system"] as ThemeMode[]).map((modeOpt) => (
                      <button
                        key={modeOpt}
                        type="button"
                        onClick={() => updateConfig({ mode: modeOpt })}
                        className={`rounded-md border px-2 py-1 capitalize font-medium cursor-pointer ${
                          config.mode === modeOpt
                            ? "bg-indigo-600 border-indigo-600 text-white"
                            : "border-slate-300 dark:border-zinc-700 bg-white dark:bg-zinc-800 text-slate-700 dark:text-zinc-300 hover:bg-slate-50 dark:hover:bg-zinc-700"
                        }`}
                      >
                        {modeOpt}
                      </button>
                    ))}
                  </div>
                </div>

                <div>
                  <span className="block text-[11px] font-medium text-slate-600 dark:text-zinc-400">
                    Accent Color
                  </span>
                  <div className="mt-1.5 flex flex-wrap items-center gap-2">
                    {ACCENT_PRESETS.map((preset) => {
                      const hex = theme === "dark" ? preset.darkHex : preset.lightHex;
                      const selected = config.accentPreset === preset.key;
                      return (
                        <button
                          key={preset.key}
                          type="button"
                          onClick={() => updateConfig({ accentPreset: preset.key })}
                          aria-label={preset.label}
                          title={preset.label}
                          className={`h-7 w-7 rounded-full border-2 cursor-pointer ${
                            selected
                              ? "ring-2 ring-offset-1 ring-slate-900 dark:ring-white border-white"
                              : "border-slate-300 dark:border-zinc-600"
                          }`}
                          style={{ backgroundColor: hex }}
                        />
                      );
                    })}
                    <label className="ml-1 flex items-center gap-1.5 rounded-md border border-slate-300 dark:border-zinc-700 px-2 py-1 text-[11px] text-slate-700 dark:text-zinc-300 cursor-pointer">
                      <input
                        type="color"
                        aria-label="Custom mono accent color"
                        value={config.customHex}
                        onChange={(e) =>
                          updateConfig({
                            accentPreset: "custom",
                            customHex: e.target.value,
                          })
                        }
                        className="h-4 w-5 cursor-pointer border-0 bg-transparent p-0"
                      />
                      <span>Custom</span>
                    </label>
                  </div>
                </div>

                <div className="space-y-3">
                  <div>
                    <span className="block text-[11px] font-medium text-slate-600 dark:text-zinc-400">
                      Surface Tone
                    </span>
                    <div className="mt-1.5 grid grid-cols-4 gap-1.5">
                      {(["obsidian", "paper", "mist", "sand"] as SurfacePreset[]).map((s) => (
                        <button
                          key={s}
                          type="button"
                          onClick={() => updateConfig({ surface: s })}
                          className={`rounded border px-2 py-1.5 capitalize font-medium cursor-pointer ${
                            config.surface === s
                              ? "bg-indigo-600 border-indigo-600 text-white"
                              : "border-slate-300 dark:border-zinc-700 bg-white dark:bg-zinc-800 text-slate-700 dark:text-zinc-300 hover:bg-slate-50 dark:hover:bg-zinc-700"
                          }`}
                        >
                          {s}
                        </button>
                      ))}
                    </div>
                  </div>
                  <div>
                    <span className="block text-[11px] font-medium text-slate-600 dark:text-zinc-400">
                      Corners
                    </span>
                    <div className="mt-1.5 grid grid-cols-2 gap-2">
                      {(["soft", "crisp"] as CornerStyle[]).map((c) => (
                        <button
                          key={c}
                          type="button"
                          onClick={() => updateConfig({ corners: c })}
                          className={`rounded border px-2 py-1.5 capitalize font-medium cursor-pointer ${
                            config.corners === c
                              ? "bg-indigo-600 border-indigo-600 text-white"
                              : "border-slate-300 dark:border-zinc-700 bg-white dark:bg-zinc-800 text-slate-700 dark:text-zinc-300 hover:bg-slate-50 dark:hover:bg-zinc-700"
                          }`}
                        >
                          {c}
                        </button>
                      ))}
                    </div>
                  </div>
                </div>

                <div className="flex justify-end pt-1">
                  <button
                    type="button"
                    onClick={() => setCustomizerOpen(false)}
                    className="rounded-md border border-slate-300 dark:border-zinc-700 px-3 py-1 font-medium text-slate-700 dark:text-zinc-300 hover:bg-slate-50 dark:hover:bg-zinc-800 cursor-pointer"
                  >
                    Done
                  </button>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

    </header>
  );
}
