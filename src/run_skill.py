#!/usr/bin/env python3
"""Thin entrypoint so the Skill can be invoked as `python src/run_skill.py`.

The canonical implementation lives in scripts/build_nanopub.py. Keeping one
implementation avoids drift between the Docker entrypoint and an Agent call.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from build_nanopub import main  # noqa: E402

if __name__ == "__main__":
    main()
