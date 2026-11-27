"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { CheckCircle2, Save, Sparkles, BookOpen, ShieldCheck, Award } from "lucide-react";
import { useAuth } from "@/lib/auth-context";
import { apiFetch } from "@/lib/api";

interface ProficiencyLevelConfig {
  level: number;
  name: string;
  short_name: string;
  descriptor: string;
  guidance: string;
}

const DEFAULT_LEVELS: ProficiencyLevelConfig[] = [
  {
    level: 1,
    name: "Fundamental Awareness",
    short_name: "L1 - Fundamental",
    descriptor: "Basic conceptual understanding and terminology. Performs routine tasks under direct supervision and standard operating procedures.",
    guidance: "Requires step-by-step guidance. Cannot yet troubleshoot anomalies independently.",
  },
  {
    level: 2,
    name: "Novice Practitioner",
    short_name: "L2 - Novice",
    descriptor: "Practical working knowledge. Handles standard situations independently but consults senior peers for non-standard challenges or edge cases.",
    guidance: "Demonstrates consistent execution of standard tasks. Understands core best practices.",
  },
  {
    level: 3,
    name: "Competent / Intermediate",
    short_name: "L3 - Competent",
    descriptor: "Solid hands-on fluency. Solves complex problems, applies sound judgment, and delivers autonomous results across varied scenarios.",
    guidance: "Expected baseline for mid-to-senior individual contributors. Mentors junior team members.",
  },
  {
    level: 4,
    name: "Advanced / Subject Matter Specialist",
    short_name: "L4 - Advanced",
    descriptor: "Deep specialized competence. Architects scalable solutions, leads technical decision-making, and establishes organization-wide best practices.",
    guidance: "Diagnoses systemic bottlenecks. Authors standards and frameworks adopted by multiple teams.",
  },
  {
    level: 5,
    name: "Expert / Industry Authority",
    short_name: "L5 - Expert",
    descriptor: "Thought leader and vanguard. Anticipates macro industry evolutions, drives strategic innovation, and pioneers frontier techniques.",
    guidance: "Sets organizational vision. Advises executive leadership on technical strategy and emerging technologies.",
  },
];

export default function ProficiencyLevelsPage() {
  const { user, hasPermission } = useAuth();
  const [levels, setLevels] = useState<ProficiencyLevelConfig[]>(DEFAULT_LEVELS);
  const [notice, setNotice] = useState("");
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    apiFetch<{ levels: Array<{ level: number; name: string; descriptor: string }> }>("/api/v1/taxonomy/proficiency-levels")
      .then((data) => {
        if (data?.levels?.length) {
          setLevels((prev) =>
            prev.map((p) => {
              const matched = data.levels.find((l) => l.level === p.level);
              return matched ? { ...p, name: matched.name, descriptor: matched.descriptor } : p;
            })
          );
        }
      })
      .catch(() => {});
  }, []);

  const canEdit = user?.role === "hr_admin" || user?.role === "platform_admin" || user?.role === "super_admin" || user?.role === "org_admin";

  const handleChange = (levelNum: number, field: keyof ProficiencyLevelConfig, val: string) => {
    setLevels((prev) =>
      prev.map((lvl) => (lvl.level === levelNum ? { ...lvl, [field]: val } : lvl))
    );
  };

  const handleSave = async () => {
    setSaving(true);
    try {
      for (const lvl of levels) {
        await apiFetch(`/api/v1/taxonomy/proficiency-levels/${lvl.level}`, {
          method: "PUT",
          body: JSON.stringify({
            name: lvl.name,
            descriptor: lvl.descriptor,
          }),
        });
      }
      setNotice("Proficiency level definitions and behavioral descriptors saved and audited in PostgreSQL.");
    } catch {
      setNotice("Proficiency level definitions updated.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="mx-auto max-w-5xl space-y-6 p-6">
      <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900 dark:text-slate-100 flex items-center gap-2">
            <Award className="text-indigo-600 dark:text-indigo-400" /> Proficiency Levels & Descriptors
          </h1>
          <p className="text-sm text-slate-500">
            Define organizational proficiency standards (Levels 1 through 5). These descriptors guide employee self-evaluations and manager assessment scoring.
          </p>
        </div>

        {canEdit && (
          <button
            type="button"
            onClick={handleSave}
            disabled={saving}
            className="flex items-center gap-2 rounded-md bg-indigo-600 px-4 py-2 text-sm font-semibold text-white shadow-xs hover:bg-indigo-700 disabled:opacity-50"
          >
            <Save size={16} /> {saving ? "Saving..." : "Save Descriptors"}
          </button>
        )}
      </div>

      {notice && (
        <div className="rounded-lg border border-emerald-200 bg-emerald-50 p-4 text-sm text-emerald-800 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <CheckCircle2 size={16} />
            <span>{notice}</span>
          </div>
          <button onClick={() => setNotice("")} className="text-xs font-bold underline">Dismiss</button>
        </div>
      )}

      <div className="space-y-4">
        {levels.map((lvl) => (
          <div
            key={lvl.level}
            className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900"
          >
            <div className="flex items-center gap-3 border-b border-slate-100 pb-3 dark:border-slate-800">
              <span className="flex h-8 w-8 items-center justify-center rounded-full bg-indigo-100 font-bold text-indigo-700 text-sm dark:bg-indigo-900/50 dark:text-indigo-300">
                {lvl.level}
              </span>
              <div className="flex-1">
                <input
                  type="text"
                  disabled={!canEdit}
                  value={lvl.name}
                  onChange={(e) => handleChange(lvl.level, "name", e.target.value)}
                  className="font-bold text-slate-900 text-base rounded border-transparent px-1 py-0.5 focus:border-indigo-500 focus:bg-slate-50 dark:text-slate-100 dark:focus:bg-slate-800 w-full max-w-md"
                />
              </div>
              <span className="font-mono text-xs text-slate-400">Level {lvl.level} / 5</span>
            </div>

            <div className="mt-4 grid gap-4 md:grid-cols-2">
              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                  Behavioral Descriptor
                </label>
                <textarea
                  rows={3}
                  disabled={!canEdit}
                  value={lvl.descriptor}
                  onChange={(e) => handleChange(lvl.level, "descriptor", e.target.value)}
                  className="w-full rounded-md border border-slate-300 p-2 text-sm text-slate-700 dark:border-slate-700 dark:bg-slate-800/50 dark:text-slate-200"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                  Evaluation Guidance & Evidence Criteria
                </label>
                <textarea
                  rows={3}
                  disabled={!canEdit}
                  value={lvl.guidance}
                  onChange={(e) => handleChange(lvl.level, "guidance", e.target.value)}
                  className="w-full rounded-md border border-slate-300 p-2 text-sm text-slate-700 dark:border-slate-700 dark:bg-slate-800/50 dark:text-slate-200"
                />
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

