from __future__ import annotations

import os
import unittest
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.auth import (
    OPERATOR_COOKIE_NAME,
    OperatorConfig,
    OperatorConfigurationError,
    OperatorSessionMiddleware,
    load_operator_config,
)
from app.routes.auth import router

VALID_ENVIRONMENT = {
    "OPERATOR_PASSWORD": "operator-password",
    "OPERATOR_SESSION_SECRET": "0123456789abcdef0123456789abcdef",
    "OPERATOR_SESSION_SECURE_COOKIE": "false",
}


class OperatorConfigTests(unittest.TestCase):
    def test_valid_operator_config_is_loaded(self) -> None:
        with patch.dict(os.environ, VALID_ENVIRONMENT, clear=True):
            config = load_operator_config()

        self.assertEqual(config.password, "operator-password")
        self.assertEqual(
            config.session_secret,
            "0123456789abcdef0123456789abcdef",
        )
        self.assertFalse(config.secure_cookie)

    def test_missing_password_fails_closed(self) -> None:
        environment = {**VALID_ENVIRONMENT, "OPERATOR_PASSWORD": ""}
        with (
            patch.dict(os.environ, environment, clear=True),
            self.assertRaisesRegex(
                OperatorConfigurationError,
                "OPERATOR_PASSWORD",
            ),
        ):
            load_operator_config()

    def test_short_session_secret_fails_closed(self) -> None:
        environment = {**VALID_ENVIRONMENT, "OPERATOR_SESSION_SECRET": "short"}
        with (
            patch.dict(os.environ, environment, clear=True),
            self.assertRaisesRegex(
                OperatorConfigurationError,
                "OPERATOR_SESSION_SECRET",
            ),
        ):
            load_operator_config()

    def test_invalid_secure_cookie_setting_fails_closed(self) -> None:
        environment = {
            **VALID_ENVIRONMENT,
            "OPERATOR_SESSION_SECURE_COOKIE": "sometimes",
        }
        with (
            patch.dict(os.environ, environment, clear=True),
            self.assertRaisesRegex(
                OperatorConfigurationError,
                "OPERATOR_SESSION_SECURE_COOKIE",
            ),
        ):
            load_operator_config()


class OperatorSessionRouteTests(unittest.TestCase):
    def setUp(self) -> None:
        app = FastAPI()
        app.state.operator_config = OperatorConfig(
            password="operator-password",
            session_secret="0123456789abcdef0123456789abcdef",
            secure_cookie=False,
        )
        app.add_middleware(OperatorSessionMiddleware)
        app.include_router(router, prefix="/api")
        self.client = TestClient(app)

    def test_session_starts_public(self) -> None:
        response = self.client.get("/api/auth/session")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"role": "PUBLIC"})

    def test_wrong_password_does_not_create_session(self) -> None:
        response = self.client.post(
            "/api/auth/login",
            json={"password": "wrong-password"},
        )

        self.assertEqual(response.status_code, 401)
        self.assertNotIn(OPERATOR_COOKIE_NAME, self.client.cookies)
        self.assertEqual(
            self.client.get("/api/auth/session").json(),
            {"role": "PUBLIC"},
        )

    def test_login_reports_unavailable_security_configuration(self) -> None:
        self.client.app.state.operator_config = None

        response = self.client.post(
            "/api/auth/login",
            json={"password": "operator-password"},
        )

        self.assertEqual(response.status_code, 503)
        self.assertEqual(
            response.json(),
            {"detail": "Operator authentication is unavailable"},
        )

    def test_login_sets_signed_http_only_operator_session(self) -> None:
        response = self.client.post(
            "/api/auth/login",
            json={"password": "operator-password"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"role": "OPERATOR"})
        self.assertIn(OPERATOR_COOKIE_NAME, self.client.cookies)
        self.assertIn("HttpOnly", response.headers["set-cookie"])
        self.assertIn("SameSite=lax", response.headers["set-cookie"])
        self.assertNotIn("secure", response.headers["set-cookie"].lower())
        self.assertEqual(
            self.client.get("/api/auth/session").json(),
            {"role": "OPERATOR"},
        )

    def test_tampered_cookie_remains_public(self) -> None:
        self.client.cookies.set(OPERATOR_COOKIE_NAME, "not-a-valid-session")

        response = self.client.get("/api/auth/session")

        self.assertEqual(response.json(), {"role": "PUBLIC"})

    def test_secure_cookie_setting_adds_secure_attribute(self) -> None:
        self.client.app.state.operator_config = OperatorConfig(
            password="operator-password",
            session_secret="0123456789abcdef0123456789abcdef",
            secure_cookie=True,
        )

        response = self.client.post(
            "/api/auth/login",
            json={"password": "operator-password"},
        )

        self.assertIn("Secure", response.headers["set-cookie"])

    def test_logout_requires_and_clears_operator_session(self) -> None:
        unauthenticated = self.client.post("/api/auth/logout")
        self.assertEqual(unauthenticated.status_code, 401)

        self.client.post(
            "/api/auth/login",
            json={"password": "operator-password"},
        )
        response = self.client.post("/api/auth/logout")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"role": "PUBLIC"})
        self.assertNotIn(OPERATOR_COOKIE_NAME, self.client.cookies)
        self.assertEqual(
            self.client.get("/api/auth/session").json(),
            {"role": "PUBLIC"},
        )
