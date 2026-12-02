from __future__ import annotations

import subprocess
import unittest
from unittest.mock import Mock, call, patch

from tools import run_ci


class CiRunnerTests(unittest.TestCase):
    def test_unit_stage_builds_image_checks_types_and_runs_coverage(self) -> None:
        with patch.object(run_ci, "run") as run:
            run_ci.run_unit()

        commands = [list(call.args[0]) for call in run.call_args_list]
        self.assertEqual(
            commands[0][-4:],
            ["unit-tests", "--tag", "fla-chess:unit-tests", "."],
        )
        self.assertEqual(commands[1][-3:], ["-m", "mypy", "app"])
        self.assertEqual(commands[2], ["docker", "run", "--rm", "fla-chess:unit-tests"])

    def test_e2e_stage_runs_database_gates_before_tests_and_cleans_up(
        self,
    ) -> None:
        with patch.object(run_ci, "run") as run:
            run_ci.run_e2e()

        commands = [list(call.args[0]) for call in run.call_args_list]
        flattened = [" ".join(command) for command in commands]
        upgrade = next(
            i for i, command in enumerate(flattened) if "upgrade head" in command
        )
        head = next(
            i for i, command in enumerate(flattened) if "--check-heads" in command
        )
        drift = next(
            i for i, command in enumerate(flattened) if "alembic check" in command
        )
        readiness = next(
            i for i, command in enumerate(flattened) if command.endswith("readiness")
        )
        e2e = next(i for i, command in enumerate(flattened) if command.endswith("e2e"))

        self.assertLess(upgrade, head)
        self.assertLess(head, drift)
        self.assertLess(drift, readiness)
        self.assertLess(readiness, e2e)
        self.assertEqual(commands[-1][-3:], ["down", "--volumes", "--remove-orphans"])
        self.assertEqual(
            run.call_args_list[-1].kwargs["env"]["OPERATOR_SESSION_SECURE_COOKIE"],
            "true",
        )

    def test_e2e_stage_cleans_up_when_tests_fail(self) -> None:
        commands: list[list[str]] = []

        def run_and_fail(command: list[str], **kwargs: object) -> None:
            commands.append(command)
            if command[-1] == "e2e":
                raise subprocess.CalledProcessError(1, command)

        with (
            patch.object(run_ci, "run", side_effect=run_and_fail),
            self.assertRaises(subprocess.CalledProcessError),
        ):
            run_ci.run_e2e()

        self.assertEqual(commands[-1][-3:], ["down", "--volumes", "--remove-orphans"])

    def test_default_mode_runs_all_ci_jobs_in_order(self) -> None:
        with (
            patch.object(run_ci, "run_frontend") as frontend,
            patch.object(run_ci, "run_unit") as unit,
            patch.object(run_ci, "run_e2e") as e2e,
        ):
            calls = Mock()
            calls.attach_mock(frontend, "frontend")
            calls.attach_mock(unit, "unit")
            calls.attach_mock(e2e, "e2e")
            result = run_ci.main([])

        self.assertEqual(result, 0)
        self.assertEqual(
            calls.mock_calls,
            [call.frontend(), call.unit(), call.e2e()],
        )


if __name__ == "__main__":
    unittest.main()
