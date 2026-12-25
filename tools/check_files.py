#!/usr/bin/env python3
"""Fail if a file in public/files has no details in src/content/files, if details
point at a missing file, or if a file has no license."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
binaries = {p.name for p in (ROOT / "public/files").glob("*") if p.is_file()}
described = set()
problems = []
for meta in (ROOT / "src/content/files").glob("*.yaml"):
    text = meta.read_text(encoding="utf-8")
    m = re.search(r"^file:\s*['\"]?/files/(.+?)['\"]?\s*$", text, re.M)
    if not m:
        problems.append(f"{meta.name}: no 'file:' line")
        continue
    described.add(m.group(1))
    if m.group(1) not in binaries:
        problems.append(f"{meta.name}: points at missing file {m.group(1)}")
    if not re.search(r"^license:\s*\S", text, re.M):
        problems.append(f"{meta.name}: no license")

for name in sorted(binaries - described):
    problems.append(f"public/files/{name}: no details in src/content/files")

for p in problems:
    print("::error::" + p)
print(f"{len(binaries)} files, {len(problems)} problem(s)")
sys.exit(1 if problems else 0)
