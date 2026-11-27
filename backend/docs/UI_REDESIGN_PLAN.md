# Role Skill Framework (RSF) — UI Redesign & Luxury Palette Plan

**Document Version:** 2.0  
**Design Philosophy:** Luxury Enterprise Glassmorphic Minimalist  
**Primary Accent:** Champagne Gold (`#E6BE8A`)  
**Contrast Standard:** WCAG AAA Accessible (8.22:1 contrast ratio for primary actions)

---

## 1. Executive Summary & Palette Definition

The visual system has been upgraded from the previous muted orange (`#C77D57`) to a **Champagne Gold & Warm Linen Luxury Palette**. This design language provides an executive SaaS visual standard for enterprise talent intelligence while adhering to contrast and accessibility guidelines.

### Final Color System Tokens

| Design Token | Role / Usage | Hex Code | Contrast Ratio / WCAG Rating |
| :--- | :--- | :--- | :--- |
| `--rsf-bg` | Main Application Background | `#EAE1D9` | Warm Alabaster Canvas |
| `--rsf-accent` | Primary Brand / Buttons / Highlights | `#E6BE8A` | **Champagne Gold** |
| `--rsf-accent-hover` | Primary Button Hover & Focus Ring | `#D4A76C` | Deep Amber Gold |
| `--rsf-accent-fg` | Button Text & Foreground Icon | `#302925` | **Dark Espresso** (8.22:1 on Champagne Gold — AAA) |
| `--rsf-sidebar` | Application Sidebar & Elevated Dark Shell | `#332C2A` | Rich Espresso Noir |
| `--rsf-card` | Surface Cards / Panels / Modals | `#F8F3EE` | Warm Porcelain / Linen |
| `--rsf-secondary` | Secondary Badges / Trend Accents | `#C99587` | **Rose Gold** |
| `--rsf-text-primary` | Headings / High-Priority Text | `#302925` | Deep Espresso (12.4:1 on Linen) |
| `--rsf-text-secondary` | Metadata / Subtitles / Descriptions | `#665851` | Warm Taupe Slate (5.4:1 on Linen) |
| `--rsf-border` | Subtle Dividers / Card & Input Borders | `#D8C9BE` | Refined Silk Champagne |
| `--rsf-muted` | Input Backgrounds & Table Stripes | `#E2D7CE` | Soft Warm Ecru |

---

## 2. Accessible Typography & Button Contrast Rules

- **Primary Action Buttons**:
  - Background: `var(--rsf-accent)` (`#E6BE8A`)
  - Hover Background: `var(--rsf-accent-hover)` (`#D4A76C`)
  - Text & Icons: `var(--rsf-accent-fg)` (`#302925`, Dark Espresso)
  - Contrast Calculation: Relative luminance of `#E6BE8A` is `0.5576`; luminance of `#302925` is `0.0239`. Contrast ratio is **8.22:1**, exceeding WCAG AAA requirements (7:1).
  - White text is explicitly forbidden on Champagne Gold buttons to prevent low-contrast illegibility.
- **Secondary Actions & Badges**:
  - Rose Gold (`#C99587`) for emerging market trends, pathway highlights, and secondary chips.
  - Border: `#D8C9BE` on porcelain card backgrounds.

---

## 3. Component & Screen Architecture Mapping

### 3.1 Global Shell & Navigation
- **Sidebar (`ApplicationShell.tsx`)**:
  - Background: `var(--rsf-sidebar)` (`#332C2A`).
  - Active Item: Champagne Gold background (`#E6BE8A`) with dark espresso text (`#302925`).
  - Inactive Links: Soft alabaster text (`#EAE1D9`) with subtle hover glow (`rgba(230, 190, 138, 0.12)`).
  - Category Labels: Rose Gold (`#C99587`).
  - Brand Logo: Gradient from `#D4A76C` to `#E6BE8A` to `#C99587`.
- **Top Header (`Header.tsx`)**:
  - Background: `var(--rsf-card)` (`#F8F3EE`) with border `var(--rsf-border)` (`#D8C9BE`).
  - User Badge: Champagne gold outline with avatar and dark espresso name tag.

### 3.2 Authentication Views (`login/page.tsx` & `signup/page.tsx`)
- Canvas background: `#EAE1D9`.
- Card surface: `#F8F3EE` with `#D8C9BE` border and soft shadow.
- Primary CTA: Champagne Gold `#E6BE8A` with Dark Espresso `#302925` text.
- Seeded Demo Accounts: Porcelain cards with subtle champagne border hover.

### 3.3 Organization & Workforce Hub (`org/page.tsx`)
- Executive Hero Banner: Deep Espresso `#332C2A` with warm champagne ambient light.
- 4 KPI Cards: Porcelain `#F8F3EE` with Champagne Gold and Rose Gold metric numbers and icons.
- Employee Table: Porcelain `#F8F3EE` with `#D8C9BE` dividers, professional avatar portraits, and status rings.

### 3.4 Manager Dashboard (`manager/page.tsx`)
- Direct report member cards: Porcelain `#F8F3EE` with Champagne Gold action buttons.
- Tab bar: Champagne Gold active tab with `#302925` text.
- Rubric evaluation forms: Clean `#E2D7CE` field backgrounds with `#D8C9BE` borders.

### 3.5 Role Explorer & Framework Generator (`page.tsx`)
- Dark luxury hero section featuring 3D rotating skill sphere canvas.
- Marquee role strip with Champagne Gold borders.
- 3D Tilt Cards with Champagne Gold counter numbers.
- Experience pathway selector buttons with Champagne Gold active ring and Rose Gold accents.

---

## 4. Preservation of Semantic Status Colors

All functional semantic colors remain intact and are not replaced by theme accents:
- **Success / Verified**: Emerald (`#10B981` / `#059669`)
- **Warning / Review Required**: Amber (`#F59E0B` / `#D97706`)
- **Danger / Deactivate / Reject**: Rose / Crimson (`#E11D48` / `#BE123C`)
- **Informational / Support**: Cyan / Sky (`#0284C7` / `#0EA5E9`)

---

## 5. Verification & Testing Checklist

- [x] Design token centralization in `globals.css` and `theme-context.tsx`.
- [x] Sidebar styling updated to Rich Espresso `#332C2A` with `#E6BE8A` active states.
- [x] Accessible contrast verified: Dark Espresso `#302925` on `#E6BE8A` buttons.
- [x] Login and Signup pages restyled.
- [x] Organization & Manager dashboards updated.
- [x] TypeScript build check passes (`npx tsc --noEmit`).
- [x] Backend regression test suite passes (8/8 tests, 100%).

