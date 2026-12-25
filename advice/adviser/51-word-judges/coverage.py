"""Small H19 sensitivity check. No candidate words, images or judgments."""
from fractions import Fraction


def qualifies(hits, decided, base):
    return decided > 0 and 4*hits >= 3*decided and 20*(16*hits-base*decided) >= 3*16*decided


def fewest_omissions(base):
    # All words-only answers are decisive. Only drop its incorrect answers.
    return next((d for d in range(17-base) if qualifies(base, 16-d, base)), None)


if __name__ == "__main__":
    for n in range(1, 17):
        for h in range(n+1):
            for baseline in range(17):
                rate = Fraction(h, n)
                assert qualifies(h, n, baseline) == (
                    rate >= Fraction(3, 4) and rate-Fraction(baseline, 16) >= Fraction(15, 100))
    for baseline in range(7, 12):
        print(baseline, fewest_omissions(baseline))
    assert qualifies(10, 12, 10) and not qualifies(10, 13, 10)
