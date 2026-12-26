"""Exercise the actual CLI with only temporary homes and synthetic data."""

import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTALLER = ROOT / "scripts/install.sh"
READER = ROOT / "codex-skills/ask-hy/scripts/ask_hy_context.py"


def create_database(path):
    with closing(sqlite3.connect(path)) as db:
        db.executescript("""
            CREATE TABLE style_signals(signal TEXT);
            CREATE TABLE project_terms(term TEXT, count INTEGER);
            CREATE TABLE user_messages(timestamp TEXT, project TEXT, text_excerpt TEXT);
            INSERT INTO style_signals VALUES ('test-signal');
            INSERT INTO project_terms VALUES ('unit', 3);
            INSERT INTO user_messages VALUES ('2026-01-02', 'sample', 'aXb wildcard');
            INSERT INTO user_messages VALUES ('2026-01-01', 'sample', 'A_B 테스트 | match');
        """)


class LocalWorkflow(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.home = self.root / "isolated home"
        self.skill = self.home / ".codex/skills/ask-hy"
        self.profile = self.root / "shared profile"
        self.env = {
            "HOME": str(self.home),
            "HY_HOME": str(self.profile),
            "CODEX_HOME": str(self.home / ".codex"),
            "CLAUDE_HOME": str(self.home / ".claude"),
            "PATH": os.environ["PATH"],
            "PYTHON": sys.executable,
            "PYTHONUTF8": "1",
        }

    def cli(self, *args, success=True):
        result = subprocess.run(args, cwd=self.root, env=self.env, capture_output=True, text=True)
        if success:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout)
        return result.stdout

    def test_preview_and_missing_or_invalid_source_write_nothing(self):
        self.assertIn("Install", self.cli("bash", INSTALLER, "--dry-run"))
        self.cli("bash", INSTALLER, "--db", "missing.sqlite", success=False)
        invalid = self.root / "invalid.sqlite"
        invalid.write_bytes(b"invalid")
        self.cli("bash", INSTALLER, "--db", invalid, success=False)
        self.assertFalse(self.home.exists())
        self.assertFalse(self.profile.exists())

    def test_update_preserves_extra_files_and_backs_up_changes_once(self):
        self.skill.mkdir(parents=True)
        original = self.skill / "SKILL.md"
        original.write_text("local edit")
        extra = self.skill / "custom.md"
        extra.write_text("mine")
        self.assertIn("Backup of", self.cli("bash", INSTALLER))
        self.assertEqual(extra.read_text(), "mine")
        self.assertEqual(original.read_bytes(), (ROOT / "codex-skills/ask-hy/SKILL.md").read_bytes())
        self.assertIn("Already up to date", self.cli("bash", INSTALLER))
        backups = list(self.skill.glob(".ask-hy-backup-*/SKILL.md.previous"))
        self.assertEqual([p.read_text() for p in backups], ["local edit"])
        self.assertTrue((self.home / ".claude/commands/ask_hy.md").is_file())

    def test_invalid_later_destination_prevents_partial_install(self):
        self.profile.write_text("a file in place of a directory")
        self.cli("bash", INSTALLER, success=False)
        self.assertFalse(self.home.exists())
        self.assertEqual(self.profile.read_text(), "a file in place of a directory")

    def test_relative_database_path_and_installed_reader(self):
        source = self.root / "한국어 ?# dataset.sqlite"
        create_database(source)
        before = source.read_bytes()
        self.cli("bash", INSTALLER, "--db", source.name)
        link = self.profile / "working-style.sqlite"
        self.assertTrue(link.is_symlink())
        self.assertEqual(link.resolve(), source)
        installed = self.skill / "scripts/ask_hy_context.py"
        output = self.cli(sys.executable, installed, "--query", "a_b", "--limit", "1")
        self.assertIn("test-signal", output)
        self.assertIn(r"A_B 테스트 \| match", output)
        self.assertNotIn("wildcard", output)
        self.assertEqual(source.read_bytes(), before)
        self.assertIn("Already up to date", self.cli("bash", INSTALLER, "--db", source.name))

    def test_existing_regular_database_is_never_replaced(self):
        self.profile.mkdir()
        existing = self.profile / "working-style.sqlite"
        existing.write_bytes(b"preserve")
        source = self.root / "new.sqlite"
        create_database(source)
        self.cli("bash", INSTALLER, "--db", source, success=False)
        self.assertEqual(existing.read_bytes(), b"preserve")
        self.assertFalse(self.home.exists())

    def test_unavailable_database_uses_static_profile_without_creating_database(self):
        source = self.root / "missing.sqlite"
        self.env["HY_STYLE_DB"] = str(source)
        self.assertIn("static", self.cli(sys.executable, READER))
        self.assertFalse(source.exists())
        source.write_bytes(b"invalid")
        self.assertIn("static", self.cli(sys.executable, READER))

    def test_incomplete_database_does_not_print_partial_context(self):
        source = self.root / "incomplete.sqlite"
        create_database(source)
        with closing(sqlite3.connect(source)) as db:
            db.execute("DROP TABLE user_messages")
        self.env["HY_STYLE_DB"] = str(source)
        output = self.cli(sys.executable, READER, "--query", "test")
        self.assertIn("static", output)
        self.assertNotIn("test-signal", output)
        self.assertNotIn("Top Tags", output)

    def test_limits_reject_unbounded_requests(self):
        for limit in ("-1", "0", "51"):
            self.cli(sys.executable, READER, "--limit", limit, success=False)


if __name__ == "__main__":
    unittest.main()
