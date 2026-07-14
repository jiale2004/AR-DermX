"""Ensure backend root is on ``sys.path`` and is the process working directory."""

from __future__ import annotations

import os
import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]


def ensure_backend_runtime() -> Path:
    """Make ``app`` importable and resolve relative paths (models/, .env) from backend/."""
    root = str(BACKEND_ROOT)
    if root not in sys.path:
        sys.path.insert(0, root)
    if Path.cwd().resolve() != BACKEND_ROOT.resolve():
        os.chdir(BACKEND_ROOT)
    return BACKEND_ROOT
