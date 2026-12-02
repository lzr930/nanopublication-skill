# EXAMPLE ONLY — synthetic demo, not an official case result

# Nanopublications: Geometry-Aware Reading Order and Table Reconstruction for Scientific PDFs

- Authors: A. Researcher, B. Coauthor and C. Writer
- Year: 2026
- DOI: 10.1234/example.2026.001
- Source SHA-256: `1aa7d1c0426e09b701524fa512269b03d543f5d0b27debe85e46853924c56aee`
- Status: `success`
- Assertions: `23`

## Assertions

### np:f35f6ede73cc7fb7 · parser — achieves → 97.4% paragraph-order accuracy on the 120 two-column articles

The parser achieves 97.4% paragraph-order accuracy on the 120 two-column articles.

- Evidence: p.2 bbox=[55.0, 164.14, 416.67, 177.2] section=`3 Results`
- Evidence type: `direct`; confidence: `0.9`
- Conditions: on the 120 two-column articles

### np:24e4b3a182c9338c · system — outperforms → baseline on three-column layouts, with an accuracy of 94.1% versus 88.6%

The system outperforms the baseline on three-column layouts, with an accuracy of 94.1% versus 88.6%.

- Evidence: p.2 bbox=[55.0, 200.14, 494.3, 213.2] section=`3 Results`
- Evidence type: `direct`; confidence: `0.9`
- Conditions: on three-column layouts; with an accuracy of 94

### np:21817ddd3372fc4e · table module — achieves → F1 score of 0.91 on merged-header tables

The table module attains an F1 score of 0.91 on merged-header tables.

- Evidence: p.2 bbox=[55.0, 236.42, 354.93, 249.47] section=`3 Results`
- Evidence type: `direct`; confidence: `0.9`
- Conditions: on merged-header tables

### np:a9b3661fb8723617 · parser — improves → recall for merged cells from 0.74 to 0.89

The parser improves recall for merged cells from 0.74 to 0.89.

- Evidence: p.2 bbox=[55.0, 272.42, 314.76, 285.47] section=`3 Results`
- Evidence type: `direct`; confidence: `0.9`
- Conditions: for merged cells from 0

### np:a524039cf28fc7e4 · method — reduces → memory use by 21% relative to the baseline

The method reduces memory use by 21% relative to the baseline.

- Evidence: p.2 bbox=[55.0, 308.42, 331.68, 321.47] section=`3 Results`
- Evidence type: `direct`; confidence: `0.9`

### np:a3af713168d1b188 · Performance — reduces → accuracy falling to 91.2%

Performance decreases when a full-width figure interrupts a column, with accuracy falling to 91.2%.

- Evidence: p.2 bbox=[55.0, 344.42, 472.11, 357.47] section=`3 Results`
- Evidence type: `direct`; confidence: `0.82`
- Conditions: when a full-width figure interrupts a column, with accuracy falling to 91.2%; when a full-width figure interrupts a column; with accuracy falling to 91
- Flags: object_is_condition

### np:815acb472256f123 · parser — associated_with → a 12% reduction in manual correction time in a user study with five editors

The parser is associated with a 12% reduction in manual correction time in a user study with five editors.

- Evidence: p.2 bbox=[55.0, 380.55, 493.23, 393.6] section=`3 Results`
- Evidence type: `direct`; confidence: `0.9`
- Conditions: with a 12% reduction in manual correction time in a user study with five editors

### np:72c35e4fdcdf0e5f · system — achieves → 92.0% accuracy on single-column documents

The system achieves 92.0% accuracy on single-column documents.

- Evidence: p.2 bbox=[55.0, 453.7, 340.64, 466.75] section=`3 Results`
- Evidence type: `direct`; confidence: `0.9`
- Conditions: on single-column documents

### np:dfae557f90fbf85d · parser — enables → reliable extraction of references from two-column PDFs, with 98.1% title recall

The parser enables reliable extraction of references from two-column PDFs, with 98.1% title recall.

- Evidence: p.2 bbox=[55.0, 525.69, 468.39, 538.75] section=`3 Results`
- Evidence type: `direct`; confidence: `0.9`
- Conditions: with 98

### np:a0b6d4cb5d8062ba · parser — achieves → 97.4% accuracy on two-column articles and 94.1% on three-column articles

The parser achieves 97.4% accuracy on two-column articles and 94.1% on three-column articles.

- Evidence: p.3 bbox=[55.0, 200.44, 463.13, 213.49] section=`5 Conclusion`
- Evidence type: `direct`; confidence: `0.9`
- Conditions: on two-column articles and 94; on three-column articles

### np:b57d2effe222be77 · method — reduces → table errors by 38% and memory use by 21% relative to the baseline

The method reduces table errors by 38% and memory use by 21% relative to the baseline.

- Evidence: p.3 bbox=[55.0, 236.44, 435.17, 249.49] section=`5 Conclusion`
- Evidence type: `direct`; confidence: `0.9`

### np:0625f97b05122f28 · parser — improves → paragraph-order accuracy from 82.1% to 97.4% on a benchmark of 120 two-column articles

The parser improves paragraph-order accuracy from 82.1% to 97.4% on a benchmark of 120 two-column articles.

- Evidence: p.1 bbox=[55.0, 245.45, 531.77, 258.5] section=`Abstract`
- Evidence type: `direct`; confidence: `0.9`
- Conditions: on a benchmark of 120 two-column articles

### np:d53a69c45740f283 · table module — reduces → merged-cell errors by 38% compared with a rule-based baseline

The table module reduces merged-cell errors by 38% compared with a rule-based baseline.

- Evidence: p.1 bbox=[55.0, 282.74, 439.37, 295.79] section=`Abstract`
- Evidence type: `direct`; confidence: `0.9`
- Conditions: compared with a rule-based baseline

### np:d4de0cb678d82a5b · system — achieves → mean latency of 1.8 seconds per page on a single CPU

The system achieves a mean latency of 1.8 seconds per page on a single CPU.

- Evidence: p.1 bbox=[55.0, 318.74, 389.77, 331.79] section=`Abstract`
- Evidence type: `direct`; confidence: `0.9`
- Conditions: on a single CPU

### np:173fdbc7903ed311 · method — outperforms → baseline when columns contain spanning equations

The method outperforms the baseline when columns contain spanning equations.

- Evidence: p.2 bbox=[55.0, 561.82, 397.17, 574.88] section=`3 Results`
- Evidence type: `direct`; confidence: `0.75`
- Conditions: when columns contain spanning equations
- Flags: no_numeric_value

### np:d9f19c5a7e55f9c7 · parser — requires → language model

The parser does not require a language model and therefore runs on commodity hardware.

- Evidence: p.2 bbox=[55.0, 669.82, 437.29, 682.88] section=`4 Discussion`
- Evidence type: `indirect`; confidence: `0.65`
- Conditions: on commodity hardware
- Flags: indirect_evidence, negation, no_numeric_value

### np:d8ca1654cec9ebb0 · Accuracy — reduces → pages with spanning figures because a figure can split a column into several bands

Accuracy is lower for pages with spanning figures because a figure can split a column into several bands.

- Evidence: p.2 bbox=[55.0, 705.82, 496.94, 718.88] section=`4 Discussion`
- Evidence type: `indirect`; confidence: `0.65`
- Conditions: for pages with spanning figures because a figure can split a column into several bands
- Flags: indirect_evidence, no_numeric_value

### np:2cb41777058d7cd1 · table detector — requires → ruling lines

The table detector depends on ruling lines and may miss tables without visible borders.

- Evidence: p.3 bbox=[55.0, 55.0, 420.38, 68.05] section=`4 Discussion`
- Evidence type: `indirect`; confidence: `0.57`
- Conditions: on ruling lines and may miss tables without visible borders
- Flags: indirect_evidence, no_numeric_value, tentative_language

### np:aee4654b915178e3 · study — introduces → geometry-aware parser that reconstructs reading order from line bounding boxes and column gutters

We present a geometry-aware parser that reconstructs reading order from line bounding boxes and column gutters.

- Evidence: p.1 bbox=[55.0, 207.58, 539.18, 220.63] section=`Abstract`
- Evidence type: `direct`; confidence: `0.5`
- Flags: generic_subject, no_numeric_value

### np:e77d697031ccbd95 · study — reports → line geometry is sufficient for clean digital PDFs

The results show that line geometry is sufficient for clean digital PDFs.

- Evidence: p.2 bbox=[55.0, 633.82, 350.14, 646.88] section=`4 Discussion`
- Evidence type: `indirect`; confidence: `0.32`
- Conditions: for clean digital PDFs
- Flags: generic_subject, indirect_evidence, weak_relation, no_numeric_value

### np:0ebf5b8272182df9 · pipeline — uses → three stages: line extraction, gutter detection and paragraph assembly

The proposed pipeline uses three stages: line extraction, gutter detection and paragraph assembly.

- Evidence: p.1 bbox=[55.0, 616.67, 471.1, 629.72] section=`2 Methods`
- Evidence type: `indirect`; confidence: `0.65`
- Flags: indirect_evidence, no_numeric_value

### np:51f948d3d4abce10 · parser — uses → bounding-box geometry to identify vertical gutters that no narrow line crosses

The parser uses bounding-box geometry to identify vertical gutters that no narrow line crosses.

- Evidence: p.1 bbox=[55.0, 652.67, 452.58, 665.72] section=`2 Methods`
- Evidence type: `indirect`; confidence: `0.65`
- Flags: indirect_evidence, no_numeric_value

### np:14ae1952346519a1 · method — requires → no manual column annotations and no language-specific training data

The method requires no manual column annotations and no language-specific training data.

- Evidence: p.1 bbox=[55.0, 688.67, 440.47, 701.72] section=`2 Methods`
- Evidence type: `indirect`; confidence: `0.65`
- Flags: indirect_evidence, negation, no_numeric_value
