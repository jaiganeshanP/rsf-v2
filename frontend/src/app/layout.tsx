import type { Metadata } from "next";
import type { ReactNode } from "react";
import "./globals.css";
import "./cinematic.css";
import { ApplicationShell } from "@/components/ApplicationShell";
import { Providers } from "./providers";

export const metadata: Metadata = {
  title: "Role Skill Framework | Framework Generator",
  description:
    "Generate standardized, evidence-aware role skill frameworks for freshers and experienced professionals across domains and industries.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className="min-h-screen antialiased overflow-x-hidden">
        <Providers>
          <ApplicationShell>{children}</ApplicationShell>
        </Providers>
      </body>
    </html>
  );
}
