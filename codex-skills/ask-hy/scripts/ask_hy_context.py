#!/usr/bin/env python3
"""Print compact HY working-style context from the optional local SQLite DB."""

from __future__ import annotations

import argparse
import os
import re
import sqlite3
from pathlib import Path


DEFAULT_DB = Path.home() / ".hy-style" / "working-style.sqlite"


def db_path() -> Path:
    env = os.environ.get("HY_STYLE_DB")
    return Path(env).expanduser() if env else DEFAULT_DB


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
        print("| " + " | ".join(str(cell) if cell is not None else "" for cell in row) + " |")
    print()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", default="", help="Current user request.")
    parser.add_argument("--limit", type=int, default=6)
    args = parser.parse_args()

    path = db_path()
    print("# HY Working-Style Context")
    print()
    if not path.exists():
        print(f"DB not found: `{path}`")
        print("Use the static `references/hy-working-style.md` profile.")
        return 0

    conn = sqlite3.connect(path)
    try:
        print(f"DB: `{path}`")
        print()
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
            like_clauses = " OR ".join(["lower(text_excerpt) like ?" for _ in terms])
            params = tuple(f"%{term}%" for term in terms) + (args.limit,)
            print_table(
                "Relevant Redacted Excerpts",
                rows(
                    conn,
                    f"""
                    select timestamp, coalesce(project, ''), text_excerpt
                    from user_messages
                    where {like_clauses}
                    order by timestamp desc
                    limit ?
                    """,
                    params,
                ),
                ("timestamp", "project", "excerpt"),
            )
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
