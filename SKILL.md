---
name: nanopublication-evidence
description: Turn a scientific PDF into evidence-anchored nanopublications — independently checkable assertions, each with a verbatim minimal quote, page, bbox, section and paper provenance, exported as JSON, JSON-LD and JSONL.
---

# Nanopublication: evidence-anchored scientific reading

This Skill reads one scientific PDF and returns a machine-readable set of
**nanopublications**. Each nanopublication is one claim that can be checked as
true or false, not a paragraph pasted into an "assertion" field. Every claim
keeps the exact sentence it came from, the page, bounding box, block id,
section id and the paper's source metadata.

## When to use

Use this Skill when a task asks for one or more of:

- splitting a paper's prose into atomic scientific claims;
- binding each claim to a minimal supporting quote and a page/bbox anchor;
- recording paper, author, year, DOI and source hash for traceability;
- exporting assertions as JSON, JSON-LD or JSONL for another program;
- checking claim granularity, evidence coverage, quote fidelity or missing
  source fields.

Do not use it to invent claims from a title, abstract or domain label. The PDF
is the only factual source; fields that are absent stay absent and are reported
in `qa` and `uncertainty`.

## Inputs

The evaluator supplies:

| Path | Required | Meaning |
|---|---|---|
| `/input/case.json` | recommended | `case_id`, optional `output_contract`, optional title/year hints |
| `/input/task.md` | optional | The reading instruction; kept as context, not as evidence |
| `/input/*.pdf` | yes | Exactly one scientific PDF (text layer preferred) |

`output_contract` may be either a list of field names or an object with a
`fields` list. The Skill always emits its canonical superset and records how
each requested field was resolved in `_contract_resolution`.

## Quick start

```bash
python /skills/weekly-skill/scripts/build_nanopub.py \
  --input /input \
  --work /app/work \
  --output /app/output
```

When run from the Skill directory, the shorter form is equivalent:

```bash
python scripts/build_nanopub.py --input /input --work /app/work --output /app/output
```

The command prints a one-line JSON summary and writes `/app/output/result.json`.
It also writes the derived artifacts listed below, so a partial run is still
inspectable.

## Outputs

`/app/output/result.json` is the contract file. Its canonical fields are:

| Field | Content |
|---|---|
| `case_id` | Echo of the input `case_id`, never replaced by a generated id |
| `status` | `success`, `partial`, `failed` or `refused`, with an honest reason |
| `paper` | title, authors, year, DOI, venue, source file, SHA-256, page count |
| `source` | same provenance in a compact source record |
| `nanopublications` | one object per assertion, with `assertion`, `evidence`, `provenance`, `confidence` |
| `assertions` | flat assertion list used by most downstream consumers |
| `evidence` | evidence-only view keyed by assertion id |
| `sources` | source records that can be cited or deduplicated |
| `qa` | counts, coverage, fidelity, relation distribution, flags, warnings |
| `uncertainty` | explicit missing fields, parse limits, weak evidence and low counts |
| `relation_vocabulary` | the controlled predicate list and its definitions |
| `jsonld` | JSON-LD graph with a `@context` and one node per nanopublication |
| `nanopub_markdown` | human-readable rendering for spot checks |
| `_contract_resolution` | requested contract fields, aliases used, unresolved names |
| `_run` | input/output paths, elapsed time and artifact names |

Additional files written next to `result.json`:

- `nanopublications.json` — full nanopublication list;
- `nanopublications.jsonld` — JSON-LD export;
- `assertions.jsonl` — one assertion per line;
- `paper.json`, `evidence.json`, `qa.json`;
- `document.json` and `document.md` — parsed document model and reading order.

## Method in one page

1. **Parse the actual PDF.** `pdfdoc.pipeline` extracts text blocks, tables,
   figures, formulas, section headings and reading order. Scanned pages use OCR
   only when a backend is installed; otherwise they are reported as
   `no_text_layer`.
2. **Build evidence segments.** Only body paragraphs and abstracts become
   candidate segments. Headings, references, captions and formulas are kept in
   `document.json` but are not used as assertion sources.
3. **Rank by section role.** Abstract, results, conclusion and discussion carry
   more weight than method, introduction and other sections. This keeps
   method-only descriptions from crowding out findings.
4. **Split into atomic claims.** Sentences are split at safe boundaries;
   semicolons and explicit contrast clauses are split only when each side has
   its own relation cue. One sentence yields at most one assertion, and the
   assertion's `statement` is the exact sentence.
5. **Extract a controlled triple.** The earliest relation cue in the main
   clause becomes the predicate. The subject is the text before it; the object
   is the text after it. Framing such as "we show that" and introductory
   phrases are removed from the triple, never from the quote.
6. **Bind minimal evidence.** The evidence is the exact sentence, with its
   page, bbox, block id, segment id, section id, section title and section
   role. `minimal_span` is true only when the quote is the full sentence from
   one parsed segment.
7. **Score confidence and flags.** Confidence combines relation explicitness,
   numeric support, directness of the section, subject specificity and quality
   flags. Flags are diagnostic, not a substitute for review.
8. **Deduplicate and QA.** Normalized duplicate statements are removed;
   coverage, quote fidelity, source completeness and relation distribution are
   computed; absent metadata becomes a warning and an uncertainty record.
9. **Resolve the contract.** Requested fields are mapped to canonical fields by
   name and aliases. Unknown requested names are emitted as `null` and listed
   in `_contract_resolution.unresolved`; they are never silently dropped.

## Controlled relation vocabulary

`outperforms`, `improves`, `reduces`, `achieves`, `associated_with`, `causes`,
`enables`, `requires`, `uses`, `defines`, `measures`, `introduces`, `reports`.

The vocabulary is deliberately small. If no cue matches, the sentence is not
forced into an assertion. See `references/field_dictionary.md` for the exact
meaning of each predicate and field.

## Quality rules

- **Quote fidelity is mandatory.** `evidence.quote` must be a verbatim
  substring of the parsed segment. Never paraphrase it.
- **One claim per assertion.** Do not put two independent findings into one
  object. The splitter handles semicolons and explicit contrasts; a human or
  Agent can merge only when the source sentence truly states one claim.
- **Keep conditions.** Conditions such as "on two-column pages" or "for the
  base model" belong in `conditions`, not silently dropped.
- **Do not overstate.** Hedged language (`may`, `suggest`, `could`) lowers
  confidence and is flagged. A correlation is `associated_with`, not `causes`.
- **Absence is data.** Missing authors, year or DOI are reported in `qa` and
  `uncertainty`; never fill them from a guess or from the domain label.

## Failure handling

| Situation | Behavior |
|---|---|
| no PDF in input | `status=failed`, `error=no_pdf`, contract file still written |
| PDF has no text layer and OCR unavailable | `status=partial`, `uncertainty` contains `no_text_layer` |
| PDF is malformed / truncated | `status=failed`, `error=parse_failed`; no invented text |
| fewer than three assertions | `status=partial`; `qa.warnings` and `uncertainty` explain |
| requested field has no canonical equivalent | field is `null`; listed in `_contract_resolution.unresolved` |
| evidence quote cannot be located | quote fidelity drops below 1.0 and a warning is added |

If the run fails, the Skill still writes `result.json` with the original
`case_id`, an honest status and the failure reason. A partial result must state
its limits; it must not be presented as complete.

## Minimal example

Input `case.json`:

```json
{
  "case_id": "demo-001",
  "output_contract": ["case_id", "status", "paper", "assertions", "evidence", "sources", "qa"]
}
```

Call:

```bash
python scripts/build_nanopub.py --input examples/sample_case --work /tmp/work --output /tmp/out
```

The example output in `examples/sample_output/result.example.json` is a **three-claim
illustration only**, generated from the synthetic demo paper. It is not an
official case result and must not be submitted as one.

## Limits

- The extractor is heuristic and optimized for English scientific prose with a
  text layer. It is not a full semantic parser.
- Tables and figures are parsed and exposed in `document.json`, but assertions
  are extracted from body prose; a table-only claim may be missed.
- OCR quality depends on the optional backend and page image quality.
- Very long sentences can produce a long object. The quote remains exact; the
  triple may need human review.
- The Skill does not verify a claim against the world, only against the paper.

## Maintenance

- Version: `1.0.0`.
- Core extraction: `scripts/nanopub.py`.
- CLI and contract resolution: `scripts/build_nanopub.py`.
- Parser: `scripts/pdfdoc/` (vendored, MIT-style internal copy; see
  `references/method.md`).
- Tests: `tests/test_nanopub.py` (unit tests) and `tests/make_sample.py`
  (synthetic three-page paper generator).

