# Ask HY

Ask HY gives Codex and Claude the same [working style](profiles/hy-working-style.md).
It leads with the result, checks the evidence and keeps replies short. It
answers in the user's language, including Korean, and matches a casual tone
when appropriate.

The bundled profile works on its own. The private SQLite database stays local
and is optional.

## Try a request

In Codex, invoke the skill directly.

```text
$ask-hy How would I normally approach this issue?
```

You can also ask in plain language.

```text
Answer in HY style. What should we verify before deploying?
```

In Claude, use the slash command.

```text
/ask_hy What should I focus on when reviewing this pull request?
```

## Run locally

Use Bash and Python 3.10 or newer with the standard SQLite module. The tested
version is Python 3.12. The package needs no third-party dependencies or network
access. From the repository root, run the tests and preview the installation.

```bash
python3 -m unittest discover -s tests -v
scripts/install.sh --dry-run
```

The tests use temporary home directories and synthetic data. The preview lists
only files that would change. Set `PYTHON` to select a specific interpreter.

## Install

Run `scripts/install.sh` to install the bundled profile. To link a local
working-style database during installation, use the following command.

```bash
scripts/install.sh --db /path/to/working-style.sqlite
```

| Component | Default destination |
| --- | --- |
| [Codex skill](codex-skills/ask-hy/SKILL.md) | `~/.codex/skills/ask-hy` |
| [Claude command](claude/commands/ask_hy.md) | `~/.claude/commands/ask_hy.md` |
| [Shared profile](profiles/hy-working-style.md) | `~/.hy-style/hy-working-style.md` |
| Optional database link | `~/.hy-style/working-style.sqlite` |

Use `CODEX_HOME`, `CLAUDE_HOME` and `HY_HOME` to override the default locations.
Keep `HY_HOME` set if you use a custom profile location.

The installer checks the database schema before writing files and creates a
symbolic link using the absolute path. It preserves any existing regular
database file. Set `HY_STYLE_DB` to use another file without changing the link.

Updates replace only changed package files and preserve local additions.
Before replacing each file, the installer prints its original and backup paths.
To undo the change, move the corresponding `.previous` file or symlink back to
the original path. An unchanged installation creates no backups.

## Optional local evidence

The [Python reader](codex-skills/ask-hy/scripts/ask_hy_context.py) opens SQLite
in read-only mode. It checks `HY_STYLE_DB` first. If unset, it looks for
`working-style.sqlite` under `HY_HOME` or the default `~/.hy-style`. If the
database is unavailable or a query fails, the reader discards the partial
result and points you to the bundled profile.

The reader returns six rows per section by default. Use `--limit` to request
1–50 rows. A search uses up to eight literal terms and displays at most 300
characters per matching excerpt. **Use only previously redacted excerpts.**

## Update the profiles

After rebuilding the local index, refresh the [shared profile](profiles/hy-working-style.md)
and the [detailed Codex reference](codex-skills/ask-hy/references/hy-working-style.md).
Run the installer again, adding `--db` if you want to update the database link.

Keep the database, raw Codex and Claude sessions, and private transcript exports
out of Git. Share only distilled profiles, skill instructions, scripts, tests and
installation documentation.
