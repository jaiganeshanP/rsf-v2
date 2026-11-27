"use client";

import Link from "next/link";
import {
  AnimatePresence,
  motion,
  MotionValue,
  useMotionValue,
  useSpring,
  useTransform,
} from "framer-motion";
import React, { useEffect, useMemo, useRef, useState } from "react";
import { cn } from "@/components/lib/utils";

function useDockItemSize(
  mouseX: MotionValue<number>,
  baseItemSize: number,
  magnification: number,
  distance: number,
  ref: React.RefObject<HTMLDivElement | null>,
  spring: { mass: number; stiffness: number; damping: number },
) {
  const mouseDistance = useTransform(mouseX, (val) => {
    if (typeof val !== "number" || isNaN(val)) return Infinity;
    const rect = ref.current?.getBoundingClientRect() ?? {
      x: 0,
      width: baseItemSize,
    };
    return val - rect.x - rect.width / 2;
  });

  const targetSize = useTransform(
    mouseDistance,
    [-distance, 0, distance],
    [baseItemSize, magnification, baseItemSize],
  );

  return useSpring(targetSize, spring);
}

export interface DockItemData {
  icon: React.ReactNode;
  label: string;
  onClick?: () => void;
  href?: string;
  active?: boolean;
  badgeCount?: number;
}

interface DockItemProps {
  icon: React.ReactNode;
  label: string;
  onClick?: () => void;
  href?: string;
  active?: boolean;
  mouseX: MotionValue<number>;
  baseItemSize: number;
  magnification: number;
  distance: number;
  spring: { mass: number; stiffness: number; damping: number };
  badgeCount?: number;
  badgeColor?: string;
  itemBackground?: string;
  itemBorderColor?: string;
  borderRadius?: string;
  hideLabels?: boolean;
  labelPosition?: "top" | "bottom";
  labelBackground?: string;
  labelTextColor?: string;
}

function DockItem({
  icon,
  label,
  onClick,
  href,
  active = false,
  mouseX,
  baseItemSize,
  magnification,
  distance,
  spring,
  badgeCount,
  badgeColor = "bg-red-500",
  itemBackground,
  itemBorderColor,
  borderRadius,
  hideLabels = false,
  labelPosition = "top",
  labelBackground,
  labelTextColor,
}: DockItemProps) {
  const ref = useRef<HTMLDivElement>(null);
  const isHovered = useMotionValue(0);
  const size = useDockItemSize(mouseX, baseItemSize, magnification, distance, ref, spring);
  const [showLabel, setShowLabel] = useState(false);

  useEffect(() => {
    const unsubscribe = isHovered.on("change", (value) => setShowLabel(value === 1));
    return () => unsubscribe();
  }, [isHovered]);

  const labelOffsetStyle =
    labelPosition === "bottom"
      ? { top: "calc(100% + 8px)", bottom: "auto" }
      : { bottom: "calc(100% + 8px)", top: "auto" };

  const boxClasses = cn(
    "relative inline-flex items-center justify-center shadow-sm cursor-pointer transition-colors",
    borderRadius ?? "rounded-full",
    active
      ? "border"
      : itemBackground ?? "bg-white text-zinc-800 dark:bg-zinc-800 dark:text-zinc-100",
    !active && itemBorderColor ? `border ${itemBorderColor}` : "",
  );

  const activeStyle: React.CSSProperties | undefined = active
    ? {
        backgroundColor: "var(--rsf-accent)",
        borderColor: "var(--rsf-accent)",
        color: "var(--rsf-accent-fg)",
      }
    : undefined;

  const inner = (
    <>
      <div className="flex items-center justify-center">{icon}</div>

      {badgeCount !== undefined && badgeCount > 0 && (
        <span
          className={cn(
            "absolute -top-1.5 -right-1.5 flex items-center justify-center w-4 h-4 text-[10px] font-bold text-white rounded-full",
            badgeColor,
          )}
        >
          {badgeCount > 99 ? "99+" : badgeCount}
        </span>
      )}

      {!hideLabels && (
        <AnimatePresence>
          {showLabel && (
            <motion.div
              initial={{ opacity: 0, y: labelPosition === "bottom" ? -4 : 4 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: labelPosition === "bottom" ? -4 : 4 }}
              transition={{ duration: 0.16 }}
              className={cn(
                "absolute left-1/2 w-fit whitespace-pre rounded-md border border-slate-700 px-2 py-0.5 text-[11px] font-medium pointer-events-none z-50 shadow-md",
                labelBackground ?? "bg-[#0f172a]",
                labelTextColor ?? "text-white",
              )}
              style={{ x: "-50%", ...labelOffsetStyle }}
              role="tooltip"
            >
              {label}
            </motion.div>
          )}
        </AnimatePresence>
      )}
    </>
  );

  return (
    <motion.div
      ref={ref}
      style={{ width: size, height: size }}
      onHoverStart={() => isHovered.set(1)}
      onHoverEnd={() => isHovered.set(0)}
      onFocus={() => isHovered.set(1)}
      onBlur={() => isHovered.set(0)}
      className="relative flex items-center justify-center"
    >
      {href ? (
        <Link
          href={href}
          aria-label={label}
          aria-current={active ? "page" : undefined}
          title={label}
          onClick={onClick}
          style={activeStyle}
          className={cn(boxClasses, "h-full w-full focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-600")}
        >
          {inner}
        </Link>
      ) : (
        <button
          type="button"
          aria-label={label}
          title={label}
          onClick={onClick}
          style={activeStyle}
          className={cn(boxClasses, "h-full w-full focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-600")}
        >
          {inner}
        </button>
      )}
    </motion.div>
  );
}

export interface DockProps {
  items: DockItemData[];
  className?: string;
  spring?: { mass: number; stiffness: number; damping: number };
  magnification?: number;
  distance?: number;
  panelHeight?: number;
  dockHeight?: number;
  baseItemSize?: number;
  position?: "bottom" | "top";
  gap?: string;
  itemBackground?: string;
  itemBorderColor?: string;
  borderRadius?: string;
  containerBorderRadius?: string;
  containerPadding?: string;
  badgeColor?: string;
  hideLabels?: boolean;
  labelPosition?: "top" | "bottom";
  labelBackground?: string;
  labelTextColor?: string;
  blurBackground?: boolean;
  multiBorder?: boolean;
  showSeparator?: boolean;
  separatorIndex?: number;
}

export default function Dock({
  items,
  className = "",
  spring = { mass: 0.1, stiffness: 150, damping: 12 },
  magnification = 70,
  distance = 200,
  panelHeight = 64,
  dockHeight = 256,
  baseItemSize = 50,
  position = "bottom",
  gap = "gap-4",
  itemBackground,
  itemBorderColor,
  borderRadius,
  containerBorderRadius = "rounded-full",
  containerPadding = "px-4 py-1",
  badgeColor = "bg-red-500",
  hideLabels = false,
  labelPosition = "top",
  labelBackground,
  labelTextColor,
  blurBackground = false,
  multiBorder = true,
  showSeparator = false,
  separatorIndex,
}: DockProps) {
  const mouseX = useMotionValue(Infinity);
  const isHovered = useMotionValue(0);

  const maxHeight = useMemo(
    () => Math.max(dockHeight, magnification + magnification / 2 + 4),
    [magnification, dockHeight],
  );

  const animatedHeight = useSpring(
    useTransform(isHovered, [0, 1], [panelHeight, maxHeight]),
    spring,
  );

  const dockBar = (
    <motion.div
      onMouseMove={({ clientX }) => {
        isHovered.set(1);
        mouseX.set(clientX);
      }}
      onMouseLeave={() => {
        isHovered.set(0);
        mouseX.set(Infinity);
      }}
      className={cn(
        position === "bottom"
          ? "fixed bottom-3 left-1/2 -translate-x-1/2 z-40"
          : "relative",
        "flex items-center justify-center w-fit transition-all duration-300",
        multiBorder
          ? cn("p-1.5 border border-emerald-500/25 bg-emerald-500/10 dark:border-emerald-600/30 dark:bg-emerald-950/20 shadow-sm backdrop-blur-xl", containerBorderRadius)
          : "",
        className,
      )}
      style={{ height: panelHeight }}
      role="toolbar"
      aria-label="Application dock"
    >
      <div
        className={cn(
          "flex items-center w-fit h-full transition-all duration-300",
          gap,
          multiBorder
            ? cn("border border-emerald-600/20 bg-white/95 dark:border-zinc-700/80 dark:bg-zinc-900/95 shadow-sm", containerBorderRadius, containerPadding)
            : blurBackground
              ? cn("bg-white/80 dark:bg-zinc-900/80 backdrop-blur-xl border border-slate-200 shadow-sm", containerBorderRadius, containerPadding)
              : "",
        )}
      >
        {items.map((item, index) => (
          <React.Fragment key={item.label}>
            <DockItem
              icon={item.icon}
              label={item.label}
              onClick={item.onClick}
              href={item.href}
              active={item.active}
              mouseX={mouseX}
              baseItemSize={baseItemSize}
              magnification={magnification}
              distance={distance}
              spring={spring}
              badgeCount={item.badgeCount}
              badgeColor={badgeColor}
              itemBackground={itemBackground}
              itemBorderColor={itemBorderColor}
              borderRadius={borderRadius}
              hideLabels={hideLabels}
              labelPosition={labelPosition}
              labelBackground={labelBackground}
              labelTextColor={labelTextColor}
            />
            {showSeparator && separatorIndex === index && (
              <div className="self-center h-6 w-px bg-slate-300 dark:bg-slate-600 mx-0.5 shrink-0" />
            )}
          </React.Fragment>
        ))}
      </div>
    </motion.div>
  );

  if (position === "top") {
    return dockBar;
  }

  return (
    <motion.div
      style={{ height: animatedHeight }}
      className="mx-2 flex max-w-full items-center justify-center"
    >
      {dockBar}
    </motion.div>
  );
}

export { Dock };

