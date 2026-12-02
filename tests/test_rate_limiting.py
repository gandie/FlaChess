from __future__ import annotations

import os
import unittest
from pathlib import Path
from unittest.mock import patch

import yaml
from fastapi import FastAPI
from fastapi.testclient import TestClient
from starlette.types import ASGIApp, Receive, Scope, Send

from app.rate_limiting import (
    PlayerCreationRateLimit,
    PlayerCreationRateLimitMiddleware,
    RateLimitConfigurationError,
    load_player_creation_rate_limit,
)


class OperatorStateMiddleware:
    def __init__(self, app: ASGIApp, authenticated: bool) -> None:
        self.app = app
        self.authenticated = authenticated

    async def __call__(
        self,
        scope: Scope,
        receive: Receive,
        send: Send,
    ) -> None:
        scope.setdefault("state", {})["operator_authenticated"] = self.authenticated
        await self.app(scope, receive, send)


def build_app(*, operator_authenticated: bool = False) -> FastAPI:
    app = FastAPI()
    app.state.player_creation_rate_limit = PlayerCreationRateLimit(2, 60)

    @app.post("/api/players")
    async def create_player() -> dict[str, bool]:
        return {"created": True}

    @app.get("/api/players")
    async def list_players() -> dict[str, bool]:
        return {"listed": True}

    app.add_middleware(PlayerCreationRateLimitMiddleware)
    app.add_middleware(
        OperatorStateMiddleware,
        authenticated=operator_authenticated,
    )
    return app


class RateLimitConfigurationTests(unittest.TestCase):
    def test_defaults_to_five_requests_per_minute(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            config = load_player_creation_rate_limit()

        self.assertEqual(config, PlayerCreationRateLimit(5, 60))

    def test_loads_custom_limit_and_window(self) -> None:
        environment = {
            "PLAYER_CREATION_RATE_LIMIT": "9",
            "PLAYER_CREATION_RATE_WINDOW_SECONDS": "120",
        }
        with patch.dict(os.environ, environment, clear=True):
            config = load_player_creation_rate_limit()

        self.assertEqual(config, PlayerCreationRateLimit(9, 120))

    def test_invalid_values_fail_closed(self) -> None:
        for name, value in (
            ("PLAYER_CREATION_RATE_LIMIT", "five"),
            ("PLAYER_CREATION_RATE_LIMIT", "0"),
            ("PLAYER_CREATION_RATE_WINDOW_SECONDS", "-1"),
        ):
            with (
                self.subTest(name=name, value=value),
                patch.dict(os.environ, {name: value}, clear=True),
                self.assertRaisesRegex(RateLimitConfigurationError, name),
            ):
                load_player_creation_rate_limit()

    def test_deployment_examples_wire_rate_limit_settings(self) -> None:
        repository = Path(__file__).resolve().parents[1]
        env_text = (repository / ".env.example").read_text(encoding="utf-8")
        compose = yaml.safe_load(
            (repository / "docker-compose.yml").read_text(encoding="utf-8")
        )
        environment = compose["services"]["app"]["environment"]

        for setting, default in (
            ("PLAYER_CREATION_RATE_LIMIT", 5),
            ("PLAYER_CREATION_RATE_WINDOW_SECONDS", 60),
        ):
            self.assertIn(f"{setting}={default}", env_text)
            self.assertIn(setting, environment)
        self.assertEqual(environment["FORWARDED_ALLOW_IPS"], "*")


class PlayerCreationRateLimitMiddlewareTests(unittest.TestCase):
    def setUp(self) -> None:
        self.app = build_app()
        self.client = TestClient(self.app, client=("198.51.100.8", 50000))

    def test_player_creation_is_blocked_after_limit_with_retry_header(self) -> None:
        with patch("app.rate_limiting.monotonic", return_value=100):
            self.assertEqual(self.client.post("/api/players").status_code, 200)
            self.assertEqual(self.client.post("/api/players").status_code, 200)
            blocked = self.client.post("/api/players")

        self.assertEqual(blocked.status_code, 429)
        self.assertEqual(
            blocked.json(),
            {"detail": "Your KungFu is weak."},
        )
        self.assertEqual(blocked.headers["retry-after"], "60")

    def test_window_expiry_allows_another_player_creation(self) -> None:
        with patch("app.rate_limiting.monotonic") as monotonic:
            monotonic.side_effect = [100, 100, 159, 160]
            self.client.post("/api/players")
            self.client.post("/api/players")
            still_blocked = self.client.post("/api/players")
            allowed = self.client.post("/api/players")

        self.assertEqual(still_blocked.status_code, 429)
        self.assertEqual(still_blocked.headers["retry-after"], "1")
        self.assertEqual(allowed.status_code, 200)

    def test_limits_are_isolated_by_client_address(self) -> None:
        other_client = TestClient(self.app, client=("203.0.113.9", 50000))
        with patch("app.rate_limiting.monotonic", return_value=100):
            self.client.post("/api/players")
            self.client.post("/api/players")
            blocked = self.client.post("/api/players")
            allowed = other_client.post("/api/players")

        self.assertEqual(blocked.status_code, 429)
        self.assertEqual(allowed.status_code, 200)

    def test_other_requests_are_not_limited(self) -> None:
        for _ in range(3):
            response = self.client.get("/api/players")
            self.assertEqual(response.status_code, 200)

    def test_authenticated_operator_is_not_rate_limited(self) -> None:
        client = TestClient(
            build_app(operator_authenticated=True),
            client=("198.51.100.8", 50000),
        )
        with patch("app.rate_limiting.monotonic", return_value=100):
            for _ in range(3):
                self.assertEqual(client.post("/api/players").status_code, 200)
