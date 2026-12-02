# Source layout

`src/run_skill.py` is a thin wrapper around the canonical entrypoint
`scripts/build_nanopub.py`. The wrapper is provided for hosts that expect a
`src/` entrypoint; it does not duplicate extraction logic.

Run the canonical command:

```bash
python scripts/build_nanopub.py --input /input --work /app/work --output /app/output
```
