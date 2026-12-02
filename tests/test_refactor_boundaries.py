from __future__ import annotations

import subprocess
import sys
import tomllib
import unittest
from pathlib import Path

from boundary_checks.refactor_boundaries import (
    evaluate_boundaries,
    format_violations,
    load_boundaries,
)


class RefactorBoundaryTests(unittest.TestCase):
    def test_python_dependencies_are_exactly_pinned(self) -> None:
        repo_root = Path(__file__).resolve().parent.parent
        config = tomllib.loads(
            (repo_root / "pyproject.toml").read_text(encoding="utf-8")
        )

        dependency_groups = [
            config["build-system"]["requires"],
            config["project"]["dependencies"],
            *config["project"]["optional-dependencies"].values(),
        ]

        for dependencies in dependency_groups:
            for dependency in dependencies:
                with self.subTest(dependency=dependency):
                    self.assertIn("==", dependency)
                    self.assertNotIn("<", dependency)
                    self.assertNotIn(">", dependency)

    def test_installed_dependencies_are_compatible(self) -> None:
        repo_root = Path(__file__).resolve().parent.parent
        result = subprocess.run(
            [sys.executable, "-m", "pip", "check"],
            cwd=repo_root,
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

    def test_docker_installs_dependencies_before_application_sources(self) -> None:
        repo_root = Path(__file__).resolve().parent.parent
        dockerfile = (repo_root / "Dockerfile").read_text(encoding="utf-8")

        self.assertLess(
            dockerfile.index("COPY pyproject.toml ./"),
            dockerfile.index("RUN pip install --no-cache-dir ."),
        )
        self.assertLess(
            dockerfile.index("RUN pip install --no-cache-dir ."),
            dockerfile.index("COPY app ./app"),
        )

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

    def test_application_sources_pass_mypy(self) -> None:
        repo_root = Path(__file__).resolve().parent.parent
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "mypy",
                "app",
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

    def test_application_coverage_has_a_branch_aware_floor(self) -> None:
        repo_root = Path(__file__).resolve().parent.parent
        config = tomllib.loads(
            (repo_root / "pyproject.toml").read_text(encoding="utf-8")
        )
        coverage = config["tool"]["coverage"]

        self.assertTrue(coverage["run"]["branch"])
        self.assertEqual(coverage["run"]["source"], ["app"])
        self.assertGreaterEqual(coverage["report"]["fail_under"], 87.0)
        self.assertTrue(coverage["report"]["show_missing"])

    def test_agent_instructions_require_explicit_quality_gates(self) -> None:
        repo_root = Path(__file__).resolve().parent.parent
        instruction_paths = [
            repo_root / "AGENTS.md",
            repo_root / ".github" / "agents" / "friday.agent.md",
            repo_root / "docs" / "workflow" / "README.md",
            *sorted((repo_root / ".github" / "skills").glob("*/SKILL.md")),
        ]
        required_commands = [
            r".\venv\Scripts\python.exe .\tools\run_ci.py frontend",
            r".\venv\Scripts\python.exe .\tools\run_ci.py unit",
            r".\venv\Scripts\python.exe .\tools\run_ci.py e2e",
        ]

        for instruction_path in instruction_paths:
            content = instruction_path.read_text(encoding="utf-8")
            for command in required_commands:
                with self.subTest(path=instruction_path.name, command=command):
                    self.assertIn(command, content)

            for direct_gate in (
                r".\venv\Scripts\python.exe -m coverage run -m unittest discover .\tests",
                r".\venv\Scripts\python.exe -m coverage report",
                r".\venv\Scripts\python.exe -m pytest tests\e2e --browser chromium",
            ):
                with self.subTest(path=instruction_path.name, direct_gate=direct_gate):
                    self.assertNotIn(direct_gate, content)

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
