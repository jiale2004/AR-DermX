#!/usr/bin/env bash
# Wires Unity ARKit native plugin into UnityFramework after incomplete Unity iOS exports.
# Fixes linker errors: _NSData_*, _UnityARKit_* from libGameAssembly.a.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MOBILE_IOS_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"
UNITY_EXPORT_DIR="${MOBILE_IOS_DIR}/Builds/iOS"
PBXPROJ="${UNITY_EXPORT_DIR}/Unity-iPhone.xcodeproj/project.pbxproj"
ARKIT_M="${UNITY_EXPORT_DIR}/Libraries/com.unity.xr.arkit/Runtime/iOS/UnityARKit.m"
ARKIT_LIB_DIR="${UNITY_EXPORT_DIR}/Libraries/com.unity.xr.arkit/Runtime/iOS/Xcode2600"
ARKIT_LIB="${ARKIT_LIB_DIR}/libUnityARKit.a"

if [[ ! -f "${PBXPROJ}" ]]; then
  echo "ERROR: Unity Xcode project not found at ${PBXPROJ}"
  exit 1
fi

if [[ ! -f "${ARKIT_M}" ]]; then
  echo "ERROR: ${ARKIT_M} is missing. Run prepare-unity-integration.sh first."
  exit 1
fi

ARKIT_SOURCE_LIB="$(find "${MOBILE_IOS_DIR}/UnityProject/Library/PackageCache" -path '*/com.unity.xr.arkit*/Runtime/iOS/Xcode2600/libUnityARKit.a' 2>/dev/null | head -1 || true)"
if [[ -z "${ARKIT_SOURCE_LIB}" || ! -f "${ARKIT_SOURCE_LIB}" ]]; then
  echo "ERROR: libUnityARKit.a not found in Unity PackageCache."
  echo "Open the Unity project once so com.unity.xr.arkit is restored, then re-export iOS."
  exit 1
fi

mkdir -p "${ARKIT_LIB_DIR}"
if [[ ! -f "${ARKIT_LIB}" ]] || ! cmp -s "${ARKIT_SOURCE_LIB}" "${ARKIT_LIB}"; then
  echo "Copying libUnityARKit.a into Unity export..."
  cp "${ARKIT_SOURCE_LIB}" "${ARKIT_LIB}"
fi

python3 - "${PBXPROJ}" <<'PY'
import sys
from pathlib import Path

path = Path(sys.argv[1])
text = path.read_text()
marker = "F1E2D3C4B5A6011122233344 /* UnityARKit.m */"
if marker in text:
    print("OK: Unity ARKit linking already repaired.")
    sys.exit(0)

# Stable IDs (24 hex) for idempotent re-runs after Unity re-export wipes custom entries.
M_REF = "F1E2D3C4B5A6011122233344"
M_BUILD = "F1E2D3C4B5A6011122233345"
LIB_REF = "F1E2D3C4B5A6011122233346"
LIB_BUILD = "F1E2D3C4B5A6011122233347"
FW_REF = "F1E2D3C4B5A6011122233348"
FW_BUILD = "F1E2D3C4B5A6011122233349"
PKG_GROUP = "F1E2D3C4B5A6011122233350"
RUNTIME_GROUP = "F1E2D3C4B5A6011122233351"
IOS_GROUP = "F1E2D3C4B5A6011122233352"
XCODE_GROUP = "F1E2D3C4B5A6011122233353"

sources_phase = "9D25AB98213FB47800354C27 /* Sources */"
frameworks_phase = "9D25AB99213FB47800354C27 /* Frameworks */"
libraries_group = "D8A1C7220E80637F000160D3 /* Libraries */"
frameworks_group = "5623C57417FDCB0800090B9E /* Frameworks */"

unity_fw_configs = (
    "9D25ABAA213FB47800354C27 /* Debug */",
    "9D25ABA7213FB47800354C27 /* Release */",
    "9D25ABA8213FB47800354C27 /* ReleaseForProfiling */",
    "9D25ABA9213FB47800354C27 /* ReleaseForRunning */",
)

lib_search_entry = '\t\t\t\t\t"$(PROJECT_DIR)/Libraries/com.unity.xr.arkit/Runtime/iOS/Xcode2600",\n'

pbx_build_file = f"""
\t\t{M_BUILD} /* UnityARKit.m in Sources */ = {{isa = PBXBuildFile; fileRef = {M_REF} /* UnityARKit.m */; }};
\t\t{LIB_BUILD} /* libUnityARKit.a in Frameworks */ = {{isa = PBXBuildFile; fileRef = {LIB_REF} /* libUnityARKit.a */; }};
\t\t{FW_BUILD} /* ARKit.framework in Frameworks */ = {{isa = PBXBuildFile; fileRef = {FW_REF} /* ARKit.framework */; }};
"""

pbx_file_ref = f"""
\t\t{M_REF} /* UnityARKit.m */ = {{isa = PBXFileReference; lastKnownFileType = sourcecode.c.objc; name = UnityARKit.m; path = Libraries/com.unity.xr.arkit/Runtime/iOS/UnityARKit.m; sourceTree = SOURCE_ROOT; }};
\t\t{LIB_REF} /* libUnityARKit.a */ = {{isa = PBXFileReference; lastKnownFileType = archive.ar; name = libUnityARKit.a; path = Libraries/com.unity.xr.arkit/Runtime/iOS/Xcode2600/libUnityARKit.a; sourceTree = SOURCE_ROOT; }};
\t\t{FW_REF} /* ARKit.framework */ = {{isa = PBXFileReference; lastKnownFileType = wrapper.framework; name = ARKit.framework; path = System/Library/Frameworks/ARKit.framework; sourceTree = SDKROOT; }};
"""

pbx_groups = f"""
\t\t{PKG_GROUP} /* com.unity.xr.arkit */ = {{
\t\t\tisa = PBXGroup;
\t\t\tchildren = (
\t\t\t\t{RUNTIME_GROUP} /* Runtime */,
\t\t\t);
\t\t\tpath = com.unity.xr.arkit;
\t\t\tsourceTree = "<group>";
\t\t}};
\t\t{RUNTIME_GROUP} /* Runtime */ = {{
\t\t\tisa = PBXGroup;
\t\t\tchildren = (
\t\t\t\t{IOS_GROUP} /* iOS */,
\t\t\t);
\t\t\tpath = Runtime;
\t\t\tsourceTree = "<group>";
\t\t}};
\t\t{IOS_GROUP} /* iOS */ = {{
\t\t\tisa = PBXGroup;
\t\t\tchildren = (
\t\t\t\t{M_REF} /* UnityARKit.m */,
\t\t\t\t{XCODE_GROUP} /* Xcode2600 */,
\t\t\t);
\t\t\tpath = iOS;
\t\t\tsourceTree = "<group>";
\t\t}};
\t\t{XCODE_GROUP} /* Xcode2600 */ = {{
\t\t\tisa = PBXGroup;
\t\t\tchildren = (
\t\t\t\t{LIB_REF} /* libUnityARKit.a */,
\t\t\t);
\t\t\tpath = Xcode2600;
\t\t\tsourceTree = "<group>";
\t\t}};
"""

if "/* Begin PBXBuildFile section */" not in text:
    raise SystemExit("ERROR: Unexpected project.pbxproj layout (PBXBuildFile).")

text = text.replace(
    "/* Begin PBXBuildFile section */",
    "/* Begin PBXBuildFile section */" + pbx_build_file,
    1,
)
text = text.replace(
    "/* Begin PBXFileReference section */",
    "/* Begin PBXFileReference section */" + pbx_file_ref,
    1,
)
text = text.replace(
    "/* End PBXGroup section */",
    pbx_groups + "/* End PBXGroup section */",
    1,
)

libraries_children = f"\t\t\t\t{PKG_GROUP} /* com.unity.xr.arkit */,\n"
if libraries_children.strip() not in text:
    text = text.replace(
        f"\t\t\tchildren = (\n\t\t\t\t763CBA97B2F2089CFD3288C0 /* AR-DermX */,\n",
        f"\t\t\tchildren = (\n\t\t\t\t763CBA97B2F2089CFD3288C0 /* AR-DermX */,\n\t\t\t\t{PKG_GROUP} /* com.unity.xr.arkit */,\n",
        1,
    )

frameworks_children = f"\t\t\t\t{FW_REF} /* ARKit.framework */,\n"
if f"{FW_REF} /* ARKit.framework */" not in text:
    text = text.replace(
        f"\t\t\tchildren = (\n\t\t\t\t1D30AB110D05D00D00671497 /* Foundation.framework */,\n",
        f"\t\t\tchildren = (\n\t\t\t\t{FW_REF} /* ARKit.framework */,\n\t\t\t\t1D30AB110D05D00D00671497 /* Foundation.framework */,\n",
        1,
    )

sources_entry = f"\t\t\t\t{M_BUILD} /* UnityARKit.m in Sources */,\n"
sources_marker = f"\t\t{sources_phase} = {{\n\t\t\tisa = PBXSourcesBuildPhase;\n\t\t\tbuildActionMask = 2147483647;\n\t\t\tfiles = (\n"
if sources_entry.strip() not in text:
    text = text.replace(
        sources_marker,
        sources_marker + sources_entry,
        1,
    )

frameworks_entry_lib = f"\t\t\t\t{LIB_BUILD} /* libUnityARKit.a in Frameworks */,\n"
frameworks_entry_fw = f"\t\t\t\t{FW_BUILD} /* ARKit.framework in Frameworks */,\n"
frameworks_marker = f"\t\t{frameworks_phase} = {{\n\t\t\tisa = PBXFrameworksBuildPhase;\n\t\t\tbuildActionMask = 2147483647;\n\t\t\tfiles = (\n"
if frameworks_entry_lib.strip() not in text:
    text = text.replace(
        frameworks_marker,
        frameworks_marker
        + frameworks_entry_lib
        + frameworks_entry_fw,
        1,
    )

needle = '\t\t\t\tLIBRARY_SEARCH_PATHS = (\n\t\t\t\t\t"$(inherited)",\n\t\t\t\t\t"$(PROJECT_DIR)/Libraries",\n'
replacement = needle + lib_search_entry
if lib_search_entry.strip() not in text:
    text = text.replace(needle, replacement)

path.write_text(text)
print(f"OK: Unity ARKit native plugin linked (UnityARKit.m + libUnityARKit.a + ARKit.framework).")
PY
