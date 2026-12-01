"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { BookOpen, ExternalLink, Star, AlertCircle, ChevronDown } from "lucide-react";
import { api } from "@/lib/api";

interface SkillMappedCoursesViewProps {
  skillId: string;
  skillName: string;
}

export function SkillMappedCoursesView({ skillId, skillName }: SkillMappedCoursesViewProps) {
  const [expandedIds, setExpandedIds] = useState<Record<string | number, boolean>>({});
  const {
    data: courses,
    isLoading,
    isError,
    refetch,
  } = useQuery({
    queryKey: ["pixel-courses-by-skill", skillId],
    queryFn: () => api.pixelCourses.getCoursesBySkill(skillId),
    enabled: Boolean(skillId),
    staleTime: 60_000,
  });

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <span className="p-1.5 rounded-lg bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
            <BookOpen className="w-3.5 h-3.5" />
          </span>
          <h4 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-zinc-300">
            Mapped Pixel Courses & Learning Modules
          </h4>
        </div>
        <span className="text-[11px] font-semibold text-emerald-600 dark:text-emerald-400">
          {courses?.length || 0} Available
        </span>
      </div>

      {isLoading && (
        <div className="space-y-2">
          {[1, 2].map((i) => (
            <div
              key={i}
              className="h-20 bg-slate-100 dark:bg-zinc-800/50 rounded-xl animate-pulse motion-reduce:animate-none"
            />
          ))}
        </div>
      )}

      {!isLoading && isError && (
        <div className="p-4 rounded-xl bg-rose-50 dark:bg-rose-950/20 border border-rose-200 dark:border-rose-900/40 text-xs text-rose-700 dark:text-rose-300 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>Failed to load courses from Pixel API</span>
          </div>
          <button
            type="button"
            onClick={() => refetch()}
            className="px-2 py-1 rounded bg-rose-100 dark:bg-rose-900/60 font-medium hover:bg-rose-200"
          >
            Retry
          </button>
        </div>
      )}

      {!isLoading && !isError && (!courses || courses.length === 0) && (
        <div className="p-4 rounded-xl bg-slate-50 dark:bg-zinc-800/30 border border-slate-100 dark:border-zinc-800 text-xs text-slate-500 dark:text-zinc-400 text-center">
          No external courses currently mapped for {skillName}. Check back after catalog synchronization.
        </div>
      )}

      {!isLoading && !isError && courses && courses.length > 0 && (
        <div className="grid gap-3 grid-cols-[repeat(auto-fit,minmax(min(100%,18rem),1fr))]">
          {courses.map((c) => {
            const isExpanded = Boolean(expandedIds[c.id]);
            return (
              <div
                key={c.id}
                className="rsf-card-lift p-3.5 rounded-xl border border-slate-200/80 bg-white dark:border-zinc-800 dark:bg-zinc-900/80 hover:border-emerald-500/50 transition-all flex flex-col justify-between gap-3 shadow-xs"
              >
                <div className="min-w-0">
                  <div className="flex flex-wrap items-center gap-2 mb-1">
                    <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-emerald-50 text-emerald-700 dark:bg-emerald-950/50 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800">
                      {c.course_source}
                    </span>
                    {c.difficulty_level && (
                      <span className="px-2 py-0.5 rounded text-[10px] font-medium bg-slate-100 text-slate-600 dark:bg-zinc-800 dark:text-zinc-400">
                        {c.difficulty_level}
                      </span>
                    )}
                    {c.average_rating && (
                      <span className="flex items-center gap-1 text-[11px] font-semibold text-amber-500">
                        <Star className="w-3 h-3 fill-amber-400 text-amber-400" />
                        {c.average_rating.toFixed(1)}
                      </span>
                    )}
                  </div>

                  <h5 className="text-xs font-bold text-slate-900 dark:text-zinc-100 line-clamp-2">
                    {c.course_title}
                  </h5>

                  {c.course_description && (
                    <div className="mt-1">
                      <p className={`text-[11px] text-slate-500 dark:text-zinc-400 ${isExpanded ? "" : "line-clamp-2"}`}>
                        {c.course_description}
                      </p>
                      <button
                        type="button"
                        onClick={() => setExpandedIds((prev) => ({ ...prev, [c.id]: !prev[c.id] }))}
                        className="mt-1 inline-flex items-center gap-0.5 text-[10px] font-semibold text-emerald-600 dark:text-emerald-400 hover:underline cursor-pointer"
                      >
                        <span>{isExpanded ? "Show less" : "Read more"}</span>
                        <ChevronDown className={`h-3 w-3 transition-transform ${isExpanded ? "rotate-180" : ""}`} />
                      </button>
                    </div>
                  )}
                </div>

                <a
                  href={c.course_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center justify-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold bg-slate-900 text-white hover:bg-slate-800 dark:bg-emerald-600 dark:hover:bg-emerald-500 transition-colors shrink-0"
                >
                  <span>View Course</span>
                  <ExternalLink className="w-3 h-3" />
                </a>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
