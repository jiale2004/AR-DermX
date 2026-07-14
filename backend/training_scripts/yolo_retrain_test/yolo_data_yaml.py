"""Normalize Ultralytics data.yaml paths for training on any machine/CWD."""

from __future__ import annotations

import re
from pathlib import Path


def normalize_data_yaml(data_yaml_path: Path) -> Path:
    """
    Set ``path:`` to the absolute dataset root (parent of data.yaml).

    Ultralytics resolves relative ``path: .`` against the process working directory,
    not the yaml file location. Pinning the dataset root avoids Mac/HPC/CWD mismatches.
    """
    resolved_yaml = data_yaml_path.resolve()
    if not resolved_yaml.is_file():
        raise FileNotFoundError(f"data.yaml not found: {resolved_yaml}")

    dataset_root = resolved_yaml.parent
    text = resolved_yaml.read_text(encoding="utf-8")
    updated, count = re.subn(
        r"^path:\s*.*$",
        f"path: {dataset_root}",
        text,
        count=1,
        flags=re.MULTILINE,
    )
    if count == 0:
        raise ValueError(f"No path: entry found in {resolved_yaml}")

    resolved_yaml.write_text(updated, encoding="utf-8")
    return resolved_yaml
