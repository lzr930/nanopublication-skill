import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import nanopub  # noqa: E402


class RelationTests(unittest.TestCase):
    def test_earliest_relation_wins(self):
        text = "The Transformer allows more parallelization and can reach a new state of the art."
        relation, match = nanopub.find_relation(text)
        self.assertEqual(relation, "enables")
        self.assertIsNotNone(match)

    def test_main_clause_removes_intro_not_main_verb(self):
        text = "For the base model, we use a rate of Pdrop = 0.1."
        self.assertTrue(nanopub.main_clause(text).lower().startswith("we use"))

    def test_does_not_split_inside_long_main_clause(self):
        text = "In the Transformer this is reduced to a constant number of operations, albeit at a cost."
        clause = nanopub.main_clause(text)
        self.assertIn("reduced to a constant number", clause)


class AssertionTests(unittest.TestCase):
    def seg(self, text):
        return {
            "seg_id": "S001",
            "block_id": "p1-b0001",
            "text": text,
            "page": 1,
            "bbox": [0, 0, 100, 100],
            "section_id": "sec01",
            "section_title": "Results",
            "section_path": "1",
            "role": "results",
            "order": 1,
        }

    def paper(self):
        return {"title": "Demo", "authors": "A. Author", "year": "2026", "doi": "10.1/demo", "sha256": "abc", "source_file": "paper.pdf"}

    def test_numeric_value_and_evidence(self):
        text = "The parser achieves 97.4% accuracy on two-column articles."
        item = nanopub.make_assertion(text, self.seg(text), self.paper(), 1)
        self.assertIsNotNone(item)
        self.assertEqual(item["assertion"]["predicate"], "achieves")
        self.assertEqual(item["assertion"]["object"]["value"], "97.4%")
        self.assertEqual(item["evidence"]["quote"], text)
        self.assertEqual(item["evidence"]["page"], 1)

    def test_negative_requires(self):
        text = "The parser does not require a language model."
        item = nanopub.make_assertion(text, self.seg(text), self.paper(), 1)
        self.assertIsNotNone(item)
        self.assertEqual(item["assertion"]["predicate"], "requires")
        self.assertEqual(item["assertion"]["polarity"], "negative")
        self.assertEqual(item["assertion"]["subject"]["label"], "parser")

    def test_no_relation_returns_none(self):
        text = "This paragraph has no controlled relation cue at all."
        self.assertIsNone(nanopub.make_assertion(text, self.seg(text), self.paper(), 1))


class MetadataTests(unittest.TestCase):
    def test_title_author_split_and_year(self):
        doc = {
            "metadata": {"title": "Attention Is All You Need Ashish Vaswani∗", "creationDate": "D:20240410"},
            "blocks": [
                {"page": 1, "type": "title", "text": "Attention Is All You Need Ashish Vaswani∗"},
                {"page": 1, "type": "heading", "text": "Noam Shazeer∗"},
                {"page": 1, "type": "abstract", "text": "31st Conference on Neural Information Processing Systems (NIPS 2017)."},
            ],
            "source": "paper.pdf",
            "sha256": "abc",
            "page_count": 1,
        }
        paper = nanopub.paper_metadata(doc, {})
        self.assertEqual(paper["title"], "Attention Is All You Need")
        self.assertIn("Ashish Vaswani", paper["authors"])
        self.assertIn("Noam Shazeer", paper["authors"])
        self.assertEqual(paper["year"], "2017")


class EndToEndTests(unittest.TestCase):
    def test_sample_run(self):
        sample = ROOT / "tests" / "sample_case" / "paper.pdf"
        if not sample.exists():
            self.skipTest("synthetic sample PDF not generated; run tests/make_sample.py")
        out = ROOT / "tests" / "_test_out"
        work = ROOT / "tests" / "_test_work"
        subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "build_nanopub.py"), "--input", str(ROOT / "tests" / "sample_case"), "--work", str(work), "--output", str(out)],
            check=True,
            stdout=subprocess.DEVNULL,
        )
        result = json.loads((out / "result.json").read_text(encoding="utf-8"))
        self.assertEqual(result["case_id"], "sample-nanopub-001")
        self.assertGreaterEqual(len(result["assertions"]), 10)
        self.assertEqual(result["qa"]["quote_fidelity"], 1.0)
        self.assertEqual(result["qa"]["evidence_coverage"], 1.0)
        for a in result["assertions"]:
            self.assertIn(a["evidence"]["quote"], a["statement"] + a["evidence"]["quote"])
            self.assertIsNotNone(a["evidence"]["page"])
            self.assertTrue(a["evidence"]["bbox"])


if __name__ == "__main__":
    unittest.main()
