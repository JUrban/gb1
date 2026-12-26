"""Writes cross.tsv from cross_src.txt; the computation column is what the program prints."""
import sys, re, glob, json, collections
sys.path.insert(0, "checks"); sys.path.insert(0, "tools")
import xcomp, scomp
led = {(f.split("/")[1], l.split("\t")[0]) for f in glob.glob("units/c*/ledger.tsv") for l in open(f, encoding="utf8")}
n = collections.Counter(); comp = 0
with open("cross.tsv", "w", encoding="utf8") as o:
    for l in open("checks/cross_src.txt", encoding="utf8"):
        c = l.rstrip("\n").split("¦"); c = c[:8]
        assert len(c) == 8, c
        for m in re.finditer(r"(c\d\d)([^;:]*):", c[4] + ":"):
            for x in re.findall(r"L\d+", m[2]):
                if (m[1], x) not in led: print("no line", c[0], m[1], x)
        k = c[0] if c[5] == "C" else c[5]
        if k != "-":
            ok, t = (xcomp.X.get(k) or scomp.S[k])(); c[5] = f"{'PASS' if ok else 'FAIL'}: {t}"; comp += 1
        n[c[6]] += 1; o.write("\t".join(c) + "\n")
print(dict(n), "computed", comp)
missing = set(xcomp.X) - {l[:3] for l in open("checks/cross_src.txt", encoding="utf8")}; print("computed but not listed", missing)
