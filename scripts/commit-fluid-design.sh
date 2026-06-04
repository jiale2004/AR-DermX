#!/usr/bin/env bash
# Commit fluid design changes. Best run from Terminal with Cursor and GitHub Desktop quit.
# If git hangs, move the repo out of iCloud Documents (e.g. ~/Projects/AR-DermX).

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO_ROOT"

echo "Stopping competing git processes..."
pkill -9 -f "CommandLineTools/usr/bin/git" 2>/dev/null || true
pkill -9 -f "GitHub Desktop.app/Contents/Resources/app/git" 2>/dev/null || true
sleep 2
rm -f .git/index.lock

add_path() {
  echo "  add $1"
  git add "$1"
}

echo "Staging files (one at a time)..."
add_path frontend-web/DESIGN.md
add_path frontend-web/README.md
add_path frontend-web/src/design/FluidBackgroundRenderer.js
add_path frontend-web/src/components/FluidBackground.jsx
add_path frontend-web/src/components/FilmGrainOverlay.jsx
add_path frontend-web/src/components/MarketingShell.jsx
add_path frontend-web/src/index.css
add_path frontend-web/src/pages/HomePage.jsx
add_path frontend-web/src/pages/UserLogin.jsx
add_path frontend-web/src/pages/RegisterPage.jsx
add_path frontend-web/src/pages/ForgotPasswordPage.jsx
add_path frontend-web/src/pages/ResetPasswordPage.jsx
add_path mobile-ios/NativeApp/DESIGN.md
add_path mobile-ios/NativeApp/ARDermX/Design/FluidBackground.metal
add_path mobile-ios/NativeApp/ARDermX/Design/FluidBackgroundView.swift
add_path mobile-ios/NativeApp/ARDermX/Design/FluidFieldModel.swift
add_path mobile-ios/NativeApp/ARDermX/Design/FilmGrainTexture.swift
add_path mobile-ios/NativeApp/ARDermX/Design/FilmGrainOverlay.swift
add_path mobile-ios/NativeApp/ARDermX/Design/LiquidGlass.swift
add_path mobile-ios/NativeApp/ARDermX/Design/MarketingBackground.swift
add_path mobile-ios/NativeApp/ARDermX/Features/Auth/LoginView.swift
add_path mobile-ios/NativeApp/ARDermX/Features/Auth/RegisterView.swift
add_path mobile-ios/NativeApp/ARDermX/Features/Auth/ForgotPasswordView.swift
add_path mobile-ios/NativeApp/ARDermX/Features/Splash/SplashView.swift
add_path mobile-ios/NativeApp/ARDermX/Resources/BrandColors.swift
add_path mobile-ios/NativeApp/ARDermX.xcodeproj/project.pbxproj

echo "Staged $(git diff --cached --name-only | wc -l | tr -d ' ') files"

git commit -m "$(cat <<'EOF'
Add fluid WebGL/Metal marketing backdrop with film grain on web and iOS.

Replace warm CSS gradients on marketing and auth shells with dual-tone
(#012696 / #A4E2C6) vortex FBM fields and 8% overlay grain for a
consistent deep-sea chromatic look across platforms.
EOF
)"

echo "Committed: $(git log -1 --oneline)"

BRANCH=$(git branch --show-current)
echo "Pushing branch: $BRANCH"
git push -u origin "$BRANCH"

echo "Done."
