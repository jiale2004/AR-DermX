# Implementation Plan: Mobile UI → Figma (Pixel-Perfect)

**Status:** AR/Unity frames **M08–M10** built in Figma (`01 Mobile UI`); SwiftUI shell frames still waiting on screenshots  
**Created:** 12 Jul 2026  
**Updated:** 12 Jul 2026  
**Specification source:** Screenshots you will provide later (exact fidelity required)  
**Figma target:** [AR-DermX Web UI Prototype](https://www.figma.com/design/j7UsoTFS7GbEXI0r7H8bLO/AR-DermX-Web-UI-Prototype) — new mobile page/canvas (MCP file key `j7UsoTFS7GbEXI0r7H8bLO`)

---

## Overview

When you supply mobile UI screenshots, we will rebuild those screens in Figma so that **every word, color, and layout detail matches the screenshots exactly**. This is a trace-and-measure exercise, not a reinterpretation. Web UI on canvas `Web UI only` stays as-is; mobile work adds a dedicated Figma section without changing screenshot-supplied copy or spacing.

**Out of scope unless screenshots include them:** inventing new copy, swapping palette to match web tokens, or “improving” hierarchy.

---

## Specification link

| Item | Location |
|------|----------|
| Screenshot bundle | *You will provide* — one image per screen/state, named by flow step |
| Figma file | `j7UsoTFS7GbEXI0r7H8bLO` |
| Figma workflow doc | [`figma-instructions.md`](figma-instructions.md) |
| SwiftUI source (reference only) | `mobile-ios/NativeApp/ARDermX/Features/` |
| Unity AR UI (reference only) | `mobile-ios/UnityProject/Assets/AR-DermX/` |
| Web design tokens (do not apply to mobile unless screenshot matches) | [`frontend-web/DESIGN.md`](../frontend-web/DESIGN.md) |

---

## Technical approach

### Fidelity rules (non-negotiable)

1. **Words** — Copy in Figma text layers must match screenshots character-for-character (including punctuation, casing, line breaks, and disclaimer footnotes).
2. **Colors** — Sample hex from screenshots (or from `BrandColors` / asset catalog if screenshot is from simulator). Do not substitute web Figma tokens (`#00B4D8`, etc.) unless the screenshot shows those exact values.
3. **Layout** — Frame size = device shown in screenshot (e.g. iPhone 15 Pro 393×852 or as stated). Position, padding, alignment, and component sizes measured against the screenshot overlay.
4. **Typography** — Font family, weight, and size taken from screenshot inspection or SwiftUI `Font` definitions when available; Figma text styles created per distinct style observed.
5. **Components** — Prefer **iOS and iPadOS 26** / **iOS 18** kits already subscribed in the file; customize only where screenshots diverge from system defaults.

### Figma structure (proposed)

| Figma page | Canvas | Contents |
|------------|--------|----------|
| `00 Web UI Prototype` | `Web UI only` | Existing web frames — **unchanged** |
| `01 Mobile iOS UI` | `SwiftUI shell` | Splash, auth, home, history, settings, disease info, consent |
| `01 Mobile iOS UI` | `AR / Unity` | Mode menu (M08), live scan (M09), static capture (M10) — **built** |
| `01 Mobile iOS UI` | `Foundations` | Mobile color styles, text styles, spacing notes sampled from screenshots |
| `01 Mobile iOS UI` | `Components` | Buttons, nav bars, cards, badges reused across mobile frames |

### Tooling

- **Figma MCP** — `get_design_context` / `get_metadata` for verification after build; `use_figma` for edits when connected.
- **Screenshot overlay** — Place each screenshot as a locked reference layer at 50% opacity behind the built frame; remove only after pixel check passes.
- **Naming** — `NN Flow / Screen name` (e.g. `03 Auth / Sign in`), layers `Label`, `Primary CTA`, `Background wash`.

### Expected screenshot inventory (confirm when you send)

Provide PNG or PDF at **2× or native resolution**, one file per state:

**SwiftUI shell (likely)**

- [ ] Splash / launch
- [ ] Login
- [ ] Register
- [ ] Forgot password (if separate)
- [ ] Home / dashboard (signed in)
- [ ] Scan launcher / entry
- [ ] Body-part selection (if shown in your build)
- [ ] Gallery batch / upload progress
- [ ] Scan result (single) — incl. Grad-CAM, triage badge, disclaimer
- [ ] Batch results list
- [ ] Scan history list
- [ ] Scan history detail / media replay
- [ ] Disease info (list + search)
- [ ] Settings / profile
- [ ] Consent screen (if enabled)

**Unity AR (likely)**

- [x] Mode menu (M08 — Live AR Scan vs AR Capturing, vertical pills)
- [x] Live AR scan — guidance UI, distance/lighting, Stop & Save (M09)
- [ ] Live AR — detection overlay state
- [x] Static AR capture — framing UI, torch, gallery (M10)
- [ ] Loading / analysing state
- [ ] Error or low-confidence state (if you have one)

For each screenshot, note in the filename or a sidecar `README`:

- Device model and iOS version
- Light or dark mode
- Signed-in vs guest (if relevant)

---

## Phases

### Phase 0 — Intake and lock spec (blocked on you)

- [ ] Receive screenshot bundle + device/mode notes
- [ ] Build screen inventory table (screenshot filename → Figma frame name → source app area)
- [ ] Agree frame dimensions (e.g. iPhone 15 Pro logical points)
- [ ] Mark any screenshot that is outdated vs current app build

**Exit criteria:** Signed-off screen list; no missing states for primary flows (auth → home → scan → result → history).

### Phase 1 — Foundations from screenshots

- [ ] Sample colors from each screenshot → Figma color styles (`Mobile/…` prefix)
- [ ] Document text styles (size, weight, line height) per distinct style
- [ ] Record safe-area insets and tab bar height from screenshots
- [ ] Add a `00 Cover / Mobile route map` frame listing all screens and flows

**Exit criteria:** Foundation page matches sampled values; no reuse of web `figma.*` tokens unless screenshot proves same hex.

### Phase 2 — Shared mobile components

- [ ] Primary / secondary buttons (exact corner radius, padding, label typography from screenshots)
- [ ] Navigation bar, tab bar, back affordances
- [ ] Form fields (login, register, profile)
- [ ] Result cards, triage badges, disclaimer footnotes
- [ ] List rows (history, disease info)
- [ ] Loading and empty states (only if screenshots provided)

**Exit criteria:** Components built only from repeated patterns seen in screenshots; variants named consistently.

### Phase 3 — SwiftUI shell screens

- [ ] Place screenshot reference layer per frame
- [ ] Rebuild each SwiftUI screen at 1:1 layout
- [ ] Verify copy strings against screenshot OCR / manual read
- [ ] Wire prototype links for primary navigation path
- [ ] Secondary paths (settings, disease info) linked if in scope

**Exit criteria:** Side-by-side export of Figma frame vs screenshot shows no visible drift in copy, color, or spacing.

### Phase 4 — Unity AR screens

- [ ] Rebuild mode menu and scan overlays from AR screenshots
- [ ] Match guidance labels, sliders, buttons, status text exactly
- [ ] Live detection overlay styling (box stroke, label chips) per screenshot
- [ ] Link prototype: mode menu → live scan → result (as flows allow)

**Exit criteria:** AR frames pass same pixel check as Phase 3.

### Phase 5 — QA, handoff, and docs

- [ ] Run Figma MCP metadata pass — frame names, layer hygiene
- [ ] Complete checklist below for every frame
- [ ] Update [`figma-instructions.md`](figma-instructions.md) mobile section with canvas IDs and screen map
- [ ] Optional: export PNG handoff per screen to `docs/figma-exports/mobile/` for version control reference

**Exit criteria:** All frames checked; docs updated; you approve in Figma comments.

---

## Per-frame acceptance checklist

Use for **each** screen before marking done:

| Check | Pass? |
|-------|-------|
| All visible text matches screenshot exactly | |
| Background and fill colors match (ΔE negligible at a glance) | |
| Font size and weight match | |
| Horizontal and vertical spacing match (±1 px at export scale) | |
| Iconography matches (SF Symbol or custom asset) | |
| Safe areas respected (status bar, home indicator, notch) | |
| Interactive elements same size and position as screenshot | |
| Disclaimer / legal copy not shortened or paraphrased | |

---

## Dependencies

| Dependency | Owner | Notes |
|------------|-------|-------|
| Mobile UI screenshots | You | Blocks all build phases |
| Figma edit access | You | MCP already connected to `j7UsoTFS7GbEXI0r7H8bLO` |
| Device metadata per screenshot | You | Needed for correct frame size |
| Current app build | Optional | SwiftUI/Unity source helps resolve fonts when screenshot alone is ambiguous |
| Notion task board | Optional | Notion MCP requires auth; plan lives in repo until linked |

---

## Risks and mitigations

| Risk | Mitigation |
|------|------------|
| Screenshots from mixed devices / scales | Require device + resolution in intake; normalize to one Figma device frame per flow |
| Screenshot vs live app drift | Date screenshots; cross-check against `mobile-ios/NativeApp` when unclear |
| System UI (keyboard, pickers) varies | Capture dedicated screenshots with keyboard open if those states matter |
| Unity overlay hard to measure | Export from device at fixed resolution; use Figma measurement against reference layer |
| Accidental use of web palette | Prefix mobile styles `Mobile/`; forbid web token paste in mobile canvas |
| Long disclaimer text wrapping | Match line breaks from screenshot, not auto-resize guess |

---

## What to send when ready

1. **Screenshots** — PNG, named `NN-flow-screen-state.png`
2. **Device info** — e.g. “iPhone 14, iOS 17, light mode”
3. **Flow order** — short list: Splash → Login → … if not obvious from filenames
4. **Out-of-scope screens** — anything in the app you do *not* want in Figma yet

Reply in chat with the bundle (or a folder path in the repo). Work will follow this plan phase by phase with no creative deviation from your screenshots.

---

## Related commits (after execution)

Suggested commit when mobile Figma work completes:

```
docs(figma): add mobile iOS screens from screenshot reference
```

Separate Figma-only work does not require a code commit unless exports or tokens are checked into the repo.
