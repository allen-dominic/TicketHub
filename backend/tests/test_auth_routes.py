import unittest
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient
from sqlalchemy.dialects.postgresql import dialect

from backend.main import app
from backend.routes.auth import _ensure_profile


class AuthRouteTests(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app)

    def test_signup_creates_profile_for_supabase_user(self) -> None:
        user = {"id": "9d1c7d4a-992f-4f3a-a67e-35a5ae087b42"}
        with (
            patch(
                "backend.routes.auth._supabase_auth_request",
                new_callable=AsyncMock,
                return_value=user,
            ) as auth_request,
            patch("backend.routes.auth._ensure_profile") as ensure_profile,
        ):
            response = self.client.post(
                "/auth/signup",
                json={
                    "name": "Ada Lovelace",
                    "email": "ada@example.com",
                    "password": "correct-horse",
                },
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["user"]["id"], user["id"])
        auth_request.assert_awaited_once_with(
            "signup",
            {
                "email": "ada@example.com",
                "password": "correct-horse",
                "data": {"full_name": "Ada Lovelace"},
            },
        )
        ensure_profile.assert_called_once_with(user, "Ada Lovelace")

    def test_login_uses_supabase_password_grant(self) -> None:
        auth_result = {
            "access_token": "access",
            "refresh_token": "refresh",
            "user": {"id": "9d1c7d4a-992f-4f3a-a67e-35a5ae087b42"},
        }
        with patch(
            "backend.routes.auth._supabase_auth_request",
            new_callable=AsyncMock,
            return_value=auth_result,
        ) as auth_request:
            response = self.client.post(
                "/auth/login",
                json={"email": "ada@example.com", "password": "correct-horse"},
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), auth_result)
        auth_request.assert_awaited_once_with(
            "token?grant_type=password",
            {"email": "ada@example.com", "password": "correct-horse"},
        )

    def test_signup_rejects_blank_name(self) -> None:
        response = self.client.post(
            "/auth/signup",
            json={"name": "  ", "email": "ada@example.com", "password": "password"},
        )

        self.assertEqual(response.status_code, 422)

    def test_profile_insert_upserts_by_auth_user_id(self) -> None:
        user = {"id": "9d1c7d4a-992f-4f3a-a67e-35a5ae087b42"}
        with patch("backend.routes.auth.SessionLocal") as session_factory:
            session = session_factory.return_value.__enter__.return_value

            _ensure_profile(user, "Ada Lovelace")

        statement = session.execute.call_args.args[0]
        compiled = statement.compile(dialect=dialect())
        self.assertIn("ON CONFLICT (id) DO UPDATE SET full_name", str(compiled))
        self.assertEqual(
            compiled.params["full_name"],
            "Ada Lovelace",
        )
        session.commit.assert_called_once()


if __name__ == "__main__":
    unittest.main()
