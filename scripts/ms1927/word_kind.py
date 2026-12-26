#!/usr/bin/env python
"""Does the kind of a word (new / once / known in the vocabulary the reader's gallery was cut from) sort the errors
of the notebook reading?  Counts only (notebook H32).

    GB_NO_1927=1 python scripts/ms1927/word_kind.py [--plan PLAN.json]

Development blocks: run data/ms1927/LAY.  PLAN.json (held-back blocks): {block: {run, map, pages}}; only sums of
them are printed.  The chain's words before collation, each with the probability it came with and with the
probability of the 1929/30 table for its category and kind."""
import argparse, collections, json, math, os, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(HERE, "scripts", "ms1927"), os.path.join(HERE, "scripts"), os.path.join(HERE, "src"), HERE]
import collate as C, newwords as NW   # noqa: E402
from correct import pairs             # noqa: E402
MID = 0.80


def scored(ref, hyp):
    """{index in hyp: right?} by a plain alignment; outside the first and last equal word, and in runs of three or
    more words that only hyp has, nothing is scored."""
    pr = pairs(ref, hyp); eq = [n for n, (i, j) in enumerate(pr) if i is not None and j is not None and ref[i] == hyp[j]]
    if not eq:
        return {}
    out = {}; n = eq[0]
    while n <= eq[-1]:
        i, j = pr[n]
        if j is None:
            n += 1; continue
        if i is not None:
            out[j] = ref[i] == hyp[j]; n += 1; continue
        m = n
        while m <= eq[-1] and pr[m][0] is None:
            m += 1
        if m - n < 3:
            for q in range(n, m):
                out[pr[q][1]] = False
        n = m
    return out


def block_words(run, mapfile, b, pages, marks, kt, vocab):
    """[(right?, class, kind, p as it came, p of the table)] for the chain's words of a block's pages."""
    lists = C.run_lists(); r = C.S.words(C.a.refnc[b]); H = []
    for n in pages or C.block_pages(b):
        for t in lists[n]:
            if t["struck"]:
                continue
            ws = C.S.words(re.sub(r"\$[^$]*\$", "¤", t["text"]))
            if len(ws) == 1:
                H.append((ws[0], t, n))
            else:
                H += [(w, None, n) for w in ws]
    ok = scored(r, [h[0] for h in H]); out = []
    for j, right in ok.items():
        _, t, n = H[j]
        if t is None or not t.get("k"):
            continue
        ws = marks(t.get("pg") or n).get(t["row"]) or []
        w = ws[t["k"] - 1] if 0 < t["k"] <= len(ws) else None
        if w is None or w["tok"] != t["text"] or not w.get("source") or w["p"] >= 1.0:
            continue
        kd = NW.kind(w["tok"], vocab)
        out.append((right, w["cls"], kd, float(w["p"]), NW.kind_p(kt, w["source"], kd) if w["source"] in kt["categories"] else float(w["p"])))
    return out


def report(name, W):
    if not W:
        print(f"{name}: no words"); return
    ll = lambda ps: -sum(math.log(min(max(p, 1e-4), 1 - 1e-4) if ok else 1 - min(max(p, 1e-4), 1 - 1e-4)) for ok, p in ps) / len(ps)
    old = [(w[0], w[3]) for w in W]; new = [(w[0], w[4]) for w in W]; wrong = sum(not w[0] for w in W)
    print(f"{name}: {len(W)} words of the chain with a probability, {wrong} wrong = {100 * wrong / len(W):.1f} %")
    for kd in ("known", "once", "new", "other"):
        x = [w for w in W if w[2] == kd]
        if x:
            print(f"   {kd}: {len(x)} words, right {sum(w[0] for w in x)} = {100 * sum(w[0] for w in x) / len(x):.1f} %")
    for cls in ("H", "M", "L", "U"):
        for kd in ("known", "new"):
            x = [w for w in W if w[1] == cls and w[2] == kd]
            if x:
                print(f"   class {cls}, {kd}: {len(x)} words, right {100 * sum(w[0] for w in x) / len(x):.1f} %")
    print(f"   log loss as it came {ll(old):.4f}, with the kind {ll(new):.4f}")
    for share in (0.10, 0.15, 0.20):
        k = round(share * len(W)); c = lambda ps: sum(not ok for ok, _ in sorted(ps, key=lambda q: q[1])[:k])
        print(f"   of the {wrong} wrong words, among the {int(100 * share)} % least sure: as it came {c(old)}, with the kind {c(new)}")
    m = [w for w in W if w[1] == "M"]; q = [w for w in m if w[4] < MID]; rest = [w for w in m if w[4] >= MID]
    if q and rest:
        print(f"   class M: {len(q)} words would get the question mark, right {100 * sum(w[0] for w in q) / len(q):.1f} %; the other {len(rest)} right {100 * sum(w[0] for w in rest) / len(rest):.1f} %")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--plan"); ap.add_argument("--dev", default="1,2,3,4,6,7,8,9,10"); a = ap.parse_args()
    import pipeline
    from edition import machine
    from earlier_pages import marks_of
    kt = json.load(open(f"{HERE}/config/look_again_calibration_kind.json", encoding="utf-8")); vocab = NW.vocabulary(without=NW.TEST)
    cal = machine.calibration(pipeline.defaults()["calibration"]); jobs = [(f"{HERE}/data/ms1927/LAY", f"{HERE}/annotations/ms1927/mapping.json", int(b), None, "development blocks") for b in a.dev.split(",")]
    if a.plan:
        jobs += [(os.path.join(HERE, "data/ms1927", v["run"]), os.path.join(HERE, v["map"]), int(b), v["pages"], "held-back blocks") for b, v in json.load(open(a.plan)).items()]
    W = collections.defaultdict(list); mk = {}
    for run, mp, b, pages, name in jobs:
        C.setup(run, mp, key=True)
        if run not in mk:
            mk[run] = marks_of(run, cal)
        W[name] += block_words(run, mp, b, pages, mk[run], kt, vocab)
    for name, ws in W.items():
        report(name, ws)


if __name__ == "__main__":
    main()
