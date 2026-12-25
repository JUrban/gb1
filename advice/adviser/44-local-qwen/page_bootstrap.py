"""Paired page resampling including pages without scored reference words."""
import numpy as np


def bootstrap(deltas, sizes, seed=4441):
    """Same first 10,000 draws as fold1.bootstrap. Redraw only a whole sample with zero words."""
    if not len(sizes) or len(sizes) != len(deltas) or any(
            type(n) is not int or n < 0 or type(d) is not int or (n == 0 and d != 0)
            for d, n in zip(deltas, sizes)) or not sum(sizes):
        raise ValueError("Invalid page denominators")
    rng = np.random.default_rng(seed)
    values = []
    draws = 0
    while len(values) < 10000:
        i = rng.integers(0, len(deltas), size=(10000-len(values), len(deltas)))
        denom = np.asarray(sizes)[i].sum(1)
        good = denom > 0
        values.extend(100*np.asarray(deltas)[i].sum(1)[good]/denom[good])
        draws += len(denom)
    return np.percentile(values, [2.5, 97.5]).tolist(), draws-10000
