"use client";

import { useEffect } from "react";
import { X, ExternalLink, Play, Eye, Film } from "lucide-react";
import type { PixelEducationalReelOut } from "@/lib/api";

interface EducationalReelsModalProps {
  reel: PixelEducationalReelOut | null;
  onClose: () => void;
}

export function EducationalReelsModal({ reel, onClose }: EducationalReelsModalProps) {
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    if (reel) {
      window.addEventListener("keydown", handleKeyDown);
      document.body.style.overflow = "hidden";
    }
    return () => {
      window.removeEventListener("keydown", handleKeyDown);
      document.body.style.overflow = "unset";
    };
  }, [reel, onClose]);

  if (!reel) return null;

  const embedUrl = `https://www.youtube-nocookie.com/embed/${reel.reel_id}?autoplay=1&rel=0&modestbranding=1`;

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="reel-modal-title"
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 backdrop-blur-sm p-4 transition-opacity motion-reduce:transition-none"
      onClick={onClose}
    >
      <div
        className="relative flex flex-col md:flex-row w-full max-w-4xl max-h-[90vh] bg-slate-900 border border-slate-800 rounded-2xl overflow-hidden shadow-2xl transition-transform motion-reduce:transform-none"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Video Player Container (9:16 Aspect Ratio) */}
        <div className="relative w-full md:w-[400px] h-[480px] md:h-[620px] bg-black flex-shrink-0 flex items-center justify-center">
          <iframe
            src={embedUrl}
            title={reel.description || "Educational Reel"}
            className="w-full h-full border-0"
            allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
            allowFullScreen
          />
        </div>

        {/* Reel Details & Metadata Sidebar */}
        <div className="flex-1 flex flex-col justify-between p-6 bg-slate-900 text-slate-100">
          <div>
            <div className="flex items-center justify-between gap-4 mb-4">
              <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
                <Film className="w-3.5 h-3.5" />
                {reel.category}
              </span>

              <button
                type="button"
                onClick={onClose}
                aria-label="Close modal"
                className="p-2 rounded-xl text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <h3 id="reel-modal-title" className="text-xl font-bold text-white mb-3">
              {reel.description || `${reel.category} Micro-Learning Reel`}
            </h3>

            <div className="flex items-center gap-4 text-sm text-slate-400 mb-6">
              {reel.view_count && (
                <span className="flex items-center gap-1.5">
                  <Eye className="w-4 h-4 text-slate-500" />
                  {reel.view_count.toLocaleString()} views
                </span>
              )}
              {reel.base_language && (
                <span className="px-2 py-0.5 rounded text-xs bg-slate-800 border border-slate-700 text-slate-300">
                  {reel.base_language}
                </span>
              )}
            </div>

            <p className="text-sm text-slate-300 leading-relaxed mb-6">
              This short-form educational reel is synchronized from the Pixel Courses catalog to provide high-velocity, bite-sized skill mastery.
            </p>
          </div>

          <div className="pt-4 border-t border-slate-800 flex items-center justify-between gap-3">
            <a
              href={reel.reel_url}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-medium bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 transition-colors"
            >
              <ExternalLink className="w-4 h-4" />
              Open in YouTube Shorts
            </a>

            <button
              type="button"
              onClick={onClose}
              className="px-5 py-2 rounded-xl text-sm font-semibold bg-emerald-600 hover:bg-emerald-500 text-white transition-colors"
            >
              Done Learning
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
