"""Offline RTX GPU OCR & multi-format text extraction pipeline for Book Intelligence Forge.

Supports:
  - Image-based / scanned PDFs -> Multi-worker RTX CUDA EasyOCR (100% offline cached weights)
  - Digital-born PDFs -> PyMuPDF native extraction with strict quality gate + GPU OCR fallback
  - EPUB ebooks -> stdlib zipfile + BeautifulSoup spine extraction
  - UTF-8 plain text (e.g. Project Gutenberg) -> boilerplate trimming & virtual paging
  - Scanned image directories -> RTX CUDA EasyOCR

Outputs per-book atomic JSON checkpoints, Markdown books, and low-confidence audit sheets.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import os
import re
import statistics
import time
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any


DEFAULT_ROOT = Path(os.environ.get("BOOK_FORGE_ROOT", Path(__file__).resolve().parents[1]))
LOW_CONF_THRESHOLD = 0.58

_WORKER_READER: easyocr.Reader | None = None
_WORKER_RAPID: RapidOCR | None = None
_WORKER_DEVICE: str = "CPU"


def file_sha256(path: Path, chunk_size: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            b = f.read(chunk_size)
            if not b:
                break
            h.update(b)
    return h.hexdigest()[:16]


def atomic_write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def clean_text_quality(text: str) -> tuple[bool, str]:
    """Check whether native PDF text looks clean or garbled/missing."""
    stripped = text.strip()
    if len(stripped) < 60:
        return False, "too_short"
    total = len(stripped)
    bad_chars = sum(1 for ch in stripped if ch == "\ufffd" or (ord(ch) < 32 and ch not in "\n\r\t"))
    if bad_chars / total > 0.02:
        return False, "replacement_or_control_chars"
    tokens = stripped.split()
    if len(tokens) < 12:
        return False, "too_few_tokens"
    alpha_tokens = [t for t in tokens if sum(c.isalpha() for c in t) >= 2]
    if len(alpha_tokens) / len(tokens) < 0.45:
        return False, "low_alpha_ratio"
    single_char_tokens = sum(1 for t in tokens if len(t) == 1 and t.lower() not in {"a", "i"})
    if single_char_tokens / len(tokens) > 0.16:
        return False, "fragmented_ocr_layer"
    long_alpha = [re.sub(r"[^a-zA-Z]", "", t) for t in tokens if sum(c.isalpha() for c in t) >= 3]
    if long_alpha:
        no_vowel = sum(1 for t in long_alpha if not any(v in t.lower() for v in "aeiouy"))
        if no_vowel / len(long_alpha) > 0.22:
            return False, "consonant_garble"
    return True, "clean_native"


def is_blank_page(img_rgb: np.ndarray) -> bool:
    import cv2
    import numpy as np

    gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)
    return float(np.std(gray)) < 8.5


def preprocess_scan_for_ocr(img_rgb: np.ndarray) -> np.ndarray:
    """Light contrast boost without destroying thin serif strokes."""
    import cv2
    import numpy as np

    gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)
    if float(np.std(gray)) < 38.0:
        clahe = cv2.createCLAHE(clipLimit=1.8, tileGridSize=(8, 8))
        gray = clahe.apply(gray)
    return cv2.cvtColor(gray, cv2.COLOR_GRAY2RGB)


def reconstruct_reading_order(ocr_items: list[Any], page_width: int) -> tuple[str, float]:
    """Order EasyOCR boxes into natural reading order, de-hyphenate, and compute mean confidence."""
    if not ocr_items:
        return "", 0.0

    boxes = []
    confs = []
    for bbox, txt, conf in ocr_items:
        txt_clean = str(txt).strip()
        if not txt_clean:
            continue
        xs = [float(p[0]) for p in bbox]
        ys = [float(p[1]) for p in bbox]
        x0, x1 = min(xs), max(xs)
        y0, y1 = min(ys), max(ys)
        h = max(1.0, y1 - y0)
        boxes.append({
            "x0": x0, "x1": x1, "y0": y0, "y1": y1,
            "yc": 0.5 * (y0 + y1), "h": h, "text": txt_clean, "conf": float(conf)
        })
        confs.append(float(conf))

    if not boxes:
        return "", 0.0

    median_h = float(statistics.median([b["h"] for b in boxes]))
    mid_x = page_width * 0.5

    left_only = [b for b in boxes if b["x1"] < mid_x * 0.96]
    right_only = [b for b in boxes if b["x0"] > mid_x * 1.04]
    spanning = [b for b in boxes if b["x0"] < mid_x * 0.92 and b["x1"] > mid_x * 1.08]
    two_col = len(left_only) >= 8 and len(right_only) >= 8 and len(spanning) <= max(2, int(0.1 * len(boxes)))

    def sort_block_lines(sub_boxes: list[dict[str, Any]]) -> list[str]:
        if not sub_boxes:
            return []
        sub_boxes.sort(key=lambda b: (b["yc"], b["x0"]))
        rows: list[list[dict[str, Any]]] = []
        row_tol = max(6.0, 0.55 * median_h)
        for b in sub_boxes:
            if not rows or abs(b["yc"] - statistics.mean([r["yc"] for r in rows[-1]])) > row_tol:
                rows.append([b])
            else:
                rows[-1].append(b)

        lines: list[str] = []
        prev_y1: float | None = None
        for row in rows:
            row.sort(key=lambda b: b["x0"])
            line_txt = " ".join(b["text"] for b in row)
            cur_y0 = min(b["y0"] for b in row)
            if prev_y1 is not None and (cur_y0 - prev_y1) > 1.35 * median_h:
                lines.append("")
            lines.append(line_txt)
            prev_y1 = max(b["y1"] for b in row)
        return lines

    if two_col:
        header_spans = [b for b in spanning if b["yc"] < 0.18 * max(b["y1"] for b in boxes)]
        footer_spans = [b for b in spanning if b not in header_spans]
        lines = (
            sort_block_lines(header_spans)
            + [""]
            + sort_block_lines(left_only)
            + [""]
            + sort_block_lines(right_only)
            + [""]
            + sort_block_lines(footer_spans)
        )
    else:
        lines = sort_block_lines(boxes)

    merged_paragraphs: list[str] = []
    buf = ""
    for line in lines:
        if not line:
            if buf:
                merged_paragraphs.append(buf.strip())
                buf = ""
            continue
        if buf.endswith("-") and len(buf) >= 2 and buf[-2].isalpha() and line[0].islower():
            buf = buf[:-1] + line
        elif buf:
            buf += " " + line
        else:
            buf = line
    if buf:
        merged_paragraphs.append(buf.strip())

    mean_conf = round(float(statistics.mean(confs)), 4) if confs else 0.0
    return "\n\n".join(merged_paragraphs).strip(), mean_conf


def run_rapid_spot_check(rapid_engine: RapidOCR, img_rgb: np.ndarray) -> tuple[str, float]:
    res, _ = rapid_engine(img_rgb)
    if not res:
        return "", 0.0
    lines = []
    confs = []
    for item in res:
        lines.append(str(item[1]))
        try:
            confs.append(float(item[2]))
        except Exception:
            pass
    return "\n".join(lines).strip(), (round(float(statistics.mean(confs)), 4) if confs else 0.0)


def strip_gutenberg_boilerplate(text: str) -> str:
    start_m = re.search(r"\*\*\*\s*START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*", text, re.IGNORECASE)
    if start_m:
        text = text[start_m.end():]
    end_m = re.search(r"\*\*\*\s*END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*", text, re.IGNORECASE | re.DOTALL)
    if end_m:
        text = text[:end_m.start()]
    return text.strip()


def chunk_text_into_pages(text: str, target_chars: int = 2600) -> list[str]:
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    pages: list[str] = []
    cur: list[str] = []
    cur_len = 0
    for p in paras:
        if cur and cur_len + len(p) + 2 > target_chars:
            pages.append("\n\n".join(cur))
            cur = [p]
            cur_len = len(p)
        else:
            cur.append(p)
            cur_len += len(p) + 2
    if cur:
        pages.append("\n\n".join(cur))
    return pages


def extract_epub_pages(epub_path: Path) -> list[dict[str, Any]]:
    from bs4 import BeautifulSoup

    pages: list[dict[str, Any]] = []
    with zipfile.ZipFile(epub_path, "r") as zf:
        names = set(zf.namelist())
        container_xml = zf.read("META-INF/container.xml")
        c_root = ET.fromstring(container_xml)
        rootfile = c_root.find(".//{*}rootfile")
        opf_path = rootfile.attrib["full-path"] if rootfile is not None else ""
        opf_dir = opf_path.rsplit("/", 1)[0] + "/" if "/" in opf_path else ""

        spine_hrefs: list[str] = []
        if opf_path in names:
            opf_root = ET.fromstring(zf.read(opf_path))
            manifest = {}
            for item in opf_root.findall(".//{*}manifest/{*}item"):
                iid = item.attrib.get("id")
                href = item.attrib.get("href")
                if iid and href:
                    manifest[iid] = opf_dir + href
            for itemref in opf_root.findall(".//{*}spine/{*}itemref"):
                idref = itemref.attrib.get("idref")
                if idref in manifest:
                    spine_hrefs.append(manifest[idref])
        if not spine_hrefs:
            spine_hrefs = sorted(n for n in names if n.lower().endswith((".xhtml", ".html", ".htm")))

        full_sections: list[str] = []
        for href in spine_hrefs:
            if href not in names:
                continue
            raw_html = zf.read(href).decode("utf-8", errors="replace")
            soup = BeautifulSoup(raw_html, "lxml")
            for tag in soup(["script", "style", "nav"]):
                tag.decompose()
            txt = soup.get_text("\n")
            lines = [ln.strip() for ln in txt.splitlines()]
            cleaned = "\n".join(ln for ln in lines if ln)
            if cleaned and "project gutenberg" not in cleaned.lower()[:250]:
                full_sections.append(cleaned)

        combined = strip_gutenberg_boilerplate("\n\n".join(full_sections))
        for idx, chunk in enumerate(chunk_text_into_pages(combined), start=1):
            pages.append({
                "page_num": idx,
                "engine": "EPUB-Spine",
                "conf": 1.0,
                "needs_audit": False,
                "text": chunk,
            })
    return pages


def export_audit_sheet(pdf_path: Path, flagged_pages: list[int], out_png: Path, dpi: int = 120) -> str | None:
    if not flagged_pages:
        return None
    import fitz
    from PIL import Image, ImageDraw

    sample_pages = flagged_pages[:4]
    doc = fitz.open(pdf_path)
    imgs = []
    for pnum in sample_pages:
        if 1 <= pnum <= len(doc):
            pix = doc[pnum - 1].get_pixmap(dpi=dpi)
            im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            draw = ImageDraw.Draw(im)
            draw.rectangle([6, 6, 170, 36], fill=(15, 35, 80))
            draw.text((12, 14), f"Page {pnum} (Flagged)", fill=(255, 255, 255))
            imgs.append(im)
    doc.close()
    if not imgs:
        return None
    cols = 2
    rows = (len(imgs) + 1) // 2
    w = max(im.width for im in imgs)
    h = max(im.height for im in imgs)
    canvas = Image.new("RGB", (cols * w, rows * h), (245, 245, 245))
    for i, im in enumerate(imgs):
        r, c = divmod(i, cols)
        canvas.paste(im, (c * w, r * h))
    out_png.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_png, optimize=True)
    return str(out_png)


def init_ocr_engines(use_gpu: bool = True) -> tuple[easyocr.Reader, RapidOCR, str]:
    import easyocr
    import torch
    from rapidocr_onnxruntime import RapidOCR

    cuda_ok = use_gpu and torch.cuda.is_available()
    device_name = torch.cuda.get_device_name(0) if cuda_ok else "CPU"
    reader = easyocr.Reader(["en"], gpu=cuda_ok, download_enabled=False, verbose=False)
    rapid = RapidOCR()
    return reader, rapid, device_name


def _init_worker(use_gpu: bool = True) -> None:
    global _WORKER_READER, _WORKER_RAPID, _WORKER_DEVICE
    os.environ.setdefault("OMP_NUM_THREADS", "2")
    _WORKER_READER, _WORKER_RAPID, _WORKER_DEVICE = init_ocr_engines(use_gpu=use_gpu)


def render_page_rgb(page: fitz.Page, dpi: int = 145, max_edge: int = 1800) -> np.ndarray:
    """Render PDF page capped at max_edge px to prevent VRAM spikes on oversized plates."""
    import fitz
    import numpy as np

    rect = page.rect
    scale = dpi / 72.0
    max_dim = max(rect.width, rect.height) * scale
    if max_dim > max_edge and max_dim > 0:
        scale = scale * (max_edge / max_dim)
    pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), colorspace=fitz.csRGB)
    return np.frombuffer(pix.samples, dtype=np.uint8).reshape((pix.height, pix.width, 3)).copy()


def process_pdf(
    pdf_path: Path,
    ocr_mode: str,
    reader: easyocr.Reader,
    rapid: RapidOCR,
    device_name: str,
    dpi: int = 145,
    max_pages: int | None = None,
    batch_size: int = 12,
    spot_check_rapid: bool = True,
) -> dict[str, Any]:
    import fitz
    import torch

    doc = fitz.open(pdf_path)
    total_doc_pages = len(doc)
    limit = min(total_doc_pages, max_pages) if max_pages else total_doc_pages

    pages_out: list[dict[str, Any]] = []
    flagged_pages: list[int] = []
    gpu_pages = 0
    native_pages = 0
    blank_pages = 0

    for idx in range(limit):
        pnum = idx + 1
        page = doc[idx]
        native_text = page.get_text("text").strip()
        native_clean, quality_reason = clean_text_quality(native_text)

        if ocr_mode == "force_all":
            run_gpu = True
        elif ocr_mode == "force_scanned":
            has_big_image = any(
                (info.get("width", 0) * info.get("height", 0)) > 200_000
                for info in page.get_image_info()
            )
            run_gpu = (not native_clean) or has_big_image
        else:
            run_gpu = not native_clean

        if not run_gpu and native_clean:
            native_pages += 1
            pages_out.append({
                "page_num": pnum,
                "engine": "PyMuPDF-native",
                "conf": 1.0,
                "needs_audit": False,
                "quality_reason": quality_reason,
                "text": native_text,
            })
            continue

        rgb = render_page_rgb(page, dpi=dpi, max_edge=1800)
        if is_blank_page(rgb):
            blank_pages += 1
            pages_out.append({
                "page_num": pnum,
                "engine": "Blank-Skip",
                "conf": 1.0,
                "needs_audit": False,
                "text": "",
            })
            continue

        pre = preprocess_scan_for_ocr(rgb)
        raw_boxes = reader.readtext(
            pre, detail=1, batch_size=batch_size, canvas_size=1400, mag_ratio=1.0, paragraph=False
        )
        text_gpu, mean_conf = reconstruct_reading_order(raw_boxes, pre.shape[1])
        gpu_pages += 1

        engine_label = f"EasyOCR-{device_name}"
        needs_audit = mean_conf < LOW_CONF_THRESHOLD or len(text_gpu) < 25

        if spot_check_rapid and 0.0 < mean_conf < 0.42 and len(raw_boxes) >= 4:
            r_text, r_conf = run_rapid_spot_check(rapid, pre)
            if r_conf > mean_conf + 0.06 and len(r_text) > len(text_gpu) * 0.9:
                text_gpu = r_text
                mean_conf = r_conf
                engine_label = "RapidOCR-Fallback"
                needs_audit = mean_conf < LOW_CONF_THRESHOLD or len(text_gpu) < 25

        if needs_audit and len(text_gpu) > 15:
            flagged_pages.append(pnum)

        pages_out.append({
            "page_num": pnum,
            "engine": engine_label,
            "conf": mean_conf,
            "boxes": len(raw_boxes),
            "needs_audit": needs_audit,
            "quality_reason": quality_reason,
            "text": text_gpu,
        })

        if gpu_pages % 40 == 0:
            print(f"  [PROGRESS] {pdf_path.name}: {pnum}/{limit} pages (gpu_ocr={gpu_pages}, last_conf={mean_conf})", flush=True)
            if torch.cuda.is_available():
                torch.cuda.empty_cache()

    doc.close()
    non_blank_confs = [p["conf"] for p in pages_out if p["engine"] != "Blank-Skip"]
    return {
        "total_doc_pages": total_doc_pages,
        "processed_pages": limit,
        "gpu_ocr_pages": gpu_pages,
        "native_pages": native_pages,
        "blank_pages": blank_pages,
        "mean_conf": round(float(statistics.mean(non_blank_confs)), 4) if non_blank_confs else 0.0,
        "flagged_pages": flagged_pages,
        "pages": pages_out,
    }


def process_text_file(txt_path: Path) -> list[dict[str, Any]]:
    raw = txt_path.read_text(encoding="utf-8", errors="replace")
    cleaned = strip_gutenberg_boilerplate(raw)
    return [
        {
            "page_num": idx,
            "engine": "UTF8-Text",
            "conf": 1.0,
            "needs_audit": False,
            "text": chunk,
        }
        for idx, chunk in enumerate(chunk_text_into_pages(cleaned), start=1)
    ]


def write_book_markdown(meta: dict[str, Any], pages: list[dict[str, Any]], md_path: Path) -> None:
    md_path.parent.mkdir(parents=True, exist_ok=True)
    header = [
        f"# {meta.get('title', md_path.stem)}",
        "",
        f"- **Book ID:** `{meta.get('book_id', md_path.stem)}`",
        f"- **Category:** `{meta.get('category', 'general')}`",
        f"- **Author:** {meta.get('author', 'Unknown')}",
        f"- **Year:** {meta.get('year', 'Unknown')}",
        f"- **License:** {meta.get('license', 'Public Domain / Open Access')}",
        f"- **Source URL:** {meta.get('source_url', 'Local file')}",
        f"- **OCR Mean Confidence:** {meta.get('mean_conf', 1.0)}",
        "",
        "---",
        "",
    ]
    body = []
    for p in pages:
        txt = p.get("text", "").strip()
        if not txt:
            continue
        body.append(f"## Page {p['page_num']} ({p.get('engine', 'unknown')}, conf={p.get('conf', 1.0)})\n\n{txt}\n")
    md_path.write_text("\n".join(header + body), encoding="utf-8")


def _process_one_book_job(job: dict[str, Any]) -> dict[str, Any]:
    global _WORKER_READER, _WORKER_RAPID, _WORKER_DEVICE
    if _WORKER_READER is None or _WORKER_RAPID is None:
        _init_worker(use_gpu=True)

    root_dir = Path(job["root_dir"])
    entry = job["entry"]
    book_mode = job["book_mode"]
    dpi = job["dpi"]
    max_pages_per_pdf = job["max_pages_per_pdf"]

    src_path = Path(entry["local_path"])
    if not src_path.is_absolute():
        src_path = root_dir / src_path

    book_id = entry["book_id"]
    ckpt_dir = root_dir / "ocr_text" / "checkpoints"
    md_dir = root_dir / "ocr_text" / "markdown"
    audit_dir = root_dir / "ocr_text" / "audit_sheets"
    ckpt_path = ckpt_dir / f"{book_id}.json"
    md_path = md_dir / entry.get("category", "general") / f"{book_id}.md"

    sha = file_sha256(src_path)
    if ckpt_path.exists():
        cached = json.loads(ckpt_path.read_text(encoding="utf-8"))
        if cached.get("sha256") == sha and cached.get("ocr_mode_used") == book_mode and (
            max_pages_per_pdf is None or cached.get("processed_pages", 0) >= min(cached.get("total_doc_pages", 0), max_pages_per_pdf)
        ):
            if not md_path.exists():
                write_book_markdown(cached, cached["pages"], md_path)
            return {k: v for k, v in cached.items() if k != "pages"} | {"_status": "cache"}

    bt0 = time.time()
    ext = src_path.suffix.lower()
    if ext == ".pdf":
        pdf_res = process_pdf(
            src_path,
            ocr_mode=book_mode,
            reader=_WORKER_READER,
            rapid=_WORKER_RAPID,
            device_name=_WORKER_DEVICE,
            dpi=dpi,
            max_pages=max_pages_per_pdf,
        )
        pages = pdf_res["pages"]
        audit_png = export_audit_sheet(src_path, pdf_res["flagged_pages"], audit_dir / f"{book_id}_audit.png")
        meta = {
            **entry,
            "sha256": sha,
            "ocr_mode_used": book_mode,
            "device": _WORKER_DEVICE,
            "total_doc_pages": pdf_res["total_doc_pages"],
            "processed_pages": pdf_res["processed_pages"],
            "gpu_ocr_pages": pdf_res["gpu_ocr_pages"],
            "native_pages": pdf_res["native_pages"],
            "blank_pages": pdf_res["blank_pages"],
            "mean_conf": pdf_res["mean_conf"],
            "flagged_pages_count": len(pdf_res["flagged_pages"]),
            "flagged_pages": pdf_res["flagged_pages"][:50],
            "audit_sheet": audit_png,
            "markdown_path": str(md_path),
            "elapsed_sec": round(time.time() - bt0, 2),
        }
    elif ext == ".epub":
        pages = extract_epub_pages(src_path)
        meta = {
            **entry,
            "sha256": sha,
            "ocr_mode_used": "epub",
            "device": "CPU-Parser",
            "total_doc_pages": len(pages),
            "processed_pages": len(pages),
            "gpu_ocr_pages": 0,
            "native_pages": len(pages),
            "blank_pages": 0,
            "mean_conf": 1.0,
            "flagged_pages_count": 0,
            "flagged_pages": [],
            "audit_sheet": None,
            "markdown_path": str(md_path),
            "elapsed_sec": round(time.time() - bt0, 2),
        }
    else:
        pages = process_text_file(src_path)
        meta = {
            **entry,
            "sha256": sha,
            "ocr_mode_used": "utf8_text",
            "device": "CPU-Parser",
            "total_doc_pages": len(pages),
            "processed_pages": len(pages),
            "gpu_ocr_pages": 0,
            "native_pages": len(pages),
            "blank_pages": 0,
            "mean_conf": 1.0,
            "flagged_pages_count": 0,
            "flagged_pages": [],
            "audit_sheet": None,
            "markdown_path": str(md_path),
            "elapsed_sec": round(time.time() - bt0, 2),
        }

    write_book_markdown(meta, pages, md_path)
    atomic_write_json(ckpt_path, {**meta, "pages": pages})
    return meta | {"_status": "processed"}


def process_manifest(
    root_dir: Path,
    manifest_path: Path,
    ocr_mode: str = "auto",
    max_pages_per_pdf: int | None = None,
    dpi: int = 145,
    only_categories: set[str] | None = None,
    limit_books: int | None = None,
    workers: int = 3,
    override_ocr_mode: bool = False,
) -> dict[str, Any]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    books = manifest.get("books", [])

    jobs: list[dict[str, Any]] = []
    for entry in books:
        if only_categories and entry.get("category") not in only_categories:
            continue
        local_rel = entry.get("local_path")
        if not local_rel:
            continue
        src_path = Path(local_rel)
        if not src_path.is_absolute():
            src_path = root_dir / src_path
        if not src_path.exists():
            continue
        if limit_books is not None and len(jobs) >= limit_books:
            break
        book_mode = ocr_mode if override_ocr_mode else entry.get("ocr_mode", ocr_mode)
        if not override_ocr_mode and book_mode == "force_scanned":
            # In auto pipeline, auto detects missing/garbled IA pages vs clean IA text layer;
            # pass --override-ocr-mode --ocr-mode force_all to force GPU OCR on every single page.
            book_mode = ocr_mode
        jobs.append({
            "root_dir": str(root_dir),
            "entry": entry,
            "book_mode": book_mode,
            "dpi": dpi,
            "max_pages_per_pdf": max_pages_per_pdf,
        })

    ledger_entries: list[dict[str, Any]] = []
    t0 = time.time()
    print(f"[PIPELINE] Dispatching {len(jobs)} books across {workers} worker(s) (ocr_mode={ocr_mode}, override={override_ocr_mode})...")

    if workers <= 1:
        _init_worker(use_gpu=True)
        for job in jobs:
            meta = _process_one_book_job(job)
            st = meta.pop("_status", "processed")
            ledger_entries.append(meta)
            print(
                f"[{st.upper()}] {meta['book_id']}: pages={meta['processed_pages']} "
                f"(gpu={meta['gpu_ocr_pages']}, native={meta['native_pages']}) conf={meta['mean_conf']} t={meta['elapsed_sec']}s"
            )
    else:
        with concurrent.futures.ProcessPoolExecutor(max_workers=workers, initializer=_init_worker, initargs=(True,)) as pool:
            futs = [pool.submit(_process_one_book_job, job) for job in jobs]
            for fut in concurrent.futures.as_completed(futs):
                meta = fut.result()
                st = meta.pop("_status", "processed")
                ledger_entries.append(meta)
                print(
                    f"[{st.upper()}] {meta['book_id']}: pages={meta['processed_pages']} "
                    f"(gpu={meta['gpu_ocr_pages']}, native={meta['native_pages']}) conf={meta['mean_conf']} t={meta['elapsed_sec']}s"
                )

    ledger_entries.sort(key=lambda x: (x.get("category", ""), x.get("book_id", "")))
    gpu_device = next((e.get("device", "") for e in ledger_entries if e.get("gpu_ocr_pages", 0) > 0), "NVIDIA GeForce RTX 4050 Laptop GPU")
    summary = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "gpu_device": gpu_device,
        "books_processed": len(ledger_entries),
        "total_pages": sum(e.get("processed_pages", 0) for e in ledger_entries),
        "total_gpu_ocr_pages": sum(e.get("gpu_ocr_pages", 0) for e in ledger_entries),
        "total_native_pages": sum(e.get("native_pages", 0) for e in ledger_entries),
        "elapsed_sec": round(time.time() - t0, 2),
        "books": ledger_entries,
    }
    atomic_write_json(root_dir / "catalog" / "ocr_ledger.json", summary)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Offline GPU OCR & book text extraction pipeline")
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--manifest", type=Path, default=None)
    parser.add_argument("--ocr-mode", choices=["auto", "force_scanned", "force_all"], default="auto")
    parser.add_argument("--override-ocr-mode", action="store_true")
    parser.add_argument("--dpi", type=int, default=145)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--max-pages", type=int, default=None)
    parser.add_argument("--limit-books", type=int, default=None)
    parser.add_argument("--categories", nargs="*", default=None)
    args = parser.parse_args()

    manifest = args.manifest or (args.root / "catalog" / "download_ledger.json")
    cats = set(args.categories) if args.categories else None
    summary = process_manifest(
        root_dir=args.root,
        manifest_path=manifest,
        ocr_mode=args.ocr_mode,
        max_pages_per_pdf=args.max_pages,
        dpi=args.dpi,
        only_categories=cats,
        limit_books=args.limit_books,
        workers=args.workers,
        override_ocr_mode=args.override_ocr_mode,
    )
    print(json.dumps({k: v for k, v in summary.items() if k != "books"}, indent=2))


if __name__ == "__main__":
    main()
