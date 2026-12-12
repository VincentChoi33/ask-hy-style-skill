# Ask HY Style Skill

Company-shareable package for answering in HY's documented working style across
Codex and Claude.

This repo intentionally does not include the private working-style SQLite DB.
The DB can be linked locally during install.

Target tone: concise, action-first, verification-backed, and based on HY's
observed casual markers when the user is casual: `ㅇㅇ`, `아니`, `걍`, `흠`,
`님아`, `진짜`, `딱`, `일단`, `어케`, `ㅋㅋ`. Humor should stay dry and useful;
serious risk stays sober.

## What It Installs

- Codex skill: `~/.codex/skills/ask-hy`
- Claude slash command: `~/.claude/commands/ask_hy.md`
- Shared profile: `~/.hy-style/hy-working-style.md`
- Optional DB symlink: `~/.hy-style/working-style.sqlite`

## Run locally

Use Bash and Python 3.10 or newer with the standard SQLite module. The tested
version is Python 3.12. No third-party packages or network access are needed.
From the repository root, run the tests and preview the installation.

```bash
python3 -m unittest discover -s tests -v
scripts/install.sh --dry-run
```

The tests use temporary home directories and synthetic data. The preview lists
only files that would change. Set `PYTHON` to select a specific interpreter.

## Install

Run `scripts/install.sh` to install the static profile. To include a local
working-style database, run the following command instead.

```bash
scripts/install.sh --db /path/to/working-style.sqlite
```

The installer validates the database schema before writing files and links
the database by absolute path. It leaves an existing regular database in
place. To use a different file without changing the link, set `HY_STYLE_DB`.
You can override the default destinations with `CODEX_HOME`, `CLAUDE_HOME`,
and `HY_HOME`. Keep `HY_HOME` set when using a custom profile location.

Updates replace each changed package file individually and leave extra files
in place. The installer prints the original path and its backup path before
replacement. To undo a change, move the corresponding `.previous` file or
symlink back to its printed original path. Repeating an unchanged install
creates no backups.

The optional Python reader opens SQLite in read-only mode. It looks for a
database at `HY_STYLE_DB`, then under `HY_HOME` when no override is set.
An unavailable database falls back to the static profile. The default is six
rows per section. Use `--limit` for 1–50 rows. The search takes up to eight
literal terms and displays at most 300 characters per matching excerpt.
Use only a database with previously redacted excerpts.

## Codex Usage

Explicit invocation:

```text
$ask-hy 이 이슈 어떻게 처리하는 게 내 스타일에 맞아?
```

Natural language trigger:

```text
HY 스타일로 답해줘. 배포 전에 뭘 검증해야 함?
```

## Claude Usage

```text
/ask_hy 이 PR 리뷰 방향 잡아줘
```

The command reads the installed static profile and, when available, the optional
local SQLite DB for aggregate evidence and redacted excerpts.

Tone expectation: HY's actual casual operator cadence, not generic stand-up.
Keep the joke smaller than the answer.

## Update Profile

After rebuilding the source working-style DB/profile, refresh this repo's static
profile by replacing:

```text
profiles/hy-working-style.md
codex-skills/ask-hy/references/hy-working-style.md
```

Then reinstall:

```bash
scripts/install.sh --db /path/to/working-style.sqlite
```

## Git Notes

Do not commit:

- `working-style.sqlite`
- raw `.codex` sessions
- raw `.claude` sessions
- private transcript dumps

Commit only distilled profiles, skill instructions, scripts, and install docs.
