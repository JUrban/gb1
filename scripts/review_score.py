#!/usr/bin/env python
"""Score a visual review (annotations/review/BRIEF.md) on transcribed lines.

For lines whose transcription is known (dev/test pages, read blind), every reviewed position
of the machine reading is right or wrong; the table shows how often the machine word is right
for each verdict of the reviewer, and what the reviewer's `better` choices are worth.

    python scripts/review_score.py --readings data/readings_blind_b4 --verdicts data/review_pilot
"""
import argparse, csv, difflib, glob, json, os, sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
PUNCT = ".,:;!?()„“"


def truth_for(line):
    """For every token of the machine reading: (correct?, reference word at this place or None)."""
    hyp = [t for t, _, _, _ in line.get("spans") or []]
    ref = line["text"].split()
    out = [(False, None)] * len(hyp)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=hyp, b=ref, autojunk=False).get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                out[i1 + k] = (True, ref[j1 + k])
        elif tag == "replace" and i2 - i1 == j2 - j1:
            for k in range(i2 - i1):
                out[i1 + k] = (False, ref[j1 + k])
    return hyp, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--readings", required=True)
    ap.add_argument("--verdicts", required=True, help="folder with verdicts_pNNN.tsv")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    by_v, better, rows_out = defaultdict(lambda: [0, 0]), Counter(), []
    n_rows = 0
    for f in sorted(glob.glob(f"{a.verdicts}/*p[0-9][0-9][0-9].tsv")):
        for r in csv.DictReader(open(f, encoding="utf-8"), delimiter="\t"):
            pg, ln, pos = int(r["page"]), int(r["line"]), int(r["pos"])
            R = json.load(open(f"{a.readings}/p{pg:03d}.json"))
            line = next(l for l in R["lines"] if l["line"] == ln)
            if line.get("approx"):
                continue                                      # transcription only approximately on this line
            hyp, tr = truth_for(line)
            if not (1 <= pos <= len(hyp)):
                continue
            ok, ref = tr[pos - 1]
            tok = hyp[pos - 1]
            kind = "formula" if tok == "¤" else "punct" if not tok.strip(PUNCT) else "word"
            v = (r["verdict"] or "").strip()
            n_rows += 1
            by_v[(kind, v)][0] += 1
            by_v[(kind, v)][1] += int(ok)
            b = (r.get("better") or "").strip()
            if b:
                refc = (ref or "").strip(PUNCT)
                better["better given"] += 1
                better["better = reference"] += int(b.strip(PUNCT) == refc and refc != "")
                better["better given although the reading was right"] += int(ok)
            rows_out.append(dict(page=pg, line=ln, pos=pos, tok=tok, kind=kind, verdict=v, ok=int(ok), ref=ref or "", better=b))
    print(f"{n_rows} reviewed positions on clean lines")
    print(f"{'kind':8s} {'verdict':11s} {'n':>5s} {'machine word right':>20s}")
    for (kind, v), (n, k) in sorted(by_v.items()):
        print(f"{kind:8s} {v:11s} {n:5d} {k:8d} = {k / n:.2f}")
    for k, v in better.items():
        print(f"{k}: {v}")
    if a.out:
        json.dump(dict(n=n_rows, by_verdict={f"{k[0]}/{k[1]}": v for k, v in by_v.items()}, better=dict(better), rows=rows_out),
                  open(a.out, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
