"""Self-contained offline SQLite FTS5 search CLI bundled with persuasion-growth-forge."""

from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
from pathlib import Path
from typing import Any


def resolve_db_path(explicit_db: Path | None = None) -> Path:
    if explicit_db and explicit_db.exists():
        return explicit_db
    candidates = []
    if os.environ.get("BOOK_FORGE_ROOT"):
        candidates.append(Path(os.environ["BOOK_FORGE_ROOT"]) / "index" / "corpus.db")
    # Repo-relative check (if running inside cloned book_intelligence_forge repo)
    here = Path(__file__).resolve()
    if len(here.parents) >= 5:
        candidates.append(here.parents[4] / "index" / "corpus.db")
    candidates.append(Path.cwd() / "index" / "corpus.db")
    candidates.append(Path.cwd() / "persuasion" / "index" / "corpus.db")
    candidates.append(Path.cwd() / "book_intelligence_forge" / "index" / "corpus.db")
    candidates.append(Path.home() / "persuasion" / "index" / "corpus.db")
    candidates.append(Path.home() / "book_intelligence_forge" / "index" / "corpus.db")

    for cand in candidates:
        if cand.exists():
            return cand
    searched = "\n  - ".join(str(c) for c in candidates)
    raise SystemExit(
        "Corpus SQLite DB (index/corpus.db) not found. Checked:\n"
        f"  - {searched}\n"
        "Set BOOK_FORGE_ROOT or build the offline index by running:\n"
        "  python scripts/harvest_books.py && python scripts/gpu_ocr_pipeline.py && python scripts/build_corpus_index.py"
    )


def sanitize_fts_query(raw: str) -> str:
    """Quote hyphenated or punctuated terms so FTS5 never treats '-' as column negation."""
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
    limit: int = 8,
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


def main() -> None:
    parser = argparse.ArgumentParser(description="Search offline Book Intelligence Forge SQLite FTS5 corpus")
    parser.add_argument("--db", type=Path, default=None)
    parser.add_argument("--q", default=None)
    parser.add_argument("--category", default=None, choices=["sales", "marketing", "persuasion", "startup", "romance", "local"])
    parser.add_argument("--book", default=None)
    parser.add_argument("--limit", type=int, default=8)
    parser.add_argument("--list-books", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    db_path = resolve_db_path(args.db)
    if args.list_books:
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        q = "SELECT book_id, category, title, author, year, total_pages, gpu_ocr_pages, mean_conf FROM books"
        rows = conn.execute(q + (" WHERE category = ? ORDER BY title" if args.category else " ORDER BY category, title"), (args.category,) if args.category else ()).fetchall()
        conn.close()
        books = [dict(r) for r in rows]
        if args.json:
            print(json.dumps(books, indent=2, ensure_ascii=False))
        else:
            for b in books:
                print(f"[{b['category']}] {b['book_id']} | {b['title']} ({b['year']}) | pages={b['total_pages']} gpu={b['gpu_ocr_pages']} conf={b['mean_conf']}")
        return

    if not args.q:
        raise SystemExit("Provide --q <query> or --list-books")

    hits = search_corpus(db_path, args.q, category=args.category, book_id=args.book, limit=args.limit)
    if args.json:
        print(json.dumps(hits, indent=2, ensure_ascii=False))
    else:
        for i, h in enumerate(hits, 1):
            print(f"{i}. [{h['category']}] {h['title']} ({h['author']}, {h['year']}) — Page {h['page_num']} [conf={h['mean_conf']}]")
            print(f"   {h['snippet']}\n")


if __name__ == "__main__":
    main()
