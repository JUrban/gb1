"""Of the judged word differences of 1929/30 (set_a without r1-19, set_b): which pairs stand in every least-cost alignment
of their two rows (two_readings.forced), which depend on a tie; and how the two judges decided in each group.  Counts only."""
import collections, json, os, re, sys
sys.path[:0] = ["/project/scripts", "/project/src"]
import cv, two_readings as T
from look_again import load_answers
from htr.charset import normalize
from outline_score import read, D
clean = lambda t: " ".join(normalize(t).split()); wd = lambda t: re.sub(r"[^a-zäöü0-9]", "", t)
core = lambda w: T.MARK if "¤" in w else wd(w)
L = cv.arm_lines("a1_lmb"); ROWS = {}
for k in (0, 1, 2):
    a1, _ = load_answers([f"/project/data/correct/a1_lmb/text_v1_opus/f{k}"]); a2, _ = load_answers([f"/project/data/correct/a1_lmb/look_v1_opus/f{k}"])
    for key, r in L[k][1].items():
        k2 = (key[0], int(key[1])); first = (r.get("lm_text") or "").split(); v1, v2 = a1.get(k2) or {}, a2.get(k2)
        now = clean(v1.get("strict") or " ".join(first)).split(); fin = clean(v2["final"]).split() if v2 and (v2.get("final") or "").strip() else None
        ROWS[(k,) + k2] = (fin if fin is not None else now, r["text"].split())
R, miss = [], 0
for name, folders in (("set_a", ("r0", "r1", "r2")), ("set_b", ("h0", "h1", "h2", "h3"))):
    K = {it["id"]: it for it in json.load(open(f"{D}/KEY_{name}.json", encoding="utf-8"))}
    div = set(json.load(open(f"{D}/set_b_word_division.json"))) if name == "set_b" else set()
    for j in folders:
        A = {"sol": read(f"{D}/{name}/judge_{j}/answers.tsv"), "opus": read(f"{D}/{name}/judge_{j}/answers_opus.tsv")}
        for n in A["opus"]:
            it = K[f"{j}-{n:02d}"]
            if it["kind"] == "control" or it["id"] == "r1-19": continue
            out, ref = ROWS[(it["fold"], it["page"], it["row"])]
            jx = it["nth"] - 1
            if jx >= len(out) or wd(out[jx]) != it["hyp"]:
                miss += 1; continue
            # cores without bare punctuation, with the index maps
            oi = [t for t, w in enumerate(out) if core(w)]; ri = [t for t, w in enumerate(ref) if core(w)]
            a, b = [core(out[t]) for t in oi], [core(ref[t]) for t in ri]
            must = T.forced(a, b); ja = oi.index(jx)
            if "ref_i" in it:
                ok = (ja, ja + 1, ri.index(it["ref_i"]), ri.index(it["ref_i"]) + 1) in must
            else:
                ok = any(s[0] == ja and s[1] == ja + 1 and s[3] - s[2] == 1 and b[s[2]] == it["ref"] for s in must)
            steps = [s for s in T.align(a, b) if s[0] != "="]
            lone = sum(1 for s in steps if s[0] in ("D", "I"))            # words only one row has, anywhere in the row
            R.append(dict(forced=ok, lone=lone > 0, div=it["id"] in div,
                          opus=(it["role"].get(A["opus"][n][0], "unresolved"), A["opus"][n][1]), sol=(it["role"].get(A["sol"][n][0], "unresolved"), A["sol"][n][1])))
print("judged differences:", len(R), "| rows not found again:", miss)
def show(lab, rows):
    n = len(rows)
    if not n: print(f"{lab}: 0"); return
    both = [r for r in rows if r["opus"][0] != "unresolved" and r["sol"][0] != "unresolved"]
    same = sum(r["opus"][0] == r["sol"][0] for r in both)
    sure = [r for r in both if r["opus"][1] >= 90 and r["sol"][1] >= 90]
    ssame = collections.Counter(r["opus"][0] if r["opus"][0] == r["sol"][0] else "differ" for r in sure)
    un = collections.Counter(w for r in rows for w in ("opus", "sol") if r[w][0] == "unresolved")
    ch = {w: collections.Counter(r[w][0] for r in rows) for w in ("opus", "sol")}
    print(f"{lab}: {n} | Opus chain's/transcription's/unresolved {ch['opus']['reading']}/{ch['opus']['reference']}/{ch['opus']['unresolved']}, "
          f"second make {ch['sol']['reading']}/{ch['sol']['reference']}/{ch['sol']['unresolved']} | both decide {len(both)}, same choice {same} ({100 * same / max(1, len(both)):.0f} %) "
          f"| both sure (90+) {len(sure)}: chain's {ssame['reading']}, transcription's {ssame['reference']}, differ {ssame['differ']}")
show("all", R)
show("pair stands in every best alignment of its row", [r for r in R if r["forced"]])
show("pair depends on a tie", [r for r in R if not r["forced"]])
show("  tie, not a word division", [r for r in R if not r["forced"] and not r["div"]])
show("forced, row has a word only one side has", [r for r in R if r["forced"] and r["lone"]])
show("forced, rows of equal length in words", [r for r in R if r["forced"] and not r["lone"]])
