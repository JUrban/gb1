import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common, p106, p107, p108, p109
for k in sorted(common.R):
    r, t = common.R[k]()
    print(k, "not checkable" if r is None else "PASS" if r else "FAIL", t, sep="\t")
