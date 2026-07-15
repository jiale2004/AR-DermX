# Mobile Figma QA — Phase 5 (archived)

**Date:** 13 Jul 2026 (frozen **15 Jul 2026**)  
**Screenshot reference:** [`UI/`](../UI/) (repo folder; retired Figma page `02` removed)  
**Canonical Figma:** `03 Mobile iOS UI (FROZEN)` (`98:13`) — all layers locked  
**Side-by-side QA:** Completed on retired page `04` (removed after sign-off)  
**Exports:** [`figma-exports/mobile/`](figma-exports/mobile/)

---

## Summary

Phases 0–5 are complete. All 13 frames are frozen on `03 Mobile iOS UI (FROZEN)` with prototype navigation and PNG exports under `docs/figma-exports/mobile/`. Retired Figma pages `01`/`02`/`04` were deleted 15 Jul 2026.

**Overall:** Pass for structure, copy, and color direction. Partial pass for icon fidelity and AR camera placeholders (documented gaps below).

---

## Per-frame acceptance

| Frame | Text | Colors | Typography | Spacing | Icons | Safe area | Legal copy | Notes |
|-------|------|--------|------------|---------|-------|-----------|------------|-------|
| M01 Sign in | Pass | Pass | Pass | Pass | Partial | Pass | — | Auth panel + CTA match; logo mark simplified |
| M02 Register | Pass | Pass | Pass | Pass | Partial | Pass | Pass | Terms/Privacy tappable in prototype |
| M03 Forgot password | Pass | Pass | Pass | Pass | Pass | Pass | — | Close → Sign in linked |
| M04 Terms | Pass | Pass | Pass | Pass | Pass | Pass | Pass | Verbatim SwiftUI copy |
| M05 Privacy | Pass | Pass | Pass | Pass | Pass | Pass | Pass | Verbatim SwiftUI copy |
| M06 Home | Pass | Pass | Pass | Pass | Pass | Pass | Pass | Tab icons from `frontend-web/src/design/` |
| M07 Scan | Pass | Pass | Pass | Pass | Pass | Pass | Pass | Active Scan tab uses blue camera icon |
| M08 History | Pass | Pass | Pass | Pass | Pass | Pass | — | |
| M09 Disease Info | Pass | Pass | Pass | Pass | Pass | Pass | Pass | |
| M10 Settings | Pass | Pass | Pass | Pass | Pass | Pass | — | |
| M11 AR Choose Mode | Pass | Pass | Pass | Pass | Pass | Pass | — | Tan/dark CTAs sampled from screenshot |
| M12 AR Live Scan | Pass | Partial | Pass | Pass | Pass | Pass | — | Torch + cancel icons added; camera feed placeholder |
| M13 AR Static Capture | Pass | Partial | Pass | Pass | Pass | Pass | — | Gallery, torch, cancel + grid overlay icons added |

**Legend:** Pass = matches `UI/` at editable fidelity; Partial = intentional simplification or icon placeholder.

---

## Known gaps (follow-up optional)

1. **Tab bar icons** — Done: `home.png`, `camera.png`, `history.png`, `info.png`, `settings.png` from [`frontend-web/src/design/`](../frontend-web/src/design/) on M06–M10 (blue + light pill for active tab).
2. **AR camera feed** — M12/M13 use flat `#4A4745` placeholders instead of live camera texture from screenshots.
3. **History thumbnails** — Simplified gray tiles vs photo previews in `UI/M08`.
4. **Status bar** — Text approximation (time + battery %) vs native iOS status bar component.
5. **Prototype start frame** — Set manually in Figma Present mode to `M01 Auth / Sign in` (`100:91`); MCP cannot set `prototypeStartNode` on page nodes.

---

## Prototype flow (`03 Mobile iOS UI (FROZEN)`)

| From | Interaction | To |
|------|-------------|-----|
| M01 | Sign in CTA | M06 Home |
| M01 | Create an account | M02 Register |
| M01 | Forgot password? | M03 Forgot password |
| M02 | Create account CTA | M06 Home |
| M02 | Sign in (footer) | M01 |
| M02 | Terms / Privacy links | M04 / M05 |
| M03 | Close | M01 |
| M06–M10 | Tab bar (non-active tabs) | Respective tab frame |
| M07 | Start AR scan | M11 Choose Mode |
| M11 | AR Live Scan | M12 |
| M11 | AR Capturing | M13 |
| M11 | Cancel | M07 Scan |

**Total links wired:** 31 (including tab navigation on all five tab screens).

---

## QA fixes applied in Phase 5

- M09 large title `Info` set to 41px to match other tab screens.
- M07 multi-upload helper text constrained to 353px width.
- M11 AR CTAs renamed (`CTA / AR Live Scan`, `CTA / AR Static Capture`, `CTA / Cancel AR`).
- M12/M13 control icons: torch (`Resources/flashlight.png`), gallery (SVG), cancel (SVG), grid overlay on M13.
- M06–M10 tab bar icons from `frontend-web/src/design/*.png` with active-state blue tint + light pill.
- M12: removed accidental red layout grid on bottom panel; fixed button row order to **Torch | Stop & Save | Cancel**.
- Page `04` side-by-side QA rows completed then removed with page cleanup (15 Jul 2026).
