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
  empty: "bg-[var(--rsf-border)]",
  weak: "bg-[var(--rsf-danger)]",
  fair: "bg-[var(--rsf-warning)]",
  good: "bg-[var(--rsf-info)]",
  strong: "bg-[var(--rsf-success)]",
};

const DEFAULT_TEXT_COLORS: Record<StrengthLevel, string> = {
  empty: "text-[var(--rsf-text-muted)]",
  weak: "text-[var(--rsf-danger-text)]",
  fair: "text-[var(--rsf-warning-text)]",
  good: "text-[var(--rsf-info-text)]",
  strong: "text-[var(--rsf-success-text)]",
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
          className="block text-xs font-semibold text-[var(--rsf-text-primary)]"
        >
          {label}
        </label>
      )}

      <div className="relative flex items-center">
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
            "h-10 w-full rounded-[10px] border border-[var(--rsf-border)] bg-white/80 dark:bg-[var(--rsf-muted)] px-3.5 text-sm text-[var(--rsf-text-primary)] placeholder:text-[var(--rsf-text-muted)]/75 shadow-[inset_0_1px_2px_rgba(48,41,37,0.03)] transition-all duration-200 hover:border-[var(--rsf-accent-border)] focus:bg-white/95 dark:focus:bg-[var(--rsf-surface-elevated)] focus:border-[var(--rsf-accent-hover)] focus:outline-none focus:ring-[3px] focus:ring-[var(--rsf-accent-soft)] disabled:cursor-not-allowed disabled:opacity-50",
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
            className="absolute right-2 flex h-7 w-7 items-center justify-center rounded-lg text-[var(--rsf-text-muted)] hover:bg-[var(--rsf-muted)]/70 hover:text-[var(--rsf-text-primary)] transition-colors cursor-pointer"
          >
            {visible ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
          </button>
        )}
      </div>

      {showScore && (
        <div className="space-y-1.5 pt-1">
          <div className="flex items-center gap-1.5" aria-hidden="true">
            {[1, 2, 3, 4].map((seg) => (
              <div
                key={seg}
                className={cn(
                  "h-1.5 flex-1 rounded-full transition-all duration-300",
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
                    "inline-flex items-center gap-0.5 transition-colors",
                    chk.met
                      ? "text-[var(--rsf-success-text)]"
                      : "text-[var(--rsf-text-muted)]"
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

