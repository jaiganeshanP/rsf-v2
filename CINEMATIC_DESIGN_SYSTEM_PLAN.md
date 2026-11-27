# RSF Classical Cinematic Color System & Premium Visual Experience Plan

## Executive Summary & Design Vision

The **Role Skill Framework (RSF)** is being elevated into a world-class, classical-cinematic enterprise application. The design language marries classical editorial prestige (rich typography, warm ivory, champagne gold, deep midnight navy) with modern enterprise software clarity (high-density data tables, accessible contrast, responsive layouts, and zero-latency micro-interactions).

This plan establishes the foundation for the visual design system, outlines the step-by-step implementation across all 9 enterprise personas and every application route, and details the rigorous verification pipeline required for acceptance.

---

## 1. Design Token Architecture & Color System

### 1.1 The Royal Cinematic Palette (Primary System)

The Royal Cinematic palette introduces high dynamic range contrast with deep atmospheric depth and luminous warm highlights:

```
┌────────────────────────────────────────────────────────────────────────┐
│                        ROYAL CINEMATIC PALETTE                         │
├───────────────────┬───────────┬────────────────────────────────────────┤
│ Token             │ Hex       │ Semantic Purpose                       │
├───────────────────┼───────────┼────────────────────────────────────────┤
│ Midnight Dark     │ #101828   │ Primary application canvas & body bg   │
│ Secondary Surface │ #192B45   │ Cards, panels, modals & sidebars       │
│ Surface Elevated  │ #213554   │ Hovered surfaces, dropdowns & tooltips │
│ Surface Border    │ #2A4365   │ Card borders, dividers, subtle bounds  │
│ Warm Ivory        │ #F5F0E8   │ High-contrast primary text & headings  │
│ Muted Slate Text  │ #94A3B8   │ Secondary labels, metadata & captions  │
│ Champagne Gold    │ #D4AF37   │ Editorial accents, achievements, stars │
│ Royal Blue        │ #4169E1   │ Primary actions, focus rings, brand ID │
│ Vibrant Teal      │ #18B89A   │ Success states, growth metrics, badges │
│ Crimson Amber     │ #E11D48   │ Destructive actions, urgent alerts     │
└───────────────────┴───────────┴────────────────────────────────────────┘
```

### 1.2 Coordinated Light Mode System

To preserve classical warmth in light mode without clinical coldness:
- **Canvas (`--rsf-bg`)**: `#FBF9F5` (Parchment Ivory)
- **Primary Cards (`--rsf-card`)**: `#FFFFFF` (Crisp Studio White with Warm Shadow)
- **Secondary Surfaces (`--rsf-muted`)**: `#F3EDE2` (Warm Linen)
- **Borders (`--rsf-border`)**: `#E2D7C8` (Subtle Gold-Etched Border)
- **Text Primary (`--rsf-text-primary`)**: `#0F172A` (Deep Obsidian Ink)
- **Text Secondary (`--rsf-text-secondary`)**: `#475569` (Charcoal Slate)
- **Accents**: Champagne Gold (`#B38E22`), Royal Blue (`#2563EB`), Vibrant Teal (`#0D9488`)

### 1.3 Semantic CSS Token Hierarchy

All colors will be exposed via standardized CSS custom properties in `globals.css` and mapped directly into `tailwind.config.ts`:

```css
:root {
  /* Semantic Core */
  --rsf-bg: #FBF9F5;
  --rsf-card: #FFFFFF;
  --rsf-card-elevated: #F8F4EC;
  --rsf-border: #E2D7C8;
  --rsf-border-hover: #D4AF37;
  
  /* Text */
  --rsf-text-primary: #0F172A;
  --rsf-text-secondary: #475569;
  --rsf-text-gold: #B38E22;
  --rsf-text-royal: #2563EB;
  
  /* Vibrant Accents */
  --rsf-accent-gold: #D4AF37;
  --rsf-accent-gold-soft: rgba(212, 175, 55, 0.15);
  --rsf-accent-royal: #4169E1;
  --rsf-accent-royal-soft: rgba(65, 105, 225, 0.12);
  --rsf-accent-teal: #18B89A;
  --rsf-accent-teal-soft: rgba(24, 184, 154, 0.12);
  
  /* Atmospheric Shadows & Glows */
  --rsf-shadow-cinematic: 0 10px 30px -10px rgba(16, 24, 40, 0.08);
  --rsf-glow-gold: 0 0 25px rgba(212, 175, 55, 0.25);
  --rsf-glow-royal: 0 0 25px rgba(65, 105, 225, 0.25);
}

html.dark {
  --rsf-bg: #101828;
  --rsf-card: #192B45;
  --rsf-card-elevated: #213554;
  --rsf-border: #2A4365;
  --rsf-border-hover: #D4AF37;
  
  --rsf-text-primary: #F5F0E8;
  --rsf-text-secondary: #94A3B8;
  --rsf-text-gold: #E6C86E;
  --rsf-text-royal: #60A5FA;
  
  --rsf-shadow-cinematic: 0 16px 36px -12px rgba(0, 0, 0, 0.5);
  --rsf-glow-gold: 0 0 30px rgba(212, 175, 55, 0.3);
  --rsf-glow-royal: 0 0 30px rgba(65, 105, 225, 0.3);
}
```

---

## 2. Classical Editorial Typography

### 2.1 Dual-Typeface Architectural System

To achieve editorial gravitas without compromising data density:

1. **Editorial Display Serif**: `Cormorant Garamond` (Weights: 600, 700)
   - Used for: Hero statements, major page headings (`h1`), milestone award titles, modal banner headings.
   - Characterized by razor-sharp classical serif terminals and high contrast strokes.
2. **Enterprise Application Sans**: `Inter` / `Manrope` (Weights: 400, 500, 600, 700)
   - Used for: Navigation links, body text, form controls, data table cells, metric values, and technical identifiers (Pixel IDs).
   - Strict rule: **Never** use serif fonts inside dense data grids, matrix cells, or form inputs.

### 2.2 Next.js Font Optimization

Configured in `src/app/layout.tsx` using `next/font/google` with local zero-layout-shift `font-display: swap` and CSS variable injection:
- `--font-serif-cinematic` -> `Cormorant Garamond`
- `--font-sans-interface` -> `Inter` / `Manrope`

---

## 3. Cinematic Visual Effects & Motion Primitives

```mermaid
flowchart TD
    A["User Interaction / State Change"] --> B{"Reduced Motion?"}
    B -- Yes --> C["Instant State Transition (0ms)"]
    B -- No --> D["Cinematic Motion Pipeline"]
    D --> E["Subtle Radial Spotlight & Card Depth"]
    D --> F["Gold SVG Stroke Draw Animation"]
    D --> G["AI Neural Glow & Latency Telemetry"]
    D --> H["Smooth Staggered List Entrance"]
```

### 3.1 Visual Effects Specifications

1. **Subtle Radial Lighting**:
   - Fixed-background subtle radial ambient lighting:
     `radial-gradient(at 0% 0%, rgba(65, 105, 225, 0.08) 0px, transparent 60%), radial-gradient(at 100% 10%, rgba(212, 175, 55, 0.06) 0px, transparent 50%)`.
2. **Glassmorphism & Depth**:
   - `backdrop-blur-md` on sticky headers, floating command palettes, and drawer overlays with `1px` translucent gold/royal borders.
3. **Card Spotlight Hover**:
   - Lightweight mouse-tracking radial highlight on feature cards (`background: radial-gradient(400px circle at var(--mouse-x) var(--mouse-y), rgba(212, 175, 55, 0.08), transparent 40%)`).
4. **Golden Success Checkmark**:
   - High-fidelity SVG animation with `stroke-dasharray` and `stroke-dashoffset` in `#D4AF37` celebrating framework publication, profile completion, and assessment submissions.
5. **Cinematic AI Processing Animation**:
   - Multi-phase orbital ring with gold and teal light sweeps indicating real backend Ollama/OpenRouter generation stages.
6. **Career Roadmap Connections**:
   - Dynamic SVG bezier path lines connecting completed, in-progress, and aspirational roles with flowing dash animations.

---

## 4. Five Curated Theme Variants & Centralized Customization

RSF will support five distinct luxury themes, switchable via the `ThemeCustomizer` in the top header and persistent in `localStorage`:

1. **Royal Cinematic** *(Default Primary)*:
   - Midnight Navy (`#101828`), Warm Ivory (`#F5F0E8`), Champagne Gold (`#D4AF37`), Royal Blue (`#4169E1`).
2. **Emerald Prestige**:
   - Forest Obsidian (`#0A1A14`), Jade Surface (`#122A20`), Burnished Bronze (`#C59B27`), Emerald Accent (`#10B981`).
3. **Midnight Aurora**:
   - Deep Cosmic (`#0B0F19`), Navy Slate (`#151E31`), Electric Cyan (`#06B6D4`), Violet Glow (`#8B5CF6`).
4. **Imperial Burgundy**:
   - Deep Wine (`#180A0E`), Crimson Carbon (`#291319`), Antique Gold (`#E5C158`), Rose Crimson (`#E11D48`).
5. **Cinematic Terracotta** *(Legacy RSF Preservation)*:
   - Deep Espresso (`#1C1816`), Warm Sand (`#26211E`), Desert Rose (`#C99587`), Champagne Gold (`#E6BE8A`).

---

## 5. Application-Wide Coverage Matrix Across All 9 Personas

Every route will be reviewed and updated to consume the semantic tokens and classical typography:

| Persona | Core Routes | Visual Enhancement Deliverables |
| :--- | :--- | :--- |
| **Employee** | `/me`, `/learning/tasks`, `/assessments`, `/mobility`, `/me/career` | Classical milestone certificates, gold radar chart sweeps, glowing skill-gap badges, animated career mobility paths. |
| **Manager** | `/manager`, `/org`, `/assessments`, `/planning` | Team skill distribution matrix with teal/gold status indicators, direct evaluation cards with smooth hover lift. |
| **Dept Head** | `/roles`, `/org/manage`, `/evolution` | Department role architecture breakdown, hierarchy tree with classical serif headers, framework proposal diff viewer. |
| **HR Admin** | `/roles`, `/org`, `/org/manage`, `/assessments`, `/mobility` | Comprehensive role explorer with gold tier indicators, bulk employee readiness grids with contrast-safe badges. |
| **Org Admin** | `/org`, `/org/manage`, `/approvals` | Tenant management hub, department tree editor with crisp controls, dual-control maker-checker review panels. |
| **Platform Admin** | `/admin`, `/framework-management`, `/skills`, `/approvals`, `/admin/health` | High-density platform telemetry, database sync metrics with real-time health pulses, workbook batch import queue with golden completion markers. |
| **Super Admin** | System-wide configuration | Global audit logs with monospace identifiers, full-system health metrics, organization isolation monitor. |
| **Expert / Validator**| `/approvals`, `/learning/validation`, `/proficiency`, `/sources` | Library review queue with side-by-side evidence inspection, L1-L5 descriptor comparison with golden verification checkmark. |
| **Executive / Analyst**| `/intelligence`, `/planning`, `/evolution` | Executive macro dashboards, workforce intelligence forecasting charts with custom Recharts tooltips and subtle grid styling. |

---

## 6. Functional Integrity, Real AI Telemetry & Database Persistence

1. **Zero Fakes / Zero Synthetic Delays**:
   - All animations must be strictly driven by real React Query (`isLoading`, `isPending`, `isSuccess`) and SSE/WebSocket events.
2. **AI Provider Fallback Telemetry**:
   - The AI processing component will reflect actual provider state:
     - Stage 1: Connecting to Local Ollama instance (Port 11434).
     - Stage 2: Automatic fallback to OpenRouter if Ollama fails or times out.
     - Stage 3: Real validation against database schema constraints.
3. **Database-First Verification**:
   - Ensure all generated frameworks, reviews, and edits persist to PostgreSQL (`mapping_proposals`, `company_framework_reviews`, `role_skill_mappings`).
4. **Instant Multi-Component Invalidation**:
   - Publishing or editing immediately invalidates and synchronizes `dm-history`, `org-roles`, `app-roles-list`, and `mapping-proposals`.

---

## 7. Performance, Accessibility & Zero-FOUC Hydration

1. **Elimination of Auth & Theme Refresh Flicker (FOUC)**:
   - Pre-cache user profile summary (`id`, `full_name`, `role`, `company_id`) in `localStorage`.
   - On page refresh, immediately initialize state from cache to render the sidebar and avatar on frame 0 without jumping.
   - In `Header.tsx`, render a neutral skeleton circle rather than flashing "Log in" / "Get Started" buttons.
2. **WCAG 2.1 AA Compliance**:
   - Minimum 4.5:1 contrast for normal text against midnight background (`#F5F0E8` on `#101828` is **14.2:1**; `#94A3B8` on `#101828` is **6.8:1**).
   - Minimum 3:1 for graphical UI elements and buttons (`#D4AF37` on `#101828` is **8.4:1**; `#4169E1` on `#101828` is **4.6:1**).
3. **Performance Budget**:
   - CSS variables and lightweight SVG only; zero heavy 3D canvas libraries on enterprise data pages.
   - Cumulative Layout Shift (CLS) maintained below 0.05.
   - Strict `prefers-reduced-motion` compliance across all Framer Motion and Tailwind animations.

---

## 8. Verification Strategy & Acceptance Artifacts

### 8.1 Automated Regression Gates
- [ ] TypeScript check: `npm run typecheck` (`tsc --noEmit --incremental false`).
- [ ] Next.js Production Build: `npm run build`.
- [ ] Backend Pytest: Framework import, approval, RBAC, and persona login fixtures.
- [ ] Playwright E2E: Theme switching, navigation, workbook import, publication, and refresh stability.

### 8.2 Deliverable Artifacts
1. `CINEMATIC_DESIGN_SYSTEM.md`: Full specification of tokens, typography, component blueprints, and contrast matrices.
2. `FINAL_VISUAL_ACCEPTANCE_REPORT.md`: Audit results, before-and-after screenshots across all 9 personas, accessibility pass rates, and runtime performance benchmarks.
3. Before/After visual screenshots saved in `framework-management-evidence/` and `visual-evidence/`.

---

## Execution Phases & Milestones

```
Phase 1: Design Tokens & Theme Foundation
  ├── Inject Royal Cinematic CSS variables in globals.css & tailwind.config.ts
  ├── Configure Cormorant Garamond & Inter via next/font/google in layout.tsx
  └── Fix FOUC & localStorage user/theme hydration in auth-context & ApplicationShell

Phase 2: Core Components & Motion Primitives
  ├── Upgrade Header, Sidebar, Breadcrumbs with classical cinematic styling
  ├── Implement ThemeCustomizer with 5 curated presets & live contrast checks
  └── Enhance Golden Checkmark, AI Processing, and Card Spotlight components

Phase 3: Application-Wide Route Implementation (9 Personas)
  ├── Welcome Hub & Home Search (/welcome, /)
  ├── Employee & Growth Dashboards (/me, /learning/*, /assessments, /mobility)
  ├── Framework Management & Org Governance (/framework-management, /org/manage, /org)
  └── Admin, Analytics & Library (/admin, /intelligence, /planning, /skills, /approvals)

Phase 4: Functional Verification & Report Delivery
  ├── Capture high-resolution before-and-after screenshots
  ├── Run typecheck, Next.js build, Pytest, and Playwright suites
  └── Generate CINEMATIC_DESIGN_SYSTEM.md and FINAL_VISUAL_ACCEPTANCE_REPORT.md
```
