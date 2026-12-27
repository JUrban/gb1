"""Retain admissible splits and witnesses before reducing the final quantifiers."""

from pivots82 import CLAIMS, cases, evidence, logic, mutate


def pieces(trees):
    base, inf, ends = (trees[k] for k in CLAIMS)
    assert base[0] == inf[0] == ends[0] == "and"
    assert inf[1] == ends[1][1] == base
    assert base[2][:2] == ("all", "U") and base[2][2][:2] == ("all", "V")
    implication = base[2][2][2]
    assert implication[0] == "imp"
    suffixes = (inf[2], ends[1][2], ends[2])
    assert [s[:2] for s in suffixes] == [("all", "x"), ("ex", "x"), ("ex", "x")]
    return base[1], implication[1], implication[2], suffixes


def trace(trees):
    order, guard, jump, suffixes = pieces(trees)
    dom = range(2)
    # One labelled empty partial order and the two strict chains.
    result = {}
    for relation in (set(), {(0, 1)}, {(1, 0)}):
        interp = {"Y": relation}
        key = tuple(relation)
        result[key, "order"] = logic.holds(order, dom, interp, {})
        if not result[key, "order"]:
            continue
        for u in dom:
            interp.update(U={(u,)}, V={(1 - u,)})
            ok = logic.holds(guard, dom, interp, {})
            result[key, "split", u] = ok
            if ok:
                result[key, "jump", u] = logic.holds(jump, dom, interp, {})
        for kind, formula in zip(("later", "last", "first"), suffixes, strict=True):
            result[key, kind] = tuple(
                x for x in dom if logic.holds(formula[2], dom, interp, {"x": x})
            )
    return result


def mismatch(a, b):
    # Report the first change upstream. Any missing keys are downstream of one.
    for k, v in a.items():
        if k in b and v != b[k]:
            return k[1], k, v, b[k]
    assert a == b
    return None


def run():
    rows, slots, labels = evidence()
    base = trace(mutate(rows, slots, ()))
    for sites in cases(labels)[1:] + [("07a", "07b")]:
        detail = mismatch(base, trace(mutate(rows, slots, sites)))
        print("+".join(sites), *(detail or ("-",)))


if __name__ == "__main__":
    run()
