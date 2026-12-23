#!/usr/bin/env python
"""Verify that the supplied files are byte-for-byte what they were when the work started.

    python scripts/check_sources.py

SOURCES.sha256 lists the photograph folder as `PB-Lect29-30`; on disk its name contains a
character that does not survive in a text file, so the folder is found by pattern.
Exit status 1 if any file is missing or differs.
"""
import glob, hashlib, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
photo_dir = (glob.glob(f"{ROOT}/PB-Lect*/") or [""])[0].rstrip("/")
ok = bad = 0
for line in open(f"{ROOT}/SOURCES.sha256", encoding="utf-8"):
    if not line.strip():
        continue
    want, name = line.rstrip("\n").split("  ", 1)
    path = f"{ROOT}/{name}"
    if not os.path.exists(path) and name.startswith("PB-Lect"):
        path = f"{photo_dir}/{name.split('/', 1)[1]}"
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
