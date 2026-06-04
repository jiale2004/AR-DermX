#!/usr/bin/env python3
"""Commit without git add/read-tree — builds trees via hash-object + mktree."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

CHANGED_PATHS = [
    "frontend-web/DESIGN.md",
    "frontend-web/README.md",
    "frontend-web/src/design/FluidBackgroundRenderer.js",
    "frontend-web/src/components/FluidBackground.jsx",
    "frontend-web/src/components/FilmGrainOverlay.jsx",
    "frontend-web/src/components/MarketingShell.jsx",
    "frontend-web/src/index.css",
    "frontend-web/src/pages/HomePage.jsx",
    "frontend-web/src/pages/UserLogin.jsx",
    "frontend-web/src/pages/RegisterPage.jsx",
    "frontend-web/src/pages/ForgotPasswordPage.jsx",
    "frontend-web/src/pages/ResetPasswordPage.jsx",
    "mobile-ios/NativeApp/DESIGN.md",
    "mobile-ios/NativeApp/ARDermX/Design/FluidBackground.metal",
    "mobile-ios/NativeApp/ARDermX/Design/FluidBackgroundView.swift",
    "mobile-ios/NativeApp/ARDermX/Design/FluidFieldModel.swift",
    "mobile-ios/NativeApp/ARDermX/Design/FilmGrainTexture.swift",
    "mobile-ios/NativeApp/ARDermX/Design/FilmGrainOverlay.swift",
    "mobile-ios/NativeApp/ARDermX/Design/LiquidGlass.swift",
    "mobile-ios/NativeApp/ARDermX/Design/MarketingBackground.swift",
    "mobile-ios/NativeApp/ARDermX/Features/Auth/LoginView.swift",
    "mobile-ios/NativeApp/ARDermX/Features/Auth/RegisterView.swift",
    "mobile-ios/NativeApp/ARDermX/Features/Auth/ForgotPasswordView.swift",
    "mobile-ios/NativeApp/ARDermX/Features/Splash/SplashView.swift",
    "mobile-ios/NativeApp/ARDermX/Resources/BrandColors.swift",
    "mobile-ios/NativeApp/ARDermX.xcodeproj/project.pbxproj",
]

COMMIT_MSG = """Add fluid WebGL/Metal marketing backdrop with film grain on web and iOS.

Replace warm CSS gradients on marketing and auth shells with dual-tone
(#012696 / #A4E2C6) vortex FBM fields and 8% overlay grain for a
consistent deep-sea chromatic look across platforms.
"""


def git(*args: str, input_text: str | None = None) -> str:
    result = subprocess.run(
        ["git", "-C", str(REPO), *args],
        input=input_text,
        text=True,
        capture_output=True,
        check=True,
    )
    return result.stdout.strip()


def hash_worktree(path: str) -> str:
    full = REPO / path
    if not full.is_file():
        raise FileNotFoundError(path)
    return git("hash-object", "-w", "--", str(full))


def parse_ls_tree(output: str) -> list[tuple[str, str, str, str]]:
    entries: list[tuple[str, str, str, str]] = []
    for line in output.splitlines():
        if not line.strip():
            continue
        meta, name = line.split("\t", 1)
        mode, obj_type, obj_hash = meta.split()
        entries.append((mode, obj_type, obj_hash, name))
    return entries


def mktree(entries: list[tuple[str, str, str, str]]) -> str:
    lines = [f"{mode} {obj_type} {obj_hash}\t{name}" for mode, obj_type, obj_hash, name in entries]
    lines.sort(key=lambda row: row.split("\t", 1)[1])
    payload = "\n".join(lines) + "\n"
    return git("mktree", input_text=payload)


def inject_blob(tree_hash: str, parts: list[str], blob_hash: str) -> str:
    entries = parse_ls_tree(git("ls-tree", tree_hash))
    if len(parts) == 1:
        name = parts[0]
        new_entries: list[tuple[str, str, str, str]] = []
        replaced = False
        for mode, obj_type, obj_hash, entry_name in entries:
            if entry_name == name:
                new_entries.append(("100644", "blob", blob_hash, name))
                replaced = True
            else:
                new_entries.append((mode, obj_type, obj_hash, entry_name))
        if not replaced:
            new_entries.append(("100644", "blob", blob_hash, name))
        return mktree(new_entries)

    directory = parts[0]
    child_entries = parse_ls_tree(git("ls-tree", tree_hash))
    new_child_entries: list[tuple[str, str, str, str]] = []
    updated = False
    for mode, obj_type, obj_hash, entry_name in child_entries:
        if entry_name == directory and obj_type == "tree":
            new_subtree = inject_blob(obj_hash, parts[1:], blob_hash)
            new_child_entries.append((mode, obj_type, new_subtree, entry_name))
            updated = True
        else:
            new_child_entries.append((mode, obj_type, obj_hash, entry_name))
    if not updated:
        empty_tree = git("mktree", input_text="")
        new_subtree = inject_blob(empty_tree, parts[1:], blob_hash)
        new_child_entries.append(("040000", "tree", new_subtree, directory))
    return mktree(new_child_entries)


def main() -> int:
    print("Hashing changed files...")
    blob_by_path: dict[str, str] = {}
    for path in CHANGED_PATHS:
        blob_by_path[path] = hash_worktree(path)
        print(f"  {path}")

    root_tree = git("rev-parse", "HEAD^{tree}")
    for path in sorted(blob_by_path, key=lambda p: p.count("/")):
        root_tree = inject_blob(root_tree, path.split("/"), blob_by_path[path])

    parent = git("rev-parse", "HEAD")
    commit_hash = git(
        "commit-tree",
        root_tree,
        "-p",
        parent,
        input_text=COMMIT_MSG,
    )
    git("update-ref", "refs/heads/main", commit_hash)
    print(f"Committed {commit_hash}")
    print(git("log", "-1", "--oneline"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
