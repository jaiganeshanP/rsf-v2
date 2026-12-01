"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from "react";

export type ThemeMode = "light" | "dark" | "system";
export type ResolvedTheme = "light" | "dark";
export type AccentPresetKey =
  | "champagne"
  | "royal"
  | "sky"
  | "teal"
  | "charcoal"
  | "cobalt"
  | "slate"
  | "forest"
  | "burgundy"
  | "custom";
export type SurfacePreset = "obsidian" | "paper" | "mist" | "sand";
export type CornerStyle = "soft" | "crisp";

export interface ThemeConfig {
  mode: ThemeMode;
  accentPreset: AccentPresetKey;
  customHex: string;
  surface: SurfacePreset;
  corners: CornerStyle;
}

export const ACCENT_PRESETS: ReadonlyArray<{
  key: Exclude<AccentPresetKey, "custom">;
  label: string;
  lightHex: string;
  darkHex: string;
}> = [
  { key: "champagne", label: "Champagne Gold", lightHex: "#E6BE8A", darkHex: "#E6BE8A" },
  { key: "royal", label: "Royal Blue", lightHex: "#2563eb", darkHex: "#3b82f6" },
  { key: "cobalt", label: "Indigo Pro", lightHex: "#4f46e5", darkHex: "#6366f1" },
  { key: "sky", label: "Sky Cyan", lightHex: "#0284c7", darkHex: "#38bdf8" },
  { key: "teal", label: "Emerald Teal", lightHex: "#0d9488", darkHex: "#14b8a6" },
  { key: "charcoal", label: "Midnight Carbon", lightHex: "#0f172a", darkHex: "#f8fafc" },
  { key: "slate", label: "Modern Slate", lightHex: "#334155", darkHex: "#94a3b8" },
  { key: "forest", label: "Forest Green", lightHex: "#15803d", darkHex: "#22c55e" },
  { key: "burgundy", label: "Rose Crimson", lightHex: "#e11d48", darkHex: "#f43f5e" },
];

const DEFAULT_CONFIG: ThemeConfig = {
  mode: "light",
  accentPreset: "champagne",
  customHex: "#E6BE8A",
  surface: "mist",
  corners: "soft",
};

interface ThemeContextValue {
  theme: ResolvedTheme;
  config: ThemeConfig;
  toggleTheme: () => void;
  setTheme: (theme: ResolvedTheme) => void;
  updateConfig: (patch: Partial<ThemeConfig>) => void;
  resetTheme: () => void;
}

const THEME_KEY = "rsf_theme";
const CONFIG_KEY = "rsf_theme_config_v4";
const ThemeContext = createContext<ThemeContextValue | null>(null);

function normalizeHex(hex: string): string {
  const cleaned = hex.trim().replace(/^#/, "");
  if (/^[0-9a-fA-F]{6}$/.test(cleaned)) return `#${cleaned.toLowerCase()}`;
  return "#0284c7";
}

function hexToRgb(hex: string): [number, number, number] {
  const clean = normalizeHex(hex).slice(1);
  return [
    parseInt(clean.slice(0, 2), 16),
    parseInt(clean.slice(2, 4), 16),
    parseInt(clean.slice(4, 6), 16),
  ];
}

function shiftHex(hex: string, amount: number): string {
  const [r, g, b] = hexToRgb(hex);
  const clamp = (n: number) => Math.max(0, Math.min(255, Math.round(n)));
  const nr = clamp(r + amount);
  const ng = clamp(g + amount);
  const nb = clamp(b + amount);
  return `#${[nr, ng, nb].map((v) => v.toString(16).padStart(2, "0")).join("")}`;
}

function mixHex(baseHex: string, tintHex: string, weight: number): string {
  const [r1, g1, b1] = hexToRgb(baseHex);
  const [r2, g2, b2] = hexToRgb(tintHex);
  const w = Math.max(0, Math.min(1, weight));
  const mix = (a: number, b: number) => Math.round(a * (1 - w) + b * w);
  return `#${[mix(r1, r2), mix(g1, g2), mix(b1, b2)]
    .map((v) => v.toString(16).padStart(2, "0"))
    .join("")}`;
}

function contrastForeground(hex: string): string {
  const norm = normalizeHex(hex).toLowerCase();
  if (norm === "#e6be8a" || norm === "#d4a76c") return "#302925"; // accessible dark espresso text on champagne gold
  const [r, g, b] = hexToRgb(hex);
  const luminance = (0.299 * r + 0.587 * g + 0.114 * b) / 255;
  return luminance > 0.55 ? "#302925" : "#ffffff";
}

function resolveMode(mode: ThemeMode): ResolvedTheme {
  if (mode === "light" || mode === "dark") return mode;
  if (typeof window !== "undefined" && window.matchMedia("(prefers-color-scheme: dark)").matches) {
    return "dark";
  }
  return "light";
}

function applyThemeToDom(config: ThemeConfig): ResolvedTheme {
  const resolved = resolveMode(config.mode);
  const root = document.documentElement;
  root.classList.toggle("dark", resolved === "dark");

  const preset = ACCENT_PRESETS.find((p) => p.key === config.accentPreset);
  const accentHex =
    config.accentPreset === "custom"
      ? normalizeHex(config.customHex)
      : resolved === "dark"
        ? (preset?.darkHex ?? "#38bdf8")
        : (preset?.lightHex ?? "#0284c7");

  const [r, g, b] = hexToRgb(accentHex);
  const accentFg = contrastForeground(accentHex);
  const accentHover =
    accentFg === "#09090b" ? shiftHex(accentHex, -22) : shiftHex(accentHex, -18);
  const accentSoft =
    resolved === "dark"
      ? `rgba(${r}, ${g}, ${b}, 0.16)`
      : `rgba(${r}, ${g}, ${b}, 0.08)`;
  const accentBorder =
    resolved === "dark"
      ? `rgba(${r}, ${g}, ${b}, 0.35)`
      : `rgba(${r}, ${g}, ${b}, 0.25)`;
  const accentText =
    resolved === "dark"
      ? accentFg === "#09090b"
        ? accentHex
        : shiftHex(accentHex, 70)
      : accentFg === "#09090b"
        ? "#18181b"
        : accentHex;

  const surfaceMap: Record<
    SurfacePreset,
    {
      light: { bg: string; card: string; muted: string; border: string };
      dark: { bg: string; card: string; muted: string; border: string };
    }
  > = {
    obsidian: {
      light: { bg: "#f8fafc", card: "#ffffff", muted: "#f1f5f9", border: "#e2e8f0" },
      dark: { bg: "#09090b", card: "#121215", muted: "#1c1c20", border: "#27272a" },
    },
    paper: {
      light: { bg: "#fafafa", card: "#ffffff", muted: "#f4f4f5", border: "#e4e4e7" },
      dark: { bg: "#0a0a0c", card: "#141418", muted: "#1f1f25", border: "#2e2e38" },
    },
    mist: {
      light: { bg: "#f3f6f7", card: "#ffffff", muted: "#eaf0f3", border: "#cbd6df" },
      dark: { bg: "#070b12", card: "#0e1520", muted: "#121c2b", border: "#283548" },
    },
    sand: {
      light: { bg: "#EAE1D9", card: "#F8F3EE", muted: "#E2D7CE", border: "#D8C9BE" },
      dark: { bg: "#1c1816", card: "#26211e", muted: "#302a26", border: "#423a35" },
    },
  };

  const normalizedSurface =
    (config.surface as string) === "navy" ? "sand" : (config.surface ?? "sand");
  const basePalette = (surfaceMap[normalizedSurface] ?? surfaceMap.sand)[resolved];

  // Adaptively tint surfaces with the chosen accent color (crisp & clean, zero muddiness)
  const isNeutralAccent =
    config.accentPreset === "charcoal" || config.accentPreset === "slate";
  const palette = isNeutralAccent
    ? basePalette
    : resolved === "dark"
      ? {
          bg: mixHex(basePalette.bg, accentHex, 0.04),
          card: mixHex(basePalette.card, accentHex, 0.05),
          muted: mixHex(basePalette.muted, accentHex, 0.07),
          border: mixHex(basePalette.border, accentHex, 0.12),
        }
      : {
          bg: mixHex(basePalette.bg, accentHex, 0.01),
          card: basePalette.card,
          muted: mixHex(basePalette.muted, accentHex, 0.02),
          border: mixHex(basePalette.border, accentHex, 0.04),
        };

  const isDark = resolved === "dark";
  const isMist = normalizedSurface === "mist";

  root.style.setProperty("--rsf-bg", palette.bg);
  root.style.setProperty("--rsf-card", palette.card);
  root.style.setProperty("--rsf-surface-elevated", isMist ? palette.muted : isDark ? "#302a26" : "#EDE4DB");
  root.style.setProperty("--rsf-surface-overlay", isMist ? palette.card : isDark ? "#3a332e" : "#F5EEE8");
  root.style.setProperty("--rsf-muted", palette.muted);
  root.style.setProperty("--rsf-border", palette.border);
  root.style.setProperty("--rsf-border-subtle", isDark ? "rgba(255, 255, 255, 0.08)" : "rgba(216, 201, 190, 0.6)");
  root.style.setProperty("--rsf-border-control", isDark ? "rgba(255, 255, 255, 0.16)" : "#D8C9BE");
  root.style.setProperty("--rsf-border-focus", isDark ? "#E6BE8A" : "#D4A76C");
  root.style.setProperty("--rsf-accent", accentHex);
  root.style.setProperty("--rsf-accent-hover", accentHover);
  root.style.setProperty("--rsf-accent-active", "#C77D57");
  root.style.setProperty("--rsf-accent-fg", accentFg);
  root.style.setProperty("--rsf-accent-foreground", isDark ? "#E6BE8A" : "#8C5E35");
  root.style.setProperty("--rsf-accent-soft", accentSoft);
  root.style.setProperty("--rsf-accent-border", accentBorder);
  root.style.setProperty("--rsf-accent-text", accentText);
  root.style.setProperty("--rsf-secondary", "#C99587");
  root.style.setProperty("--rsf-secondary-hover", "#B88273");
  root.style.setProperty("--rsf-secondary-soft", "rgba(201, 149, 135, 0.18)");
  root.style.setProperty("--rsf-text-primary", isMist ? (isDark ? "#E8EDF4" : "#101C2C") : (isDark ? "#F8F3EE" : "#302925"));
  root.style.setProperty("--rsf-text-secondary", isMist ? (isDark ? "#C3CEDC" : "#35465B") : (isDark ? "#C4B5AA" : "#665851"));
  root.style.setProperty("--rsf-text-muted", isMist ? (isDark ? "#98A6B8" : "#506174") : (isDark ? "#A89A91" : "#8C7E75"));
  root.style.setProperty("--rsf-sidebar", isMist ? "#121C2B" : (isDark ? "#171312" : "#332C2A"));
  root.style.setProperty("--rsf-sidebar-fg", "#EAE1D9");
  root.style.setProperty("--rsf-sidebar-muted", "#A89A91");
  root.style.setProperty("--rsf-success", "#10B981");
  root.style.setProperty("--rsf-success-surface", isDark ? "rgba(16, 185, 129, 0.18)" : "rgba(16, 185, 129, 0.12)");
  root.style.setProperty("--rsf-success-text", isDark ? "#34D399" : "#059669");
  root.style.setProperty("--rsf-warning", "#F59E0B");
  root.style.setProperty("--rsf-warning-surface", isDark ? "rgba(245, 158, 11, 0.18)" : "rgba(245, 158, 11, 0.12)");
  root.style.setProperty("--rsf-warning-text", isDark ? "#FBBF24" : "#D97706");
  root.style.setProperty("--rsf-danger", "#EF4444");
  root.style.setProperty("--rsf-danger-surface", isDark ? "rgba(239, 68, 68, 0.18)" : "rgba(239, 68, 68, 0.12)");
  root.style.setProperty("--rsf-danger-text", isDark ? "#F87171" : "#DC2626");
  root.style.setProperty("--rsf-info", "#0EA5E9");
  root.style.setProperty("--rsf-info-surface", isDark ? "rgba(14, 165, 233, 0.18)" : "rgba(14, 165, 233, 0.12)");
  root.style.setProperty("--rsf-info-text", isDark ? "#38BDF8" : "#0284C7");
  root.style.setProperty(
    "--rsf-radius-card",
    config.corners === "crisp" ? "0.25rem" : "0.875rem",
  );
  root.style.setProperty(
    "--rsf-radius-control",
    config.corners === "crisp" ? "0.25rem" : "0.5rem",
  );

  return resolved;
}

export function ThemeProvider({ children }: { children: ReactNode }) {
  const [config, setConfig] = useState<ThemeConfig>(DEFAULT_CONFIG);
  const [resolved, setResolved] = useState<ResolvedTheme>("light");

  useEffect(() => {
    let initial: ThemeConfig = DEFAULT_CONFIG;
    try {
      const rawCfg = window.localStorage.getItem(CONFIG_KEY);
      if (rawCfg) {
        const parsed = JSON.parse(rawCfg) as Partial<ThemeConfig>;
        initial = { ...DEFAULT_CONFIG, ...parsed };
      } else {
        const legacy = window.localStorage.getItem(THEME_KEY);
        if (legacy === "dark" || legacy === "light") {
          initial = { ...DEFAULT_CONFIG, mode: legacy };
        }
      }
    } catch {
      initial = DEFAULT_CONFIG;
    }
    setConfig(initial);
    setResolved(applyThemeToDom(initial));
  }, []);

  const persistAndApply = useCallback((next: ThemeConfig) => {
    setConfig(next);
    const nextResolved = applyThemeToDom(next);
    setResolved(nextResolved);
    window.localStorage.setItem(CONFIG_KEY, JSON.stringify(next));
    window.localStorage.setItem(THEME_KEY, nextResolved);
  }, []);

  const setTheme = useCallback(
    (nextMode: ResolvedTheme) => {
      persistAndApply({ ...config, mode: nextMode });
    },
    [config, persistAndApply],
  );

  const toggleTheme = useCallback(() => {
    setTheme(resolved === "dark" ? "light" : "dark");
  }, [resolved, setTheme]);

  const updateConfig = useCallback(
    (patch: Partial<ThemeConfig>) => {
      persistAndApply({ ...config, ...patch });
    },
    [config, persistAndApply],
  );

  const resetTheme = useCallback(() => {
    persistAndApply(DEFAULT_CONFIG);
  }, [persistAndApply]);

  return (
    <ThemeContext.Provider
      value={{
        theme: resolved,
        config,
        toggleTheme,
        setTheme,
        updateConfig,
        resetTheme,
      }}
    >
      {children}
    </ThemeContext.Provider>
  );
}

export function useTheme() {
  const ctx = useContext(ThemeContext);
  if (!ctx) {
    throw new Error("useTheme must be used within ThemeProvider");
  }
  return ctx;
}
