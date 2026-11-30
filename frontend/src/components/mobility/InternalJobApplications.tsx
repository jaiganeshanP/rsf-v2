"use client";

import { useState } from "react";
import Link from "next/link";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";

export function InternalJobApplications({ userId }: { userId: number }) {
  const [postingId, setPostingId] = useState(0);
  const queryClient = useQueryClient();
  const postings = useQuery({
    queryKey: ["internal-jobs-for-review", userId],
    queryFn: () => api.internalJobs.list({ status_filter: "Published" }),
    retry: false,
  });
  const applicationsKey = ["internal-job-applications", userId, postingId];
  const applications = useQuery({
    queryKey: applicationsKey,
    queryFn: () => api.internalJobs.postingApplications(postingId),
    enabled: Boolean(postingId),
    retry: false,
  });
  const decision = useMutation({
    mutationFn: ({ applicationId, status, notes }: { applicationId: number; status: string; notes: string }) =>
      api.internalJobs.decideApplication(applicationId, status, notes),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: applicationsKey }),
  });
  const input = "rounded-md border bg-white p-2 text-sm dark:border-slate-700 dark:bg-slate-900";

  return (
    <section className="mt-5 space-y-3 rounded-2xl border bg-white p-5 dark:border-slate-700 dark:bg-slate-900">
      <h2 className="font-semibold">Internal job applications</h2>
      {postings.isPending && <p role="status" className="motion-safe:animate-pulse text-sm">Loading vacancies…</p>}
      {postings.isError && (
        <p role="alert" className="text-sm">{postings.error.message}{" "}
          <button type="button" className="underline" onClick={() => postings.refetch()}>Retry vacancies</button>
        </p>
      )}
      <label className="flex flex-wrap items-center gap-2 text-sm">
        Published vacancy
        <select className={input} value={postingId} disabled={decision.isPending} onChange={(event) => {
          setPostingId(Number(event.target.value));
          decision.reset();
        }}>
          <option value={0}>Choose vacancy</option>
          {postings.data?.postings.map((posting) => (
            <option key={posting.id} value={posting.id}>{posting.title} · {posting.department}</option>
          ))}
        </select>
      </label>
      {applications.isFetching && <p role="status" className="motion-safe:animate-pulse text-sm">Loading applications…</p>}
      {applications.isError && (
        <p role="alert" className="text-sm">{applications.error.message}{" "}
          <button type="button" className="underline" onClick={() => applications.refetch()}>Retry applications</button>
        </p>
      )}
      {decision.isError && <p role="alert" className="text-sm text-rose-700">{decision.error.message}</p>}
      {decision.isSuccess && <p role="status" className="text-sm">Application decision saved.</p>}
      {applications.data?.applications.length === 0 && <p className="text-sm">No applications for this vacancy.</p>}
      {applications.data?.applications.map((row) => (
        <article key={row.id} className="space-y-2 border-t pt-3 text-sm dark:border-slate-700">
          <p><strong>{row.employee_name}</strong> · {row.status.replaceAll("_", " ")}</p>
          {row.match_readiness_percent !== null && <p>Readiness at application {row.match_readiness_percent}%</p>}
          {row.notes && <p>{row.notes}</p>}
          {row.transfer_decision_id ? (
            <p>Career move {row.transfer_status?.toLowerCase()}{" "}
              <Link href="/mobility?tab=governance" className="underline">Open governance queue</Link>
            </p>
          ) : (
            <form className="flex flex-wrap items-end gap-2" onSubmit={(event) => {
              event.preventDefault();
              const data = new FormData(event.currentTarget);
              decision.mutate({ applicationId: row.id, status: String(data.get("status")), notes: String(data.get("notes")) });
            }}>
              <label className="grid gap-1">Decision
                <select className={input} name="status" required defaultValue="">
                  <option value="" disabled>Choose decision</option>
                  <option value="Under_Review">Under review</option>
                  <option value="Shortlisted">Shortlist</option>
                  <option value="Selected">Select</option>
                  <option value="Rejected">Reject</option>
                </select>
              </label>
              <label className="grid gap-1">Review notes
                <input className={input} name="notes" defaultValue={row.hr_notes ?? ""} />
              </label>
              <button type="submit" className={input} disabled={decision.isPending}>
                {decision.isPending && decision.variables?.applicationId === row.id ? "Saving…" : "Save decision"}
              </button>
            </form>
          )}
        </article>
      ))}
    </section>
  );
}
