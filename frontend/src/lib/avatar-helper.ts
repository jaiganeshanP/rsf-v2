/**
 * Corporate avatar helper for Role Skill Framework.
 * Produces deterministic, elegant monogram gradients and initials (no external portrait images).
 */

const GRADIENT_PALETTES = [
  "from-stone-700 to-stone-900 text-stone-100",
  "from-slate-700 to-slate-900 text-slate-100",
  "from-amber-800 to-stone-900 text-amber-100",
  "from-zinc-700 to-zinc-900 text-zinc-100",
  "from-teal-800 to-stone-900 text-teal-100",
  "from-indigo-800 to-slate-900 text-indigo-100",
];

function hashString(str: string): number {
  let hash = 0;
  for (let i = 0; i < str.length; i++) {
    hash = (hash << 5) - hash + str.charCodeAt(i);
    hash |= 0;
  }
  return Math.abs(hash);
}

/**
 * Returns empty string — external photo portraits are disabled across the platform.
 */
export function getEmployeeAvatarUrl(_identifier?: string | number | null): string {
  return "";
}

export function getAvatarGradient(identifier?: string | number | null): string {
  if (!identifier) return GRADIENT_PALETTES[0];
  const str = String(identifier);
  const idx = hashString(str) % GRADIENT_PALETTES.length;
  return GRADIENT_PALETTES[idx];
}

export function getInitials(name?: string | null): string {
  if (!name) return "RS";
  const clean = name.replace(/@.*/, "").replace(/[^a-zA-Z0-9\s]/g, " ").trim();
  const parts = clean.split(/\s+/).filter(Boolean);
  if (parts.length === 0) return "RS";
  if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
  return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
}
