---
name: offline-book-ocr-library
description: >-
  Offline RTX 4050 GPU OCR ingestion, SQLite FTS5 indexing, Boolean query
  syntax, and low-confidence visual audit workflow for Book Intelligence Forge.
  Use when adding local PDF/EPUB/TXT books, running offline EasyOCR CUDA passes,
  re-indexing corpus.db, or retrieving page-verified citations.
---

# Offline RTX GPU Book OCR & SQLite FTS5 Vault

Use this skill whenever ingesting new user-owned PDF/EPUB/TXT books, running offline GPU OCR, auditing flagged scans, or retrieving exact page-level citations from `index/corpus.db`.

## 1. Environment & Key Paths
- **Python Runtime (Python 3.10+ with PyMuPDF + EasyOCR + RapidOCR):** `python` (`pip install -r requirements.txt`; set `BOOK_FORGE_ROOT` if running from outside the repository directory)
- **Core Scripts:** `scripts/` (`$BOOK_FORGE_ROOT/scripts/`):
  - `discover_catalog.py` — OpenStax / Project Gutenberg / pre-1928 IA discovery
  - `harvest_books.py` — Concurrent downloader + `--local-dir` user library registrar
  - `gpu_ocr_pipeline.py` — Multi-worker offline EasyOCR CUDA + PyMuPDF + EPUB/TXT extractor (`--workers 2`, `max_edge=1800px` keeps VRAM safe around ~2.1–2.6 GB on 6 GB laptop GPUs)
  - `polish_low_conf_books.py` — Optional 195-DPI RapidOCR upgrade for books below confidence threshold
  - `build_corpus_index.py` — Rebuilds SQLite FTS5 DB (`index/corpus.db`)
  - `query_corpus.py` — Sub-10ms BM25 offline search CLI
- **Audit Contact Sheets:** `ocr_text/audit_sheets/*_audit.png`
- **Confidence Ledger:** `catalog/ocr_ledger.json`

---

## 2. Standard Ingestion SOP (Adding Local Owned Books)

1. **Register local PDFs/EPUBs/TXTs** without altering existing downloaded books:
   ```bash
   python scripts/harvest_books.py --local-dir "/path/to/my_books" --local-category sales
   ```
2. **Run Offline GPU OCR** (`--workers 2` keeps 6 GB laptop GPUs around ~2.1–2.6 GB VRAM, avoiding paging; `--dpi 145` with `1800 px` max-edge clamp):
   ```bash
   python -u scripts/gpu_ocr_pipeline.py --ocr-mode auto --workers 2 --dpi 145
   ```
   - Use `--override-ocr-mode --ocr-mode force_all` when forcing fresh GPU OCR over noisy embedded text layers.
3. **Rebuild the FTS5 Search Index:**
   ```bash
   python scripts/build_corpus_index.py
   ```
4. **Verify Quality Ledger & Audit Sheets:** Check `ocr_ledger.json` for `mean_conf < 0.75` or high `flagged_pages_count`, and inspect generated `*_audit.png` 2x2 grids directly.

---

## 3. Offline FTS5 Search Syntax & Wrapper Usage

Use the bundled self-contained wrapper (`scripts/search_vault.py`), which auto-resolves `index/corpus.db` via `--db`, `BOOK_FORGE_ROOT`, or repo-relative paths:
```bash
python skills/offline-book-ocr-library/scripts/search_vault.py --q "objection AND price" --category sales --limit 8
```
(When invoking from a cloned repository root without `persuasion-growth-forge` installed globally, you may also run `python scripts/query_corpus.py --q "..."`.)
- **Supported Operators:** `AND`, `OR`, `NOT`, quoted phrases (`"customer lifetime value"`), prefix matching (`persua*`), `--category <sales|marketing|persuasion|startup|romance|local>`, `--book <book_id>`, `--list-books`, and `--json`.
- **Hyphen Safety:** `sanitize_fts_query()` automatically wraps hyphenated terms (e.g., `break-even`, `follow-up`) so SQLite FTS5 never treats `-` as column negation.
