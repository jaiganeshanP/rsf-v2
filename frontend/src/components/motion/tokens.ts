/**
 * Centralized RSF Motion & Animation Tokens
 * Strict adherence to WCAG 2.1 AA and prefers-reduced-motion accessibility.
 */

export const MOTION_DURATIONS = {
  instant: 0,
  fast: 0.15,      // 150ms: micro-interactions, button clicks, tab indicators
  normal: 0.25,    // 250ms: card reveals, dropdowns, modal entrances
  slow: 0.4,       // 400ms: page transitions, complex metric sweeps
  deliberate: 0.7, // 700ms: success checkmark draws, achievement celebrations
  pulse: 1.8,      // 1.8s: breathing orb, continuous ambient pulses
} as const;

export const MOTION_EASINGS = {
  // Smooth decelerating cubic-bezier for natural UI entrances
  easeOutCubic: [0.215, 0.61, 0.355, 1],
  // Standard acceleration/deceleration
  easeInOutCubic: [0.645, 0.045, 0.355, 1],
  // Subtle overshoot spring for badges and success milestones
  springSnappy: { type: "spring", stiffness: 400, damping: 28 },
  springGentle: { type: "spring", stiffness: 260, damping: 20 },
} as const;

export const MOTION_STAGGERS = {
  tight: 0.03, // 30ms between list items
  normal: 0.06, // 60ms between cards/grid items
  relaxed: 0.1, // 100ms between major dashboard sections
} as const;

export const MOTION_VARIANTS = {
  fadeIn: {
    hidden: { opacity: 0 },
    visible: { opacity: 1, transition: { duration: MOTION_DURATIONS.normal, ease: MOTION_EASINGS.easeOutCubic } },
  },
  fadeSlideUp: {
    hidden: { opacity: 0, y: 8 },
    visible: { opacity: 1, y: 0, transition: { duration: MOTION_DURATIONS.normal, ease: MOTION_EASINGS.easeOutCubic } },
  },
  scaleUp: {
    hidden: { opacity: 0, scale: 0.96 },
    visible: { opacity: 1, scale: 1, transition: { duration: MOTION_DURATIONS.normal, ease: MOTION_EASINGS.easeOutCubic } },
  },
  cardLift: {
    initial: { y: 0, boxShadow: "0 1px 3px rgba(48, 41, 37, 0.05)" },
    hover: { y: -2, boxShadow: "0 8px 20px -4px rgba(48, 41, 37, 0.12)" },
    tap: { y: 0, scale: 0.985 },
  },
} as const;
