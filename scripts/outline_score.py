"""Score the outline-only judgments in annotations/outline_judge (notebook H19 and H20): the independent reader's answers
(answers.tsv, gpt-6.2-sol, the other worker's runs sol-h19 and sol-h20) and the Opus judges' (answers_opus.tsv), against
the keys, and place by place against each other.   usage: python scripts/outline_score.py"""
import collections, json, os, re
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "annotations", "outline_judge")


def read(path):
    A = {}
    for ln in open(path, encoding="utf-8"):
        f = ln.rstrip("\n").split("\t")
        if len(f) < 3 or not f[0].strip().isdigit():
            continue
        c = re.sub(r"\D", "", f[2]); A[int(f[0])] = (f[1].strip(), int(c) if c else 0)
    return A


def table(X, cats):
    return [[X[(a, b)] for b in cats] for a in cats]


def main():
    out = {}
    for name, folders, first, second in (("set_c", ("p0", "p1", "p2"), "true", "decoy"), ("set_a", ("r0", "r1", "r2"), "reading", "reference")):
        K = {it["id"]: it for it in json.load(open(f"{D}/KEY_{name}.json", encoding="utf-8"))}
        T = {"sol": collections.Counter(), "opus": collections.Counter()}; X = collections.Counter(); hi = {"sol": collections.Counter(), "opus": collections.Counter()}
        for j in folders:
            A = {"sol": read(f"{D}/{name}/judge_{j}/answers.tsv"), "opus": read(f"{D}/{name}/judge_{j}/answers_opus.tsv")}
            for n in A["opus"]:
                it = K[f"{j}-{n:02d}"]; r = {w: it["role"].get(A[w][n][0], "unresolved") for w in A}
                for w in A:
                    T[w][(it["kind"], r[w])] += 1
                    if A[w][n][1] >= 90 and r[w] != "unresolved": hi[w][(it["kind"], r[w])] += 1
                if it["kind"] != "control": X[(it["kind"] if name == "set_c" else "", r["opus"], r["sol"])] += 1
        out[name] = (T, hi, X)
        for w in ("opus", "sol"):
            for kind in sorted({k for k, _ in T[w]}):
                t = {r: v for (k, r), v in T[w].items() if k == kind}
                a = t.get("true", 0) + t.get("reading", 0); b = t.get("decoy", 0) + t.get("reference", 0)
                lab = {"control": "controls: true word / decoy", "reversed": "differences: chain's word / transcription's", "t-true": "planted, transcription's kind true: true / decoy", "h-true": "planted, chain's kind true: true / decoy"}[kind]
                print(f"{name} {w:5s} {lab}: {a} / {b}, unresolved {t.get('unresolved', 0)}  ({100 * a / max(1, a + b):.0f} % of {a + b} decided; at certainty 90 or over {hi[w][(kind, 'true')] + hi[w][(kind, 'reading')]} / {hi[w][(kind, 'decoy')] + hi[w][(kind, 'reference')]})")
        if name == "set_a":
            cats = ("reading", "reference", "unresolved"); Y = collections.Counter({(a, b): v for (_, a, b), v in X.items()})
            both = sum(Y[(a, b)] for a in cats[:2] for b in cats[:2]); same = Y[("reading", "reading")] + Y[("reference", "reference")]
            print("set_a differences, Opus judge (rows) by independent reader (columns), chain's / transcription's / unresolved:", table(Y, cats), f"| both decide {both}, same choice {same}")
    out["set_b"] = set_b()
    out["pooled"] = pooled()
    if os.path.exists(f"{D}/KEY_set_n.json"): out["set_n"] = set_n()
    return out


def set_n():
    """A planted neither (notebook H25): on 32 sheets the outline is a third word's; 24 are ordinary planted places."""
    K = {k["id"]: k for k in json.load(open(f"{D}/KEY_set_n.json", encoding="utf-8"))}; res = {}
    for w, fn in (("opus", "answers_opus.tsv"), ("sol", "answers.tsv")):
        if not all(os.path.exists(f"{D}/set_n/judge_{j}/{fn}") for j in ("n0", "n1", "n2")): continue
        T = collections.Counter(); H = collections.Counter(); R = {}
        for j in ("n0", "n1", "n2"):
            for n, (ch, cert) in read(f"{D}/set_n/judge_{j}/{fn}").items():
                k = K[f"{j}-{n:02d}"]; dec = ch in ("A", "B")
                if k["kind"] == "replaced":
                    o = "A or B" if dec else ch.lower(); R[k["id"]] = dec
                    for g in ("the 32 third words", k["group"]):
                        T[(g, o)] += 1; H[(g, o)] += cert >= 90
                    if dec: T[("false choices by kind of word", "chain's" if k["role"][ch] == "reading" else "transcription's")] += 1
                else:
                    o = {"true": "true word", "decoy": "decoy"}.get(k["role"].get(ch), ch.lower()); T[("the 24 planted places", o)] += 1; H[("the 24 planted places", o)] += cert >= 90
        for g in ("the 32 third words", "confusable", "distant", "the 24 planted places", "false choices by kind of word"):
            print(f"set_n {w:5s} {g}: " + ", ".join(f"{o} {v} (at 90 or over {H[(gg, o)]})" if gg != "false choices by kind of word" else f"{o} {v}" for (gg, o), v in sorted(T.items()) if gg == g))
        res[w] = R
    if len(res) == 2:
        X = collections.Counter((res["opus"][i], res["sol"][i]) for i in res["opus"])
        print("set_n third words, Opus (rows) by independent reader (columns), A or B / anything else:", [[X[(a, b)] for b in (True, False)] for a in (True, False)])
    return res


def pooled():
    """Every judged word difference on the cross-validation pages: set_a's 50 without r1-19 (a fault of the pairing:
    the word stands in the other row too) and set_b's 81; with and without set_b's 12 places of word division."""
    cats = ("reading", "reference", "unresolved"); R = []
    for name, folders in (("set_a", ("r0", "r1", "r2")), ("set_b", ("h0", "h1", "h2", "h3"))):
        K = {it["id"]: it for it in json.load(open(f"{D}/KEY_{name}.json", encoding="utf-8"))}
        div = set(json.load(open(f"{D}/set_b_word_division.json"))) if name == "set_b" else set()
        for j in folders:
            A = {"sol": read(f"{D}/{name}/judge_{j}/answers.tsv"), "opus": read(f"{D}/{name}/judge_{j}/answers_opus.tsv")}
            for n in A["opus"]:
                it = K[f"{j}-{n:02d}"]
                if it["kind"] == "control" or it["id"] == "r1-19": continue
                R.append((it["role"].get(A["opus"][n][0], "unresolved"), it["role"].get(A["sol"][n][0], "unresolved"), it["id"] in div))
    for lab, rows in (("all judged differences", R), ("without the 12 of word division", [r for r in R if not r[2]])):
        X = collections.Counter((a, b) for a, b, _ in rows); Y = [[X[(a, b)] for b in cats] for a in cats]
        o = [sum(Y[i]) for i in range(3)]; q = [sum(Y[i][k] for i in range(3)) for k in range(3)]; both = sum(Y[i][k] for i in (0, 1) for k in (0, 1))
        print(f"pooled, {lab} ({len(rows)}): Opus judge chain's {o[0]} / transcription's {o[1]} / unresolved {o[2]} ({100 * o[0] / (o[0] + o[1]):.0f} %); independent reader {q[0]} / {q[1]} / {q[2]} ({100 * q[0] / (q[0] + q[1]):.0f} %)")
        print(f"pooled, {lab}: Opus (rows) by independent reader (columns): {Y} | both decide {both}, same choice {Y[0][0] + Y[1][1]} ({100 * (Y[0][0] + Y[1][1]) / both:.0f} %); where they differ: Opus for the chain {Y[0][1]}, the independent reader for the chain {Y[1][0]}")
    return R


def set_b():
    """The remaining 81 differences (notebook H20): no place has a known answer.  Kinds: different, part."""
    K = {it["id"]: it for it in json.load(open(f"{D}/KEY_set_b.json", encoding="utf-8"))}
    div = set(json.load(open(f"{D}/set_b_word_division.json")))
    cats = ("reading", "reference", "unresolved"); T = collections.Counter(); X = collections.Counter(); hi = collections.Counter()
    for j in ("h0", "h1", "h2", "h3"):
        A = {"sol": read(f"{D}/set_b/judge_{j}/answers.tsv"), "opus": read(f"{D}/set_b/judge_{j}/answers_opus.tsv")}
        for n in A["opus"]:
            it = K[f"{j}-{n:02d}"]; r = {w: it["role"].get(A[w][n][0], "unresolved") for w in A}
            groups = [it["kind"], "fold %d" % it["fold"], "all 81"] + (["without the 12 of word division"] if it["id"] not in div else ["word division only"])
            for g in groups:
                for w in A:
                    T[(g, w, r[w])] += 1
                    if A[w][n][1] >= 90: hi[(g, w, r[w])] += 1
                X[(g, r["opus"], r["sol"])] += 1
    for g in ("different", "part", "all 81", "without the 12 of word division", "word division only", "fold 0", "fold 1", "fold 2"):
        for w in ("opus", "sol"):
            a, b, u = (T[(g, w, c)] for c in cats)
            print(f"set_b {w:5s} {g}: chain's {a} / transcription's {b}, unresolved {u}  ({100 * a / max(1, a + b):.0f} % of {a + b} decided; at certainty 90 or over {hi[(g, w, 'reading')]} / {hi[(g, w, 'reference')]})")
        Y = [[X[(g, a, b)] for b in cats] for a in cats]; both = sum(Y[i][k] for i in (0, 1) for k in (0, 1))
        print(f"set_b {g}: Opus judge (rows) by independent reader (columns): {Y} | both decide {both}, same choice {Y[0][0] + Y[1][1]}")
    return T, X


if __name__ == "__main__":
    main()
