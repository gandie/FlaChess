from __future__ import annotations

import unittest
from pathlib import Path

import yaml


class CaddyDeploymentTests(unittest.TestCase):
    def setUp(self) -> None:
        self.repo_root = Path(__file__).resolve().parents[1]
        self.compose = yaml.safe_load(
            (self.repo_root / "docker-compose.yml").read_text(encoding="utf-8")
        )
        self.production_compose = yaml.safe_load(
            (self.repo_root / "docker-compose.prod.yml").read_text(encoding="utf-8")
        )

    def test_restart_policy_is_scoped_to_production_compose(self) -> None:
        long_running_services = {"app", "caddy", "postgres"}

        for service_name in long_running_services:
            self.assertNotIn("restart", self.compose["services"][service_name])
            self.assertEqual(
                self.production_compose["services"][service_name]["restart"],
                "unless-stopped",
            )

        self.assertEqual(
            set(self.production_compose["services"]),
            long_running_services,
        )

    def test_caddy_is_the_only_published_web_service(self) -> None:
        services = self.compose["services"]
        self.assertNotIn("ports", services["app"])
        self.assertEqual(
            services["caddy"]["ports"],
            ["80:80", "443:443", "443:443/udp"],
        )
        self.assertEqual(services["app"]["expose"], ["8000"])

    def test_caddy_uses_persisted_automatic_https_storage(self) -> None:
        caddy = self.compose["services"]["caddy"]
        self.assertEqual(caddy["image"], "caddy:2.11.9-alpine")
        self.assertEqual(
            caddy["environment"]["CADDY_SITE_ADDRESS"],
            "${CADDY_SITE_ADDRESS:-localhost}",
        )
        self.assertIn("./Caddyfile:/etc/caddy/Caddyfile:ro", caddy["volumes"])
        self.assertIn("caddy-data:/data", caddy["volumes"])
        self.assertIn("caddy-config:/config", caddy["volumes"])
        self.assertIn("caddy-data", self.compose["volumes"])
        self.assertIn("caddy-config", self.compose["volumes"])

    def test_caddyfile_reverse_proxies_the_internal_app(self) -> None:
        caddyfile = (self.repo_root / "Caddyfile").read_text(encoding="utf-8")
        self.assertIn(
            "default_sni {$CADDY_SITE_ADDRESS:localhost}",
            caddyfile,
        )
        self.assertIn("{$CADDY_SITE_ADDRESS:localhost}", caddyfile)
        self.assertIn("reverse_proxy app:8000", caddyfile)
        self.assertNotIn("127.0.0.1:8000", caddyfile)

    def test_environment_example_defaults_to_secure_compose_https(self) -> None:
        env_text = (self.repo_root / ".env.example").read_text(encoding="utf-8")
        self.assertIn("CADDY_SITE_ADDRESS=localhost", env_text)
        self.assertIn("OPERATOR_SESSION_SECURE_COOKIE=true", env_text)

    def test_ci_e2e_uses_the_caddy_https_path(self) -> None:
        ci_compose = (self.repo_root / "docker-compose.ci.yml").read_text(
            encoding="utf-8"
        )
        workflow = (self.repo_root / ".github" / "workflows" / "tests.yml").read_text(
            encoding="utf-8"
        )

        self.assertIn("CADDY_SITE_ADDRESS: caddy.internal", ci_compose)
        self.assertIn("ports: !override []", ci_compose)
        self.assertIn("E2E_BASE_URL: https://caddy.internal", ci_compose)
        self.assertIn("caddy:\n        condition: service_healthy", ci_compose)
        self.assertIn("python tools/run_ci.py e2e", workflow)
        runner = (self.repo_root / "tools" / "run_ci.py").read_text(encoding="utf-8")
        self.assertIn('"OPERATOR_SESSION_SECURE_COOKIE": "true"', runner)
        self.assertIn('"--no-build"', runner)


if __name__ == "__main__":
    unittest.main()
