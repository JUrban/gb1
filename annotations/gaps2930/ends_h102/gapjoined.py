"""1929/30 gap rows, sums only: doubtful formulas whose second typing is the collator's formula joined with what
stands next to it in the collator's row (formula_check.joined; a neighbouring formula is joined only if the second
reader typed nothing for it)."""
import sys, json, collections, os
sys.path[:0] = ["/project/scripts", "/project/scripts/ms1927", "/project/src", "/project/src/edition"]
os.environ["GB_NO_1927"] = "1"
import formula_check as FC, gaps2930 as G
TEST = {25, 45, 64, 85, 91, 113}
APPLIED = [x for x in os.environ.get("GB_GAPS_APPLIED", "").split(",") if x]
d = json.load(open("/project/data/gaps2930/G3/third_readings.json", encoding="utf-8")); T = collections.Counter()
for name, rows in sorted(d["pages"].items()):
    pg = int("".join(c for c in name if c.isdigit())[:3])
    if pg in TEST: continue
    ap = next((f"{x}/{name}.json" for x in APPLIED if os.path.exists(f"{x}/{name}.json")), None)
    if ap is None: T["page list not found"] += 1; continue
    A = json.load(open(ap, encoding="utf-8"))
    for lid, out in sorted(rows.items()):
        toks, _ = G.repair_formula_lines([t for t in A["tokens"] if t["row"] == int(lid) and (t.get("pg") or name) == name], A.get("edits") or [])
        typed = {o["token_index"] for o in out if o.get("second")}
        for o in out:
            T["formulas in the file"] += 1
            if not o.get("second") or FC.same_formula(o["text"], o["second"]): continue
            T["with another second typing"] += 1
            i = o["token_index"]
            if not (0 <= i < len(toks)) or FC.symbols(toks[i]["text"]) != FC.symbols(o["text"]):
                T["token not found in the row"] += 1; continue
            got = FC.joined(toks, i, o["second"], name, free=lambda u: u not in typed)
            if got:
                T["the second typing is the collator's joined with its neighbours"] += 1
                T[("third typing", "none" if not o.get("third") else "as the collator's" if FC.same_formula(o["third"], o["text"]) else "as the second's" if FC.same_formula(o["third"], o["second"]) else "another")] += 1
                T[("joined tokens", len(got) - 1)] += 1; T[("kept as" , str(o.get("kept"))[:24])] += 1
for k, v in sorted(T.items(), key=str): print(k if isinstance(k, str) else " | ".join(map(str, k)), v)
