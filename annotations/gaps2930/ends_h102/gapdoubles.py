"""H102, after the count: at the end disputes of the gap rows where the second reader typed the longer formula, what stands
next to the extra run in the collator's row (arbiter.extra_runs), by what the third blind typing has.  Sums only."""
import sys, json, collections, os
sys.path[:0] = ["/project/scripts", "/project/scripts/ms1927", "/project/src", "/project/src/edition"]
os.environ["GB_NO_1927"] = "1"
import formula_check as FC, arbiter as AR, gaps2930 as G
from formulas import differ_in
TEST = {25, 45, 64, 85, 91, 113}
APPLIED = [x for x in os.environ.get("GB_GAPS_APPLIED", "").split(",") if x]   # the folders of collated lists of the chain's last build (on the host)
inside = lambda a, b: bool(a) and len(a) < len(b) and any(tuple(b[s:s + len(a)]) == tuple(a) for s in range(len(b) - len(a) + 1))
d = json.load(open("/project/data/gaps2930/G3/third_readings.json", encoding="utf-8")); T = collections.Counter()
for name, rows in sorted(d["pages"].items()):
    pg = int("".join(c for c in name if c.isdigit())[:3])
    if pg in TEST: continue
    ap = next((f"{x}/{name}.json" for x in APPLIED if os.path.exists(f"{x}/{name}.json")), None)
    if ap is None: T["page list not found"] += 1; continue
    A = json.load(open(ap, encoding="utf-8"))
    for lid, out in sorted(rows.items()):
        toks, _ = G.repair_formula_lines([t for t in A["tokens"] if t["row"] == int(lid) and (t.get("pg") or name) == name], A.get("edits") or [])
        for o in out:
            if not o.get("second"): continue
            k = differ_in(o["text"], o["second"])
            if not k or "ends" not in k[0]: continue
            f1, f2 = tuple(FC.symbols(o["text"])), tuple(FC.symbols(o["second"])); f3 = tuple(FC.symbols(o["third"])) if o.get("third") else None
            for who, (longer, shorter, lt, st) in (("second reader", (f2, f1, o["second"], o["text"])), ("collator", (f1, f2, o["text"], o["second"]))):
                if not inside(shorter, longer): continue
                has = "none" if f3 is None else "the longer" if f3 == longer else "the shorter" if f3 == shorter else "neither"
                if who == "collator":
                    T[("the collator typed the longer; third has", has)] += 1; continue
                i = o["token_index"]
                if i >= len(toks) or toks[i].get("text") != o["text"]:
                    i = next((j for j, t in enumerate(toks) if t.get("text") == o["text"]), None)
                if i is None: T[("second reader longer", "token not found in the row")] += 1; continue
                runs = AR.extra_runs(toks, name, i, st, lt)
                kinds = sorted({r[2] for r in runs}) or ["no run found"]
                worst = "same formula" if "same formula" in kinds else "word" if "word" in kinds else "formula" if "formula" in kinds else "unread" if "unread" in kinds else kinds[0]
                T[("the second reader typed the longer; next to its extra run in the collator's row", worst, "third has " + has)] += 1
                T[("the second reader typed the longer; next to its extra run", worst)] += 1
for k_, v in sorted(T.items(), key=str): print(k_ if isinstance(k_, str) else " | ".join(k_), v)
