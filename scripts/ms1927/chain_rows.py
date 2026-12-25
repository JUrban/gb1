#!/usr/bin/env python3
"""Training rows from the chain's own readings of a notebook (no transcription involved).

    chain_rows.py RUN OUT.jsonl [--sub readings_corrected] [--pages 1-11] [--min-words 3] [--compare ROWS.jsonl]

RUN is a folder of pipeline.py (pages.json, lines/, SUB/NAME.json); pages are counted as in pages.json.  A row is
taken when the passes left a reading with at least --min-words words that contain a letter; rows are not chosen by
any reference.  The items have the form of scripts/align1927.py's rows (img, text, w, page, line), so that
src/htr/train.py takes them with --extra.  --compare prints, for the rows that also stand in ROWS.jsonl (rows
aligned to a transcription), how many words of the two texts differ: a figure for the report, not a filter.
"""
import argparse, difflib, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def row_reading(line):
    c = line.get("corrected")
    return (c.get("text") if isinstance(c, dict) else c) or ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run"); ap.add_argument("out"); ap.add_argument("--sub", default="readings_corrected")
    ap.add_argument("--pages", default="1-11"); ap.add_argument("--min-words", type=int, default=3); ap.add_argument("--compare")
    a = ap.parse_args()
    lo, hi = (int(x) for x in a.pages.split("-"))
    names = [p["name"] for p in json.load(open(f"{a.run}/pages.json"))][lo - 1:hi]
    items = []
    for name in names:
        f = f"{a.run}/{a.sub}/{name}.json"
        if not os.path.exists(f):
            continue
        for l in json.load(open(f))["lines"]:
            t = " ".join(row_reading(l).split())
            if sum(bool(re.search("[a-zäöü]", w)) for w in t.split()) < a.min_words:
                continue
            img = os.path.realpath(f"{a.run}/lines/{name}/l{l['line']:02d}.png")
            assert os.path.exists(img), img
            items.append(dict(img=img, text=t, w=l["w"], page=name, line=l["line"], source=f"{a.sub} of {os.path.basename(os.path.normpath(a.run))}"))
    with open(a.out, "w", encoding="utf-8") as o:
        for it in items:
            o.write(json.dumps(it, ensure_ascii=False) + "\n")
    print(f"{a.out}: {len(items)} rows of {len(names)} pages, {sum(len(i['text'].split()) for i in items)} tokens")
    if a.compare:
        ref = {(r["page"], r["line"]): r["text"] for r in map(json.loads, open(a.compare, encoding="utf-8"))}
        n = e = both = 0
        for it in items:
            r = ref.get((it["page"], it["line"]))
            if r is None:
                continue
            x, y = r.split(), it["text"].split()
            both += 1; n += len(x)
            for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes():
                e += 0 if tag == "equal" else max(i2 - i1, j2 - j1)
        print(f"rows also in {a.compare}: {both} of {len(items)} (the other file has {len(ref)}); words that differ {e} of {n} = {100 * e / max(n, 1):.1f} %")


if __name__ == "__main__":
    main()
