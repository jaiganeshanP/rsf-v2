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
      colors: {
        rsf: {
          bg: "var(--rsf-bg)",
          card: "var(--rsf-card)",
          sidebar: "var(--rsf-sidebar)",
          "sidebar-fg": "var(--rsf-sidebar-fg)",
          "sidebar-muted": "var(--rsf-sidebar-muted)",
          muted: "var(--rsf-muted)",
          border: "var(--rsf-border)",
          accent: "var(--rsf-accent)",
          "accent-hover": "var(--rsf-accent-hover)",
          "accent-fg": "var(--rsf-accent-fg)",
          "accent-soft": "var(--rsf-accent-soft)",
          "accent-border": "var(--rsf-accent-border)",
          "accent-text": "var(--rsf-accent-text)",
          secondary: "var(--rsf-secondary)",
          "secondary-hover": "var(--rsf-secondary-hover)",
          "secondary-soft": "var(--rsf-secondary-soft)",
          "text-primary": "var(--rsf-text-primary)",
          "text-secondary": "var(--rsf-text-secondary)",
        },
      },
      borderRadius: {
        card: "var(--rsf-radius-card)",
        control: "var(--rsf-radius-control)",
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
