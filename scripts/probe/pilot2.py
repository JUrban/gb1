"""Pilot on fold 0 only (warm conv heads): steps and learning rate, chosen on r0 AND r2 together."""
import sys; sys.path.insert(0,"/project/data/agents/probe")
from train import run
for a in sys.argv[1:]:
    scheme, size, steps, lr = a.split(":")
    run(dict(name=f"pilot_{size}_{steps}_{lr}_{scheme}", fold=0, scheme=scheme, feat="p1", aug=1, size=float(size), subset=7, seed=7, head="conv", init="warm", steps=int(steps), lr=float(lr)))
