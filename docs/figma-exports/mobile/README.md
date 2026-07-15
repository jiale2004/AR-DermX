# Mobile UI exports (Figma vs `UI/`)

PNG exports for Phase 5 QA of the mobile Figma rebuild.

| Folder | Source | Size |
|--------|--------|------|
| [`reference/`](reference/) | Repo [`UI/`](../../UI/) device screenshots (source of truth) | 1179×2556 px (@3x) |
| [`editable/`](editable/) | Figma page `03 Mobile — editable (UI/ match)` exports | 393×852 pt |

## Frame map

| ID | Reference file | Editable export |
|----|----------------|-----------------|
| M01 | `M01 Auth:Sign In.PNG` | `editable/M01-auth-sign-in.png` |
| M02 | `M02 Register.PNG` | `editable/M02-auth-register.png` |
| M03 | `M03 Forgot Password.PNG` | `editable/M03-auth-forgot-password.png` |
| M04 | `M04 Terms of Service .PNG` | `editable/M04-legal-terms.png` |
| M05 | `M05 Privacy.PNG` | `editable/M05-legal-privacy.png` |
| M06 | `M06 Tab : Home.PNG` | `editable/M06-tab-home.png` |
| M07 | `M07 Tab : Scan.PNG` | `editable/M07-tab-scan.png` |
| M08 | `M08 Tab : History.PNG` | `editable/M08-tab-history.png` |
| M09 | `M09 Tab : Disease Info.PNG` | `editable/M09-tab-disease-info.png` |
| M10 | `M10 Settings : Profile.PNG` | `editable/M10-settings-profile.png` |
| M11 | `M11 AR : Choose Mode.PNG` | `editable/M11-ar-choose-mode.png` |
| M12 | `M12 AR : Live Scan.PNG` | `editable/M12-ar-live-scan.png` |
| M13 | `M13 AR : Static Capture.PNG` | `editable/M13-ar-static-capture.png` |

## Figma QA page

Side-by-side comparison (reference clone left, editable clone right): page **`04 Mobile — QA side-by-side`** (`105:2`) in [AR-DermX Web UI Prototype](https://www.figma.com/design/j7UsoTFS7GbEXI0r7H8bLO/AR-DermX-Web-UI-Prototype).

## Regenerating editable exports

1. Open page `03` in Figma.
2. Export each M01–M13 frame at 1× (393×852) or use Figma MCP `get_screenshot` with `maxDimension: 852`.
3. Save into `editable/` using the filenames above.

See [`figma-mobile-qa.md`](../figma-mobile-qa.md) for acceptance results.
