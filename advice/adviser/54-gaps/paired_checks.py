"""Extra counters for gaps2930.cmd_score. Operate on the evaluator's existing in-memory lists."""
from collections import Counter

import editdistance


def emissions(reference, reading, pairs, normalize):
    """Count all agreed formula predictions using the exact same alignment as the reference table."""
    a,b = list(reference),list(reading)
    pairs = list(pairs)
    if ([i for i,j in pairs if i is not None] != list(range(len(a))) or
            [j for i,j in pairs if j is not None] != list(range(len(b)))):
        raise ValueError("Incomplete alignment")
    c = Counter()
    for i,j in pairs:
        if j is None or b[j][0] != "m" or b[j][1] == ("¤",):
            continue
        _,symbols,raw,_,second,third,*several = b[j]
        if several and several[0]:
            c["multi","separate"] += 1
            continue
        if second is None or not second["same"]:
            continue
        if not second.get("text") or tuple(normalize(second["text"])) != symbols:
            raise ValueError("Token-level agreement needs review")
        if i is None or a[i][0] != "m":
            outcome = "extra"
        elif a[i][1] == symbols:
            outcome = "exact"
        elif len(a[i][1]) < 4:
            outcome = "different_short_key"
        else:
            outcome = "different_long_key"
        size = "short" if len(symbols) < 4 else "long"
        c[size,outcome] += 1
        c[size,"all"] += 1
    return c


def bounds(keys, before, after):
    """Positive gains mean fewer errors after collation. Give both readings the same admissible key."""
    pairs = [(editdistance.eval(k,before), editdistance.eval(k,after)) for k in keys]
    if not pairs:
        raise ValueError("No reference variant")
    gain = [x-y for x,y in pairs]
    separate = min(x for x,y in pairs)-min(y for x,y in pairs)
    return dict(base=gain[0], separate=separate, worst=min(gain), best=max(gain),
                separate_attainable=int(separate in gain), rows=1)


if __name__ == "__main__":
    print(bounds([["ist"],["ist","also"]],["ist"],["ist","also"]))
