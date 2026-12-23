"""Turn raw VLM readings of Ruess headwords into validated (outline image, word) pairs.

The dictionary is alphabetical and uses "– suffix" rows that repeat the first
part of an earlier headword (Abend / – stunde = Abendstunde; abbröckeln /
– bruch = Abbruch).  We resolve every row to a full word using
  * a German word list (is the candidate a known word?),
  * alphabetical order (entries never decrease),
and grade the result:
  A  reading is a known word and in alphabetical order
  B  resolved continuation: prefix+suffix is a known word, in order
  C  plausible but not confirmed by the word list (kept with low weight)
  D  rejected (out of order / unreadable)
Output: data/ruess/pairs.jsonl
"""
import json, os, re, sys, unicodedata
from collections import Counter

ROOT = "/project"


def fold(w: str) -> str:
    """Dictionary sort key / comparison form: lower case, umlauts as base vowels, ß as ss."""
    w = unicodedata.normalize("NFC", w).lower().replace("ß", "ss")
    w = w.replace("ä", "a").replace("ö", "o").replace("ü", "u").replace("é", "e").replace("è", "e")
    return re.sub(r"[^a-z]", "", w)


def norm(w: str) -> str:
    w = unicodedata.normalize("NFC", w).lower().replace("ß", "ss")
    return re.sub(r"[^a-zäöü]", "", w)


def load_lexicon():
    lex = Counter()
    for ln in open(f"{ROOT}/data/ext/freq/de_full.txt", encoding="utf-8"):
        p = ln.split()
        if len(p) == 2 and p[1].isdigit():
            w = norm(p[0])
            if w:
                lex[w] += int(p[1])
    return lex


def clean(text: str):
    t = text.strip().strip('"„“”\'`.,;:')
    t = t.replace("—", "–").replace("−", "–")
    m = re.match(r"^\s*((?:[–\-]\s*)+)(.*)$", t)
    dash = bool(m)
    if m:
        t = m.group(2)
    t = re.sub(r"\s*[–\-]\s*$", "", t)
    # long-s digraph of the script: "fs" / "ſs" at a word end = ß
    t = re.sub(r"(?<=[a-zäöü])fs\b", "ss", t)
    t = t.replace("ſ", "s")
    return dash, t.strip()


def lis_mask(keys):
    """Longest non-decreasing subsequence; returns boolean list."""
    import bisect
    tails, tails_idx, prev = [], [], [-1] * len(keys)
    for i, k in enumerate(keys):
        j = bisect.bisect_right(tails, k)
        if j == len(tails):
            tails.append(k); tails_idx.append(i)
        else:
            tails[j] = k; tails_idx[j] = i
        prev[i] = tails_idx[j - 1] if j > 0 else -1
    keep = [False] * len(keys)
    i = tails_idx[-1] if tails_idx else -1
    while i >= 0:
        keep[i] = True; i = prev[i]
    return keep


def main(verbose=False):
    lex = load_lexicon()
    known = lambda w: lex.get(w, 0) >= 3
    idx = json.load(open(f"{ROOT}/data/ruess/entries.json"))
    reads = {}
    for ln in open(f"{ROOT}/data/ruess/headwords.jsonl", encoding="utf-8"):
        r = json.loads(ln)
        reads[r["id"]] = r["text"]
    order = [e for e in idx if e["id"] in reads]
    order.sort(key=lambda e: (e["scan"], 0 if e["side"] == "L" else 1, e["group"], e["row"]))
    recs = []
    for e in order:
        raw = reads[e["id"]]
        dash, t = clean(raw)
        words = t.split()
        bad = (not t) or (not re.fullmatch(r"[A-Za-zäöüÄÖÜßé' .\-]+", t)) or len(words) > 3
        if dash and t[:1].isupper() and len(words) == 1:
            dash = False                 # a capitalised word after a "dash" is a full headword (smudge read as dash)
        w = norm("".join(words)) if not bad else ""
        recs.append(dict(id=e["id"], raw=raw, dash=dash, w=w, bad=bad or not w, phrase=t if len(words) > 1 else None))
    # 1. full headwords: alphabetical consistency by longest non-decreasing subsequence
    full = [i for i, r in enumerate(recs) if not r["dash"] and not r["bad"]]
    keep = lis_mask([fold(recs[i]["w"]) for i in full])
    for i, k in zip(full, keep):
        r = recs[i]
        r["in_order"] = k
        r["grade"] = ("A" if known(r["w"]) else "C") if k else "D"
        r["word"] = r["w"] if k else None
    # next anchor (ordered full headword) for every position
    nxt, cur = [None] * len(recs), None
    for i in range(len(recs) - 1, -1, -1):
        nxt[i] = cur
        if recs[i].get("in_order"):
            cur = fold(recs[i]["w"])
    # 2. continuation rows
    base, prevk = None, ""
    for i, r in enumerate(recs):
        if r["bad"] and "grade" not in r:
            r.update(grade="D", word=None); continue
        if not r["dash"]:
            if r.get("in_order"):
                base = r["w"]; prevk = fold(base)
            continue
        if base is None:
            r.update(grade="D", word=None); continue
        suf = r["w"]
        hi = nxt[i]
        cands = []
        for p in range(len(base), 0, -1):
            c = base[:p] + suf
            k = fold(c)
            ordered = k >= prevk and (hi is None or k <= hi or k[: len(hi)] == hi)
            pre_word = known(base[:p]) or p == len(base)
            if known(c):
                tier = 3
            elif pre_word and (known(suf) or len(suf) <= 5):
                tier = 2
            else:
                tier = 1
            cands.append((ordered, tier, 1 if pre_word else 0, p, c))
        cands.sort(reverse=True)
        ordered, tier, _, p, c = cands[0]
        if not ordered:
            r.update(grade="D", word=None, suffix=suf, base=base); continue
        g = "B" if tier == 3 else ("C" if tier == 2 else "D")
        alts = [x[4] for x in cands[1:4] if x[0] and x[1] >= 2]
        r.update(grade=g, word=c if g != "D" else None, suffix=suf, base=base, alts=alts)
        if g == "B":
            prevk = fold(c)
    grades = Counter(r["grade"] for r in recs)
    with open(f"{ROOT}/data/ruess/pairs.jsonl", "w", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps({k: v for k, v in r.items() if k not in ("w", "bad")}, ensure_ascii=False) + "\n")
    print("entries", len(recs), dict(grades))
    return recs


if __name__ == "__main__":
    out = main()
    a, b = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, 70)
    for r in out[a:b]:
        print(r["grade"], "|", r["raw"], "->", r.get("word"), ("alts " + ",".join(r["alts"])) if r.get("alts") else "")
