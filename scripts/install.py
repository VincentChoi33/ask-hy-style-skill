"""Install only the packaged files. Preserve user additions and changed versions."""

import argparse
import os
import shutil
import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = Path("skills/ask-hy")
SKILL_FILES = (
    "SKILL.md",
    "agents/openai.yaml",
    "references/hy-working-style.md",
    "scripts/ask_hy_context.py",
)


def home(variable: str, default: str) -> Path:
    return Path(os.environ.get(variable) or Path.home() / default).expanduser().absolute()


def install_plan(db: Path | None) -> list[tuple[Path, Path, bool]]:
    skill_home = home("CODEX_HOME", ".codex") / SKILL
    claude_home = home("CLAUDE_HOME", ".claude")
    hy_home = home("HY_HOME", ".hy-style")
    plan = [
        (ROOT / "codex-skills/ask-hy" / name, skill_home / name, False)
        for name in SKILL_FILES
    ]
    plan.extend([
        (ROOT / "claude/commands/ask_hy.md", claude_home / "commands/ask_hy.md", False),
        (ROOT / "profiles/hy-working-style.md", hy_home / "hy-working-style.md", False),
    ])
    if db is not None:
        source = db.expanduser().resolve(strict=True)
        if not source.is_file():
            raise ValueError("Expected an existing working-style SQLite file")
        with closing(sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)) as conn:
            conn.execute("SELECT signal FROM style_signals LIMIT 0")
            conn.execute("SELECT term, count FROM project_terms LIMIT 0")
            conn.execute("SELECT project, timestamp, text_excerpt FROM user_messages LIMIT 0")
        target = hy_home / "working-style.sqlite"
        if target.resolve() != source:
            if target.exists() and not target.is_symlink():
                raise ValueError(f"Existing database preserved at {target}. Use HY_STYLE_DB instead.")
            plan.append((source, target, True))

    # Validate every input and destination before writing any files.
    changes = []
    for source, target, link in plan:
        if not source.is_file():
            raise ValueError(f"Missing source file {source}")
        for parent in target.parents:
            if (parent.exists() or parent.is_symlink()) and not parent.is_dir():
                raise ValueError(f"Expected a directory at {parent}")
        if not link:
            if target.is_symlink() or (target.exists() and not target.is_file()):
                raise ValueError(f"Expected a regular file at {target}")
            if target.is_file() and source.read_bytes() == target.read_bytes():
                continue
        changes.append((source, target, link))
    return changes


def install(source: Path, target: Path, link: bool) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as staging:
        staged = Path(staging) / target.name
        if link:
            staged.symlink_to(source)
        else:
            shutil.copy(source, staged)
        if target.exists() or target.is_symlink():
            backup_dir = Path(tempfile.mkdtemp(prefix=".ask-hy-backup-", dir=target.parent))
            backup = backup_dir / (target.name + ".previous")
            shutil.copy2(target, backup, follow_symlinks=False)
            print(f"Backup of {target} -> {backup}")
        staged.replace(target)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, help="link an existing working-style SQLite database")
    parser.add_argument("--dry-run", action="store_true", help="list changes without installing")
    args = parser.parse_args()
    try:
        changes = install_plan(args.db)
        for source, target, link in changes:
            print(f"{'Link' if link else 'Install'} {target}")
            if not args.dry_run:
                install(source, target, link)
        if not changes:
            print("Already up to date.")
    except (ValueError, OSError, sqlite3.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
