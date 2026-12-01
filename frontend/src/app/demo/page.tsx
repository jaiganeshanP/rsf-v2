import type { Metadata } from "next";
import { Bricolage_Grotesque, IBM_Plex_Mono, Manrope } from "next/font/google";
import { CinematicDemo } from "@/components/demo/CinematicDemo";
import "./demo.css";

const display = Bricolage_Grotesque({ subsets: ["latin"], weight: ["500", "700"], variable: "--demo-display" });
const body = Manrope({ subsets: ["latin"], weight: ["400", "500", "600"], variable: "--demo-body" });
const mono = IBM_Plex_Mono({ subsets: ["latin"], weight: ["400", "500"], variable: "--demo-mono" });

export const metadata: Metadata = {
  title: "RSF | Role Skill Framework",
  description: "Explore RSF, the Role Skill Framework, with live role maps, skill gaps and sample learning roadmaps.",
};

export default function DemoPage() {
  return <CinematicDemo fonts={`${display.variable} ${body.variable} ${mono.variable}`} />;
}
