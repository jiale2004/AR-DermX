# AR-DermX Web Design System

Design specification for the **AR-DermX** public website and web portal: introductory content, app download prompts, end-user authentication (signup, login, password reset, past results), and the **sysadmin** dashboard. The **Unity iOS** client ([`mobile-ios/UnityProject`](../mobile-ios/UnityProject)) should align on **brand colors and typographic hierarchy** where platform constraints allow; native font stacks may substitute with design approval.

Implementation reference: [`tailwind.config.js`](tailwind.config.js), [`src/index.css`](src/index.css), [`index.html`](index.html) (Google Fonts).

---

## 1. Visual Theme and Atmosphere

AR-DermX presents as a **clinical, trustworthy** screening and triage companion—not entertainment, not hype. The web experience should feel **calm, legible, and precise**: light clinical backgrounds, navy chrome, and blue primary actions.

- **Voice**: Clear, professional, suitable for health-adjacent messaging. Prefer **sentence case** for body copy and headings unless a short label calls for title case.
- **Trust**: Generous contrast (WCAG AA minimum for text), no gimmicky motion, forms that read like serious tools.
- **Product context**: Machine-learning-assisted skin condition **triage** and **screening**, with AR-assisted capture on mobile—not a replacement for professional diagnosis.

**Key characteristics (Figma-aligned, Jul 2026)**

- Primary action blue `#4274D9`, deep navy `#0A2947`, light page wash `#F0F4F8`, white cards, muted copy `#64748B`.
- **Inter** stack for headings and body (see `tailwind.config.js` and `index.html`).
- Light **cards** and **borders** (`#D9E2EC`) for structured content (dashboards, auth, results).
- Marketing home: clinical gradient shell (`app-shell`), white hero panels (`home-hero-panel`), navy header/footer (`site-header-dark`, `site-footer-dark`).
- **Rounded-lg** (8px) as the default control radius; accent **focus ring** matches `accent-500` (`#4274D9`).

---

## 2. Color Palette and Roles

Colors are defined in Tailwind as `primary`, `secondary`, `accent`, and `figma`. Use **semantic names** in conversation and in code. Source of truth: [`tailwind.config.js`](tailwind.config.js).

### Figma clinical palette (primary)

| Token | Hex | Role |
|-------|-----|------|
| `figma.navy` / `primary-ink` | `#0A2947` | Headings, dark header/footer, ink on light surfaces |
| `accent` / `accent-500` / `figma.cyan` | `#4274D9` | Primary CTA, links, focus ring, chart bars |
| `accent-600` | `#3563BE` | Hover on primary buttons |
| `primary` / `clinical.base` | `#F0F4F8` | Page background wash |
| `figma.sky` | `#EEF4FF` | Card tint, secondary button hover |
| `figma.lavender` / `clinical.muted` | `#64748B` | Muted body copy |
| `figma.border` / `clinical.border` | `#D9E2EC` | Card and input borders |
| `primary-surface` | `#FFFFFF` | Cards, panels, inputs |

### Legacy secondary scale

`secondary.*` retains warm gray tokens for admin tables and compatibility; prefer `figma.*` and `accent.*` on new marketing and auth surfaces.

### Focus

- **Focus visible**: 3px ring using `accent-500`, per [`src/index.css`](src/index.css) (`ringColor.focus`).

---

## 3. Typography Rules

Fonts are loaded via Google Fonts from [`index.html`](index.html). Google’s **Source Sans Pro** bundle uses weights **400, 600, and 700**; in Tailwind, `font-medium` maps to **600**. **Roboto** carries display weight for headings mapped through `fontFamily.heading` (fallbacks include system UI sans-serif).

### Font families (Tailwind)

| Role | Tailwind key | Stack |
|------|--------------|--------|
| Display / hero titles | `font-heading` | Roboto (preferred), Arial, system UI |
| Section / card titles | `font-subheading` | Lora, Georgia, serif |
| UI and body | `font-body` | Source Sans Pro, system UI |

### Hierarchy (guidelines)

| Role | Font | Weight | Letter-spacing | Notes |
|------|------|--------|----------------|--------|
| Page / hero title | Roboto via `font-heading` | 700 | -0.02em | `h1`, `h2` in base CSS |
| Section title | Lora | 600 | -0.015em | `h3`, `h4` in base CSS |
| Body | Source Sans Pro | 400 | normal | Default `html` / paragraphs |
| Label / button | Source Sans Pro | 600 | normal | `font-medium` → weight 600 in theme |
| Caption / meta | Source Sans Pro | 400 | normal | Smaller size, `secondary-500` tone |

### Principles

- **Readability first**: Comfortable line-height for body (1.5–1.7). Avoid the all-uppercase “stencil” voice; use uppercase only for small labels if needed.
- **Hierarchy**: Roboto-aligned display headings; Lora subheadings; sans bodies for dense app UI (forms, tables, admin).- **Weights**: **400** (regular), **600** (medium / semibold in Tailwind theme), **700** (bold)—aligned with the Google Fonts **Source Sans Pro** subset in `index.html`.

---

## 4. Component Styling

### Marketing and authentication shells (`src/index.css`)

| Class | Role |
|-------|------|
| `home-flow-gradient` | Animated full-page backdrop for `/`, `/login`, `/register`—brand neutrals plus layered peach/coral/green washes. Animation stops when `prefers-reduced-motion: reduce`. |
| `home-hero-panel` | Translucent frosted panel: centered hero band on Home, sign-in and registration cards. Prefer over opaque `.card` when the backdrop should remain visible. |
| `home-feature-card` | Elevated tiles in the secondary marketing band on Home. |

Home layout keeps **`min-height: 100dvh`** on the outer flex column so **`AppFooter`** anchors after `main`.

### Buttons
- **Primary CTA**: use `.btn-accent` in [`src/index.css`](src/index.css)—terracotta (`accent`) background, white label, `rounded-md`, subtle shadow, hover to `accent-600`, focus ring on accent.
- **Secondary / ghost on dark**: outline or transparent treatments using `secondary-ink` text and `rgba` borders—keep contrast AA on background.
- **Destructive** (if needed): introduce a dedicated red only with design sign-off; not in default tokens.

### Cards and containers

- **Card**: `.card` utility—`bg-primary-surface`, `border-secondary-100`, `rounded-lg`, `shadow-sm`.
- Use cards for **result summaries**, **account panels**, and **admin metrics**—never crowd critical medical disclaimers; keep breathing room.

### Forms (login, signup, reset)

- On `/login` and `/register`, panels use **`home-hero-panel`** (see **Marketing and authentication shells**). Other flows may still use `.card`.
- Inputs on `primary-surface` or embedded in `.card`; borders `secondary-100`; focus state follows global `:focus-visible` (accent ring).
- Clear validation states: error text `secondary-700` or a single agreed error color; icons optional, not required for MVP.

### Navigation

- **Public site**: light background, `primary-ink` text, accent for active links and primary CTA.
- **Authenticated / admin**: may use `secondary-900` top bar with `secondary-ink` text; maintain accent for primary actions.

---

## 5. Layout Principles

### Spacing

- Default to Tailwind spacing scale (multiples of **4px** unless a custom token exists).
- Section padding: generous vertical rhythm on marketing pages (`py-16`–`py-24` class-level equivalents).

### Width

- Marketing: centered hero wrapped in **`max-w-13xl`** (custom Tailwind extension) while inner copy stays capped at **`max-w-4xl`** for readability.
- App shells: full width with internal max-width for tables if needed.

### Grid

- Use responsive grids for feature lists and download + auth CTAs; admin dashboard may use multi-column cards.

---

## 6. Depth and Elevation

| Level | Treatment | Use |
|-------|-----------|-----|
| Base | `primary` background | Page |
| Raised | `primary-surface` + `shadow-sm` + border | Cards, modals |
| Interactive | `shadow-sm` → slightly stronger on hover | Optional for Primary CTA |
| Focus | Accent ring (no harsh glow) | Keyboard and pointer focus |

Shadows stay **subtle**—the product is clinical, not glossy consumer UI.

---

## 7. Do’s and Don’ts

### Do

- Use the **60-30-10** roles consistently across marketing and app.
- Meet **WCAG AA** for normal and large text; test accent on white and white on accent.
- Reserve **accent** for primary actions and critical highlights—not decoration.
- Keep **disclaimers** visible where screening results are shown (copy from product/legal).

### Don’t

- Don’t imitate unrelated brands (e.g. full-black cinematic landing pages) at the expense of readability or AR-DermX identity.
- Don’t rely on color alone for state (success/error); pair with text or icons.
- Don’t use low-contrast gray body text on `primary` backgrounds.

---

## 8. Responsive Behavior

Follow Tailwind breakpoints unless overridden:

| Name | Width (typical) | Notes |
|------|------------------|--------|
| `sm` | 640px | Stack marketing columns |
| `md` | 768px | Side-by-side hero + CTA where appropriate |
| `lg` | 1024px | Full nav; dashboard multi-column |
| `xl` | 1280px | Comfortable admin grids |

- Touch targets: minimum **44px** height for primary taps on mobile where possible.
- Typography: step down display sizes on small viewports; preserve legible body (≥16px).

---

## 9. Agent and Implementation Guide

### Quick token reference

- Page background: `primary` `#E4E0E1`
- Body text: `primary-ink` `#493628`
- Dark chrome: `secondary-900` `#493628`, text `secondary-ink` `#F5F2F0`
- CTA / focus: `accent-500` `#AB886D`

### Example prompts

- “Build AR-DermX hero: `home-flow-gradient` backdrop, translucent `home-hero-panel`, centered `max-w-4xl` typography, `.btn-accent` primary CTA, secondary outline CTA alongside.”
- “Auth card: centered `home-hero-panel`, AR-DermX wordmark link, inputs on `primary-surface`, `.btn-accent` submit, `/forgot-password` link in `accent-600`.”
- “Admin dashboard: `secondary-900` header, `primary` content area, metric tiles as `.card`, Recharts styling using `accent-500` and `secondary-500` neutrals.”

### Checklist before shipping UI

1. Tokens match [`tailwind.config.js`](tailwind.config.js).
2. Fonts: Roboto + Lora + Source Sans Pro loaded in production (`index.html` / theme fallbacks).
3. Focus states visible on keyboard navigation.
4. Critical health disclaimers present on result views.
