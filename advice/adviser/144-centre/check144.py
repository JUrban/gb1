"""After the main comparison, repeat after dropping each photo and changing five labels."""

import numpy as np

import centre144 as c


def scores(sites, y, sims):
    policies = c.policies(sims, sites)
    ok = c.keep(len(y), [q for q, _ in policies.values()])
    order = c.stream.indexed(sites)
    output = []
    for select, read in (("full", "full"), ("full", "centre"), ("centre", "centre")):
        qs = policies[select, False][0]
        pred = c.predict(sims[read], order, y, qs)[1]
        output.append(int(((pred == y) & ok).sum()))
    return [int(ok.sum()), *output]


def check(sites, y, sims):
    print("eligible, full/full, full/centre, centre/centre")
    print("reference", scores(sites, y, sims))
    alt = c.stream.alternatives(sites, y)
    print("alternative", int((y != alt).sum()), scores(sites, alt, sims))
    for drop in c.stream.indexed(sites):
        keep = c.keep(len(y), [drop])
        subset = [s for s, inc in zip(sites, keep, strict=True) if inc]
        reduced = {name: m[np.ix_(keep, keep)] for name, m in sims.items()}
        print(sorted({sites[i].page for i in drop}), scores(subset, y[keep], reduced))


if __name__ == "__main__":
    sites, y = c.r.inventory()
    x = c.r.crops(sites)
    sims = {}
    for name in ("full", "centre"):
        v = c.patch_view(x, name)
        sims[name] = c.r.optical.similarity(v, v)
    check(sites, y, sims)
