"""HTTP contract tests for privacy-sensitive admin responses."""

from __future__ import annotations

import unittest

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.v1 import admin
from app.api.v1.auth import require_sysadmin
from app.db.models import User
from app.db.session import get_db
from tests.contract_test_support import ContractTestDatabase


class AdminContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.database = ContractTestDatabase()
        app = FastAPI()
        app.include_router(admin.router, prefix="/api/v1")
        app.dependency_overrides[get_db] = self.database.dependency
        app.dependency_overrides[require_sysadmin] = lambda: User(
            id="sysadmin",
            email="sysadmin@example.com",
            hashed_password="unused-test-hash",
            is_sysadmin=True,
        )
        self.client = TestClient(app)

    def tearDown(self) -> None:
        self.client.close()
        self.database.close()

    def test_user_directory_never_serializes_password_hashes(self) -> None:
        password_hash = "$2b$12$private-bcrypt-hash"
        with self.database.session_factory() as session:
            session.add(
                User(
                    id="reviewed-user",
                    email="reviewed@example.com",
                    hashed_password=password_hash,
                    is_sysadmin=False,
                )
            )
            session.commit()

        response = self.client.get("/api/v1/admin/users")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)
        user = response.json()[0]
        self.assertEqual(user["username"], "reviewed-user")
        self.assertNotIn("encrypted_password", user)
        self.assertNotIn("hashed_password", user)
        self.assertNotIn(password_hash, response.text)


if __name__ == "__main__":
    unittest.main()
