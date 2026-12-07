"""Offline SQLite FTS5 query CLI for searching the OCR'd persuasion, sales, marketing, startup & romance book corpus."""

from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
from pathlib import Path
from typing import Any


DEFAULT_ROOT = Path(os.environ.get("BOOK_FORGE_ROOT", Path(__file__).resolve().parents[1]))
DEFAULT_DB = DEFAULT_ROOT / "index" / "corpus.db"


def sanitize_fts_query(raw: str) -> str:
    """Safely quote hyphenated or punctuated terms so FTS5 never treats '-' as column negation."""
    tokens = raw.strip().split()
    cleaned: list[str] = []
    for tok in tokens:
        if tok in {"AND", "OR", "NOT"}:
            cleaned.append(tok)
        elif tok.startswith('"') and tok.endswith('"'):
            cleaned.append(tok)
        elif re.fullmatch(r"[A-Za-z0-9_*]+", tok):
            cleaned.append(tok)
        else:
            sub = re.sub(r"[^A-Za-z0-9_ ]+", " ", tok).strip()
            if sub:
                cleaned.append(f'"{sub}"')
    return " ".join(cleaned) or '""'


def search_corpus(
    db_path: Path,
    query: str,
    category: str | None = None,
    book_id: str | None = None,
    limit: int = 10,
) -> list[dict[str, Any]]:
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row

    where_clauses = ["pages_fts MATCH ?"]
    params: list[Any] = [sanitize_fts_query(query)]
    if category:
        where_clauses.append("pages_fts.category = ?")
        params.append(category)
    if book_id:
        where_clauses.append("pages_fts.book_id = ?")
        params.append(book_id)
    params.append(limit)

    sql = f"""
        SELECT
            pages_fts.book_id,
            pages_fts.category,
            pages_fts.title,
            pages_fts.author,
            pages_fts.page_num,
            b.year,
            b.license,
            b.mean_conf,
            snippet(pages_fts, 5, '[[', ']]', ' ... ', 36) AS snippet,
            bm25(pages_fts, 0.5, 0.5, 1.5, 1.0, 2.0) AS rank
        FROM pages_fts
        JOIN books b ON b.book_id = pages_fts.book_id
        WHERE {' AND '.join(where_clauses)}
        ORDER BY rank
        LIMIT ?
    """
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def list_books(db_path: Path, category: str | None = None) -> list[dict[str, Any]]:
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    if category:
        rows = conn.execute(
            "SELECT book_id, category, title, author, year, total_pages, gpu_ocr_pages, mean_conf FROM books WHERE category = ? ORDER BY title",
            (category,),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT book_id, category, title, author, year, total_pages, gpu_ocr_pages, mean_conf FROM books ORDER BY category, title"
        ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def main() -> None:
    parser = argparse.ArgumentParser(description="Search offline Book Intelligence Forge SQLite FTS5 corpus")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--q", default=None, help="FTS5 search query (e.g. 'objection AND price' or 'headline test')")
    parser.add_argument("--category", default=None, choices=["sales", "marketing", "persuasion", "startup", "romance", "local"])
    parser.add_argument("--book", default=None)
    parser.add_argument("--limit", type=int, default=8)
    parser.add_argument("--list-books", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    if not args.db.exists():
        raise SystemExit(f"Corpus DB not found: {args.db}")

    if args.list_books:
        books = list_books(args.db, args.category)
        if args.json:
            print(json.dumps(books, indent=2, ensure_ascii=False))
        else:
            for b in books:
                print(f"[{b['category']}] {b['book_id']} | {b['title']} ({b['year']}) | pages={b['total_pages']} gpu={b['gpu_ocr_pages']} conf={b['mean_conf']}")
        return

    if not args.q:
        raise SystemExit("Provide --q <query> or --list-books")

    hits = search_corpus(args.db, args.q, category=args.category, book_id=args.book, limit=args.limit)
    if args.json:
        print(json.dumps(hits, indent=2, ensure_ascii=False))
    else:
        for i, h in enumerate(hits, 1):
            print(f"{i}. [{h['category']}] {h['title']} ({h['author']}, {h['year']}) — Page {h['page_num']} [conf={h['mean_conf']}]")
            print(f"   {h['snippet']}\n")


if __name__ == "__main__":
    main()
