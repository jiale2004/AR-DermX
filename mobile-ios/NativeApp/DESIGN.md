# AR-DermX Native App Design System

Native SwiftUI shell aligned with [`frontend-web/DESIGN.md`](../../frontend-web/DESIGN.md) and `frontend-web/tailwind.config.js`. Brand tokens live in `ARDermX/Resources/BrandColors.swift`.

---

## 1. Brand palette

| Token | Hex | Role |
|-------|-----|------|
| `primary` | `#F3F5F7` | App shell background |
| `primarySurface` | `#F8F9FA` | Elevated card body |
| `insetSurface` | `#E3E7EB` | Nested blocks inside cards |
| `layerWash` | `#E8ECEF` | Page wash behind layered screens |
| `accentHighlight` | `#B3D4F0` | Accent-tinted card headers |
| `primaryInk` | `#2F353A` | Body text |
| `muted` | `#6B7280` | Secondary/meta text |
| `secondaryNeutral` | `#CDD3D9` | Borders and dividers |
| `accent` | `#0057B7` | CTAs, links, tab tint |
| `accentHover` | `#004494` | Pressed accent |
| `accentInk` | `#FFFFFF` | Text on accent buttons |

---

## 2. Backgrounds and cards

**Auth / splash:** `AppBackground` — static layered wash (accent band + surface band). No Metal shader or film grain.

**Signed-in tabs:** `.appScreenBackground()` — light accent gradient over `layerWash`.

**Cards:** `ClinicalLayerCard` — accent header band, white body, border, shadow. Auth forms use `.clinicalPanel()` (accent top stripe + inset surface).

---

## 3. Implementation map

| Web | iOS |
|-----|-----|
| `MarketingShell` + `.app-fluid-background` | `AppBackground` / `.appScreenBackground()` |
| `.card` / `home-hero-panel` | `ClinicalLayerCard` / `.clinicalPanel()` |

---

## 4. Where to use each component

| Screen | Background | Panel |
|--------|------------|-------|
| Splash | `AppBackground` | — |
| Login / Register / Forgot | `AppBackground` | `.clinicalPanel()` |
| Home / Scan / History / Info / Settings | `.appScreenBackground()` | `ClinicalLayerCard` |

---

## 5. File layout

```
ARDermX/Design/
├── AppBackground.swift       # Static layered backdrop + tab screen wash
├── ClinicalCard.swift        # ClinicalLayerCard + clinicalPanel()
└── MarketingBackground.swift # Typealias to AppBackground (legacy name)
```
