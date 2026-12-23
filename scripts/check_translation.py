#!/usr/bin/env python
"""Structural check of transcription/en/*.md against transcription/de/*.md:
same paragraphs, identical formulas, gaps, struck-out spans, doubtful readings, editor notes.

  python scripts/check_translation.py            # all files present in en/
  python scripts/check_translation.py p085 p086  # selected
"""
import os, re, sys
from collections import Counter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def feats(txt):
    paras = [p for p in re.split(r"\n\s*\n", txt.strip()) if p.strip()]
    return dict(
        paragraphs=len(paras),
        formulas=Counter(re.findall(r"\$[^$]*\$", txt)),
        gaps=txt.count("⟨…⟩"),
        struck=len(re.findall(r"~~.+?~~", txt, flags=re.S)),
        doubtful=len(re.findall(r"\[[^\]\[]*\?\]", txt)),
        ednotes=Counter(re.findall(r"\{Ed\.:[^}]*\}", txt)),
    ), paras


def check(name):
    de = open(f"{ROOT}/transcription/de/{name}.md", encoding="utf-8").read()
    ep = f"{ROOT}/transcription/en/{name}.md"
    if not os.path.exists(ep):
        print(f"{name}: MISSING translation"); return False
    en = open(ep, encoding="utf-8").read()
    fd, pd = feats(de)
    fe, pe = feats(en)
    ok = True
    for k in fd:
        if fd[k] != fe[k]:
            ok = False
            if isinstance(fd[k], Counter):
                miss = list((fd[k] - fe[k]).elements())[:4]
                extra = list((fe[k] - fd[k]).elements())[:4]
                print(f"{name}: {k} differ; missing in en: {miss}; not in de: {extra}")
            else:
                print(f"{name}: {k}: de {fd[k]} vs en {fe[k]}")
    if ok and fd["paragraphs"] == fe["paragraphs"]:
        # formulas must also be in the same paragraph
        for i, (a, b) in enumerate(zip(pd, pe)):
            if Counter(re.findall(r"\$[^$]*\$", a)) != Counter(re.findall(r"\$[^$]*\$", b)):
                print(f"{name}: paragraph {i + 1}: formulas differ from the German paragraph"); ok = False
    return ok


if __name__ == "__main__":
    names = sys.argv[1:] or sorted(f[:-3] for f in os.listdir(f"{ROOT}/transcription/en") if f.endswith(".md"))
    bad = [n for n in names if not check(n)]
    print(f"checked {len(names)} files; problems in {len(bad)}: {' '.join(bad)}")
