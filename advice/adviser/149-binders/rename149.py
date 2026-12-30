"""Two real examples vs two declarations with their arguments inferred."""

import json
import re

import numpy as np

import score149 as s

p, r, m, t = s.p, s.r, s.m, s.t


def readings():
    """Selected disagreements only. Extract a leading application on each side independently."""
    path = m.loc.LOC.parent / "gaps2930/transcription_formulas.json"
    out = {}
    for row in json.loads(path.read_text())["places"]:
        tag = f"p{row['page']:03}_r{row['row']:02}"
        if tag not in ("p066_r14", "p118_r08", "p118_r02"):
            continue
        if tag in out:
            raise ValueError("more than one record in the same row")
        replies = []
        for k in ("first", "second"):
            text = re.sub(r"\s+", "", row[k]).strip("$")
            match = re.match(r"^\(([a-z])\)\(?A\(([a-z])\)", text)
            replies.append("".join(match.groups()) if match else None)
        out[tag] = replies
    return out


def joint(state, columns, labels, indices):
    """Append in order, breaking ties in favor of the earliest exemplar."""
    pred = state.prediction
    best = state.best
    for i in indices:
        sim = columns[:, i]
        pred = np.where(sim > best, labels[i], pred)
        best = np.maximum(sim, best)
    return pred


def replays(data, y, table, q, pairs, extras, matrix, drop=()):
    (x,) = [z for z in pairs if z.row == "p066_r12" and z.role == "unary"]
    state = t.read(table, data, q, y[q])
    keep = s.targets(data, state, data.photos[x.a], drop)
    check = r.addresses(data)["p123_r10", 4]
    for i, e in enumerate(extras):
        if e.row != "p066_r14":
            continue
        if e.sites[0].photo != data.sites[x.a].photo:
            raise ValueError("questions should be on the same photo")
        valid = m.available(data, q, e) & ~(state.asked[:, x.a] | state.asked[:, x.b])
        cols = np.column_stack([table.sim[:, [x.a, x.b]], matrix[:, i]])
        actual = (y[x.a], y[x.b], *e.names)
        inferred = (y[x.a], y[x.a], e.names[0], e.names[0])
        choices = {
            "row12": (actual, [0, 1]),
            "declarations": (actual, [0, 2]),
            "propagate": (inferred, [0, 1, 2, 3]),
        }
        preds = {
            name: (joint(state, cols, labels, ids), None)
            for name, (labels, ids) in choices.items()
        }
        yield e.reader, valid, s.score(data, y, state, keep, preds, check)


def report(data, y, table, extras, matrix):
    print("two archived formula prefixes", readings())
    pairs = list(r.inventory(data))
    q = p.galleries(data, table)
    other = np.unique(data.photos[data.pages == 123]).tolist()
    alt = p.stream.alternatives(data.sites, y)
    print("columns", *s.METRICS, "wins ties losses vs row12")
    for name, labels, drop in (
        ("base", y, ()),
        ("without122-123", y, other),
        ("alternate", alt, ()),
    ):
        for reader, valid, scores in replays(
            data, labels, table, q, pairs, extras, matrix, drop
        ):
            print(name, reader, int(valid[0]), valid[1:].sum())
            for fixed in (True, False):
                mask = valid & ((np.arange(len(q)) == 0) == fixed)
                for policy, v in s.means(valid, scores, fixed).items():
                    diff = (scores[policy][:, 2] - scores["row12"][:, 2])[mask]
                    print(
                        "fixed" if fixed else "random",
                        policy,
                        *np.round(v, 4),
                        (diff > 0).sum(),
                        (diff == 0).sum(),
                        (diff < 0).sum(),
                    )


if __name__ == "__main__":
    data, y = p.inventory()
    extra = list(m.placements(data, list(r.inventory(data))))
    table, matrix = p.compare(data), m.scores(data, extra)
    s.run(data, y, table, extra, matrix)
    report(data, y, table, extra, matrix)
