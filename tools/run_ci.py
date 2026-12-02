from __future__ import annotations

import argparse
import os
import shlex
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMPOSE_FILES = ("docker-compose.yml", "docker-compose.ci.yml")
COMPOSE_PROJECT = "fla-chess-ci"
E2E_ENV = {
    "DATABASE_URL": (
        "postgresql+asyncpg://fla_chess:fla_chess@postgres:5432/fla_chess"
    ),
    "POSTGRES_DB": "fla_chess",
    "POSTGRES_USER": "fla_chess",
    "POSTGRES_PASSWORD": "fla_chess",
    "OPERATOR_PASSWORD": "development-only-change-me",
    "OPERATOR_SESSION_SECRET": "development-only-session-secret-change-me",
    "OPERATOR_SESSION_SECURE_COOKIE": "true",
}


def run(
    command: Sequence[str],
    *,
    env: dict[str, str] | None = None,
) -> None:
    print(f"+ {shlex.join(command)}", flush=True)
    subprocess.run(list(command), cwd=ROOT, env=env, check=True)


def compose(*arguments: str) -> list[str]:
    command = ["docker", "compose", "-p", COMPOSE_PROJECT]
    for compose_file in COMPOSE_FILES:
        command.extend(("-f", compose_file))
    command.extend(arguments)
    return command


def run_frontend() -> None:
    run(["docker", "compose", "run", "--rm", "biome"])


def run_unit() -> None:
    run(
        [
            "docker",
            "build",
            "--target",
            "unit-tests",
            "--tag",
            "fla-chess:unit-tests",
            ".",
        ],
    )
    run(
        [
            "docker",
            "run",
            "--rm",
            "fla-chess:unit-tests",
            "python",
            "-m",
            "mypy",
            "app",
        ],
    )
    run(["docker", "run", "--rm", "fla-chess:unit-tests"])


def run_e2e() -> None:
    env = os.environ.copy()
    env.update(E2E_ENV)
    run(
        [
            "docker",
            "build",
            "--target",
            "e2e-tests",
            "--tag",
            "fla-chess:e2e-tests",
            ".",
        ],
        env=env,
    )
    down = compose("down", "--volumes", "--remove-orphans")
    try:
        run(down, env=env)
        run(
            compose(
                "up",
                "-d",
                "--wait",
                "--no-build",
                "postgres",
                "app",
                "caddy",
            ),
            env=env,
        )
        run(compose("exec", "-T", "app", "alembic", "upgrade", "head"), env=env)
        run(
            compose(
                "exec",
                "-T",
                "app",
                "alembic",
                "current",
                "--check-heads",
            ),
            env=env,
        )
        run(compose("exec", "-T", "app", "alembic", "check"), env=env)
        run(compose("run", "--rm", "--no-deps", "readiness"), env=env)
        run(compose("run", "--rm", "--no-deps", "e2e"), env=env)
    finally:
        run(down, env=env)


def parse_args(arguments: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run the complete Docker-backed CI workflow locally.",
    )
    parser.add_argument(
        "stage",
        choices=("all", "frontend", "unit", "e2e"),
        nargs="?",
        default="all",
        help="Run every stage or one CI job (default: all).",
    )
    return parser.parse_args(arguments)


def main(arguments: Sequence[str] | None = None) -> int:
    stage = parse_args(arguments).stage
    runners = {
        "frontend": run_frontend,
        "unit": run_unit,
        "e2e": run_e2e,
    }
    try:
        if stage == "all":
            for runner in runners.values():
                runner()
        else:
            runners[stage]()
    except subprocess.CalledProcessError as error:
        print(f"CI stage {stage!r} failed with exit code {error.returncode}.")
        return error.returncode
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
