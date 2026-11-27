"use client";

import { use, useState } from "react";
import Link from "next/link";
import {
  ArrowLeft,
  Briefcase,
  Calendar,
  CheckCircle2,
  ChevronRight,
  Edit3,
  Layers,
  Plus,
  Save,
  Trash2,
  RotateCcw,
  Upload,
  Sparkles,
  Archive,
  Compass,
  AlertTriangle,
  FileSpreadsheet,
} from "lucide-react";
import { useAuth } from "@/lib/auth-context";

interface SkillMapping {
  pixel_id: string;
  skill_id: string;
  skill_name: string;
  category: string;
  required_level: number;
  requirement_type: "Mandatory" | "Preferred" | "Optional" | "Developmental" | "Legacy only";
  importance: "Critical" | "High" | "Medium" | "Low";
  trend: "Emerging" | "Current" | "Declining" | "Archived";
  why_needed: string;
  change_reason?: string;
  status: "Active" | "Archived";
}

interface RoleDetail {
  id: string;
  title: string;
  alternative_titles: string[];
  department: string;
  job_family: string;
  career_level: string;
  experience: string;
  summary: string;
  responsibilities: string[];
  outcomes: string[];
  next_review_date: string;
  status: "Published" | "Draft" | "Archived";
  mappings: SkillMapping[];
}

const DEFAULT_ROLE: RoleDetail = {
  id: "R001",
  title: "Senior Software Engineer",
  alternative_titles: ["Senior Backend Engineer", "Sr. Full Stack Developer", "Lead Application Developer"],
  department: "Engineering",
  job_family: "Software Engineering",
  career_level: "Senior (L4)",
  experience: "5+ years backend system architecture, API design, and distributed persistence",
  summary: "Architects, scales, and maintains mission-critical backend services and cross-service data pipelines.",
  responsibilities: [
    "Design and deploy fault-tolerant microservices and asynchronous processing pipelines",
    "Conduct thorough code and design reviews enforcing testability and security guidelines",
    "Lead database query optimization, indexing strategies, and zero-downtime schema migrations",
    "Mentor junior and mid-level software engineers through pairing and architectural guidance",
  ],
  outcomes: [
    "Maintain 99.99% availability across production API gateways",
    "Reduce p99 service response latency below 50ms across core microservices",
    "Execute automated test suites with >85% branch coverage on CI/CD pipelines",
  ],
  next_review_date: "2027-03-31",
  status: "Published",
  mappings: [
    {
      pixel_id: "PX-1001",
      skill_id: "S001",
      skill_name: "SQL & Relational Databases",
      category: "Databases",
      required_level: 4,
      requirement_type: "Mandatory",
      importance: "Critical",
      trend: "Current",
      why_needed: "Core data storage, query optimization, and transaction consistency.",
      status: "Active",
    },
    {
      pixel_id: "PX-1002",
      skill_id: "S002",
      skill_name: "FastAPI / Python Microservices",
      category: "Frameworks & Backend",
      required_level: 4,
      requirement_type: "Mandatory",
      importance: "High",
      trend: "Current",
      why_needed: "Primary backend service framework powering asynchronous client endpoints.",
      status: "Active",
    },
    {
      pixel_id: "PX-1003",
      skill_id: "S003",
      skill_name: "Docker & Container Orchestration",
      category: "DevOps & Infrastructure",
      required_level: 3,
      requirement_type: "Preferred",
      importance: "High",
      trend: "Current",
      why_needed: "Build portable development artifacts and configure cluster container specs.",
      status: "Active",
    },
    {
      pixel_id: "PX-1004",
      skill_id: "S004",
      skill_name: "Vector Databases & Semantic Search",
      category: "AI & Emerging Tech",
      required_level: 3,
      requirement_type: "Optional",
      importance: "Medium",
      trend: "Emerging",
      why_needed: "Integrating RAG workflows and hybrid embedding searches into core products.",
      status: "Active",
    },
    {
      pixel_id: "PX-1005",
      skill_id: "S005",
      skill_name: "Legacy SOAP / XML Web Services",
      category: "Integration",
      required_level: 2,
      requirement_type: "Legacy only",
      importance: "Low",
      trend: "Declining",
      why_needed: "Maintaining backward compatibility with historical third-party banking connectors.",
      status: "Archived",
    },
  ],
};

export default function RoleDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const { user } = useAuth();
  const [role, setRole] = useState<RoleDetail>({ ...DEFAULT_ROLE, id });
  const [isEditing, setIsEditing] = useState(false);
  const [showArchived, setShowArchived] = useState(false);
  const [notice, setNotice] = useState("");

  // Modals
  const [showAddSkillModal, setShowAddSkillModal] = useState(false);
  const [showArchiveModal, setShowArchiveModal] = useState<SkillMapping | null>(null);
  const [archiveReasonCategory, setArchiveReasonCategory] = useState("End of life");
  const [archiveReasonText, setArchiveReasonText] = useState("");

  // New Skill Form
  const [newSkillName, setNewSkillName] = useState("");
  const [newRequiredLevel, setNewRequiredLevel] = useState(3);
  const [newReqType, setNewReqType] = useState<SkillMapping["requirement_type"]>("Mandatory");
  const [newImportance, setNewImportance] = useState<SkillMapping["importance"]>("High");
  const [newTrend, setNewTrend] = useState<SkillMapping["trend"]>("Current");
  const [newWhyNeeded, setNewWhyNeeded] = useState("");
  const [newChangeReason, setNewChangeReason] = useState("");

  const activeMappings = role.mappings.filter((m) => m.status === "Active");
  const archivedMappings = role.mappings.filter((m) => m.status === "Archived");
  const displayedMappings = showArchived ? role.mappings : activeMappings;

  const handleSaveRole = () => {
    setIsEditing(false);
    setNotice("Role details saved successfully.");
  };

  const handleAddSkill = (asDraft = false) => {
    if (!newSkillName.trim()) return;
    const newPixelId = `PX-${Math.floor(1000 + Math.random() * 9000)}`;
    const newMap: SkillMapping = {
      pixel_id: newPixelId,
      skill_id: `S${Math.floor(100 + Math.random() * 900)}`,
      skill_name: newSkillName,
      category: "Technical Capabilities",
      required_level: newRequiredLevel,
      requirement_type: newReqType,
      importance: newImportance,
      trend: newTrend,
      why_needed: newWhyNeeded || "Standard competency requirement for role execution.",
      change_reason: newChangeReason || "Added during quarterly skill refresh.",
      status: "Active",
    };
    setRole((prev) => ({
      ...prev,
      mappings: [...prev.mappings, newMap],
    }));
    setShowAddSkillModal(false);
    setNotice(
      asDraft
        ? `Added ${newSkillName} as a Draft mapping awaiting approval.`
        : `Skill mapping ${newPixelId} (${newSkillName}) added.`
    );
    // Reset
    setNewSkillName("");
    setNewWhyNeeded("");
    setNewChangeReason("");
  };

  const handleArchiveMapping = () => {
    if (!showArchiveModal) return;
    if (!archiveReasonText.trim()) {
      alert("Please provide a reason for archiving this skill requirement.");
      return;
    }

    setRole((prev) => ({
      ...prev,
      mappings: prev.mappings.map((m) =>
        m.pixel_id === showArchiveModal.pixel_id
          ? {
              ...m,
              status: "Archived",
              requirement_type: "Legacy only",
              trend: "Archived",
              change_reason: `[${archiveReasonCategory}] ${archiveReasonText}`,
            }
          : m
      ),
    }));

    setNotice(`Skill mapping ${showArchiveModal.pixel_id} archived (Reason: ${archiveReasonCategory}). Pixel ID preserved in history.`);
    setShowArchiveModal(null);
    setArchiveReasonText("");
  };

  const handleRestoreMapping = (pixelId: string) => {
    setRole((prev) => ({
      ...prev,
      mappings: prev.mappings.map((m) =>
        m.pixel_id === pixelId
          ? {
              ...m,
              status: "Active",
              requirement_type: "Optional",
              trend: "Declining",
            }
          : m
      ),
    }));
    setNotice(`Skill mapping ${pixelId} restored as Active (Default: Optional / Declining).`);
  };

  const handleSubmitForApproval = () => {
    setNotice(`Role ${role.id} (${role.title}) submitted to HR Approvals queue.`);
  };

  return (
    <div className="mx-auto max-w-7xl space-y-6 p-6">
      {/* Breadcrumbs & Action Bar */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <div className="flex items-center gap-2 text-sm text-slate-500">
            <Link href="/roles" className="hover:underline">Job Roles</Link>
            <ChevronRight size={14} />
            <span className="font-mono text-xs">{role.id}</span>
          </div>
          <h1 className="mt-1 text-2xl font-bold tracking-tight text-slate-900 dark:text-slate-100 flex items-center gap-2">
            {role.title}
            <span
              className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${
                role.status === "Published"
                  ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                  : "bg-amber-50 text-amber-700 border border-amber-200"
              }`}
            >
              {role.status}
            </span>
          </h1>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <Link
            href={`/moves?from=${role.id}`}
            className="flex items-center gap-1.5 rounded-md border border-indigo-200 bg-indigo-50 px-3 py-1.5 text-xs font-semibold text-indigo-700 hover:bg-indigo-100 dark:border-indigo-800 dark:bg-indigo-950 dark:text-indigo-300"
          >
            <Compass size={14} /> Plan a move from this role
          </Link>
          <button
            type="button"
            onClick={handleSubmitForApproval}
            className="rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
          >
            Submit role for approval
          </button>
          {isEditing ? (
            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => setIsEditing(false)}
                className="rounded-md border border-slate-300 px-3 py-1.5 text-xs font-medium text-slate-600 hover:bg-slate-50"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={handleSaveRole}
                className="flex items-center gap-1 rounded-md bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
              >
                <Save size={14} /> Save Changes
              </button>
            </div>
          ) : (
            <button
              type="button"
              onClick={() => setIsEditing(true)}
              className="flex items-center gap-1 rounded-md bg-slate-900 px-3 py-1.5 text-xs font-semibold text-white hover:bg-slate-800 dark:bg-slate-100 dark:text-slate-900"
            >
              <Edit3 size={14} /> Edit Role
            </button>
          )}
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

      {/* Role Profile Details */}
      <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs dark:border-slate-800 dark:bg-slate-900 space-y-4">
        <h2 className="text-base font-bold text-slate-900 dark:text-slate-100">Role Specifications</h2>

        <div className="grid gap-4 md:grid-cols-3 text-xs">
          <div>
            <span className="font-semibold text-slate-500">Department:</span>
            <p className="text-sm font-medium text-slate-800 dark:text-slate-200">{role.department}</p>
          </div>
          <div>
            <span className="font-semibold text-slate-500">Job Family:</span>
            <p className="text-sm font-medium text-slate-800 dark:text-slate-200">{role.job_family}</p>
          </div>
          <div>
            <span className="font-semibold text-slate-500">Career Level:</span>
            <p className="text-sm font-medium text-slate-800 dark:text-slate-200">{role.career_level}</p>
          </div>
          <div>
            <span className="font-semibold text-slate-500">Next Review Date:</span>
            <p className="text-sm font-medium text-slate-800 dark:text-slate-200">{role.next_review_date}</p>
          </div>
          <div className="md:col-span-2">
            <span className="font-semibold text-slate-500">Alternative Titles / Aliases:</span>
            <div className="flex flex-wrap gap-1.5 mt-1">
              {role.alternative_titles.map((alt) => (
                <span
                  key={alt}
                  className="rounded bg-slate-100 px-2 py-0.5 text-xs text-slate-700 dark:bg-slate-800 dark:text-slate-300"
                >
                  {alt}
                </span>
              ))}
            </div>
          </div>
        </div>

        <div className="border-t border-slate-100 pt-4 dark:border-slate-800 space-y-3 text-sm">
          <div>
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-400">Mission Summary</h3>
            <p className="mt-1 text-slate-700 dark:text-slate-300">{role.summary}</p>
          </div>

          <div>
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-400">Key Responsibilities</h3>
            <ul className="mt-1 list-disc pl-5 space-y-1 text-slate-700 dark:text-slate-300">
              {role.responsibilities.map((r, i) => (
                <li key={i}>{r}</li>
              ))}
            </ul>
          </div>

          <div>
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-400">Expected Outcomes</h3>
            <ul className="mt-1 list-disc pl-5 space-y-1 text-slate-700 dark:text-slate-300">
              {role.outcomes.map((o, i) => (
                <li key={i}>{o}</li>
              ))}
            </ul>
          </div>
        </div>
      </div>

      {/* Skill Mappings Table */}
      <div className="rounded-xl border border-slate-200 bg-white shadow-xs dark:border-slate-800 dark:bg-slate-900 overflow-hidden">
        <div className="border-b border-slate-200 p-4 dark:border-slate-800 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between bg-slate-50/50 dark:bg-slate-900/50">
          <div>
            <h2 className="text-base font-bold text-slate-900 dark:text-slate-100">
              Required Skill Framework ({activeMappings.length} Active{archivedMappings.length > 0 && ` · +${archivedMappings.length} archived`})
            </h2>
            <p className="text-xs text-slate-500">Every mapping maintains an immutable source Pixel ID and audit history.</p>
          </div>

          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => setShowArchived(!showArchived)}
              className={`rounded-md px-2.5 py-1.5 text-xs font-semibold border ${
                showArchived
                  ? "border-amber-300 bg-amber-50 text-amber-800 dark:bg-amber-950 dark:text-amber-200"
                  : "border-slate-300 bg-white text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
              }`}
            >
              {showArchived ? "Hide Archived Skills" : "Show Archived Skills"}
            </button>
            <button
              type="button"
              onClick={() => setShowAddSkillModal(true)}
              className="flex items-center gap-1 rounded-md bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
            >
              <Plus size={14} /> Add Skill Mapping
            </button>
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-200 bg-slate-50 text-xs font-semibold text-slate-600 dark:border-slate-800 dark:bg-slate-800/50 dark:text-slate-400">
              <tr>
                <th className="px-4 py-3">Pixel ID</th>
                <th className="px-4 py-3">Skill & Category</th>
                <th className="px-4 py-3">Required Level</th>
                <th className="px-4 py-3">Requirement Type</th>
                <th className="px-4 py-3">Importance</th>
                <th className="px-4 py-3">Trend</th>
                <th className="px-4 py-3">Why Role Needs It</th>
                <th className="px-4 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {displayedMappings.map((map) => (
                <tr
                  key={map.pixel_id}
                  className={`hover:bg-slate-50/50 dark:hover:bg-slate-800/30 ${
                    map.status === "Archived" ? "opacity-60 bg-slate-50/50 dark:bg-slate-900/50" : ""
                  }`}
                >
                  <td className="px-4 py-3 font-mono text-xs font-semibold text-indigo-600 dark:text-indigo-400">
                    {map.pixel_id}
                  </td>
                  <td className="px-4 py-3">
                    <p className="font-semibold text-slate-900 dark:text-slate-100">{map.skill_name}</p>
                    <span className="text-[11px] text-slate-400">{map.category}</span>
                  </td>
                  <td className="px-4 py-3">
                    <span className="inline-flex items-center rounded-full bg-slate-100 px-2.5 py-0.5 text-xs font-bold text-slate-800 dark:bg-slate-800 dark:text-slate-200">
                      L{map.required_level}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-xs">
                    <span
                      className={`rounded px-2 py-0.5 font-semibold text-[11px] ${
                        map.requirement_type === "Mandatory"
                          ? "bg-rose-50 text-rose-700 border border-rose-200"
                          : map.requirement_type === "Preferred"
                          ? "bg-blue-50 text-blue-700 border border-blue-200"
                          : map.requirement_type === "Optional"
                          ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                          : "bg-slate-100 text-slate-600"
                      }`}
                    >
                      {map.requirement_type}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-xs font-medium">
                    <span
                      className={
                        map.importance === "Critical"
                          ? "text-rose-600 font-bold"
                          : map.importance === "High"
                          ? "text-amber-600 font-semibold"
                          : "text-slate-500"
                      }
                    >
                      {map.importance}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-xs">
                    <span
                      className={`inline-block rounded px-2 py-0.5 text-[11px] font-semibold ${
                        map.trend === "Emerging"
                          ? "bg-indigo-50 text-indigo-700"
                          : map.trend === "Declining"
                          ? "bg-amber-50 text-amber-700"
                          : map.trend === "Archived"
                          ? "bg-slate-200 text-slate-600"
                          : "bg-emerald-50 text-emerald-700"
                      }`}
                    >
                      {map.trend}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-xs text-slate-600 max-w-xs dark:text-slate-400">
                    {map.why_needed}
                    {map.change_reason && (
                      <p className="text-[10px] text-amber-600 mt-0.5">{map.change_reason}</p>
                    )}
                  </td>
                  <td className="px-4 py-3 text-right">
                    {map.status === "Active" ? (
                      <button
                        type="button"
                        onClick={() => setShowArchiveModal(map)}
                        className="rounded px-2 py-1 text-xs text-slate-400 hover:text-rose-600 hover:bg-rose-50"
                        title="Archive mapping"
                      >
                        Archive
                      </button>
                    ) : (
                      <button
                        type="button"
                        onClick={() => handleRestoreMapping(map.pixel_id)}
                        className="rounded px-2 py-1 text-xs font-semibold text-indigo-600 hover:bg-indigo-50"
                        title="Restore archived mapping"
                      >
                        Restore
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Add Skill Modal */}
      {showAddSkillModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-xs p-4">
          <div className="w-full max-w-lg rounded-xl border border-slate-200 bg-white p-6 shadow-xl dark:border-slate-800 dark:bg-slate-900">
            <h3 className="text-lg font-bold text-slate-900 dark:text-slate-100">Add Skill to Role Framework</h3>
            <p className="text-xs text-slate-500 mt-0.5">Map a verified skill competency to {role.title}.</p>

            <div className="mt-4 space-y-3">
              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                  Skill Name (Searchable) *
                </label>
                <input
                  type="text"
                  required
                  value={newSkillName}
                  onChange={(e) => setNewSkillName(e.target.value)}
                  placeholder="e.g. Apache Kafka, Vector Search, GraphQL"
                  className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                    Required Level (1–5)
                  </label>
                  <select
                    value={newRequiredLevel}
                    onChange={(e) => setNewRequiredLevel(Number(e.target.value))}
                    className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
                  >
                    <option value={1}>L1 - Fundamental</option>
                    <option value={2}>L2 - Novice</option>
                    <option value={3}>L3 - Competent</option>
                    <option value={4}>L4 - Advanced</option>
                    <option value={5}>L5 - Expert</option>
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                    Requirement Type
                  </label>
                  <select
                    value={newReqType}
                    onChange={(e) => setNewReqType(e.target.value as any)}
                    className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
                  >
                    <option value="Mandatory">Mandatory</option>
                    <option value="Preferred">Preferred</option>
                    <option value="Optional">Optional</option>
                    <option value="Developmental">Developmental</option>
                    <option value="Legacy only">Legacy only</option>
                  </select>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                    Importance
                  </label>
                  <select
                    value={newImportance}
                    onChange={(e) => setNewImportance(e.target.value as any)}
                    className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
                  >
                    <option value="Critical">Critical</option>
                    <option value="High">High</option>
                    <option value="Medium">Medium</option>
                    <option value="Low">Low</option>
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                    Market Trend
                  </label>
                  <select
                    value={newTrend}
                    onChange={(e) => setNewTrend(e.target.value as any)}
                    className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
                  >
                    <option value="Emerging">Emerging</option>
                    <option value="Current">Current</option>
                    <option value="Declining">Declining</option>
                  </select>
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                  Why this role needs it
                </label>
                <input
                  type="text"
                  value={newWhyNeeded}
                  onChange={(e) => setNewWhyNeeded(e.target.value)}
                  placeholder="Business justification and architectural relevance..."
                  className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                  Reason for Change
                </label>
                <input
                  type="text"
                  value={newChangeReason}
                  onChange={(e) => setNewChangeReason(e.target.value)}
                  placeholder="e.g. Q4 technology stack upgrade..."
                  className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
                />
              </div>
            </div>

            <div className="mt-6 flex justify-between gap-2">
              <button
                type="button"
                onClick={() => handleAddSkill(true)}
                className="rounded-md border border-indigo-200 bg-indigo-50 px-3 py-1.5 text-xs font-semibold text-indigo-700 hover:bg-indigo-100"
              >
                Add as Draft
              </button>
              <div className="flex gap-2">
                <button
                  type="button"
                  onClick={() => setShowAddSkillModal(false)}
                  className="rounded-md border border-slate-300 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
                >
                  Cancel
                </button>
                <button
                  type="button"
                  onClick={() => handleAddSkill(false)}
                  className="rounded-md bg-indigo-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
                >
                  Save Mapping
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Archive Modal */}
      {showArchiveModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-xs p-4">
          <div className="w-full max-w-md rounded-xl border border-slate-200 bg-white p-6 shadow-xl dark:border-slate-800 dark:bg-slate-900">
            <h3 className="text-lg font-bold text-slate-900 dark:text-slate-100 flex items-center gap-2">
              <Archive size={18} className="text-rose-600" /> Archive Skill Mapping ({showArchiveModal.pixel_id})
            </h3>
            <p className="mt-1 text-xs text-slate-500">
              Archiving sets requirement type to <strong>Legacy only</strong> and preserves its Pixel ID in the audit trail.
            </p>

            <div className="mt-4 space-y-3">
              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                  Reason Category (Required)
                </label>
                <select
                  value={archiveReasonCategory}
                  onChange={(e) => setArchiveReasonCategory(e.target.value)}
                  className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
                >
                  <option value="End of life">End of life</option>
                  <option value="Replaced by successor">Replaced by successor</option>
                  <option value="Regulation change">Regulation change</option>
                  <option value="No demand">No demand</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                  Free-text Reason *
                </label>
                <textarea
                  rows={3}
                  required
                  value={archiveReasonText}
                  onChange={(e) => setArchiveReasonText(e.target.value)}
                  placeholder="Detailed context for archiving this requirement..."
                  className="w-full rounded-md border border-slate-300 p-2 text-sm dark:border-slate-700 dark:bg-slate-800"
                />
              </div>
            </div>

            <div className="mt-6 flex justify-end gap-2">
              <button
                type="button"
                onClick={() => setShowArchiveModal(null)}
                className="rounded-md border border-slate-300 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={handleArchiveMapping}
                className="rounded-md bg-rose-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-rose-700"
              >
                Confirm Archive
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

