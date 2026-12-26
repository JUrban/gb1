import sys, os
H = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path[:0] = [H, os.path.join(H, "..", "tools")]
import p11, p12, p13
fs = {k: getattr(m, k) for m in (p11, p12, p13) for k in dir(m) if len(k) == 3 and k[0] == "L" and k[1:].isdigit() and getattr(m, k).__module__ == m.__name__}
for k in sorted(fs):
    ok, txt = fs[k]()
    print(f"{k}\t{'PASS' if ok else 'FAIL'}\t{txt}")
