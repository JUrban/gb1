"""Common-reference bounds on whole-formula edits, separate from H14 symbol-cost matching."""
from argparse import ArgumentParser
from fractions import Fraction
import json
from pathlib import Path

from pair_range import F, read


def counts(left, right):
    """Project each reading to long formulas, ignoring confidence and second-reader flags."""
    a, b = ([x.symbols for x in side if len(x.symbols) >= 4] for side in (left, right))
    return len(a), len(b), F.dist(a, b)


def bounds(pairs):
    """Add edit counts across aligned page pairs before dividing."""
    rows = [counts(a, b) for a, b in pairs]
    if not rows:
        raise ValueError("Need one or more photograph pairs")
    a, b, d = map(sum, zip(*rows))
    n = a+b
    return dict(pages=len(rows), left=a, right=b, distance=d,
                mean_edits_at_least=str(Fraction(d, 2)),
                per_emitted_at_least=str(Fraction(d, n)) if n else None,
                per_positive_reference_at_least=str(Fraction(d, n+d)) if n else "1")


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("paths", nargs="+", type=Path, help="left1 right1 [left2 right2 ...]")
    files = p.parse_args().paths
    if len(files) % 2:
        p.error("Expected two files per page")
    print(json.dumps(bounds((read(a), read(b)) for a, b in zip(files[::2], files[1::2])), indent=2))
