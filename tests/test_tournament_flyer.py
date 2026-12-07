import unittest

from fastapi.testclient import TestClient

from app.main import app


class TournamentFlyerFrontendTests(unittest.TestCase):
    def test_draft_overview_includes_client_side_png_generator(self) -> None:
        client = TestClient(app)
        promotion = client.get("/static/promotion.js").text
        tournaments = client.get("/static/tournaments.js").text
        styles = client.get("/static/styles/tournament.css").text

        self.assertIn("const WIDTH = 1080", promotion)
        self.assertIn("const HEIGHT = 1350", promotion)
        self.assertIn("canvas.toBlob", promotion)
        self.assertIn("image/png", promotion)
        self.assertIn("/promotion-qr", promotion)
        self.assertIn("Include public tournament display QR", promotion)
        self.assertIn("includeDisplayQr", promotion)
        self.assertIn("drawChessFrame", promotion)
        self.assertIn("drawUrlBlock", promotion)
        self.assertIn("context.fillRect(WIDTH - 48, 0, 48, HEIGHT)", promotion)
        self.assertNotIn("drawBoardMotif", promotion)
        self.assertNotIn('"♞"', promotion)
        self.assertNotIn("workspace.phases", promotion)
        self.assertNotIn("formatLabel", promotion)
        self.assertIn("Venue / contact line", promotion)
        self.assertIn("tournamentFlyerCard", tournaments)
        self.assertIn(".tournament-flyer-preview", styles)
        self.assertIn(".tournament-flyer-qr-option", styles)


if __name__ == "__main__":
    unittest.main()
