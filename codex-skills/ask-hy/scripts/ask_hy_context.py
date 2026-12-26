#!/usr/bin/env python3
"""Print compact HY working-style context from the optional local SQLite DB."""

from __future__ import annotations

import argparse
import os
import re
import sqlite3
from contextlib import closing, redirect_stdout
from io import StringIO
from pathlib import Path


MAX_ROWS = 50


def db_path() -> Path:
    env = os.environ.get("HY_STYLE_DB")
    home = Path(os.environ.get("HY_HOME") or Path.home() / ".hy-style").expanduser()
    return Path(env).expanduser() if env else home / "working-style.sqlite"


def rows(conn: sqlite3.Connection, sql: str, params: tuple = ()) -> list[tuple]:
    return conn.execute(sql, params).fetchall()


def query_terms(text: str) -> list[str]:
    words = re.findall(r"[A-Za-z0-9가-힣_\-]{2,}", text)
    stop = {"the", "and", "for", "with", "this", "that", "하고", "이거", "저거"}
    out: list[str] = []
    for word in words:
        lowered = word.lower()
        if lowered not in stop and lowered not in out:
            out.append(lowered)
    return out[:8]


def print_table(title: str, data: list[tuple], headers: tuple[str, ...]) -> None:
    print(f"## {title}")
    if not data:
        print("No rows.")
        print()
        return
    print("| " + " | ".join(headers) + " |")
    print("| " + " | ".join(["---"] * len(headers)) + " |")
    for row in data:
        cells = (" ".join(str(cell).splitlines()) if cell is not None else "" for cell in row)
        print("| " + " | ".join(cell.replace("|", r"\|") for cell in cells) + " |")
    print()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", default="", help="Current user request.")
    parser.add_argument("--limit", type=int, default=6, help=f"rows per section (1–{MAX_ROWS})")
    args = parser.parse_args()
    if not 1 <= args.limit <= MAX_ROWS:
        parser.error(f"--limit must be between 1 and {MAX_ROWS}")

    path = db_path()
    print("# HY Working-Style Context")
    print()
    try:
        if not path.is_file():
            raise FileNotFoundError
        uri = path.resolve().as_uri() + "?mode=ro"
        with closing(sqlite3.connect(uri, uri=True)) as conn:
            conn.execute("PRAGMA query_only = ON")
            # Only publish a complete read. A later query may fail on an older schema.
            with StringIO() as output, redirect_stdout(output):
                print_context(conn, args)
                context = output.getvalue()
        print(context, end="")
    except (sqlite3.Error, OSError):
        print("Local style database unavailable. Use the static `references/hy-working-style.md` profile.")
    return 0


def print_context(conn: sqlite3.Connection, args: argparse.Namespace) -> None:
    print_table(
        "Top Signals",
        rows(
            conn,
            "select signal, count(*) from style_signals group by signal order by count(*) desc limit ?",
            (args.limit,),
        ),
        ("signal", "hits"),
    )
    print_table(
        "Top Tags",
        rows(
            conn,
            "select term, sum(count) from project_terms group by term order by sum(count) desc limit ?",
            (args.limit,),
        ),
        ("tag", "hits"),
    )
    print_table(
        "Top Projects",
        rows(
            conn,
            "select coalesce(project, '(unknown)'), count(*) from user_messages group by project order by count(*) desc limit ?",
            (args.limit,),
        ),
        ("project", "messages"),
    )

    terms = query_terms(args.query)
    if terms:
        clauses = " OR ".join(["instr(lower(text_excerpt), ?) > 0" for _ in terms])
        params = (*terms, args.limit)
        print_table(
            "Relevant Redacted Excerpts",
            rows(
                conn,
                f"""
                select timestamp, coalesce(project, ''), substr(text_excerpt, 1, 300)
                from user_messages
                where {clauses}
                order by timestamp desc
                limit ?
                """,
                params,
            ),
            ("timestamp", "project", "excerpt"),
        )


if __name__ == "__main__":
    raise SystemExit(main())
