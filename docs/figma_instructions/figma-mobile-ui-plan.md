# Implementation Plan: Mobile UI → Figma (Pixel-Perfect)

**Status:** **FROZEN** — canonical editable rebuild on page `03 Mobile iOS UI (FROZEN)` (`98:13`); retired pages `01`/`02`/`04` removed 15 Jul 2026  
**Created:** 12 Jul 2026  
**Updated:** 15 Jul 2026  
**Specification source:** Device screenshots in repo folder `UI/` + SwiftUI `BrandColors` / feature views  
**Figma target:** [AR-DermX Web UI Prototype](https://www.figma.com/design/j7UsoTFS7GbEXI0r7H8bLO/AR-DermX-Web-UI-Prototype)  

| Page | Role |
|------|------|
| `03 Mobile iOS UI (FROZEN)` (`98:13`) | **Canonical** editable auto-layout rebuild M01–M13 + prototype links (all layers locked) |

**Retired:** `01 Mobile UI — editable draft`, `02 Mobile — UI screenshot source of truth`, `04 Mobile — QA side-by-side` (deleted from Figma after QA sign-off).

---

## Overview

Rebuild every mobile screen in Figma so that **every word, color, and layout detail matches the screenshots in `UI/` exactly**. This is a trace-and-measure exercise, not a reinterpretation. Web UI on canvas `Web UI only` stays as-is.

**Out of scope:** inventing new copy, swapping palette to web tokens, or “improving” hierarchy.

---

## Specification link

| Item | Location |
|------|----------|
| Screenshot bundle (source of truth) | [`UI/`](../UI/) — `M01`–`M13` PNG @ 1179×2556 (iPhone Pro @3x → **393×852** pt frames) |
| Figma file | `j7UsoTFS7GbEXI0r7H8bLO` |
| Figma workflow doc | [`figma-instructions.md`](figma-instructions.md) |
| SwiftUI source (reference only) | `mobile-ios/NativeApp/ARDermX/Features/` |
| Unity AR UI (reference only) | `mobile-ios/UnityProject/Assets/AR-DermX/` |

---

## Screenshot inventory (`UI/`)

| ID | File | Figma frame name | Area |
|----|------|------------------|------|
| M01 | `M01 Auth:Sign In.PNG` | `M01 Auth / Sign in` | SwiftUI auth |
| M02 | `M02 Register.PNG` | `M02 Auth / Register` | SwiftUI auth |
| M03 | `M03 Forgot Password.PNG` | `M03 Auth / Forgot password` | SwiftUI auth |
| M04 | `M04 Terms of Service .PNG` | `M04 Legal / Terms of Service` | SwiftUI legal |
| M05 | `M05 Privacy.PNG` | `M05 Legal / Privacy` | SwiftUI legal |
| M06 | `M06 Tab : Home.PNG` | `M06 Tab / Home` | SwiftUI tabs |
| M07 | `M07 Tab : Scan.PNG` | `M07 Tab / Scan` | SwiftUI tabs |
| M08 | `M08 Tab : History.PNG` | `M08 Tab / History` | SwiftUI tabs |
| M09 | `M09 Tab : Disease Info.PNG` | `M09 Tab / Disease Info` | SwiftUI tabs |
| M10 | `M10 Settings : Profile.PNG` | `M10 Settings / Profile` | SwiftUI settings |
| M11 | `M11 AR : Choose Mode.PNG` | `M11 AR / Choose Mode` | Unity AR |
| M12 | `M12 AR : Live Scan.PNG` | `M12 AR / Live Scan` | Unity AR |
| M13 | `M13 AR : Static Capture.PNG` | `M13 AR / Static Capture` | Unity AR |

**Note:** Duplicate `M10 Settings: Profile.PNG` (colon without spaces) is ignored; use `M10 Settings : Profile.PNG`.

**Device:** 1179×2556 px screenshots → Figma frames **393×852** (scale 1/3). Light mode. Status bar ~45% battery in captures.

**Not in bundle (still missing):** splash, scan result / Grad-CAM, batch results, history detail, loading/error AR states.

---

## Technical approach

### Fidelity rules (non-negotiable)

1. **Words** — Match screenshots character-for-character.
2. **Colors** — Sample from `UI/` PNGs (or `BrandColors`); do not use web `#00B4D8` unless the screenshot shows it.
3. **Layout** — 393×852 frames; measure against screenshot overlay.
4. **Typography** — SF Pro / system sans as in iOS screenshots.
5. **Components** — iOS kits only where they match; otherwise custom from screenshots.

### Figma structure

| Figma page | Contents |
|------------|----------|
| `00 Web UI Prototype` | Existing web frames — **unchanged** |
| `03 Mobile iOS UI (FROZEN)` | Cover map + `M01`–`M13` editable frames (locked) |
| `01 Design System` | Web clinical tokens + shared components |

### Sampled colors (from `UI/` — refine per screen)

| Role | Approx hex (M01 / M06 / M11) |
|------|------------------------------|
| Auth wash | `#C7D7E7` |
| Page bg | `#E8ECEF` / `#F3F5F7` |
| Primary CTA (enabled muted) | `#6398D2` |
| Tab active | `#1D4AA6` |
| AR Live CTA (tan) | `#AB886E` |
| AR dark button | `#2A2E38` |

---

## Phases

### Phase 0 — Intake — DONE

- [x] Screenshots received in `UI/`
- [x] Screen inventory table locked
- [x] Frame size: 393×852 pt
- [x] Duplicate M10 noted

### Phase 1 — Place screenshot references in Figma — DONE (archived)

- [x] Screenshot refs placed on retired page `02` (removed 15 Jul 2026; `UI/` remains source)
- [x] Cover / route map frame on frozen page `03`

### Phase 2 — Foundations + components

- [x] BrandColors mapped into editable frames (`#0057B7`, `#F3F5F7`, `#E3E7EB`, …)
- [x] Shared patterns: clinical panel, layer cards, tab bar, auth fields, AR chrome

### Phase 3 — Editable SwiftUI frames (M01–M10)

- [x] M01–M03 auth
- [x] M04–M05 legal
- [x] M06–M10 tabs (Home, Scan, History, Disease Info, Settings)

### Phase 4 — Editable Unity AR frames (M11–M13)

- [x] M11 Choose Mode
- [x] M12 Live Scan
- [x] M13 Static Capture
- [x] M13b Static Capture — Reminder popup (`212:2`, added 20 Jul 2026, owner-authorized UX hotfix): non-blocking `CaptureConditionReminderPopup` "Capture Tip" modal with Cancel/Continue; frozen M13 left untouched

### Phase 5 — QA and docs — DONE (frozen 15 Jul 2026)

- [x] Update [`figma-instructions.md`](figma-instructions.md) with mobile page IDs
- [x] Side-by-side pixel QA vs `UI/` (completed on retired page `04`; removed after sign-off)
- [x] Prototype links on page `03` (auth → tabs → AR flow)
- [x] PNG exports under [`figma-exports/mobile/`](figma-exports/mobile/)
- [x] QA report: [`figma-mobile-qa.md`](figma-mobile-qa.md)
- [x] Freeze page `03` — rename + lock all layers; delete pages `01`/`02`/`04`

---

## Per-frame acceptance checklist

See [`figma-mobile-qa.md`](figma-mobile-qa.md) for per-frame Pass/Partial results. Summary:

| Check | Result |
|-------|--------|
| All visible text matches screenshot exactly | Pass (all 13) |
| Background and fill colors match | Pass (M12/M13 camera placeholder Partial) |
| Font size and weight match | Pass |
| Spacing ±1 px at export scale | Pass |
| Icons match | Partial (tab bar SF Symbols, history thumbs) |
| Safe areas respected | Pass |
| Disclaimer / legal copy verbatim | Pass (M04, M05, M06–M07 disclaimers) |

---

## Dependencies

| Dependency | Owner | Notes |
|------------|-------|-------|
| `UI/` screenshots | You | Locked |
| Figma edit access | You | MCP connected |
| Extra states (results, splash) | You | Optional follow-up |

---

## Risks

| Risk | Mitigation |
|------|------------|
| Screenshot vs live app drift | Date-stamp; prefer `UI/` over code when they conflict |
| Duplicate M10 file | Use spaced filename only |
| Large PNG upload limits | Already under 10 MB each |

---

## Related commit (after Figma sync)

```
docs(figma): lock mobile UI screenshot inventory from UI/
```
