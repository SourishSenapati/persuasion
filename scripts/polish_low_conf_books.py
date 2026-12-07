"""Parallel high-DPI RapidOCR upgrader for degraded scan books (< 0.74 mean conf)."""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gpu_ocr_pipeline as gop


def polish_book(ckpt_path_str: str, dpi: int = 195, conf_thresh: float = 0.74) -> dict[str, object]:
    ckpt_path = Path(ckpt_path_str)
    data = json.loads(ckpt_path.read_text(encoding="utf-8"))
    if float(data.get("mean_conf", 1.0)) >= conf_thresh:
        return {"book_id": data["book_id"], "status": "skipped_ok", "mean_conf": data.get("mean_conf")}

    src_path = Path(data["local_path"])
    if not src_path.exists() or src_path.suffix.lower() != ".pdf":
        return {"book_id": data["book_id"], "status": "skipped_non_pdf"}

    from rapidocr_onnxruntime import RapidOCR
    rapid = RapidOCR()
    doc = fitz.open(src_path)
    upgraded = 0
    new_confs = []

    for p in data.get("pages", []):
        pnum = int(p["page_num"])
        old_conf = float(p.get("conf", 1.0))
        engine = str(p.get("engine", ""))
        if engine.startswith("EasyOCR") and old_conf < conf_thresh and 1 <= pnum <= len(doc):
            rgb = gop.render_page_rgb(doc[pnum - 1], dpi=dpi, max_edge=2200)
            r_txt, r_conf = gop.run_rapid_spot_check(rapid, rgb)
            if r_conf > old_conf + 0.05 and len(r_txt) >= len(p.get("text", "")) * 0.75:
                p["text"] = r_txt
                p["conf"] = r_conf
                p["engine"] = "RapidOCR-HighDPI-Upgrade"
                p["needs_audit"] = r_conf < gop.LOW_CONF_THRESHOLD
                upgraded += 1
        if engine != "Blank-Skip":
            new_confs.append(float(p.get("conf", 1.0)))

    doc.close()
    new_mean = round(sum(new_confs) / max(1, len(new_confs)), 4)
    data["mean_conf"] = new_mean
    data["flagged_pages"] = [int(p["page_num"]) for p in data["pages"] if p.get("needs_audit")]
    data["flagged_pages_count"] = len(data["flagged_pages"])

    md_path = Path(data["markdown_path"])
    gop.write_book_markdown(data, data["pages"], md_path)
    gop.atomic_write_json(ckpt_path, data)
    return {
        "book_id": data["book_id"],
        "status": "upgraded",
        "pages_upgraded": upgraded,
        "new_mean_conf": new_mean,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Upgrade low-confidence scanned pages using parallel high-DPI OCR")
    parser.add_argument("--root", type=Path, default=gop.DEFAULT_ROOT)
    parser.add_argument("--threshold", type=float, default=0.74)
    parser.add_argument("--dpi", type=int, default=195)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()

    ckpt_dir = args.root / "ocr_text" / "checkpoints"
    targets = []
    for ckpt in sorted(ckpt_dir.glob("*.json")):
        d = json.loads(ckpt.read_text(encoding="utf-8"))
        if float(d.get("mean_conf", 1.0)) < args.threshold:
            targets.append(str(ckpt))

    print(f"[POLISH] Found {len(targets)} books below {args.threshold} conf; running {args.workers} workers...", flush=True)
    t0 = time.time()
    upgraded_cnt = 0
    if targets:
        with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as pool:
            futs = [pool.submit(polish_book, p, args.dpi, args.threshold) for p in targets]
            for fut in concurrent.futures.as_completed(futs):
                res = fut.result()
                if res["status"] == "upgraded":
                    upgraded_cnt += 1
                    print(f"[POLISHED] {res['book_id']}: upgraded={res['pages_upgraded']} pages -> conf={res['new_mean_conf']}", flush=True)
    print(f"Polish complete in {time.time() - t0:.2f}s ({upgraded_cnt} books upgraded)", flush=True)


if __name__ == "__main__":
    main()
