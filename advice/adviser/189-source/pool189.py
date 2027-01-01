"""Can an example of 2 on the other side of an index rescue a bad trio?"""

import numpy as np

import source189 as src

inv = src.inv
POOL = ("", "2", "1", "12")


def read(cuts, source, targets, cut, names):
    """Keep the same six halves and the same labels in all four comparisons."""

    def halves(ids):
        return [im for i in ids for im in cuts[i].get(cut, cuts[i][0])]

    sim = inv.loc.n.c.a.scores(halves(targets), halves(source)).mean(0)
    labels = np.array(list("".join(names)))
    votes = []
    for pool in POOL:
        side = []
        for k in range(2):
            means = []
            for digit in "12":
                positions = (np.arange(6) % 2 == k) | (digit in pool)
                means.append(sim[k::2, positions & (labels == digit)].mean(1))
            side.append(inv.loc.side(means[1] - means[0]))
        votes.append(np.array(side).T)
    return np.array(votes)


def experiment(boxes, cuts, one, twos, cut):
    results = {}
    for t in src.trials(boxes):
        names = src.lab.ranked(cuts, t.source, one, twos, cut, None)[inv.loc.FIXED]
        if names is None:
            raise ValueError("tied source, review before comparing pooling")
        calls = read(cuts, t.source, t.targets, cut, names)
        truth = np.array([[int(d) - 1 for d in boxes[i].label] for i in t.targets])
        results[t] = calls == truth
    return results


def missing(boxes, t):
    """Evaluation only. Which side lacks a 2?"""
    for side in (0, 1):
        if all(boxes[i].label[side] == "1" for i in t.source):
            return side
    return None


def group(boxes, t):
    k = src.kind(boxes, t)
    if k == "duplicate" and missing(boxes, t) is not None:
        return "missing"
    return k


def totals(correct):
    """Compare hits, fixes and harms with no pooling."""
    a = correct[0]
    return np.stack(
        [correct.sum(1), (correct & ~a).sum(1), (~correct & a).sum(1)], axis=1
    )


def report(boxes, cuts, one, twos):
    print("rows by side / pool 2 / pool 1 / pool both, columns hits fixes harms")
    for cut in (0, "parts"):
        rows = experiment(boxes, cuts, one, twos, cut)
        print("cut", cut)
        for page in (83, 86, None):
            by_page = {t: c for t, c in rows.items() if page is None or t.page == page}
            for kind in ("original", "control", "missing", "duplicate", "22"):
                subset = {t: c for t, c in by_page.items() if group(boxes, t) == kind}
                whole = np.concatenate([c.all(axis=2) for c in subset.values()], axis=1)
                print(page, kind, len(subset), whole.shape[1], totals(whole).tolist())
                if kind == "missing":
                    for i in (0, 1):
                        digits = np.concatenate(
                            [c[:, :, missing(boxes, t) ^ i] for t, c in subset.items()],
                            axis=1,
                        )
                        print("other" if i else "affected", totals(digits).tolist())
        for t, c in rows.items():
            if (
                t.page == 83
                and t.slot is not None
                and boxes[t.slot].label == "12"
                and boxes[t.donor].bounds[0] == 171
            ):
                print("83.09 swap", totals(c.all(axis=2)).tolist())
                for k, j in enumerate(t.targets):
                    print(
                        boxes[j].row,
                        boxes[j].bounds[0],
                        boxes[j].label,
                        c[:, k].astype(int).tolist(),
                    )


if __name__ == "__main__":
    report(*inv.loc.inputs())
