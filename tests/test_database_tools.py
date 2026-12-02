from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
TEST_WORKFLOW = ROOT / ".github" / "workflows" / "tests.yml"


class DatabaseToolTests(unittest.TestCase):
    def test_seed_script_adds_random_players_and_draft_tournaments(self) -> None:
        script = (TOOLS / "seed_database.sql").read_text(encoding="utf-8")

        self.assertIn("INSERT INTO player (name)", script)
        self.assertIn("INSERT INTO tournament", script)
        self.assertIn("'draft'", script)
        self.assertGreaterEqual(script.count("ORDER BY random()"), 2)
        self.assertTrue(script.strip().endswith("COMMIT;"))

    def test_cleanup_script_truncates_roots_and_resets_all_identities(self) -> None:
        script = (TOOLS / "cleanup_database.sql").read_text(encoding="utf-8")

        truncate = re.search(
            r"TRUNCATE TABLE tournament,\s*player " r"RESTART IDENTITY CASCADE;",
            script,
        )
        self.assertIsNotNone(truncate)

    def test_psql_helper_supports_inline_queries_and_sql_files(self) -> None:
        helper = (TOOLS / "psql.ps1").read_text(encoding="utf-8")

        self.assertIn('ParameterSetName = "Query"', helper)
        self.assertIn('ParameterSetName = "File"', helper)
        self.assertIn("Get-Content -LiteralPath $File -Raw", helper)
        self.assertIn('"-c", $Query', helper)

    def test_database_dump_helper_supports_plain_export_and_import(self) -> None:
        helper = (TOOLS / "database_dump.ps1").read_text(encoding="utf-8")

        self.assertIn('ParameterSetName = "Export"', helper)
        self.assertIn('ParameterSetName = "Import"', helper)
        self.assertIn('"pg_dump"', helper)
        self.assertIn('"--format=plain"', helper)
        self.assertIn('"--no-owner"', helper)
        self.assertIn('"--no-privileges"', helper)
        self.assertIn("Set-Content -LiteralPath $exportPath -Encoding utf8", helper)
        self.assertIn("Get-Content -LiteralPath $Import -Raw", helper)
        self.assertIn('"ON_ERROR_STOP=1"', helper)

    def test_ci_checks_clean_database_migration_head_and_drift(self) -> None:
        runner = (TOOLS / "run_ci.py").read_text(encoding="utf-8")

        volume_reset = runner.index('"down", "--volumes", "--remove-orphans"')
        upgrade = runner.index('"alembic", "upgrade", "head"')
        head_check = runner.index(
            '"alembic",\n                "current",\n                "--check-heads"',
        )
        drift_check = runner.index('"alembic", "check"')

        self.assertLess(volume_reset, upgrade)
        self.assertLess(upgrade, head_check)
        self.assertLess(head_check, drift_check)

    def test_workflow_delegates_ci_jobs_to_shared_runner(self) -> None:
        workflow = TEST_WORKFLOW.read_text(encoding="utf-8")

        self.assertIn("python tools/run_ci.py frontend", workflow)
        self.assertIn("python tools/run_ci.py unit", workflow)
        self.assertIn("python tools/run_ci.py e2e", workflow)

    def test_user_docs_explain_and_link_unified_test_stages(self) -> None:
        docs = [
            ROOT / "README.md",
            ROOT / "docs" / "GETTING_STARTED.md",
            ROOT / "docs" / "E2E_TESTING.md",
            ROOT / "docs" / "workflow" / "README.md",
        ]

        for path in docs:
            with self.subTest(path=path):
                content = path.read_text(encoding="utf-8")
                self.assertIn("tools/run_ci.py", content)

        getting_started = docs[1].read_text(encoding="utf-8")
        self.assertIn("`frontend`", getting_started)
        self.assertIn("`unit`", getting_started)
        self.assertIn("`e2e`", getting_started)
        self.assertIn("../tools/run_ci.py", getting_started)
        self.assertIn("../.github/workflows/tests.yml", getting_started)


if __name__ == "__main__":
    unittest.main()
