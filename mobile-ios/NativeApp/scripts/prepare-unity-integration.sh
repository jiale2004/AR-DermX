#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
NATIVE_APP_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
MOBILE_IOS_DIR="$(cd "${NATIVE_APP_DIR}/.." && pwd)"
UNITY_EXPORT_DIR="${MOBILE_IOS_DIR}/Builds/iOS"
UNITY_PROJECT="${UNITY_EXPORT_DIR}/Unity-iPhone.xcodeproj"

if [[ ! -d "${UNITY_PROJECT}" ]]; then
  echo "ERROR: Unity iOS export not found."
  echo ""
  echo "Expected: ${UNITY_PROJECT}"
  echo ""
  echo "In Unity 6000.4.3f1:"
  echo "  1. File -> Build Settings -> iOS -> Switch Platform"
  echo "  2. Confirm SkinScanScene is the only enabled scene"
  echo "  3. Build to: ${UNITY_EXPORT_DIR}"
  exit 1
fi

echo "Unity export found at ${UNITY_EXPORT_DIR}"
echo "Regenerating ARDermX Xcode project (Unity linker flags)..."
cd "${NATIVE_APP_DIR}"
xcodegen generate --spec project.unity.yml

WORKSPACE="${NATIVE_APP_DIR}/ARDermX.xcworkspace"
PROJECT="${NATIVE_APP_DIR}/ARDermX.xcodeproj"

if [[ ! -d "${WORKSPACE}" ]]; then
  echo ""
  echo "Creating workspace (first-time setup)..."
  mkdir -p "${WORKSPACE}/xcshareddata"
  cat > "${WORKSPACE}/contents.xcworkspacedata" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<Workspace
   version = "1.0">
   <FileRef
      location = "group:ARDermX.xcodeproj">
   </FileRef>
   <FileRef
      location = "group:../Builds/iOS/Unity-iPhone.xcodeproj">
   </FileRef>
</Workspace>
EOF
fi

echo ""
echo "=== Xcode setup (manual, one time) ==="
echo ""
echo "1. Point active developer tools at full Xcode (fixes actool on future Unity builds):"
echo "   sudo xcode-select -s /Applications/Xcode.app/Contents/Developer"
echo ""
echo "2. Open workspace:"
echo "   open ${WORKSPACE}"
echo ""
echo "3. Select ARDermX target -> General -> Frameworks, Libraries, and Embedded Content"
echo "   Add UnityFramework.framework (from Unity-iPhone -> Products)"
echo "   Set: Embed & Sign"
echo ""
echo "4. Build Phases -> Target Dependencies -> add UnityFramework"
echo ""
echo "5. In Unity-iPhone project, select Data folder -> Target Membership:"
echo "   check UnityFramework only"
echo ""
echo "6. Build order (first time):"
echo "   - Build UnityFramework target"
echo "   - Run scheme ARDermX-Unity on your iPhone"
echo ""
echo "Scheme: ARDermX-Unity | Config: Debug-Unity"
