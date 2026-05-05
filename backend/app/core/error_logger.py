"""Daily error logging utility for API runtime exceptions."""

from __future__ import annotations

import json
import traceback
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path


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
        self._append_line(paths.message_log, message)

    def log_full_error(self, title: str, details: str) -> None:
        paths = self._daily_paths()
        timestamp = self._timestamp()
        payload = (
            f"[{timestamp}] {title}\n"
            f"{details.rstrip()}\n"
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
        formatted_payload = json.dumps(payload, ensure_ascii=True, indent=2)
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
