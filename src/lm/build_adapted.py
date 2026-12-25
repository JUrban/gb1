"""Language model for the lecture notes: in-domain trigrams + one large background trigram model adapted to the
domain, all proper distributions over the same vocabulary; optionally an LM for one page that
favours the words of the neighbouring pages.

  python src/lm/build_adapted.py --out models/lm_best                      (dev + test pages held out)
  python src/lm/build_adapted.py --out models/lm_p053 --page 53 --base models/lm_best
  python src/lm/build_adapted.py --out models/lm_p053b --page 53 --base models/lm_best --own reading.txt

Everything is written in the format of lm.ngram (Mix of KN objects), so the decoder loads it unchanged.
Components (weights: EM on pages held out in turn, data/agents/lm/REPORT.md):
  dom    1929/30 pages + 1927 lecture, trigram Kneser-Ney
  dom30  1929/30 pages alone (raises the weight of the manuscript itself)
  bg     Wikipedia (logic, mathematics) + 42 works on logic, formulas replaced by ¤ (lm/clean.py), modified
         Kneser-Ney, single trigrams pruned, scaled by (domain unigram / background unigram)^beta and
         renormalised per context (fast marginal adaptation, Kneser, Peters & Klakow 1997)
  <unk>  a constant rate of words outside the lexicon
  near   (--page) words and word pairs of the other known pages, weight halved every 4 pages
"""
import argparse, glob, json, os, re, sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from htr.charset import normalize  # noqa: E402
from htr.data import DEV_PAGES, TEST_PAGES  # noqa: E402
from lm.build import sentences  # noqa: E402
from lm.clean import clean  # noqa: E402
from lm.ngram import KN, Mix  # noqa: E402

ROOT = "/project"
WORD = re.compile(r"[a-zäöü]+")
SYMBOLS = set(".,:;!?()-„“§/'=+&…¤") | {str(d) for d in range(10)}
WEIGHTS = dict(dom=0.172, dom30=0.286, bg=0.535, unk=0.007)
WEIGHTS_PAGE = dict(dom=0.169, dom30=0.116, bg=0.540, unk=0.008, near=0.167)
HALF_LIFE = 4.0         # pages


def table(order, levels, V):
    """KN object from explicit tables: levels[k][context] = (total, lambda, {word: discounted count}).
    KN computes max(c - D, 0) / total + D * types / total * lower; with D = 1: c = value + 1, types = lambda."""
    m = KN(order, discount=1.0)
    m.V = V
    for k, lev in enumerate(levels):
        c, tot, typ = {}, {}, {}
        for h, (t, lam, ws) in lev.items():
            tot[h], typ[h] = t, lam
            for w, v in ws.items():
                c[h + (w,)] = v + 1.0
        m.c[k], m.ctx_tot[k], m.ctx_types[k] = c, tot, typ
    return m


def mod_kn(sents, vocab, V, minc=2):
    """Interpolated trigram model with modified Kneser-Ney discounts; trigrams seen less than minc times are
    dropped and their mass given to the shorter context.  -> levels for table()"""
    n = 3
    c = [Counter() for _ in range(n)]
    for s in sents:
        t = ["<s>"] * (n - 1) + [w if w in vocab else "<unk>" for w in s] + ["</s>"]
        c[2].update(tuple(t[i - 2:i + 1]) for i in range(2, len(t)))
    for k in (1, 0):
        c[k].update(g[1:] for g in c[k + 1])
    levels = []
    for k in range(n):
        cc = Counter(c[k].values())
        n1, n2, n3, n4 = (cc.get(i, 0) for i in (1, 2, 3, 4))
        Y = n1 / (n1 + 2 * n2)
        D = [min(max(d, 0.1), i + 0.95) for i, d in enumerate((1 - 2 * Y * n2 / n1, 2 - 3 * Y * n3 / n2, 3 - 4 * Y * n4 / n3))]
        lev = {}
        for g, v in c[k].items():
            e = lev.setdefault(g[:-1], [0, 0.0, {}])
            if k == n - 1 and v < minc:
                e[0] += v; e[1] += v
                continue
            d = D[min(v, 3) - 1]
            e[0] += v; e[1] += d
            if v > d:
                e[2][g[-1]] = v - d
        levels.append(lev)
    return levels


def adapt(levels, counts, V, beta=0.25, tau=300.0):
    """Fast marginal adaptation: P'(w|h) = a(w) P(w|h) / Z(h), a(w) = (P_domain(w) / P_bg(w))^beta.  In an interpolated model
    P' is again of the form (discounted count + lambda P'(w|h')) / total, so the result is a plain table."""
    t0, l0, u = levels[0][()]
    puni = lambda w: (u.get(w, 0.0) + l0 / V) / t0
    N = sum(counts.values())
    a0 = (tau / (N + tau)) ** beta
    a = {w: ((c + tau * puni(w)) / (N + tau) / puni(w)) ** beta for w, c in counts.items()}
    z0 = a0 + sum((x - a0) * puni(w) for w, x in a.items())
    # unigrams: explicit for the background's and the domain's words, a uniform rest for all others
    Z = {(): z0}
    uni, floor = {}, a0 * l0 / V / t0 / z0
    for w in set(u) | set(a):
        uni[w] = a.get(w, a0) * puni(w) / z0 - floor
    neg = {w: v for w, v in uni.items() if v < 0}       # a domain word scaled below the floor: at most rounding
    uni = {w: max(v, 0.0) for w, v in uni.items()}
    out = [{(): (1.0, floor * V, uni)}]
    for k in (1, 2):
        lev = {}
        for h, (t, lam, ws) in levels[k].items():
            zl = Z.get(h[1:])
            if zl is None:
                zl = Z[h[1:]] = Z.get(h[2:], z0)
            sc = {w: a.get(w, a0) * v for w, v in ws.items()}
            z = (sum(sc.values()) + lam * zl) / t
            Z[h] = z
            lev[h] = (t * z, lam * zl, sc)
        out.append(lev)
    return out, neg


def near(recs, page, own=None, prior=2.0):
    """Words and word pairs of the other pages, weighted by 0.5^(distance / HALF_LIFE); own: a first reading of the page itself."""
    c1, c2, t2 = Counter(), defaultdict(Counter), Counter()
    def add(ss, x):
        for s in ss:
            p = "<s>"
            for w in s + ["</s>"]:
                c1[w] += x; c2[p][w] += x; t2[p] += x; p = w
    for pages, ss in recs:
        d = max(min(pages) - page, page - max(pages), 1)
        x = 0.5 ** ((d - 1) / HALF_LIFE)
        if x >= 1e-3 and page not in pages:
            add(ss, x)
    if own:
        add(own, 1.0)
    T = sum(c1.values())
    if not T:
        return None
    return table(2, [{(): (T, 0.0, dict(c1))}, {(p,): (t2[p] + prior, prior, dict(ws)) for p, ws in c2.items()}], 1.0)


def records(held):
    out = []
    for ln in open(f"{ROOT}/data/lm/bernays_2930.jsonl", encoding="utf-8"):
        r = json.loads(ln)
        if not set(r["pages"]) & held:
            out.append((r["pages"], sentences(r["text"])))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--heldout", default=",".join(map(str, DEV_PAGES + TEST_PAGES)))
    ap.add_argument("--out", required=True)
    ap.add_argument("--lexicon-from", default=f"{ROOT}/models/lm_logic", help="lexicon.json to use (words of held-out pages must not be in it)")
    ap.add_argument("--beta", type=float, default=0.25)
    ap.add_argument("--page", type=int, help="LM for this page: --base plus the neighbouring known pages")
    ap.add_argument("--base", help="directory of the general model (for --page)")
    ap.add_argument("--own", help="text file with a first reading of the page (second pass)")
    a = ap.parse_args()
    held = {int(x) for x in a.heldout.split(",") if x}
    recs = records(held | ({a.page} if a.page else set()))
    os.makedirs(a.out, exist_ok=True)
    if a.page:
        mix = page_mix(Mix.load(f"{a.base}/lm.pkl"), recs, a.page, sentences(open(a.own, encoding="utf-8").read()) if a.own else None)
        lex, info = json.load(open(f"{a.base}/lexicon.json")), dict(base=a.base, page=a.page, own=a.own)
    else:
        lex = json.load(open(f"{a.lexicon_from}/lexicon.json"))
        d30 = [s for _, ss in recs for s in ss]
        from sources27 import lecture_1927, without_1927, part_file
        d27 = sentences(lecture_1927())
        if without_1927() and not part_file():                                               # the lexicon given must have been built without it too
            assert not any(v == ["b1927"] for v in lex.values()), "the lexicon credits words to the 1927 lecture alone"
            lex = {w: [x for x in v if x != "b1927"] for w, v in lex.items()}
        for w in {w for s in d30 for w in s if WORD.fullmatch(w)}:       # with --heldout '': words of the pages the lexicon was built without
            if "b2930" not in lex.get(w, []):
                lex[w] = sorted(set(lex.get(w, [])) | {"b2930"})
        vocab = set(lex) | SYMBOLS | {"</s>", "<unk>"}
        V = len(vocab)
        bg = [s for l in open(f"{ROOT}/data/ext/dewiki/articles.jsonl", encoding="utf-8") for s in sentences(clean(json.loads(l)["text"]))]
        for d in ("text", "extra"):
            for f in sorted(glob.glob(f"{ROOT}/data/agents/logic_texts/{d}/*.txt")):
                bg += sentences(re.sub(r"(?<=[.!?;:]) ", "\n", clean(open(f, encoding="utf-8").read())))
        m1, m2 = KN(3).train(d30 + d27, vocab), KN(3).train(d30, vocab)
        m1.V = m2.V = V
        lev, neg = adapt(mod_kn(bg, vocab, V), Counter(w for s in d30 + d27 for w in s + ["</s>"]), V, a.beta)
        W = WEIGHTS
        mix = Mix([m1, m2, table(3, lev, V)], [W["dom"], W["dom30"], W["bg"]], {"<unk>": 1.0}, W["unk"])
        info = dict(names=["dom", "dom30", "bg"], beta=a.beta, vocabulary=V, below_floor=len(neg), background_tokens=sum(map(len, bg)))
    mix.save(f"{a.out}/lm.pkl")
    json.dump(lex, open(f"{a.out}/lexicon.json", "w"), ensure_ascii=False)
    import sources27
    json.dump(dict(info, heldout=sorted(held), weights=mix.w, unigram_weight=mix.uw, lexicon=len(lex), dev_perplexity=None,
                   with_1927=not sources27.without_1927(), part_1927=sources27.part_file()), open(f"{a.out}/info.json", "w"))


def page_mix(base, recs, page, own=None):
    m = near(recs, page, own)
    if m is None:
        return base
    W = WEIGHTS_PAGE
    return Mix(base.models + [m], [W["dom"], W["dom30"], W["bg"], W["near"]], base.uni, W["unk"])


if __name__ == "__main__":
    main()
