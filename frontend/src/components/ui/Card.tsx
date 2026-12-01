"use client";

import React, { forwardRef, useId, useState, type HTMLAttributes, type ReactNode } from "react";
import { ChevronDown } from "lucide-react";
import { cn } from "@/components/lib/utils";

export type CardDensity = "compact" | "comfortable" | "spacious";

const DENSITY_PADDING: Record<CardDensity, string> = {
  compact: "p-3.5",
  comfortable: "p-5",
  spacious: "p-6",
};

export interface CardProps extends HTMLAttributes<HTMLDivElement> {
  elevated?: boolean;
  interactive?: boolean;
  density?: CardDensity;
  adaptive?: boolean;
}

export const Card = forwardRef<HTMLDivElement, CardProps>(
  (
    {
      className,
      elevated = false,
      interactive = false,
      density = "comfortable",
      adaptive = false,
      children,
      ...props
    },
    ref
  ) => {
    return (
      <div
        ref={ref}
        className={cn(
          "rounded-2xl border border-[var(--rsf-border)]/90 transition-all duration-200 ease-out",
          DENSITY_PADDING[density],
          elevated
            ? "bg-[var(--rsf-surface-elevated)] shadow-elevated"
            : "bg-[var(--rsf-card)] shadow-[0_2px_10px_-4px_rgba(48,41,37,0.06)]",
          interactive && "rsf-card-lift cursor-pointer",
          adaptive && "flex flex-col min-w-0 flex-1",
          className
        )}
        {...props}
      >
        {children}
      </div>
    );
  }
);
Card.displayName = "Card";

export interface CollapsibleCardProps extends Omit<HTMLAttributes<HTMLDivElement>, "title"> {
  title: ReactNode;
  subtitle?: ReactNode;
  icon?: ReactNode;
  badge?: ReactNode;
  headerExtra?: ReactNode;
  defaultExpanded?: boolean;
  expanded?: boolean;
  onExpandedChange?: (expanded: boolean) => void;
  density?: CardDensity;
  elevated?: boolean;
  interactive?: boolean;
  as?: "div" | "section" | "article";
  contentClassName?: string;
}

/**
 * Interactive, collapsible card that adapts cleanly across layouts and screen sizes.
 */
export function CollapsibleCard({
  title,
  subtitle,
  icon,
  badge,
  headerExtra,
  defaultExpanded = true,
  expanded: controlledExpanded,
  onExpandedChange,
  density = "comfortable",
  elevated = false,
  interactive = true,
  as: Component = "section",
  className,
  contentClassName,
  children,
  ...props
}: CollapsibleCardProps) {
  const [uncontrolledExpanded, setUncontrolledExpanded] = useState(defaultExpanded);
  const isControlled = controlledExpanded !== undefined;
  const isExpanded = isControlled ? controlledExpanded : uncontrolledExpanded;
  const panelId = useId();

  const toggle = () => {
    const next = !isExpanded;
    if (!isControlled) setUncontrolledExpanded(next);
    onExpandedChange?.(next);
  };

  return (
    <Component
      className={cn(
        "rounded-2xl border border-[var(--rsf-border)]/90 transition-all duration-200 ease-out",
        DENSITY_PADDING[density],
        elevated
          ? "bg-[var(--rsf-surface-elevated)] shadow-elevated"
          : "bg-[var(--rsf-card)] shadow-[0_2px_10px_-4px_rgba(48,41,37,0.06)]",
        interactive && "hover:border-[var(--rsf-accent-border)] hover:shadow-[0_10px_24px_-8px_rgba(48,41,37,0.12)]",
        className
      )}
      {...props}
    >
      <div className="flex flex-wrap items-center justify-between gap-3">
        <button
          type="button"
          onClick={toggle}
          aria-expanded={isExpanded}
          aria-controls={panelId}
          className="group flex min-w-0 flex-1 items-center gap-3 text-left focus:outline-none focus-visible:ring-2 focus-visible:ring-[var(--rsf-accent)] rounded-xl -m-1 p-1 cursor-pointer"
        >
          {icon && (
            <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-[var(--rsf-accent-soft)] text-[var(--rsf-accent-text)] transition-transform duration-200 group-hover:scale-105 motion-reduce:transform-none">
              {icon}
            </span>
          )}
          <div className="min-w-0 flex-1">
            <div className="flex flex-wrap items-center gap-2">
              <span className="text-sm sm:text-base font-bold text-[var(--rsf-text-primary)] tracking-tight group-hover:text-[var(--rsf-accent-text)] transition-colors">
                {title}
              </span>
              {badge}
            </div>
            {subtitle && (
              <p className="mt-0.5 text-xs text-[var(--rsf-text-secondary)] leading-snug line-clamp-2">
                {subtitle}
              </p>
            )}
          </div>
          <span
            aria-hidden="true"
            className={cn(
              "flex h-7 w-7 shrink-0 items-center justify-center rounded-lg border border-[var(--rsf-border)]/80 bg-[var(--rsf-muted)]/60 text-[var(--rsf-text-secondary)] transition-transform duration-200 motion-reduce:transition-none group-hover:border-[var(--rsf-accent-border)] group-hover:text-[var(--rsf-text-primary)]",
              isExpanded && "rotate-180"
            )}
          >
            <ChevronDown className="h-4 w-4" />
          </span>
        </button>

        {headerExtra && (
          <div className="flex flex-wrap items-center gap-2 shrink-0">{headerExtra}</div>
        )}
      </div>

      <div
        id={panelId}
        className={cn(
          "grid transition-[grid-template-rows,opacity] duration-200 ease-out motion-reduce:transition-none",
          isExpanded ? "grid-rows-[1fr] opacity-100" : "grid-rows-[0fr] opacity-0 pointer-events-none"
        )}
      >
        <div className="overflow-hidden">
          <div className={cn("pt-4", contentClassName)}>{children}</div>
        </div>
      </div>
    </Component>
  );
}

export interface FlexibleCardGridProps extends HTMLAttributes<HTMLDivElement> {
  minCardWidth?: "xs" | "sm" | "md" | "lg";
  layout?: "grid" | "flex";
}

const MIN_WIDTH_CLASSES: Record<NonNullable<FlexibleCardGridProps["minCardWidth"]>, string> = {
  xs: "grid-cols-[repeat(auto-fit,minmax(min(100%,11rem),1fr))]",
  sm: "grid-cols-[repeat(auto-fit,minmax(min(100%,15rem),1fr))]",
  md: "grid-cols-[repeat(auto-fit,minmax(min(100%,19rem),1fr))]",
  lg: "grid-cols-[repeat(auto-fit,minmax(min(100%,24rem),1fr))]",
};

/**
 * Fluid card container that wraps or auto-fits cards smoothly across viewport widths.
 */
export function FlexibleCardGrid({
  minCardWidth = "sm",
  layout = "grid",
  className,
  children,
  ...props
}: FlexibleCardGridProps) {
  return (
    <div
      className={cn(
        layout === "flex"
          ? "flex flex-wrap items-stretch gap-4 [&>*]:min-w-[min(100%,16rem)] [&>*]:flex-1"
          : cn("grid gap-4", MIN_WIDTH_CLASSES[minCardWidth]),
        className
      )}
      {...props}
    >
      {children}
    </div>
  );
}

export function CardHeader({
  className,
  children,
  ...props
}: HTMLAttributes<HTMLDivElement>) {
  return (
    <div className={cn("mb-4 flex flex-col space-y-1.5", className)} {...props}>
      {children}
    </div>
  );
}

export function CardTitle({
  className,
  children,
  ...props
}: HTMLAttributes<HTMLHeadingElement>) {
  return (
    <h3
      className={cn("text-base font-bold text-[var(--rsf-text-primary)] tracking-tight", className)}
      {...props}
    >
      {children}
    </h3>
  );
}

export function CardDescription({
  className,
  children,
  ...props
}: HTMLAttributes<HTMLParagraphElement>) {
  return (
    <p className={cn("text-xs text-[var(--rsf-text-secondary)] leading-normal", className)} {...props}>
      {children}
    </p>
  );
}

export function CardContent({
  className,
  children,
  ...props
}: HTMLAttributes<HTMLDivElement>) {
  return (
    <div className={cn("space-y-4", className)} {...props}>
      {children}
    </div>
  );
}

export function CardFooter({
  className,
  children,
  ...props
}: HTMLAttributes<HTMLDivElement>) {
  return (
    <div className={cn("mt-4 flex items-center justify-between pt-3 border-t border-[var(--rsf-border)]/60", className)} {...props}>
      {children}
    </div>
  );
}
