"""Daily error logging utility for API runtime exceptions."""

from __future__ import annotations

import json
import re
import traceback
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Any


REDACTED_LOG_VALUE = "[REDACTED]"

_BEARER_TOKEN_PATTERN = re.compile(
    r"(?i)(\bBearer\s+)[A-Za-z0-9._~+/=-]+"
)
_QUOTED_SECRET_PATTERN = re.compile(
    r"(?ix)"
    r"(?P<prefix>[\"']?"
    r"(?:password|new_password|current_password|reset_token|access_token|"
    r"refresh_token|authorization|api[_-]?key|client_secret|secret)"
    r"[\"']?\s*[:=]\s*[\"'])"
    r"(?P<value>.*?)(?P<suffix>[\"'])"
)
_UNQUOTED_SECRET_PATTERN = re.compile(
    r"(?ix)"
    r"(?P<prefix>\b"
    r"(?:password|new_password|current_password|reset_token|access_token|"
    r"refresh_token|authorization|api[_-]?key|client_secret|secret|token)"
    r"\b\s*[=:]\s*)"
    r"(?P<value>[^&\s,;]+)"
)


def _is_sensitive_key(key: object) -> bool:
    normalized = str(key).strip().lower().replace("-", "_")
    return (
        normalized == "input"
        or "password" in normalized
        or normalized in {
            "authorization",
            "cookie",
            "set_cookie",
            "api_key",
            "apikey",
            "client_secret",
            "secret",
            "token",
        }
        or normalized.endswith("_token")
        or normalized.endswith("_token_hash")
        or normalized.endswith("_secret")
    )


def redact_log_text(value: str) -> str:
    """Remove common secret representations from unstructured log text."""

    redacted = _BEARER_TOKEN_PATTERN.sub(
        rf"\1{REDACTED_LOG_VALUE}",
        value,
    )
    redacted = _QUOTED_SECRET_PATTERN.sub(
        rf"\g<prefix>{REDACTED_LOG_VALUE}\g<suffix>",
        redacted,
    )
    return _UNQUOTED_SECRET_PATTERN.sub(
        rf"\g<prefix>{REDACTED_LOG_VALUE}",
        redacted,
    )


def redact_log_data(value: Any) -> Any:
    """Recursively sanitize structured payloads before they reach disk logs."""

    if isinstance(value, Mapping):
        return {
            str(key): (
                REDACTED_LOG_VALUE
                if _is_sensitive_key(key)
                else redact_log_data(item)
            )
            for key, item in value.items()
        }
    if isinstance(value, (list, tuple, set)):
        return [redact_log_data(item) for item in value]
    if isinstance(value, str):
        return redact_log_text(value)
    if value is None or isinstance(value, (bool, int, float)):
        return value
    return redact_log_text(str(value))


@dataclass(frozen=True)
class DailyErrorLogPaths:
    full_log: Path
    message_log: Path


class DailyErrorLogger:
    """Writes daily error logs into separate full-detail and message-only files."""

    def __init__(self, logs_directory: Path) -> None:
        self._logs_directory = logs_directory
        self._logs_directory.mkdir(parents=True, exist_ok=True)
        self._ensure_daily_files_exist()

    def log_message(self, message: str) -> None:
        paths = self._daily_paths()
        self._append_line(paths.message_log, redact_log_text(message))

    def log_full_error(self, title: str, details: str) -> None:
        paths = self._daily_paths()
        timestamp = self._timestamp()
        safe_title = redact_log_text(title)
        safe_details = redact_log_text(details)
        payload = (
            f"[{timestamp}] {safe_title}\n"
            f"{safe_details.rstrip()}\n"
            f"{'-' * 80}\n"
        )
        with paths.full_log.open("a", encoding="utf-8") as file_handle:
            file_handle.write(payload)

    def log_exception(self, title: str, exc: Exception) -> None:
        traceback_details = "".join(
            traceback.format_exception(type(exc), exc, exc.__traceback__)
        )
        self.log_full_error(title=title, details=traceback_details)
        self.log_message(f"{title}: {exc}")

    def log_json_full_error(self, title: str, payload: dict) -> None:
        formatted_payload = json.dumps(
            redact_log_data(payload),
            ensure_ascii=True,
            indent=2,
        )
        self.log_full_error(title=title, details=formatted_payload)
        self.log_message(title)

    def _ensure_daily_files_exist(self) -> None:
        paths = self._daily_paths()
        paths.full_log.touch(exist_ok=True)
        paths.message_log.touch(exist_ok=True)

    def _daily_paths(self) -> DailyErrorLogPaths:
        today = date.today().isoformat()
        return DailyErrorLogPaths(
            full_log=self._logs_directory / f"{today}-full-error-log.txt",
            message_log=self._logs_directory / f"{today}-error-message-log.txt",
        )

    @staticmethod
    def _timestamp() -> str:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    @staticmethod
    def _append_line(path: Path, line: str) -> None:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with path.open("a", encoding="utf-8") as file_handle:
            file_handle.write(f"[{timestamp}] {line}\n")
