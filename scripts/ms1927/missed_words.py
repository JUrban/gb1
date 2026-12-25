"""What kind of thing each reference word is that a reading of blocks 1-10 does not have (exact matching in one order).
taxonomy.py ARM SUB.  Kinds, tested in this order: markup; ending only; written otherwise (same letters, other spacing, or part of a longer word); abbreviation; similar word (edit distance <= 2 on words of 5 letters or more); another word;
nothing read there."""
import json, re, sys, collections, difflib
sys.path[:0] = ["/project/scripts"]
from score1927 import words, page_words
P = "/project/data/ms1927"
arm, sub = sys.argv[1], sys.argv[2]
ref = {b["page"]: words(b["text"]) for b in json.load(open(f"{P}/reference.json"))}
BP = {1: ["IMG_1090_S"], 2: ["IMG_1091_L"], 3: ["IMG_1091_R"], 4: ["IMG_1092_L", "IMG_1092_R"], 6: ["IMG_1093_L"], 7: ["IMG_1093_R"], 8: ["IMG_1094_L"], 9: ["IMG_1094_R"], 10: ["IMG_1095_L", "IMG_1095_R"]}
END = ("", "e", "en", "em", "er", "es", "n", "s", "t", "te", "ten", "et", "st", "ern", "ere", "eren", "ung", "ungen", "nen", "ne")
def ending(a, b):
    k = 0
    while k < min(len(a), len(b)) and a[k] == b[k]: k += 1
    return k >= 3 and a[k:] in END and b[k:] in END
def dist(a, b):
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1): cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]
def abbr(a, b):
    s, l = sorted((a, b), key=len)
    return len(s) <= 4 and len(l) >= len(s) + 3 and l.startswith(s[0]) and all(c in l for c in s)
kinds = collections.Counter(); ex = collections.defaultdict(list); nref = 0
for b in BP:
    r = ref[b]; h = []
    for n in BP[b]: h += page_words(f"{P}/{arm}", sub, n)
    nref += len(r)
    ops = difflib.SequenceMatcher(a=r, b=h, autojunk=False).get_opcodes()
    spare = collections.Counter()
    for tag, i1, i2, j1, j2 in ops:
        if tag in ("replace", "insert"): spare.update(h[j1:j2])
    for tag, i1, i2, j1, j2 in ops:
        if tag not in ("replace", "delete"): continue
        rs, hs = r[i1:i2], h[j1:j2]
        if rs and hs and "".join(rs) == "".join(hs):
            kinds["written otherwise"] += len(rs); ex["written otherwise"].append(" ".join(rs) + " <- " + " ".join(hs)); continue
        joined = "".join(hs)
        for w in rs:
            near = [x for x in hs if x != w]
            if w == "center": k = "markup"
            elif any(ending(w, x) for x in near): k = "ending only"
            elif (len(w) >= 5 and any(w in x for x in hs if len(x) > len(w))) or (len(w) > 5 and w in joined): k = "written otherwise"
            elif any(abbr(w, x) for x in near): k = "abbreviation"
            elif len(w) >= 5 and any(dist(w, x) <= 2 for x in near): k = "similar word"
            elif w not in hs and spare[w] > 0 and len(w) >= 4: k = "read at another place"; spare[w] -= 1
            elif not hs: k = "nothing read there"
            else: k = "another word"
            kinds[k] += 1
            if len(ex[k]) < 400: ex[k].append(w + (" <- " + " ".join(hs)[:40] if hs and k != "read at another place" else ""))
tot = sum(kinds.values())
print(f"{arm}/{sub}: {nref} reference words, {tot} not matched (difflib alignment; the scorer's exact count is given in the reports)")
import random
random.seed(3)
for k, v in kinds.most_common():
    e = ex[k]; random.shuffle(e)
    print(f"  {v:4d} = {100 * v / nref:4.1f} %  {k}:  " + ";  ".join(e[:7]))
