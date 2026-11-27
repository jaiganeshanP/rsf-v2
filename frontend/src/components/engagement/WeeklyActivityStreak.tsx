"use client";

import { Flame, Award, Clock, TrendingUp } from "lucide-react";
import { cn } from "@/components/lib/utils";

interface WeeklyActivityStreakProps {
  streakDays?: number;
  weeklyHours?: number;
  completedTasksCount?: number;
  className?: string;
}

const DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];

export function WeeklyActivityStreak({
  streakDays = 5,
  weeklyHours = 6.5,
  completedTasksCount = 8,
  className,
}: WeeklyActivityStreakProps) {
  // Determine which days in the current week are marked active
  const todayIndex = (new Date().getDay() + 6) % 7; // 0=Mon, 6=Sun

  return (
    <div
      className={cn(
        "rounded-2xl border border-[var(--rsf-border)] bg-[var(--rsf-card)] p-5 shadow-sm space-y-4",
        className
      )}
    >
      <div className="flex items-center justify-between border-b border-[var(--rsf-border)]/50 pb-3">
        <div className="flex items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-amber-500/15 text-amber-600 dark:text-amber-400">
            <Flame className="h-5 w-5" />
          </div>
          <div>
            <h4 className="text-xs font-bold uppercase tracking-wider text-[var(--rsf-text-secondary)]">
              Weekly Learning Velocity
            </h4>
            <div className="flex items-baseline gap-1.5">
              <span className="text-lg font-extrabold text-[var(--rsf-text-primary)]">
                {streakDays} Day Streak
              </span>
              <span className="text-xs font-semibold text-emerald-600 dark:text-emerald-400">
                +12% vs last week
              </span>
            </div>
          </div>
        </div>
        <div className="text-right">
          <p className="text-[11px] text-[var(--rsf-text-secondary)]">Milestone Goal</p>
          <p className="text-xs font-bold font-mono text-[var(--rsf-accent-text)]">
            {completedTasksCount}/10 Tasks
          </p>
        </div>
      </div>

      {/* Day Bubbles */}
      <div className="flex items-center justify-between pt-1">
        {DAYS.map((day, idx) => {
          const isPastOrToday = idx <= todayIndex;
          const isActive = isPastOrToday && (idx % 2 === 0 || idx === todayIndex);

          return (
            <div key={day} className="flex flex-col items-center gap-1.5">
              <div
                className={cn(
                  "flex h-8 w-8 items-center justify-center rounded-full text-xs font-bold transition-all",
                  isActive
                    ? "bg-[var(--rsf-accent)] text-[#302925] shadow-xs ring-2 ring-[var(--rsf-accent-hover)]/40"
                    : idx === todayIndex
                    ? "border-2 border-dashed border-[var(--rsf-accent)] text-[var(--rsf-text-primary)]"
                    : "bg-[var(--rsf-muted)] text-[var(--rsf-text-secondary)]/70"
                )}
              >
                {day[0]}
              </div>
              <span className="text-[10px] font-medium text-[var(--rsf-text-secondary)]">
                {day}
              </span>
            </div>
          );
        })}
      </div>

      {/* Bottom Summary Pill */}
      <div className="flex items-center justify-between rounded-xl bg-[var(--rsf-muted)]/60 px-3 py-2 text-xs">
        <div className="flex items-center gap-1.5 text-[var(--rsf-text-secondary)]">
          <Clock className="h-3.5 w-3.5 text-[var(--rsf-accent-text)]" />
          <span>Hours Logged: <strong className="text-[var(--rsf-text-primary)]">{weeklyHours} hrs</strong></span>
        </div>
        <div className="flex items-center gap-1.5 text-[var(--rsf-text-secondary)]">
          <Award className="h-3.5 w-3.5 text-amber-500" />
          <span>Streak Shield Active</span>
        </div>
      </div>
    </div>
  );
}
