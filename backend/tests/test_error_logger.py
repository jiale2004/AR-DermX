"""Regression tests for secret-safe API error logs."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from app.core.error_logger import DailyErrorLogger, REDACTED_LOG_VALUE


class DailyErrorLoggerTests(unittest.TestCase):
    def test_structured_validation_input_and_secrets_are_redacted(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            logs_directory = Path(temporary_directory)
            logger = DailyErrorLogger(logs_directory)
            logger.log_json_full_error(
                "RequestValidationError",
                {
                    "method": "POST",
                    "path": "/api/v1/auth/reset-password",
                    "errors": [
                        {
                            "loc": ["body", "new_password"],
                            "msg": "String should have at least 8 characters",
                            "input": "plain-validation-password",
                        }
                    ],
                    "authorization": "Bearer structured-jwt-value",
                    "reset_token": "structured-reset-token",
                    "safe_request_id": "request-123",
                },
            )

            contents = self._combined_log_contents(logs_directory)

        self.assertNotIn("plain-validation-password", contents)
        self.assertNotIn("structured-jwt-value", contents)
        self.assertNotIn("structured-reset-token", contents)
        self.assertIn(REDACTED_LOG_VALUE, contents)
        self.assertIn("request-123", contents)
        self.assertIn("String should have at least 8 characters", contents)

    def test_unstructured_exception_secrets_are_redacted(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            logs_directory = Path(temporary_directory)
            logger = DailyErrorLogger(logs_directory)
            logger.log_exception(
                "Unhandled authentication failure",
                RuntimeError(
                    "Authorization: Bearer raw.jwt.value "
                    "password='plain-password' token=plain-reset-token"
                ),
            )

            contents = self._combined_log_contents(logs_directory)

        self.assertNotIn("raw.jwt.value", contents)
        self.assertNotIn("plain-password", contents)
        self.assertNotIn("plain-reset-token", contents)
        self.assertGreaterEqual(contents.count(REDACTED_LOG_VALUE), 3)

    @staticmethod
    def _combined_log_contents(logs_directory: Path) -> str:
        return "\n".join(
            path.read_text(encoding="utf-8")
            for path in sorted(logs_directory.glob("*.txt"))
        )


if __name__ == "__main__":
    unittest.main()
