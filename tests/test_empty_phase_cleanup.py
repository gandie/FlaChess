import unittest

from fastapi.testclient import TestClient

from app.main import app


class EmptyPhaseCleanupFrontendTests(unittest.TestCase):
    def test_section_and_phase_deletion_are_separate_actions(self) -> None:
        structure = TestClient(app).get("/static/structure.js").text

        self.assertIn(
            "Phase ${phase.sequence} will remain empty and can be reused "
            "or deleted separately.",
            structure,
        )
        self.assertIn("No sections in this phase", structure)
        self.assertIn(
            "The phase was kept when its sections were removed.",
            structure,
        )
        self.assertIn("Delete empty phase", structure)
        self.assertNotIn("Delete section and now-empty phase", structure)


if __name__ == "__main__":
    unittest.main()
