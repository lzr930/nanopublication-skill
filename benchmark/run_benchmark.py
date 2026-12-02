#!/usr/bin/env python3
"""Run the local benchmark cases that have a paper.pdf.

The benchmark cases are optional local fixtures. Cases without a PDF are
reported as skipped; no result is fabricated for them.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "benchmark" / "cases"
OUT = ROOT / "benchmark" / "results.json"


def main() -> int:
    rows = []
    for case_dir in sorted(p for p in CASES.iterdir() if p.is_dir()):
        pdf = case_dir / "paper.pdf"
        if not pdf.exists():
            rows.append({"case": case_dir.name, "status": "skipped", "reason": "paper.pdf not bundled"})
            continue
        out_dir = ROOT / "benchmark" / "_out" / case_dir.name
        work_dir = ROOT / "benchmark" / "_work" / case_dir.name
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "build_nanopub.py"),
             "--input", str(case_dir), "--work", str(work_dir), "--output", str(out_dir)],
            check=False, capture_output=True, text=True,
        )
        result_path = out_dir / "result.json"
        if result_path.exists():
            result = json.loads(result_path.read_text(encoding="utf-8"))
            qa = result.get("qa", {})
            rows.append({
                "case": case_dir.name,
                "status": result.get("status"),
                "assertions": qa.get("assertion_count", 0),
                "evidence_coverage": qa.get("evidence_coverage", 0),
                "quote_fidelity": qa.get("quote_fidelity", 0),
                "returncode": proc.returncode,
            })
        else:
            rows.append({"case": case_dir.name, "status": "failed", "reason": "no result.json", "returncode": proc.returncode})
    summary = {
        "scope": "local benchmark, not the platform hidden cases",
        "cases": rows,
        "checked": sum(1 for r in rows if r.get("status") in ("success", "partial")),
        "skipped": sum(1 for r in rows if r.get("status") == "skipped"),
    }
    OUT.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
