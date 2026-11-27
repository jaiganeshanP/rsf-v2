"use client";

import { useState } from "react";
import Link from "next/link";
import {
  Compass,
  ArrowRight,
  Plus,
  GitBranch,
  Clock,
  ShieldCheck,
  CheckCircle2,
  ChevronRight,
  Filter,
} from "lucide-react";
import { useAuth } from "@/lib/auth-context";

interface CareerPath {
  id: string;
  from_role_id: string;
  from_role_title: string;
  to_role_id: string;
  to_role_title: string;
  movement_type: "Promotion" | "Lateral" | "Specialization";
  typical_months: number;
  extra_requirements: string;
  approval_required: boolean;
  status: "Published" | "Draft" | "Archived";
}

const INITIAL_PATHS: CareerPath[] = [
  {
    id: "CP-001",
    from_role_id: "R001",
    from_role_title: "Senior Software Engineer",
    to_role_id: "R002",
    to_role_title: "Staff Software Engineer",
    movement_type: "Promotion",
    typical_months: 24,
    extra_requirements: "Demonstrated cross-team technical leadership and RFC authoring.",
    approval_required: true,
    status: "Published",
  },
  {
    id: "CP-002",
    from_role_id: "R001",
    from_role_title: "Senior Software Engineer",
    to_role_id: "R031",
    to_role_title: "Principal Cloud Architect",
    movement_type: "Specialization",
    typical_months: 30,
    extra_requirements: "Multi-cloud architecture certifications and high-scale infrastructure experience.",
    approval_required: true,
    status: "Published",
  },
  {
    id: "CP-003",
    from_role_id: "R001",
    from_role_title: "Senior Software Engineer",
    to_role_id: "R022",
    to_role_title: "Technical Project Manager",
    movement_type: "Lateral",
    typical_months: 18,
    extra_requirements: "Scrum certification and stakeholder management track record.",
    approval_required: false,
    status: "Published",
  },
];

export default function CareerPathsPage() {
  const { user } = useAuth();
  const [paths, setPaths] = useState<CareerPath[]>(INITIAL_PATHS);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [notice, setNotice] = useState("");

  // New path form fields
  const [fromRole, setFromRole] = useState("R001");
  const [toRole, setToRole] = useState("R002");
  const [moveType, setMoveType] = useState<CareerPath["movement_type"]>("Promotion");
  const [months, setMonths] = useState(24);
  const [extraReqs, setExtraReqs] = useState("");
  const [approvalReq, setApprovalReq] = useState(true);

  const handleCreatePath = (e: React.FormEvent) => {
    e.preventDefault();
    const newPath: CareerPath = {
      id: `CP-00${paths.length + 1}`,
      from_role_id: fromRole,
      from_role_title: fromRole === "R001" ? "Senior Software Engineer" : "Technical Project Manager",
      to_role_id: toRole,
      to_role_title: toRole === "R002" ? "Staff Software Engineer" : "Principal Cloud Architect",
      movement_type: moveType,
      typical_months: Number(months),
      extra_requirements: extraReqs,
      approval_required: approvalReq,
      status: "Published",
    };
    setPaths([newPath, ...paths]);
    setShowCreateModal(false);
    setNotice(`Career pathway ${newPath.id} published successfully.`);
    setExtraReqs("");
  };

  return (
    <div className="mx-auto max-w-7xl space-y-6 p-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900 dark:text-slate-100 flex items-center gap-2">
            <GitBranch className="text-indigo-600 dark:text-indigo-400" /> Career Pathways & Progression
          </h1>
          <p className="text-sm text-slate-500">
            Governed transitions connecting verified job roles across departments, tenure expectations, and development gates.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <Link
            href="/moves"
            className="flex items-center gap-1.5 rounded-md border border-indigo-200 bg-indigo-50 px-3 py-1.5 text-xs font-semibold text-indigo-700 hover:bg-indigo-100 dark:border-indigo-800 dark:bg-indigo-950 dark:text-indigo-300"
          >
            <Compass size={14} /> Open Move Planner
          </Link>
          <button
            type="button"
            onClick={() => setShowCreateModal(true)}
            className="flex items-center gap-1.5 rounded-md bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
          >
            <Plus size={14} /> Create Career Path
          </button>
        </div>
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

      {/* Pathways List */}
      <div className="space-y-4">
        {paths.map((path) => (
          <div
            key={path.id}
            className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs dark:border-slate-800 dark:bg-slate-900"
          >
            <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
              <div className="space-y-2">
                <div className="flex items-center gap-2">
                  <span className="font-mono text-xs font-semibold text-slate-500">{path.id}</span>
                  <span
                    className={`rounded-full px-2 py-0.5 text-xs font-semibold ${
                      path.movement_type === "Promotion"
                        ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                        : path.movement_type === "Specialization"
                        ? "bg-purple-50 text-purple-700 border border-purple-200"
                        : "bg-blue-50 text-blue-700 border border-blue-200"
                    }`}
                  >
                    {path.movement_type}
                  </span>
                  {path.approval_required && (
                    <span className="rounded bg-amber-50 px-2 py-0.5 text-[11px] font-medium text-amber-800 border border-amber-200 flex items-center gap-1">
                      <ShieldCheck size={12} /> HR Approval Required
                    </span>
                  )}
                </div>

                <div className="flex items-center gap-3 text-base font-bold text-slate-900 dark:text-slate-100">
                  <span>{path.from_role_title}</span>
                  <ArrowRight size={16} className="text-slate-400" />
                  <span className="text-indigo-600 dark:text-indigo-400">{path.to_role_title}</span>
                </div>

                <div className="flex flex-wrap items-center gap-4 text-xs text-slate-500">
                  <span className="flex items-center gap-1">
                    <Clock size={13} /> Typical tenure: <strong>{path.typical_months} months</strong>
                  </span>
                  <span>•</span>
                  <span>Extra criteria: {path.extra_requirements || "None specified"}</span>
                </div>
              </div>

              <div>
                <Link
                  href={`/moves?from=${path.from_role_id}&to=${path.to_role_id}`}
                  className="inline-flex items-center gap-1 rounded-md bg-slate-900 px-3 py-1.5 text-xs font-semibold text-white hover:bg-slate-800 dark:bg-slate-100 dark:text-slate-900"
                >
                  Analyze Transition Gaps <ChevronRight size={14} />
                </Link>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Create Modal */}
      {showCreateModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-xs p-4">
          <div className="w-full max-w-lg rounded-xl border border-slate-200 bg-white p-6 shadow-xl dark:border-slate-800 dark:bg-slate-900">
            <h3 className="text-lg font-bold text-slate-900 dark:text-slate-100">Create Career Path</h3>
            <p className="text-xs text-slate-500 mt-0.5">Establish a directional transition path between two published roles.</p>

            <form onSubmit={handleCreatePath} className="mt-4 space-y-3">
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                    From Role (Current) *
                  </label>
                  <select
                    value={fromRole}
                    onChange={(e) => setFromRole(e.target.value)}
                    className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
                  >
                    <option value="R001">R001 - Senior Software Engineer</option>
                    <option value="R014">R014 - Digital Marketing Strategist</option>
                    <option value="R022">R022 - Technical Project Manager</option>
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                    To Role (Destination) *
                  </label>
                  <select
                    value={toRole}
                    onChange={(e) => setToRole(e.target.value)}
                    className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
                  >
                    <option value="R002">R002 - Staff Software Engineer</option>
                    <option value="R031">R031 - Principal Cloud Architect</option>
                    <option value="R022">R022 - Technical Project Manager</option>
                  </select>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                    Movement Type
                  </label>
                  <select
                    value={moveType}
                    onChange={(e) => setMoveType(e.target.value as any)}
                    className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
                  >
                    <option value="Promotion">Promotion</option>
                    <option value="Lateral">Lateral</option>
                    <option value="Specialization">Specialization</option>
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                    Typical Months in Role
                  </label>
                  <input
                    type="number"
                    min={6}
                    max={60}
                    value={months}
                    onChange={(e) => setMonths(Number(e.target.value))}
                    className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                  Extra Requirements / Prerequisites
                </label>
                <textarea
                  rows={2}
                  value={extraReqs}
                  onChange={(e) => setExtraReqs(e.target.value)}
                  placeholder="e.g. Demonstrated architecture review contribution..."
                  className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
                />
              </div>

              <div className="flex items-center gap-2 pt-1">
                <input
                  type="checkbox"
                  id="appreq"
                  checked={approvalReq}
                  onChange={(e) => setApprovalReq(e.target.checked)}
                  className="rounded text-indigo-600"
                />
                <label htmlFor="appreq" className="text-xs text-slate-700 dark:text-slate-300 font-medium">
                  Require HR and Department Head approval before executing transfer
                </label>
              </div>

              <div className="flex justify-end gap-2 pt-3 border-t border-slate-100 dark:border-slate-800">
                <button
                  type="button"
                  onClick={() => setShowCreateModal(false)}
                  className="rounded-md border border-slate-300 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="rounded-md bg-indigo-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
                >
                  Publish Pathway
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

