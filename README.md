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

## Install

From this repo:

```bash
scripts/install.sh
```

Install with the local working-style DB:

```bash
scripts/install.sh --db /path/to/working-style.sqlite
```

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
