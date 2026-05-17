"""Timezone helpers for naive MySQL ``DATETIME`` columns.

Application code writes timestamps as UTC wall clock. Older columns created via
raw ``ALTER TABLE ... DATETIME`` are read back without ``tzinfo``; callers must
treat those instants as UTC before JSON serialization so clients parse them
correctly.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional


class StoredUtcNormalizer:
    """Attach or normalize timezone information for timestamps from MySQL DATETIME."""

    @staticmethod
    def ensure_optional_utc(value: Optional[datetime]) -> Optional[datetime]:
        if value is None:
            return None
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)
