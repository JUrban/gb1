"""Small constraint experiment on 27.03–19. The number of negations on every B is hidden."""

from itertools import product

# Each letter labels one occurrence of B with a missing number of bars.
# H = A -> not A, R = H -> not A. The variable name at B is the label below.
# 03  not A -> (A -> Bi)
# 04  H -> (A -> (A -> Bj))
# 05  (A -> (A -> Bk)) -> (A -> Bl)
# 06  H -> (A -> Bm)
# 08  (A -> Bn) -> (Bo -> not A)
# 09  H -> (Bp -> not A)
# 16  Bq -> R
# 17  Br -> Bs
# 19  Bt -> R
ORDER = "ijklmnopqrst"
INK = (1, 1, 0, 1, 1, 1, 2, 2, 2, 0, 2, 0)
# u + shift = v, given the formula skeleton and identified rule on the right.
LINKS = [
    ("i", 0, "j", "03 to 04 by I.4"),
    ("j", 0, "k", "04 and 05 compose"),
    ("k", 0, "l", "05 instantiates I.2"),
    ("l", 0, "m", "06 conclusion"),
    ("m", 0, "n", "06 and 08 compose"),
    ("n", 1, "o", "08 instantiates V.1"),
    ("o", 0, "p", "09 conclusion"),
    ("p", 0, "q", "09 to 16 by I.3"),
    ("q", 0, "s", "17 and 16 compose"),
    ("r", 2, "s", "17 instantiates D"),
    ("r", 0, "t", "19 conclusion"),
]


def candidates(cap, links):
    def extend(part):
        if len(part) == len(ORDER):
            yield tuple(part[v] for v in ORDER)
            return
        v = ORDER[len(part)]
        for value in range(cap + 1):
            trial = {**part, v: value}
            if all(
                trial[x] + d == trial[y]
                for x, d, y, _ in links
                if x in trial and y in trial
            ):
                yield from extend(trial)

    yield from extend({})


def check():
    print("B positions", ORDER)
    print("Apparent bars", *INK)
    for cap in (2, 3, 4):
        rows = list(candidates(cap, LINKS))
        assert len(rows) == cap - 1
        ranked = sorted(
            (sum(abs(a - b) for a, b in zip(row, INK, strict=True)), row)
            for row in rows
        )
        print(
            f"Cap {cap}   feasible {len(rows)}   bar edit distances",
            [d for d, _ in ranked],
        )
        assert ranked[0][0] == 1
        best = ranked[0][1]
        assert [x for x in range(len(INK)) if best[x] != INK[x]] == [2]
        assert [row for row in rows if row[-1] == 0] == [best]
        print("With last B bare", *best)
    visible = dict(zip(ORDER, INK, strict=True))
    print("Broken equalities on the apparent reading")
    for x, delta, y, name in LINKS:
        if visible[x] + delta != visible[y]:
            print(name)

    # A formula-level reason independent of which Hilbert derivation was chosen.
    def implies(x, y):
        return not x or y

    def failures(bars):
        return [
            (a, b)
            for a, b in product([False, True], repeat=2)
            if not implies(
                implies(a, implies(a, (not b) if bars else b)), implies(a, not b)
            )
        ]

    assert failures(False) == [(True, True)] and failures(True) == []
    print("27.05 with the first B bare fails at A = B = true. With a bar it is I.2.")


if __name__ == "__main__":
    check()
