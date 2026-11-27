"use client";

import { useState } from "react";
import Link from "next/link";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
  AlertCircle,
  CheckCircle2,
  HelpCircle,
  PlusCircle,
  Search,
  ArrowRight,
  XCircle,
  Building2,
  Sparkles,
  RefreshCw,
  Layers,
  ChevronRight,
} from "lucide-react";
import { useAuth } from "@/lib/auth-context";
import { getAuthToken } from "@/lib/api";

interface QueueItem {
  id: string;
  unresolved_title: string;
  department: string;
  reason: string;
  inferred_role_id?: string;
  confidence: number;
  status: "Pending" | "Resolved" | "Dismissed";
  created_at: string;
}

const INITIAL_QUEUE: QueueItem[] = [
  {
    id: "QUEUE-001",
    unresolved_title: "Full Stack Rockstar Dev",
    department: "Engineering",
    reason: "Unmatched job title during employee onboarding. Contains non-standard keyword 'Rockstar'.",
    inferred_role_id: "R001",
    confidence: 0.88,
    status: "Pending",
    created_at: "2026-11-20T10:30:00Z",
  },
  {
    id: "QUEUE-002",
    unresolved_title: "Growth Hacker Specialist",
    department: "Marketing",
    reason: "Title not in verified framework. Closely resembles Digital Marketing Strategist.",
    inferred_role_id: "R014",
    confidence: 0.74,
    status: "Pending",
    created_at: "2026-11-19T14:15:00Z",
  },
  {
    id: "QUEUE-003",
    unresolved_title: "Agile Delivery Master",
    department: "Product & PMO",
    reason: "Ambiguous title between Scrum Master and Technical Project Manager.",
    inferred_role_id: "R022",
    confidence: 0.65,
    status: "Pending",
    created_at: "2026-11-18T09:00:00Z",
  },
];

export default function RoleResolutionQueuePage() {
  const { user } = useAuth();
  const [items, setItems] = useState<QueueItem[]>(INITIAL_QUEUE);
  const [selectedItem, setSelectedItem] = useState<QueueItem | null>(null);
  const [mappingRole, setMappingRole] = useState("R001");
  const [newRoleTitle, setNewRoleTitle] = useState("");
  const [modalMode, setModalMode] = useState<"resolve" | "new" | null>(null);
  const [notice, setNotice] = useState("");

  const pendingItems = items.filter((i) => i.status === "Pending");
  const resolvedItems = items.filter((i) => i.status === "Resolved");
  const dismissedItems = items.filter((i) => i.status === "Dismissed");

  const handleResolve = (itemId: string, targetRole: string) => {
    setItems((prev) =>
      prev.map((i) =>
        i.id === itemId
          ? { ...i, status: "Resolved", inferred_role_id: targetRole }
          : i
      )
    );
    setNotice(`Successfully mapped title to role ${targetRole}. System learned '${selectedItem?.unresolved_title}' as an alternative alias.`);
    setModalMode(null);
    setSelectedItem(null);
  };

  const handleAddNewRole = (itemId: string, title: string) => {
    setItems((prev) =>
      prev.map((i) =>
        i.id === itemId
          ? { ...i, status: "Resolved", unresolved_title: title }
          : i
      )
    );
    setNotice(`Created new draft role '${title}' and resolved employee assignment.`);
    setModalMode(null);
    setSelectedItem(null);
    setNewRoleTitle("");
  };

  const handleDismiss = (itemId: string) => {
    setItems((prev) =>
      prev.map((i) => (i.id === itemId ? { ...i, status: "Dismissed" } : i))
    );
    setNotice("Queue item dismissed without mapping.");
  };

  return (
    <div className="mx-auto max-w-7xl space-y-6 p-6">
      <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <div className="flex items-center gap-2 text-sm text-slate-500">
            <Link href="/roles" className="hover:underline">Job Roles</Link>
            <ChevronRight size={14} />
            <span className="font-medium text-slate-900 dark:text-slate-100">Role Resolution Queue</span>
          </div>
          <h1 className="mt-1 text-2xl font-bold tracking-tight text-slate-900 dark:text-slate-100">
            Role Resolution Queue
          </h1>
          <p className="text-sm text-slate-500">
            Unrecognized employee job titles waiting for HR verification and canonical mapping.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <span className="rounded-full bg-amber-50 px-3 py-1 text-xs font-semibold text-amber-700 border border-amber-200">
            {pendingItems.length} Awaiting Resolution
          </span>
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

      {/* Main Queue Table */}
      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <div className="border-b border-slate-200 p-4 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-900/50 flex justify-between items-center">
          <h2 className="text-sm font-semibold text-slate-900 dark:text-slate-100">Unresolved Items</h2>
          <span className="text-xs text-slate-400">Rule: Resolved titles are automatically learned as Alternative Titles</span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-200 bg-slate-50 text-xs font-semibold text-slate-600 dark:border-slate-800 dark:bg-slate-800/50 dark:text-slate-400">
              <tr>
                <th className="px-4 py-3">Queue ID</th>
                <th className="px-4 py-3">Unrecognized Title</th>
                <th className="px-4 py-3">Department</th>
                <th className="px-4 py-3">Reason / Context</th>
                <th className="px-4 py-3">Suggested Match</th>
                <th className="px-4 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {pendingItems.length === 0 ? (
                <tr>
                  <td colSpan={6} className="py-8 text-center text-slate-500">
                    No pending items in the role resolution queue. All employee titles match verified framework roles!
                  </td>
                </tr>
              ) : (
                pendingItems.map((item) => (
                  <tr key={item.id} className="hover:bg-slate-50/50 dark:hover:bg-slate-800/30">
                    <td className="px-4 py-3 font-mono text-xs text-slate-500">{item.id}</td>
                    <td className="px-4 py-3 font-medium text-slate-900 dark:text-slate-100">
                      {item.unresolved_title}
                    </td>
                    <td className="px-4 py-3 text-slate-600 dark:text-slate-400">
                      <span className="inline-flex items-center gap-1 rounded bg-slate-100 px-2 py-0.5 text-xs dark:bg-slate-800">
                        <Building2 size={12} /> {item.department}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-xs text-slate-500 max-w-xs">{item.reason}</td>
                    <td className="px-4 py-3 text-xs">
                      {item.inferred_role_id ? (
                        <div className="flex items-center gap-1.5">
                          <span className="font-semibold text-indigo-600 dark:text-indigo-400">
                            {item.inferred_role_id}
                          </span>
                          <span className="text-[10px] text-slate-400">
                            ({Math.round(item.confidence * 100)}% match)
                          </span>
                        </div>
                      ) : (
                        <span className="text-slate-400">No match</span>
                      )}
                    </td>
                    <td className="px-4 py-3 text-right">
                      <div className="flex items-center justify-end gap-2">
                        <button
                          type="button"
                          onClick={() => {
                            setSelectedItem(item);
                            setModalMode("resolve");
                            setMappingRole(item.inferred_role_id || "R001");
                          }}
                          className="rounded-md bg-indigo-50 px-2.5 py-1.5 text-xs font-semibold text-indigo-700 hover:bg-indigo-100 dark:bg-indigo-900/30 dark:text-indigo-300"
                        >
                          Resolve
                        </button>
                        <button
                          type="button"
                          onClick={() => {
                            setSelectedItem(item);
                            setModalMode("new");
                            setNewRoleTitle(item.unresolved_title);
                          }}
                          className="rounded-md border border-slate-300 px-2.5 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:text-slate-300"
                        >
                          Add as New Role
                        </button>
                        <button
                          type="button"
                          onClick={() => handleDismiss(item.id)}
                          className="rounded-md px-2 py-1.5 text-xs text-slate-400 hover:text-red-600"
                          title="Dismiss without mapping"
                        >
                          <XCircle size={15} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Resolution Modal */}
      {modalMode === "resolve" && selectedItem && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-xs p-4">
          <div className="w-full max-w-md rounded-xl border border-slate-200 bg-white p-6 shadow-xl dark:border-slate-800 dark:bg-slate-900">
            <h3 className="text-lg font-bold text-slate-900 dark:text-slate-100">
              Resolve Unrecognized Title
            </h3>
            <p className="mt-1 text-sm text-slate-500">
              Map <strong className="text-slate-900 dark:text-slate-100">&ldquo;{selectedItem.unresolved_title}&rdquo;</strong> to an existing published role.
            </p>

            <div className="mt-4 space-y-3">
              <label className="block text-xs font-medium text-slate-700 dark:text-slate-300">
                Select Target Canonical Role
              </label>
              <select
                value={mappingRole}
                onChange={(e) => setMappingRole(e.target.value)}
                className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
              >
                <option value="R001">R001 - Senior Software Engineer</option>
                <option value="R002">R002 - Staff Software Engineer</option>
                <option value="R014">R014 - Digital Marketing Strategist</option>
                <option value="R022">R022 - Technical Project Manager</option>
                <option value="R031">R031 - Principal Cloud Architect</option>
              </select>

              <div className="rounded-md bg-amber-50 p-3 text-xs text-amber-800 border border-amber-200">
                <Sparkles size={14} className="inline mr-1 text-amber-600" />
                This title will be permanently recorded in the role&apos;s <strong>Alternative Titles</strong> list for future automatic reconciliation.
              </div>
            </div>

            <div className="mt-6 flex justify-end gap-2">
              <button
                type="button"
                onClick={() => setModalMode(null)}
                className="rounded-md border border-slate-300 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={() => handleResolve(selectedItem.id, mappingRole)}
                className="rounded-md bg-indigo-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
              >
                Confirm & Learn Alias
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Add New Role Modal */}
      {modalMode === "new" && selectedItem && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-xs p-4">
          <div className="w-full max-w-md rounded-xl border border-slate-200 bg-white p-6 shadow-xl dark:border-slate-800 dark:bg-slate-900">
            <h3 className="text-lg font-bold text-slate-900 dark:text-slate-100">
              Create New Role from Unmatched Title
            </h3>
            <p className="mt-1 text-sm text-slate-500">
              Create a new draft role profile for <strong className="text-slate-900 dark:text-slate-100">&ldquo;{selectedItem.unresolved_title}&rdquo;</strong>.
            </p>

            <div className="mt-4 space-y-3">
              <label className="block text-xs font-medium text-slate-700 dark:text-slate-300">
                New Role Title
              </label>
              <input
                type="text"
                value={newRoleTitle}
                onChange={(e) => setNewRoleTitle(e.target.value)}
                className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
                placeholder="e.g. Senior Machine Learning Ops Engineer"
              />
            </div>

            <div className="mt-6 flex justify-end gap-2">
              <button
                type="button"
                onClick={() => setModalMode(null)}
                className="rounded-md border border-slate-300 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={() => handleAddNewRole(selectedItem.id, newRoleTitle)}
                className="rounded-md bg-indigo-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
              >
                Create Draft Role
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

