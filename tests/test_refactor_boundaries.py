from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

from boundary_checks.refactor_boundaries import (
    evaluate_boundaries,
    format_violations,
    load_boundaries,
)


class RefactorBoundaryTests(unittest.TestCase):
    def test_python_sources_pass_ruff(self) -> None:
        repo_root = Path(__file__).resolve().parent.parent
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "ruff",
                "check",
                "app",
                "tests",
            ],
            cwd=repo_root,
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(
            result.returncode,
            0,
            msg=result.stdout + result.stderr,
        )

    def test_python_sources_are_black_formatted(self) -> None:
        repo_root = Path(__file__).resolve().parent.parent

        for source_dir in ("app", "tests"):
            with self.subTest(source_dir=source_dir):
                result = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "black",
                        "--check",
                        source_dir,
                    ],
                    cwd=repo_root,
                    capture_output=True,
                    text=True,
                    check=False,
                )

                self.assertEqual(
                    result.returncode,
                    0,
                    msg=result.stdout + result.stderr,
                )

    def test_refactor_boundaries_are_respected(self) -> None:
        repo_root = Path(__file__).resolve().parent.parent
        config_path = (
            repo_root / "tests" / "boundary_checks" / "refactor_boundaries.json"
        )

        config = load_boundaries(config_path)
        self.assertIn(
            "tests/*.py",
            config.get("include", []),
            msg="Refactor boundaries must include test files in scope.",
        )

        violations = evaluate_boundaries(repo_root, config)

        self.assertEqual(
            violations,
            [],
            msg=format_violations(violations),
        )


if __name__ == "__main__":
    unittest.main()
