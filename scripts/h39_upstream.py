#!/usr/bin/env python
"""At the 135 development places of H39: was the word already in the first reading (the recogniser's decoded row)?

    h39_upstream.py KEY GROUPS READINGS TAR [TAR ...] [--votes DIR] [--out JSON]

KEY       the private scoring table of scripts/h39_exchange_score.py (item, packet, draft side, H39 answer, ...).
GROUPS    the sender's table item<TAB>group<TAB>production (the bins 48 / 23 / 64 of the first report).
READINGS  the folder of the first reading of the 1927 development pages: PHOTOGRAPH.json, a list `lines`, each with
          `lm_text` (recogniser A1 decoded with the word-level language model built without 1927) and `nbest`.
TAR       the private packets (dNN/items.tsv: item, kind, word A, word B, row with the place marked; dNN/locations.tsv).
--votes   decrypted tables of another reader's arms (NAME.tsv, item<TAB>vote): the same split for their choices.

The adviser's request (advice/adviser/59-h39/paired.md, 68-witness/host.md): within each bin, say whether the decoded
upstream word already matched the final choice, where the row can be located.  A choice of the chain's word at a
place where the first reading already had that word is the reading's own history, not a second witness.

Prints counts and nothing else: no item, no word, no side."""
import argparse, collections, csv, io, json, os, re, sys, tarfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h39_exchange_score import read_key, read_votes, towards, SIDES  # noqa: E402


def norm(w):
    return re.sub(r"[^a-zäöüß]", "", w.lower())


def words(t):
    return [x for x in (norm(w) for w in (t or "").split()) if x]


def located(row_text, lines, r):
    """The row of the packet is line r of the first reading when no other line of the photograph shares more words with it."""
    ctx = collections.Counter(words(row_text.replace("⟦?⟧", " ")))
    ov = [sum((ctx & collections.Counter(words(ln.get("lm_text")))).values()) for ln in lines]
    return 0 <= r < len(lines) and ov[r] > 0 and ov[r] == max(ov)


def tied(row_text, lines, r):
    """The located row shares as many words with the packet's row as another line of the photograph does (the
    adviser's note 71-layout: unique maxima and ties are to be told apart)."""
    ctx = collections.Counter(words(row_text.replace("⟦?⟧", " ")))
    ov = [sum((ctx & collections.Counter(words(ln.get("lm_text")))).values()) for ln in lines]
    return ov.count(max(ov)) > 1


def link(seq, dec, g):
    """The index of the decoded word that a minimum-edit alignment of `seq` with `dec` pairs with seq[g]
    (substitution or match), or None when seq[g] is unpaired."""
    n, m = len(seq), len(dec); D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1): D[i][0] = i
    for j in range(m + 1): D[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i][j] = min(D[i - 1][j] + 1, D[i][j - 1] + 1, D[i - 1][j - 1] + (seq[i - 1] != dec[j - 1]))
    i, j = n, m
    while i > 0 and j > 0:
        if D[i][j] == D[i - 1][j - 1] + (seq[i - 1] != dec[j - 1]):
            if i - 1 == g: return j - 1
            i, j = i - 1, j - 1
        elif D[i][j] == D[i - 1][j] + 1:
            if i - 1 == g: return None
            i -= 1
        else:
            j -= 1
    return None


def options(seq, dec, g):
    """Every way a minimum-edit alignment of `seq` with `dec` can treat seq[g]: the set of decoded indices it can
    be paired with, and None in the set when it can be left unpaired.  (The adviser's note 59-h39/paths: one
    traceback shows one of several cheapest alignments.)"""
    n, m = len(seq), len(dec)
    F = [[0] * (m + 1) for _ in range(n + 1)]; B = [[0] * (m + 2) for _ in range(n + 2)]
    for i in range(n + 1):
        for j in range(m + 1):
            F[i][j] = i + j if i == 0 or j == 0 else min(F[i - 1][j] + 1, F[i][j - 1] + 1, F[i - 1][j - 1] + (seq[i - 1] != dec[j - 1]))
    for i in range(n, -1, -1):
        for j in range(m, -1, -1):
            B[i][j] = (n - i) + (m - j) if i == n or j == m else min(B[i + 1][j] + 1, B[i][j + 1] + 1, B[i + 1][j + 1] + (seq[i] != dec[j]))
    total = F[n][m]; out = set()
    for j in range(m):
        if F[g][j] + (seq[g] != dec[j]) + B[g + 1][j + 1] == total:
            out.add(j)
    if any(F[g][j] + 1 + B[g + 1][j] == total for j in range(m + 1)):
        out.add(None)
    return out


def position_all(item, lines, r):
    """As `position`, over all minimum alignments: resolved only when, for both words, the place can be paired
    with one and the same decoded word and cannot be left unpaired."""
    left, _, right = item["row"].partition("⟦?⟧"); L, R = words(left), words(right); dec = words(lines[r].get("lm_text"))
    o = set().union(*(options(L + [norm(item[s])] + R, dec, len(L)) for s in "AB"))
    if len(o) != 1 or None in o:
        return None
    at = dec[next(iter(o))]
    return {s: ("at the place" if norm(item[s]) == at else "elsewhere on the row" if norm(item[s]) in dec else "not on the row") for s in "AB"}


def position(item, lines, r):
    """Where the decoded row has each word, by the place: with each of the two words put at the marked place the
    row is aligned with the decoded row; when both alignments pair the place with the same decoded word, that is
    the word *at the place*.  -> {A or B: at the place / elsewhere on the row / not on the row}, or None when the
    two alignments do not agree on a decoded word (unresolved)."""
    left, _, right = item["row"].partition("⟦?⟧"); L, R = words(left), words(right); dec = words(lines[r].get("lm_text"))
    js = [link(L + [norm(item[s])] + R, dec, len(L)) for s in "AB"]
    if js[0] is None or js[0] != js[1]:
        return None
    at = dec[js[0]]
    return {s: ("at the place" if norm(item[s]) == at else "elsewhere on the row" if norm(item[s]) in dec else "not on the row") for s in "AB"}


def upstream(item, lines, r):
    """Which of the two words the first reading has on the row: in the decoded row, else among its 20 best."""
    a, b = norm(item["A"]), norm(item["B"]); ln = lines[r]; top = set(words(ln.get("lm_text")))
    nb = set(w for x in ln.get("nbest") or [] for w in words(x if isinstance(x, str) else x[0] if isinstance(x, (list, tuple)) else x.get("text", "")))
    return {s: ("decoded row" if w in top else "20 best only" if w in nb else "absent") for s, w in (("A", a), ("B", b))}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("key"); ap.add_argument("groups"); ap.add_argument("readings"); ap.add_argument("tars", nargs="+")
    ap.add_argument("--votes"); ap.add_argument("--out"); a = ap.parse_args()
    key = read_key(a.key); items, loc = {}, {}
    for t in a.tars:
        with tarfile.open(t) as tf:
            for n in tf.getnames():
                if n.endswith("items.tsv"):
                    for x in csv.reader(io.StringIO(tf.extractfile(n).read().decode("utf-8")), delimiter="\t"):
                        items[x[0]] = dict(A=x[2], B=x[3], row=x[4])
                elif n.endswith("locations.tsv"):
                    rows = list(csv.reader(io.StringIO(tf.extractfile(n).read().decode("utf-8")), delimiter="\t")); h = rows[0]
                    for x in rows[1:]:
                        loc[x[h.index("item")]] = (x[h.index("photograph")], int(re.sub(r"\D", "", x[h.index("row")])))
    assert set(items) == set(key) == set(loc), "the packets are not the 135 items of the key"
    g = list(csv.reader(open(a.groups, encoding="utf-8"), delimiter="\t"))
    bins = {r[0]: ("others" if r[1] != "endings" else "endings, apart" if len(r) > 2 and r[2] == "apart" else "endings, could share signs") for r in g[1:]}
    arms = collections.OrderedDict(); arms["the referee of H39"] = {i: k["h39"] for i, k in key.items()}
    if a.votes:
        for f in sorted(os.listdir(a.votes)):
            if f.endswith(".tsv"):
                arms[f[:-4]] = read_votes(os.path.join(a.votes, f), key)
    cache = {}; T = collections.OrderedDict(); place = collections.Counter(); up = {}; pos = {}; posall = {}; uniq = {}
    for i, k in key.items():
        ph, r = loc[i]
        if ph not in cache:
            f = os.path.join(a.readings, ph + ".json"); cache[ph] = json.load(open(f, encoding="utf-8"))["lines"] if os.path.exists(f) else None
        lines = cache[ph]; ok = lines is not None and located(items[i]["row"], lines, r); place["row located in the first reading" if ok else "row not located"] += 1
        if ok:
            u = upstream(items[i], lines, r); chain = "B" if k["draft"] == "A" else "A"
            up[i] = dict(chain=u[chain], draft=u[k["draft"]])
            place["... by a unique best line" if not tied(items[i]["row"], lines, r) else "... tied with another line"] += 1
            ps = position(items[i], lines, r); pos[i] = None if ps is None else dict(chain=ps[chain], draft=ps[k["draft"]])
            pa = position_all(items[i], lines, r); posall[i] = None if pa is None else dict(chain=pa[chain], draft=pa[k["draft"]])
            uniq[i] = not tied(items[i]["row"], lines, r)
    print(f"places: {len(key)}; " + "; ".join(f"{k} {v}" for k, v in sorted(place.items())))
    for b in ("all", "endings, could share signs", "endings, apart", "others"):
        sel = [i for i in key if b == "all" or bins.get(i) == b]
        c = collections.Counter(f"first reading, the chain's word: {up[i]['chain']}; the draft's word: {up[i]['draft']}" if i in up else "row not located" for i in sel)
        T[f"{b} | the first reading"] = dict(sorted(c.items())); print(f"{b} ({len(sel)}) | " + "; ".join(f"{k} {v}" for k, v in sorted(c.items())))
        for arm, votes in arms.items():
            c = collections.Counter()
            for i in sel:
                side = towards(votes[i], key[i]); c[f"chose {side}"] += 1
                if side != "no side":
                    c[f"chose {side}: " + ("row not located" if i not in up else f"that word in the first reading: {up[i][side]}")] += 1
            T[f"{b} | {arm}"] = dict(sorted(c.items())); print(f"{b} | {arm}: " + "; ".join(f"{k} {v}" for k, v in sorted(c.items())))
            x = collections.Counter()          # the other way round: by which of the two words the decoded row has
            for i in sel:
                if i in up:
                    has = [w for w in ("chain", "draft") if up[i][w] == "decoded row"]
                    x[f"decoded row has {'both words' if len(has) == 2 else 'the ' + has[0] + chr(39) + 's word' if has else 'neither word'}: chose {towards(votes[i], key[i])}"] += 1
            T[f"{b} | {arm} | by the decoded row"] = dict(sorted(x.items())); print(f"{b} | {arm} | by the decoded row: " + "; ".join(f"{k} {v}" for k, v in sorted(x.items())))
    # the adviser's split (notes 59-h39/occurrence, 71-layout): a spelling on the row is not yet the word at the place
    T["rows"] = dict(sorted(place.items()))
    for b in ("all", "endings, could share signs", "endings, apart", "others"):
        sel = [i for i in key if (b == "all" or bins.get(i) == b) and i in up]
        c = collections.Counter()
        for i in sel:
            for w in ("chain", "draft"):
                if up[i][w] == "decoded row":
                    c[f"the {w}'s word is in the decoded row: " + ("place unresolved" if pos[i] is None else pos[i][w])] += 1
            c["place unresolved" if pos[i] is None else "place resolved: the decoded word there is " + ("the chain's" if pos[i]["chain"] == "at the place" else "the draft's" if pos[i]["draft"] == "at the place" else "neither word")] += 1
        T[f"{b} | at the place"] = dict(sorted(c.items())); print(f"{b} ({len(sel)} located) | at the place: " + "; ".join(f"{k} {v}" for k, v in sorted(c.items())))
        for arm, votes in arms.items():
            c = collections.Counter()
            for i in sel:
                side = towards(votes[i], key[i])
                if pos[i] is not None:
                    c["decoded word at the place is " + ("the chain's" if pos[i]["chain"] == "at the place" else "the draft's" if pos[i]["draft"] == "at the place" else "neither") + f": chose {side}"] += 1
            T[f"{b} | {arm} | by the word at the place"] = dict(sorted(c.items()))
            if b == "all":
                print(f"{b} | {arm} | by the word at the place: " + "; ".join(f"{k} {v}" for k, v in sorted(c.items())))
    # the adviser's review of that split (59-h39/paths): places that depend on which of several cheapest alignments is taken
    what = lambda q: "unresolved" if q is None else "the chain's" if q["chain"] == "at the place" else "the draft's" if q["draft"] == "at the place" else "neither word"
    for name, P, need_unique in (("one traceback for each word", pos, False), ("all minimum alignments", posall, False), ("all minimum alignments and a unique best line", posall, True)):
        c = collections.Counter(what(P[i] if (uniq[i] or not need_unique) else None) for i in up)
        T[f"all | at the place | {name}"] = dict(sorted(c.items())); print(f"all ({len(up)} located) | the decoded word at the place | {name}: " + "; ".join(f"{k} {v}" for k, v in sorted(c.items())))
        for arm, votes in arms.items():
            c = collections.Counter()
            for i in up:
                q = P[i] if (uniq[i] or not need_unique) else None
                if q is not None:
                    c[f"at the place {what(q)}: chose {towards(votes[i], key[i])}"] += 1
            T[f"all | {arm} | by the word at the place | {name}"] = dict(sorted(c.items()))
            if name != "one traceback for each word":
                print(f"   {arm}: " + "; ".join(f"{k} {v}" for k, v in sorted(c.items())))
    T["all | places resolved by one traceback that another cheapest alignment treats otherwise"] = sum(pos[i] is not None and posall[i] is None for i in up)
    print("places resolved by one traceback that another cheapest alignment treats otherwise:", T["all | places resolved by one traceback that another cheapest alignment treats otherwise"])
    if a.out:
        json.dump(T, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
