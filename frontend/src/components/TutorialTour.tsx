"use client";

import React, { useEffect, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import {
  ChevronLeft,
  ChevronRight,
  Compass,
  X,
  Sparkles,
  CheckCircle2,
} from "lucide-react";
import { useTour } from "@/lib/tour-context";

interface TargetRect {
  top: number;
  left: number;
  width: number;
  height: number;
}

export function TutorialTour() {
  const {
    isOpen,
    currentStepIndex,
    currentStep,
    totalSteps,
    nextStep,
    prevStep,
    skipTour,
    goToStep,
  } = useTour();

  const [targetRect, setTargetRect] = useState<TargetRect | null>(null);

  // Measure and track target element
  useEffect(() => {
    if (!isOpen) {
      setTargetRect(null);
      return;
    }

    const updateRect = () => {
      if (!currentStep.targetId) {
        setTargetRect(null);
        return;
      }

      const el = document.getElementById(currentStep.targetId);
      if (el) {
        // Scroll into view smoothly
        el.scrollIntoView({ behavior: "smooth", block: "nearest", inline: "nearest" });
        const rect = el.getBoundingClientRect();
        setTargetRect({
          top: rect.top,
          left: rect.left,
          width: rect.width,
          height: rect.height,
        });
      } else {
        setTargetRect(null);
      }
    };

    updateRect();
    const handleResize = () => updateRect();
    const handleScroll = () => updateRect();

    window.addEventListener("resize", handleResize);
    window.addEventListener("scroll", handleScroll, { passive: true });

    // Slight delay to allow smooth scrolling / DOM updates
    const timer = setTimeout(updateRect, 150);

    return () => {
      window.removeEventListener("resize", handleResize);
      window.removeEventListener("scroll", handleScroll);
      clearTimeout(timer);
    };
  }, [isOpen, currentStep, currentStepIndex]);

  if (!isOpen) return null;

  const isLast = currentStepIndex === totalSteps - 1;

  // Determine popover positioning:
  // If target element is measured, position below or above depending on viewport space
  let popoverStyle: React.CSSProperties = {
    position: "fixed",
    zIndex: 9999,
  };

  const pad = 12;
  const popoverWidth = 420;
  const winW = typeof window !== "undefined" ? window.innerWidth : 1024;
  const winH = typeof window !== "undefined" ? window.innerHeight : 768;

  if (targetRect) {
    // If element is in upper half of viewport, position popover below target
    const spaceBelow = winH - (targetRect.top + targetRect.height);
    const spaceAbove = targetRect.top;

    let topPos: number;
    if (spaceBelow >= 260 || spaceBelow > spaceAbove) {
      topPos = Math.min(targetRect.top + targetRect.height + pad, winH - 300);
    } else {
      topPos = Math.max(pad, targetRect.top - 270);
    }

    let leftPos = targetRect.left;
    if (leftPos + popoverWidth > winW - pad) {
      leftPos = Math.max(pad, winW - popoverWidth - pad);
    }

    popoverStyle = {
      ...popoverStyle,
      top: `${Math.max(pad, topPos)}px`,
      left: `${Math.max(pad, leftPos)}px`,
      maxWidth: `calc(100vw - 24px)`,
      width: `${popoverWidth}px`,
    };
  } else {
    // Center in viewport if target element is not found
    popoverStyle = {
      ...popoverStyle,
      top: "50%",
      left: "50%",
      transform: "translate(-50%, -50%)",
      maxWidth: `calc(100vw - 24px)`,
      width: `${popoverWidth}px`,
    };
  }

  return (
    <AnimatePresence>
      <div className="fixed inset-0 z-[9990] overflow-hidden">
        {/* Semi-transparent Backdrop */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          className="fixed inset-0 bg-slate-950/60 backdrop-blur-[2px] transition-opacity"
          onClick={skipTour}
        />

        {/* Highlight Spotlight around target element */}
        {targetRect && (
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{
              opacity: 1,
              scale: 1,
              top: targetRect.top - 6,
              left: targetRect.left - 6,
              width: targetRect.width + 12,
              height: targetRect.height + 12,
            }}
            transition={{ type: "spring", damping: 25, stiffness: 300 }}
            className="pointer-events-none fixed z-[9995] rounded-xl border-2 border-emerald-500 bg-emerald-400/10 shadow-[0_0_0_9999px_rgba(15,23,42,0.65),0_0_24px_rgba(16,185,129,0.45)] ring-4 ring-emerald-500/20"
          />
        )}

        {/* Popover Card */}
        <motion.div
          role="dialog"
          aria-label={`Tutorial Tour: ${currentStep.title}`}
          aria-modal="true"
          style={popoverStyle}
          initial={{ opacity: 0, y: 8, scale: 0.96 }}
          animate={{ opacity: 1, y: 0, scale: 1 }}
          exit={{ opacity: 0, y: 8, scale: 0.96 }}
          transition={{ duration: 0.18 }}
          className="rounded-2xl border border-slate-200/90 bg-white p-5 shadow-2xl ring-1 ring-black/5 dark:border-slate-800 dark:bg-slate-900"
        >
          {/* Header */}
          <div className="flex items-start justify-between gap-3">
            <div className="flex items-center gap-2">
              <span className="inline-flex h-6 items-center rounded-full bg-emerald-100 px-2.5 py-0.5 text-[11px] font-bold text-emerald-800 dark:bg-emerald-950/80 dark:text-emerald-300">
                <Compass className="mr-1 h-3 w-3" />
                {currentStep.badge ?? `Step ${currentStepIndex + 1} of ${totalSteps}`}
              </span>
              <span className="text-[11px] font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">
                {currentStep.category}
              </span>
            </div>

            <button
              type="button"
              onClick={skipTour}
              aria-label="Skip tutorial tour"
              className="inline-flex h-7 w-7 items-center justify-center rounded-lg text-slate-400 transition hover:bg-slate-100 hover:text-slate-700 dark:hover:bg-slate-800 dark:hover:text-slate-200"
            >
              <X className="h-4 w-4" />
            </button>
          </div>

          {/* Title & Body */}
          <div className="mt-3">
            <h3 className="text-base font-bold text-slate-900 dark:text-white">
              {currentStep.title}
            </h3>
            <p className="mt-2 text-xs leading-relaxed text-slate-600 dark:text-slate-300">
              {currentStep.description}
            </p>
          </div>

          {/* Step Dots Progress Indicator */}
          <div className="mt-4 flex items-center justify-between border-t border-slate-100 pt-3 dark:border-slate-800">
            <div className="flex items-center gap-1.5" aria-label="Tour progress">
              {Array.from({ length: totalSteps }).map((_, idx) => (
                <button
                  key={idx}
                  type="button"
                  onClick={() => goToStep(idx)}
                  aria-label={`Go to step ${idx + 1}`}
                  className={`h-1.5 rounded-full transition-all ${
                    idx === currentStepIndex
                      ? "w-5 bg-emerald-600 dark:bg-emerald-400"
                      : "w-1.5 bg-slate-200 hover:bg-slate-300 dark:bg-slate-700 dark:hover:bg-slate-600"
                  }`}
                />
              ))}
            </div>

            <div className="flex items-center gap-2 text-xs">
              {/* Skip option */}
              <button
                type="button"
                onClick={skipTour}
                className="font-medium text-slate-500 hover:text-slate-800 dark:text-slate-400 dark:hover:text-slate-200"
              >
                Skip
              </button>

              {/* Prev button */}
              {currentStepIndex > 0 && (
                <button
                  type="button"
                  onClick={prevStep}
                  className="inline-flex items-center gap-1 rounded-lg border border-slate-200 bg-white px-2.5 py-1 font-semibold text-slate-700 shadow-sm transition hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200 dark:hover:bg-slate-700"
                >
                  <ChevronLeft className="h-3.5 w-3.5" />
                  <span>Back</span>
                </button>
              )}

              {/* Next / Finish button */}
              <button
                type="button"
                onClick={nextStep}
                className="inline-flex items-center gap-1 rounded-lg bg-black px-3.5 py-1 font-bold text-white shadow-sm transition hover:bg-neutral-800 dark:bg-emerald-600 dark:hover:bg-emerald-500"
              >
                <span>{isLast ? "Got it!" : "Next"}</span>
                {isLast ? (
                  <CheckCircle2 className="h-3.5 w-3.5" />
                ) : (
                  <ChevronRight className="h-3.5 w-3.5" />
                )}
              </button>
            </div>
          </div>
        </motion.div>
      </div>
    </AnimatePresence>
  );
}

export function TourBannerTrigger() {
  const { startTour, isOpen } = useTour();
  const [dismissed, setDismissed] = useState(true);

  useEffect(() => {
    try {
      const isDone = localStorage.getItem("rsf_tour_dismissed");
      if (!isDone) {
        setDismissed(false);
      }
    } catch {
      // ignore
    }
  }, []);

  const handleDismiss = () => {
    setDismissed(true);
    try {
      localStorage.setItem("rsf_tour_dismissed", "true");
    } catch {
      // ignore
    }
  };

  if (dismissed || isOpen) return null;

  return (
    <div className="relative mb-4 flex flex-wrap items-center justify-between gap-3 rounded-xl border border-emerald-200 bg-gradient-to-r from-emerald-50 via-teal-50 to-white px-4 py-2.5 shadow-sm dark:border-emerald-900/60 dark:from-emerald-950/30 dark:via-teal-950/20 dark:bg-slate-900">
      <div className="flex items-center gap-2.5">
        <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-emerald-600 text-white shadow-sm">
          <Sparkles className="h-4 w-4" />
        </span>
        <div>
          <p className="text-xs font-bold text-slate-900 dark:text-white">
            First time exploring Role Skill Framework?
          </p>
          <p className="text-[11px] text-slate-600 dark:text-slate-400">
            Take a 1-minute guided tour through the features, evidence analytics, and career planning tools.
          </p>
        </div>
      </div>

      <div className="flex items-center gap-2 text-xs">
        <button
          type="button"
          onClick={handleDismiss}
          className="rounded-lg px-2.5 py-1 font-medium text-slate-500 hover:text-slate-800 dark:text-slate-400 dark:hover:text-slate-200"
        >
          Skip
        </button>
        <button
          type="button"
          onClick={() => {
            setDismissed(true);
            startTour(0);
          }}
          className="inline-flex items-center gap-1.5 rounded-lg bg-emerald-600 px-3 py-1 font-bold text-white shadow-sm transition hover:bg-emerald-700 active:scale-95"
        >
          <Compass className="h-3.5 w-3.5" />
          <span>Start Tour</span>
        </button>
      </div>
    </div>
  );
}

