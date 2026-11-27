"use client";

import React, { useEffect, useId, useMemo, useState } from "react";
import { Check, Eye, EyeOff, X } from "lucide-react";
import { cn } from "@/components/lib/utils";

export type StrengthLevel = "empty" | "weak" | "fair" | "good" | "strong";

export interface PasswordCriteria {
  minLength?: number;
  requireUppercase?: boolean;
  requireLowercase?: boolean;
  requireNumbers?: boolean;
  requireSpecialChars?: boolean;
}

export interface PasswordStrengthIndicatorProps {
  value: string;
  onChange?: (value: string) => void;
  onStrengthChange?: (strength: StrengthLevel) => void;
  className?: string;
  label?: React.ReactNode;
  showScore?: boolean;
  showScoreNumber?: boolean;
  placeholder?: string;
  showVisibilityToggle?: boolean;
  inputProps?: React.InputHTMLAttributes<HTMLInputElement>;
  strengthColors?: Partial<Record<StrengthLevel, string>>;
  strengthLabels?: Partial<Record<StrengthLevel, string>>;
  criteria?: PasswordCriteria;
  strengthScoreMapping?: Record<number, StrengthLevel>;
}

const DEFAULT_COLORS: Record<StrengthLevel, string> = {
  empty: "bg-slate-200 dark:bg-slate-700",
  weak: "bg-red-500",
  fair: "bg-amber-500",
  good: "bg-sky-500",
  strong: "bg-teal-600",
};

const DEFAULT_TEXT_COLORS: Record<StrengthLevel, string> = {
  empty: "text-slate-500",
  weak: "text-red-700 dark:text-red-400",
  fair: "text-amber-700 dark:text-amber-300",
  good: "text-sky-700 dark:text-sky-300",
  strong: "text-teal-700 dark:text-teal-300",
};

const DEFAULT_LABELS: Record<StrengthLevel, string> = {
  empty: "Empty",
  weak: "Weak",
  fair: "Fair",
  good: "Good",
  strong: "Strong",
};

const DEFAULT_SCORE_MAP: Record<number, StrengthLevel> = {
  0: "empty",
  1: "weak",
  2: "fair",
  3: "good",
  4: "strong",
  5: "strong",
};

export function PasswordStrengthIndicator({
  value,
  onChange,
  onStrengthChange,
  className,
  label = "Password",
  showScore = true,
  showScoreNumber = false,
  placeholder = "Enter your password",
  showVisibilityToggle = true,
  inputProps,
  strengthColors,
  strengthLabels,
  criteria,
  strengthScoreMapping,
}: PasswordStrengthIndicatorProps) {
  const generatedId = useId();
  const inputId = inputProps?.id ?? generatedId;
  const [visible, setVisible] = useState(false);

  const minLength = criteria?.minLength ?? 8;
  const reqUpper = criteria?.requireUppercase ?? true;
  const reqLower = criteria?.requireLowercase ?? true;
  const reqNumbers = criteria?.requireNumbers ?? true;
  const reqSpecial = criteria?.requireSpecialChars ?? true;

  const { score, checks, strength } = useMemo(() => {
    if (!value) {
      return {
        score: 0,
        checks: [] as Array<{ label: string; met: boolean }>,
        strength: "empty" as StrengthLevel,
      };
    }

    const list: Array<{ label: string; met: boolean }> = [
      { label: `${minLength}+ chars`, met: value.length >= minLength },
    ];
    if (reqUpper) list.push({ label: "Uppercase", met: /[A-Z]/.test(value) });
    if (reqLower) list.push({ label: "Lowercase", met: /[a-z]/.test(value) });
    if (reqNumbers) list.push({ label: "Number", met: /\d/.test(value) });
    if (reqSpecial) list.push({ label: "Symbol", met: /[^A-Za-z0-9]/.test(value) });

    const metCount = list.filter((c) => c.met).length;
    const normalizedScore =
      list.length === 0 ? 0 : Math.min(4, Math.max(1, Math.round((metCount / list.length) * 4)));
    const mapping = strengthScoreMapping ?? DEFAULT_SCORE_MAP;
    const level: StrengthLevel =
      mapping[normalizedScore] ?? DEFAULT_SCORE_MAP[normalizedScore] ?? "weak";

    return { score: normalizedScore, checks: list, strength: level };
  }, [value, minLength, reqUpper, reqLower, reqNumbers, reqSpecial, strengthScoreMapping]);

  useEffect(() => {
    onStrengthChange?.(strength);
  }, [strength, onStrengthChange]);

  const colors = { ...DEFAULT_COLORS, ...strengthColors };
  const labels = { ...DEFAULT_LABELS, ...strengthLabels };
  const activeSegments =
    strength === "empty"
      ? 0
      : strength === "weak"
        ? 1
        : strength === "fair"
          ? 2
          : strength === "good"
            ? 3
            : 4;

  return (
    <div className={cn("space-y-1.5", className)}>
      {label !== undefined && label !== null && (
        <label
          htmlFor={inputId}
          className="block text-xs font-medium text-slate-700 dark:text-slate-200"
        >
          {label}
        </label>
      )}

      <div className="relative">
        <input
          {...inputProps}
          id={inputId}
          type={visible ? "text" : "password"}
          value={value}
          placeholder={placeholder}
          onChange={(e) => {
            onChange?.(e.target.value);
            inputProps?.onChange?.(e);
          }}
          className={cn(
            "w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 focus:border-indigo-600 focus:outline-none focus:ring-2 focus:ring-indigo-600/20",
            showVisibilityToggle ? "pr-10" : "",
            inputProps?.className
          )}
        />
        {showVisibilityToggle && (
          <button
            type="button"
            onClick={() => setVisible((v) => !v)}
            title={visible ? "Hide password" : "Show password"}
            aria-label={visible ? "Hide field text" : "Toggle field visibility"}
            className="absolute inset-y-0 right-2 flex items-center px-1 text-slate-500 hover:text-slate-800 dark:text-slate-300 dark:hover:text-white"
          >
            {visible ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
          </button>
        )}
      </div>

      {showScore && (
        <div className="space-y-1.5 pt-0.5">
          <div className="flex items-center gap-1.5" aria-hidden="true">
            {[1, 2, 3, 4].map((seg) => (
              <div
                key={seg}
                className={cn(
                  "h-1.5 flex-1 rounded-full transition-colors",
                  seg <= activeSegments ? colors[strength] : colors.empty
                )}
              />
            ))}
          </div>
          <div className="flex items-center justify-between text-[11px]">
            <span className={cn("font-semibold", DEFAULT_TEXT_COLORS[strength])}>
              Strength: {labels[strength]}
              {showScoreNumber ? ` (${score}/4)` : ""}
            </span>
          </div>
          {value.length > 0 && checks.length > 0 && (
            <div className="flex flex-wrap gap-2 text-[10px]">
              {checks.map((chk) => (
                <span
                  key={chk.label}
                  className={cn(
                    "inline-flex items-center gap-0.5",
                    chk.met
                      ? "text-teal-700 dark:text-teal-300"
                      : "text-slate-500 dark:text-slate-400"
                  )}
                >
                  {chk.met ? <Check className="h-3 w-3" /> : <X className="h-3 w-3" />}
                  {chk.label}
                </span>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default PasswordStrengthIndicator;

