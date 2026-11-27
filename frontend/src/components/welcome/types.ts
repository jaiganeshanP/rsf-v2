import type { LucideIcon } from "lucide-react";

export type PersonaKey =
  | "super_admin"
  | "org_admin"
  | "hr_admin"
  | "dept_head"
  | "manager"
  | "employee"
  | "fresher"
  | "expert"
  | "executive";

export interface PersonaConfig {
  key: PersonaKey;
  label: string;
  roleBadge: string;
  subtitle: string;
  description: string;
  accentColor: string;
  secondaryAccent: string;
  iconName: string;
}

export interface PersonaMetric {
  id: string;
  label: string;
  value: string | number;
  subtext: string;
  trend?: {
    value: string;
    isPositive?: boolean;
    neutral?: boolean;
  };
  icon: LucideIcon;
  route?: string;
  tooltip?: string;
}

export interface PersonaQuickAction {
  id: string;
  title: string;
  description: string;
  href: string;
  icon: LucideIcon;
  badge?: string;
  primary?: boolean;
  ctaText?: string;
}

export interface FresherMilestone {
  id: string;
  dayRange: string;
  title: string;
  description: string;
  status: "completed" | "in_progress" | "upcoming";
  route: string;
  actionText: string;
}

export interface HeroDataPoint {
  category: string;
  [key: string]: string | number;
}

export interface PersonaHeroConfig {
  title: string;
  badge: string;
  subtitle: string;
  chartType: "bar" | "area" | "radar" | "matrix";
  data: HeroDataPoint[];
  series: Array<{
    dataKey: string;
    name: string;
    color: string;
  }>;
  explanation: string;
  scaleExplanation: string;
  isVerified: boolean;
  filterOptions?: Array<{ id: string; label: string }>;
  nextAction: {
    label: string;
    href: string;
  };
}

export interface SupportingChartConfig {
  title: string;
  subtitle: string;
  type: "bar" | "area" | "pie";
  data: Array<{ name: string; value: number; [key: string]: any }>;
  series?: Array<{ dataKey: string; name: string; color: string }>;
  explanation: string;
  drillDownHref?: string;
  drillDownLabel?: string;
}

export interface PersonaSupportingChartsConfig {
  chartA: SupportingChartConfig;
  chartB: SupportingChartConfig;
}

export interface PersonaAIInsightItem {
  id: string;
  title: string;
  narrative: string;
  type: "verified" | "ai_assisted" | "governance";
  confidencePct: number;
  dataPointsCount?: number;
  actionLabel: string;
  actionHref: string;
}

export interface PersonaDrilldownItem {
  id: string;
  title: string;
  description: string;
  statValue: string;
  statLabel: string;
  href: string;
  icon: LucideIcon;
  badge?: string;
  badgeVariant?: "success" | "warning" | "info" | "neutral";
}
