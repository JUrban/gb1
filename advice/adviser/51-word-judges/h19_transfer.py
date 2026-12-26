"""Reproduce H19e from counts and separate sampling from transfer of the two error rates."""
from fractions import Fraction as F

P = F(76, 89)
S = F(32, 33)
C = F(31, 33)


def prevalence(p, s, c):
    if not 1-c <= p <= s or s+c <= 1:
        raise ValueError("Rates incompatible with observed share under exact moment matching")
    return (p+c-1)/(s+c-1)


def floor(p, s, c, missing):
    """Lower bound with at most missing fraction neither right, always voting for chain there."""
    h = max(F(0), (p+c-1-c*missing)/(s+c-1))
    return h


if __name__ == "__main__":
    h = prevalence(P, S, C)
    assert h*S + (1-h)*(1-C) == P
    print("Point estimate", float(h))
    print("Majority threshold c", float(1+S-2*P))
    for k in (0, 5, 10, 20, 30):
        nh = F(k, 89)
        low = floor(P, S, C, nh)
        assert 0 <= low <= 1-nh
        assert S*low+(1-C)*(1-nh-low)+nh == P
        print("Neither out of 89", k, "conditional lower bound", round(float(low), 5))
    # Two possible latent truth tables, each with rows (chain correct,
    # draft correct) and columns (judge prefers chain, judge prefers draft).
    for a, b, d, e in [(75, 3, 1, 10), (43, 1, 33, 12)]:
        assert (a+d, b+e) == (76, 13)
        s, c = F(a, a+b), F(e, d+e)
        assert prevalence(P, s, c) == F(a+b, 89)
        print("Chain true", a+b, "of 89, s and c on disagreements", s, c)
