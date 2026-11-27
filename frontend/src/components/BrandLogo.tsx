"use client";

import Image from "next/image";
import { cn } from "@/components/lib/utils";

export interface BrandLogoProps {
  /**
   * - "mark": Compact square emblem badge for navbars, sidebars, and icons.
   * - "full": Complete crest artwork with tagline and intelligence badge.
   */
  variant?: "mark" | "full";
  /** Sizing preset for "mark" variant. */
  size?: "xs" | "sm" | "md" | "lg";
  /** Wrap the "full" logo in a warm-ivory crest plaque so text stays crisp in dark mode. */
  plaque?: boolean;
  /** Accessible alternative text; pass "" when inside a link that already sets aria-label. */
  alt?: string;
  className?: string;
  priority?: boolean;
}

const MARK_SIZE_CLASSES: Record<NonNullable<BrandLogoProps["size"]>, string> = {
  xs: "h-7 w-7",
  sm: "h-8 w-8",
  md: "h-10 w-10",
  lg: "h-12 w-12",
};

const MARK_PIXEL_SIZES: Record<NonNullable<BrandLogoProps["size"]>, number> = {
  xs: 28,
  sm: 32,
  md: 40,
  lg: 48,
};

/**
 * Brand logo component supporting both the compact emblem mark and the full brand crest.
 */
export function BrandLogo({
  variant = "mark",
  size = "sm",
  plaque = true,
  alt = "Role Skill Framework",
  className,
  priority = false,
}: BrandLogoProps) {
  if (variant === "full") {
    const img = (
      <Image
        src="/brand/rsf-logo.png"
        alt={alt}
        width={944}
        height={682}
        unoptimized
        priority={priority}
        className="h-auto w-full object-contain select-none"
      />
    );

    if (!plaque) {
      return <div className={cn("inline-flex items-center justify-center", className)}>{img}</div>;
    }

    return (
      <div
        className={cn(
          "inline-flex items-center justify-center rounded-2xl border border-[#D8C9BE]/90 bg-[#FFFDF8] px-4 py-3 shadow-sm dark:border-[#D4A76C]/45 dark:bg-[#FAF4EC]",
          className
        )}
      >
        {img}
      </div>
    );
  }

  const px = MARK_PIXEL_SIZES[size];
  return (
    <span
      className={cn(
        "relative inline-flex shrink-0 items-center justify-center overflow-hidden rounded-lg shadow-sm shadow-[#D4A76C]/25",
        MARK_SIZE_CLASSES[size],
        className
      )}
    >
      <Image
        src="/brand/rsf-mark.png"
        alt={alt}
        width={px}
        height={px}
        unoptimized
        priority={priority}
        className="h-full w-full object-contain select-none"
      />
    </span>
  );
}

