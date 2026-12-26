"""Score the outline-only judgments in annotations/outline_judge (notebook H19): the independent reader's answers
(answers.tsv, gpt-6.2-sol, the other worker's run sol-h19) and the three Opus judges' (answers_opus.tsv), against the keys,
and place by place against each other.   usage: python scripts/outline_score.py"""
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
    return out


if __name__ == "__main__":
    main()
