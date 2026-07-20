# Figma Handoff Notes (AR-DermX)

Canonical file: [AR-DermX Web UI Prototype](https://www.figma.com/design/j7UsoTFS7GbEXI0r7H8bLO/AR-DermX-Web-UI-Prototype) (`j7UsoTFS7GbEXI0r7H8bLO`).

Related: [`figma-instructions.md`](figma-instructions.md) · [`frontend-web/DESIGN.md`](../frontend-web/DESIGN.md) · [`frontend-web/tailwind.config.js`](../frontend-web/tailwind.config.js)

## Pages in the Figma file

| Page | Contents |
|------|----------|
| `00 Web UI Prototype` | Desktop frames **00–14** plus **05b** / **11b** state variants — triage frame removed 16 Jul 2026; remaining frames locked |
| `01 Design System` | Token swatches + shared components (`Button`, `Input`, `Alert`, `Panel`, `Metric`, `Result / Confidence`) |
| `03 Mobile iOS UI (FROZEN)` | Mobile frames **M01–M13** (393×852) — **locked canonical** editable rebuild + prototype links (`98:13`); plus **M13b AR / Static Capture — Reminder popup** (`212:2`) added 20 Jul 2026 |

Mobile screenshot PNGs remain in repo [`UI/`](../UI/). Retired Figma pages `01 Mobile draft`, `02 screenshot refs`, and `04 QA side-by-side` were removed 15 Jul 2026 after freeze. See [`figma-mobile-ui-plan.md`](figma-mobile-ui-plan.md).

**M13b Static Capture reminder (20 Jul 2026, owner-authorized UX hotfix):** New state frame beside M13 showing the non-blocking `CaptureConditionReminderPopup` — a "Capture Tip" modal (dark scrim + panel) with **Cancel** / **Continue** actions shown when lighting/distance are suboptimal. Capture stays enabled; the original frozen M13 is unchanged. Unity Laplacian focus gate is disabled. See [`development-freeze.md`](../development-freeze.md).

## Design tokens → code

Figma collection: **`AR-DermX / Clinical`** (mode: Light).

| Figma variable | Hex | Tailwind / CSS |
|----------------|-----|----------------|
| `color/navy` | `#0A2947` | `figma.navy`, `primary-ink`, `clinical.ink` |
| `color/accent` | `#4274D9` | `accent`, `accent-500`, `figma.cyan` |
| `color/accent-hover` | `#3563BE` | `accent-600` |
| `color/page` | `#F0F4F8` | `primary`, `clinical.base` |
| `color/sky` | `#EEF4FF` | `figma.sky` |
| `color/muted` | `#64748B` | `figma.lavender`, `clinical.muted` |
| `color/border` | `#D9E2EC` | `figma.border`, `clinical.border` |
| `color/surface` | `#FFFFFF` | `primary-surface` |
| `space/xs`–`xl` | 4–32 | Prefer Tailwind spacing scale (`p-1`…`p-8`) |
| `radius/sm`–`lg` | 6 / 8 / 12 | `rounded-md` / `rounded-lg` / custom 12px |

**Typography:** Inter (Regular / Semi Bold / Bold) in Figma and web (`font-heading`, `font-subheading`, `font-body` → Inter).

**Unity / iOS:** Align brand navy + accent where chrome is shared; AR capture screens follow device `UI/` samples (`BrandColors`), not web marketing washes.

## Shared components (Figma)

| Component | Maps to web |
|-----------|-------------|
| `Button / Primary` | `.btn-accent`, `.btn-figma-primary` |
| `Button / Secondary` | `.btn-figma-secondary` |
| `Input / Text` | `.figma-input` |
| `Alert / Screening` | Disclaimer banners (`ScanResultDisplay`, history detail) |
| `Alert / Low confidence` | Low-confidence banner |
| `Panel / Card` | `.figma-panel`, `.card` |
| `Metric / Stat card` | Admin overview `StatCard` |
| `Result / Confidence` | Result disease + % block |

## Web screen map (desktop 1512×982)

| Frame | Route |
|-------|-------|
| 01 Home / Landing | `/` (hero + **Try Scan** `#try-scan` + How it fits together) |
| 02 Auth / Sign in | `/login` |
| 03 Auth / Create account | `/register` |
| 04 Auth / Forgot password | `/forgot-password` |
| 10 Auth / Reset password | `/reset-password` |
| 05 User / My results | `/account` (history) |
| 05b User / Scan detail | `/account` (detail panel open) |
| 06 User / Disease info | `/disease-info` |
| 07–09 Admin | `/admin` (overview / users / diseases) |
| 11 Scan / Upload | `/scan` |
| 11b Scan / Consent | `/scan` (consent gate) |
| 12 Scan / Result | `/scan` (result state) |
| 13 Legal / Terms | `/terms` |
| 14 Legal / Privacy | `/privacy` |

The former `15 Triage` frame and `/triage` route were removed by product decision on 16 Jul 2026. Web scan-result frames must not include triage levels or clinical-advice panels.

Admin **Users** shows account metadata + **scan count only** (no per-user diagnoses or media) — privacy constraint.

## Responsive breakpoints (web)

| Breakpoint | Width | Notes |
|------------|-------|-------|
| Mobile | &lt; 640px | Stack CTAs; single-column sample cards; hide admin sidebar as horizontal nav |
| `sm` | ≥ 640px | Two-column sample grid |
| `md` | ≥ 768px | Standard padding `px-8`; admin sidebar appears |
| `lg` | ≥ 1024px | Three-column home samples; wider content |
| Desktop prototype | 1512px | Figma artboard width |

Safe rule: keep primary content in a centered `max-w-6xl` / `max-w-7xl` column; full-bleed only for header/footer/background washes.

## iOS safe areas

- Status bar + home indicator: keep interactive controls inside safe area insets.
- Tab bar clearance: ~49pt + home indicator.
- AR overlays (torch, cancel, Stop & Save): pin to safe edges; disclaimer strip above bottom chrome.
- Prefer 393×852 frames for mobile Figma (iPhone Pro logical size).

## UI states to design / implement

| State | Where | Expected |
|-------|-------|----------|
| Empty | History, admin users | Short copy + CTA (e.g. “No scans yet”) |
| Loading | Scan analyse, admin fetch | Disabled CTA + “Analysing…” / skeleton |
| Error | Auth, upload, quality gate | Inline `role="alert"`; 422 quality message |
| Low confidence | Result | Amber banner + professional-review copy |
| Consent required | `/scan` | Gate before upload |
| Offline / unreachable | Future FR-14 | Error message when API unreachable |

## Accessibility

- Text contrast AA on navy/muted over page and surface.
- Visible focus ring: accent `#4274D9` (~3px).
- Do not rely on color alone for triage (label + badge).
- Disclaimer text must remain readable at caption size (≥ 12px / 11pt).

## Handoff checklist for implementers

1. Prefer Tailwind tokens over hard-coded hex in new UI.
2. Reuse `Alert / Screening` copy on every result surface.
3. Confidence is **0–100** in APIs and UI.
4. Admin users: **count only** — never list diagnoses in sysadmin UI.
5. When adding a screen, add a Figma frame + update the Cover route map and this table.
6. **Web UI leads Figma** — do not remove implemented product sections (e.g. Try Scan on `/`) to match a slimmer Figma frame; update Figma to reflect the live web app instead.
