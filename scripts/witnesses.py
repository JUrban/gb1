#!/usr/bin/env python
"""Places where blind readings agree against the transcription.

    scripts/witnesses.py archive OUT.json NAME=FOLDER[:note] ...     collect image-only answer folders (answers/pNNN.json)
    scripts/witnesses.py find READINGS.json [--arm a1_lmb] [--readers NAME,...] [--min 1] [--raw 0.10] [--out TSV]

`find`: for every transcribed row of the fold pages, the words that image-only readers (row images and a gallery, never the
recogniser's reading, never the transcription) read unlike the transcription, with how many readers of the row read that
word, how many read the transcription's word, and a second witness that has no language in it: the raw letters of the
recogniser of the fold (page not in its training, no dictionary, no language model).  `raw_under` is the stretch of those
letters that lies under the transcribed word, `raw` its likeness (1 - edit distance / length) to the readers' word minus its
likeness to the transcription's: positive means the letters are nearer to the readers' word.  A difference in the ending alone is marked: the script often leaves endings out.
Nothing here changes the transcription; the list is where to look."""
import argparse, collections, csv, difflib, glob, json, os, re, sys

ROOT = "/project"
sys.path[:0] = [f"{ROOT}/scripts", f"{ROOT}/src"]
bare = lambda t: re.sub(r"[^a-zäöü0-9]", "", t.lower().replace("ß", "ss"))
toks = lambda s: [b for b in (bare(t) for t in (s or "").split()) if b]


def archive(a):
    out = {"readers": {}, "rows": []}
    for spec in a.folders:
        name, rest = spec.split("=", 1)
        folder, _, note = rest.partition(":")
        n = 0
        for f in sorted(glob.glob(f"{folder}/answers/p*.json")):
            page = int(re.search(r"p(\d+)\.json$", f).group(1))
            for k, v in json.load(open(f, encoding="utf-8")).get("rows", {}).items():
                if isinstance(v, dict) and v.get("reading") is not None:
                    out["rows"].append(dict(reader=name, page=page, row=int(k), reading=v["reading"], sure=v.get("sure"), doubt=v.get("doubt") or []))
                    n += 1
        out["readers"][name] = dict(note=note, rows=n)
    json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"{len(out['rows'])} rows of {len(out['readers'])} readers -> {a.out}")


def ending_only(x, y):
    n = len(os.path.commonprefix([x, y]))
    return n >= 3 and n >= 0.6 * min(len(x), len(y)) and max(len(x), len(y)) - n <= 3


def sim(x, y):
    import editdistance
    return 1 - editdistance.eval(x, y) / max(len(x), len(y), 1)


def align(a, b, cost, gap):
    """Global alignment of two sequences: [(i or None, j or None)]."""
    n, m = len(a), len(b)
    D = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1): D[i][0] = i * gap
    for j in range(1, m + 1): D[0][j] = j * gap
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i][j] = min(D[i - 1][j - 1] + cost(a[i - 1], b[j - 1]), D[i - 1][j] + gap, D[i][j - 1] + gap)
    out, i, j = [], n, m
    while i or j:
        if i and j and abs(D[i][j] - D[i - 1][j - 1] - cost(a[i - 1], b[j - 1])) < 1e-9:
            out.append((i - 1, j - 1)); i -= 1; j -= 1
        elif i and abs(D[i][j] - D[i - 1][j] - gap) < 1e-9:
            out.append((i - 1, None)); i -= 1
        else:
            out.append((None, j - 1)); j -= 1
    return out[::-1]


def raw_for(ref, raw, i):
    """The stretch of the raw letters that lies under word i of the transcribed row (character alignment of the two rows)."""
    row = " ".join(ref); start = len(" ".join(ref[:i])) + (1 if i else 0); end = start + len(ref[i])
    js = [j for k, j in align(row, raw, lambda x, y: 0.0 if x == y else 1.0, 1.0) if k is not None and j is not None and start <= k < end]
    return raw[min(js):max(js) + 1].strip() if js else ""


def find(a):
    import cv
    data = json.load(open(a.readings, encoding="utf-8"))
    keep = set(a.readers.split(",")) if a.readers else set(data["readers"])
    by = collections.defaultdict(dict)
    for r in data["rows"]:
        if r["reader"] in keep:                                           # an outline left open is no reading
            by[(r["page"], r["row"])][r["reader"]] = toks(" ".join(t for t in re.sub(r"⟨[^⟩]*⟩", " ⟨⟩ ", r["reading"]).split() if "⟨" not in t and "¤" not in t))
    lines = {}
    for k, (_, L) in cv.arm_lines(a.arm).items():
        for key, r in L.items():
            lines[(key[0], int(key[1]))] = r
    out = []
    for key in sorted(by):
        r = lines.get(key)
        if not r or not (r.get("text") or "").strip():
            continue
        ref = toks(r["text"].replace("¤", " "))
        raw = " ".join(toks((r.get("greedy") or "").replace("¤", " ")))
        votes, same = collections.defaultdict(set), collections.Counter()
        refset, pairs2 = set(ref), {x + y: (x, y) for x, y in zip(ref, ref[1:])}
        for name, hyp in by[key].items():
            merged, k = [], 0                                             # the same letters, spaced otherwise, are no difference
            while k < len(hyp):
                if k + 1 < len(hyp) and hyp[k] + hyp[k + 1] in refset:
                    merged.append(hyp[k] + hyp[k + 1]); k += 2
                elif hyp[k] in pairs2 and hyp[k] not in refset:
                    merged += pairs2[hyp[k]]; k += 1
                else:
                    merged.append(hyp[k]); k += 1
            hyp = merged
            prev = 0
            for i, j in align(ref, hyp, lambda x, y: 1 - sim(x, y), 0.7):
                if i is not None:
                    prev = i + 1
                if i is not None and j is not None:
                    if ref[i] == hyp[j]:
                        same[i] += 1
                    else:
                        votes[(i, i + 1, hyp[j])].add(name)
                elif i is None:
                    votes[(prev, prev, hyp[j])].add(name)                 # a word the transcription does not have
        for (i1, i2, alt), who in sorted(votes.items()):
            if len(who) < a.min or not re.search(r"[a-zäöü]{2}", alt):
                continue
            was = " ".join(ref[i1:i2])
            under = raw_for(ref, raw, i1) if was and raw else ""
            d = round(sim(under, alt) - sim(under, was), 2) if under else ""
            if not was and raw:                                           # an extra word: is it in the raw letters?
                d = round(max((sim(t, alt) for t in raw.split()), default=0) - 0.5, 2)
            out.append(dict(page=key[0], row=key[1], transcription=was or "(nothing)", readers_word=alt, readers=len(who), of=len(by[key]),
                            with_transcription=same[i1] if was else "", raw=d, raw_under=under, ending_only=int(bool(was) and ending_only(was, alt)),
                            who=",".join(sorted(who)), row_transcribed=" ".join(ref), raw_letters=raw))
    cols = ["page", "row", "transcription", "readers_word", "readers", "of", "with_transcription", "raw", "raw_under", "ending_only", "who", "row_transcribed", "raw_letters"]
    if a.out:
        w = csv.DictWriter(open(a.out, "w", encoding="utf-8", newline=""), cols, delimiter="\t"); w.writeheader(); w.writerows(out)
    strong = [o for o in out if o["readers"] == o["of"] and not o["ending_only"] and ((o["raw"] != "" and o["raw"] >= a.raw) or o["readers"] >= 3)]
    print(f"{len(by)} rows read; {len(out)} places where a reader differs from the transcription, {sum(o['ending_only'] for o in out)} in the ending alone; "
          f"{len(strong)} where every reader of the row has the same other word and the raw letters are nearer to it by {a.raw} or more, or three readers agree")
    for o in strong:
        print(f"  {o['page']:3d}.{o['row']:02d}  {o['transcription']:22s} -> {o['readers_word']:20s} readers {o['readers']}/{o['of']}  raw letters '{o['raw_under']}' {o['raw']}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("archive"); s.add_argument("out"); s.add_argument("folders", nargs="+")
    s = sub.add_parser("find"); s.add_argument("readings"); s.add_argument("--arm", default="a1_lmb"); s.add_argument("--readers")
    s.add_argument("--min", type=int, default=1); s.add_argument("--raw", type=float, default=0.10); s.add_argument("--out")
    a = ap.parse_args()
    {"archive": archive, "find": find}[a.cmd](a)
