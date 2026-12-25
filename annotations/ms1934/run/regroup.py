"""1934: leave second photographs out of the stages after layout (as on the 1927 notebook, where they were left out before
the run).  Rewrites the text and image groups over the pages kept, names.txt and pages_spec.txt.  usage: regroup.py DROP_POSITION ..."""
import json, sys
M = "/tmp/claude-1001/s/330651796628/scratchpad/m34"; g = json.load(open(M + "/groups.json")); drop = sorted(int(x) for x in sys.argv[1:])
man = [m["name"] for m in json.load(open("/project/data/ms1934/R1/pages.json"))]; keep = [k for k in range(1, 64) if k not in drop]
n = len(keep); nt = 7; size = -(-n // nt)
g["text"] = {f"t{j + 1}": keep[j * size:(j + 1) * size] for j in range(nt) if keep[j * size:(j + 1) * size]}
g["look"] = {f"{j + 1:02d}": keep[3 * j:3 * j + 3] for j in range(-(-n // 3))}
last = list(g["look"])[-1]
if len(g["look"][last]) == 1:                                # no reader with a single page: the last two groups share four pages as 2 + 2
    prev = list(g["look"])[-2]; g["look"][last] = [g["look"][prev].pop()] + g["look"][last]
g["order"] = keep; g["dropped"] = drop
json.dump(g, open(M + "/groups.json", "w"))
open(M + "/names.txt", "w").write(",".join(man[k - 1] for k in keep))
spec = []; a = b = keep[0]
for k in keep[1:] + [None]:
    if k == b + 1: b = k; continue
    spec.append(f"{a}-{b}" if a != b else str(a)); a = b = k
open(M + "/pages_spec.txt", "w").write(",".join(spec))
print(n, "pages kept; dropped", drop, "| text groups", [len(v) for v in g["text"].values()], "| image groups", [len(v) for v in g["look"].values()], "| pages", ",".join(spec))
