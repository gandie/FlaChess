from __future__ import annotations

import unittest
from pathlib import Path

from boundary_checks.markdown_boundaries import (
    evaluate_boundaries,
    format_violations,
    load_boundaries,
)


class MarkdownBoundaryTests(unittest.TestCase):
    def test_operator_recovery_guide_assets_and_links_exist(self) -> None:
        repo_root = Path(__file__).resolve().parent.parent
        guide = (repo_root / "docs" / "OPERATOR_RECOVERY.md").read_text(
            encoding="utf-8"
        )

        for filename in (
            "sc_operator_recovery_system.png",
            "sc_operator_recovery_admin.png",
            "sc_operator_recovery_operation.png",
            "sc_operator_recovery_corrected.png",
            "sc_operator_recovery_games_list.png",
            "sc_operator_recovery_game_details.png",
            "sc_operator_recovery_game.png",
            "sc_operator_recovery_participation.png",
            "sc_operator_recovery_delete.png",
        ):
            with self.subTest(filename=filename):
                self.assertIn(filename, guide)
                self.assertTrue(
                    (repo_root / "app" / "static" / filename).is_file(),
                )

    def test_markdown_boundaries_are_respected(self) -> None:
        repo_root = Path(__file__).resolve().parent.parent
        config_path = (
            repo_root / "tests" / "boundary_checks" / "markdown_boundaries.json"
        )

        config = load_boundaries(config_path)
        violations = evaluate_boundaries(repo_root, config)

        self.assertEqual(
            violations,
            [],
            msg=format_violations(violations),
        )


if __name__ == "__main__":
    unittest.main()
