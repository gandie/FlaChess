import unittest

from fastapi.testclient import TestClient

from app.main import app


class PlayerPhoneRegistrationFrontendTests(unittest.TestCase):
    def test_operator_surfaces_phone_registration_and_avatar_guidance(self) -> None:
        client = TestClient(app)
        players = client.get("/static/players.js").text
        tournaments = client.get("/static/tournaments.js").text
        styles = client.get("/static/styles/tournament.css").text

        self.assertIn("/api/player-registration-qr", players)
        self.assertIn("${window.location.origin}/#/players", players)
        self.assertIn("Let players join from their own devices", players)
        self.assertIn("Download QR image", players)
        self.assertIn("Fla Chess does not find photos on this laptop.", players)
        self.assertIn(
            "Initials will be shown until an avatar is uploaded.",
            players,
        )
        self.assertIn("Open player phone registration", tournaments)
        self.assertIn(".player-registration-share", styles)


if __name__ == "__main__":
    unittest.main()
