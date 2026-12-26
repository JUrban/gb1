"""Finding aid: lines of the unit ledgers that speak of a page outside their unit, or 'fails on the paper'."""
import glob, re, sys, collections
mode = sys.argv[1]
def rows():
    for f in sorted(glob.glob("units/c*/ledger.tsv")):
        u = f.split("/")[1]
        for l in open(f, encoding="utf8"):
            c = l.rstrip("\n").split("\t")
            if len(c) >= 12 and re.match(r"L\d+", c[0]):
                yield u, c
pages = {}
for l in open("digest.md", encoding="utf8"):
    m = re.match(r"## (c\d\d) \((.*)\)", l)
    if m: pages[m[1]] = [int(x) for x in re.findall(r"\d+", m[2])]
if mode == "status":
    print(collections.Counter((c[9] if len(c[9]) < 40 else c[9][:40]) for u, c in rows()))
    print(sum(1 for _ in rows()), collections.Counter(c[6] for u, c in rows()).most_common(12))
if mode == "paper":
    for u, c in rows():
        if "paper" in c[9]: print(u, c[0], c[1], c[2], "|", c[4][:110], "|", c[5][:150], "|", c[6])
if mode == "cross":
    for u, c in rows():
        t = " ".join(c[4:6] + c[10:12] + c[7:9])
        ps = set()
        for m in re.finditer(r"\b(?:p\.|pp\.|page|pages|S\.)\s*(\d+)(?:\s*(?:,|and|-|–)\s*(\d+))?", t):
            ps |= {int(x) for x in m.groups() if x and int(x) <= 125}
        out = sorted(p for p in ps if p not in pages[u])
        if out: print(u, c[0], c[1][-3:], c[2][:14], "->", out, "|", c[4][:120], "|", c[6][:5])
if mode == "line":
    for a in sys.argv[2:]:
        u, l = a.split(":")
        want = set(l.split(","))
        for uu, c in rows():
            if uu == u and c[0] in want: print(u, " || ".join(c)[:int(1100)]); print()
if mode == "unit":
    for u, c in rows():
        if u == sys.argv[2]: print(c[0], c[1][-3:], c[2][:16], c[3][:8], "|", c[4][:int(sys.argv[3])], "|", c[6][:5], c[9][:8])
