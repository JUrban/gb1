"""Run from the checkout with the Python dependencies of 146."""

import numpy as np

import pairs148 as p
import teach148 as t


def summarize(z, mask, detail=True):
    if not mask.any():
        print("no opportunities")
        return
    print(
        "trials asked repeat multi",
        mask.sum(),
        z["valid"][mask].sum(),
        (z["repeats"][mask] > 0).sum(),
        (z["repeats"][mask] > 1).sum(),
    )

    def mean(key):
        return round(float(z[key][mask].mean()), 5)

    print(
        "base correct/sites and exact/spans (means)",
        *[mean(k) for k in ("before", "sites", "whole", "spans")],
    )
    metrics = ["different", "right", "novel", "fix", "harm", "net", "exact"]
    print("means", *metrics, "net W/T/L vs least")
    for name in (
        ("least", "first", "least-repeat", "apart", "alike")
        if detail
        else ("least", "apart", "alike")
    ):
        diff = (z[name, "net"] - z["least", "net"])[mask]
        print(
            name,
            *[mean((name, k)) for k in metrics],
            (diff > 0).sum(),
            (diff == 0).sum(),
            (diff < 0).sum(),
        )


def cases(table, data, q, y, z):
    state = t.read(table, data, q[:1], y[q[:1]])
    print("fixed pair endpoints by index, prediction, answer, net")
    for i in np.flatnonzero(z["trial"] == 0):
        ids = data.order[z["photo"][i]]
        record = [str(sorted(set(data.pages[ids].tolist()))), str(z["repeats"][i])]
        for name in ("least", "first", "least-repeat", "apart", "alike"):
            if not z["valid"][i]:
                continue
            a, b = [z[name, k][i] for k in ("a", "b")]
            record.append(
                f"{a}/{b} {''.join(state.prediction[0, [a, b]])}>{''.join(y[[a, b]])} {z[name, 'net'][i]:+}"
            )
        print(" | ".join(record))


def report(data, y, table):
    q = p.galleries(data, table)
    a, b = np.concatenate(data.pairs).T
    alt = p.stream.alternatives(data.sites, y)
    page51 = int(np.unique(data.photos[data.pages == 51]).item())
    print(
        "archive repetitions",
        sum(y[a] == y[b]),
        "of",
        len(a),
        "on",
        len(set(data.photos[a[y[a] == y[b]]])),
        "photos",
    )
    print(
        "changed names", sum(alt != y), "alternative repetitions", sum(alt[a] == alt[b])
    )
    for name, labels, strict, omit in [
        ("primary", y, False, None),
        ("strict", y, True, None),
        ("without 51", y, False, page51),
        ("alternative", alt, False, None),
    ]:
        z = t.evaluate(table, data, q, labels, strict, omit)
        fixed = z["trial"] == 0
        varied = ~fixed
        multi = z["repeats"] > 1
        print(name, "fixed")
        summarize(z, fixed)
        if name == "primary":
            cases(table, data, q, labels, z)
            print("fixed multiple")
            summarize(z, fixed & multi)
        print(name, "random")
        summarize(z, varied)
        print(name, "random multiple")
        summarize(z, varied & multi, detail=name == "primary")


if __name__ == "__main__":
    data, y = p.inventory()
    report(data, y, p.compare(data))
