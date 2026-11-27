"use client";

import { getAvatarGradient, getInitials } from "@/lib/avatar-helper";
import { cn } from "@/components/lib/utils";

interface ClassyAvatarProps {
  id?: string | number | null;
  name?: string | null;
  size?: "xs" | "sm" | "md" | "lg" | "xl";
  className?: string;
  showStatus?: boolean;
  status?: "online" | "offline" | "busy";
}

const SIZE_CLASSES = {
  xs: "h-6 w-6 text-[10px] font-bold",
  sm: "h-8 w-8 text-xs font-bold",
  md: "h-10 w-10 text-sm font-bold",
  lg: "h-12 w-12 text-base font-bold",
  xl: "h-16 w-16 text-lg font-bold",
};

const STATUS_SIZE_CLASSES = {
  xs: "h-1.5 w-1.5 ring-1",
  sm: "h-2 w-2 ring-1.5",
  md: "h-2.5 w-2.5 ring-2",
  lg: "h-3 w-3 ring-2",
  xl: "h-3.5 w-3.5 ring-2",
};

export function ClassyAvatar({
  id = "default",
  name = "User",
  size = "md",
  className,
  showStatus = false,
  status = "online",
}: ClassyAvatarProps) {
  const gradient = getAvatarGradient(id || name);
  const initials = getInitials(name);

  return (
    <div className={cn("relative inline-block shrink-0 select-none", className)}>
      <div
        className={cn(
          "relative overflow-hidden rounded-full ring-1 ring-black/10 dark:ring-white/10 shadow-xs flex items-center justify-center bg-gradient-to-tr tracking-wider shadow-inner font-mono",
          SIZE_CLASSES[size],
          gradient
        )}
      >
        <span>{initials}</span>
      </div>

      {showStatus && (
        <span
          className={cn(
            "absolute bottom-0 right-0 rounded-full ring-white dark:ring-zinc-900",
            STATUS_SIZE_CLASSES[size],
            status === "online" && "bg-emerald-500",
            status === "busy" && "bg-amber-500",
            status === "offline" && "bg-slate-400"
          )}
        />
      )}
    </div>
  );
}
