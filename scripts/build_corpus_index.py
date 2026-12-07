"""Build an offline SQLite FTS5 full-text search index over all OCR'd and extracted books."""

from __future__ import annotations

import argparse
import json
import os
import sqlite3
import time
from pathlib import Path


DEFAULT_ROOT = Path(os.environ.get("BOOK_FORGE_ROOT", Path(__file__).resolve().parents[1]))


def build_index(root_dir: Path) -> dict[str, int]:
    ckpt_dir = root_dir / "ocr_text" / "checkpoints"
    db_path = root_dir / "index" / "corpus.db"
    db_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_db = db_path.with_suffix(".db.tmp")
    if tmp_db.exists():
        tmp_db.unlink()

    conn = sqlite3.connect(tmp_db)
    conn.execute("PRAGMA journal_mode=OFF;")
    conn.execute("PRAGMA synchronous=OFF;")
    conn.executescript(
        """
        CREATE TABLE books (
            book_id TEXT PRIMARY KEY,
            category TEXT NOT NULL,
            source TEXT NOT NULL,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            year TEXT NOT NULL,
            license TEXT NOT NULL,
            source_url TEXT NOT NULL,
            local_path TEXT NOT NULL,
            markdown_path TEXT NOT NULL,
            total_pages INTEGER NOT NULL,
            gpu_ocr_pages INTEGER NOT NULL,
            mean_conf REAL NOT NULL
        );

        CREATE TABLE pages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id TEXT NOT NULL,
            page_num INTEGER NOT NULL,
            engine TEXT NOT NULL,
            conf REAL NOT NULL,
            needs_audit INTEGER NOT NULL,
            text TEXT NOT NULL,
            FOREIGN KEY(book_id) REFERENCES books(book_id)
        );

        CREATE INDEX idx_pages_book_page ON pages(book_id, page_num);

        CREATE VIRTUAL TABLE pages_fts USING fts5(
            book_id,
            category,
            title,
            author,
            page_num UNINDEXED,
            text,
            tokenize='porter unicode61'
        );
        """
    )

    book_count = 0
    page_count = 0
    gpu_page_count = 0

    for ckpt in sorted(ckpt_dir.glob("*.json")):
        data = json.loads(ckpt.read_text(encoding="utf-8"))
        book_id = data["book_id"]
        category = str(data.get("category", "general"))
        title = str(data.get("title", book_id))
        author = str(data.get("author", "Unknown"))
        conn.execute(
            """
            INSERT INTO books (
                book_id, category, source, title, author, year, license,
                source_url, local_path, markdown_path, total_pages, gpu_ocr_pages, mean_conf
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                book_id,
                category,
                str(data.get("source", "")),
                title,
                author,
                str(data.get("year", "")),
                str(data.get("license", "")),
                str(data.get("source_url", "")),
                str(data.get("local_path", "")),
                str(data.get("markdown_path", "")),
                int(data.get("processed_pages", len(data.get("pages", [])))),
                int(data.get("gpu_ocr_pages", 0)),
                float(data.get("mean_conf", 1.0)),
            ),
        )
        book_count += 1
        gpu_page_count += int(data.get("gpu_ocr_pages", 0))

        page_rows = []
        fts_rows = []
        for p in data.get("pages", []):
            txt = str(p.get("text", "")).strip()
            if not txt:
                continue
            pnum = int(p.get("page_num", 0))
            page_rows.append((
                book_id,
                pnum,
                str(p.get("engine", "")),
                float(p.get("conf", 1.0)),
                1 if p.get("needs_audit") else 0,
                txt,
            ))
            fts_rows.append((book_id, category, title, author, pnum, txt))
            page_count += 1

        conn.executemany(
            "INSERT INTO pages (book_id, page_num, engine, conf, needs_audit, text) VALUES (?, ?, ?, ?, ?, ?)",
            page_rows,
        )
        conn.executemany(
            "INSERT INTO pages_fts (book_id, category, title, author, page_num, text) VALUES (?, ?, ?, ?, ?, ?)",
            fts_rows,
        )

    conn.commit()
    conn.close()
    os.replace(tmp_db, db_path)
    return {
        "books_indexed": book_count,
        "pages_indexed": page_count,
        "gpu_ocr_pages": gpu_page_count,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Build SQLite FTS5 corpus index")
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    args = parser.parse_args()
    t0 = time.time()
    stats = build_index(args.root)
    stats["elapsed_sec"] = round(time.time() - t0, 2)
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
