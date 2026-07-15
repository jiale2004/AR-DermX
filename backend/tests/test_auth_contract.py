"""HTTP contract tests for registration, login, and bearer authentication."""

from __future__ import annotations

import unittest

from fastapi.testclient import TestClient

from tests.contract_test_support import ContractTestDatabase, create_auth_test_app


class AuthenticationContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.database = ContractTestDatabase()
        self.client = TestClient(create_auth_test_app(self.database))

    def tearDown(self) -> None:
        self.client.close()
        self.database.close()

    def register(self, **overrides: str):
        payload = {
            "username": "Test_User",
            "email": "Person@Example.com",
            "password": "secure-pass-123",
        }
        payload.update(overrides)
        return self.client.post("/api/v1/auth/register", json=payload)

    def test_register_normalizes_identity_and_returns_bearer_contract(self) -> None:
        response = self.register()

        self.assertEqual(response.status_code, 201)
        body = response.json()
        self.assertEqual(body["token_type"], "bearer")
        self.assertEqual(body["user_id"], "test_user")
        self.assertFalse(body["is_sysadmin"])
        self.assertTrue(body["access_token"])

        me = self.client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {body['access_token']}"},
        )
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.json()["email"], "person@example.com")

    def test_duplicate_email_and_username_return_conflict(self) -> None:
        self.assertEqual(self.register().status_code, 201)

        duplicate_email = self.register(username="another-user")
        duplicate_username = self.register(email="another@example.com")

        self.assertEqual(duplicate_email.status_code, 409)
        self.assertIn("email", duplicate_email.json()["detail"])
        self.assertEqual(duplicate_username.status_code, 409)
        self.assertIn("username", duplicate_username.json()["detail"])

    def test_login_accepts_email_and_rejects_bad_password(self) -> None:
        self.assertEqual(self.register().status_code, 201)

        valid = self.client.post(
            "/api/v1/auth/login",
            json={"email": "person@example.com", "password": "secure-pass-123"},
        )
        invalid = self.client.post(
            "/api/v1/auth/login",
            json={"email": "person@example.com", "password": "wrong-password"},
        )

        self.assertEqual(valid.status_code, 200)
        self.assertEqual(valid.json()["user_id"], "test_user")
        self.assertEqual(invalid.status_code, 401)
        self.assertEqual(invalid.json()["detail"], "Invalid user ID or password")

    def test_login_requires_exactly_one_identifier(self) -> None:
        neither = self.client.post(
            "/api/v1/auth/login",
            json={"password": "secure-pass-123"},
        )
        both = self.client.post(
            "/api/v1/auth/login",
            json={
                "email": "person@example.com",
                "user_id": "test_user",
                "password": "secure-pass-123",
            },
        )

        self.assertEqual(neither.status_code, 422)
        self.assertEqual(both.status_code, 422)

    def test_me_requires_a_valid_bearer_token(self) -> None:
        missing = self.client.get("/api/v1/auth/me")
        invalid = self.client.get(
            "/api/v1/auth/me",
            headers={"Authorization": "Bearer invalid.jwt.value"},
        )

        self.assertEqual(missing.status_code, 401)
        self.assertEqual(invalid.status_code, 401)
        self.assertEqual(missing.json()["detail"], "Not authenticated")


if __name__ == "__main__":
    unittest.main()
