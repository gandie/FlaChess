from __future__ import annotations

import unittest

from fastapi.testclient import TestClient

from app.main import app


class MobileTournamentLayoutTests(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app)

    def test_mobile_catalog_overflow_stays_inside_table(self) -> None:
        app_module = self.client.get("/static/app.js").text
        styles = "\n".join(
            self.client.get(f"/static/styles/{name}.css").text
            for name in ("base", "layout", "components", "tournament")
        )

        self.assertIn("grid-template-columns: minmax(0, 1fr);", styles)
        self.assertIn(".catalog-layout > *", styles)
        self.assertIn("max-width: 100%;", styles)
        self.assertIn("overflow-x: auto;", styles)
        self.assertIn("focus({ preventScroll: true })", app_module)
        self.assertIn("window.scrollTo(0, 0)", app_module)


if __name__ == "__main__":
    unittest.main()
