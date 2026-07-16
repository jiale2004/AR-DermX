# Web UI exports (Figma vs `frontend-web`)

PNG exports for the desktop web prototype (page `00 Web UI Prototype`; triage removed and retained frames re-locked 16 Jul 2026).

| Folder | Source | Size |
|--------|--------|------|
| [`editable/`](editable/) | Figma page `00 Web UI Prototype` (`3:2`) exports | 1512×982 pt (taller frames vary) |

**Implementation source of truth:** [`frontend-web/`](../../frontend-web/) — web UI leads Figma; update Figma when the live app changes.

## Frame map

| ID | Figma frame | Route / state | Editable export |
|----|-------------|---------------|-----------------|
| W00 | Cover / Route Map | — | `editable/W00-cover-route-map.png` |
| W01 | Home / Landing | `/` (hero + Try Scan) | `editable/W01-home-landing.png` |
| W02 | Auth / Sign in | `/login` | `editable/W02-auth-sign-in.png` |
| W03 | Auth / Create account | `/register` | `editable/W03-auth-register.png` |
| W04 | Auth / Forgot password | `/forgot-password` | `editable/W04-auth-forgot-password.png` |
| W05 | User / My results | `/account` | `editable/W05-user-my-results.png` |
| W05b | User / Scan detail | `/account` (detail open) | `editable/W05b-user-scan-detail.png` |
| W06 | User / Disease info | `/disease-info` | `editable/W06-user-disease-info.png` |
| W07 | Admin / Overview | `/admin` | `editable/W07-admin-overview.png` |
| W08 | Admin / Users | `/admin` (users tab) | `editable/W08-admin-users.png` |
| W09 | Admin / Disease info | `/admin` (diseases tab) | `editable/W09-admin-disease-info.png` |
| W10 | Auth / Reset password | `/reset-password` | `editable/W10-auth-reset-password.png` |
| W11 | Scan / Upload | `/scan` | `editable/W11-scan-upload.png` |
| W11b | Scan / Consent | `/scan` (consent gate) | `editable/W11b-scan-consent.png` |
| W12 | Scan / Result | `/scan` (result state) | `editable/W12-scan-result.png` |
| W13 | Legal / Terms | `/terms` | `editable/W13-legal-terms.png` |
| W14 | Legal / Privacy | `/privacy` | `editable/W14-legal-privacy.png` |

## Figma file

[AR-DermX Web UI Prototype](https://www.figma.com/design/j7UsoTFS7GbEXI0r7H8bLO/AR-DermX-Web-UI-Prototype) — file key `j7UsoTFS7GbEXI0r7H8bLO`.

## Regenerating editable exports

1. Open page `00 Web UI Prototype` in Figma.
2. Export each W00–W14 frame (including W05b and W11b state variants) at 1× (1512 px wide) or use Figma MCP `get_screenshot` with `maxDimension: 2048`.
3. Save into `editable/` using the filenames above.

See [`figma-handoff.md`](../figma-handoff.md) for route mapping and design tokens.
