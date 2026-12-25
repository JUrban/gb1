"""Descriptive fair-coin reference for the two directions of the H1 reverse control."""
from fractions import Fraction
from math import comb


def direction(n):
    if type(n) is not int or n < 1:
        raise ValueError("Need a positive number of decided comparisons")
    cutoff = (3 * n + 4) // 5
    one = Fraction(sum(comb(n, k) for k in range(cutoff, n + 1)), 2 ** n)
    return cutoff, one, 2 * one


if __name__ == "__main__":
    assert direction(1) == (1, Fraction(1, 2), 1)
    assert direction(5) == (3, Fraction(1, 2), 1)
    for n in (50, 45, 40, 35, 30, 25):
        cutoff, one, either = direction(n)
        print(f"{n}: {cutoff} votes, {float(one):.3%} one direction, {float(either):.3%} either")
