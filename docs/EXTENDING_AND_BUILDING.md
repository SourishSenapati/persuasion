# Building & Extending Persuasion, Sales & Growth Forge

This guide covers everything developers, researchers, and organizations need to rebuild the offline corpus, extend the Antigravity plugin (`plugin_src/`), run automated checks, and remain compliant with [LICENSE](../LICENSE).

---

## 1. Repository Architecture

```text
persuasion/
├── LICENSE                       # Custom Tiered Commercial & Revocable Gratuitous License
├── README.md                     # Overview, install paths & pre-suit appeals notice
├── requirements.txt              # Optional GPU OCR & HTML/EPUB parsing dependencies
├── .agents/skills.json           # Workspace customization pointer -> plugin_src/skills
├── catalog/
│   └── manifest.json             # Curated 106-book OpenStax / Gutenberg / pre-1928 IA catalog
├── docs/
│   ├── EXTENDING_AND_BUILDING.md # This builder guide
│   └── HIGH_CONVERSION_OUTREACH_AND_PERSUASION_PLAYBOOK.md
├── plugin_src/                   # Validated Antigravity plugin root (`persuasion-growth-forge`)
│   ├── plugin.json               # Plugin manifest (v1.1.0 schema)
│   ├── LICENSE                   # Synchronized license copy shipped inside installed plugins
│   ├── README.md                 # Plugin capability summary
│   ├── assets/logo.svg           # Plugin badge
│   ├── rules/AGENTS.md           # Always-on honesty & verification guardrails
│   ├── agents/                   # 5 specialist subagent definitions (*.md)
│   └── skills/                   # 10 skill directories (SKILL.md + references/ + scripts/)
├── scripts/                      # Corpus discovery, harvester, CUDA OCR, indexer & plugin sync
│   ├── discover_catalog.py
│   ├── harvest_books.py
│   ├── gpu_ocr_pipeline.py
│   ├── polish_low_conf_books.py
│   ├── build_corpus_index.py
│   ├── query_corpus.py
│   └── sync_plugin.py
└── tests/
    └── test_forge_pipeline.py    # Zero-dependency stdlib unittest suite
```

Generated locally (excluded by `.gitignore`): `raw_books/`, `ocr_text/`, `index/corpus.db`, `catalog/*_ledger.json`.

---

## 2. Environment Setup & Portability

- **Minimal Plugin / Search Runtime:** Python `3.10+` standard library only (`unittest`, `sqlite3`, `json`, `argparse`, `statistics`). Both `scripts/query_corpus.py` and `plugin_src/skills/offline-book-ocr-library/scripts/search_vault.py` run with zero third-party dependencies once `index/corpus.db` exists.
- **Full Book Harvest & GPU OCR Runtime:** Install optional dependencies before running `harvest_books.py` or `gpu_ocr_pipeline.py`:
  ```bash
  pip install -r requirements.txt
  ```
- **`BOOK_FORGE_ROOT` Override:** All scripts default to the repository root automatically and honor the `BOOK_FORGE_ROOT` environment variable when invoked from an external working directory or global plugin path:
  ```bash
  export BOOK_FORGE_ROOT=/path/to/persuasion   # PowerShell: $env:BOOK_FORGE_ROOT = "D:\path\to\persuasion"
  ```

---

## 3. Adding or Modifying Skills & Subagents

1. **Follow Size & Schema Caps:** Keep `plugin_src/rules/AGENTS.md` and every `SKILL.md` under `24 KB`; put long playbooks, templates, and worked formulas inside `plugin_src/skills/<skill-name>/references/`.
2. **Preserve Agent Tool Compatibility:** Keep `SKILL.md` frontmatter minimal (`name`, `description`) so the skills load cleanly in Antigravity, Claude Code, Cursor, Gemini CLI, and Codex. Keep relative script links portable (`scripts/search_vault.py` or `scripts/query_corpus.py`).
3. **Register New Subagents Cleanly:** Add any specialist subagent under `plugin_src/agents/<agent-name>.md` and document its routing trigger cleanly.
4. **Validate Strictly Before Packaging or Committing:**
   ```bash
   python -m unittest discover -s tests -v
   agy plugin validate --strict ./plugin_src
   ```
5. **Sync Locally for Antigravity Testing:**
   ```bash
   python scripts/sync_plugin.py
   agy plugin validate --strict "$HOME/.gemini/config/plugins/persuasion-growth-forge"
   ```

---

## 4. Extending the Offline Corpus Pipeline

1. **Add Local User-Owned Books (PDF / EPUB / TXT):**
   ```bash
   python scripts/harvest_books.py --local-dir /path/to/books --local-category persuasion
   python -u scripts/gpu_ocr_pipeline.py --ocr-mode auto --workers 2 --dpi 145
   python scripts/build_corpus_index.py
   ```
2. **VRAM & Thread Guidelines:** `--workers 2` with `max_edge=1800` keeps CUDA EasyOCR memory consumption around `2.1-2.6 GB` on 6 GB laptop GPUs. Increase `--dpi` (e.g., `--dpi 195`) only on flagged low-confidence scans via `polish_low_conf_books.py`.
3. **Copyright & Jurisdictional Responsibility (`LICENSE Article 5`):** Do not commit copyrighted PDFs, full OCR dumps, or scraped paywalled articles into pull requests or public forks. External public-domain cutoff dates vary by country; verify public-domain or open-license status under your local law before fetching or indexing additional works.

---

## 5. Commercial, Derivative & Attribution Compliance

- Keep [LICENSE](../LICENSE) intact inside both the repository root and `plugin_src/LICENSE`.
- Review `Article 2` (Revenue Tiers: Free `<= USD $1M` subject to pause notice, `USD $69` one-time `> $1M-$250M`, `USD $499` one-time `> $250M`), `Article 3(e)-(g)` (anti-reverse-engineering, anti-distillation, anti-cloning restrictions), and `Article 10` (appeals & IP takedown notice process) before redistributing forks or embedding plugin skills inside commercial agent platforms.
