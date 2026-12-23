import editdistance


def cer(pairs):
    """pairs: iterable of (hyp, ref). Returns character error rate (edit distance / ref length)."""
    e = n = 0
    for h, r in pairs:
        e += editdistance.eval(h, r)
        n += len(r)
    return e / max(n, 1)


def wer(pairs):
    e = n = 0
    for h, r in pairs:
        hw, rw = h.split(), r.split()
        e += editdistance.eval(hw, rw)
        n += len(rw)
    return e / max(n, 1)
