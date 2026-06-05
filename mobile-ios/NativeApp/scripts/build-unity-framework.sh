#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MOBILE_IOS_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"
UNITY_PROJECT="${MOBILE_IOS_DIR}/Builds/iOS/Unity-iPhone.xcodeproj"
PRODUCTS_DIR="${MOBILE_IOS_DIR}/Builds/iOS/Build/Products"
FRAMEWORK="${PRODUCTS_DIR}/Debug-iphoneos/UnityFramework.framework"

if [[ ! -d "${UNITY_PROJECT}" ]]; then
  echo "ERROR: Unity export not found at ${UNITY_PROJECT}"
  echo "Export iOS from Unity to mobile-ios/Builds/iOS first."
  exit 1
fi

echo "Building UnityFramework (Debug, iphoneos)..."
xcodebuild \
  -project "${UNITY_PROJECT}" \
  -scheme UnityFramework \
  -configuration Debug \
  -destination 'generic/platform=iOS' \
  SYMROOT="${PRODUCTS_DIR}" \
  build

if [[ ! -d "${FRAMEWORK}" ]]; then
  echo "ERROR: Build finished but framework was not found at ${FRAMEWORK}"
  exit 1
fi

DATA_SRC="${MOBILE_IOS_DIR}/Builds/iOS/Data"
METADATA="${FRAMEWORK}/Data/Managed/Metadata/global-metadata.dat"

# Unity exports often attach Data/ to Unity-iPhone instead of UnityFramework.
if [[ ! -f "${METADATA}" && -d "${DATA_SRC}" ]]; then
  echo "Embedding Unity Data bundle into UnityFramework.framework..."
  rm -rf "${FRAMEWORK}/Data"
  cp -R "${DATA_SRC}" "${FRAMEWORK}/Data"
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
