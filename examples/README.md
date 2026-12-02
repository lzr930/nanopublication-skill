# Example

`sample_case/case.json` and `sample_case/task.md` are the input contract for a
synthetic three-page paper. Generate its PDF with:

```bash
python tests/make_sample.py
```

Then run:

```bash
python scripts/build_nanopub.py \
  --input tests/sample_case \
  --work /tmp/nanopub-work \
  --output /tmp/nanopub-out
```

`sample_output.example.json` shows three assertions from that synthetic run.
It is **example only** (`"example_only": true`). It is not a fixed evaluation
case and must not be submitted as a formal answer.

The example demonstrates the full chain: statement, subject/predicate/object,
verbatim quote, page/bbox, block and section ids, paper provenance, confidence
basis, quality flags and contract resolution.
