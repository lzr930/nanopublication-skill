#!/usr/bin/env python3
"""Generate a small synthetic paper with enough explicit claims to test the Skill.

The fixture is intentionally single-column and text-only so it can run without
OCR. It is not a substitute for the platform's hidden real-paper cases.
"""
from __future__ import annotations

import os

import pymupdf as fitz

HERE = os.path.dirname(os.path.abspath(__file__))
CASE = os.path.join(HERE, "sample_case")

TITLE = "Geometry-Aware Reading Order and Table Reconstruction for Scientific PDFs"
AUTHORS = "A. Researcher, B. Coauthor and C. Writer"
DOI = "10.1234/example.2026.001"

SECTIONS = [
    ("Abstract", [
        "Scientific articles are frequently typeset in two columns, and naive text extraction interleaves their lines.",
        "We present a geometry-aware parser that reconstructs reading order from line bounding boxes and column gutters.",
        "The parser improves paragraph-order accuracy from 82.1% to 97.4% on a benchmark of 120 two-column articles.",
        "The table module reduces merged-cell errors by 38% compared with a rule-based baseline.",
        "The system achieves a mean latency of 1.8 seconds per page on a single CPU.",
    ]),
    ("1 Introduction", [
        "Reading order is a prerequisite for reliable literature search, citation extraction and table understanding.",
        "Existing extractors often sort text by content-stream order, which mixes the left and right columns line by line.",
        "The problem is structural rather than typographic: the order of words on the page differs from the order in the file.",
        "We hypothesize that line geometry provides sufficient information to recover columns without a language model.",
        "This paper asks whether a lightweight geometric parser can match transformer-based layout models on clean PDFs.",
    ]),
    ("2 Methods", [
        "The proposed pipeline uses three stages: line extraction, gutter detection and paragraph assembly.",
        "The parser uses bounding-box geometry to identify vertical gutters that no narrow line crosses.",
        "The method requires no manual column annotations and no language-specific training data.",
        "The table algorithm applies a line-grid detector to recover merged header cells and row spans.",
        "The formula module preserves equation numbers as separate fields rather than appending them to the formula text.",
        "The parser is implemented in Python and runs on a single CPU core.",
        "We evaluate the parser on 120 two-column articles, 40 three-column articles and 30 single-column articles.",
    ]),
    ("3 Results", [
        "The parser achieves 97.4% paragraph-order accuracy on the 120 two-column articles.",
        "The system outperforms the baseline on three-column layouts, with an accuracy of 94.1% versus 88.6%.",
        "The table module attains an F1 score of 0.91 on merged-header tables.",
        "The parser improves recall for merged cells from 0.74 to 0.89.",
        "The method reduces memory use by 21% relative to the baseline.",
        "Performance decreases when a full-width figure interrupts a column, with accuracy falling to 91.2%.",
        "The parser is associated with a 12% reduction in manual correction time in a user study with five editors.",
        "The method fails on scanned pages that have no text layer.",
        "The system achieves 92.0% accuracy on single-column documents.",
        "The proposed pipeline produces 1.2% fewer reading-order errors than the baseline on dense tables.",
        "The parser enables reliable extraction of references from two-column PDFs, with 98.1% title recall.",
        "The method outperforms the baseline when columns contain spanning equations.",
    ]),
    ("4 Discussion", [
        "The results show that line geometry is sufficient for clean digital PDFs.",
        "The parser does not require a language model and therefore runs on commodity hardware.",
        "Accuracy is lower for pages with spanning figures because a figure can split a column into several bands.",
        "The method is not evaluated on handwritten annotations or low-resolution scans.",
        "The table detector depends on ruling lines and may miss tables without visible borders.",
        "The system may confuse a narrow figure caption with a column gutter in unusual layouts.",
    ]),
    ("5 Conclusion", [
        "We conclude that a geometry-aware parser can recover reading order and table structure from scientific PDFs.",
        "The parser achieves 97.4% accuracy on two-column articles and 94.1% on three-column articles.",
        "The method reduces table errors by 38% and memory use by 21% relative to the baseline.",
        "Future work should evaluate the parser on scanned documents and multilingual papers.",
    ]),
    ("References", [
        "[1] A. Researcher. Reading order in digital documents. Journal of Example Studies, 2024.",
        "[2] B. Coauthor. Table structure recognition. Proceedings of Example Conference, 2025.",
        "[3] C. Writer. Layout analysis with geometry. Example Press, 2023.",
    ]),
]


def add_paragraph(page, y: float, text: str, size: float = 9.5) -> tuple:
    width = 510
    height = max(28, (len(text) / 95 + 1) * (size * 1.45))
    if y + height > page.rect.height - 45:
        return page, y, False
    rect = fitz.Rect(55, y, 55 + width, y + height)
    rc = page.insert_textbox(rect, text, fontsize=size, fontname="helv", align=0)
    if rc < 0:
        return page, y, False
    return page, y + height + 8, True


def main() -> None:
    os.makedirs(CASE, exist_ok=True)
    doc = fitz.open()
    page = doc.new_page()
    doc.set_metadata({"title": TITLE, "author": AUTHORS, "subject": "Example Journal", "creator": "nanopub-fixture"})
    page.insert_text((55, 70), TITLE, fontsize=13.5, fontname="helv", color=(0, 0, 0))
    y = 92.0
    page.insert_textbox(fitz.Rect(55, y, 565, y + 16), AUTHORS, fontsize=9, fontname="helv", align=0)
    y += 18
    page.insert_textbox(fitz.Rect(55, y, 565, y + 16), f"Example Journal 12(3), 2026 · DOI: {DOI}", fontsize=8, fontname="helv", align=0)
    y += 24

    for heading, paragraphs in SECTIONS:
        size = 12 if heading in ("Abstract",) or heading[0].isdigit() else 10.5
        page, y, ok = add_paragraph(page, y, heading, size=size)
        if not ok:
            page = doc.new_page(); y = 55
            page, y, ok = add_paragraph(page, y, heading, size=size)
        for text in paragraphs:
            page, y, ok = add_paragraph(page, y, text, size=9.5)
            if not ok:
                page = doc.new_page(); y = 55
                page, y, ok = add_paragraph(page, y, text, size=9.5)

    out = os.path.join(CASE, "paper.pdf")
    doc.save(out)
    doc.close()

    case = {
        "case_id": "sample-nanopub-001",
        "task": "Extract falsifiable scientific assertions with minimal evidence and source provenance.",
        "output_contract": ["case_id", "status", "paper", "assertions", "evidence", "sources", "qa", "uncertainty"],
    }
    with open(os.path.join(CASE, "case.json"), "w", encoding="utf-8") as fh:
        import json
        json.dump(case, fh, ensure_ascii=False, indent=2)
    with open(os.path.join(CASE, "task.md"), "w", encoding="utf-8") as fh:
        fh.write("# Task\n\nExtract nanopublications from the paper. Every assertion needs a page/bbox quote and provenance.\n")
    print(out)


if __name__ == "__main__":
    main()
