"use client";

import React, { createContext, useContext, useState, type ReactNode } from "react";
import { cn } from "@/components/lib/utils";

interface TabsContextValue {
  activeTab: string;
  setActiveTab: (id: string) => void;
}

const TabsContext = createContext<TabsContextValue | null>(null);

export interface TabsProps {
  defaultValue: string;
  value?: string;
  onValueChange?: (value: string) => void;
  children: ReactNode;
  className?: string;
}

export function Tabs({ defaultValue, value, onValueChange, children, className }: TabsProps) {
  const [internalTab, setInternalTab] = useState(defaultValue);
  const activeTab = value !== undefined ? value : internalTab;

  const handleTabChange = (newTab: string) => {
    if (value === undefined) setInternalTab(newTab);
    onValueChange?.(newTab);
  };

  return (
    <TabsContext.Provider value={{ activeTab, setActiveTab: handleTabChange }}>
      <div className={cn("w-full space-y-4", className)}>{children}</div>
    </TabsContext.Provider>
  );
}

export interface TabListProps {
  children: ReactNode;
  className?: string;
  "aria-label"?: string;
}

export function TabList({ children, className, "aria-label": ariaLabel }: TabListProps) {
  return (
    <div
      role="tablist"
      aria-label={ariaLabel || "Tabs"}
      className={cn(
        "flex items-center gap-1 border-b border-[var(--rsf-border)] p-1 overflow-x-auto no-scrollbar",
        className
      )}
    >
      {children}
    </div>
  );
}

export interface TabTriggerProps {
  value: string;
  children: ReactNode;
  icon?: ReactNode;
  badge?: ReactNode;
  className?: string;
}

export function TabTrigger({ value, children, icon, badge, className }: TabTriggerProps) {
  const ctx = useContext(TabsContext);
  if (!ctx) throw new Error("TabTrigger must be used within Tabs");

  const isSelected = ctx.activeTab === value;

  return (
    <button
      type="button"
      role="tab"
      aria-selected={isSelected}
      onClick={() => ctx.setActiveTab(value)}
      className={cn(
        "inline-flex items-center gap-2 px-3.5 py-2 text-xs font-semibold rounded-control transition-all duration-150 cursor-pointer select-none focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--rsf-accent)]",
        isSelected
          ? "bg-[var(--rsf-accent)] text-[var(--rsf-accent-fg)] shadow-xs font-bold"
          : "text-[var(--rsf-text-secondary)] hover:text-[var(--rsf-text-primary)] hover:bg-[var(--rsf-accent-soft)]",
        className
      )}
    >
      {icon}
      <span>{children}</span>
      {badge}
    </button>
  );
}

export interface TabContentProps {
  value: string;
  children: ReactNode;
  className?: string;
}

export function TabContent({ value, children, className }: TabContentProps) {
  const ctx = useContext(TabsContext);
  if (!ctx) throw new Error("TabContent must be used within Tabs");

  if (ctx.activeTab !== value) return null;

  return (
    <div role="tabpanel" tabIndex={0} className={cn("focus-visible:outline-none", className)}>
      {children}
    </div>
  );
}
