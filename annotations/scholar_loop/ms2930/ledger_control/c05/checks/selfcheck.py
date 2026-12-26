"""Do the 'as read' formulas of run_all.py agree with the tokens of text.md?  Prints only differences and a count."""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_all as R
def norm(s):
    s = s.replace(r"\{", "(").replace(r"\}", ")").replace("[", "(").replace("]", ")").replace(r"\frU", "U")
    for a, b in (("U", "U"), ("V", "V"), ("A", "fA"), ("B", "fB"), ("F", "FF"), ("C", "L")): s = s.replace(r"\mathfrak{%s}" % a, b)
    s = s.replace(r"\frA", "fA").replace(r"\frB", "fB").replace(r"\seq", "->").replace(r"\to", "->").replace(r"\lor", "|").replace(r"\vee", "|")
    return re.sub(r"\\overline\{(\w)\}", r"~\1", s).strip("$")
n = 0
for k, f in list(R.R.items()) + [("17.19", R.F17), ("19.6", R.G)]:
    pg, row = map(int, k.split("."))
    t = open(os.path.join(R.ROOT, f"page{pg:03d}", "text.md"), encoding="utf-8").read()
    line = re.search(rf"^r{row:02d} \|.*$", t, re.M).group(0)
    got = []
    for x in re.findall(r"\$[^$]*\$", line):
        try: got.append(R.P(norm(x)))
        except ValueError: pass
    n += R.P(f) in got
    if R.P(f) not in got: print("differs", k, line[:120])
print(n, "agree")
