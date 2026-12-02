# Output contract

## File

Write `/app/output/result.json` as UTF-8 JSON. Also write the derived
`nanopublications.json`, `nanopublications.jsonld`, `assertions.jsonl`,
`paper.json`, `evidence.json`, `qa.json`, `document.json` and `document.md`.
The contract file is valid even when the run is `partial` or `failed`.

## Required fields

| Field | Type | Rule |
|---|---|---|
| `case_id` | string | Copy the input id verbatim; never replace it |
| `status` | string | One of `success`, `partial`, `failed`, `refused` |
| `paper` | object | Paper provenance; empty strings for absent fields |
| `assertions` | array | Atomic assertions with `assertion`, `evidence`, `provenance`, `confidence` |
| `evidence` | array | Evidence projection with page/bbox |
| `sources` | array | Source records |
| `qa` | object | Coverage and warnings |
| `uncertainty` | array | Explicit limits |

`nanopublications` is the same list as `assertions` in the full nanopublication
shape. `source`, `relation_vocabulary`, `nanopub_markdown`, `jsonld`, `_run`,
`artifacts` and `_contract_resolution` are canonical extras.

## Contract resolution

`output_contract` may be:

```json
["case_id", "status", "paper", "assertions"]
```

or:

```json
{"fields": ["case_id", "status", "paper", "assertions"]}
```

Each requested name is normalized (lowercase, spaces to underscores) and matched
to a canonical name or alias. A resolved field is copied under the original
requested name. An unknown name is emitted as `null` and listed in
`_contract_resolution.unresolved`; it is never silently dropped.

## Invariants

1. `case_id` is present even when parsing fails.
2. `status=failed` has `error` and at least one `uncertainty` item.
3. Every assertion has a non-empty `statement` and `evidence.quote`.
4. Every evidence quote is a verbatim substring of the parsed segment.
5. No missing metadata is invented.
6. JSON-LD has `@context` and one node per assertion.
7. JSONL has one JSON object per line and no header.

## Failure output

A failed run still writes the contract file:

```json
{
  "case_id": "case-001",
  "status": "failed",
  "error": "no_pdf",
  "paper": {},
  "assertions": [],
  "evidence": [],
  "sources": [],
  "qa": {"warnings": ["no PDF found"]},
  "uncertainty": [{"code": "no_pdf", "message": "no PDF found in input", "severity": "error"}],
  "_contract_resolution": {"fields": ["case_id", "status"], "unresolved": []}
}
```
