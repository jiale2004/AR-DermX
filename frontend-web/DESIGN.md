# AR-DermX Web Design System

Design specification for the **AR-DermX** public website and web portal: introductory content, app download prompts, end-user authentication (signup, login, password reset, past results), and the **sysadmin** dashboard. The **Unity iOS** client ([`mobile-ios/UnityProject`](../mobile-ios/UnityProject)) should align on **brand colors and typographic hierarchy** where platform constraints allow; native font stacks may substitute with design approval.

Implementation reference: [`tailwind.config.js`](tailwind.config.js), [`src/index.css`](src/index.css), [`index.html`](index.html) (Google Fonts).

---

## 1. Visual Theme and Atmosphere

AR-DermX presents as a **clinical, trustworthy** screening and triage companion—not entertainment, not hype. The web experience should feel **calm, legible, and precise**: warm off-white surfaces (60%), structured charcoal UI chrome (30%), and restrained metallic-bronze accents (10%) for primary actions and focus.

- **Voice**: Clear, professional, suitable for health-adjacent messaging. Prefer **sentence case** for body copy and headings unless a short label calls for title case.
- **Trust**: Generous contrast (WCAG AA minimum for text), no gimmicky motion, forms that read like serious tools.
- **Product context**: Machine-learning-assisted skin condition **triage** and **screening**, with AR-assisted capture on mobile—not a replacement for professional diagnosis.

**Key characteristics**

- 60-30-10 palette: soft warm background, dark secondary chrome, bronze accent.
- **Playfair Display** for primary display headings; **Lora** for subheadings; **Source Sans Pro** for UI and body (system UI sans-serif fallbacks).
- Light **cards** and **borders** for structured content (dashboards, auth, results)—this is an application surface, not a single-image landing page only.
- **Rounded-md** (6px) as the default control radius; accent **focus ring** matches bronze accent.

---

## 2. Color Palette and Roles

Colors are defined in Tailwind as `primary`, `secondary`, and `accent`. Use **semantic names** in conversation and in code.

### Primary (approximately 60%)

| Token | Hex | Role |
|-------|-----|------|
| `primary` / `primary-100` | `#F7F5F1` | Default page background |
| `primary-50` | `#FBFAF7` | Slightly lifted surface |
| `primary-200` | `#EDE9E2` | Subtle dividers and hairlines |
| `primary-surface` | `#FFFFFF` | Cards, panels, inputs on top of page bg |
| `primary-ink` | `#1F2937` | Body text on light surfaces (target contrast AA+) |

### Secondary (approximately 30%)

| Token | Hex | Role |
|-------|-----|------|
| `secondary-700` / DEFAULT context for dark chrome | `#1F2937` | Nav bars, dark headers, dense UI bands |
| `secondary-900` | `#111827` | Deepest chrome |
| `secondary-100`–`500` | See `tailwind.config.js` | Borders, muted text, disabled states |
| `secondary-ink` | `#F9FAFB` | Text on dark secondary backgrounds |

### Accent (approximately 10%)

| Token | Hex | Role |
|-------|-----|------|
| `accent` / `accent-500` | `#B08545` | Primary CTA, links emphasis, focus ring |
| `accent-600` | `#8E6A34` | Hover on primary buttons |
| `accent-700` | `#6F5326` | Pressed / strong emphasis |
| `accent-ink` | `#FFFFFF` | Text on solid accent buttons |

### Focus

- **Focus visible**: 3px ring using `accent-500`, per [`src/index.css`](src/index.css) (`ringColor.focus`).

---

## 3. Typography Rules

Load **Playfair Display**, **Lora**, and **Source Sans Pro** from Google Fonts (see [`index.html`](index.html)) or self-host equivalent files. Google’s **Source Sans Pro** bundle uses weights **400, 600, and 700**; in Tailwind, `font-medium` maps to **600** so controls stay on real masters (there is no 500 in that bundle).

### Font families (Tailwind)

| Role | Tailwind key | Stack |
|------|--------------|--------|
| Display / hero titles | `font-heading` | `"Playfair Display"`, Georgia, serif |
| Section / card titles | `font-subheading` | Lora, Georgia, serif |
| UI and body | `font-body` | `"Source Sans Pro"`, system-ui, -apple-system, sans-serif |

### Hierarchy (guidelines)

| Role | Font | Weight | Letter-spacing | Notes |
|------|------|--------|----------------|--------|
| Page / hero title | Playfair Display | 700 | -0.02em | `h1`, `h2` in base CSS |
| Section title | Lora | 600 | -0.015em | `h3`, `h4` in base CSS |
| Body | Source Sans Pro | 400 | normal | Default `html` / paragraphs |
| Label / button | Source Sans Pro | 600 | normal | `font-medium` → weight 600 in theme |
| Caption / meta | Source Sans Pro | 400 | normal | Smaller size, `secondary-500` tone |

### Principles

- **Readability first**: Comfortable line-height for body (1.5–1.7). Avoid the all-uppercase “stencil” voice; use uppercase only for small labels if needed.
- **Hierarchy**: Serif display for marketing impact; sans for dense app UI (forms, tables, admin).
- **Weights**: **400** (regular), **600** (medium / semibold in Tailwind theme), **700** (bold)—aligned with the Google Fonts **Source Sans Pro** subset in `index.html`.

---

## 4. Component Styling

### Buttons

- **Primary CTA**: use `.btn-accent` in [`src/index.css`](src/index.css)—bronze background, white label, `rounded-md`, subtle shadow, hover to `accent-600`, focus ring on accent.
- **Secondary / ghost on dark**: outline or transparent treatments using `secondary-ink` text and `rgba` borders—keep contrast AA on background.
- **Destructive** (if needed): introduce a dedicated red only with design sign-off; not in default tokens.

### Cards and containers

- **Card**: `.card` utility—`bg-primary-surface`, `border-secondary-100`, `rounded-lg`, `shadow-sm`.
- Use cards for **result summaries**, **account panels**, and **admin metrics**—never crowd critical medical disclaimers; keep breathing room.

### Forms (login, signup, reset)

- Inputs on `primary-surface` or embedded in `.card`; borders `secondary-100`; focus state follows global `:focus-visible` (accent ring).
- Clear validation states: error text `secondary-700` or a single agreed error color; icons optional, not required for MVP.

### Navigation

- **Public site**: light background, `primary-ink` text, accent for active links and primary CTA.
- **Authenticated / admin**: may use `secondary-700` top bar with `secondary-ink` text; maintain accent for primary actions.

---

## 5. Layout Principles

### Spacing

- Default to Tailwind spacing scale (multiples of **4px** unless a custom token exists).
- Section padding: generous vertical rhythm on marketing pages (`py-16`–`py-24` class-level equivalents).

### Width

- Marketing: max-width prose or content container (e.g. `max-w-5xl` / `max-w-6xl`) for readability.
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
- Meet **WCAG AA** for normal and large text; test bronze on white and white on bronze.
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

- Page background: `primary` `#F7F5F1`
- Body text: `primary-ink` `#1F2937`
- Dark chrome: `secondary-700` `#1F2937`, text `secondary-ink` `#F9FAFB`
- CTA / focus: `accent-500` `#B08545`

### Example prompts

- “Build AR-DermX hero: `primary` background, `h1` Playfair Display 700, supporting sentence-case body in Source Sans Pro, primary CTA using `.btn-accent`, optional product imagery or clinical illustration with muted treatment.”
- “Auth card: centered `.card`, logo + AR-DermX wordmark, form fields with `primary-surface`, submit via `.btn-accent`, link to reset password in `accent-600`.”
- “Admin dashboard: `secondary-700` header, `primary` content area, metric tiles as `.card`, Recharts styling using `accent-500` and `secondary-500` neutrals.”

### Checklist before shipping UI

1. Tokens match [`tailwind.config.js`](tailwind.config.js).
2. Fonts: Playfair Display, Lora, and Source Sans Pro loaded in production (see `index.html`).
3. Focus states visible on keyboard navigation.
4. Critical health disclaimers present on result views.
