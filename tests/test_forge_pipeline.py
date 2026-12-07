"""Targeted verification tests for Book Intelligence Forge pipeline & offline search."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import build_corpus_index  # noqa: E402
import gpu_ocr_pipeline  # noqa: E402
import query_corpus  # noqa: E402
import sync_plugin  # noqa: E402


class ForgePipelineTests(unittest.TestCase):
    def test_reading_order_rejoins_hyphenated_two_lines(self) -> None:
        items = [
            ([[10, 10], [200, 10], [200, 30], [10, 30]], "Effective persua-", 0.94),
            ([[10, 34], [210, 34], [210, 54], [10, 54]], "sion starts with listening.", 0.92),
        ]
        text, conf = gpu_ocr_pipeline.reconstruct_reading_order(items, page_width=600)
        self.assertIn("Effective persuasion starts with listening.", text)
        self.assertAlmostEqual(conf, 0.93, places=3)

    def test_reading_order_two_column_detection(self) -> None:
        items = []
        # Left column (x in 30..250) and Right column (x in 350..570) on 600px page
        for i in range(9):
            y = 40 + i * 24
            items.append(([[30, y], [250, y], [250, y + 16], [30, y + 16]], f"LeftLine{i}", 0.9))
            items.append(([[350, y], [570, y], [570, y + 16], [350, y + 16]], f"RightLine{i}", 0.9))
        text, _ = gpu_ocr_pipeline.reconstruct_reading_order(items, page_width=600)
        self.assertLess(text.index("LeftLine8"), text.index("RightLine0"))

    def test_native_quality_gate_rejects_garbled_and_short(self) -> None:
        ok, reason = gpu_ocr_pipeline.clean_text_quality("short")
        self.assertFalse(ok)
        self.assertEqual(reason, "too_short")

        good_txt = (
            "Scientific advertising relies upon measurable response testing, clear headlines, "
            "and verifiable service claims rather than empty superlatives or vague boasts."
        )
        ok_good, reason_good = gpu_ocr_pipeline.clean_text_quality(good_txt)
        self.assertTrue(ok_good)
        self.assertEqual(reason_good, "clean_native")

    def test_sqlite_fts5_build_and_query_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ckpt_dir = root / "ocr_text" / "checkpoints"
            ckpt_dir.mkdir(parents=True, exist_ok=True)
            sample_ckpt = {
                "book_id": "sample_sales_1923",
                "category": "sales",
                "source": "internet_archive",
                "title": "Sample Sales Manual",
                "author": "Claude Hopkins",
                "year": 1923,
                "license": "Public Domain",
                "source_url": "https://archive.org/details/sample",
                "local_path": "raw_books/sales/sample.pdf",
                "markdown_path": "ocr_text/markdown/sales/sample.md",
                "processed_pages": 2,
                "gpu_ocr_pages": 2,
                "mean_conf": 0.91,
                "pages": [
                    {
                        "page_num": 1,
                        "engine": "EasyOCR-RTX4050",
                        "conf": 0.91,
                        "needs_audit": False,
                        "text": "Always offer specific quantified proof and remove buyer friction before asking for commitment.",
                    },
                    {
                        "page_num": 2,
                        "engine": "EasyOCR-RTX4050",
                        "conf": 0.91,
                        "needs_audit": False,
                        "text": "Test every headline using keyed coupon responses rather than guessing from intuition.",
                    },
                ],
            }
            (ckpt_dir / "sample_sales_1923.json").write_text(json.dumps(sample_ckpt), encoding="utf-8")
            stats = build_corpus_index.build_index(root)
            self.assertEqual(stats["books_indexed"], 1)
            self.assertEqual(stats["pages_indexed"], 2)

            hits = query_corpus.search_corpus(root / "index" / "corpus.db", "headline coupon", category="sales")
            self.assertEqual(len(hits), 1)
            self.assertEqual(hits[0]["page_num"], 2)

            # Verify hyphenated queries do not crash FTS5 column syntax
            hyphen_hits = query_corpus.search_corpus(root / "index" / "corpus.db", "headline-coupon OR break-even")
            self.assertIsInstance(hyphen_hits, list)

    def test_plugin_manifest_structure(self) -> None:
        plugin_src = Path(__file__).resolve().parents[1] / "plugin_src"
        summary = sync_plugin.validate_plugin_dir(plugin_src)
        self.assertEqual(summary["name"], "persuasion-growth-forge")
        self.assertEqual(len(summary["skills"]), 10)
        self.assertEqual(len(summary["agents"]), 5)
        self.assertTrue(summary["has_rules"])
        self.assertLessEqual(summary["prompts_count"], 3)


if __name__ == "__main__":
    unittest.main()
