#!/usr/bin/env python
"""Verify that the supplied files are byte-for-byte what they were when the work started.

    python scripts/check_sources.py

SOURCES.sha256 lists the photograph folders as `PB-Lect29-30`, `PB-Vorl1927` and `PB-Lect34LogKalk`; on
disk two of the names contain a character that does not survive in a text file (it stands for `/` and
`?`), so a folder is found by its letters and digits.
Exit status 1 if any file is missing or differs.
"""
import hashlib, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_alnum = lambda t: re.sub(r"[^A-Za-z0-9]", "", t)
FOLDERS = {_alnum(d): d for d in os.listdir(ROOT) if d.startswith("PB-") and os.path.isdir(f"{ROOT}/{d}")}
ok = bad = 0
for line in open(f"{ROOT}/SOURCES.sha256", encoding="utf-8"):
    if not line.strip():
        continue
    want, name = line.rstrip("\n").split("  ", 1)
    path = f"{ROOT}/{name}"
    if not os.path.exists(path) and name.startswith("PB-") and "/" in name:
        d, rest = name.split("/", 1)
        path = f"{ROOT}/{FOLDERS.get(_alnum(d), d)}/{rest}"
    if not os.path.exists(path):
        print("MISSING ", name); bad += 1; continue
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    if h.hexdigest() == want:
        ok += 1
    else:
        print("CHANGED ", name); bad += 1
print(f"{ok} supplied files unchanged; {bad} missing or changed")
sys.exit(1 if bad else 0)
