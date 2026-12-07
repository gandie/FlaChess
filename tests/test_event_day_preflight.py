import unittest

from fastapi.testclient import TestClient

from app.main import app


class EventDayPreflightFrontendTests(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app)

    def static_asset(self, name: str) -> str:
        response = self.client.get(f"/static/{name}")
        self.assertEqual(response.status_code, 200)
        return response.text

    def test_manual_and_creation_card_expose_the_preflight(self) -> None:
        app_module = self.static_asset("app.js")
        manual = self.static_asset("manual.js")
        tournaments = self.static_asset("tournaments.js")
        styles = self.static_asset("styles/manual.css")

        self.assertIn(
            '["/manual/event-day-preflight", manualView]',
            app_module,
        )
        self.assertIn("Event-day operator preflight", manual)
        self.assertIn("Confirm attendance", manual)
        self.assertIn("Open the player display", manual)
        self.assertIn("Read the event-day preflight", tournaments)
        self.assertIn("#/manual/event-day-preflight", tournaments)
        self.assertIn(".manual-preflight-list", styles)


if __name__ == "__main__":
    unittest.main()
