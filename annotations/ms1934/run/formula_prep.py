"""1934, step 8: packets for the second reading of the formulas.  Pages whose collated list holds a formula of eleven or
more symbols; two pages a packet; the collator's packet without the collator's answers, plus config/formula_reader.md.
usage: formula_prep.py APPLIED_DIR   (prints counts only)"""
import glob, json, os, shutil, sys
sys.path[:0] = ["/project/scripts/ms1927", "/project/scripts", "/project/src"]
from formulas import fnorm
M = "/tmp/claude-1001/s/330651796628/scratchpad/m34"; applied = sys.argv[1]
where = {}
for f in sorted(glob.glob(M + "/c??_index.json")):
    for e in json.load(open(f)): where[e["name"]] = (f[:-11], e)
handed = [l.strip() for l in open(M + "/packet_files.txt")]
assert not any(os.path.basename(r) in ("edits.tsv", "notes.md") for r in handed), "the list of handed-out files holds answers"
man = [m["name"] for m in json.load(open("/project/data/ms1934/R1/pages.json"))]; chosen = []; n4 = n11 = 0
for name in man:
    p = f"{applied}/{name}.json"
    if not os.path.exists(p): continue
    L = [len(fnorm(t["text"]) or ()) for t in json.load(open(p, encoding="utf-8"))["tokens"] if not t["struck"] and t["text"].startswith("$")]
    if any(x >= 11 for x in L): chosen.append(name); n4 += sum(x >= 4 for x in L); n11 += sum(x >= 11 for x in L)
REPEAT = [{22, 24, 26}, {23, 27}, {46, 50}, {47, 51}]          # positions that show the same sheet: never to one second reader
same_sheet = lambda a, b: any(man.index(a) + 1 in g and man.index(b) + 1 in g for g in REPEAT)
packs = []
for name in chosen:
    if packs and len(packs[-1]) == 1 and not same_sheet(packs[-1][0], name): packs[-1].append(name)
    else: packs.append([name])
assert not any(len(p) == 2 and same_sheet(*p) for p in packs)
for i, names in enumerate(packs, 1):
    d = f"{M}/f{i:02d}"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); ix = []
    src0 = where[names[0]][0]
    for f in ("BRIEF.md", "notation_1.png", "notation_2.png", "notation.md", "sigla.png"): shutil.copyfile(f"{src0}/{f}", f"{d}/{f}")
    shutil.copyfile("/project/config/formula_reader.md", f"{d}/FORMULAS.md")
    for name in names:
        src, e = where[name]; pid = e["pid"]
        pk = os.path.basename(src)                           # only the files the packet held before its collator worked in it
        for rel in handed:
            if rel.startswith(f"{pk}/{pid}/"):
                dst = f"{d}/{rel[len(pk) + 1:]}"; os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(f"{M}/{rel}", dst)
        ix.append({k: e[k] for k in ("pid", "name", "number", "run", "rows") if k in e})
    json.dump(ix, open(f"{d}_index.json", "w"), indent=1)
left = [f for f in glob.glob(M + "/f??/**", recursive=True) if os.path.basename(f) in ("edits.tsv", "notes.md")]
print("answer files in the new packets:", len(left))
print(f"{len(chosen)} pages with a formula of 11+ symbols ({n4} formulas of 4+, {n11} of 11+); {len(packs)} packets")
