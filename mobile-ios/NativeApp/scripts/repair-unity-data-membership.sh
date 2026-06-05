#!/usr/bin/env bash
# Moves Unity export Data/ from Unity-iPhone app target into UnityFramework resources.
# Unity re-exports reset this; IL2CPP needs Data inside UnityFramework.framework at runtime.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MOBILE_IOS_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"
PBXPROJ="${MOBILE_IOS_DIR}/Builds/iOS/Unity-iPhone.xcodeproj/project.pbxproj"
DATA_BUILD_FILE="9D9DE4EA221D84E60049D9A1 /* Data in Resources */"
UNITY_APP_RESOURCES="1D60588D0D05DD3D006BFB54 /* Resources */"
UNITY_FRAMEWORK_RESOURCES="9D25AB9B213FB47800354C27 /* Resources */"

if [[ ! -f "${PBXPROJ}" ]]; then
  echo "ERROR: Unity Xcode project not found at ${PBXPROJ}"
  exit 1
fi

python3 - "${PBXPROJ}" "${DATA_BUILD_FILE}" "${UNITY_APP_RESOURCES}" "${UNITY_FRAMEWORK_RESOURCES}" <<'PY'
import sys
from pathlib import Path

path = Path(sys.argv[1])
data_line = f"\t\t\t\t{sys.argv[2]},\n"
app_phase = sys.argv[3]
framework_phase = sys.argv[4]

text = path.read_text()
if data_line not in text:
    print("WARN: Data build file entry not found; Unity export layout may have changed.")
    sys.exit(0)

if f"{framework_phase} =" not in text:
    print("ERROR: UnityFramework Resources phase not found in project.pbxproj")
    sys.exit(1)

# Remove Data from whichever Resources phase currently references it.
text = text.replace(data_line, "")

# Insert Data into UnityFramework Resources (before PrivacyInfo or closing files list).
marker = f"\t\t{framework_phase} = {{\n\t\t\tisa = PBXResourcesBuildPhase;\n\t\t\tbuildActionMask = 2147483647;\n\t\t\tfiles = (\n"
if marker not in text:
    print("ERROR: Could not locate UnityFramework Resources files block")
    sys.exit(1)

if data_line.strip() not in text:
    text = text.replace(
        marker,
        marker + data_line,
        1,
    )

path.write_text(text)
print("OK: Data folder assigned to UnityFramework target (removed from Unity-iPhone app target).")
PY
