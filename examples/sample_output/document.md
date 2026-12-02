# EXAMPLE ONLY — synthetic demo paper

**Title:** Geometry-Aware Reading Order and Table Reconstruction for Scientific PDFs

**Authors:** A. Researcher, B. Coauthor and C. Writer

**DOI:** 10.1234/example.2026.001

Example Journal 12(3), 2026 · DOI: 10.1234/example.2026.001

## Abstract

## 1 Introduction

Reading order is a prerequisite for reliable literature search, citation extraction and table understanding.

Existing extractors often sort text by content-stream order, which mixes the left and right columns line by line.

The problem is structural rather than typographic: the order of words on the page differs from the order in the file.

We hypothesize that line geometry provides sufficient information to recover columns without a language model.

This paper asks whether a lightweight geometric parser can match transformer-based layout models on clean PDFs.

## 2 Methods

The proposed pipeline uses three stages: line extraction, gutter detection and paragraph assembly.

The parser uses bounding-box geometry to identify vertical gutters that no narrow line crosses.

The method requires no manual column annotations and no language-specific training data.

The table algorithm applies a line-grid detector to recover merged header cells and row spans.

The formula module preserves equation numbers as separate fields rather than appending them to the formula text.

The parser is implemented in Python and runs on a single CPU core.

We evaluate the parser on 120 two-column articles, 40 three-column articles and 30 single-column articles.

## 3 Results

The parser achieves 97.4% paragraph-order accuracy on the 120 two-column articles.

The system outperforms the baseline on three-column layouts, with an accuracy of 94.1% versus 88.6%.

The table module attains an F1 score of 0.91 on merged-header tables.

The parser improves recall for merged cells from 0.74 to 0.89.

The method reduces memory use by 21% relative to the baseline.

Performance decreases when a full-width figure interrupts a column, with accuracy falling to 91.2%.

The parser is associated with a 12% reduction in manual correction time in a user study with five editors.

The method fails on scanned pages that have no text layer.

The system achieves 92.0% accuracy on single-column documents.

The proposed pipeline produces 1.2% fewer reading-order errors than the baseline on dense tables.

The parser enables reliable extraction of references from two-column PDFs, with 98.1% title recall.

The method outperforms the baseline when columns contain spanning equations.

## 4 Discussion

The results show that line geometry is sufficient for clean digital PDFs.

The parser does not require a language model and therefore runs on commodity hardware.

Accuracy is lower for pages with spanning figures because a figure can split a column into several bands.

The method is not evaluated on handwritten annotations or low-resolution scans.

The table detector depends on ruling lines and may miss tables without visible borders.

The system may confuse a narrow figure caption with a column gutter in unusual layouts.

## 5 Conclusion

We conclude that a geometry-aware parser can recover reading order and table structure from scientific PDFs.

The parser achieves 97.4% accuracy on two-column articles and 94.1% on three-column articles.

The method reduces table errors by 38% and memory use by 21% relative to the baseline.

Future work should evaluate the parser on scanned documents and multilingual papers.

## References
