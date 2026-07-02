#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CODEX_HOME="${CODEX_HOME:-$HOME/.codex}"
CLAUDE_HOME="${CLAUDE_HOME:-$HOME/.claude}"
HY_HOME="${HY_HOME:-$HOME/.hy-style}"
DB_SOURCE=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --db)
      DB_SOURCE="${2:-}"
      shift 2
      ;;
    --help|-h)
      cat <<'USAGE'
Usage: scripts/install.sh [--db /path/to/working-style.sqlite]

Installs:
  - Codex skill:   ~/.codex/skills/ask-hy
  - Claude command ~/.claude/commands/ask_hy.md
  - HY profile:    ~/.hy-style/hy-working-style.md

Use --db to symlink a local working-style SQLite DB to:
  ~/.hy-style/working-style.sqlite
USAGE
      exit 0
      ;;
    *)
      echo "Unknown argument: $1" >&2
      exit 2
      ;;
  esac
done

mkdir -p "$CODEX_HOME/skills" "$CLAUDE_HOME/commands" "$HY_HOME"

rm -rf "$CODEX_HOME/skills/ask-hy"
cp -R "$ROOT/codex-skills/ask-hy" "$CODEX_HOME/skills/ask-hy"

cp "$ROOT/claude/commands/ask_hy.md" "$CLAUDE_HOME/commands/ask_hy.md"
cp "$ROOT/profiles/hy-working-style.md" "$HY_HOME/hy-working-style.md"

if [[ -n "$DB_SOURCE" ]]; then
  if [[ ! -f "$DB_SOURCE" ]]; then
    echo "DB not found: $DB_SOURCE" >&2
    exit 1
  fi
  ln -sf "$DB_SOURCE" "$HY_HOME/working-style.sqlite"
fi

echo "Installed ask-hy."
echo "Codex skill: $CODEX_HOME/skills/ask-hy"
echo "Claude command: $CLAUDE_HOME/commands/ask_hy.md"
echo "HY profile: $HY_HOME/hy-working-style.md"
if [[ -n "$DB_SOURCE" ]]; then
  echo "HY DB: $HY_HOME/working-style.sqlite -> $DB_SOURCE"
fi
