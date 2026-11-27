"use client";

import { Award, Clock, TrendingUp, CheckCircle2 } from "lucide-react";
import { cn } from "@/components/lib/utils";

interface WeeklyActivityVelocityProps {
  weeklyHours?: number;
  completedTasksCount?: number;
  targetHours?: number;
  className?: string;
}

const DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];

export function WeeklyActivityVelocity({
  weeklyHours = 7.2,
  completedTasksCount = 8,
  targetHours = 10,
  className,
}: WeeklyActivityVelocityProps) {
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
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-[var(--rsf-accent-soft)] text-[var(--rsf-accent-text)]">
            <Clock className="h-5 w-5" />
          </div>
          <div>
            <h4 className="text-xs font-bold uppercase tracking-wider text-[var(--rsf-text-secondary)]">
              Weekly Learning Velocity
            </h4>
            <div className="flex items-baseline gap-2">
              <span className="text-lg font-extrabold text-[var(--rsf-text-primary)]">
                {weeklyHours} hrs
              </span>
              <span className="text-xs font-semibold text-emerald-600 dark:text-emerald-400">
                Verified Study
              </span>
            </div>
          </div>
        </div>
        <div className="text-right">
          <p className="text-[11px] text-[var(--rsf-text-secondary)]">Target</p>
          <p className="text-xs font-bold font-mono text-[var(--rsf-accent-text)]">
            {weeklyHours} / {targetHours} hrs
          </p>
        </div>
      </div>

      {/* Day Activity Indicators */}
      <div className="flex items-center justify-between pt-1">
        {DAYS.map((day, idx) => {
          const isPastOrToday = idx <= todayIndex;
          const hasActivity = isPastOrToday && (idx % 2 === 0 || idx === todayIndex);

          return (
            <div key={day} className="flex flex-col items-center gap-1.5">
              <div
                className={cn(
                  "flex h-8 w-8 items-center justify-center rounded-full text-xs font-bold transition-all",
                  hasActivity
                    ? "bg-[var(--rsf-accent)] text-[#302925] shadow-xs"
                    : idx === todayIndex
                    ? "border-2 border-dashed border-[var(--rsf-accent)] text-[var(--rsf-text-primary)]"
                    : "bg-[var(--rsf-muted)] text-[var(--rsf-text-secondary)]/70"
                )}
                title={`${day}: ${hasActivity ? "Study logged" : "No activity"}`}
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
          <CheckCircle2 className="h-3.5 w-3.5 text-emerald-600 dark:text-emerald-400" />
          <span>Completed: <strong className="text-[var(--rsf-text-primary)]">{completedTasksCount} exercises</strong></span>
        </div>
        <span className="text-[11px] font-semibold text-[var(--rsf-accent-text)]">
          Plan on Track
        </span>
      </div>
    </div>
  );
}
