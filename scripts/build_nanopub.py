#!/usr/bin/env python3
"""CLI: scientific PDF -> nanopublication JSON / JSON-LD / JSONL."""
from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import sys
import time
from typing import Any, Dict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from pdfdoc import pipeline  # noqa: E402
from nanopub import load_json, write_json, clean, extract, markdown, jsonld, resolve_contract  # noqa: E402


def load_case(input_dir: str) -> Dict[str, Any]:
    case = load_json(os.path.join(input_dir, "case.json"), {}) or {}
    task = ""
    path = os.path.join(input_dir, "task.md")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            task = fh.read()
    return {"case": case, "task": task}


def overlay(result: Dict[str, Any], supplied: Dict[str, Any]) -> None:
    paper = supplied.get("paper") or supplied.get("paper_card") or {}
    for key, value in paper.items():
        if value not in (None, "", [], {}):
            result["paper"][key] = value
    if supplied.get("assertions"):
        by_statement = {a.get("statement"): a for a in result.get("assertions", [])}
        for item in supplied["assertions"]:
            statement = item.get("statement")
            if statement and statement in by_statement:
                by_statement[statement].update(item)
            elif statement:
                result["assertions"].append(item)
        result["nanopublications"] = result["assertions"]


def main() -> int:
    ap = argparse.ArgumentParser(description="Extract evidence-anchored nanopublications from a scientific PDF")
    ap.add_argument("--input", default="/input")
    ap.add_argument("--work", default="/app/work")
    ap.add_argument("--output", default="/app/output")
    ap.add_argument("--nanopubs", default="", help="optional Agent-authored assertion overlay JSON")
    ap.add_argument("--max-pages", type=int, default=0)
    ap.add_argument("--ocr", default="auto", choices=["auto", "on", "off"])
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    started = time.time()
    os.makedirs(args.work, exist_ok=True)
    os.makedirs(args.output, exist_ok=True)
    loaded = load_case(args.input)
    case, task = loaded["case"], loaded["task"]
    parse_dir = os.path.join(args.work, "parse")

    parse_result = pipeline.run(args.input, parse_dir, table_strategy="auto", ocr=args.ocr,
                                max_pages=args.max_pages or None, verbose=False)
    document = load_json(os.path.join(parse_dir, "document.json"), {}) or {}
    if document.get("blocks"):
        result = extract(document, case)
    else:
        result = {
            "case_id": case.get("case_id", ""),
            "status": "failed",
            "error": parse_result.get("error", "no parsed document"),
            "paper": {},
            "source": {},
            "nanopublications": [],
            "assertions": [],
            "evidence": [],
            "sources": [],
            "qa": {"warnings": [parse_result.get("error", "no parsed document")]},
            "uncertainty": [{"code": "parse_failed", "message": parse_result.get("error", "no parsed document"), "severity": "error"}],
        }

    if args.nanopubs and os.path.exists(args.nanopubs) and result.get("status") != "failed":
        overlay(result, load_json(args.nanopubs, {}) or {})

    result["nanopub_markdown"] = markdown(result)
    result["notes"] = result["nanopub_markdown"]
    result["jsonld"] = jsonld(result)
    result["_run"] = {
        "started_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(started)),
        "duration_s": round(time.time() - started, 2),
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "command": "build_nanopub.py --input %s --work %s --output %s" % (args.input, args.work, args.output),
    }
    result["artifacts"] = [
        "result.json", "nanopublications.json", "nanopublications.jsonld",
        "assertions.jsonl", "paper.json", "evidence.json", "qa.json",
        "document.json", "document.md",
    ]
    result = resolve_contract(result, case)

    for name in ("document.json", "document.md"):
        src = os.path.join(parse_dir, name)
        if os.path.exists(src):
            shutil.copyfile(src, os.path.join(args.output, name))

    write_json(os.path.join(args.output, "result.json"), result)
    write_json(os.path.join(args.output, "nanopublications.json"), result.get("nanopublications", []))
    write_json(os.path.join(args.output, "nanopublications.jsonld"), result.get("jsonld", {}))
    write_json(os.path.join(args.output, "paper.json"), result.get("paper", {}))
    write_json(os.path.join(args.output, "evidence.json"), result.get("evidence", []))
    write_json(os.path.join(args.output, "qa.json"), result.get("qa", {}))
    with open(os.path.join(args.output, "assertions.jsonl"), "w", encoding="utf-8") as fh:
        for item in result.get("assertions", []):
            fh.write(json.dumps(item, ensure_ascii=False) + "\n")
    with open(os.path.join(args.output, "nanopublications.md"), "w", encoding="utf-8") as fh:
        fh.write(result.get("nanopub_markdown", ""))

    if not args.quiet:
        print(json.dumps({
            "status": result.get("status"),
            "pages": document.get("page_count", 0),
            "assertions": len(result.get("assertions", [])),
            "with_evidence": result.get("qa", {}).get("assertions_with_evidence", 0),
            "quote_fidelity": result.get("qa", {}).get("quote_fidelity", 0),
            "source_completeness": result.get("qa", {}).get("source_completeness", 0),
            "out": args.output,
        }, ensure_ascii=False))
    return 0 if result.get("status") in ("success", "partial") else 2


if __name__ == "__main__":
    raise SystemExit(main())
