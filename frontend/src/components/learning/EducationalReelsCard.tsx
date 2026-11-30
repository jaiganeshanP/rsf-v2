"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import {
  Film,
  Play,
  RotateCcw,
  Eye,
  AlertCircle,
  Sparkles,
  ExternalLink,
  ChevronRight,
} from "lucide-react";
import { api, type PixelEducationalReelOut } from "@/lib/api";
import { EducationalReelsModal } from "./EducationalReelsModal";

const CATEGORIES = [
  "All",
  "Interview",
  "Communication",
  "Career tips",
  "Code tips",
  "Soft skills",
];

interface EducationalReelsCardProps {
  initialCategory?: string;
  title?: string;
  compact?: boolean;
  limit?: number;
}

export function EducationalReelsCard({
  initialCategory = "All",
  title = "Educational Reels & Quick Tips",
  compact = false,
  limit = 24,
}: EducationalReelsCardProps) {
  const [selectedCategory, setSelectedCategory] = useState<string>(initialCategory);
  const [activeReel, setActiveReel] = useState<PixelEducationalReelOut | null>(null);

  const {
    data: reels,
    isLoading,
    isError,
    error,
    refetch,
    isFetching,
  } = useQuery({
    queryKey: ["educational-reels", selectedCategory, limit],
    queryFn: () =>
      api.pixelCourses.getReels(
        selectedCategory === "All" ? undefined : selectedCategory,
        limit,
      ),
    staleTime: 60_000,
  });

  return (
    <div className="w-full bg-slate-900/60 border border-slate-800 rounded-2xl p-6 backdrop-blur-md shadow-lg">
      {/* Header & Category Filter Tabs */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-6">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <span className="p-1.5 rounded-lg bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
              <Film className="w-4 h-4" />
            </span>
            <h2 className="text-lg font-bold text-white">{title}</h2>
            <span className="px-2 py-0.5 rounded-full text-xs font-semibold bg-indigo-500/10 text-indigo-300 border border-indigo-500/20">
              Pixel Courses API
            </span>
          </div>
          <p className="text-xs text-slate-400">
            Bite-sized video lessons and career tips synchronized directly from the Pixel Courses catalog.
          </p>
        </div>

        {/* Category Pills */}
        <div className="flex flex-wrap gap-1.5">
          {CATEGORIES.map((cat) => (
            <button
              key={cat}
              type="button"
              onClick={() => setSelectedCategory(cat)}
              className={`px-3 py-1.5 rounded-xl text-xs font-medium transition-all motion-reduce:transition-none ${
                selectedCategory === cat
                  ? "bg-emerald-600 text-white shadow-md shadow-emerald-900/30 font-semibold"
                  : "bg-slate-800/80 text-slate-400 hover:text-slate-200 hover:bg-slate-800 border border-slate-700/50"
              }`}
            >
              {cat}
            </button>
          ))}
        </div>
      </div>

      {/* Loading Skeleton State */}
      {isLoading && (
        <div className={`grid gap-4 ${compact ? "grid-cols-1 sm:grid-cols-2 md:grid-cols-3" : "grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4"}`}>
          {[...Array(compact ? 3 : 4)].map((_, i) => (
            <div
              key={i}
              className="bg-slate-800/40 border border-slate-800 rounded-xl overflow-hidden animate-pulse motion-reduce:animate-none flex flex-col h-64"
            >
              <div className="w-full h-36 bg-slate-800" />
              <div className="p-3.5 flex-1 flex flex-col justify-between">
                <div>
                  <div className="h-3 w-16 bg-slate-700 rounded mb-2" />
                  <div className="h-4 w-full bg-slate-700 rounded mb-1.5" />
                  <div className="h-4 w-3/4 bg-slate-700 rounded" />
                </div>
                <div className="h-3 w-20 bg-slate-800 rounded" />
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Error State with Functional Retry */}
      {!isLoading && isError && (
        <div className="flex flex-col items-center justify-center p-8 bg-rose-950/20 border border-rose-800/40 rounded-xl text-center">
          <AlertCircle className="w-8 h-8 text-rose-400 mb-2" />
          <h4 className="text-sm font-semibold text-rose-200 mb-1">
            Failed to Load Educational Reels
          </h4>
          <p className="text-xs text-rose-300/80 mb-4 max-w-md">
            {(error as any)?.message || "The external Pixel Courses API could not be reached. Check your connection or try again."}
          </p>
          <button
            type="button"
            onClick={() => refetch()}
            disabled={isFetching}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-semibold bg-rose-900/60 hover:bg-rose-900 text-rose-100 border border-rose-700 transition-colors"
          >
            <RotateCcw className={`w-3.5 h-3.5 ${isFetching ? "animate-spin" : ""}`} />
            {isFetching ? "Retrying..." : "Retry Connection"}
          </button>
        </div>
      )}

      {/* Empty State */}
      {!isLoading && !isError && (!reels || reels.length === 0) && (
        <div className="flex flex-col items-center justify-center p-12 bg-slate-800/20 border border-slate-800 rounded-xl text-center">
          <Film className="w-10 h-10 text-slate-600 mb-3" />
          <h4 className="text-sm font-semibold text-slate-300 mb-1">
            No Reels Available for &quot;{selectedCategory}&quot;
          </h4>
          <p className="text-xs text-slate-500 mb-4 max-w-sm">
            There are currently no synchronized video reels in this category from the external catalog.
          </p>
          {selectedCategory !== "All" && (
            <button
              type="button"
              onClick={() => setSelectedCategory("All")}
              className="px-3.5 py-1.5 rounded-xl text-xs font-medium bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700 transition-colors"
            >
              View All Categories
            </button>
          )}
        </div>
      )}

      {/* Responsive Video Cards Grid */}
      {!isLoading && !isError && reels && reels.length > 0 && (
        <div className={`grid gap-4 ${compact ? "grid-cols-1 sm:grid-cols-2 md:grid-cols-3" : "grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4"}`}>
          {reels.map((reel) => {
            const thumbnailUrl = `https://img.youtube.com/vi/${reel.reel_id}/hqdefault.jpg`;
            return (
              <div
                key={reel.id}
                role="button"
                tabIndex={0}
                onClick={() => setActiveReel(reel)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" || e.key === " ") {
                    e.preventDefault();
                    setActiveReel(reel);
                  }
                }}
                className="group relative flex flex-col bg-slate-800/40 hover:bg-slate-800/70 border border-slate-800/80 hover:border-slate-700 rounded-xl overflow-hidden cursor-pointer transition-all duration-200 motion-reduce:transition-none hover:shadow-xl hover:shadow-slate-950/40 text-left"
              >
                {/* Thumbnail Container with Play Overlay */}
                <div className="relative w-full h-40 bg-slate-950 overflow-hidden">
                  <img
                    src={thumbnailUrl}
                    alt={reel.description || reel.category}
                    className="w-full h-full object-cover transition-transform duration-300 group-hover:scale-105 motion-reduce:transform-none"
                    onError={(e) => {
                      // Fallback gradient if thumbnail 404s
                      (e.target as HTMLElement).style.display = "none";
                    }}
                  />
                  <div className="absolute inset-0 bg-gradient-to-t from-slate-950/80 via-black/20 to-transparent" />

                  {/* Play Button Icon */}
                  <div className="absolute inset-0 flex items-center justify-center">
                    <span className="w-10 h-10 rounded-full bg-emerald-600/90 group-hover:bg-emerald-500 text-white flex items-center justify-center shadow-lg transition-transform group-hover:scale-110 motion-reduce:transform-none">
                      <Play className="w-4 h-4 fill-white ml-0.5" />
                    </span>
                  </div>

                  {/* Category Badge */}
                  <div className="absolute top-2.5 left-2.5">
                    <span className="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-slate-900/80 backdrop-blur-md text-emerald-300 border border-emerald-500/30">
                      {reel.category}
                    </span>
                  </div>

                  {/* View Count */}
                  {reel.view_count && (
                    <div className="absolute bottom-2.5 right-2.5">
                      <span className="flex items-center gap-1 px-1.5 py-0.5 rounded text-[10px] font-medium bg-black/70 text-slate-300">
                        <Eye className="w-3 h-3 text-slate-400" />
                        {reel.view_count > 1000 ? `${(reel.view_count / 1000).toFixed(1)}k` : reel.view_count}
                      </span>
                    </div>
                  )}
                </div>

                {/* Content Details */}
                <div className="p-3.5 flex-1 flex flex-col justify-between">
                  <h4 className="text-xs font-semibold text-slate-200 line-clamp-2 group-hover:text-emerald-300 transition-colors mb-2">
                    {reel.description || `${reel.category} Quick Tip`}
                  </h4>

                  <div className="flex items-center justify-between text-[11px] text-slate-400 pt-2 border-t border-slate-800/60">
                    <span>Short Video</span>
                    <span className="flex items-center gap-0.5 text-emerald-400 font-medium group-hover:translate-x-0.5 transition-transform motion-reduce:transform-none">
                      Watch <ChevronRight className="w-3 h-3" />
                    </span>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* Modal Player */}
      <EducationalReelsModal reel={activeReel} onClose={() => setActiveReel(null)} />
    </div>
  );
}
