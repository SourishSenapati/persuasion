# Persuasion, Sales & Growth Forge (`persuasion-growth-forge`)

An open-source Antigravity plugin, skill suite, subagent roster, and offline RTX GPU OCR book intelligence pipeline across **Sales**, **Marketing**, **Persuasion & Rhetoric**, **Startups**, **Cold Outreach**, and **Romance / Emotional Resonance**.

## What Is Included

- **Antigravity Plugin (`plugin_src/`):**
  - **10 Specialized Skills (`plugin_src/skills/`):**
    1. `cold-outreach-reply-engine` — Who+Why subjects, recipient-work-first openings, 10-point audit rubric, before/after transformations, follow-up trees.
    2. `sales-closing-playbook` — Hawkins 12-step pipeline, Kitson 6-stage buyer psychology, Whitehead buyer temperaments, discovery & closing decision trees.
    3. `sales-objection-handling` — Genuine vs excuse vs price-probe triage + 8-scenario verbatim rebuttal playbook.
    4. `marketing-scientific-copy` — Hopkins *Scientific Advertising* rules, Hotchkiss News vs Story headlines, 3-tier skim landing-page architecture, keyed split tests.
    5. `marketing-stp-and-unit-economics` — OpenStax STP framework + Python-verified CLV, channel-level CAC, payback, break-even, and A/B sample sizing.
    6. `persuasion-rhetoric-influence` — Scott Deliberation vs Suggestion selector, Aristotle Ethos/Pathos/Logos, Lippmann frame alignment, Esenwein/Carnegie cadence.
    7. `persuasion-rebuttal-and-fallacy-defense` — Schopenhauer defensive dialectic counter-moves (*Extension*, *Homonymy*, *Diversion*, *False Auxiliary Premise*, *Counter-Instance*).
    8. `startup-venture-execution` — Frank Knight Risk vs Uncertainty matrix, non-leading discovery scripts, burn/runway/pivot tree, Emerson 12 Efficiency Principles.
    9. `romance-emotional-resonance` — Stendhal 7-stage calibration, Ovid timing, Austen dignity/repair, message rewrites, and dual-layer scene tension craft.
    10. `offline-book-ocr-library` — Offline GPU OCR ingestion (`EasyOCR` CUDA + `PyMuPDF`), SQLite FTS5 Boolean search (`search_vault.py`), and visual audit workflow.
  - **5 Specialist Subagents (`plugin_src/agents/`):** `cold-outreach-specialist`, `sales-objection-closer`, `growth-marketing-analyst`, `conversion-strategist`, `corpus-librarian`.
  - **Always-On Guardrails (`plugin_src/rules/AGENTS.md`):** Zero fabricated social proof/stats, corpus verification discipline, zero emojis/hype.
- **Offline Book Harvester, GPU OCR & FTS5 Pipeline (`scripts/`, `catalog/manifest.json`):**
  - Curated manifest of **106 legal public-domain (`<= 1927` Internet Archive + Project Gutenberg) and CC-BY 4.0 (OpenStax) books**.
  - Multi-worker CUDA OCR (`gpu_ocr_pipeline.py`), low-conf upgrader (`polish_low_conf_books.py`), SQLite FTS5 indexer (`build_corpus_index.py`), and sub-10ms BM25 search CLI (`query_corpus.py`).

---

## Ways Anyone Can Install & Use This Repo

### 1. Install the Combined Plugin Directly from GitHub (Recommended)
```bash
agy plugin install https://github.com/SourishSenapati/persuasion/tree/main/plugin_src
```
Or from a local clone:
```bash
git clone https://github.com/SourishSenapati/persuasion.git
agy plugin validate --strict ./persuasion/plugin_src
agy plugin install ./persuasion/plugin_src
```

### 2. Use as Automatic Workspace Customizations (Clone & Open)
This repository ships `.agents/skills.json` pointing to `plugin_src/skills`. Cloning and opening the repository automatically exposes all 10 skills as workspace customizations without extra configuration.

### 3. Install Individual Standalone Skills (Any Agent Tool)
Every folder under `plugin_src/skills/<skill-name>/` follows the open `SKILL.md` standard (works in Antigravity, Claude Code, Cursor, Gemini CLI, and Codex). Copy only the skill(s) you need into `.agents/skills/` (project-scoped) or `~/.gemini/config/skills/` (global).

---

## Rebuilding the Offline 106-Book GPU OCR & FTS5 Corpus Locally

Raw downloaded PDFs (`~1.36 GB`) and `index/corpus.db` are excluded via `.gitignore` (keeping the GitHub repository lightweight and under GitHub's 100 MB per-file limit). To rebuild the full local offline search database on your own machine:

```bash
pip install -r requirements.txt
python scripts/harvest_books.py --workers 6
python scripts/gpu_ocr_pipeline.py --ocr-mode auto --workers 2 --dpi 145
python scripts/build_corpus_index.py
```

Add personal owned PDFs/EPUBs/TXTs via:
```bash
python scripts/harvest_books.py --local-dir /path/to/your/books --local-category sales
python scripts/gpu_ocr_pipeline.py --ocr-mode auto --workers 2
python scripts/build_corpus_index.py
```

Query anytime offline:
```bash
python plugin_src/skills/offline-book-ocr-library/scripts/search_vault.py --q "objection AND price" --category sales --limit 5
```

## Building & Extending

Contributors and downstream builders can add new skills, subagents, OpenStax/public-domain books, or custom scoring/OCR stages by following [docs/EXTENDING_AND_BUILDING.md](docs/EXTENDING_AND_BUILDING.md) and running the stdlib test suite (`python -m unittest discover -s tests -v`) plus strict Antigravity validation (`agy plugin validate --strict ./plugin_src`).

---

## License

Code, plugin manifests, skills, subagents, distilled references, and documentation in this repository are licensed under Sourish Senapati's **[Custom Tiered Commercial & Revocable Gratuitous License](LICENSE)** (`Proprietary`):

- **Individuals, Academics, Non-Profits & Entities <= USD $1,000,000 Annual Revenue (Tier A):** **Free (`USD $0.00`)** — revocable and subject to Licensor's unilateral right to pause, suspend, or withdraw the gratuitous tier at any time upon repository notice.
- **Corporations > USD $1,000,000 to $250,000,000 Consolidated Annual Revenue (Tier B):** **One-Time Fee of `USD $69.00`** prior to deployment (unaffected by any subsequent Tier A pause).
- **Corporations > USD $250,000,000 Consolidated Annual Revenue (Tier C):** **One-Time Fee of `USD $499.00`** prior to deployment (unaffected by any subsequent Tier A pause).
- **Anti-Reverse-Engineering & Anti-Distillation (`Article 3(e)-(g)`):** Reverse engineering, decompiling, AI model training/distillation, prompt scraping, and derivative commercial cloning are strictly prohibited.

Commercial licensing & payment confirmation: `sourishsenapati791@gmail.com`.

### Jurisdictional Public-Domain & CC-BY 4.0 Verification Notice
Underlying external Project Gutenberg, pre-1928 Internet Archive holdings, and OpenStax `CC-BY 4.0` texts fetched locally remain governed solely by their respective original public-domain or open-access licenses (`Article 5`). Copyright terms vary by jurisdiction (for example, US pre-1928 public domain vs. life-plus-70-years rules in the EU/UK/India). Each user is solely responsible for independently verifying copyright status under their local laws before downloading, indexing, hosting, or redistributing any external text.

### Appeals, Cure Safe Harbor & IP Takedown Process
`Article 10` of [LICENSE](LICENSE) establishes a mandatory pre-suit resolution channel before any legal claim may be filed:
- **Licensee & Revenue-Tier Appeals (`15`-business-day SLA):** Entities may appeal revenue classification, request a `14`-day good-faith fee cure window, or request a `15`-day Tier A pause wind-down grace period via `sourishsenapati791@gmail.com` (`LICENSE APPEAL - ...`).
- **IP / Copyright Takedown Safe Harbor (`5`-business-day SLA):** Rights-holders contesting any manifest reference or excerpt may submit an expedited removal/review notice (`IP / COPYRIGHT NOTICE & APPEAL - persuasion`) for prompt quarantine/removal.
- **Pre-Litigation Exhaustion (`30 + 30` days):** Mandatory `30`-day written Notice of Dispute + good-faith settlement window (followed by `30`-day non-binding mediation for commercial disputes) prior to court filing.
