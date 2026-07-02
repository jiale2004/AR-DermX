#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MOBILE_IOS_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"
UNITY_PROJECT="${MOBILE_IOS_DIR}/Builds/iOS/Unity-iPhone.xcodeproj"
PRODUCTS_DIR="${MOBILE_IOS_DIR}/Builds/iOS/Build/Products"
FRAMEWORK="${PRODUCTS_DIR}/Debug-iphoneos/UnityFramework.framework"
FRAMEWORK_BINARY="${FRAMEWORK}/UnityFramework"
IL2CPP_ARCHIVE="${PRODUCTS_DIR}/Debug-iphoneos/il2cpp.a"

strip_codesign_blockers() {
  local target="$1"
  xattr -cr "${target}" 2>/dev/null || true
  xattr -d com.apple.FinderInfo "${target}" 2>/dev/null || true
  xattr -d 'com.apple.fileprovider.fpfs#P' "${target}" 2>/dev/null || true
}

resolve_signing_identity() {
  security find-identity -v -p codesigning 2>/dev/null \
    | awk -F'"' '/Apple Development/ { print $2; exit }'
}

sign_framework_at_path() {
  local framework_path="$1"
  local identity="$2"

  strip_codesign_blockers "${framework_path}"
  if codesign --verify --deep --strict "${framework_path}" >/dev/null 2>&1; then
    return 0
  fi

  codesign --force --sign "${identity}" --timestamp=none --generate-entitlement-der "${framework_path}"
  codesign --verify --deep --strict "${framework_path}"
}

recover_codesign_failure() {
  local identity="$1"
  local staging_dir staged

  staging_dir="$(mktemp -d)"
  staged="${staging_dir}/UnityFramework.framework"
  COPYFILE_DISABLE=1 ditto --noextattr --noqtn "${FRAMEWORK}" "${staged}"

  echo "Re-signing UnityFramework from a clean staging copy..."
  sign_framework_at_path "${staged}" "${identity}"

  rm -rf "${FRAMEWORK}"
  COPYFILE_DISABLE=1 ditto --noextattr --noqtn "${staged}" "${FRAMEWORK}"
  rm -rf "${staging_dir}"

  dot_clean -m "${FRAMEWORK}" 2>/dev/null || true
  strip_codesign_blockers "${FRAMEWORK}"
  sign_framework_at_path "${FRAMEWORK}" "${identity}"
}

if [[ ! -d "${UNITY_PROJECT}" ]]; then
  echo "ERROR: Unity export not found at ${UNITY_PROJECT}"
  echo "Export iOS from Unity to mobile-ios/Builds/iOS first."
  exit 1
fi

UNITY_EXPORT_STAMP="${MOBILE_IOS_DIR}/Builds/iOS/Data/Managed/Metadata/global-metadata.dat"
UNITY_SCRIPTS_DIR="${MOBILE_IOS_DIR}/UnityProject/Assets/AR-DermX/Scripts"
if [[ -d "${UNITY_SCRIPTS_DIR}" && -f "${UNITY_EXPORT_STAMP}" ]]; then
  latest_unity_script="$(
    python3 - <<'PY' "${UNITY_SCRIPTS_DIR}"
import pathlib
import sys

scripts_dir = pathlib.Path(sys.argv[1])
latest = None
for path in scripts_dir.rglob("*.cs"):
    stat = path.stat()
    if latest is None or stat.st_mtime > latest[0]:
        latest = (stat.st_mtime, path)
if latest is not None:
    print(latest[1])
PY
  )"

  if [[ -n "${latest_unity_script}" && "${latest_unity_script}" -nt "${UNITY_EXPORT_STAMP}" ]]; then
    echo "WARNING: Unity C# scripts are newer than the last iOS export."
    echo "Newest script: ${latest_unity_script}"
    echo "Re-export from Unity Editor (File -> Build Settings -> Build) to mobile-ios/Builds/iOS"
    echo "before relying on recent Unity script changes."
  fi
fi

IDENTITY="$(resolve_signing_identity)"
if [[ -z "${IDENTITY}" ]]; then
  echo "ERROR: No Apple Development signing identity found."
  exit 1
fi

echo "Repairing Unity iOS export (IL2CPP / ARKit / Data membership)..."
"${SCRIPT_DIR}/prepare-unity-integration.sh"

echo "Building UnityFramework (Debug, iphoneos)..."
set +e
xcodebuild \
  -project "${UNITY_PROJECT}" \
  -scheme UnityFramework \
  -configuration Debug \
  -destination 'generic/platform=iOS' \
  SYMROOT="${PRODUCTS_DIR}" \
  build
XCODEBUILD_EXIT=$?
set -e

if [[ ! -f "${IL2CPP_ARCHIVE}" ]]; then
  echo "ERROR: GameAssembly did not produce ${IL2CPP_ARCHIVE}."
  echo "This usually means IL2CPP failed to compile (e.g. missing os/Time.h)."
  echo "Try:"
  echo "  rm -rf ~/Library/Developer/Xcode/DerivedData/Unity-iPhone-*"
  echo "  ./scripts/prepare-unity-integration.sh"
  echo "  ./scripts/build-unity-framework.sh"
  exit 1
fi

if [[ ! -f "${FRAMEWORK_BINARY}" ]]; then
  echo "ERROR: UnityFramework binary was not produced."
  exit "${XCODEBUILD_EXIT:-1}"
fi

if [[ "${XCODEBUILD_EXIT}" -ne 0 ]]; then
  echo "ERROR: xcodebuild failed after producing il2cpp.a; refusing to reuse a stale framework."
  exit "${XCODEBUILD_EXIT}"
fi

if sign_framework_at_path "${FRAMEWORK}" "${IDENTITY}"; then
  :
elif recover_codesign_failure "${IDENTITY}"; then
  echo "Recovered from xcodebuild CodeSign failure."
else
  echo "ERROR: UnityFramework could not be signed."
  echo "If the repo is under iCloud Drive (Documents/GitHub), move it to a local folder such as ~/Developer."
  exit 1
fi

DATA_SRC="${MOBILE_IOS_DIR}/Builds/iOS/Data"
METADATA="${FRAMEWORK}/Data/Managed/Metadata/global-metadata.dat"

# Unity exports often attach Data/ to Unity-iPhone instead of UnityFramework.
if [[ ! -f "${METADATA}" && -d "${DATA_SRC}" ]]; then
  echo "Embedding Unity Data bundle into UnityFramework.framework..."
  rm -rf "${FRAMEWORK}/Data"
  ditto --noextattr --noqtn "${DATA_SRC}" "${FRAMEWORK}/Data"
  recover_codesign_failure "${IDENTITY}"
fi

if [[ ! -f "${METADATA}" ]]; then
  echo "ERROR: UnityFramework.framework is missing ${METADATA}"
  echo "Run: cd mobile-ios/NativeApp && ./scripts/prepare-unity-integration.sh"
  echo "Then rebuild UnityFramework. In Xcode: Data -> Target Membership -> UnityFramework only."
  exit 1
fi

echo ""
echo "OK: ${FRAMEWORK}"
echo "OK: ${METADATA}"
