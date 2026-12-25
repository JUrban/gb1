"""Small separating instances for possible readings of the finite recursion."""

import itertools
import json

TERMS = {
    "f((y))": lambda f, y: f(y + 1),
    "f(f(y))": lambda f, y: f(f(y)),
    "(f(y))": lambda f, y: f(y) + 1,
    "f(y)": lambda f, y: f(y),
}


def counterexample(term, increment, product, bound=3):
    left = TERMS[term]
    for a, y in itertools.product(range(bound + 1), repeat=2):

        def addition(t, a=a):
            return a + t

        desired = addition(y) + 1
        actual = left(addition, y)
        if actual != desired:
            return {
                "case": "addition",
                "a": a,
                "y": y,
                "left": actual,
                "right": desired,
            }
    # The second example explicitly sets initial a=0, b remains free.
    for b, y in itertools.product(range(bound + 1), repeat=2):

        def multiplication(t, b=b):
            return (b if product == "b" else 0) * t

        desired = multiplication(y) + (b if increment == "b" else 0)
        actual = left(multiplication, y)
        if actual != desired:
            return {
                "case": "multiplication",
                "a": 0,
                "b": b,
                "y": y,
                "left": actual,
                "right": desired,
            }
    return None


def report():
    tests = []
    for t, i, j in itertools.product(TERMS, "ab", "ab"):
        bad = counterexample(t, i, j)
        tests.append(
            {
                "term": t,
                "increment": i,
                "product": j,
                "failed": bad,
                "free_multiplier": (j == "b"),
            }
        )
    return {
        "equations_only": [
            [r["term"], r["increment"], r["product"]] for r in tests if not r["failed"]
        ],
        "require_free_multiplier": [
            [r["term"], r["increment"], r["product"]]
            for r in tests
            if not r["failed"] and r["free_multiplier"]
        ],
        "tests": tests,
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
