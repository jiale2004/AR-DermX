# AR-DermX Native App Design System

Native SwiftUI shell aligned with [`frontend-web/DESIGN.md`](../../frontend-web/DESIGN.md). Brand tokens live in `ARDermX/Resources/BrandColors.swift`.

---

## 1. Brand palette

The app shares the web 60-30-10 palette for in-app surfaces (home, scan, settings):

| Token | Hex | Role |
|-------|-----|------|
| `primary` | `#E4E0E1` | Default page background (in-app) |
| `primarySurface` | `#FAFAFA` | Cards, inputs |
| `primaryInk` | `#493628` | Body text on light surfaces |
| `accent` | `#AB886D` | Primary CTA, links |
| `accentInk` | `#FFFFFF` | Text on accent buttons |

Marketing and auth screens add a **fluid backdrop** palette:

| Token | Hex | Role |
|-------|-----|------|
| `fluidDeepBlue` | `#012696` | Fluid field base tone |
| `fluidMint` | `#A4E2C6` | Fluid field highlight tone |

---

## 2. Fluid marketing backdrop

Auth, splash, and other marketing-style screens use `MarketingBackground`:

1. **`FluidBackgroundView`** — Metal fragment shader (`FluidBackground.metal`) mirroring the web `FluidBackgroundRenderer`: deep blue `#012696`, mint `#A4E2C6`, five-octave simplex FBM, slow vortex motion (`FluidFieldModel.motionSpeed` = **0.6**). Animation pauses when Reduce Motion is enabled; a static blue-to-mint gradient fallback is implied by the clear color.
2. **`FilmGrainOverlay`** — tiled procedural grain (`FilmGrainTexture`, four octaves, 256 px tile, `baseFrequency` **0.9**) at **8%** opacity with `.overlay` blend mode.

Frosted content panels use **`liquidGlassPanel()`** (`LiquidGlass.swift`): translucent `primarySurface`, ultra-thin material blur, white hairline border, soft shadow — equivalent to web `home-hero-panel`.

---

## 3. Implementation map

| Web | iOS |
|-----|-----|
| `MarketingShell` | `MarketingBackground` |
| `FluidBackgroundRenderer.js` | `FluidBackgroundView` + `FluidBackground.metal` |
| `FilmGrainOverlay.jsx` | `FilmGrainOverlay` + `FilmGrainTexture` |
| `home-hero-panel` | `liquidGlassPanel()` |

---

## 4. Where to use each component

| Screen | Background | Panel |
|--------|--------------|-------|
| Splash | `MarketingBackground` | — |
| Login | `MarketingBackground` | `liquidGlassPanel()` on form card |
| Register | `MarketingBackground` | `liquidGlassPanel()` on form stack |
| Forgot password | `MarketingBackground` | `liquidGlassPanel()` on form stack |
| Home / scan / settings | `BrandColors.primary` | `BrandColors.primarySurface` cards |

---

## 5. Accessibility and performance

- **Reduce Motion**: fluid animation time is frozen at zero; grain overlay remains.
- **Metal**: 30 fps cap on `MTKView`; low-power friendly.
- **Contrast**: place primary copy inside `liquidGlassPanel()` so `primaryInk` meets contrast on the frosted surface.

---

## 6. File layout

```
ARDermX/Design/
├── FluidFieldModel.swift      # Uniforms + palette constants
├── FluidBackground.metal      # fluidVertex / fluidFragment shaders
├── FluidBackgroundView.swift  # MTKView + FluidMetalRenderer
├── FilmGrainTexture.swift     # Procedural tile generator
├── FilmGrainOverlay.swift     # SwiftUI grain layer
├── LiquidGlass.swift          # liquidGlassPanel modifier
└── MarketingBackground.swift  # Composed backdrop shell
```
