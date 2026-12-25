"""Two explicit proofs and a three-value countermodel for the reading of pp. 22–30."""

from itertools import product

A, B, C = "ABC"


def n(x):
    return ("~", x)


def arr(x, y):
    return (">", x, y)


def d(x):
    return arr(x, n(n(x)))


def r(x):
    return arr(arr(x, n(x)), n(x))


def w(x, y):
    return arr(arr(x, arr(x, y)), arr(x, y))


def show(t):
    if isinstance(t, str):
        return t
    if t[0] == "~":
        return "¬" + show(t[1])
    return f"({show(t[1])}→{show(t[2])})"


BASE = {
    "I.1": arr(A, arr(B, A)),
    "I.3": arr(arr(A, arr(B, C)), arr(B, arr(A, C))),
    "I.4": arr(arr(B, C), arr(arr(A, B), arr(A, C))),
    "V.1": arr(arr(A, B), arr(n(B), n(A))),
}
RED = {"R": r(A)}
TWO = {"D": d(A)}
ELIM = {"E": arr(n(n(A)), A)}
CONTRACTION = {"I.2": w(A, B)}


def subst(t, env):
    if isinstance(t, str):
        return env.get(t, t)
    return (t[0], *(subst(u, env) for u in t[1:]))


class Proof:
    def __init__(self, schemes):
        self.schemes = schemes
        self.f = []
        self.steps = []

    def add(self, t, rule, *data):
        self.f.append(t)
        self.steps.append((rule, data))
        return len(self.f) - 1

    def ax(self, name, *args):
        env = dict(zip("ABC", args, strict=False))
        return self.add(subst(self.schemes[name], env), name, env)

    def mp(self, major, minor):
        _, p, q = self.f[major]
        assert self.f[minor] == p
        return self.add(q, "MP", major, minor)

    def flip(self, i):
        _, x, (_, y, z) = self.f[i]
        return self.mp(self.ax("I.3", x, y, z), i)

    def post(self, x, i):
        # Given Y -> Z, obtain (X -> Y) -> (X -> Z).
        _, y, z = self.f[i]
        return self.mp(self.ax("I.4", x, y, z), i)

    def pre(self, i, z):
        # Given X -> Y, obtain (Y -> Z) -> (X -> Z).
        _, x, y = self.f[i]
        return self.mp(self.flip(self.ax("I.4", x, y, z)), i)

    def chain(self, i, j):
        return self.mp(self.post(self.f[i][1], j), i)

    def verify(self, goal, verbose=False):
        for k, (rule, data) in enumerate(self.steps):
            if rule == "MP":
                major, minor = data
                assert 0 <= major < k and 0 <= minor < k
                assert self.f[major] == arr(self.f[minor], self.f[k])
                why = f"MP {major + 1} {minor + 1}"
            elif rule == "sub":
                prev, env = data
                assert 0 <= prev < k and subst(self.f[prev], env) == self.f[k]
                why = f"sub {prev + 1}"
            else:
                assert self.f[k] == subst(self.schemes[rule], data[0])
                why = rule
            if verbose:
                print(k + 1, why, show(self.f[k]))
        assert self.f[-1] == goal
        print(
            len(self.steps), "lines from", ", ".join(self.schemes), "yield", show(goal)
        )


def recover_d(p, x):
    # 26.05–14 with the instances combined.
    step = p.chain(p.ax("I.1", x, n(x)), p.ax("V.1", n(x), x))
    return p.chain(step, p.ax("R", n(x)))


def prove_w(verbose=False):
    p = Proof(BASE | RED | ELIM)
    # From X -> (X -> Y) obtain X -> (not Y -> not X), then exchange.
    t = p.post(A, p.ax("V.1", A, B))
    t = p.chain(t, p.ax("I.3", A, n(B), n(A)))
    t = p.chain(t, p.post(n(B), p.ax("R", A)))
    t = p.chain(t, p.ax("V.1", n(B), n(A)))
    t = p.chain(t, p.pre(recover_d(p, A), n(n(B))))
    p.chain(t, p.post(A, p.ax("E", B)))
    p.verify(w(A, B), verbose)


def prove_r(verbose=False, *, revised=False):
    p = Proof(BASE | TWO | CONTRACTION)
    # A possible route, fixed in prediction.md before looking at any scan.
    t = p.flip(p.chain(p.ax("I.1", A, B), p.ax("V.1", B, A)))
    t = p.post(A, t)
    t = p.chain(t, p.ax("I.2", A, n(B)))
    t = p.chain(t, p.ax("V.1", A, n(B)))
    assert p.f[t] == arr(arr(A, n(A)), arr(n(n(B)), n(A)))
    if revised:
        # 27.16 and 17. First exchange the antecedents. Then compose with D(B).
        t = p.flip(t)
        assert p.f[t] == arr(n(n(B)), r(A))
        t = p.chain(p.ax("D", B), t)
    else:
        # The route predicted before the scan. Part of it is visible under cancellation.
        t = p.chain(t, p.pre(p.ax("D", B), n(A)))
        assert p.f[t] == arr(arr(A, n(A)), arr(B, n(A)))
        t = p.flip(t)
    assert p.f[t] == arr(B, r(A))
    t = p.add(subst(p.f[t], {B: d(A)}), "sub", t, {B: d(A)})
    p.mp(t, p.ax("D", A))
    p.verify(r(A), verbose)


def evaluate(t, env):
    if isinstance(t, str):
        return env[t]
    if t[0] == "~":
        return 2 - evaluate(t[1], env)
    x, y = evaluate(t[1], env), evaluate(t[2], env)
    return {">": max(0, y - x), "&": max(x, y), "|": min(x, y), "=": abs(y - x)}[t[0]]


def independence():
    # Units of 1/2. 0 designated. Use the corrected readings of 22.06, 22.12, 29.09.
    meet, join, equiv = ("&", A, B), ("|", A, B), ("=", A, B)
    rest = {
        "II.1": arr(meet, A),
        "II.2": arr(meet, B),
        "II.3": arr(arr(C, A), arr(arr(C, B), arr(C, meet))),
        "III.1": arr(A, join),
        "III.2": arr(B, join),
        "III.3": arr(arr(A, C), arr(arr(B, C), arr(join, C))),
        "IV.1": arr(equiv, arr(A, B)),
        "IV.2": arr(equiv, arr(B, A)),
        "IV.3": arr(arr(A, B), arr(arr(B, A), equiv)),
    }
    values = range(3)
    assert all(
        max(0, y - x) != 0 or x != 0 or y == 0 for x, y in product(values, repeat=2)
    )
    preserved = BASE | rest | TWO | ELIM
    for vals in product(values, repeat=3):
        env = dict(zip("ABC", vals, strict=True))
        assert all(evaluate(t, env) == 0 for t in preserved.values())
    print(
        "Three-value model validates",
        len(preserved),
        "schemes and preserves modus ponens",
    )
    assert [
        (x, y) for x, y in product(values, repeat=2) if evaluate(w(A, B), {A: x, B: y})
    ] == [(1, 2)]
    assert evaluate(w(A, B), {A: 1, B: 2}) == evaluate(r(A), {A: 1}) == 1
    print("At A=1/2 and B=1, I.2 and R each take 1/2, not designated")


if __name__ == "__main__":
    import sys

    prove_w("--verbose" in sys.argv)
    prove_r("--verbose" in sys.argv)
    prove_r("--verbose" in sys.argv, revised=True)
    independence()
