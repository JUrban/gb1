"""Which 'above schema' is refuted on p. 41? Can the repeated disjunction be justified from the named resources?"""

from itertools import product


def imp(x, y):
    return "w" if x == y or x == "f" else y


def meet(x, y):
    if x == y or y == "w":
        return x
    return y if x == "w" else "f"


def join(x, y):
    if x == y or y == "f":
        return x
    return y if x == "f" else "w"


def double(x, y, z):
    return imp(x, imp(y, z))


def matrix(values):
    single = []
    paired = []
    ii = []
    iii = []
    for a, b, c in product(values, repeat=3):
        if imp(a, b) == imp(a, c) == "w" and imp(a, meet(b, c)) != "w":
            single.append((a, b, c))
        if double(imp(a, b), imp(a, c), imp(a, meet(b, c))) != "w":
            ii.append((a, b, c))
        if double(imp(b, a), imp(c, a), imp(join(b, c), a)) != "w":
            iii.append((a, b, c))
    for a, h, b, c in product(values, repeat=4):
        if (
            double(a, h, b) == double(a, h, c) == "w"
            and double(a, h, meet(b, c)) != "w"
        ):
            paired.append((a, h, b, c))
    print(
        values,
        "failures  one antecedent",
        len(single),
        "  two antecedents",
        len(paired),
        "  II.3",
        len(ii),
        "  III.3",
        len(iii),
    )
    assert not single and not iii
    assert ("a", "b", "a", "b") in paired
    assert ("w", "a", "b") in ii
    # In fact both premises used at 41.04-05 hold identically.
    assert all(
        double(x, y, z) == "w" for x, y in product(values, repeat=2) for z in (x, y)
    )
    assert double("a", "b", meet("a", "b")) == "f"
    return len(paired), len(ii)


def check_disjunction():
    # A two-element interpretation of *only* implication plus the displayed disjunction rule.
    def arrow(p, q):
        return (not p) or q

    def goal(a, b, c, op, repeat):
        arg = op(c, c) if repeat else c
        return arrow(op(b, c), arrow(arrow(b, a), arrow(arrow(arg, a), a)))

    for name, op in [
        ("ordinary join", lambda x, y: x or y),
        ("exclusive or", lambda x, y: x != y),
    ]:
        cases = list(product((False, True), repeat=3))
        assert all(
            arrow(op(b, c), a) for a, b, c in cases if arrow(b, a) and arrow(c, a)
        )
        assert all(goal(a, b, c, op, False) for a, b, c in cases)
        bad = [case for case in cases if not goal(*case, op, True)]
        print(name, "  repeated C fails at (A,B,C)", bad)
        assert bad == ([] if name == "ordinary join" else [(False, False, True)])


if __name__ == "__main__":
    assert matrix("fwabc") == (12, 24)
    assert matrix("fwab") == (4, 6)
    check_disjunction()
