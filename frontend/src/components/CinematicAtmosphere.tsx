"use client";

import { useEffect, useRef } from "react";

export function CinematicAtmosphere({ viewport = false }: { viewport?: boolean }) {
  const backdrop = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const element = backdrop.current;
    const target = viewport ? window : element?.parentElement;
    if (!element || !target) return;
    const preference = window.matchMedia("(prefers-reduced-motion: reduce)");

    function move(event: Event) {
      const pointer = event as PointerEvent;
      if (pointer.pointerType !== "mouse" || preference.matches || !element) return;
      const rect = viewport ? null : element.getBoundingClientRect();
      element.style.setProperty("--spot-x", (pointer.clientX - (rect?.left ?? 0)) + "px");
      element.style.setProperty("--spot-y", (pointer.clientY - (rect?.top ?? 0)) + "px");
    }

    function leave() {
      element?.style.removeProperty("--spot-x");
      element?.style.removeProperty("--spot-y");
    }

    target.addEventListener("pointermove", move, { passive: true });
    (viewport ? document.documentElement : target).addEventListener("pointerleave", leave);
    return () => {
      target.removeEventListener("pointermove", move);
      (viewport ? document.documentElement : target).removeEventListener("pointerleave", leave);
    };
  }, [viewport]);

  return (
    <div ref={backdrop} className={viewport ? "rsf-atmosphere rsf-atmosphere-viewport" : "rsf-atmosphere"} aria-hidden="true">
      <div className="rsf-aurora rsf-aurora-teal" />
      <div className="rsf-aurora rsf-aurora-amber" />
      <div className="rsf-spotlight" />
      <div className="rsf-film-grain" />
    </div>
  );
}
