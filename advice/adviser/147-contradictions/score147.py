"""Compare questions on disjoint source and destination photographs."""

from collections import defaultdict
from itertools import product

import numpy as np

import ask147 as ask
import ink147 as m
import transfer147 as transfer


def targets(layout, read, side):
    a, b = layout.ids.T
    outside = layout.side != side
    away = np.ones((len(read.queries), len(a)), bool)
    for col in read.queries.T:
        away &= layout.rows[col, None] != layout.rows[a]
    return outside & away & read.eligible[:, a] & read.eligible[:, b]


def exact(layout, names, expected, sign_ok):
    left, right = layout.ids.T
    return (
        sign_ok
        & (names[:, left] == expected[left])
        & (names[:, right] == expected[right])
    )


def response(layout, evidence, read, truth, choice):
    active = choice >= 0
    # Zero replies for passes. Use a safe dummy address whose scores cannot update.
    ids = layout.ids[np.maximum(choice, 0)]
    reply = np.where(active[:, None], truth.names[ids], 0)
    fresh = active & (~(reply[:, :, None] == read.names[:, None, :]).any(2)).any(1)
    available = []
    for source in ("c", "f"):
        archived = truth.archive[source][ids]
        mask = active & (archived != 0).all(1)
        if not np.array_equal(archived[mask], reply[mask]):
            raise ValueError("archive changed, replay its answers separately")
        available.append(mask)
    pred = ask.append(evidence.sim, read, ids, reply)
    return pred, (choice, fresh, *available)


def evaluate(layout, evidence, read, truth, variants, side):
    # Ask once per distinct selection policy. Reference bars never enter scoring.
    choices = ask.choose(layout, read, side, variants | {"oracle": truth.bars})
    allowed = targets(layout, read, side)
    eligible = allowed.sum(1)
    good = {k: (v == truth.bars).all(1) for k, v in variants.items()}
    old = {k: exact(layout, read.current, truth.names, v) for k, v in good.items()}
    for name, choice in choices.items():
        pred, info = response(layout, evidence, read, truth, choice)
        for detector in [name] if name in variants else variants:
            right = exact(layout, pred, truth.names, good[detector])
            before = old[detector]
            values = (
                *info,
                eligible,
                (allowed & before).sum(1),
                (allowed & ~before & right).sum(1),
                (allowed & before & ~right).sum(1),
            )
            yield (
                (detector, ("flag" if name in variants else name)),
                np.column_stack(values).astype(np.int16),
            )


def fixed(panel, layout, evidence, truth, variants):
    q = panel.questions[None, :]
    read = ask.initial(evidence, q, truth.names[q], panel.recipients)
    for side in (False, True):
        print(
            "fixed source",
            ("49", "50-51")[side],
            "detector policy address new c f N old fixes harms",
        )
        for (detector, policy), row in evaluate(
            layout, evidence, read, truth, variants, side
        ):
            idx, *rest = row[0]
            address = layout.keys[idx] if idx >= 0 else "-"
            print(detector, policy, address, *rest)
        if side:
            continue
        choices = ask.choose(layout, read, side, variants | {"oracle": truth.bars})
        for name in [*variants, "oracle"]:
            choice = choices[name]
            if choice[0] < 0:
                continue
            pred, _ = response(layout, evidence, read, truth, choice)
            keep = panel.recipients.copy()
            keep[layout.ids[choice[0]]] = False
            a = (read.current[0] == truth.names) & keep
            b = (pred[0] == truth.names) & keep
            print(
                "letter control",
                name,
                int(keep.sum()),
                int(a.sum()),
                int(b.sum()),
                int((~a & b).sum()),
                int((a & ~b).sum()),
            )


def trials(panel, layout, evidence, truth, variants, batch=2048):
    triples = np.array(list(product(*panel.order)))
    rows = defaultdict(list)
    for start in range(0, len(triples), batch):
        q = triples[start : start + batch]
        read = ask.initial(evidence, q, truth.names[q])
        for side in (False, True):
            for (detector, policy), values in evaluate(
                layout, evidence, read, truth, variants, side
            ):
                rows[side, detector, policy].append(values)
    return triples, {k: np.concatenate(v) for k, v in rows.items()}


def summary(data):
    idx, fresh, c, f, n, old, fix, harm = data.T
    net = fix - harm
    return [
        int((idx >= 0).sum()),
        int(fresh.sum()),
        int(c.sum()),
        int(f.sum()),
        *[
            round(float(v.mean()), 5)
            for v in (n, old, fix, harm, net, c * net, f * net)
        ],
    ]


def report(triples, rows, layout, truth, variants):
    a, b, c = truth.names[triples].T
    diverse = (a != b) & (a != c) & (b != c)
    a, b = layout.ids.T
    print(
        "different names among binary references",
        int((truth.names[a] != truth.names[b]).sum()),
        len(a),
    )
    print("asked new c f | mean eligible old fix harm net c-net f-net")
    for detector in variants:
        for side in (False, True):
            flagged = rows[side, detector, "flag"]
            flag = flagged[:, 0]
            print(
                "source",
                ("49", "50-51")[side],
                detector,
                "flags",
                [
                    (layout.keys[i], int((flag == i).sum()))
                    for i in np.unique(flag)
                    if i >= 0
                ],
            )
            for title, group in (
                ("all", np.ones_like(diverse)),
                ("distinct", diverse),
                ("trigger", flag >= 0),
                ("trigger_distinct", (flag >= 0) & diverse),
            ):
                if not group.any():
                    continue
                print(title, int(group.sum()))
                for name in ("flag", "plus", "same", "unfamiliar", "oracle"):
                    data = rows[side, detector, name][group]
                    print(name, *summary(data))
            # After seeing coverage: prioritize a contradiction among stable repeats.
            # Fall back only when no flag exists, never retry a missing reply.
            repeats = rows[side, detector, "same"]
            mixed = np.where((flag >= 0)[:, None], flagged, repeats)
            np.testing.assert_array_equal(mixed[:, 0] >= 0, repeats[:, 0] >= 0)
            print("post-score flag else same", *summary(mixed))


def main():
    layout, points, truth = m.structure()
    _, variants = transfer.signals(points, layout.keys)
    transfer.audit(layout, truth.bars, variants)
    panel = m.ink.diagrams()
    evidence = m.prepare(panel)
    fixed(panel, layout, evidence, truth, variants)
    q, rows = trials(panel, layout, evidence, truth, variants)
    report(q, rows, layout, truth, variants)


if __name__ == "__main__":
    main()
