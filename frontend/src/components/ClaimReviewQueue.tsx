"use client";
import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

export function ClaimReviewQueue() {
  const { hasPermission } = useAuth();
  const allowed = hasPermission("assessment:validate");
  const queue = useQuery({queryKey: ["claim-review-queue"], queryFn: api.claimReviewQueue, enabled: allowed});
  const [levels, setLevels] = useState<Record<string, number>>({});
  const [evidence, setEvidence] = useState<Record<string, string>>({});
  const [message, setMessage] = useState("");
  const [pending, setPending] = useState<string | null>(null);
  if (!allowed) return null;
  return <section className="rounded-xl border border-slate-300 p-4 dark:border-slate-700">
    <h2 className="font-semibold">Employee skill validation requests</h2>
    <p className="my-2 text-sm">Review the evidence independently before recording a verified proficiency level.</p>
    {message && <p role="status">{message}</p>}
    {queue.isError && <p role="alert">Unable to load validation requests.</p>}
    {queue.data?.length === 0 && <p className="text-sm">No pending requests.</p>}
    {queue.data?.map(claim => <form key={claim.claim_uid} className="my-3 space-y-2 border-t p-3" onSubmit={async event => {
      event.preventDefault(); setPending(claim.claim_uid);
      try { await api.validateClaim(claim.claim_uid, levels[claim.claim_uid], evidence[claim.claim_uid]); await queue.refetch(); setMessage("Validation recorded. Role gaps and readiness will use the new verified result."); }
      catch (error) { setMessage(error instanceof Error ? error.message : "Validation failed"); }
      finally { setPending(null); }
    }}>
      <p>{claim.employee_id} · {claim.skill_id} · Claimed L{claim.claimed_level}</p>
      <p className="text-sm whitespace-pre-wrap">{claim.evidence || "No evidence summary supplied"}</p>
      <label className="block">Assessed level <select required value={levels[claim.claim_uid] || ""} onChange={event => setLevels({...levels, [claim.claim_uid]: Number(event.target.value)})} className="rounded border p-2 dark:bg-slate-900"><option value="">Select independently assessed level</option>{[1,2,3,4,5].map(level => <option key={level} value={level}>L{level}</option>)}</select></label>
      <label className="block">Assessment evidence <textarea required minLength={10} maxLength={10000} value={evidence[claim.claim_uid] || ""} onChange={event => setEvidence({...evidence, [claim.claim_uid]: event.target.value})} className="block w-full rounded border p-2 dark:bg-slate-900" /></label>
      <button disabled={pending !== null} className="rounded bg-indigo-600 px-3 py-2 text-white">{pending === claim.claim_uid ? "Recording…" : "Record validated proficiency"}</button>
    </form>)}
  </section>;
}
