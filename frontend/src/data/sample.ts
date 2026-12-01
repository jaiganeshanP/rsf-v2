export type Level = 1 | 2 | 3 | 4 | 5;

export interface Skill {
  name: string;
  short: string;
  category: string;
  mandatory: boolean;
  required: Level;
  current: Level;
  official: string;
  tip: string;
}

export interface Role {
  name: string;
  skills: Skill[];
}

function skill(name: string, short: string, category: string, mandatory: boolean, required: Level, current: Level, official: string, tip: string): Skill {
  return { name, short, category, mandatory, required, current, official, tip };
}

export const roles: Role[] = [
  { name: "Data Analyst", skills: [
    skill("SQL", "SQL", "Technical", true, 4, 3, "Optimise complex queries and validate results across multiple data sources.", "Compare execution plans before and after indexing a slow analytical query."),
    skill("Statistics", "Statistics", "Domain", true, 3, 2, "Select appropriate statistical tests and explain uncertainty in the results.", "Simulate an A/B test and compare confidence intervals at three sample sizes."),
    skill("Dashboards", "Dashboards", "Tools", true, 4, 4, "Design accessible dashboards with trusted metrics and clear decision pathways.", "Ask a colleague to answer three business questions using one dashboard."),
    skill("Python", "Python", "Technical", false, 3, 2, "Build reproducible scripts for cleaning, joining and validating datasets.", "Turn a notebook into a script that rejects malformed input."),
    skill("Stakeholder Communication", "Stakeholders", "Communication", true, 3, 3, "Explain findings, assumptions and tradeoffs to decision makers.", "Write a one-page decision brief for a nontechnical reader."),
    skill("Data Modelling", "Data Models", "Technical", false, 2, 1, "Identify entities, keys and relationships in a simple business dataset.", "Sketch a customer and order schema and check where duplicate rows could arise."),
  ] },
  { name: "Backend Engineer", skills: [
    skill("API Design", "API Design", "Technical", true, 4, 3, "Design versioned API contracts and document failure and retry behaviour.", "Review an endpoint for backwards compatibility and idempotency."),
    skill("Databases", "Databases", "Domain", true, 4, 4, "Choose schemas, indexes and transaction boundaries for production workloads.", "Compare two indexes against a representative query workload."),
    skill("Testing", "Testing", "Technical", true, 3, 2, "Build unit and integration tests that cover failure paths and boundaries.", "Add integration tests for an invalid request and a retryable dependency error."),
    skill("Cloud Infrastructure", "Cloud Infra", "Tools", false, 3, 2, "Deploy a service with observability, rollback and environment isolation.", "Rehearse a rollback in a disposable staging environment."),
    skill("Security Practice", "Security", "Domain", true, 3, 3, "Apply access controls, input validation and secret management consistently.", "Draw an access matrix and review permissions against it."),
    skill("Mentoring", "Mentoring", "Leadership", false, 3, 4, "Coach peers through structured feedback and follow-up.", "Pair with a colleague and ask them to explain the approach back."),
  ] },
  { name: "Product Designer", skills: [
    skill("Interaction Design", "Interaction", "Technical", true, 4, 4, "Design complete interaction flows, including recovery and edge states.", "Map a primary flow and test how users recover from an error."),
    skill("Prototyping", "Prototyping", "Tools", true, 4, 3, "Build realistic prototypes that test behaviour across complex flows.", "Prototype a flow with undo, loading and empty states."),
    skill("Design Systems", "Systems", "Technical", true, 3, 2, "Create reusable components with documented variants and usage rules.", "Document variants for an input and test them in two page contexts."),
    skill("User Research", "Research", "Behavioural", false, 3, 2, "Run moderated interviews and synthesise observations into findings.", "Pilot an interview guide and replace any leading prompts."),
    skill("Visual Craft", "Visual Craft", "Technical", true, 4, 4, "Establish a consistent visual hierarchy across responsive layouts.", "Review typography and hierarchy at three viewport sizes."),
    skill("Accessibility", "A11y", "Domain", true, 3, 1, "Evaluate keyboard navigation, contrast and accessible names against requirements.", "Complete a form with the keyboard and document each focus issue."),
  ] },
];

export const ladder = [
  { title: "Aware", meaning: "Recognises core concepts and terminology." },
  { title: "Working", meaning: "Completes routine tasks with guidance." },
  { title: "Proficient", meaning: "Works independently in common situations." },
  { title: "Advanced", meaning: "Handles complex cases and coaches others." },
  { title: "Expert", meaning: "Sets standards and resolves novel problems." },
];

export function gap(skill: Skill) {
  return Math.max(0, skill.required - skill.current);
}

export function roadmap(role: Role) {
  return role.skills.filter(gap)
    .sort((a, b) => Number(b.mandatory) - Number(a.mandatory) || gap(b) - gap(a))
    .slice(0, 4);
}
