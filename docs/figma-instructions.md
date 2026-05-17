# Figma Instructions (AR-DermX)

Use this prompt when we continue the Figma build for AR-DermX.

## Prompt

Create a complete mobile iOS UI design for AR-DermX in Figma.

Destination file:
- https://www.figma.com/design/XyMlpcXoh9AGf7Pf04vJxk/AR?node-id=0-1&t=YkXNdzD3RcgMybgn-1

Reference for functions/flow:
- https://www.figma.com/make/u2TFqWtJj2QlDcST7cB6Ih/AR-DermX-App-Interface-Design?fullscreen=1&t=HOPkbpm3U0My2zR7-1

Required scope:
1. Main interface with "Get Started" button
2. Auth flow:
   - Login
   - Register
   - Reset Password
3. Home flow:
   - Home overview
   - History
   - Settings/Profile
4. AR scan flow:
   - Camera/AR Scan view
   - Capture confirmation / Retake
   - Analysis loading state
   - Results view
5. End-to-end flow:
   - Get Started -> Login/Sign up -> Home -> AR Scan -> View Results

Device requirements:
- Primary target: mobile iOS.
- Layout must be responsive for iPad auto-resizing behavior (use constraints and auto-layout).

Visual direction:
- Style: Pastel dermatology — align palette with the responsive web branding (taupe washes `#E4E0E1`, clay neutrals `#D6C0B3`, cocoa ink `#493628`, terracotta accent `#AB886D`, supplementary peach/coral/green washes in hero gradients shown on `/`).

Reference web UX:

- Gradient + glass shells on marketing and auth flows: [`frontend-web/src/index.css`](../frontend-web/src/index.css) and [`frontend-web/DESIGN.md`](../frontend-web/DESIGN.md).

- Tone: clean, calm, clinical, and modern.
- Suggested slogan: "Your skin, beautifully understood."

Design guidance:
- Use design tokens/variables for color, spacing, radius, and typography.
- Reuse design components whenever possible.
- Build consistent component variants (buttons, inputs, cards, tabs, chips, status badges).
- Ensure accessibility-conscious contrast and readable hierarchy.

Output expectations:
- Organized pages/sections for:
  - Foundations
  - Components
  - Screens and user flow
- Clickable prototype links between major screens.
- Named layers/components with clear conventions.

Notes:
- Prioritize production-ready UI structure over decorative complexity.
- Keep interactions realistic for a healthcare-adjacent app.
