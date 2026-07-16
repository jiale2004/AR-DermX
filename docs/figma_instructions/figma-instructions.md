# Figma Instructions (AR-DermX)

Use this document when continuing the AR-DermX Figma build or syncing design with `frontend-web`.

## Canonical Figma file (MCP-connected)

**Only edit this file.** Older files (`AR`, Figma Make references) are retired.

- **File:** [AR-DermX Web UI Prototype](https://www.figma.com/design/j7UsoTFS7GbEXI0r7H8bLO/AR-DermX-Web-UI-Prototype?node-id=45-2)
- **File key (MCP):** `j7UsoTFS7GbEXI0r7H8bLO`
- **Primary page:** `00 Web UI Prototype` (`3:2`)
- **Primary canvas:** `Web UI only` (`45:2`)

## Current screens (`Web UI only` / page `00 Web UI Prototype`)

| # | Frame | Maps to web route |
|---|-------|-------------------|
| 00 | Cover / Route Map | — |
| 01 | Home / Landing | `/` |
| 02 | Auth / Sign in | `/login` |
| 03 | Auth / Create account | `/register` |
| 04 | Auth / Forgot password | `/forgot-password` |
| 05 | User / My results | `/account` |
| 06 | User / Disease info | `/disease-info` |
| 07 | Admin / Overview | `/admin` |
| 08 | Admin / Users | `/admin` (users; scan count only) |
| 09 | Admin / Disease info | `/admin` (diseases) |
| 10 | Auth / Reset password | `/reset-password` |
| 11 | Scan / Upload | `/scan` |
| 12 | Scan / Result | `/scan` (result state) |
| 13 | Legal / Terms | `/terms` |
| 14 | Legal / Privacy | `/privacy` |

**Design System page:** `01 Design System` — clinical variables (`AR-DermX / Clinical`) + shared components (buttons, input, alerts, panel, metric, confidence).

Handoff (tokens, breakpoints, states): [`figma-handoff.md`](figma-handoff.md).


## Scope (web-first)

1. Public landing with iOS download CTA and “view past results on the web”
2. Auth: sign in, create account, forgot password, **reset password**
3. Signed-in user: scan history, disease info, **scan upload + result**
4. Admin console: overview stats/chart, users (**scan counts only**), disease editor
5. Clickable prototype links between major screens (footer + in-flow CTAs)
6. Shared **design tokens** and **components** on page `01 Design System`


Mobile screens are driven by device screenshots in [`UI/`](../UI/). **Canonical Figma page:** `03 Mobile iOS UI (FROZEN)` (`98:13`) — see [`figma-mobile-ui-plan.md`](figma-mobile-ui-plan.md).

## Mobile iOS UI (screenshot-driven)

**Source of truth:** [`UI/`](../UI/) (`M01`–`M13`, 1179×2556 → Figma **393×852**).

| Figma page | Contents |
|------------|----------|
| `03 Mobile iOS UI (FROZEN)` (`98:13`) | **Canonical** editable rebuild M01–M13 + prototype links — **locked; do not edit** |

**Retired (15 Jul 2026):** Pages `01 Mobile UI — editable draft`, `02 Mobile — UI screenshot source of truth`, and `04 Mobile — QA side-by-side` were removed after QA. Screenshot refs remain in repo [`UI/`](../UI/); PNG exports in [`figma-exports/mobile/`](figma-exports/mobile/).

| Frame | Screenshot |
|-------|------------|
| M01 Auth / Sign in | `UI/M01 Auth:Sign In.PNG` |
| M02 Auth / Register | `UI/M02 Register.PNG` |
| M03 Auth / Forgot password | `UI/M03 Forgot Password.PNG` |
| M04 Legal / Terms of Service | `UI/M04 Terms of Service .PNG` |
| M05 Legal / Privacy | `UI/M05 Privacy.PNG` |
| M06 Tab / Home | `UI/M06 Tab : Home.PNG` |
| M07 Tab / Scan | `UI/M07 Tab : Scan.PNG` |
| M08 Tab / History | `UI/M08 Tab : History.PNG` |
| M09 Tab / Disease Info | `UI/M09 Tab : Disease Info.PNG` |
| M10 Settings / Profile | `UI/M10 Settings : Profile.PNG` |
| M11 AR / Choose Mode | `UI/M11 AR : Choose Mode.PNG` |
| M12 AR / Live Scan | `UI/M12 AR : Live Scan.PNG` |
| M13 AR / Static Capture | `UI/M13 AR : Static Capture.PNG` |

Phases 0–5 are complete. All 13 frames are frozen on page `03 Mobile iOS UI (FROZEN)` (`98:13`). PNG exports under `docs/figma-exports/mobile/`. Retired Figma pages `01`/`02`/`04` removed 15 Jul 2026.

**Web UI exports:** Desktop frames W00–W14 (plus 05b / 11b) under [`figma-exports/WebUI/`](figma-exports/WebUI/) — page `00 Web UI Prototype` (`3:2`). W15 triage was removed by product decision on 16 Jul 2026; remaining frames are locked.

Do not infer mobile layouts from web frames or [`frontend-web/DESIGN.md`](../frontend-web/DESIGN.md) unless a screenshot shows the same values.

## Visual direction

- **Web:** Clinical blue — deep navy `#0A2947`, primary action `#4274D9`, light page wash `#F0F4F8` / `#EEF4FF`, muted text `#64748B`, borders `#D9E2EC` (see [`frontend-web/tailwind.config.js`](../frontend-web/tailwind.config.js)).
- **Mobile:** Sample colors from [`UI/`](../UI/) only — e.g. auth wash `#C7D7E7`, tab active `#1D4AA6`, AR Live CTA `#AB886E`, AR dark button `#2A2E38`.
- Tone: clean, calm, clinical, and modern.

## Design guidance

- Use design tokens/variables for color, spacing, radius, and typography.
- Reuse design components whenever possible (Material 3, Simple Design System, and iOS kits are subscribed in the file).
- Build consistent component variants (buttons, inputs, cards, tabs, and chips). Do not add web triage status badges or clinical-advice panels.
- Ensure accessibility-conscious contrast and readable hierarchy.

## Output expectations

- Keep screens on `00 Web UI Prototype` organized left-to-right by flow.
- Named layers/components with clear conventions (`Proto Button / …`, route-prefixed frames).
- When adding states, include empty, loading, and error variants where the web app supports them.

## Notes

- Prioritize production-ready UI structure over decorative complexity.
- Keep interactions realistic for a healthcare-adjacent app.
- Implementation target: `frontend-web` (React + Tailwind). Map tokens to [`frontend-web/DESIGN.md`](../frontend-web/DESIGN.md).
