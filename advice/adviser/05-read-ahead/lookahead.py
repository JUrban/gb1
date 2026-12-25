"""Look ahead with uncertain ink on public real Bernays outlines. No oracle neighbours."""

import argparse
import itertools
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.optimize import minimize_scalar
from scipy.special import logsumexp, softmax

from sheets import SKIP, sheet_data


def contexts(repo, pages):
    from lmtext import toks_to_text
    from texparse import parse, tokenize_block

    src = repo / "PB-MathLog27-30.tex"
    s = (
        src.read_text()
        .split(r"\section*{Mathematische Logik 1927?}")[1]
        .split(r"\section*{Mathematische Logik 1929/30}")[0]
    )
    s = re.sub(r"\\Npar\s*\n\s*\(?\d{1,3}\.?\)?\s*\n", "\n", s)
    s = re.sub(r"\\(?:begin|end)\{center\}", "", s)
    source = [
        toks_to_text(tokenize_block(part)) for part in re.split(r"\\[nN]par\b", s)
    ]
    source += [
        toks_to_text(b["tokens"])
        for b in parse(str(src))
        if set(b["pages"]).isdisjoint(pages)
    ]
    uni = Counter()
    pair = Counter()
    for seq in source:
        for line in seq.splitlines():
            tok = [
                m[0] if (m := re.search("[a-zäöü]+", w)) else None for w in line.split()
            ]
            uni.update(w for w in tok if w)
            pair.update((u, v) for u, v in itertools.pairwise(tok) if u and v)
    return uni, pair


def relations(vocab, uni, counts):
    # Log preference for an adjacent pair over independent words. Symmetric
    # shrinkage via the geometric mean of forward and backward likelihood ratios.
    c = np.array([uni[w] + 0.5 for w in vocab])
    p = c / (sum(uni.values()) + 0.5 * len(uni))
    x = np.array([[counts[a, b] for b in vocab] for a in vocab], float)

    def ratio(c, p, x):
        return np.log((x + 10 * p[None, :]) / ((10 + c[:, None]) * p[None, :]))

    return 0.5 * (ratio(c, p, x) + ratio(c, p, x.T).T)


def sequence(logits, edge):
    # Exact sum-product on the window, no greedy substitution.
    left = logits.copy()
    for i in range(1, len(left)):
        left[i] += logsumexp(left[i - 1][:, None] + edge, axis=0)
    future = np.zeros_like(left)
    for i in range(len(left) - 2, -1, -1):
        future[i] = logsumexp(edge + (logits[i + 1] + future[i + 1])[None, :], axis=1)
    return left, future


def data(repo):
    rows, desc = sheet_data(repo)
    u, s, height, _ = desc
    d = (1 - u @ u.T) + (1 - s @ s.T)
    labels = np.array([str(o[0]) for o in rows])
    pos = [tuple(map(int, re.findall("[0-9]+", o[3])[-3:])) for o in rows]
    assert len(set(pos)) == len(pos)
    return d, 1 - height @ height.T, labels, pos


def windows(pos):
    slot = {k: i for i, k in enumerate(pos)}
    for p, l, j in sorted(slot):
        if (p, l, j - 1) in slot:
            continue
        rr = []
        while (p, l, j) in slot:
            rr.append(slot[p, l, j])
            j += 1
        if len(rr) > 1:
            yield rr


def run(repo):
    sys.path.insert(0, str(repo.resolve() / "src"))
    cfg = json.loads((repo / "config/folds.json").read_text())
    d, absolute, y, pos = data(repo)
    page = np.array([p for p, l, j in pos])
    assert not set(page) & SKIP
    d[page[:, None] == page] = np.inf
    runs = list(windows(pos))
    records = []
    rng = np.random.default_rng(20261225)
    folds = []
    for f in cfg["folds"]:
        held = set(f["pages"]) | SKIP
        gallery = np.array([p not in held for p in page])
        vocab = np.unique(y[gallery])
        assert len(set(page[gallery]) & held) == 0
        dist = np.stack([d[:, gallery & (y == w)].min(axis=1) for w in vocab], axis=1)
        line_view = np.stack(
            [absolute[:, gallery & (y == w)].min(axis=1) for w in vocab], axis=1
        )
        ix = {w: j for j, w in enumerate(vocab)}
        gold = np.array([ix.get(w, -1) for w in y])
        # Scalar likelihood fit with word examples only from other pages within the training set.
        fit = np.where(gallery & np.isfinite(dist[np.arange(len(y)), gold]))[0]

        def nll(t, dist=dist, fit=fit, gold=gold):
            return np.mean(t * dist[fit, gold[fit]] + logsumexp(-t * dist[fit], axis=1))

        scale = minimize_scalar(nll, bounds=(0.1, 150), method="bounded").x
        v = -scale * dist
        uni, bi = contexts(repo, held)
        edge = relations(vocab, uni, bi)
        fwd = []
        right = []
        label = []
        ids = []
        runid = []
        later = []
        for r in runs:
            if page[r[0]] not in f["pages"]:
                continue
            a, b = sequence(v[r], edge)
            fwd.extend(a)
            right.extend(b)
            label.extend(gold[r])
            ids.extend(r)
            runid.extend([r] * len(r))
            later.extend(range(len(r) - 1, -1, -1))
        left = np.stack(fwd)
        right = np.stack(right)
        ids = np.array(ids)
        label = np.array(label)
        later = np.array(later)
        available = np.where(later > 0)[0]
        ctrl = np.zeros(len(ids))
        ctrl_checked = np.zeros(len(ids))
        # Shuffle the future message between distinct lines in the same fold.
        for i in available:
            choices = [j for j in available if pos[ids[j]][:2] != pos[ids[i]][:2]]
            proposals = (left[i] + right[choices]).argmax(axis=1)
            ctrl[i] = np.mean(proposals == label[i])
            base = left[i].argmax()
            keep = line_view[ids[i], proposals] < line_view[ids[i], base]
            ctrl_checked[i] = np.mean(np.where(keep, proposals, base) == label[i])
        folds.append(
            {
                "fold": f["fold"],
                "scale": round(float(scale), 3),
                "train_crops": int(gallery.sum()),
                "dictionary": len(vocab),
            }
        )
        for j, index in enumerate(ids):
            z = v[index]
            a = left[j]
            b = a + right[j]
            ii, ia, ib = [int(t.argmax()) for t in (z, a, b)]
            cl = int(label[j])
            # Exploratory vetoes. A new sensor asks whether the word has a better match
            # when vertical position on the writing line is preserved. The input ink is shared.
            height_ok = bool(line_view[index, ib] < line_view[index, ia])
            next_word = str(vocab[v[ids[j + 1]].argmax()]) if later[j] > 0 else None
            repeat = bool(
                next_word
                and bi[vocab[ib], next_word] >= 2
                and bi[vocab[ib], next_word] > bi[vocab[ia], next_word]
            )
            records.append(
                {
                    "fold": f["fold"],
                    "slot": pos[index],
                    "n_future": int(later[j]),
                    "window": [pos[t] for t in runid[j]],
                    "truth": str(y[index]),
                    "supported": cl >= 0,
                    "ink": str(vocab[ii]),
                    "left": str(vocab[ia]),
                    "both": str(vocab[ib]),
                    "left_p": round(float(softmax(a)[ia]), 4),
                    "both_p": round(float(softmax(b)[ib]), 4),
                    "future_shuffled_hit": float(ctrl[j]),
                    "next_ink_guess": next_word,
                    "height_ok": height_ok,
                    "check": str(vocab[ib if height_ok else ia]),
                    "checked_wrong_context_hit": float(ctrl_checked[j]),
                    "left_plus_position": str(
                        vocab[(a - scale * line_view[index]).argmax()]
                    ),
                    "left_second_if_position": str(
                        vocab[
                            (
                                a.argsort()[-2]
                                if line_view[index, a.argsort()[-2]]
                                < line_view[index, ia]
                                else ia
                            )
                        ]
                    ),
                    "repeated_phrase": repeat,
                    "old_pair_count": bi[vocab[ia], next_word],
                    "new_pair_count": bi[vocab[ib], next_word],
                    "ink_margin": round(float(z[ib] - z[ia]), 3),
                    "left_margin": round(float(a[ib] - a[ia]), 3),
                    "right_shift": round(float(right[j, ib] - right[j, ia]), 3),
                }
            )
    assert len(records) == sum(map(len, runs))
    ahead = [r for r in records if r["n_future"]]

    def report(rows):
        return dict(
            n=len(rows),
            supported=sum(r["supported"] for r in rows),
            **{
                name: sum(r[name] == r["truth"] for r in rows)
                for name in (
                    "ink",
                    "left",
                    "both",
                    "check",
                    "left_plus_position",
                    "left_second_if_position",
                )
            },
            fixed=sum(r["left"] != r["truth"] == r["both"] for r in rows),
            spoiled=sum(r["left"] == r["truth"] != r["both"] for r in rows),
            changed=sum(r["left"] != r["both"] for r in rows),
            future_shuffled_mean=round(
                sum(r["future_shuffled_hit"] for r in rows if r["n_future"]), 2
            ),
        )

    gates = {}
    for name in ("height_ok", "repeated_phrase", "both"):
        picked = [
            r
            for r in ahead
            if r["both"] != r["left"]
            and (
                (r["height_ok"] and r["repeated_phrase"]) if name == "both" else r[name]
            )
        ]
        outcomes = report(picked)
        gates[name] = {
            "changed": len(picked),
            "fixed": outcomes["fixed"],
            "spoiled": outcomes["spoiled"],
            "correct_with_future_available": report(ahead)["left"]
            + outcomes["fixed"]
            - outcomes["spoiled"],
        }
    ag = defaultdict(list)
    for r in ahead:
        ag[r["slot"][0]].append(
            int(r["both"] == r["truth"]) - int(r["left"] == r["truth"])
        )
    delta = np.array([[sum(vals), len(vals)] for vals in ag.values()])
    boot = delta[rng.integers(len(delta), size=(10000, len(delta)))].sum(1)
    ag2 = defaultdict(list)
    for r in ahead:
        ag2[r["slot"][0]].append(
            int(r["check"] == r["truth"]) - int(r["left"] == r["truth"])
        )
    delta2 = np.array([[sum(vals), len(vals)] for vals in ag2.values()])
    boot2 = delta2[rng.integers(len(delta2), size=(10000, len(delta2)))].sum(1)
    return {
        "checked_vs_left_pp": np.percentile(
            100 * boot2[:, 0] / boot2[:, 1], [2.5, 97.5]
        )
        .round(2)
        .tolist(),
        "checked_wrong_context_hits": round(
            sum(r["checked_wrong_context_hit"] for r in ahead), 2
        ),
        "exploratory_checks": gates,
        "crops": len(y),
        "windows": len(runs),
        "window_lengths": dict(Counter(map(len, runs))),
        "pages_with_future": len(ag),
        "folds": folds,
        "joined": report(records),
        "future_available": report(ahead),
        "two_or_more_ahead": report([r for r in ahead if r["n_future"] >= 2]),
        "by_fold": [report([r for r in ahead if r["fold"] == k]) for k in range(5)],
        "page_bootstrap_delta_pp": np.percentile(
            100 * boot[:, 0] / boot[:, 1], [2.5, 97.5]
        )
        .round(2)
        .tolist(),
    }, records


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("repo", type=Path)
    ap.add_argument("--records", type=Path)
    args = ap.parse_args()
    res, records = run(args.repo)
    if args.records:
        args.records.write_text(
            json.dumps(records, indent=2, ensure_ascii=False) + "\n"
        )
    print(json.dumps(res, indent=2, ensure_ascii=False))
