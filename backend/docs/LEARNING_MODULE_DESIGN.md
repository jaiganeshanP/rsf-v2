# RoleSkillMap v0.4.0 – Learning Engine & Gamification Architecture

## 1. Executive Summary

RoleSkillMap v0.4.0 delivers a complete, database-persisted learning and career-readiness engine connected to the official ABC Technologies framework. It converts gap analysis into structured, multi-stage learning roadmaps, schedules bite-sized daily tasks, and motivates learners through timezone-safe streak tracking and GitHub-style activity heatmaps.

---

## 2. Relational Schema & Models

All learning state is version-controlled in PostgreSQL via migration `0007_learning_module`.

```mermaid
erDiagram
    EMPLOYEES ||--o{ LEARNING_PLANS : owns
    JOB_ROLES ||--o{ LEARNING_PLANS : targets
    LEARNING_PLANS ||--|{ LEARNING_PLAN_ITEMS : contains
    LEARNING_PLAN_ITEMS ||--o{ LEARNING_TASKS : schedules
    SKILLS ||--o{ LEARNING_RESOURCES : matches
    LEARNING_RESOURCES ||--o{ LEARNING_PLAN_ITEMS : recommends
    EMPLOYEES ||--o{ LEARNING_ACTIVITIES : logs
    EMPLOYEES ||--|| EMPLOYEE_STREAKS : tracks
```

### Table Definitions:

1. **`learning_resources`**:
   - Curated internal and external learning resources (courses, documentation, practice labs, guides).
   - Indexed on `resource_uid`, `skill_id`, `skill_name`.
   - Distinguishes official ABC Technologies curricula (`is_official=True`).

2. **`learning_plans`**:
   - Persisted employee learning roadmap targeting a specific role or elevation goal.
   - Enforces single active primary plan via `is_active_primary=True`.
   - Tracks total estimated hours, daily commitment minutes (15, 30, 45, 60m), and overall progress percentage.

3. **`learning_plan_items`**:
   - Decomposes target role gaps into actionable skill objectives.
   - Stage grouping: `Immediate / Prerequisites`, `Core Role Skills`, `Advanced / Specialised Skills`.
   - Tracks `current_level`, `target_level`, `gap`, `estimated_hours`, and `completed_hours`.
   - Item status: `not_started`, `in_progress`, `completed`, `skipped` (requires justification).

4. **`learning_tasks`**:
   - Slices roadmap items into daily micro-learning activities (15, 30, 45 mins).
   - Scheduled dates and due dates.
   - Task types: `reading` (concepts), `practice` (labs), `quiz` (checks), `project` (deliverables), `review` (deep dives).
   - Task status: `pending`, `in_progress`, `completed`, `skipped`.

5. **`learning_activities`**:
   - Immutable audit trail of learning actions (`task_completed`, `study_session`, `resource_accessed`).
   - Records minutes spent, activity date, associated plan/task ID, and metadata JSON.

6. **`employee_streaks`**:
   - Real-time gamification state per employee.
   - `current_streak`, `longest_streak`, `last_activity_date`, `streak_freeze_available`, `total_active_days`, `total_minutes_learned`.

---

## 3. Three-Stage Staging Algorithm

Roadmap skills are grouped into stages:

| Stage | Eligibility Criteria | Strategic Objective |
| :--- | :--- | :--- |
| **Stage 1: Immediate / Prerequisites** | Mandatory importance with gap $\ge 2$, or foundational skills (Communication, Data Literacy, Core Systems). | Rapidly eliminate critical career blockers and build prerequisite foundations. |
| **Stage 2: Core Role Skills** | Mandatory importance with gap $= 1$, or standard core technical competencies. | Achieve baseline job proficiency required for day-to-day execution. |
| **Stage 3: Advanced / Specialised Skills** | Preferred, Developmental, or Optional skills, or Level 4–5 mastery competencies. | Foster domain specialization, technical excellence, and seniority elevation. |

---

## 4. Deterministic Study Time Estimation Formula

To prevent arbitrary or fabricated study estimates, RoleSkillMap uses a transparent formula calibrated to competency gap size and skill difficulty:

$$\text{Estimated Hours} = \max\left(12.0 \times \text{gap} \times M_{\text{importance}} \times M_{\text{level}}, \, 4.0\right)$$

Where:
- **Base Hours**: $12.0\text{ hours}$ per proficiency level gap.
- **Importance Multiplier ($M_{\text{importance}}$)**:
  - Mandatory / High: $1.25\times$
  - Preferred / Medium: $1.0\times$
  - Developmental: $0.85\times$
  - Optional / Low: $0.70\times$
- **Target Level Multiplier ($M_{\text{level}}$)**:
  - Level 1: $1.05\times$
  - Level 2: $1.30\times$
  - Level 3: $1.55\times$
  - Level 4: $1.80\times$
  - Level 5: $2.05\times$

---

## 5. Adaptive Task Rescheduling

When employees face unexpected operational demands, tasks scheduled for past dates can become overdue (`scheduled_date < today`). Rather than breaking learning streaks or discarding tasks, the adaptive scheduler:
1. Detects all overdue `pending` tasks.
2. Re-distributes them sequentially forward starting from today (1–2 tasks per day matching daily commitment minutes).
3. Preserves all history, notes, and task metadata.

---

## 6. Streak & Gamification Engine

### Rules of Engagement:
1. **Active Day Threshold**:
   - Learning $\ge 15\text{ minutes}$ in a calendar day OR completing any structured task qualifies the day as active.
2. **Consecutive Days**:
   - Learning on consecutive calendar days increments `current_streak` by 1.
3. **Same-Day Activities**:
   - Multiple sessions on the same calendar day accumulate minutes learned but do not inflate the day count.
4. **Streak Freeze (Grace Period)**:
   - Employees earn 1 Streak Freeze every 14 active days (capped at 2 freezes).
   - If exactly 1 day is missed and a freeze is available, the freeze is consumed automatically to protect the current streak.
5. **Streak Reset**:
   - If more than 1 day is missed or no freeze is available, `current_streak` resets to 1 upon the next active day. `longest_streak` is permanently retained.

### Milestone Badges:
- **Fast Starter**: 3 consecutive active days
- **Weekly Champion**: 7 consecutive active days
- **Habit Builder**: 14 consecutive active days
- **Dedicated Scholar**: 30 consecutive active days
- **Master Learner**: 100 consecutive active days

### GitHub-Style 365-Day Activity Heatmap:
The endpoint `/api/v1/learning/activity-heatmap` returns daily records with 5 intensity levels:
- Level 0: 0 minutes
- Level 1: 1–29 minutes
- Level 2: 30–59 minutes
- Level 3: 60–89 minutes
- Level 4: 90+ minutes

---

## 7. Transparent Career Readiness Indicators

RoleSkillMap strictly adheres to the principle that missing assessments must never be treated as zero proficiency:

| Readiness Level | Definition | Mandatory Met | Unassessed Allowed |
| :--- | :--- | :--- | :--- |
| **Job-Ready** | Ready for deployment/promotion. | $\ge 90\%$ | 0 |
| **High Potential** | Strong performer with few development areas. | $\ge 70\%$ | Minor preferred |
| **Development Required** | Early stage of role progression. | $< 70\%$ | Minor preferred |
| **Assessment Incomplete** | Unverified skills exist across mandatory requirements. | Any | $\ge 1$ mandatory unassessed |

A clear warning banner is displayed whenever unassessed skills exist:
> *"X skill(s) have not yet been evaluated. Missing assessments are not assumed to be zero."*

