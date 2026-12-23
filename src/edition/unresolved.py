"""transcription/unresolved.tsv: every place where the expert transcription has no
(or only a doubtful) reading, with its location in the manuscript.

kinds
  gap        `TBC` in the transcription (a stretch of unknown length was not transcribed)
  doubtful   word marked `?` by the transcriber
  line       manuscript line with shorthand but no transcription (alignment spec U)
  formula    manuscript line with an untranscribed formula (alignment spec F)

Locations come from the line alignments (hand: exact; auto: approximate).
The column `machine` holds the machine proposals for the untranscribed shorthand lines of the entry, with the
edition's confidence markup (src/edition/machine.py; the same text as in transcription/machine_readings.tsv).
"""
from __future__ import annotations

import csv, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from alignfmt import ROOT, blocks, load as load_align  # noqa: E402


def ctx(toks, k, n=4, side=-1):
    out, i = [], k + side
    while 0 <= i < len(toks) and len(out) < n:
        t = toks[i]
        if t["k"] in ("w", "p") and not t.get("ed"):
            out.append(t["t"])
        elif t["k"] == "m":
            out.append("$…$")
        i += side
    return " ".join(out[::-1] if side < 0 else out)


def collect():
    rows = []
    for b in blocks():
        toks = b["tokens"]
        tok_loc, als = {}, {}
        for pg in b["pages"]:
            al, src = load_align(pg, "align"), "hand"
            if al is None:
                al, src = load_align(pg, "align_auto"), "auto"
            als[pg] = (al or {}, src)
            for lid, a in (al or {}).items():
                if isinstance(a["spec"], list):
                    for k in a["spec"]:
                        tok_loc[k] = (pg, lid)

        def near(k, side):
            i = k + side
            while 0 <= i < len(toks):
                if i in tok_loc:
                    return tok_loc[i]
                i += side
            return None

        for k, t in enumerate(toks):
            if t["k"] == "gap":
                a, z = near(k, -1), near(k, +1)
                a = a or (b["pages"][0], -1)
                z = z or (b["pages"][-1], 999)
                cand = []
                for pg in b["pages"]:
                    al, src = als[pg]
                    for lid, x in sorted(al.items()):
                        if x["spec"] in ("U", "F") and a <= (pg, lid) <= z:
                            cand.append(f"p{pg:03d}_l{lid:02d}")
                rows.append(dict(kind="gap", page=a[0], after=f"p{a[0]:03d}_l{max(a[1], 0):02d}",
                                 before=f"p{z[0]:03d}_l{z[1]:02d}" if z[1] != 999 else f"p{z[0]:03d}_end",
                                 lines=" ".join(cand), align=als[a[0]][1], left=ctx(toks, k, side=-1), right=ctx(toks, k, side=1),
                                 text="", note=""))
            elif t["k"] == "w" and t.get("unc"):
                loc = tok_loc.get(k)
                pg = loc[0] if loc else b["pages"][0]
                rows.append(dict(kind="doubtful", page=pg, after="", before="",
                                 lines=f"p{loc[0]:03d}_l{loc[1]:02d}" if loc else "", align=als[pg][1],
                                 left=ctx(toks, k, side=-1), right=ctx(toks, k, side=1), text=t["t"], note=""))
        for pg in b["pages"]:
            al, src = als[pg]
            for lid, x in sorted(al.items()):
                if x["spec"] in ("U", "F"):
                    rows.append(dict(kind="line" if x["spec"] == "U" else "formula", page=pg, after="", before="",
                                     lines=f"p{pg:03d}_l{lid:02d}", align=src, left="", right="", text="", note=x.get("comment", "") or ""))
    rows.sort(key=lambda r: (r["page"], r["lines"] or r["after"], r["kind"]))
    return rows


def main():
    from edition import machine
    sub = next((x.split("=", 1)[1] for x in sys.argv[1:] if x.startswith("--readings=")), "readings")
    rows = collect()
    rd = {}
    for r in rows:
        ms = []
        for lid in r["lines"].split():
            pg, ln = int(lid[1:4]), int(lid[6:8])
            if pg not in rd:
                got = machine.load_page(pg, sub)
                rd[pg] = got[0] if got else {}
            l = rd[pg].get(ln)
            if l and r["kind"] in ("gap", "line") and l.get("spec") == "U":
                pr = machine.proposal(l, page=pg)          # with confidence markup: [Wort?] doubtful, ⟨Wort?⟩ very doubtful
                if pr:
                    ms.append(f"{lid}: {pr['text']}")
        r["machine"] = " | ".join(ms)
    cols = ["id", "kind", "page", "lines", "after", "before", "align", "text", "left", "right", "machine", "note"]
    os.makedirs(f"{ROOT}/transcription", exist_ok=True)
    with open(f"{ROOT}/transcription/unresolved.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, cols, delimiter="\t", extrasaction="ignore")
        w.writeheader()
        for i, r in enumerate(rows):
            r["id"] = f"U{i + 1:04d}"
            w.writerow(r)
    from collections import Counter
    print(len(rows), dict(Counter(r["kind"] for r in rows)))


if __name__ == "__main__":
    main()
