"""Withhold the query text and compare identical donor lists under three query assignments."""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment

from cases55 import HERE, archive, digest, freeze
from local55 import inventory, memory, nearby, query


def rotate(widths, distant):
    result = {}
    for f in sorted({k[0] for k in widths}):
        ids = sorted((k for k in widths if k[0] == f), key=lambda k: (widths[k], k))
        n = len(ids)
        if n < 2:
            raise ValueError("no substitute")
        if distant:
            # Minimum total cyclic displacement, secondary cost spreads the displacement.
            cost = np.array(
                [
                    [
                        (
                            np.inf
                            if abs(k[1] - v[1]) <= 1
                            else ((j - i) % n) * n**3 + ((j - i) % n) ** 2
                        )
                        for j, v in enumerate(ids)
                    ]
                    for i, k in enumerate(ids)
                ]
            )
            ii, jj = linear_sum_assignment(cost)
            result.update((ids[i], ids[j]) for i, j in zip(ii, jj, strict=True))
        else:
            result.update(zip(ids, ids[1:] + ids[:1], strict=True))
    if (
        set(result) != set(widths)
        or set(result.values()) != set(widths)
        or any(k == v for k, v in result.items())
    ):
        raise ValueError("not a derangement")
    return result


def predict(rows, units, positions, x):
    keys = sorted(k for k in rows if k[1:] != (42, 1))
    widths = {}
    for k in keys:
        indices = units.get((*k[1:], 1), [])
        if indices:
            pos = positions[indices[0]]
            widths[k] = pos[6] - pos[4]
    regular = rotate(widths, False)
    far = rotate(widths, True)
    named = memory(rows)
    data = []
    for k in keys:
        donors = nearby(k, {k: {"chain": (), "a1": ()}}, named)

        def best(which, t=1, donors=donors):
            match = query(which, donors, t, units, x, True)
            return match["word"] if match else None

        result = {
            "frequency": min(donors, key=lambda w: (-len(donors[w]), w), default=None),
            "component": best(k),
            "token": best(k, 0),
            "regular": best(regular[k]) if k in regular else None,
            "far": best(far[k]) if k in far else None,
        }
        overlap = any(regular.get(k) in ds for ds in donors.values())
        if any(far.get(k) in ds for ds in donors.values()):
            raise ValueError("distant substitute is a donor")
        data.append((k, donors, result, overlap, regular.get(k), far.get(k)))
    return data


def aggregate(cases):
    names = ["component", "token", "frequency", "regular", "far"]
    scores = {}
    for n in names:
        hits = [out[n] == word for word, out, _, _, _ in cases]
        comp = [out["component"] == word for word, out, _, _, _ in cases]
        scores[n] = {
            "hits": sum(hits),
            "proposals": sum(out[n] is not None for _, out, _, _, _ in cases),
            "component_only": sum(a and not b for a, b in zip(comp, hits, strict=True)),
            "other_only": sum(b and not a for a, b in zip(comp, hits, strict=True)),
        }
    return {
        "n": len(cases),
        "regular_self": sum(item[2] for item in cases),
        "pages": len({item[3][1] for item in cases}),
        "types": len({r[0] for r in cases}),
        "scores": scores,
    }


def main(path):
    rows, _ = archive()
    if freeze(rows) != json.loads((HERE / "selected.json").read_text()):
        raise ValueError("changed readings")
    frozen = predict(rows, *inventory(path, rows))
    receipt = digest(frozen)
    _, refs = archive(scoring=True)
    scored = []
    available = []
    for k, donors, result, same, *_ in frozen:
        if not refs[k] or not (w := refs[k][0]).isalpha() or len(w) < 3:
            continue
        miss = all(rows[k][a][:1] != (w,) for a in ("chain", "a1"))
        item = (w, result, same, k, miss)
        scored.append(item)
        if w in donors:
            available.append(item)
    return {
        "frozen": len(frozen),
        "receipt": receipt,
        "scored": aggregate(scored),
        "supported": aggregate(available),
        "neither_first": aggregate([r for r in scored if r[-1]]),
        "supported_neither": aggregate([r for r in available if r[-1]]),
        "supported_by_fold": {
            str(f): aggregate([r for r in available if r[3][0] == f]) for f in (0, 1, 2)
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("inventory", type=Path)
    print(json.dumps(main(parser.parse_args().inventory), indent=2, sort_keys=True))
