"""H102: the end disputes of the 1929/30 gap rows (collator against second formula reader) and what the third blind typing
has.  Sums only; with --places writes the places the rule would change to a file on the host (not printed)."""
import sys, json, collections
sys.path[:0] = ["/project/scripts", "/project/scripts/ms1927", "/project/src", "/project/src/edition"]
import formula_check as FC
from formulas import differ_in, fnorm, dist
TEST = {25, 45, 64, 85, 91, 113}
def inside(a, b):
    if not a or len(a) >= len(b): return None
    for s in range(len(b) - len(a) + 1):
        if tuple(b[s:s + len(a)]) == tuple(a): return "right" if s == 0 else "left" if s + len(a) == len(b) else "both"
    return None
d = json.load(open("/project/data/gaps2930/G3/third_readings.json", encoding="utf-8")); T = collections.Counter(); places = []
for name, rows in sorted(d["pages"].items()):
    pg = int("".join(c for c in name if c.isdigit())[:3])
    if pg in TEST: continue
    for lid, out in sorted(rows.items()):
        for o in out:
            if not o.get("second"): continue
            k = differ_in(o["text"], o["second"])
            if not k or "ends" not in k[0]: continue
            f1, f2 = tuple(FC.symbols(o["text"])), tuple(FC.symbols(o["second"])); f3 = tuple(FC.symbols(o["third"])) if o.get("third") else None
            T["end disputes"] += 1
            who = "the second reader" if inside(f1, f2) else "the collator" if inside(f2, f1) else "neither is a run inside the other"
            T[("the longer is typed by", who)] += 1
            if who.startswith("neither"): continue
            longer, shorter = (f2, f1) if who == "the second reader" else (f1, f2)
            has = "none" if f3 is None else "the longer" if f3 == longer else "the shorter" if f3 == shorter else "neither"
            T[("the third typing has", has)] += 1; T[("the longer is " + who + "'s; the third typing has", has)] += 1
            n = len(longer) - len(shorter); T[("signs more", "1" if n == 1 else "2-3" if n <= 3 else "4-9" if n <= 9 else "10+", has)] += 1
            if has == "neither":
                dl, ds = dist(list(longer), list(f3)), dist(list(shorter), list(f3))
                T[("the third has neither", "nearer the longer" if dl < ds else "nearer the shorter" if ds < dl else "as near", "and is longer than the shorter" if len(f3) > len(shorter) else "and is no longer than the shorter")] += 1
            if who == "the second reader" and has == "the longer":
                places.append(dict(name=name, page=pg, row=int(lid), token_index=o["token_index"], first=o["text"], second=o["second"], kept=o.get("kept")))
for k_, v in sorted(T.items(), key=str): print(k_ if isinstance(k_, str) else " | ".join(k_), v)
print("places where the collator's is the shorter and the third typing is the second reader's:", len(places), "| on pages:", len({p["page"] for p in places}))
if "--places" in sys.argv:
    json.dump(places, open(sys.argv[sys.argv.index("--places") + 1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
