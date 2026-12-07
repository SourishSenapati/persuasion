"""Legal Public-Domain & Open-Access Book Catalog Discovery for Book Intelligence Forge.

Sources (strictly legal, non-DRM, public domain <=1927 or CC-BY 4.0 open access):
  1. OpenStax official CMS API -> CC-BY 4.0 PDFs (Marketing, Entrepreneurship, Management, Org Behavior, Finance, Ethics)
  2. Project Gutenberg official catalog (pg_catalog.csv) -> clean UTF-8 TXT
  3. Internet Archive pre-1928 non-restricted texts -> scanned historical PDFs (processed via RTX GPU OCR)
"""

from __future__ import annotations

import csv
import json
import os
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


ROOT = Path(os.environ.get("BOOK_FORGE_ROOT", Path(__file__).resolve().parents[1]))
CATALOG_DIR = ROOT / "catalog"
CATALOG_DIR.mkdir(parents=True, exist_ok=True)
HEADERS = {"User-Agent": "BookIntelligenceForge/1.0 (Legal PD & CC-BY Research)"}

TITLE_DENYLIST = (
    "arithmetic", "brewing", "malting", "directory", "rifle", "cock robin",
    "commissioner of labor", "modern homes", "la guerre", "manchester",
    "augustine", "controversialist", "encyclopaedia", "catalogue",
    "catholic problems", "little lord fauntleroy", "court life in china",
    "cinderella", "damsel in distress", "2 b r 0 2 b", "flatland",
    "thuvia", "connecticut yankee", "ginger and pickles", "parnassus on wheels",
    "haunted bookshop", "richard dare", "new forces in old china",
    "american nation", "letters on chemistry", "the clouds", "menexenus",
    "hearts of controversy", "twelve caesars", "violists", "education of henry adams",
)


def http_get(url: str, timeout: int = 35) -> bytes:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def http_json(url: str, timeout: int = 25) -> Any:
    return json.loads(http_get(url, timeout=timeout).decode("utf-8", errors="replace"))


def slugify(text: str, max_len: int = 48) -> str:
    s = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    return s[:max_len].strip("_") or "book"


def is_clean_title(title: str) -> bool:
    tl = title.lower()
    return not any(bad in tl for bad in TITLE_DENYLIST)


# ---------------------------------------------------------------------------
# 1. OpenStax CC-BY 4.0 Business, Marketing & Entrepreneurship Textbooks
# ---------------------------------------------------------------------------
OPENSTAX_MAP: dict[str, str] = {
    "principles-marketing": "marketing",
    "entrepreneurship": "startup",
    "introduction-business-2e": "startup",
    "principles-management": "startup",
    "organizational-behavior": "persuasion",
    "business-ethics": "persuasion",
    "principles-finance-2e": "startup",
    "business-law-i-essentials-2e": "startup",
    "introductory-business-statistics-2e": "marketing",
}


def discover_openstax_books() -> list[dict[str, Any]]:
    discovered: list[dict[str, Any]] = []
    try:
        data = http_json("https://openstax.org/apps/cms/api/v2/pages/?type=books.Book&limit=120", timeout=25)
    except Exception as e:
        print(f"[OPENSTAX WARN] {e}")
        return discovered

    for item in data.get("items", []):
        meta = item.get("meta", {})
        slug = meta.get("slug", "")
        if slug not in OPENSTAX_MAP:
            continue
        detail_url = meta.get("detail_url", "")
        if not detail_url:
            continue
        try:
            detail = http_json(detail_url, timeout=20)
        except Exception:
            continue
        pdf_url = detail.get("low_resolution_pdf_url") or detail.get("pdf_url") or detail.get("high_resolution_pdf_url")
        if not pdf_url:
            continue
        title = item.get("title", slug)
        cat = OPENSTAX_MAP[slug]
        discovered.append({
            "book_id": f"openstax_{slugify(slug, 38)}",
            "category": cat,
            "source": "openstax",
            "identifier": slug,
            "title": f"OpenStax: {title}",
            "author": "OpenStax (Rice University)",
            "year": 2024,
            "license": "CC-BY 4.0 (OpenStax)",
            "format": "pdf",
            "ocr_mode": "auto",
            "size_bytes": 0,
            "source_url": f"https://openstax.org/details/books/{slug}",
            "download_url": pdf_url,
        })
        print(f"[OPENSTAX] [{cat}] {title}")
    return discovered


# ---------------------------------------------------------------------------
# 2. Project Gutenberg Public-Domain Catalog (verified IDs from pg_catalog.csv)
# ---------------------------------------------------------------------------
GUTENBERG_CURATED: list[tuple[int, str]] = [
    # Persuasion, Rhetoric, Strategy & Crowd Psychology
    (10731, "persuasion"),  # Schopenhauer - The Art of Controversy (38 Stratagems)
    (16317, "persuasion"),  # Esenwein & Dale Carnegie - The Art of Public Speaking
    (6333, "persuasion"),   # Public Speaking: Principles and Practice
    (1232, "persuasion"),   # Machiavelli - The Prince
    (132, "persuasion"),    # Sun Tzu - The Art of War
    (445, "persuasion"),    # Gustave Le Bon - The Crowd
    (6456, "persuasion"),   # Walter Lippmann - Public Opinion
    (636, "persuasion"),    # Charles Mackay - Extraordinary Popular Delusions Vol 1
    (713, "persuasion"),    # Charles Mackay - Extraordinary Popular Delusions Vol 2
    (1636, "persuasion"),   # Plato - Phaedrus (rhetoric & love)
    (5767, "persuasion"),   # FDR Fireside Chats (persuasive mass rhetoric)
    (6409, "persuasion"),   # How to Speak and Write Correctly
    (6763, "persuasion"),   # Aristotle - Poetics (narrative structure)
    # Sales, Business & Startups
    (8581, "sales"),        # P.T. Barnum - The Art of Money Getting
    (14589, "sales"),       # Certain Success
    (6435, "startup"),      # F.W. Taylor - The Principles of Scientific Management
    (148, "startup"),       # Benjamin Franklin - Autobiography
    (3300, "startup"),      # Adam Smith - The Wealth of Nations
    (14418, "startup"),     # Samuel Smiles - Thrift
    (935, "startup"),       # Samuel Smiles - Self-Help
    (154, "startup"),       # W.D. Howells - The Rise of Silas Lapham
    (453, "sales"),         # Edna Ferber - Emma McChesney and Co. (traveling saleswoman classic)
    # Romance, Courtship & Emotional Resonance
    (47677, "romance"),     # Ovid - Ars Amatoria (The Art of Love)
    (53720, "romance"),     # Stendhal - On Love
    (1342, "romance"),      # Jane Austen - Pride and Prejudice
    (105, "romance"),       # Jane Austen - Persuasion
    (158, "romance"),       # Jane Austen - Emma
    (161, "romance"),       # Jane Austen - Sense and Sensibility
    (121, "romance"),       # Jane Austen - Northanger Abbey
    (1260, "romance"),      # Charlotte Bronte - Jane Eyre
    (768, "romance"),       # Emily Bronte - Wuthering Heights
    (4276, "romance"),      # Elizabeth Gaskell - North and South
    (541, "romance"),       # Edith Wharton - The Age of Innocence
    (1399, "romance"),      # Leo Tolstoy - Anna Karenina
    (2413, "romance"),      # Gustave Flaubert - Madame Bovary
    (1608, "romance"),      # Alexandre Dumas - Camille
    (45, "romance"),        # L.M. Montgomery - Anne of Green Gables
    (27, "romance"),        # Thomas Hardy - Far from the Madding Crowd
    (122, "romance"),       # Thomas Hardy - The Return of the Native
    (95, "romance"),        # Anthony Hope - The Prisoner of Zenda
    (82, "romance"),        # Walter Scott - Ivanhoe
    (6798, "romance"),      # Friedrich Schiller - Aesthetical Essays
]


def discover_gutenberg_books() -> list[dict[str, Any]]:
    csv_cache = CATALOG_DIR / "pg_catalog.csv"
    if not csv_cache.exists():
        print("[PG] Downloading pg_catalog.csv...")
        csv_cache.write_bytes(http_get("https://www.gutenberg.org/cache/epub/feeds/pg_catalog.csv", timeout=60))

    rows_by_id: dict[int, dict[str, str]] = {}
    with csv_cache.open("r", encoding="utf-8", errors="replace", newline="") as f:
        for row in csv.DictReader(f):
            if row.get("Type") != "Text":
                continue
            langs = [x.strip() for x in (row.get("Language") or "").split(";")]
            if "en" not in langs:
                continue
            try:
                rows_by_id[int(row["Text#"])] = row
            except Exception:
                continue

    picked: list[dict[str, Any]] = []
    for gid, cat in GUTENBERG_CURATED:
        r = rows_by_id.get(gid)
        if not r:
            continue
        title = (r.get("Title") or "").replace("\r", " ").replace("\n", " ").strip()
        if not is_clean_title(title):
            continue
        author = (r.get("Authors") or "Unknown").replace("\r", " ").replace("\n", " ").strip()
        picked.append({
            "book_id": f"pg_{gid}_{slugify(title, 32)}",
            "category": cat,
            "source": "project_gutenberg",
            "identifier": str(gid),
            "title": title,
            "author": author,
            "year": "Public Domain",
            "license": "Public Domain (Project Gutenberg)",
            "format": "txt",
            "ocr_mode": "utf8_text",
            "size_bytes": 0,
            "source_url": f"https://www.gutenberg.org/ebooks/{gid}",
            "download_url": f"https://www.gutenberg.org/cache/epub/{gid}/pg{gid}.txt",
        })
        print(f"[PG] [{cat}] #{gid} | {title[:64]}")
    return picked


# ---------------------------------------------------------------------------
# 3. Internet Archive Public-Domain Scanned PDFs (for RTX GPU OCR)
# ---------------------------------------------------------------------------
IA_DIRECT_CURATED: list[tuple[str, str, int, str]] = [
    ("scientific-advertising-by-calude-hopkins", "marketing", 1923, "Scientific Advertising (Claude C. Hopkins)"),
    ("mylifeinadverti00unkngoog", "marketing", 1927, "My Life in Advertising (Claude C. Hopkins)"),
    ("influencingmenin00scotrich", "persuasion", 1911, "Influencing Men in Business (Walter Dill Scott)"),
    ("bwb_Y0-DVH-466", "marketing", 1924, "Advertising Copy (George Burton Hotchkiss)"),
    ("rhetoricaristot12sandgoog", "persuasion", 1908, "The Rhetoric of Aristotle"),
]

IA_QUERIES: list[tuple[str, str, int]] = [
    ("sales", 'title:("Fundamentals of Salesmanship" OR "The Selling Process" OR "Science and Art of Selling" OR "Art of Selling" OR "Principles of Salesmanship" OR "Practical Salesmanship" OR "Mail Order Organization" OR "Selling Policies" OR "The Mind of the Buyer" OR "Problems in Sales Management" OR "Psychology of Salesmanship" OR "Men Who Sell Things" OR "Letters That Make Good" OR "Training of a Salesman") AND date:[1895 TO 1927]', 18),
    ("marketing", 'title:("Psychology of Advertising" OR "Principles of Advertising" OR "Obvious Adams" OR "Advertising as a Business Force" OR "Modern Advertising" OR "Marketing Methods and Policies" OR "How to Write Advertisements That Sell" OR "Theory of Advertising" OR "Light and Color in Advertising" OR "Practical Publicity" OR "Marketing Problems") AND date:[1895 TO 1927]', 16),
    ("persuasion", 'title:("The Art of Public Speaking" OR "Public Opinion" OR "Elements of Rhetoric" OR "Philosophy of Rhetoric" OR "Manual of Composition and Rhetoric" OR "History of Oratory" OR "Argumentation and Debating") AND date:[1840 TO 1927]', 10),
    ("startup", 'title:("Risk, Uncertainty and Profit" OR "Twelve Principles of Efficiency" OR "Principles of Scientific Management" OR "My Life and Work" OR "The Empire of Business" OR "Theory of Business Enterprise" OR "Business Organization") AND date:[1895 TO 1927]', 9),
    ("romance", 'title:("Modern Art of Making Love" OR "Love, Courtship and Marriage" OR "Ananga-Ranga" OR "On Love") AND date:[1810 TO 1927]', 6),
]


def inspect_ia_item(ident: str, category: str, override_year: int | None = None, override_title: str | None = None) -> dict[str, Any] | None:
    try:
        meta = http_json(f"https://archive.org/metadata/{urllib.parse.quote(ident)}", timeout=20)
    except Exception:
        return None
    m_meta = meta.get("metadata", {})
    if str(m_meta.get("access-restricted-item", "")).lower() == "true":
        return None

    title = override_title or m_meta.get("title", ident)
    if isinstance(title, list):
        title = " ".join(str(x) for x in title)
    title = str(title).strip()
    if not is_clean_title(title):
        return None

    date_str = str(m_meta.get("date", ""))
    yr_m = re.search(r"\b(1[5-9]\d{2}|20\d{2})\b", date_str)
    year = int(yr_m.group(1)) if yr_m else override_year
    if year is None or year > 1927:
        return None

    pdf_candidates = []
    for f in meta.get("files", []):
        name = str(f.get("name", ""))
        fmt = str(f.get("format", "")).lower()
        if not name.lower().endswith(".pdf") or "encrypted" in name.lower():
            continue
        try:
            sz = int(f.get("size", 0))
        except Exception:
            sz = 0
        if sz <= 20_000 or sz > 60_000_000:
            continue
        priority = 0 if not name.endswith("_bw.pdf") else 1
        if "text pdf" in fmt:
            priority -= 1
        pdf_candidates.append((priority, sz, name))

    if not pdf_candidates:
        return None
    pdf_candidates.sort(key=lambda x: (x[0], x[1]))
    chosen_pdf = pdf_candidates[0][2]
    size_bytes = pdf_candidates[0][1]

    creator = m_meta.get("creator", "Unknown")
    if isinstance(creator, list):
        creator = "; ".join(str(c) for c in creator)

    return {
        "book_id": f"ia_{slugify(title, 34)}_{slugify(ident, 14)}",
        "category": category,
        "source": "internet_archive",
        "identifier": ident,
        "title": title,
        "author": str(creator).strip(),
        "year": year,
        "license": f"Public Domain (US pre-1928, published {year})",
        "format": "pdf",
        "ocr_mode": "force_scanned",
        "size_bytes": size_bytes,
        "source_url": f"https://archive.org/details/{ident}",
        "download_url": f"https://archive.org/download/{urllib.parse.quote(ident)}/{urllib.parse.quote(chosen_pdf)}",
    }


def discover_ia_books() -> list[dict[str, Any]]:
    discovered: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    seen_titles: set[str] = set()

    for ident, cat, yr, title_ov in IA_DIRECT_CURATED:
        item = inspect_ia_item(ident, cat, override_year=yr, override_title=title_ov)
        if item:
            norm_t = re.sub(r"[^a-z0-9]+", " ", item["title"].lower()).strip()[:44]
            seen_ids.add(ident)
            seen_titles.add(norm_t)
            discovered.append(item)
            print(f"[IA CURATED] [{cat}] {item['year']} | {item['title'][:58]} ({item['size_bytes'] // 1024} KB)")

    for category, raw_q, max_picks in IA_QUERIES:
        full_q = f"({raw_q}) AND mediatype:texts AND -access-restricted-item:true AND language:(eng OR English)"
        params = urllib.parse.urlencode({
            "q": full_q,
            "fl[]": ["identifier", "title", "date", "downloads"],
            "sort[]": "downloads desc",
            "rows": max_picks * 3,
            "output": "json",
        }, doseq=True)
        try:
            data = http_json(f"https://archive.org/advancedsearch.php?{params}", timeout=25)
            docs = data.get("response", {}).get("docs", [])
        except Exception as e:
            print(f"[IA WARN] {category}: {e}")
            continue

        picked = 0
        for d in docs:
            if picked >= max_picks:
                break
            ident = str(d.get("identifier", "")).strip()
            if not ident or ident in seen_ids:
                continue
            if ident.startswith("in.ernet.dli.") and not d.get("date"):
                continue
            item = inspect_ia_item(ident, category)
            if not item:
                continue
            norm_t = re.sub(r"[^a-z0-9]+", " ", item["title"].lower()).strip()[:44]
            if norm_t in seen_titles:
                continue
            seen_ids.add(ident)
            seen_titles.add(norm_t)
            discovered.append(item)
            picked += 1
            print(f"[IA] [{category}] {item['year']} | {item['title'][:58]} ({item['size_bytes'] // 1024} KB)")
            time.sleep(0.1)

    return discovered


def main() -> None:
    books: list[dict[str, Any]] = []
    books.extend(discover_openstax_books())
    books.extend(discover_gutenberg_books())
    books.extend(discover_ia_books())

    unique: list[dict[str, Any]] = []
    seen = set()
    for b in books:
        if b["book_id"] not in seen:
            seen.add(b["book_id"])
            unique.append(b)

    by_cat: dict[str, int] = {}
    by_src: dict[str, int] = {}
    for b in unique:
        by_cat[b["category"]] = by_cat.get(b["category"], 0) + 1
        by_src[b["source"]] = by_src.get(b["source"], 0) + 1

    manifest = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "total_books": len(unique),
        "by_category": by_cat,
        "by_source": by_src,
        "books": unique,
    }
    out = CATALOG_DIR / "manifest.json"
    out.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nRefined manifest saved: {out}")
    print("Total books:", len(unique), "| By category:", by_cat, "| By source:", by_src)


if __name__ == "__main__":
    main()
