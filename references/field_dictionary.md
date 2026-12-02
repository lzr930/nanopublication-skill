# Field dictionary

## Top-level `result.json`

| Field | Type | Meaning |
|---|---|---|
| `case_id` | string | Input case id, copied verbatim |
| `status` | string | `success`, `partial`, `failed` or `refused` |
| `error` | string, optional | Machine-readable failure code |
| `paper` | object | Paper-level provenance |
| `source` | object | Compact source record for citation |
| `nanopublications` | array | Full nanopublication objects |
| `assertions` | array | Same assertions in a flat list |
| `evidence` | array | Evidence-only projection |
| `sources` | array | Deduplicated source records |
| `qa` | object | Quality metrics and warnings |
| `uncertainty` | array | Explicit limits and missing facts |
| `relation_vocabulary` | object | Predicate definitions |
| `nanopub_markdown` | string | Human-readable rendering |
| `notes` | string | Alias of `nanopub_markdown` for note consumers |
| `jsonld` | object | JSON-LD graph |
| `_run` | object | Paths, timing, input/output summary |
| `artifacts` | array | Files written by the run |
| `_contract_resolution` | object | Requested fields, aliases, unresolved names |

## `paper`

`title`, `authors`, `year`, `doi`, `venue`, `source_file`, `sha256`, `pages`.

Values are extractive. `authors` is a comma-separated string. `sha256` is the
hash of the input PDF bytes. A missing field is an empty string, never a guess.

## Assertion

| Field | Meaning |
|---|---|
| `id` | Stable `np:` id derived from paper hash + normalized statement |
| `ordinal` | 1-based order after filtering |
| `statement` | Exact source sentence |
| `assertion.subject.label` | Entity that carries the claim |
| `assertion.subject.entity_type` | `method`, `data`, `metric`, `finding` or `concept` |
| `assertion.predicate` | Controlled predicate |
| `assertion.object.label` | Outcome, comparison target or related entity |
| `assertion.object.entity_type` | Same type set as subject |
| `assertion.object.value` | First numeric value found in the object or sentence, if any |
| `assertion.conditions` | Explicit scope: dataset, setting, population, comparison |
| `assertion.polarity` | `positive`, `negative` or `neutral` |
| `assertion.relation_type` | Same as predicate, for consumers that prefer a typed field |

## Evidence

| Field | Meaning |
|---|---|
| `quote` | Verbatim sentence; must be a substring of the parsed segment |
| `page` | 1-based PDF page |
| `bbox` | `[x0, y0, x1, y1]` in PDF points |
| `block_id` | Parser block id, e.g. `p2-b0007` |
| `seg_id` | Extraction segment id, e.g. `S012` |
| `section_id` | Parser section id |
| `section_title` | Section heading as parsed |
| `section_role` | `abstract`, `results`, `conclusion`, `discussion`, `method`, `introduction` or `other` |
| `evidence_type` | `direct` for abstract/results/conclusion; `indirect` otherwise |
| `minimal_span` | True when the quote is the exact full sentence from one segment |

## Provenance

`paper` is the paper object; `section` repeats id, title, path and role;
`source_file` and `source_sha256` allow the exact PDF to be found again.

## Confidence

`score` is in `[0.20, 0.95]`. `basis` lists the positive signals used:
`explicit_relation`, `numeric_value`, `direct_section`, `specific_subject`.
`flags` repeats the assertion's quality flags.

## Quality flags

| Flag | Meaning |
|---|---|
| `generic_subject` | Subject is `study`, `it`, `they` or absent |
| `object_missing` | No object span survived cleanup |
| `object_is_condition` | Object began with a scope phrase; the scope was moved to `conditions` |
| `weak_relation` | `reports` or another low-specificity predicate |
| `indirect_evidence` | Evidence came from method/introduction/other, not a finding section |
| `no_numeric_value` | No number in the sentence; not an error, but lowers support |
| `negation` | Negation was detected in subject or object |
| `tentative_language` | `may`, `suggest`, `could`, etc. |
| `long_subject` / `long_object` | Span exceeded a readability threshold |
| `overbroad` | Claim has no scope and no numeric support |

## Predicates

| Predicate | Use when the source says |
|---|---|
| `outperforms` | better/faster/superior than a named baseline |
| `improves` | an increase in a metric or quality |
| `reduces` | a decrease in errors, cost, time or another quantity |
| `achieves` | a result or level was reached |
| `associated_with` | correlation or association, not causation |
| `causes` | explicit causal language |
| `enables` | makes an outcome possible |
| `requires` | a dependency or necessary condition |
| `uses` | a method, dataset, component or setting is employed |
| `defines` | a term or method is named/defined |
| `measures` | a quantity is measured or estimated |
| `introduces` | the work presents a new method/artifact |
| `reports` | a finding is reported without a sharper relation |

## `qa`

`assertion_count`, `assertions_with_evidence`, `evidence_coverage`,
`quote_fidelity`, `source_completeness`, `source_fields`, `mean_confidence`,
`relation_distribution`, `flag_counts`, `duplicates_removed`, `warnings`.

`evidence_coverage` is the share of assertions with a quote. It does not by
itself prove the quote supports the claim; review the quote and flags.
`source_completeness` is the share of `title`, `authors`, `year`, `doi` and
`sha256` present.

## `uncertainty`

Each item has `code`, `message` and `severity` (`info`, `warning`, `error`).
Common codes: `missing_title`, `missing_authors`, `missing_year`,
`missing_doi`, `no_text_layer`, `parse_failed`, `low_assertion_count`,
`weak_evidence`, `truncated_pdf`, `ocr_unavailable`.
