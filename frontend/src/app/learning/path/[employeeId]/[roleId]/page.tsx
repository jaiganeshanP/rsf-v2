"use client";

import { useState } from "react";
import Link from "next/link";
import { useParams, useSearchParams, useRouter } from "next/navigation";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ChevronDown, PlayCircle } from "lucide-react";
import { api, type PixelEducationalReelOut } from "@/lib/api";
import { EducationalReelsModal } from "@/components/learning/EducationalReelsModal";
import { EducationalReelsCard } from "@/components/learning/EducationalReelsCard";
import { useAuth } from "@/lib/auth-context";
import { gapPathKey } from "@/components/GapPathLink";
import { Card, CollapsibleCard } from "@/components/ui/Card";

export default function LearningPathPage() {
  const { employeeId, roleId } = useParams<{ employeeId: string; roleId: string }>();
  const search = useSearchParams();
  const pixelId = search.get("pixel");
  const skillId = search.get("skill");
  const router = useRouter();
  const client = useQueryClient();
  const { user, isLoading, hasPermission } = useAuth();
  const [collapsedItems, setCollapsedItems] = useState<Record<string, boolean>>({});
  const [activeReel, setActiveReel] = useState<PixelEducationalReelOut | null>(null);
  const [showVideoCatalog, setShowVideoCatalog] = useState(false);
  const toggleItem = (pixel: string) =>
    setCollapsedItems((prev) => ({ ...prev, [pixel]: !prev[pixel] }));
  const key = gapPathKey(user?.id, employeeId, roleId);
  const matches = (item: { pixel_id: string; skill_id: string }) =>
    (!pixelId || item.pixel_id === pixelId) && (!skillId || item.skill_id === skillId);
  const lookup = useQuery({
    queryKey: key,
    queryFn: () => api.learning.gapPath(employeeId, roleId),
    enabled: Boolean(user),
    staleTime: 15_000,
  });
  const pixelVideos = useQuery({
    queryKey: ["educational-reels", "All", 24],
    queryFn: () => api.pixelCourses.getReels(undefined, 24),
    enabled: Boolean(user && lookup.data?.items.some(item => matches(item) && !item.reel)),
    staleTime: 60_000,
  });
  const needsPlan = Boolean(
    (user?.employee_id === employeeId || hasPermission("learning:manage")) &&
    lookup.data && !lookup.data.plan_id && lookup.data.items.some(matches),
  );
  const provision = useQuery({
    queryKey: [...key, "provision"],
    queryFn: async () => {
      const path = await api.learning.gapPath(employeeId, roleId, true);
      client.setQueryData(key, path);
      return path;
    },
    enabled: Boolean(user && needsPlan),
    retry: false,
    staleTime: 0,
  });
  const complete = useMutation({
    mutationFn: ({ planId, itemId }: { planId: number; itemId: number }) =>
      api.learning.updateItemStatus(planId, itemId, "completed"),
    onSuccess: () => client.invalidateQueries({ queryKey: key }),
  });
  const assess = useMutation({
    mutationFn: (pixel: string) => api.learning.gapAssessment(employeeId, roleId, pixel),
    onSuccess: ({ attempt_uid, status }) =>
      router.push(`/assessments/${attempt_uid}${status === "UNDER_REVIEW" ? "/result" : ""}`),
  });

  if (isLoading) return <p role="status">Loading learning path…</p>;
  if (!user) return <Link href={`/login?from=${encodeURIComponent(`/learning/path/${employeeId}/${roleId}?${search}`)}`}>Sign in</Link>;
  if (lookup.isPending || provision.isFetching) return <p role="status">Loading learning path…</p>;
  const error = lookup.error || (needsPlan && provision.error);
  if (error) return <p role="alert">{error.message}</p>;
  const path = lookup.data;
  if (!path) return null;
  const pathItems = Array.isArray(path.items) ? path.items : [];
  const completedAlternatives = new Map<string, string>();
  for (const item of pathItems) {
    if (item.alternative_group && item.learning_complete && !completedAlternatives.has(item.alternative_group)) {
      completedAlternatives.set(item.alternative_group, item.pixel_id);
    }
  }
  const items = pathItems.filter(item => {
    if (!matches(item)) return false;
    if (pixelId || skillId || !item.alternative_group) return true;
    const completed = completedAlternatives.get(item.alternative_group);
    return completed ? item.pixel_id === completed : item.alternative_recommended;
  });
  const resources = new Map<string, string>();
  for (const item of items) {
    for (const resource of item.resources ?? []) {
      if (resource.url && /^https?:\/\//i.test(resource.url)) resources.set(resource.url, resource.title);
    }
  }
  const learner = user.employee_id === employeeId;
  const generalReel = pixelVideos.data?.find(reel =>
    /^[\w-]{11}$/.test(reel.reel_id) || /^https?:\/\//i.test(reel.reel_url),
  );

  return (
    <main className="mx-auto max-w-5xl space-y-6 p-4 sm:p-6">
      <Card elevated className="space-y-2">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <Link className="text-sm text-indigo-700 underline hover:opacity-80" href={`/org/gaps/${employeeId}/${roleId}`}>
            View gaps and readiness
          </Link>
          {(pixelId || skillId) && (
            <Link className="text-sm text-indigo-700 underline hover:opacity-80" href={`/learning/path/${employeeId}/${roleId}`}>
              View all gaps
            </Link>
          )}
        </div>
        <h1 className="text-2xl font-bold text-[var(--rsf-text-primary)]">Learning Path to {path.target_role_title}</h1>
        <div className="flex flex-wrap items-center gap-3 text-xs font-medium text-[var(--rsf-text-secondary)]">
          {path.role_progress && (
            <span className="rounded-full border border-[var(--rsf-border)] bg-[var(--rsf-card)] px-3 py-1">
              {path.role_progress.verified} of {path.role_progress.required} role requirements verified
            </span>
          )}
          <span className="rounded-full border border-[var(--rsf-border)] bg-[var(--rsf-card)] px-3 py-1">
            {items.filter(item => item.learning_complete).length} of {items.length} outstanding learning items complete
          </span>
        </div>
      </Card>
      {!items.length && (
        <Card className="text-center text-sm text-[var(--rsf-text-secondary)]">
          No outstanding learning for this selection.
        </Card>
      )}
      {(complete.error || assess.error) && <p role="alert">{(complete.error || assess.error)?.message}</p>}
      {[1, 2, 3].map(stage => {
        const stageItems = items.filter(item => item.stage === stage);
        if (!stageItems.length) return null;
        return (
          <section key={stage} className="space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold text-[var(--rsf-text-primary)]">Stage {stage}</h2>
              <span className="rounded-full bg-[var(--rsf-accent-soft)] px-2.5 py-0.5 text-xs font-semibold text-[var(--rsf-accent-text)]">
                {stageItems.length} {stageItems.length === 1 ? "skill" : "skills"}
              </span>
            </div>
            <div
              className={
                stageItems.length > 1
                  ? "grid gap-4 grid-cols-[repeat(auto-fit,minmax(min(100%,22rem),1fr))]"
                  : "space-y-3"
              }
            >
              {stageItems.map(item => {
                const isCollapsed = Boolean(collapsedItems[item.pixel_id]);
                const reel = item.reel ?? generalReel;
                const canEmbed = reel && /^[\w-]{11}$/.test(reel.reel_id);
                return (
                  <article
                    key={item.pixel_id}
                    className="rsf-card-lift flex flex-col justify-between space-y-3 rounded-2xl border border-[var(--rsf-border)]/90 bg-[var(--rsf-card)] p-5 text-[var(--rsf-text-primary)] shadow-[0_2px_10px_-4px_rgba(48,41,37,0.06)]"
                  >
                    <div className="space-y-2.5">
                      <div className="flex items-start justify-between gap-2">
                        <div>
                          <h3 className="font-semibold text-base">{item.skill_name} · {item.importance}</h3>
                          <p className="text-sm text-[var(--rsf-text-secondary)]">
                            Verified proficiency {item.current_level ? `L${item.current_level}` : "unassessed"} · Required L{item.required_level}
                          </p>
                        </div>
                        <button
                          type="button"
                          onClick={() => toggleItem(item.pixel_id)}
                          aria-expanded={!isCollapsed}
                          aria-label={isCollapsed ? `Expand ${item.skill_name} details` : `Collapse ${item.skill_name} details`}
                          className="inline-flex items-center gap-1 rounded-lg border border-[var(--rsf-border)] px-2 py-1 text-xs font-semibold text-[var(--rsf-text-secondary)] hover:border-[var(--rsf-accent-border)] cursor-pointer shrink-0"
                        >
                          <span>{isCollapsed ? "Expand" : "Collapse"}</span>
                          <ChevronDown className={`h-3.5 w-3.5 transition-transform duration-200 ${!isCollapsed ? "rotate-180" : ""}`} />
                        </button>
                      </div>

                      {item.alternative_group && (
                        <div className="flex flex-wrap gap-2 text-sm">
                          <span>Choose one skill:</span>
                          {path.items.filter(option => option.alternative_group === item.alternative_group && option.pixel_id !== item.pixel_id).map(option => (
                            <Link key={option.pixel_id} className="text-indigo-700 underline"
                              href={`?pixel=${encodeURIComponent(option.pixel_id)}&skill=${encodeURIComponent(option.skill_id)}`}>
                              {option.skill_name}
                            </Link>
                          ))}
                        </div>
                      )}
                      {item.prerequisites.map(prerequisite => {
                        const dependency = path.items.find(candidate => candidate.skill_id === prerequisite);
                        return dependency && (
                          <Link key={prerequisite} className="block text-sm text-indigo-700 underline"
                            href={`?pixel=${encodeURIComponent(dependency.pixel_id)}&skill=${encodeURIComponent(dependency.skill_id)}`}>
                            Prerequisite: {dependency.skill_name}
                          </Link>
                        );
                      })}

                      <div
                        className={`grid transition-[grid-template-rows,opacity] duration-200 ease-out motion-reduce:transition-none ${
                          !isCollapsed ? "grid-rows-[1fr] opacity-100" : "grid-rows-[0fr] opacity-0 pointer-events-none"
                        }`}
                      >
                        <div className="overflow-hidden space-y-2">
                          <ul className="space-y-1 text-sm text-[var(--rsf-text-secondary)]">
                            {item.milestones.map(milestone => (
                              <li key={milestone.level}>
                                <strong className="text-[var(--rsf-text-primary)]">L{milestone.level}</strong>
                                {milestone.learning_outcomes.length ? ` · ${milestone.learning_outcomes.join(" · ")}` : " · Practice and document a role-relevant exercise"}
                              </li>
                            ))}
                          </ul>
                          {items.length === 1 && (item.resources ?? []).length > 0 && (
                            <div className="space-y-1">
                            <h4 className="text-sm font-semibold">Learning resources</h4>
                            <ul className="space-y-1 text-sm text-[var(--rsf-text-secondary)]">
                              {item.resources.map(resource => (
                                <li key={resource.url || resource.title}>
                                  {resource.url && /^https?:\/\//i.test(resource.url) ? (
                                    <a className="text-indigo-700 underline" href={resource.url} target="_blank" rel="noreferrer">{resource.title}</a>
                                  ) : resource.title}
                                </li>
                              ))}
                            </ul>
                            </div>
                          )}
                        </div>
                      </div>
                    </div>

                    <div className="space-y-2 border-t border-[var(--rsf-border)]/60 pt-3">
                      <h4 className="text-sm font-semibold">{item.reel ? "Pixel video for this skill" : "From the Pixel video catalog"}</h4>
                      {reel && canEmbed ? (
                        <button
                          type="button"
                          onClick={() => setActiveReel(reel)}
                          className="flex w-full max-w-lg items-center gap-3 rounded-lg border border-[var(--rsf-border)] p-2 text-left text-sm hover:bg-[var(--rsf-accent-soft)]"
                        >
                          <img src={`https://img.youtube.com/vi/${reel.reel_id}/mqdefault.jpg`} alt="" width={128} height={72} loading="lazy" className="w-24 shrink-0 rounded object-cover sm:w-32" />
                          <span className="min-w-0 space-y-1">
                            <span className="line-clamp-2 block font-medium">{reel.description || reel.category}</span>
                            <span className="flex items-center gap-1 font-semibold text-indigo-700">
                              <PlayCircle className="h-4 w-4" /> {item.reel ? "Watch Flix Video" : "Watch catalog video"}
                            </span>
                          </span>
                        </button>
                      ) : reel && /^https?:\/\//i.test(reel.reel_url) ? (
                        <a href={reel.reel_url} target="_blank" rel="noreferrer" className="block text-sm font-semibold text-indigo-700 underline">
                          {reel.description || `Watch ${reel.category} video`}
                        </a>
                      ) : (
                        <p className="text-sm text-[var(--rsf-text-secondary)]" role="status">
                          {pixelVideos.isPending ? "Loading Pixel videos…" : pixelVideos.isError ? "Pixel videos could not be loaded." : "The Pixel catalog has no videos available."}
                        </p>
                      )}
                      <a href="#pixel-video-catalog" onClick={() => setShowVideoCatalog(true)} className="inline-block text-sm font-semibold text-indigo-700 underline">
                        Browse Pixel videos
                      </a>
                    </div>
                    <div className="pt-2 flex flex-wrap items-center gap-3">
                        {learner && path.plan_id && item.item_id && (item.learning_complete ? (
                          <div className="flex flex-wrap items-center gap-3">
                            {item.assessment && item.assessment.status !== "IN_PROGRESS" && (
                              <Link className="text-sm text-indigo-700 underline" href={`/assessments/${item.assessment.attempt_uid}/result`}>
                                {item.assessment.status === "UNDER_REVIEW" ? "View pending review" : "View assessment feedback"}
                              </Link>
                            )}
                            {item.assessment?.status !== "UNDER_REVIEW" && item.prerequisites.length === 0 && (
                              <button type="button" disabled={assess.isPending} className="rounded-lg bg-indigo-600 px-3 py-2 text-sm font-semibold text-white cursor-pointer" onClick={() => assess.mutate(item.pixel_id)}>
                                {assess.isPending && assess.variables === item.pixel_id ? "Opening assessment…" :
                                  item.assessment?.status === "FAILED" ? "Retry assessment" : "Open assessment"}
                              </button>
                            )}
                          </div>
                        ) : (
                          <button type="button" disabled={complete.isPending} className="rounded-lg bg-indigo-600 px-3 py-2 text-sm font-semibold text-white cursor-pointer" onClick={() => complete.mutate({ planId: path.plan_id!, itemId: item.item_id! })}>
                            {complete.isPending && complete.variables?.itemId === item.item_id ? "Saving…" : "Mark learning complete"}
                          </button>
                        ))}
                    </div>
                  </article>
                );
              })}
            </div>
          </section>
        );
      })}
      {items.length > 1 && resources.size > 0 && (
        <CollapsibleCard title="Learning resources" defaultExpanded={true}>
          <ul className="list-disc pl-5 space-y-1">
            {[...resources].map(([url, title]) => (
              <li key={url}><a className="text-indigo-700 underline" href={url} target="_blank" rel="noreferrer">{title}</a></li>
            ))}
          </ul>
        </CollapsibleCard>
      )}
      <section id="pixel-video-catalog" className="scroll-mt-24">
        {showVideoCatalog && <EducationalReelsCard compact title="Pixel video catalog" />}
      </section>
      {activeReel && <EducationalReelsModal reel={activeReel} onClose={() => setActiveReel(null)} />}
    </main>
  );
}
