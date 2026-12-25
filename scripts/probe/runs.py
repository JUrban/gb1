"""python runs.py PHASE PART NPARTS: works through the runs of a phase (existing results are skipped)."""
import sys
sys.path.insert(0, "/project/data/agents/probe")
SCH = ["r0", "r2", "r3", "r1", "r4"]
def grid(tag, **kw):
    L = []
    for size, subs in kw.pop("sizes"):
        for sub in subs:
            for k in kw.get("folds", (0, 1)):
                for s in kw.get("schemes", SCH):
                    L.append(dict({x: y for x, y in kw.items() if x not in ("folds", "schemes")}, name=f"{tag}_{s}_f{k}_{size}_{sub}", scheme=s, fold=k, size=size, subset=sub, seed=sub))
    return L
FULL = [(0.0, [0]), (0.25, [0, 1, 2]), (1.0, [0, 1]), (0.1, [0, 1, 2]), (0.5, [0, 1, 2])]
PH = dict(
    main=lambda: grid("main", feat="p1", head="conv", init="warm", aug=1, sizes=FULL),
    a1=lambda: grid("a1", feat="a1", head="conv", init="warm", sizes=[(0.25, [0]), (1.0, [0])]),
    l3=lambda: grid("l3", feat="p1l3", head="conv", init="warm", aug=1, sizes=[(0.0, [0]), (0.25, [0, 1]), (1.0, [0])]),
    cold=lambda: grid("cold", feat="p1", head="conv", init="cold", aug=1, steps=2000, sizes=[(1.0, [0])]),
    top=lambda: grid("top", feat="p1l3", head="top", init="own", aug=1, lr=3e-4, steps=600, sizes=[(0.0, [0]), (0.25, [0])], schemes=["r0", "r2"]),
    shuffle=lambda: grid("shuffle", feat="p1", head="conv", init="warm", aug=1, shuffle=1, sizes=[(1.0, [0])], schemes=["r0", "r2"]),
)
if __name__ == "__main__":
    from train import run, warm, warm_path
    import os
    ph, part, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    if ph.startswith("warm"):
        job = ph[5:]
        for j, s in enumerate(SCH):
            if j % n == part and not os.path.exists(warm_path(s, job, "conv")): warm(s, job, "conv")
    else:
        for j, r in enumerate(PH[ph]()):
            if j % n == part: run(r)
