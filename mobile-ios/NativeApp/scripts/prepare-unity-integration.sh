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

IL2CPP_OUTPUT="${UNITY_EXPORT_DIR}/Il2CppOutputProject/Source/il2cppOutput"
if [[ -d "${IL2CPP_OUTPUT}" ]]; then
  DUP_COUNT="$(find "${IL2CPP_OUTPUT}" -name '* 2.*' 2>/dev/null | wc -l | tr -d ' ')"
  if [[ "${DUP_COUNT}" != "0" ]]; then
    echo "ERROR: Corrupt Unity export detected (${DUP_COUNT} duplicate '* 2.*' IL2CPP files)."
    echo "This causes linker errors such as Undefined symbol: _AffordanceStateData_Equals_*"
    echo ""
    echo "Fix in Unity:"
    echo "  1. Quit Xcode"
    echo "  2. rm -rf ${UNITY_EXPORT_DIR}"
    echo "  3. File -> Build Settings -> iOS -> Build to ${UNITY_EXPORT_DIR}"
    echo "  4. Re-run this script"
    exit 1
  fi
  if grep -rq "AffordanceStateData_Equals" "${IL2CPP_OUTPUT}" 2>/dev/null \
     && ! ls "${IL2CPP_OUTPUT}"/Unity.XR.Interaction.Toolkit*.cpp >/dev/null 2>&1; then
    echo "ERROR: Stale XR Interaction Toolkit IL2CPP references without matching sources."
    echo "Delete ${UNITY_EXPORT_DIR} and export iOS again from a clean folder."
    exit 1
  fi
fi

IL2CPP_DIR="${UNITY_EXPORT_DIR}/Il2CppOutputProject/IL2CPP"
IL2CPP_LIB="${IL2CPP_DIR}/libil2cpp"
IL2CPP_CONFIG="${IL2CPP_LIB}/il2cpp-config.h"
IL2CPP_PCH="${IL2CPP_LIB}/pch/pch-cpp.hpp"
IL2CPP_DUP_DIR="${UNITY_EXPORT_DIR}/Il2CppOutputProject/IL2CPP 2"

if [[ -d "${IL2CPP_DUP_DIR}" ]]; then
  echo "Repairing split IL2CPP export (merging 'IL2CPP 2' into IL2CPP)..."
  if [[ -d "${IL2CPP_DUP_DIR}/libil2cpp" ]]; then
    cp -R "${IL2CPP_DUP_DIR}/libil2cpp/"* "${IL2CPP_LIB}/"
  fi
  rm -rf "${IL2CPP_DUP_DIR}"
fi

IL2CPP_TIME_H="${IL2CPP_LIB}/os/Time.h"
UNITY_EDITOR_IL2CPP="/Applications/Unity/Hub/Editor/6000.4.3f1/PlaybackEngines/iOSSupport/il2cpp/libil2cpp"

if [[ ! -f "${IL2CPP_CONFIG}" || ! -f "${IL2CPP_TIME_H}" ]]; then
  if [[ -d "${UNITY_EDITOR_IL2CPP}" ]]; then
    echo "Repairing missing IL2CPP files from Unity Editor install..."
    mkdir -p "${IL2CPP_LIB}"
    rsync -a --ignore-existing "${UNITY_EDITOR_IL2CPP}/" "${IL2CPP_LIB}/"
  fi
fi

if [[ ! -f "${IL2CPP_CONFIG}" || ! -f "${IL2CPP_PCH}" || ! -f "${IL2CPP_TIME_H}" ]]; then
  echo "ERROR: IL2CPP export looks incomplete."
  echo "Missing: $([[ -f "${IL2CPP_CONFIG}" ]] || echo il2cpp-config.h) $([[ -f "${IL2CPP_PCH}" ]] || echo pch-cpp.hpp) $([[ -f "${IL2CPP_TIME_H}" ]] || echo os/Time.h)"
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

echo "Repairing Unity ARKit native linking (UnityARKit.m + libUnityARKit.a)..."
"${SCRIPT_DIR}/repair-unity-arkit-linking.sh"

echo "Repairing Unity Data target membership (UnityFramework needs Data/ at runtime)..."
"${SCRIPT_DIR}/repair-unity-data-membership.sh"

echo "Regenerating ARDermX Xcode project (Unity linker flags)..."
cd "${NATIVE_APP_DIR}"
xcodegen generate --spec project.unity.yml

SCHEME="${NATIVE_APP_DIR}/ARDermX.xcodeproj/xcshareddata/xcschemes/ARDermX-Unity.xcscheme"
if [[ -f "${SCHEME}" ]]; then
  sed -i '' 's/buildImplicitDependencies = "YES"/buildImplicitDependencies = "NO"/' "${SCHEME}"
fi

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
echo "4. ARDermX links a prebuilt UnityFramework.framework (not a Target Dependency)."
echo "   Rebuild Unity after each export with ./scripts/build-unity-framework.sh"
echo ""
echo "5. Build UnityFramework (required before ARDermX-Unity links):"
echo "   ./scripts/build-unity-framework.sh"
echo ""
echo "6. Then run scheme ARDermX-Unity on your iPhone"
echo ""
echo "Scheme: ARDermX-Unity | Config: Debug-Unity"
