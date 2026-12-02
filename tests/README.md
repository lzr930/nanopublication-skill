# Tests
`test_nanopub.py` covers relation order, main-clause normalization, numeric
values, negation, metadata extraction and an optional end-to-end sample run.

Generate the synthetic PDF first:

```bash
python tests/make_sample.py
python tests/test_nanopub.py -v
```

The end-to-end test skips cleanly when the synthetic PDF is absent. It never
uses a hidden case or a precomputed answer.
