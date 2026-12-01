"use client";

import Link from "next/link";
import { useState } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { useAuth } from "@/lib/auth-context";
import { api } from "@/lib/api";

export function gapPathKey(userId: number | undefined, employeeId: string, roleId: string) {
  return ["gap-path", userId, employeeId, roleId] as const;
}

export function GapPathLink({ employeeId, roleId, pixelId, skillId }: {
  employeeId: string;
  roleId: string;
  pixelId?: string;
  skillId?: string;
}) {
  const client = useQueryClient();
  const { user } = useAuth();
  const [opening, setOpening] = useState(false);
  const query = new URLSearchParams();
  if (pixelId) query.set("pixel", pixelId);
  if (skillId) query.set("skill", skillId);
  const prefetch = () => {
    if (!user) return;
    void client.prefetchQuery({
      queryKey: gapPathKey(user.id, employeeId, roleId),
      queryFn: () => api.learning.gapPath(employeeId, roleId),
      staleTime: 15_000,
    });
  };
  return (
    <Link
      href={`/learning/path/${encodeURIComponent(employeeId)}/${encodeURIComponent(roleId)}${query.size ? `?${query}` : ""}`}
      onMouseEnter={prefetch}
      onFocus={prefetch}
      onNavigate={() => setOpening(true)}
      aria-busy={opening}
      className="inline-flex rounded-lg bg-indigo-600 px-3 py-2 text-xs font-semibold text-white hover:bg-indigo-700 active:bg-indigo-900"
    >
      {opening ? "Opening learning path…" : pixelId || skillId ? "Fulfil My Gap" : "Fulfil All My Gaps"}
    </Link>
  );
}
