import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import claims
for name in sorted(k for k in vars(claims) if k[0] == "L" and k[1:].isdigit()):
    try: ok, what = getattr(claims, name)()
    except Exception as e: ok, what = False, "ERROR %r" % e
    print(name, "PASS" if ok else "FAIL", what, sep="\t", flush=True)
