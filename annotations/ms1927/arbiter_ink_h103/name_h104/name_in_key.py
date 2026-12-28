"""H104: the one name of H99's six rows, as each typist has it, counted in the draft's formulas.  Sums only: no name,
word or formula is printed.  usage: name_in_key.py PLAN.json"""
import sys, json, os, collections
HERE = "/project"
sys.path[:0] = [f"{HERE}/scripts/ms1927", f"{HERE}/scripts", f"{HERE}/src"]
os.environ["GB_NO_1927"] = "1"
import collate as C, style_rule as SR, marks as MK
from formulas import fnorm, from_group
o = json.load(open(f"{HERE}/annotations/ms1927/arbiter_ink_h99/outcome.json", encoding="utf-8"))
rows = [x for x in o["places"] if SR.group_name(x["first"], x["second"])]
names = collections.Counter(); pages = set()
for x in rows:
    a, b = fnorm(x["first"]), fnorm(x["second"]); p, q = from_group(x["first"]), from_group(x["second"])
    idx = [i for i, (u, v) in enumerate(zip(a, b)) if u != v and (p[i] or q[i])]
    runs = []
    for i in idx:
        if runs and i == runs[-1][-1] + 1: runs[-1].append(i)
        else: runs.append([i])
    for r in runs:
        names[(tuple(a[i] for i in r), tuple(b[i] for i in r))] += 1
    pages.add(x["pname"])
print("rows of a name typed as one command:", len(rows), "| on pages:", len(pages), "| different names (first, second):", len(names),
      "| letters in the name:", sorted({len(k[0]) for k in names}), "| rows a name:", sorted(names.values()))
german = lambda seq: sum(str(s).startswith("FR") for s in seq)
for (fa, fb), n in names.items():
    print(f"  a name on {n} rows: German letters in the first reading's {german(fa)} of {len(fa)}, in the second's {german(fb)} of {len(fb)}")
plan = json.load(open(sys.argv[1])); key = None; T = collections.Counter()
def count(seq, sym):
    return sum(tuple(sym[i:i + len(seq)]) == tuple(seq) for i in range(len(sym) - len(seq) + 1))
for b, v in sorted(plan.items(), key=lambda kv: int(kv[0])):
    C.setup(os.path.join(HERE, "data/ms1927", v["run"]), os.path.join(HERE, v["map"]))
    key = key or C.answer_key()
    C.a.ref, C.a.refnc, C.a.fkey = key; C.a.nums = [x["page"] for x in C.a.ref]; b = int(b)
    if str(b) not in C.a.fkey:
        continue
    here = bool(set(C.block_pages(b)) & pages); R = C.mixed_key(b); T["blocks"] += 1; T["blocks that hold the rows"] += here
    for r in R:
        if r[0] != "m":
            continue
        T["formulas of the draft"] += 1
        for (fa, fb), n in names.items():
            ca, cb = count(fa, r[1]), count(fb, r[1])
            T["the name as the first reading has it, all blocks"] += ca; T["the name as the second reading has it, all blocks"] += cb
            if here:
                T["the name as the first reading has it, blocks of the rows"] += ca; T["the name as the second reading has it, blocks of the rows"] += cb
for k, v in sorted(T.items()): print(k, v)
# extra, not registered: does the draft have the name's letters as a plain word (outside a formula)?
W = collections.Counter(); key = None
plain = lambda seq: "".join(str(s)[2:] if str(s).startswith("FR") else str(s) for s in seq)
for b, v in sorted(plan.items(), key=lambda kv: int(kv[0])):
    C.setup(os.path.join(HERE, "data/ms1927", v["run"]), os.path.join(HERE, v["map"]))
    key = key or C.answer_key()
    C.a.ref, C.a.refnc, C.a.fkey = key; C.a.nums = [x["page"] for x in C.a.ref]; b = int(b)
    if str(b) not in C.a.fkey:
        continue
    here = bool(set(C.block_pages(b)) & pages)
    for r in C.mixed_key(b):
        for (fa, fb), n in names.items():
            s = plain(fb)
            if r[0] == "w":
                W["words of the draft"] += 1
                hit = str(r[1]).strip(".,;:()") == s; low = str(r[1]).strip(".,;:()").lower() == s.lower()
                W["the name as a word, all blocks"] += hit; W["the name as a word whatever the case, all blocks"] += low
                if here: W["the name as a word, blocks of the rows"] += hit; W["the name as a word whatever the case, blocks of the rows"] += low
            else:
                j = "".join(plain([x]) for x in r[1])
                W["formulas that hold the name's letters in a row, in any alphabet or mix, all blocks"] += s.lower() in j.lower()
                if here: W["formulas that hold the name's letters in a row, in any alphabet or mix, blocks of the rows"] += s.lower() in j.lower(); W["formulas of the draft in the blocks of the rows"] += 1
for k, v in sorted(W.items()): print("extra:", k, v)
