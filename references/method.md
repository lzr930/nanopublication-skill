# Method notes

## Pipeline

```
PDF
 -> pdfdoc.pipeline.run
    -> document.json (blocks, sections, tables, figures, formulas, references)
 -> build_segments
    -> body paragraphs only, section role and reading order attached
 -> sentence split
    -> safe sentence boundaries; semicolon/contrast split only with two cues
 -> main-clause normalization
    -> drop framing and sentence-initial scope for triple extraction
 -> relation selection
    -> earliest controlled cue in the main clause
 -> subject / object cleanup
    -> articles, auxiliaries, trailing clauses and duplicate objects removed
 -> evidence binding
    -> exact sentence + page + bbox + block + segment + section
 -> confidence + flags
 -> dedupe + QA + contract resolution
 -> result.json / JSON-LD / JSONL
```

## Why earliest relation wins

Pattern-table order is not discourse order. In

> The Transformer allows more parallelization and can reach a new state of the art.

the main predicate is `enables` (`allows`), not `achieves` (`reach`) inside the
second conjunct. The extractor scans all predicates and picks the earliest
match, then cleans the object at `and can`. This keeps the triple aligned with
the main clause.

## Why the quote is not rewritten

The triple is a normalized view. The evidence must stay verbatim so a reviewer
can use PDF search or a bbox viewer. Cleanup is applied only to `subject`,
`object` and `conditions`; `statement` and `evidence.quote` remain the parsed
sentence.

## Section weighting

Candidate score = section weight + evidence bonuses - quality penalties.
Abstract/results/conclusion/discussion are preferred over method/introduction.
The weight is a ranking device, not a truth claim; a method sentence can still
appear when it is the only explicit claim in its section.

## Atomicity

A sentence is one assertion. Semicolons and explicit `while`/`but`/`whereas`
clauses are split only when each side has its own relation cue. This avoids
turning "between A and B" or a list of conditions into separate claims.

## Source identity

`sha256` is computed from the raw PDF bytes. `source_file` is the basename.
Together they identify the exact version even when the title or DOI is missing.
The PDF is never modified.

## Metadata

- Title: PDF metadata, then a `title` block. If metadata appends a two-word
  author plus `∗/†/‡`, the author is split out of the title.
- Authors: metadata `author`, an `authors` block, or page-1 name blocks ending
  in an author symbol.
- Year: a publication-like year on pages 1-2, scored by nearby
  conference/proceedings/journal context; dataset years such as `WMT 2014` are
  down-weighted. PDF creation date is only a fallback.
- DOI: regex `10.xxxx/...` on pages 1-2, metadata subject or title.

## Limits

- No full syntactic parser; the earliest-cue heuristic can misread a
  parenthetical or a passive construction.
- Table/figure claims are not generated; the table and figure objects are in
  `document.json` for a human or a later Agent step.
- Scanned PDFs require optional OCR. Without it, the run is partial, not
  silently empty.
- Non-English papers may produce fewer assertions; the relation vocabulary is
  English.
