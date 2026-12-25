"""Generate and independently validate an implicational Hilbert derivation for Bernays p. 16.
Formulas are letters or ordered pairs denoting implication. K and S are the first two
schemata on the page. Every modus ponens cites prior line numbers, starting from 1.
"""


def K(p, q):
    return p, (q, p)


def S(p, q, r):
    return (p, (q, r)), ((p, q), (p, r))


def render(f):
    if isinstance(f, str):
        return f
    a, b = f
    return (
        (render(a) if isinstance(a, str) else "(" + render(a) + ")") + " → " + render(b)
    )


def validate(lines):
    last = []
    for f, rule, ids in lines:
        if rule == "K":
            a, (b, c) = f
            assert a == c and not ids
        elif rule == "S":
            (a, (b, c)), ((d, e), (g, h)) = f
            assert a == d == g and b == e and c == h and not ids
        else:
            assert rule == "MP"
            i, j = ids
            assert 0 < i <= len(last) and 0 < j <= len(last)
            assert last[j - 1] == (last[i - 1], f)
        last.append(f)
    assert last[-1] == (("A", ("B", "C")), ("B", ("A", "C")))


def build():
    lines = []

    def line(f, rule, *ids):
        lines.append((f, rule, ids))
        return len(lines)

    def get(i):
        return lines[i - 1][0]

    def mp(i, j):
        assert get(j)[0] == get(i)
        return line(get(j)[1], "MP", i, j)

    def lift(i, p):
        return mp(i, line(K(get(i), p), "K"))

    def combine(i, j):
        p, q = get(i)
        u, r = get(j)
        assert q == u
        return mp(i, mp(lift(j, p), line(S(p, q, r), "S")))

    a, b, c = "ABC"
    x, y, z = (a, (b, c)), (a, b), (a, c)
    first = combine(line(S(a, b, c), "S"), line(K((y, z), b), "K"))
    second = combine(first, line(S(b, y, z), "S"))
    extra = lift(line(K(b, a), "K"), x)
    mp(extra, mp(second, line(S(x, (b, y), (b, z)), "S")))
    return lines


if __name__ == "__main__":
    proof = build()
    validate(proof)
    for i, (f, rule, ids) in enumerate(proof, 1):
        print(f"{i:2d}. {rule} {' '.join(map(str, ids)):6}  {render(f)}")
