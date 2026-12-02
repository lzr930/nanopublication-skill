# Nanopublication Skill

Evidence-anchored scientific reading for one PDF. The Skill turns body prose
into atomic, checkable claims and returns JSON/JSON-LD/JSONL that another
program can parse without cleaning.

## What it does

- Parses the actual PDF into blocks, sections, tables, figures and formulas.
- Splits body prose into sentences and safe claim-level clauses.
- Extracts a controlled triple: subject, predicate, object, conditions and
  polarity.
- Binds every assertion to its exact source sentence, page, bbox, block id,
  segment id and section.
- Records paper, authors, year, DOI, file name and SHA-256.
- Computes coverage, quote fidelity, source completeness and quality flags.
- Resolves the case's `output_contract` without dropping unknown fields.

## Install

```bash
python -m pip install -r requirements.txt
```

OCR is optional. Install `requirements-ocr.txt` only when scanned PDFs must be
read; the base install still reports `no_text_layer` honestly.

## Run

```bash
python scripts/build_nanopub.py \
  --input /input \
  --work /app/work \
  --output /app/output
```

Input directory contains `case.json`, optional `task.md`, and exactly one PDF.
The contract file is `/app/output/result.json`.

Local demo:

```bash
python tests/make_sample.py
python scripts/build_nanopub.py \
  --input tests/sample_case \
  --work tests/_work \
  --output tests/_out
```

The demo paper is synthetic and exists only to exercise the interface. Its
output is **not** an official case result.

## Input contract

`case.json` is read as a JSON object. `case_id` is copied verbatim. If it is
absent, `case-unknown` is used and a warning is recorded. `output_contract` may
be a list or `{"fields": [...]}`.

## Output contract

`result.json` always contains the canonical superset: `case_id`, `status`,
`paper`, `source`, `nanopublications`, `assertions`, `evidence`, `sources`,
`qa`, `uncertainty`, `relation_vocabulary`, `nanopub_markdown`, `notes`,
`jsonld`, `_run`, `artifacts`, `_contract_resolution`.

Each assertion has:

```json
{
  "id": "np:...",
  "ordinal": 1,
  "statement": "exact source sentence",
  "assertion": {
    "subject": {"label": "...", "entity_type": "method"},
    "predicate": "achieves",
    "object": {"label": "...", "entity_type": "metric", "value": "97.4%"},
    "conditions": ["..."],
    "polarity": "positive",
    "relation_type": "achieves"
  },
  "evidence": {
    "quote": "exact source sentence",
    "page": 2,
    "bbox": [x0, y0, x1, y1],
    "block_id": "p2-b0003",
    "seg_id": "S004",
    "section_id": "sec09",
    "section_title": "Results",
    "section_role": "results",
    "evidence_type": "direct",
    "minimal_span": true
  },
  "provenance": {"paper": {}, "section": {}, "source_sha256": "..."},
  "confidence": {"score": 0.9, "basis": ["explicit_relation"], "flags": []},
  "quality_flags": []
}
```

See `references/field_dictionary.md` for every field and predicate.

## How the triple is built

The earliest relation cue in the main clause wins. This prevents a subordinate
"which uses ..." from outranking the main verb. Introductory phrases such as
"In this work," and contrast clauses beginning with "While" are removed from
the triple, but the quote remains the full original sentence. If no cue
matches, no assertion is emitted.

Subject/object cleanup removes articles, framing, trailing auxiliaries and
duplicated clauses. It never rewrites the evidence quote.

## Quality and limits

The extractor is heuristic, English-oriented and prose-first. It does not
perform full semantic parsing, table-only claim extraction or external fact
checking. Long or poorly ordered PDFs can yield long objects; the flags
(`long_object`, `generic_subject`, `object_is_condition`, `weak_relation`)
tell a reviewer where to look. Missing metadata is never invented.

## Files

| Path | Purpose |
|---|---|
| `SKILL.md` | Agent-facing instructions and contract |
| `scripts/nanopub.py` | extraction, evidence binding, QA, JSON-LD |
| `scripts/build_nanopub.py` | CLI and contract resolution |
| `scripts/pdfdoc/` | PDF parsing engine |
| `references/` | field dictionary, method notes, troubleshooting |
| `examples/` | synthetic input and a clearly marked example output |
| `tests/` | unit and end-to-end smoke tests |
| `results/selfcheck.json` | latest local self-check, not an official score |
| `benchmark/results.json` | local robustness checks, not hidden cases |

## License and provenance

The PDF parser is a vendored copy of the project's `pdfdoc` engine used by the
author's earlier reading Skill. It is included so the Skill has no undeclared
personal dependency. Runtime dependencies are pinned in `requirements.txt`.
