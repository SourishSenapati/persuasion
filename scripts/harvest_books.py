"""Concurrent, resumable legal book downloader for Book Intelligence Forge.

Reads catalog/manifest.json (Project Gutenberg, Internet Archive PD <=1927, OpenStax CC-BY),
downloads verified files into raw_books/<category>/, validates file magic/size, and writes
catalog/download_ledger.json. Also supports registering user-supplied local books.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


ROOT = Path(os.environ.get("BOOK_FORGE_ROOT", Path(__file__).resolve().parents[1]))
HEADERS = {"User-Agent": "BookIntelligenceForge/1.0 (Legal PD/Open-Access Research Downloader)"}


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()[:16]


def validate_downloaded_file(path: Path, expected_fmt: str) -> tuple[bool, str]:
    if not path.exists():
        return False, "missing"
    sz = path.stat().st_size
    if sz < 2048:
        return False, f"too_small ({sz} B)"
    head = path.read_bytes()[:16]
    if expected_fmt == "pdf" and not head.startswith(b"%PDF"):
        return False, f"invalid_pdf_header ({head[:8]!r})"
    if expected_fmt == "txt":
        sample = path.read_text(encoding="utf-8", errors="replace")[:500].lower()
        if "<html" in sample and "project gutenberg" not in sample:
            return False, "unexpected_html_response"
    return True, "ok"


def download_one(book: dict[str, Any], raw_dir: Path, max_retries: int = 3) -> dict[str, Any]:
    cat = book["category"]
    ext = book.get("format", "pdf")
    dest = raw_dir / cat / f"{book['book_id']}.{ext}"
    dest.parent.mkdir(parents=True, exist_ok=True)

    ok_existing, _ = validate_downloaded_file(dest, ext)
    if ok_existing:
        return {
            **book,
            "local_path": str(dest),
            "downloaded_bytes": dest.stat().st_size,
            "sha256": file_sha256(dest),
            "download_status": "cached",
        }

    url = book["download_url"]
    tmp = dest.with_suffix(dest.suffix + ".part")
    last_err = ""
    for attempt in range(1, max_retries + 1):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=90) as resp:
                with tmp.open("wb") as out:
                    while True:
                        buf = resp.read(256 * 1024)
                        if not buf:
                            break
                        out.write(buf)
            os.replace(tmp, dest)
            valid, reason = validate_downloaded_file(dest, ext)
            if valid:
                return {
                    **book,
                    "local_path": str(dest),
                    "downloaded_bytes": dest.stat().st_size,
                    "sha256": file_sha256(dest),
                    "download_status": "downloaded",
                }
            last_err = reason
            dest.unlink(missing_ok=True)
        except urllib.error.HTTPError as e:
            last_err = f"HTTP {e.code}"
            tmp.unlink(missing_ok=True)
            if e.code in (401, 403, 404, 410):
                break
        except Exception as e:
            last_err = f"{type(e).__name__}: {e}"
            tmp.unlink(missing_ok=True)
        time.sleep(1.5 * attempt)

    return {
        **book,
        "local_path": None,
        "downloaded_bytes": 0,
        "sha256": None,
        "download_status": "failed",
        "download_error": last_err,
    }


def scan_local_folder(local_dir: Path, category: str = "local") -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    if not local_dir.exists():
        return entries
    for p in sorted(local_dir.rglob("*")):
        if not p.is_file():
            continue
        ext = p.suffix.lower().lstrip(".")
        if ext not in {"pdf", "epub", "txt", "md"}:
            continue
        bid = f"local_{p.stem.lower().replace(' ', '_')[:42]}"
        entries.append({
            "book_id": bid,
            "category": category,
            "source": "user_local",
            "identifier": p.name,
            "title": p.stem.replace("_", " "),
            "author": "User Library",
            "year": "Local",
            "license": "User Owned / Local",
            "format": ext,
            "ocr_mode": "auto" if ext == "pdf" else ext,
            "size_bytes": p.stat().st_size,
            "source_url": str(p),
            "download_url": str(p),
            "local_path": str(p),
            "downloaded_bytes": p.stat().st_size,
            "sha256": file_sha256(p),
            "download_status": "local_ready",
        })
    return entries


def main() -> None:
    parser = argparse.ArgumentParser(description="Download verified public-domain/open-access books")
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--local-dir", type=Path, default=None, help="Optional local folder of user-owned books")
    parser.add_argument("--local-category", default="sales")
    args = parser.parse_args()

    manifest_path = args.root / "catalog" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    books = manifest.get("books", [])
    raw_dir = args.root / "raw_books"
    raw_dir.mkdir(parents=True, exist_ok=True)

    t0 = time.time()
    results: list[dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = {pool.submit(download_one, b, raw_dir): b for b in books}
        for fut in concurrent.futures.as_completed(futs):
            res = fut.result()
            results.append(res)
            st = res["download_status"]
            mb = res["downloaded_bytes"] / (1024 * 1024)
            if st == "failed":
                print(f"[FAIL] {res['book_id']} -> {res.get('download_error')}")
            else:
                print(f"[{st.upper()}] [{res['category']}] {res['book_id']} ({mb:.2f} MB)")

    if args.local_dir:
        results.extend(scan_local_folder(args.local_dir, args.local_category))

    results.sort(key=lambda x: (x.get("category", ""), x.get("book_id", "")))
    ok_books = [r for r in results if r["download_status"] in {"downloaded", "cached", "local_ready"}]
    failed_books = [r for r in results if r["download_status"] == "failed"]

    by_cat: dict[str, int] = {}
    for r in ok_books:
        by_cat[r["category"]] = by_cat.get(r["category"], 0) + 1

    ledger = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "total_attempted": len(results),
        "total_ready": len(ok_books),
        "total_failed": len(failed_books),
        "total_bytes": sum(r["downloaded_bytes"] for r in ok_books),
        "ready_by_category": by_cat,
        "elapsed_sec": round(time.time() - t0, 2),
        "books": ok_books,
        "failed": failed_books,
    }
    ledger_path = args.root / "catalog" / "download_ledger.json"
    tmp = ledger_path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(ledger, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, ledger_path)
    print(
        f"\nDownload complete: {len(ok_books)}/{len(results)} ready "
        f"({ledger['total_bytes'] / (1024 * 1024):.1f} MB) in {ledger['elapsed_sec']}s | By cat: {by_cat}"
    )


if __name__ == "__main__":
    main()
