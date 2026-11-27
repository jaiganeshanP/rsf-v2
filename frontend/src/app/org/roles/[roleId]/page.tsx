"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { ProficiencyBadgeTooltip } from "@/components/ProficiencyBadgeTooltip";

export default function OrgRoleDetailPage() {
  const params = useParams<{ roleId: string }>();
  const roleId = params?.roleId || "";
  const { hasPermission } = useAuth();
  const canReadArchive = hasPermission("archive:read");

  const [skillTrendFilter, setSkillTrendFilter] = useState("");
  const [showArchivedPanel, setShowArchivedPanel] = useState(false);

  const roleQuery = useQuery({
    queryKey: ["org-role-detail", roleId, skillTrendFilter],
    queryFn: () => api.org.getRoleDetail(roleId, skillTrendFilter || undefined),
    enabled: Boolean(roleId),
  });

  const archivedQuery = useQuery({
    queryKey: ["org-role-archived", roleId],
    queryFn: () => api.org.getRoleArchivedSkills(roleId),
    enabled: Boolean(roleId) && showArchivedPanel && canReadArchive,
  });

  if (roleQuery.isLoading) {
    return <p className="text-sm text-slate-600">Loading organization role {roleId}…</p>;
  }

  if (roleQuery.isError || !roleQuery.data) {
    return (
      <div role="alert" className="rounded-xl border border-red-200 bg-red-50 p-6 text-sm text-red-900">
        {roleQuery.error instanceof Error ? roleQuery.error.message : "Unable to load role"}
      </div>
    );
  }

  const role = roleQuery.data;

  return (
    <div className="space-y-6">
      <div>
        <Link href="/org" className="text-xs font-medium text-indigo-700 hover:underline">
          ← Back to Organization Portal
        </Link>
      </div>

      {Boolean(role.responsibilities?.length) && (
        <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <h2 className="font-semibold text-slate-900">Role responsibilities</h2>
          <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-slate-700">
            {role.responsibilities?.map((responsibility) => <li key={responsibility}>{responsibility}</li>)}
          </ul>
        </section>
      )}
      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <span className="rounded bg-slate-100 px-2 py-0.5 font-mono text-xs font-semibold text-slate-700">
                {role.role_id}
              </span>
              <span className="rounded-full bg-indigo-50 px-2.5 py-0.5 text-xs font-medium text-indigo-700">
                {role.career_level}
              </span>
            </div>
            <h1 className="mt-2 text-2xl font-bold text-slate-900">{role.job_title}</h1>
            <p className="mt-1 text-sm text-slate-600">
              {role.company_name} · {role.department_name} · {role.industry}
            </p>
          </div>

          <div className="flex flex-col items-end gap-2">
            <span className="rounded-lg bg-emerald-50 px-3 py-1.5 text-sm font-semibold text-emerald-800">
              {role.active_skill_count} active skills
            </span>
            {/* Strategic HR Action Hub */}
            <div className="flex flex-wrap items-center gap-1.5 mt-1">
              <Link
                href={`/org?role_id=${encodeURIComponent(role.role_id)}&department_id=${encodeURIComponent(role.department_id || "")}&view=talent_match`}
                className="rounded-lg border border-indigo-200 bg-indigo-50 px-2.5 py-1 text-xs font-semibold text-indigo-700 hover:bg-indigo-100 transition shadow-xs inline-flex items-center gap-1"
                title="Search existing employees meeting this role's skill profile"
              >
                👥 Find Talent
              </Link>
              <Link
                href={`/planning?role_id=${encodeURIComponent(role.role_id)}&department_id=${encodeURIComponent(role.department_id || "")}&action=add_role`}
                className="rounded-lg border border-purple-200 bg-purple-50 px-2.5 py-1 text-xs font-semibold text-purple-700 hover:bg-purple-100 transition shadow-xs inline-flex items-center gap-1"
                title="Model headcount demand and include this role in strategic workforce scenarios"
              >
                📊 Add to Plan
              </Link>
              <Link
                href={`/planning?role_id=${encodeURIComponent(role.role_id)}&department_id=${encodeURIComponent(role.department_id || "")}&action=create_ijp&role=${encodeURIComponent(role.job_title)}`}
                className="rounded-lg border border-emerald-200 bg-emerald-50 px-2.5 py-1 text-xs font-semibold text-emerald-700 hover:bg-emerald-100 transition shadow-xs inline-flex items-center gap-1"
                title="Create an Internal Job Posting (IJP) with demand and skills prefilled from this framework"
              >
                💼 Create IJP
              </Link>
            </div>
            {role.archived_count > 0 && canReadArchive && (
              <button
                type="button"
                onClick={() => setShowArchivedPanel((prev) => !prev)}
                className="rounded-md border border-slate-300 bg-slate-50 px-3 py-1 text-xs font-medium text-slate-800 hover:bg-slate-100"
              >
                {showArchivedPanel
                  ? `Hide archived (${role.archived_count})`
                  : `+${role.archived_count} archived (view on request)`}
              </button>
            )}
            {role.archived_count > 0 && !canReadArchive && (
              <span className="rounded border border-slate-200 bg-slate-50 px-2.5 py-1 text-xs text-slate-500">
                +{role.archived_count} archived (archive:read required)
              </span>
            )}
          </div>
        </div>

        <div className="mt-4 flex flex-wrap items-center gap-3 border-t border-slate-100 pt-4 text-xs">
          <label htmlFor="detail-trend-filter" className="font-semibold text-slate-700">
            Skill Trend Filter:
          </label>
          <select
            id="detail-trend-filter"
            value={skillTrendFilter}
            onChange={(e) => setSkillTrendFilter(e.target.value)}
            className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs text-slate-900"
          >
            <option value="">All active trends</option>
            {["Current", "Emerging", "Declining"].map((t) => (
              <option key={t} value={t}>
                {t}
              </option>
            ))}
          </select>
        </div>

        {showArchivedPanel && canReadArchive && (
          <div className="mt-5 rounded-xl border border-slate-300 bg-slate-50 p-4 text-xs">
            <h2 className="font-semibold text-slate-900">
              Archived Skills (Read-only · Excluded from Active Gap Analysis)
            </h2>
            {archivedQuery.data && (
              <div className="mt-3 space-y-2">
                {archivedQuery.data.archived_skills.map((item) => (
                  <div
                    key={item.pixel_id}
                    className="rounded-lg border border-slate-200 bg-white p-3"
                  >
                    <div className="flex flex-wrap justify-between gap-2">
                      <span className="font-semibold text-slate-900">
                        {item.skill_name} ({item.pixel_id})
                      </span>
                      <span className="text-slate-600 flex items-center gap-1.5 flex-wrap">
                        <span>Last Level:</span>
                        <ProficiencyBadgeTooltip
                          level={item.last_required_level}
                          proficiencyName={item.last_required_proficiency_name}
                          roleName={role.job_title}
                          skillName={item.skill_name}
                          variant="pill"
                          align="left"
                        />
                        <span>· {item.requirement_type} · Archived {item.archived_on}</span>
                      </span>
                    </div>
                    <p className="mt-1 text-slate-700">
                      <strong>{item.archive_reason_category}:</strong> {item.archive_reason}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </section>

      <section className="space-y-4">
        {role.categories.map((cat) => (
          <div key={cat.category} className="rounded-xl border border-slate-200 bg-white shadow-sm">
            <div className="border-b border-slate-200 bg-slate-50 px-5 py-3 text-sm font-semibold text-slate-900">
              {cat.category} ({cat.skills.length})
            </div>
            <div className="divide-y divide-slate-200">
              {cat.skills.map((s) => (
                <div key={s.pixel_id} className="flex flex-wrap items-start justify-between gap-4 p-4 text-xs">
                  <div className="max-w-2xl space-y-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="text-sm font-semibold text-slate-900">{s.skill_name}</span>
                      <span className="font-mono text-slate-500">{s.pixel_id}</span>
                      <span className="rounded-full border border-slate-200 px-2 py-0.5 font-medium">
                        {s.requirement_type}
                      </span>
                      <span className="rounded-full border border-slate-200 px-2 py-0.5">
                        {s.importance}
                      </span>
                    </div>
                    <p className="text-slate-600">{s.definition}</p>
                    {hasPermission("mapping:propose")&&<Link className="text-indigo-600 underline" href={`/org/manage?pixel_id=${encodeURIComponent(s.pixel_id)}`}>Review or manage this mapping</Link>}
                  </div>
                  <div className="text-right space-y-1">
                    <div className="flex justify-end">
                      <ProficiencyBadgeTooltip
                        level={s.required_level}
                        proficiencyName={s.required_proficiency_name}
                        roleName={role.job_title}
                        skillName={s.skill_name}
                        descriptor={s.level_descriptor ?? undefined}
                        variant="pill"
                        align="right"
                      />
                    </div>
                    <p className="text-slate-700">
                      {s.skill_trend} ({s.confidence_score.toFixed(2)}) ·{" "}
                      <span className="text-amber-800">{s.evidence_label}</span>
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        ))}
      </section>
    </div>
  );
}

