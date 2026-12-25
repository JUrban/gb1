"""Reference words of blocks 1-10 found (exact matching, one order) by each reading, by how often the recogniser saw the word in training."""
import json, re, sys, collections
sys.path[:0] = ["/project/src", "/project/scripts", "/project"]
from score1927 import words, page_words
from htr.calibrate import train_counts
from htr.data import DEV_PAGES, TEST_PAGES
P = "/project/data/ms1927"
norm = lambda t: re.sub(r"[^a-zäöü0-9]", "", t.lower())
tc = collections.Counter()
for k, v in train_counts(DEV_PAGES + TEST_PAGES).items(): tc[norm(k)] += v
ref = {b["page"]: words(b["text"]) for b in json.load(open(f"{P}/reference.json"))}
BP = {1: ["IMG_1090_S"], 2: ["IMG_1091_L"], 3: ["IMG_1091_R"], 4: ["IMG_1092_L", "IMG_1092_R"], 6: ["IMG_1093_L"], 7: ["IMG_1093_R"], 8: ["IMG_1094_L"], 9: ["IMG_1094_R"], 10: ["IMG_1095_L", "IMG_1095_R"]}
def hyp(arm, sub, b):
    out = []
    for n in BP[b]: out += page_words(f"{P}/{arm}", sub, n)
    return out
def matched(r, h):
    n, m = len(r), len(h)
    L = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            L[i][j] = L[i + 1][j + 1] + 1 if r[i] == h[j] else max(L[i + 1][j], L[i][j + 1])
    i = j = 0; got = set()
    while i < n and j < m:
        if r[i] == h[j]: got.add(i); i += 1; j += 1
        elif L[i + 1][j] >= L[i][j + 1]: i += 1
        else: j += 1
    return got
arms = [("recogniser C", "C", "readings"), ("C + text pass", "C", "readings_text"), ("C + both passes", "C", "readings_corrected"), ("image-only E", "E", "readings"), ("second look E+C", "TWN11", "readings")]
cls = lambda w: "never" if tc.get(norm(w), 0) == 0 else "1-9" if tc[norm(w)] < 10 else "10+"
tot = collections.Counter(); got = collections.defaultdict(collections.Counter); M = {}
for b in BP:
    r = ref[b]
    for w in r: tot[cls(w)] += 1
    for lab, arm, sub in arms:
        m = matched(r, hyp(arm, sub, b)); M[(lab, b)] = m
        for i in m: got[lab][cls(r[i])] += 1
print("reference words, blocks 1-10:", dict(tot), sum(tot.values()))
for lab, _, _ in arms:
    print(f"{lab:18s}", "  ".join(f"{k}: {got[lab][k]}/{tot[k]} = {100 * got[lab][k] / tot[k]:.0f} %" for k in ("10+", "1-9", "never")), " all:", sum(got[lab].values()))
ov = collections.Counter(); ex = collections.defaultdict(list)
for b in BP:
    r = ref[b]
    for i, w in enumerate(r):
        k = ("chain" if i in M[("C + both passes", b)] else "-") + "/" + ("look" if i in M[("second look E+C", b)] else "-")
        ov[k] += 1
        if k in ("chain/-", "-/look") and len(w) >= 7 and len(ex[k]) < 12: ex[k].append(w)
print("chain vs second look:", dict(ov)); print(dict(ex))
once = collections.Counter(w for b in BP for w in ref[b])
nv = [(b, i) for b in BP for i, w in enumerate(ref[b]) if cls(w) == "never" and once[w] == 1]
print("never-seen words that occur once on these pages:", len(nv), {lab: sum(i in M[(lab, b)] for b, i in nv) for lab, _, _ in arms})
