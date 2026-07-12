# Figma Instructions (AR-DermX)

Use this document when continuing the AR-DermX Figma build or syncing design with `frontend-web`.

## Canonical Figma file (MCP-connected)

**Only edit this file.** Older files (`AR`, Figma Make references) are retired.

- **File:** [AR-DermX Web UI Prototype](https://www.figma.com/design/j7UsoTFS7GbEXI0r7H8bLO/AR-DermX-Web-UI-Prototype?node-id=45-2)
- **File key (MCP):** `j7UsoTFS7GbEXI0r7H8bLO`
- **Primary page:** `00 Web UI Prototype` (`3:2`)
- **Primary canvas:** `Web UI only` (`45:2`)

## Current screens (`Web UI only`)

| # | Frame | Maps to web route |
|---|-------|-------------------|
| 00 | Cover / Route Map | — |
| 01 | Home / Landing | `/` |
| 02 | Auth / Sign in | `/login` |
| 03 | Auth / Create account | `/register` |
| 04 | Auth / Forgot password | `/forgot-password` |
| 05 | User / My results | `/me/scans` |
| 06 | User / Disease info | disease info |
| 07 | Admin / Overview | `/admin` |
| 08 | Admin / Users | `/admin/users` |
| 09 | Admin / Disease info | `/admin/disease-info` |

Each screen uses shared clinical background washes, header/footer, and `Proto Button / …` navigation for prototype linking.

## Scope (web-first)

1. Public landing with iOS download CTA and “view past results on the web”
2. Auth: sign in, create account, forgot password
3. Signed-in user: scan history table, disease info
4. Admin console: overview stats/chart, users, disease encyclopedia
5. Clickable prototype links between major screens (footer + in-flow CTAs)

Mobile AR capture screens are built on Figma page **`01 Mobile UI`** (M08–M10). SwiftUI shell screens remain reference-only until screenshot pass — follow [`figma-mobile-ui-plan.md`](figma-mobile-ui-plan.md).

## Mobile iOS UI (AR / Unity — in Figma)

**Status:** AR guidance frames **M08–M10** built on page `01 Mobile UI` (file key `j7UsoTFS7GbEXI0r7H8bLO`).

| Frame | Purpose |
|-------|---------|
| M08 AR / Choose Scan Mode | Vertical pill mode menu (Live Scan, Capturing, Cancel) |
| M09 AR / Live Scan | Shared guidance UI, Stop & Save, torch, cancel |
| M10 AR / Static Capture | Guidance UI, capture, torch, gallery, cancel |

SwiftUI shell screens (auth, history, settings) remain **screenshot-driven** per [`figma-mobile-ui-plan.md`](figma-mobile-ui-plan.md).

## Planned: Mobile iOS UI (screenshot-driven)

**Status:** AR/Unity frames done; SwiftUI shell frames waiting on screenshots.

| Doc | Purpose |
|-----|---------|
| [`figma-mobile-ui-plan.md`](figma-mobile-ui-plan.md) | Full implementation plan, phases, acceptance checklist |
| Figma page `01 Mobile UI` | AR / Unity canvases (M08–M10 live) |

Do not infer mobile SwiftUI layouts from web frames unless a screenshot shows the same values.

## Visual direction

- Style: **Figma clinical blue** — deep navy `#0A2947`, primary action `#4274D9`, light page wash `#F0F4F8` / `#EEF4FF`, muted text `#64748B`, borders `#D9E2EC`.
- Web implementation: [`frontend-web/tailwind.config.js`](../frontend-web/tailwind.config.js) (`figma.*`, `accent.*`) and [`frontend-web/src/index.css`](../frontend-web/src/index.css).
- Mobile AR (Unity) reference frames on page `01 Mobile UI`: M08 mode menu, M09 live scan, M10 static capture; shared white torch/gallery icons from [`frontend-web/src/design/`](../frontend-web/src/design/).
- Tone: clean, calm, clinical, and modern.

## Design guidance

- Use design tokens/variables for color, spacing, radius, and typography.
- Reuse design components whenever possible (Material 3, Simple Design System, and iOS kits are subscribed in the file).
- Build consistent component variants (buttons, inputs, cards, tabs, chips, status badges).
- Ensure accessibility-conscious contrast and readable hierarchy.

## Output expectations

- Keep screens on `00 Web UI Prototype` organized left-to-right by flow.
- Named layers/components with clear conventions (`Proto Button / …`, route-prefixed frames).
- When adding states, include empty, loading, and error variants where the web app supports them.

## Notes

- Prioritize production-ready UI structure over decorative complexity.
- Keep interactions realistic for a healthcare-adjacent app.
- Implementation target: `frontend-web` (React + Tailwind). Map tokens to [`frontend-web/DESIGN.md`](../frontend-web/DESIGN.md).
