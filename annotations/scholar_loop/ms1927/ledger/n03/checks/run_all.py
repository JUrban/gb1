import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import claims
for name in sorted(n for n in dir(claims) if re.fullmatch(r"L\d\d", n)):
    ok, text = getattr(claims, name)()
    print(name, "PASS" if ok else "FAIL", text, sep="\t")
