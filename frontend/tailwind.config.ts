import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: [
          "Inter",
          "-apple-system",
          "BlinkMacSystemFont",
          "Segoe UI",
          "Roboto",
          "Oxygen",
          "Ubuntu",
          "Cantarell",
          "sans-serif",
        ],
        mono: [
          "JetBrains Mono",
          "ui-monospace",
          "SFMono-Regular",
          "Menlo",
          "Monaco",
          "Consolas",
          "monospace",
        ],
      },
      colors: {
        rsf: {
          bg: "var(--rsf-bg)",
          card: "var(--rsf-card)",
          elevated: "var(--rsf-surface-elevated)",
          overlay: "var(--rsf-surface-overlay)",
          sidebar: "var(--rsf-sidebar)",
          "sidebar-fg": "var(--rsf-sidebar-fg)",
          "sidebar-muted": "var(--rsf-sidebar-muted)",
          muted: "var(--rsf-muted)",
          border: "var(--rsf-border)",
          "border-subtle": "var(--rsf-border-subtle)",
          "border-control": "var(--rsf-border-control)",
          accent: "var(--rsf-accent)",
          "accent-hover": "var(--rsf-accent-hover)",
          "accent-active": "var(--rsf-accent-active)",
          "accent-fg": "var(--rsf-accent-fg)",
          "accent-foreground": "var(--rsf-accent-foreground)",
          "accent-soft": "var(--rsf-accent-soft)",
          "accent-border": "var(--rsf-accent-border)",
          "accent-text": "var(--rsf-accent-text)",
          secondary: "var(--rsf-secondary)",
          "secondary-hover": "var(--rsf-secondary-hover)",
          "secondary-soft": "var(--rsf-secondary-soft)",
          "text-primary": "var(--rsf-text-primary)",
          "text-secondary": "var(--rsf-text-secondary)",
          "text-muted": "var(--rsf-text-muted)",
          success: "var(--rsf-success)",
          "success-surface": "var(--rsf-success-surface)",
          "success-text": "var(--rsf-success-text)",
          warning: "var(--rsf-warning)",
          "warning-surface": "var(--rsf-warning-surface)",
          "warning-text": "var(--rsf-warning-text)",
          danger: "var(--rsf-danger)",
          "danger-surface": "var(--rsf-danger-surface)",
          "danger-text": "var(--rsf-danger-text)",
          info: "var(--rsf-info)",
          "info-surface": "var(--rsf-info-surface)",
          "info-text": "var(--rsf-info-text)",
        },
      },
      borderRadius: {
        card: "var(--rsf-radius-card)",
        control: "var(--rsf-radius-control)",
        pill: "9999px",
      },
      boxShadow: {
        card: "0 2px 10px -2px rgba(48, 41, 37, 0.06), 0 1px 3px 0 rgba(48, 41, 37, 0.04)",
        elevated: "0 8px 24px -4px rgba(48, 41, 37, 0.12), 0 2px 6px -1px rgba(48, 41, 37, 0.08)",
      },
      keyframes: {
        shimmer: {
          "100%": {
            transform: "translateX(100%)",
          },
        },
      },
    },
  },
  plugins: [],
};

export default config;
