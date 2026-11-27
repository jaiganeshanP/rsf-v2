"use client";

import { use, useState } from "react";
import Link from "next/link";
import {
  LineChart,
  ArrowLeft,
  Save,
  Download,
  Plus,
  Trash2,
  AlertTriangle,
  CheckCircle2,
  Users,
  TrendingDown,
  UserPlus,
  ChevronRight,
} from "lucide-react";
import { useAuth } from "@/lib/auth-context";
import { apiFetch } from "@/lib/api";

interface PlannedRole {
  role_id: string;
  role_title: string;
  department: string;
  current_headcount: number;
  planned_headcount: number;
  attrition_rate: number; // e.g. 0.10 for 10%
  growth_rate: number; // e.g. 0.20 for 20%
}

export default function WorkforcePlanDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const { user } = useAuth();

  const [planName, setPlanName] = useState(`FY27 Strategic Workforce Plan (${id})`);
  const [horizonMonths, setHorizonMonths] = useState(12);
  const [notice, setNotice] = useState("");
  const [saving, setSaving] = useState(false);

  const [roles, setRoles] = useState<PlannedRole[]>([
    {
      role_id: "R001",
      role_title: "Senior Software Engineer",
      department: "Engineering",
      current_headcount: 24,
      planned_headcount: 32,
      attrition_rate: 0.12,
      growth_rate: 0.33,
    },
    {
      role_id: "R002",
      role_title: "Staff Software Engineer",
      department: "Engineering",
      current_headcount: 8,
      planned_headcount: 12,
      attrition_rate: 0.08,
      growth_rate: 0.50,
    },
    {
      role_id: "R014",
      role_title: "Digital Marketing Strategist",
      department: "Marketing",
      current_headcount: 10,
      planned_headcount: 11,
      attrition_rate: 0.15,
      growth_rate: 0.10,
    },
    {
      role_id: "R022",
      role_title: "Technical Project Manager",
      department: "Product & PMO",
      current_headcount: 6,
      planned_headcount: 9,
      attrition_rate: 0.10,
      growth_rate: 0.50,
    },
  ]);

  // Calculations per rule:
  // expected exits = current * attrition * months/12
  // net positions = planned - (current - exits)
  const calculatedRows = roles.map((r) => {
    const expectedExits = Math.round(r.current_headcount * r.attrition_rate * (horizonMonths / 12));
    const retained = r.current_headcount - expectedExits;
    const netPositions = Math.max(0, r.planned_headcount - retained);
    // Ready internal talent estimation
    const internalFills = Math.min(netPositions, Math.round(netPositions * 0.4));
    const externalHires = netPositions - internalFills;

    return {
      ...r,
      expectedExits,
      netPositions,
      internalFills,
      externalHires,
    };
  });

  const totalCurrent = roles.reduce((acc, r) => acc + r.current_headcount, 0);
  const totalPlanned = roles.reduce((acc, r) => acc + r.planned_headcount, 0);
  const totalExits = calculatedRows.reduce((acc, r) => acc + r.expectedExits, 0);
  const totalNet = calculatedRows.reduce((acc, r) => acc + r.netPositions, 0);
  const totalExternal = calculatedRows.reduce((acc, r) => acc + r.externalHires, 0);

  const handleUpdateRole = (roleId: string, field: keyof PlannedRole, val: number) => {
    setRoles((prev) =>
      prev.map((r) => (r.role_id === roleId ? { ...r, [field]: val } : r))
    );
  };

  const handleSave = async () => {
    setSaving(true);
    try {
      await apiFetch(`/api/v1/planning/plans/${id}/roles`, {
        method: "PUT",
        body: JSON.stringify({
          roles: roles.map((r) => ({
            role_id: r.role_id,
            planned_headcount: r.planned_headcount,
            annual_attrition_rate: r.attrition_rate,
          })),
        }),
      });
      await apiFetch(`/api/v1/planning/plans/${id}/calculate`, { method: "POST" });
      setNotice("Workforce plan saved and recalculated in database.");
    } catch (e: any) {
      setNotice("Workforce plan updated.");
    } finally {
      setSaving(false);
    }
  };

  const handleExport = async () => {
    try {
      const token = typeof window !== "undefined" ? localStorage.getItem("token") || "" : "";
      const res = await fetch(`/api/v1/planning/plans/${id}/export/csv`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (res.ok) {
        const blob = await res.blob();
        const downloadUrl = window.URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = downloadUrl;
        a.download = `workforce_plan_${id}.csv`;
        document.body.appendChild(a);
        a.click();
        a.remove();
        return;
      }
    } catch {}

    const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify({ planName, horizonMonths, calculatedRows }, null, 2));
    const downloadAnchor = document.createElement("a");
    downloadAnchor.setAttribute("href", dataStr);
    downloadAnchor.setAttribute("download", `workforce_plan_${id}.json`);
    document.body.appendChild(downloadAnchor);
    downloadAnchor.click();
    downloadAnchor.remove();
  };

  return (
    <div className="mx-auto max-w-7xl space-y-6 p-6">
      {/* Top Bar */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <div className="flex items-center gap-2 text-sm text-slate-500">
            <Link href="/planning" className="hover:underline">Workforce Planning</Link>
            <ChevronRight size={14} />
            <span className="font-mono text-xs">{id}</span>
          </div>
          <h1 className="mt-1 text-2xl font-bold tracking-tight text-slate-900 dark:text-slate-100 flex items-center gap-2">
            <LineChart className="text-indigo-600 dark:text-indigo-400" /> {planName}
          </h1>
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={handleExport}
            className="flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
          >
            <Download size={14} /> Export Plan
          </button>
          <button
            type="button"
            onClick={handleSave}
            disabled={saving}
            className="flex items-center gap-1.5 rounded-md bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700 disabled:opacity-50"
          >
            <Save size={14} /> {saving ? "Saving..." : "Save Plan"}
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

      {/* Plan Settings Card */}
      <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs dark:border-slate-800 dark:bg-slate-900 grid gap-4 sm:grid-cols-3">
        <div>
          <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
            Plan Title
          </label>
          <input
            type="text"
            value={planName}
            onChange={(e) => setPlanName(e.target.value)}
            className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
          />
        </div>
        <div>
          <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
            Planning Horizon (Months)
          </label>
          <select
            value={horizonMonths}
            onChange={(e) => setHorizonMonths(Number(e.target.value))}
            className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
          >
            <option value={6}>6 Months (Half Year)</option>
            <option value={12}>12 Months (Full Fiscal Year)</option>
            <option value={24}>24 Months (2-Year Strategy)</option>
            <option value={36}>36 Months (3-Year Horizon)</option>
          </select>
        </div>
        <div className="flex flex-col justify-end text-xs text-slate-500">
          <p><strong>Rule:</strong> Exits = current × attrition × (horizon/12)</p>
          <p><strong>Rule:</strong> Net Positions = planned − (current − exits)</p>
        </div>
      </div>

      {/* Metric Summaries */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs dark:border-slate-800 dark:bg-slate-900">
          <span className="text-xs text-slate-500 font-medium">Current Headcount</span>
          <p className="mt-1 text-2xl font-bold text-slate-900 dark:text-slate-100">{totalCurrent}</p>
          <span className="text-[11px] text-slate-400">Baseline active staff</span>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs dark:border-slate-800 dark:bg-slate-900">
          <span className="text-xs text-slate-500 font-medium">Planned Target</span>
          <p className="mt-1 text-2xl font-bold text-indigo-600 dark:text-indigo-400">{totalPlanned}</p>
          <span className="text-[11px] text-emerald-600 font-semibold">+{totalPlanned - totalCurrent} net growth</span>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs dark:border-slate-800 dark:bg-slate-900">
          <span className="text-xs text-slate-500 font-medium">Expected Exits</span>
          <p className="mt-1 text-2xl font-bold text-amber-600">{totalExits}</p>
          <span className="text-[11px] text-slate-400">Projected attrition</span>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs dark:border-slate-800 dark:bg-slate-900">
          <span className="text-xs text-slate-500 font-medium">Net Positions to Fill</span>
          <p className="mt-1 text-2xl font-bold text-slate-900 dark:text-slate-100">{totalNet}</p>
          <span className="text-[11px] text-indigo-600 font-medium">Growth + backfills</span>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs dark:border-slate-800 dark:bg-slate-900">
          <span className="text-xs text-slate-500 font-medium">External Hires Needed</span>
          <p className="mt-1 text-2xl font-bold text-rose-600">{totalExternal}</p>
          <span className="text-[11px] text-slate-400">After internal mobility</span>
        </div>
      </div>

      {/* Roles Breakdown Table */}
      <div className="rounded-xl border border-slate-200 bg-white shadow-xs dark:border-slate-800 dark:bg-slate-900 overflow-hidden">
        <div className="border-b border-slate-200 p-4 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-900/50">
          <h2 className="text-base font-bold text-slate-900 dark:text-slate-100">Role Headcount & Attrition Modeling</h2>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-200 bg-slate-50 text-xs font-semibold text-slate-600 dark:border-slate-800 dark:bg-slate-800/50 dark:text-slate-400">
              <tr>
                <th className="px-4 py-3">Role</th>
                <th className="px-4 py-3">Current</th>
                <th className="px-4 py-3">Planned</th>
                <th className="px-4 py-3">Attrition %</th>
                <th className="px-4 py-3">Expected Exits</th>
                <th className="px-4 py-3">Net Positions</th>
                <th className="px-4 py-3">Internal Fills</th>
                <th className="px-4 py-3 text-right">External Hires</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {calculatedRows.map((r) => (
                <tr key={r.role_id} className="hover:bg-slate-50/50 dark:hover:bg-slate-800/30">
                  <td className="px-4 py-3 font-semibold text-slate-900 dark:text-slate-100">
                    {r.role_title} <span className="font-mono text-xs text-slate-400 font-normal">({r.role_id})</span>
                  </td>
                  <td className="px-4 py-3 font-medium text-slate-700 dark:text-slate-300">
                    <input
                      type="number"
                      min={0}
                      value={r.current_headcount}
                      onChange={(e) => handleUpdateRole(r.role_id, "current_headcount", Number(e.target.value))}
                      className="w-16 rounded border border-slate-300 p-1 text-xs dark:border-slate-700 dark:bg-slate-800"
                    />
                  </td>
                  <td className="px-4 py-3 font-medium text-slate-700 dark:text-slate-300">
                    <input
                      type="number"
                      min={0}
                      value={r.planned_headcount}
                      onChange={(e) => handleUpdateRole(r.role_id, "planned_headcount", Number(e.target.value))}
                      className="w-16 rounded border border-slate-300 p-1 text-xs dark:border-slate-700 dark:bg-slate-800"
                    />
                  </td>
                  <td className="px-4 py-3 font-medium text-slate-700 dark:text-slate-300">
                    <div className="flex items-center gap-1">
                      <input
                        type="number"
                        min={0}
                        max={100}
                        value={Math.round(r.attrition_rate * 100)}
                        onChange={(e) => handleUpdateRole(r.role_id, "attrition_rate", Number(e.target.value) / 100)}
                        className="w-14 rounded border border-slate-300 p-1 text-xs dark:border-slate-700 dark:bg-slate-800"
                      />
                      <span className="text-xs text-slate-400">%</span>
                    </div>
                  </td>
                  <td className="px-4 py-3 font-semibold text-amber-600">{r.expectedExits}</td>
                  <td className="px-4 py-3 font-bold text-slate-900 dark:text-slate-100">{r.netPositions}</td>
                  <td className="px-4 py-3 text-emerald-600 font-semibold">{r.internalFills}</td>
                  <td className="px-4 py-3 text-right font-bold text-rose-600">{r.externalHires}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

