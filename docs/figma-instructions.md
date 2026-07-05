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

Mobile AR capture and result screens remain in Unity/iOS; reference them in docs only unless a separate mobile Figma page is added later.

## Visual direction

- Style: Pastel dermatology — align palette with the responsive web branding (taupe washes `#E4E0E1`, clay neutrals `#D6C0B3`, cocoa ink `#493628`, terracotta accent `#AB886D`, supplementary peach/coral/green washes in hero gradients on `/`).
- Reference web UX: gradient + glass shells in [`frontend-web/src/index.css`](../frontend-web/src/index.css) and [`frontend-web/DESIGN.md`](../frontend-web/DESIGN.md).
- Tone: clean, calm, clinical, and modern.
- Suggested slogan: “Your skin, beautifully understood.”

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
