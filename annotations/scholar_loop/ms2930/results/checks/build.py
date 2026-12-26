"""Writes results.tsv and slips.tsv from results_[abc].txt and slips_src.txt; checks every ledger line named and every
formula in checker syntax (truth table, or domains of 1 and 2, with 3 where that is quick).  Writes checks/map.json (slip key -> number)."""
import sys, re, json, glob, collections
sys.path.insert(0, "tools")
import logic
from logic import *
SEP = "¦"
rd = lambda f: [l.rstrip("\n").split(SEP) for l in open(f, encoding="utf8") if l.strip()]
led = {}
for f in glob.glob("units/c*/ledger.tsv"):
    for l in open(f, encoding="utf8"):
        c = l.split("\t")
        if re.match(r"L\d+", c[0]): led[f.split("/")[1], c[0]] = c
def lines(unit, s):
    out = []
    for part in s.split(";"):
        u, _, l = part.rpartition(":"); u = u or unit
        for x in l.split(","):
            if (u, x) not in led: err.append(f"no ledger line {u}:{x}")
        out.append(u + ":" + l)
    return ";".join(out)
err = []
MODE = {"2": "computed twice", "1": "computed once, function read", "h": "by hand"}
sl = rd("checks/slips_src.txt"); num = {r[0]: f"S{i:02d}" for i, r in enumerate(sl, 1)}
json.dump(num, open("checks/map.json", "w"))
with open("slips.tsv", "w", encoding="utf8") as o:
    for r in sl:
        assert len(r) == 10, r
        k, u, pg, pl, kind, st, right, how, ll, note = r
        o.write("\t".join([num[k], u, pg, pl, kind, st, right, MODE[how], lines(u.split(",")[0], ll), note]) + "\n")
ST = {"P": "proved on the page", "R": "proved on the page with a repair", "S": "stated, proof supplied by a reader", "T": "stated, tested only", "N": "stated, not checked", "F": "fails as written", "O": "left open by the page"}
OVER = {  # status after a second look at the proofs: definitions and axioms are "stated"; a page with a fault that must be put right is "with a repair"
 "Group I: sets": "T", "Group II: pairs": "T", "Separation by classes": "T", "Axioms for basic relations with equality": "S", "Order and cut": "S", "The chain": "S", "At most countable": "S",
 "Infinity, first definition": "S", "Infinity, second definition": "S", "The concept of number": "S", "Loewenheim's theorem on an example": "R", "Replacement of a part by a transformable one": "R",
 "Derivable from each other is weaker than transformable": "R", "Darii derived": "R", "The two principal inferences": "R", "The schema for v can replace III 3": "R", "(x)(A(x)&B) ~ (x)A(x)&B": "R",
 "(x)(A(x)&B(x)) ~ (x)A(x)&(x)B(x)": "R", "Decision for the prefix all...all being...being": "R", "Decision of the one-place calculus": "R", "Exchange of (X) and (x)": "R", "Second infinite example: dyadic fractions": "S",
 "Validity depends on the domain; on k things it is k-fold identity": "S", "Nineteen moods, of which fifteen hold without existential import": "P"}
used = set(); rows = []; seen = collections.Counter(); syn = collections.Counter()
for f in "abc":
    for r in rd(f"checks/results_{f}.txt"):
        if len(r) != 8: err.append(f"{len(r)} columns: {r[:3]}"); continue
        u, pg, title, stm, fo, st, ll, note = r
        if title in OVER: st = OVER[title]; used.add(title)
        for k in re.findall(r"\{(p\d+[a-z])\}", note):
            if k not in num: err.append("no slip " + k)
        note = re.sub(r"\[?\{(p\d+[a-z])\}\]?", lambda m: f"[{num.get(m[1], '?')}]", note)
        ll = lines(u.split(",")[0], ll)
        if fo != "-":
            try:
                g = parse(fo)
                if "(" in re.sub(r"[^A-Za-z(]", "", fo) and re.search(r"[A-Za-z]\(|=", fo):
                    p, fr = logic._signature(g); big = max(list(p.values()) or [0])
                    try: v = valid_upto(fo, 3, 60000)
                    except ValueError:
                        try: v = valid_upto(fo, 2, 1200000)
                        except ValueError: v = valid_upto(fo, 1); syn["one thing only: " + title[:40]] += 1
                    good = v is None
                else: good = taut(fo)
            except ValueError as e: err.append(f"{title}: {e}"); good = True
            syn["ok" if good else "refuted"] += 1
            if not good: err.append(f"refuted: {title}")
        rows.append([u, pg, title, stm, fo, ST[st], ll, note]); seen[ST[st]] += 1
with open("results.tsv", "w", encoding="utf8") as o:
    for i, r in enumerate(rows, 1): o.write("\t".join([f"R{i:03d}"] + r) + "\n")
for t in set(OVER) - used: err.append("override not used: " + t)
cited = collections.Counter();
for r in rows:
    for part in r[6].split(";"):
        u, l = part.split(":")
        for x in l.split(","): cited[u, x] += 1
miss = [k for k in led if k not in cited]
print(len(rows), dict(seen)); print(len(sl), dict(collections.Counter(r[4] for r in sl)), dict(collections.Counter(MODE[r[7]] for r in sl)))
print("formulas", dict(syn)); print("errors", len(err)); print("\n".join(err[:40]))
by = collections.defaultdict(list)
for u, x in sorted(miss): by[u].append(x)
print("ledger lines not cited in results:", len(miss)); print("; ".join(f"{u} {','.join(v)}" for u, v in sorted(by.items())))
