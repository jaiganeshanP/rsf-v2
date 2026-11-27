"use client";

import Link from "next/link";
import { ArrowUpRight, ClipboardCheck, FileCheck2, ShieldCheck } from "lucide-react";
import { useAuth } from "@/lib/auth-context";

export default function ApprovalsPage() {
  const { user, isLoading, hasPermission } = useAuth();
  if (isLoading) return <p role="status">Loading approval workspaces…</p>;

  const workspaces = [
    {
      title: "Organisation mapping review",
      description: "Review imported role-skill requirements and proposals submitted by your organisation.",
      href: "/org/manage#mapping-review",
      icon: ClipboardCheck,
      allowed: hasPermission("mapping:propose"),
    },
    {
      title: "Generated framework approvals",
      description: "Review framework snapshots and record platform decisions.",
      href: "/admin#generated-framework-approvals",
      icon: FileCheck2,
      allowed: hasPermission("approval:write"),
    },
    {
      title: "Skill library approvals",
      description: "Review proposed additions and changes to the skill library.",
      href: "/library/approvals",
      icon: ShieldCheck,
      allowed: hasPermission("library:review") || user?.role === "platform_admin" || user?.role === "super_admin",
    },
  ].filter((workspace) => workspace.allowed);

  return (
    <main className="mx-auto max-w-5xl space-y-6">
      <header>
        <h1 className="text-2xl font-bold tracking-tight">Platform Governance</h1>
        <p className="mt-1 text-sm text-slate-600 dark:text-zinc-400">Open the review queue for the proposal you need to decide.</p>
      </header>
      {workspaces.length === 0 ? (
        <p role="status" className="rounded-xl border p-5 text-sm">No review workspaces are available for this account.</p>
      ) : (
        <ul className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {workspaces.map(({ title, description, href, icon: Icon }) => (
            <li key={href}>
              <Link href={href} className="group block h-full rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:border-indigo-400 dark:border-zinc-800 dark:bg-zinc-900">
                <Icon aria-hidden="true" className="h-5 w-5 text-indigo-600 dark:text-indigo-300" />
                <h2 className="mt-3 flex items-center justify-between gap-2 font-semibold">
                  {title}<ArrowUpRight aria-hidden="true" className="h-4 w-4 shrink-0 text-indigo-600 dark:text-indigo-300" />
                </h2>
                <p className="mt-2 text-sm text-slate-600 dark:text-zinc-400">{description}</p>
              </Link>
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}
