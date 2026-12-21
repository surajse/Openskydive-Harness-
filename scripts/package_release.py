#!/usr/bin/env python3
"""Reproducible release packager for OpenSkydive Harness v0.1.0 MVP."""
from __future__ import annotations

from pathlib import Path
import sys
import zipfile


EXCLUDED_DIRS = {".git", "node_modules", "target", ".venv", "venv", "__pycache__", "dist", "build", "runs"}
EXCLUDED_FILES = {".env", ".DS_Store"}
EXCLUDED_SUFFIXES = {".pyc", ".pyo", ".jsonl"}


def package(repo_root: Path, output_zip: Path) -> int:
    output_zip.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with zipfile.ZipFile(output_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(repo_root.rglob("*")):
            if path.is_dir():
                continue
            rel = path.relative_to(repo_root)
            if any(part in EXCLUDED_DIRS for part in rel.parts):
                continue
            if path.name in EXCLUDED_FILES or path.suffix in EXCLUDED_SUFFIXES or path.name.startswith(".env."):
                continue
            zf.write(path, arcname=str(Path("openskydive-harness") / rel))
            count += 1
    return count


if __name__ == "__main__":
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
    out = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else root / "dist" / "openskydive-harness-v0.1.0-mvp.zip"
    n = package(root, out)
    print(f"Packaged {n} files -> {out}")
