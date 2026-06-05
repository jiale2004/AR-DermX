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

IL2CPP_DIR="${UNITY_EXPORT_DIR}/Il2CppOutputProject/IL2CPP"
IL2CPP_CONFIG="${IL2CPP_DIR}/libil2cpp/il2cpp-config.h"
IL2CPP_DUP_DIR="${UNITY_EXPORT_DIR}/Il2CppOutputProject/IL2CPP 2"

if [[ ! -f "${IL2CPP_CONFIG}" && -d "${IL2CPP_DUP_DIR}/libil2cpp" ]]; then
  echo "Repairing split IL2CPP export (copying headers from 'IL2CPP 2')..."
  cp "${IL2CPP_DUP_DIR}/libil2cpp/"* "${IL2CPP_DIR}/libil2cpp/"
  rm -rf "${IL2CPP_DUP_DIR}"
elif [[ -d "${IL2CPP_DUP_DIR}" ]]; then
  echo "Removing duplicate IL2CPP 2 folder..."
  rm -rf "${IL2CPP_DUP_DIR}"
fi

if [[ ! -f "${IL2CPP_CONFIG}" ]]; then
  echo "ERROR: IL2CPP export looks incomplete (missing il2cpp-config.h)."
  echo "In Unity: delete ${UNITY_EXPORT_DIR} and export iOS again to a clean folder."
  exit 1
fi

UNITY_ARKIT_M="${UNITY_EXPORT_DIR}/Libraries/com.unity.xr.arkit/Runtime/iOS/UnityARKit.m"
if [[ ! -f "${UNITY_ARKIT_M}" ]]; then
  ARKIT_SOURCE="$(find "${MOBILE_IOS_DIR}/UnityProject/Library/PackageCache" -path '*/com.unity.xr.arkit*/Runtime/iOS/UnityARKit.m' 2>/dev/null | head -1 || true)"
  if [[ -n "${ARKIT_SOURCE}" ]]; then
    echo "Repairing missing UnityARKit.m (copying from Unity PackageCache)..."
    mkdir -p "$(dirname "${UNITY_ARKIT_M}")"
    cp "${ARKIT_SOURCE}" "${UNITY_ARKIT_M}"
  else
    echo "ERROR: UnityARKit.m is missing from the iOS export."
    echo "Re-export from Unity after opening the project once so PackageCache is populated."
    exit 1
  fi
fi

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
echo "3. Confirm Project Navigator shows BOTH projects: ARDermX and Unity-iPhone."
echo "   If Unity-iPhone is missing: File -> Add Files to Workspace ->"
echo "   ../Builds/iOS/Unity-iPhone.xcodeproj (reference only)."
echo ""
echo "4. ARDermX target should already list UnityFramework under Target Dependencies"
echo "   (from project.unity.yml). If not, add Unity-iPhone/UnityFramework manually."
echo ""
echo "5. In Unity-iPhone project, select Data folder -> Target Membership:"
echo "   check UnityFramework only"
echo ""
echo "6. Build order (first time):"
echo "   - Build UnityFramework target"
echo "   - Run scheme ARDermX-Unity on your iPhone"
echo ""
echo "Scheme: ARDermX-Unity | Config: Debug-Unity"
