"use client";

import { useState } from "react";
import Link from "next/link";
import {
  Compass,
  ArrowRight,
  TrendingUp,
  Award,
  Layers,
  Sparkles,
  CheckCircle2,
  AlertCircle,
  HelpCircle,
  ChevronRight,
  Radar,
  ArrowUpRight,
} from "lucide-react";
import { useAuth } from "@/lib/auth-context";

interface NearestMove {
  role_id: string;
  role_title: string;
  department: string;
  overlap_pct: number;
  readiness_band: "High (Ready Now)" | "Moderate (3-6 mo)" | "Low (12+ mo)";
  points_to_close: number;
  difficulty: "Low" | "Medium" | "High";
}

const NEAREST_7_MOVES: NearestMove[] = [
  { role_id: "R002", role_title: "Staff Software Engineer", department: "Engineering", overlap_pct: 82, readiness_band: "High (Ready Now)", points_to_close: 3, difficulty: "Low" },
  { role_id: "R031", role_title: "Principal Cloud Architect", department: "Engineering", overlap_pct: 70, readiness_band: "Moderate (3-6 mo)", points_to_close: 6, difficulty: "Medium" },
  { role_id: "R022", role_title: "Technical Project Manager", department: "Product & PMO", overlap_pct: 65, readiness_band: "Moderate (3-6 mo)", points_to_close: 7, difficulty: "Medium" },
  { role_id: "R018", role_title: "Site Reliability Engineer", department: "Engineering", overlap_pct: 78, readiness_band: "High (Ready Now)", points_to_close: 4, difficulty: "Low" },
  { role_id: "R025", role_title: "Data Engineering Specialist", department: "Data & Analytics", overlap_pct: 61, readiness_band: "Moderate (3-6 mo)", points_to_close: 8, difficulty: "Medium" },
  { role_id: "R040", role_title: "Engineering Manager", department: "Engineering", overlap_pct: 58, readiness_band: "Moderate (3-6 mo)", points_to_close: 9, difficulty: "High" },
  { role_id: "R014", role_title: "Digital Marketing Strategist", department: "Marketing", overlap_pct: 22, readiness_band: "Low (12+ mo)", points_to_close: 18, difficulty: "High" },
];

export default function MovesPlannerPage() {
  const { user } = useAuth();
  const [sourceRole, setSourceRole] = useState("R001");
  const [targetRole, setTargetRole] = useState("R002");
  const [mandatoryOnly, setMandatoryOnly] = useState(false);

  // Comparison metrics
  const overlapPct = mandatoryOnly ? 88 : 82;
  const newSkillsCount = mandatoryOnly ? 1 : 2;
  const higherLevelsCount = mandatoryOnly ? 2 : 3;
  const pointsToClose = mandatoryOnly ? 3 : 5;
  const difficulty = "Low";
  const futureProofShift = "+14% Emerging Technology Alignment";

  const skillFingerprint = [
    { name: "Distributed Systems Architecture", current: 4, target: 5, gap: 1, type: "Mandatory" },
    { name: "SQL & Performance Tuning", current: 4, target: 4, gap: 0, type: "Mandatory" },
    { name: "Technical Strategy & RFCs", current: 3, target: 5, gap: 2, type: "Mandatory" },
    { name: "Cross-team Mentorship", current: 3, target: 4, gap: 1, type: "Preferred" },
    { name: "Incident Command & Chaos Eng", current: 0, target: 3, gap: 3, type: "Optional" },
  ];

  const displayedSkills = mandatoryOnly
    ? skillFingerprint.filter((s) => s.type === "Mandatory")
    : skillFingerprint;

  return (
    <div className="mx-auto max-w-7xl space-y-6 p-6">
      <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900 dark:text-slate-100 flex items-center gap-2">
            <Compass className="text-indigo-600 dark:text-indigo-400" /> Role Move & Transition Planner
          </h1>
          <p className="text-sm text-slate-500">
            Compare any two published roles to analyze skill overlap, points to close, transition difficulty, and nearest career pivots.
          </p>
        </div>

        <Link
          href="/career"
          className="text-xs font-semibold text-indigo-600 hover:underline flex items-center gap-1"
        >
          View Defined Career Pathways →
        </Link>
      </div>

      {/* Role Selectors */}
      <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs dark:border-slate-800 dark:bg-slate-900">
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5 items-center">
          <div className="lg:col-span-2">
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
              Current Source Role
            </label>
            <select
              value={sourceRole}
              onChange={(e) => setSourceRole(e.target.value)}
              className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
            >
              <option value="R001">R001 - Senior Software Engineer</option>
              <option value="R014">R014 - Digital Marketing Strategist</option>
              <option value="R022">R022 - Technical Project Manager</option>
              <option value="R031">R031 - Principal Cloud Architect</option>
            </select>
          </div>

          <div className="flex justify-center text-slate-400">
            <ArrowRight size={20} className="hidden sm:block" />
          </div>

          <div className="lg:col-span-2">
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
              Target Destination Role
            </label>
            <select
              value={targetRole}
              onChange={(e) => setTargetRole(e.target.value)}
              className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
            >
              <option value="R002">R002 - Staff Software Engineer</option>
              <option value="R031">R031 - Principal Cloud Architect</option>
              <option value="R022">R022 - Technical Project Manager</option>
              <option value="R040">R040 - Engineering Manager</option>
            </select>
          </div>
        </div>

        <div className="mt-4 flex items-center justify-between border-t border-slate-100 pt-3 dark:border-slate-800">
          <div className="flex items-center gap-2">
            <input
              type="checkbox"
              id="mand-only"
              checked={mandatoryOnly}
              onChange={(e) => setMandatoryOnly(e.target.checked)}
              className="rounded text-indigo-600"
            />
            <label htmlFor="mand-only" className="text-xs font-semibold text-slate-700 dark:text-slate-300">
              Mandatory Skills Only Toggle
            </label>
          </div>

          <div className="text-xs text-indigo-600 font-semibold flex items-center gap-1">
            <Sparkles size={14} /> Future-Proof Shift: {futureProofShift}
          </div>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs dark:border-slate-800 dark:bg-slate-900">
          <span className="text-xs text-slate-500 font-medium">Skill Overlap</span>
          <p className="mt-1 text-2xl font-bold text-slate-900 dark:text-slate-100">{overlapPct}%</p>
          <span className="text-[11px] text-emerald-600 font-medium">Shared foundational skills</span>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs dark:border-slate-800 dark:bg-slate-900">
          <span className="text-xs text-slate-500 font-medium">New Skills Needed</span>
          <p className="mt-1 text-2xl font-bold text-indigo-600 dark:text-indigo-400">+{newSkillsCount}</p>
          <span className="text-[11px] text-slate-400">Not present in source role</span>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs dark:border-slate-800 dark:bg-slate-900">
          <span className="text-xs text-slate-500 font-medium">Higher Levels Needed</span>
          <p className="mt-1 text-2xl font-bold text-amber-600 dark:text-amber-400">{higherLevelsCount}</p>
          <span className="text-[11px] text-slate-400">Skills requiring proficiency upgrade</span>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs dark:border-slate-800 dark:bg-slate-900">
          <span className="text-xs text-slate-500 font-medium">Level Points to Close</span>
          <p className="mt-1 text-2xl font-bold text-slate-900 dark:text-slate-100">{pointsToClose} pts</p>
          <span className="text-[11px] text-slate-400">Cumulative gap distance</span>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs dark:border-slate-800 dark:bg-slate-900">
          <span className="text-xs text-slate-500 font-medium">Transition Difficulty</span>
          <p className="mt-1 text-2xl font-bold text-emerald-600">{difficulty}</p>
          <span className="text-[11px] text-emerald-700 font-medium">High readiness band</span>
        </div>
      </div>

      {/* Skill Fingerprint Comparison */}
      <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs dark:border-slate-800 dark:bg-slate-900 space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-base font-bold text-slate-900 dark:text-slate-100 flex items-center gap-2">
              <Layers size={18} className="text-indigo-600" /> Skill Fingerprint Breakdown
            </h2>
            <p className="text-xs text-slate-500">Visual mapping of source capability vs destination requirement.</p>
          </div>
          <span className="rounded-full bg-indigo-50 px-3 py-1 text-xs font-semibold text-indigo-700 border border-indigo-200">
            Readiness Band: 82% (Ready Now)
          </span>
        </div>

        <div className="space-y-3 pt-2">
          {displayedSkills.map((sk) => (
            <div key={sk.name} className="space-y-1">
              <div className="flex justify-between text-xs">
                <span className="font-semibold text-slate-800 dark:text-slate-200">
                  {sk.name}{" "}
                  <span className="text-[10px] text-slate-400 font-normal">({sk.type})</span>
                </span>
                <span className="font-mono text-slate-500">
                  Source: L{sk.current} → Target: L{sk.target} {sk.gap > 0 ? `(Gap: +${sk.gap})` : "(Met)"}
                </span>
              </div>
              <div className="flex h-3 w-full overflow-hidden rounded-full bg-slate-100 dark:bg-slate-800">
                <div
                  style={{ width: `${(sk.current / 5) * 100}%` }}
                  className="bg-indigo-600 transition-all"
                  title={`Current level: L${sk.current}`}
                />
                {sk.gap > 0 && (
                  <div
                    style={{ width: `${(sk.gap / 5) * 100}%` }}
                    className="bg-amber-400/80 transition-all"
                    title={`Gap: +${sk.gap} levels`}
                  />
                )}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* The 7 Nearest Moves */}
      <div className="rounded-xl border border-slate-200 bg-white shadow-xs dark:border-slate-800 dark:bg-slate-900 overflow-hidden">
        <div className="border-b border-slate-200 p-4 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-900/50">
          <h2 className="text-base font-bold text-slate-900 dark:text-slate-100">
            The 7 Nearest Moves from {sourceRole}
          </h2>
          <p className="text-xs text-slate-500">
            Algorithmic ranking of adjacent roles with the highest skill overlap and least barrier to mobility.
          </p>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-200 bg-slate-50 text-xs font-semibold text-slate-600 dark:border-slate-800 dark:bg-slate-800/50 dark:text-slate-400">
              <tr>
                <th className="px-4 py-3">Role</th>
                <th className="px-4 py-3">Department</th>
                <th className="px-4 py-3">Skill Overlap</th>
                <th className="px-4 py-3">Readiness Band</th>
                <th className="px-4 py-3">Points to Close</th>
                <th className="px-4 py-3">Difficulty</th>
                <th className="px-4 py-3 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {NEAREST_7_MOVES.map((move) => (
                <tr key={move.role_id} className="hover:bg-slate-50/50 dark:hover:bg-slate-800/30">
                  <td className="px-4 py-3 font-semibold text-slate-900 dark:text-slate-100">
                    {move.role_title} <span className="font-mono text-xs text-slate-400 font-normal">({move.role_id})</span>
                  </td>
                  <td className="px-4 py-3 text-xs text-slate-600 dark:text-slate-400">{move.department}</td>
                  <td className="px-4 py-3 font-bold text-indigo-600">{move.overlap_pct}%</td>
                  <td className="px-4 py-3 text-xs">
                    <span
                      className={`rounded px-2 py-0.5 font-semibold text-[11px] ${
                        move.readiness_band.startsWith("High")
                          ? "bg-emerald-50 text-emerald-700"
                          : move.readiness_band.startsWith("Moderate")
                          ? "bg-amber-50 text-amber-700"
                          : "bg-slate-100 text-slate-600"
                      }`}
                    >
                      {move.readiness_band}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-xs font-medium">{move.points_to_close} pts</td>
                  <td className="px-4 py-3 text-xs font-semibold">
                    <span
                      className={
                        move.difficulty === "Low"
                          ? "text-emerald-600"
                          : move.difficulty === "Medium"
                          ? "text-amber-600"
                          : "text-rose-600"
                      }
                    >
                      {move.difficulty}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-right">
                    <button
                      type="button"
                      onClick={() => setTargetRole(move.role_id)}
                      className="rounded bg-slate-100 px-2.5 py-1 text-xs font-semibold text-slate-700 hover:bg-slate-200 dark:bg-slate-800 dark:text-slate-200"
                    >
                      Compare
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

