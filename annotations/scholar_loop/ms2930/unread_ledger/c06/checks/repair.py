"""L13: one letter of r12 changed - which readings are identical and make group IV fix the table of ~ ?"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from claims import *
s = IV_read["e3"]; out = []
for i, ch in enumerate(s):
    if ch in "ABC":
        for d in "ABC":
            r = s[:i] + d + s[i + 1:]
            if d != ch and taut(r):
                g = dict(IV, e3=r); I2 = [[0, 1], [0, 0]]
                try: n = [T for T in itertools.product((0, 1), repeat=4) if all(holds_fn(x)(I2, None, None, None, [T[:2], T[2:]], (0, 1), {0}) for x in g.values())]
                except Exception as e: n = [e]
                out.append((r, "tables left for ~: %d" % len(n)))
print(out)
