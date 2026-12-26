"""H26b: the 31 places by kind (my reading of the list); H26c: formulas of pages 49-51 printed with a bar over the whole."""
import json, re, sys, collections
sys.path[:0] = ["/project/scripts", "/project/scripts/ms1927", "/project/src"]
P = json.load(open("/project/data/scholar/P1/edition_score.json"))
SIGN = {(104, 15, 1), (66, 17, 2), (39, 17, 1), (101, 11, 1), (87, 4, 1), (87, 4, 2), (78, 7, 1)}       # a sign differs; the rest: split, label, underline, bracket at the cut, another way of typing
c = collections.Counter()
for p in P:
    if p["same_as"] == "second":
        c[("a sign differs" if (p["page"], p["row"], p["n"]) in SIGN else "typing or split only", p["verdict"])] += 1
for k, v in sorted(c.items()): print(k, v)
def whole(f):
    m = re.fullmatch(r"\$\\overline\{(.*)\}\$", f)
    if not m:
        return False
    d = 0
    for ch in m.group(1):
        d += (ch == "{") - (ch == "}")
        if d < 0:
            return False
    return d == 0 and len(m.group(1).strip()) > 1 and not re.fullmatch(r"\\?[A-Za-z]+", m.group(1).strip())      # not a barred single letter
seen = {(p["page"], p["row"], p["n"]): p for p in P}; rows = collections.defaultdict(list); T = collections.Counter()
for page in (49, 50, 51):
    A = json.load(open(f"/project/annotations/gaps2930/p{page:03d}.json"))["rows"]
    for k in sorted(A):
        text = " ".join(re.sub(r"\[(\$[^$]*\$)\?\]", r"\1", A[k]["text"].replace("<sup>?</sup>", "")).split())
        for j, f in enumerate(re.findall(r"\$[^$]*\$", text)):
            if whole(f):
                p = seen.get((page, int(k), j + 1)); T["formulas with a bar over the whole"] += 1
                if p:
                    T["   seen by the reader of H26b"] += 1; T[f"      {p['verdict']}"] += 1
                else:
                    T["   not seen by it"] += 1; rows[f"p{page:03d}"].append(int(k))
for k, v in T.items(): print(k, v)
rows = {k: sorted(set(v)) for k, v in rows.items()}; print(rows)
json.dump(rows, open("/project/data/scholar/P2_rows.json", "w"))


def fragments():
    """Rows of the published page files that hold nothing but one or two very short formulas (an index, a limit, a
    single sign) next to a row with a longer formula: where the line cutter may have cut a piece off its formula
    (pages 39 and 59 in H26b).  Candidates for a targeted pass, not findings."""
    import glob
    from formulas import fnorm
    n = pages = 0; rows_all = 0; cov = 0; seen = collections.defaultdict(set)
    for e in json.load(open("/project/annotations/gaps2930/answers/scholar/edition_score.json", encoding="utf-8")):
        seen[e["page"]].add(e["row"])                   # rows the reader of stage 11 looked at
    for f in sorted(glob.glob("/project/annotations/gaps2930/p[0-9]*.json")):
        R = {int(k): v["text"] for k, v in json.load(open(f, encoding="utf-8"))["rows"].items()}; hit = 0
        fs = {k: re.findall(r"\$[^$]*\$", re.sub(r"\[(\$[^$]*\$)\?\]", r"\1", t)) for k, t in R.items()}
        size = {k: sum(len(fnorm(x) or ()) for x in v) for k, v in fs.items()}
        for k, t in R.items():
            rows_all += 1
            rest = re.sub(r"\[?\$[^$]*\$\??\]?", "", t).strip(" .,;:")
            if fs[k] and not rest and size[k] <= 3 and any(size.get(k + d, 0) >= 4 for d in (-2, -1, 1, 2)):
                hit += 1; pg = int(f[-8:-5])
                cov += k in seen[pg] or any(k + d in seen[pg] for d in (-2, -1, 1, 2) if size.get(k + d, 0) >= 4)
        n += hit; pages += bool(hit)
    print(f"rows that hold only a formula of at most 3 symbols next to a row with a longer formula: {n} on {pages} pages (of {rows_all} rows); {cov} of them are, or stand next to, a row the reader of stage 11 saw")


if len(sys.argv) > 1 and sys.argv[1] == "fragments":
    fragments()
