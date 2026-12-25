"""Generate the inputs used for the text and optional formula consultations, omitting score references."""

import argparse
import json
import re
import sys
import tarfile
from pathlib import Path


def read(repo, k, model="opus"):
    with tarfile.open(repo / "reports/correct_a1_lmb_text_v1.tar.gz") as f:
        return json.load(f.extractfile(f"a1_lmb/score_{model}_f{k}.json"))


def name(key):
    return f"{key[0]}.{key[1]:02d}"


def formulas(repo):
    sys.path.insert(0, str(repo.resolve() / "src"))
    from alignfmt import load
    from texparse import parse

    blocks = {
        p: b for b in parse(str(repo / "PB-MathLog27-30.tex")) for p in b["pages"]
    }

    def hints(p, i):
        tokens = blocks[p]["tokens"]
        spec = load(p)[i]["spec"]
        out = []
        for j in spec:
            t = tokens[j]
            if t["k"] != "m" or t.get("ed"):
                continue
            val = t["t"]
            if re.search(r"[a-zA-ZäöüÄÖÜß]{3,}", re.sub(r"\\[A-Za-z]+", "", val)):
                continue
            out.append(val)
        return " ".join(out)

    return hints


def display(repo, k, show_math=False):
    if show_math:
        hints = formulas(repo)
    for r in read(repo, k)["rows"]:
        st, be = r["strict"], r["best"]
        if show_math:
            if "¤" in be and (f := hints(*r["key"])):
                print(name(r["key"]), be, "|", f)
        else:
            print(name(r["key"]), be, (" | " + st if be != st else ""))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("repo", type=Path)
    ap.add_argument("fold", type=int)
    ap.add_argument("--math", action="store_true")
    a = ap.parse_args()
    display(a.repo, a.fold, a.math)
