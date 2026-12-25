"""Scores the answers of scripts/probe/h6_build.py packets: formulas compared as symbol lists (src/formulas.py).
usage: scripts/probe/h6_score.py KEY.json DIR_A1,DIR_A2 DIR_B1,DIR_B2 [-v] [--pages]   (-v prints formulas: not for held-out rows)"""
import sys, json, collections, os, re
sys.path.insert(0, "/project/src")
from formulas import fnorm, dist, plain_letters
key = json.load(open(sys.argv[1]))["key"]; verbose = "-v" in sys.argv
def ops(x, y):
    n, m = len(x), len(y); D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1): D[i][0] = i
    for j in range(m + 1): D[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1): D[i][j] = min(D[i - 1][j - 1] + (x[i - 1] != y[j - 1]), D[i - 1][j] + 1, D[i][j - 1] + 1)
    i, j, out = n, m, []
    while i or j:
        if i and j and D[i][j] == D[i - 1][j - 1] + (x[i - 1] != y[j - 1]):
            if x[i - 1] != y[j - 1]: out.append((x[i - 1], y[j - 1]))
            i -= 1; j -= 1
        elif i and D[i][j] == D[i - 1][j] + 1: out.append((x[i - 1], None)); i -= 1
        else: out.append((None, y[j - 1])); j -= 1
    return out
res = {}
for arm, dirs in (("A (brief only)", sys.argv[2]), ("B (brief + notation sheet)", sys.argv[3])):
    c = collections.Counter(); conf = collections.Counter(); per = {}
    for d in dirs.split(","):
        ans = {}
        p = f"{d}/answers.tsv"
        if not os.path.exists(p): print("no answers in", d); continue
        for line in open(p, encoding="utf-8"):
            f = [x.strip() for x in line.rstrip("\n").split("\t")]
            if len(f) >= 3 and f[0] in key and re.fullmatch(r"¤?\d+", f[1]):
                ans[(f[0], int(f[1].lstrip("¤")))] = f[2].strip("$ ")
        rows = [l.split("\t")[0] for l in open(f"{d}/rows.tsv", encoding="utf-8")][1:]
        for rid in rows:
            for k, t in enumerate(key[rid], 1):
                r = fnorm(t); h = ans.get((rid, k)); c["n"] += 1; c["symbols"] += len(r)
                if h is None or h in ("?", ""):
                    c["unread"] += 1; c["wrong"] += len(r); per[(rid, k)] = "unread"; continue
                hh = fnorm(h); dd = dist(r, hh); c["wrong"] += dd
                if dd == 0: c["exact"] += 1; per[(rid, k)] = "exact"
                elif dist(plain_letters(r), plain_letters(hh)) == 0: c["alphabet only"] += 1; per[(rid, k)] = "alphabet"
                else: c["off"] += 1; per[(rid, k)] = "off"
                if dd:
                    for o in ops(r, hh): conf[o] += 1
                    if verbose: print(f"   {arm[0]} {rid} ¤{k}: key {t}   |   read {h}")
    res[arm] = per
    print(f"{arm}: formulas {c['n']}; symbol for symbol {c['exact']} ({100 * c['exact'] / max(c['n'], 1):.0f} %); differ only in the alphabet of a letter {c['alphabet only']}; differ otherwise {c['off']}; unread {c['unread']}; symbols wrong {c['wrong']} of {c['symbols']}")
    print("   symbol differences (key -> read), twice or more: " + ";  ".join(f"{x or '(none)'} -> {y or '(none)'} x{n}" for (x, y), n in conf.most_common() if n >= 2))
a, b = res.values()
t = collections.Counter((a[k], b[k]) for k in a if k in b)
print("same formulas, A against B:", {f"{x} / {y}": n for (x, y), n in sorted(t.items())})
if "--pages" in sys.argv:
    for arm, per in res.items():
        pg = collections.defaultdict(collections.Counter)
        for (rid, k), v in per.items(): pg[rid[:4]][v] += 1
        print(arm + " by page: " + ";  ".join(f"{p} {c['exact']} of {sum(c.values())} (alphabet {c['alphabet']}, otherwise {c['off']}, unread {c['unread']})" for p, c in sorted(pg.items())))
