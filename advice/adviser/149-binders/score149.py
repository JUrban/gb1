"""Conditional transfer at the cost of zero, one or two named examples."""

import numpy as np

import missing149 as m
import roles149 as r

# isort: split
import teach148 as t

p = r.p
METRICS = (
    "fix",
    "harm",
    "net",
    "span",
    "wrong",
    "correct",
    "n",
    "check",
    "check_fix",
    "check_harm",
)


def choose(table, state, pairs, roles, keep):
    """Only addresses, unlabeled ink and starting-gallery predictions are visible."""
    a, b = np.array(roles).T
    eligible = ~(state.asked[:, a] | state.asked[:, b])
    j = eligible.argmax(1)
    # A site can be asked about if any partner in its span is also available.
    left, right = pairs.T
    free = ~(state.asked[:, left] | state.asked[:, right])
    sites = np.array(list(dict.fromkeys(pairs.ravel())))
    ok = np.zeros_like(state.asked)
    for k, (u, v) in enumerate(pairs):
        ok[:, u] |= free[:, k]
        ok[:, v] |= free[:, k]
    ok = ok[:, sites]
    early = sites[ok.argmax(1)]
    potential = t.coverage(table.sim, state.best, np.column_stack([sites, sites]), keep)
    reuse = sites[np.where(ok, potential, -1).argmax(1)]
    return eligible.any(1), a[j], b[j], early, reuse


def compare(state, sa, sb, ya, yb):
    """One-name policies cannot see the unrequested label."""

    def one(score, name):
        return np.where(score > state.best, name[:, None], state.prediction)

    both = np.maximum(sa, sb)
    pair = np.where(sa >= sb, ya[:, None], yb[:, None])
    return {
        "decl": (one(sa, ya), None),
        "arg": (one(sb, yb), None),
        "copy": (one(both, ya), ya != yb),
        "ask2": (np.where(both > state.best, pair, state.prediction), None),
        "guess_x": (one(both, np.full_like(ya, "x")), (ya != "x") | (yb != "x")),
    }


def score(data, y, state, keep, predictions, check):
    first = np.array([g[0] for g in data.groups])
    before = state.prediction == y
    whole = t.exact(data, before)
    out = {}
    for name, (pred, wrong) in predictions.items():
        after = pred == y
        fixes = keep & after & ~before
        harms = keep & before & ~after
        net = fixes.sum(1) - harms.sum(1)
        spans = (keep[:, first] & t.exact(data, after)).sum(1) - (
            keep[:, first] & whole
        ).sum(1)
        out[name] = np.column_stack(
            (
                fixes.sum(1),
                harms.sum(1),
                net,
                spans,
                np.zeros_like(net) if wrong is None else wrong,
                (keep & before).sum(1),
                keep.sum(1),
                keep[:, check],
                fixes[:, check],
                harms[:, check],
            )
        )
    return out


def targets(data, state, source, drop):
    return state.untouched & ~np.isin(data.photos, [source, *drop])


def primary(data, y, table, state, pairs, check, drop=()):
    records = {}
    for source, ps in enumerate(data.pairs):
        if source in drop:
            continue
        roles = [
            (x.a, x.b)
            for x in pairs
            if x.role == "unary" and x.located() and data.photos[x.a] == source
        ]
        if not roles:
            continue
        keep = targets(data, state, source, drop)
        avail, a, b, early, reuse = choose(table, state, ps, roles, keep)
        preds = compare(state, table.sim.T[a], table.sim.T[b], y[a], y[b])
        for name, j in (("early", early), ("reuse", reuse)):
            preds[name] = (
                np.where(table.sim.T[j] > state.best, y[j, None], state.prediction),
                None,
            )
        pages = tuple(np.unique(data.pages[data.photos == source]).tolist())
        records[pages] = (avail, score(data, y, state, keep, preds, check))
    return records


def extra_trials(data, y, q, state, extras, matrix, check):
    for i, e in enumerate(extras):
        source = int(data.photos[data.pages == e.sites[0].page][0])
        keep = targets(data, state, source, ())
        avail = m.available(data, q, e)
        preds = compare(
            state,
            matrix[:, i, 0],
            matrix[:, i, 1],
            *[np.full(len(q), name) for name in e.names],
        )
        yield e, avail, score(data, y, state, keep, preds, check)


def means(avail, scores, fixed):
    mask = avail.copy()
    mask[1:] &= not fixed
    mask[0] &= fixed
    if not mask.any():
        return {}
    return {name: values[mask].mean(0) for name, values in scores.items()}


def report(records):
    for fixed in (True, False):
        print("fixed" if fixed else "random", "net by source, eligible starts")
        by_photo = []
        for source, (avail, scores) in records.items():
            out = means(avail, scores, fixed)
            print(
                source,
                int(avail[0]) if fixed else avail[1:].sum(),
                *(f"{k} {v[2]:.4f}" for k, v in out.items()),
            )
            if out:
                by_photo.append(out)
        print("equal source means", *METRICS[:7])
        for k in by_photo[0]:
            print(k, *np.round(np.mean([d[k] for d in by_photo], axis=0)[:7], 5))


def run(data, y, table, extras, matrix):
    pairs = list(r.inventory(data))
    q = p.galleries(data, table)
    state = t.read(table, data, q, y[q])
    check = r.addresses(data)["p123_r10", 4]
    print("123.10 blank 4", check, y[check])
    for drop in ((), np.unique(data.photos[np.isin(data.pages, [63, 66])]).tolist()):
        print("exclude", drop)
        report(primary(data, y, table, state, pairs, check, drop))
    print("extra trials, column order", *METRICS)
    for e, avail, scores in extra_trials(data, y, q, state, extras, matrix, check):
        print(
            e.row,
            e.reader,
            "".join(e.names),
            "eligible fixed and random",
            int(avail[0]),
            avail[1:].sum(),
        )
        for fixed in (True, False):
            for name, v in means(avail, scores, fixed).items():
                print("fixed" if fixed else "random", name, *np.round(v, 5))


if __name__ == "__main__":
    d, y = p.inventory()
    pairs = list(r.inventory(d))
    r.inspect(pairs, y)
    extra = list(m.placements(d, pairs))
    run(d, y, p.compare(d), extra, m.scores(d, extra))
