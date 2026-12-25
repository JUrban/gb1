"""Small diagnostics for JUrban/gb1 at 5b2c284. Run with python probe.py /path/to/gb1
No recognizer checkpoint, model fitting, network access or changes to the edition.
The sheet probe is conditional on the published, curated, forced-aligned crops.
"""

import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.spatial.distance import cdist

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "../gb1").resolve()
sys.path.insert(0, str(ROOT / "src"))
from alignfmt import line_text, load
from htr.charset import normalize
from lm.ngram import tokenize
from lmtext import toks_to_text
from texparse import START_MARK, parse, tokenize_block

SKIP = {25, 45, 64, 85, 91, 113, 30, 53, 89, 118}
PUNCT = ".,:;!?()„“"
ENDINGS = ("", "e", "en", "em", "er", "es", "s", "n", "ern")


def stems(w):
    return {w[: len(w) - len(e)] for e in ENDINGS if w.endswith(e) and len(w) - len(e) >= 4}


def tsv(name):
    with open(ROOT / "transcription" / (name + ".tsv"), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def rate(n, d):
    return {"hits": int(n), "n": int(d), "fraction": round(float(n) / max(1, int(d)), 4)}


def features(cell):
    # Histograms of ink mass and gradient orientations. Only pixels within the
    # cell are used. No labels, column/row IDs, box widths or CTC scores as input.
    ink = np.maximum(0.0, (255.0 - cell.astype(float)) / 255.0 - 0.12)
    y, x = np.indices(ink.shape).astype(float)
    assert ink.sum() > 0
    mass = ink / ink.sum()
    my, mx = (y * mass).sum(), (x * mass).sum()
    sy, sx = np.sqrt(((y - my) ** 2 * mass).sum()), np.sqrt(((x - mx) ** 2 * mass).sum())
    gy, gx = np.gradient(gaussian_filter(ink, 1.15))
    mag = np.hypot(gx, gy)
    theta = np.arctan2(gy, gx) % np.pi
    feat = [ink] + [
        mag * np.maximum(0.0, np.cos(2 * (theta - k * np.pi / 6))) ** 3 for k in range(6)
    ]

    def describe(v, u):
        # Linear spatial interpolation and faint smoothing in feature space
        h, w = 10, 16
        v = np.clip(v * h, 0, h - 1.00001)
        u = np.clip(u * w, 0, w - 1.00001)
        idx = v.astype(int) * w + u.astype(int)
        dv, du = v % 1, u % 1
        hist = np.zeros((len(feat), h * w))
        for off, wt in (
            (0, (1 - du) * (1 - dv)),
            (1, du * (1 - dv)),
            (w, (1 - du) * dv),
            (w + 1, du * dv),
        ):
            for k, arr in enumerate(feat):
                hist[k] += np.bincount((idx + off).ravel(), (wt * arr).ravel(), minlength=h * w)
        hist = np.sqrt(gaussian_filter(hist.reshape(-1, h, w), (0, 0.55, 0.55)))
        hist = hist.reshape(len(feat), -1)
        return np.concatenate(
            [hist[0] / np.linalg.norm(hist[0]), (hist[1:] / np.linalg.norm(hist[1:])).ravel()]
        ) / np.sqrt(2)

    unit = describe(0.45 + (y - my) / (5 * max(1.0, sy)), 0.47 + (x - mx) / (5 * max(1.0, sx)))
    size = describe(0.45 + (y - my) / 90, 0.47 + (x - mx) / 150)
    pos = describe(y / 96, 0.47 + (x - mx) / 150)
    return unit, size, pos, np.array([np.log1p(sy), np.log1p(sx), (my - 48) / 25])


def sheet_data():
    rows = [r for r in tsv("lexicon") if r["confidence"] in ("H", "M")][:240]
    forms = defaultdict(list)
    for r in tsv("occurrences"):
        forms[r["norm"]].append(r)
    samples, feats = [], []
    for i, r in enumerate(rows):
        if i % 30 == 0:
            with Image.open(ROOT / f"edition/outlines/sheet_{i // 30 + 1:02}.jpg") as f:
                sheet = np.asarray(f.convert("L"))
        # Same order as src/edition/lexicon.py, including its stable tie break.
        ex = sorted(forms[r["norm"]], key=lambda o: (o["alignment"] != "hand", -float(o["logp"])))[
            :8
        ]
        assert " ".join(o["crop"] for o in ex[:5]) == r["exemplars"]
        y0 = (i % 30) * 100 + 2
        n_visible = sum(
            sheet[y0 : y0 + 96, 194 + j * 150 : 194 + j * 150 + 142].min() < 200 for j in range(8)
        )
        assert n_visible == len(ex)
        for j, o in enumerate(ex):
            pg = int(o["page"])
            if pg in SKIP or o["alignment"] != "hand":
                continue
            y, x = (i % 30) * 100 + 2, 190 + j * 150 + 4
            feats.append(features(sheet[y : y + 96, x : x + 142]))
            samples.append((o["norm"], pg, o["written"], o["crop"]))
    return samples, (np.stack(f) for f in zip(*feats))


def sheet_probe():
    samples, (unit, size, pos, geo) = sheet_data()
    types = np.array(sorted({s[0] for s in samples}))
    labels = np.array([np.searchsorted(types, w) for w, *_ in samples])
    page = np.array([s[1] for s in samples])
    plain = np.array([w == t for w, p, t, c in samples])
    fam = np.array([[bool(stems(w) & stems(v)) and w != v for v in types] for w in types])
    U, S, P = [1 - f @ f.T for f in (unit, size, pos)]
    G = cdist(geo, geo)
    result = {"crops": len(samples), "types": len(types), "pages": len(set(page))}
    tasks = {"same_word": np.eye(len(types), dtype=bool), "other_ending": fam}
    for task, match in tasks.items():
        result[task] = {}
        for name, dist in [
            ("geometry", G),
            ("normalized_shape", U),
            ("shape_size", U + S),
            ("shape_size_position", U + S + P),
        ]:
            # One score per distinct type. Exclude all crops of the query page.
            d = dist.copy()
            d[page[:, None] == page] = np.inf
            if task == "other_ending":
                d[labels[:, None] == labels] = np.inf
            ranks = np.stack([d[:, labels == i].min(axis=1) for i in range(len(types))], axis=1)
            truth = match[labels]
            best = np.where(truth, ranks, np.inf).min(axis=1)
            eligible = np.isfinite(best)
            rank = 1 + (ranks < best[:, None]).sum(axis=1)
            qs = rank[eligible]
            entry = {f"top{k}": rate((qs <= k).sum(), len(qs)) for k in (1, 5, 10)}
            entry["query_types"] = len(set(labels[eligible]))
            entry["median_gallery_types"] = int(np.median(np.isfinite(ranks[eligible]).sum(axis=1)))
            entry["macro_top5"] = round(
                float(
                    np.mean(
                        [
                            np.mean(rank[eligible & (labels == i)] <= 5)
                            for i in set(labels[eligible])
                        ]
                    )
                ),
                4,
            )
            entry["uniform_top1"] = round(
                float(
                    np.mean(
                        (truth & np.isfinite(ranks)).sum(axis=1)[eligible]
                        / np.isfinite(ranks).sum(axis=1)[eligible]
                    )
                ),
                4,
            )
            if task == "other_ending" and name == "shape_size":
                entry["by_query"] = {
                    str(types[j]): {
                        "relatives": list(map(str, types[fam[j]])),
                        "top5": rate(
                            np.sum((labels == j) & eligible & (rank <= 5)),
                            np.sum((labels == j) & eligible),
                        ),
                    }
                    for j in sorted(set(labels[eligible]))
                }
            result[task][name] = entry
    # Extra stringent sensitivity check. Match a bare query to bare words only
    # and retain all bare distractors.
    ranks = np.stack(
        [
            np.where(
                (page[:, None] != page)
                & plain[None, :]
                & (labels[None, :] == j)
                & (labels[:, None] != j),
                U + S,
                np.inf,
            ).min(axis=1)
            for j in range(len(types))
        ],
        1,
    )
    best = np.where(fam[labels], ranks, np.inf).min(axis=1)
    use = plain & np.isfinite(best)
    r = 1 + (ranks[use] < best[use, None]).sum(axis=1)
    result["bare_other_ending"] = {f"top{k}": rate((r <= k).sum(), len(r)) for k in (1, 5, 10)}
    result["bare_other_ending"]["median_gallery_types"] = int(
        np.median(np.isfinite(ranks[use]).sum(axis=1))
    )
    # Specific, diagnostic visual discriminations from the report and sheets.
    # Score the top class by its nearest exemplar on a different page. Reject
    # a query if any named class has no support off-page.
    tests = {}
    for s in [
        "formel formeln",
        "identisch identische identischen",
        "variable variablen",
        "satz sätze",
        "das dass",
        "wir wird werden",
        "in im",
        "dann denn",
        "des es",
        "für nicht",
        "ist in",
        "zahl zahlen",
        "regel regeln",
        "beziehung beziehungen",
    ]:
        if not set(s.split()) <= set(types):
            continue
        cand = [np.searchsorted(types, w) for w in s.split()]
        distances = np.stack(
            [
                np.where((page[:, None] != page) & (labels[None, :] == j), U + S, np.inf).min(
                    axis=1
                )
                for j in cand
            ],
            1,
        )
        keep = np.isin(labels, cand) & np.isfinite(distances).all(axis=1)
        pred = np.array(cand)[distances.argmin(1)]
        tests[s] = rate(np.sum((labels == pred) & keep), keep.sum())
        tests[s]["by_form"] = {
            str(types[j]): rate(
                np.sum((labels == j) & (pred == j) & keep), np.sum((labels == j) & keep)
            )
            for j in cand
        }
    result["supplied_choice"] = tests
    # One example per word, deterministic 50 random repetitions, fixed eligible set.
    gen = np.random.default_rng(2029)
    one = defaultdict(list)
    for p in sorted(set(page)):
        ids = np.flatnonzero(page == p)
        pool = [np.flatnonzero((page != p) & (labels == j)) for j in range(len(types))]
        keep_types = np.array([i for i, g in enumerate(pool) if len(g)])
        draw = np.stack([gen.choice(pool[j], 50) for j in keep_types], axis=1)
        d = (U + S)[ids[:, None, None], draw[None, :, :]]
        for k, m in tasks.items():
            success = m[labels[ids, None], keep_types[None, :]]
            ds = d.copy()
            if k == "other_ending":
                ds = np.where(labels[ids, None, None] == keep_types[None, None, :], np.inf, ds)
            selectable = success.any(axis=1)
            best = np.where(success[:, None, :], ds, np.inf).min(axis=2)
            ranks = 1 + (ds < best[:, :, None]).sum(axis=2)
            one[k].extend(ranks[selectable])
    result["one_shot"] = {
        k: {
            "queries": len(v),
            "mean_top5": round(float((np.array(v) <= 5).mean()), 4),
            "mean_top1": round(float((np.array(v) == 1).mean()), 4),
        }
        for k, v in one.items()
    }
    return result


def aligned():
    src = ROOT / "PB-MathLog27-30.tex"
    blocks = parse(str(src))
    lines = defaultdict(list)
    for p in sorted(set(range(1, 126)) - SKIP):
        for lid, r in (load(p) or {}).items():
            if isinstance(r["spec"], list):
                block = next(b for b in blocks if p in b["pages"])
                txt = normalize(line_text(block, r["spec"]))
                if txt:
                    lines[p].append((lid, "approx" if r["approx"] else "clean", txt))
            elif r["spec"] == "F":
                lines[p].append((lid, "F", "¤"))
    txt = src.read_text().split(r"\section*{Mathematische Logik 1927?}")[1].split(START_MARK)[0]
    txt = re.sub(r"\\Npar\s*\n\s*\(?\d{1,3}\.?\)?\s*\n", "\n", txt)
    early = [
        tokenize(t)
        for part in re.split(r"\\[nN]par\b", txt)
        for t in toks_to_text(tokenize_block(part)).splitlines()
        if t
    ]
    return lines, early


def words(t):
    return [w.strip(PUNCT) for w in t.split() if w.strip(PUNCT).isalpha()]


def text_probe(lines, early):
    all_lines = [(p, i, k, t) for p in lines for i, k, t in lines[p]]
    audit = {
        "training_items": len(all_lines),
        "literal_formula": sum(t == "¤" for p, i, k, t in all_lines),
        "clean_words_with_formula": sum(
            len(words(t)) for p, i, k, t in all_lines if k == "clean" and "¤" in t
        ),
        "clean_lines_with_repeated_token": sum(
            any(n > 1 for n in Counter(t.split()).values())
            for p, i, k, t in all_lines
            if k == "clean"
        ),
        "F": sum(k == "F" for p, i, k, t in all_lines),
        "clean_with_letters": sum(
            k == "clean" and any(x.isalpha() for x in t) for p, i, k, t in all_lines
        ),
        "approx_indexed": sum(k == "approx" for p, i, k, t in all_lines),
        "clean_word_tokens": sum(len(words(t)) for p, i, k, t in all_lines if k == "clean"),
    }
    early_set = {w for s in early for w in s if w.isalpha()}
    count = Counter()
    examples = []
    # Hold out a single page or consecutive blocks of five. Count lexical
    # support in the rest of the annotated training portion, approximate included.
    for blocksize in [1, 5]:
        count = Counter()
        for start in range(1, 126, blocksize):
            inside = set(range(start, start + blocksize))
            vocab = {w for p, i, k, t in all_lines if p not in inside for w in words(t)}
            st = set().union(*(stems(w) for w in vocab))
            targets = [
                (p, i, w)
                for p, i, k, t in all_lines
                if p in inside and k == "clean"
                for w in words(t)
            ]
            for p, i, w in targets:
                count["total"] += 1
                if w in vocab:
                    continue
                count["novel"] += 1
                form = bool(stems(w) & st)
                old = w in early_set
                rep = any(u == w and (q, j) != (p, i) for q, j, u in targets)
                compound = any(w[:j] in vocab and w[j:] in vocab for j in range(3, len(w) - 2))
                count["related"] += form
                count["1927_exact"] += old
                count["repeat_other_line"] += rep
                count["two_known_parts"] += compound
                count["union"] += form or old or rep or compound
                if form and blocksize == 1:
                    examples.append([p, i, w, sorted(v for v in vocab if stems(w) & stems(v))])
        audit[f"holdout_{blocksize}"] = dict(count)
    audit["example_forms"] = examples[:15]
    return audit


if __name__ == "__main__":
    lines, early = aligned()
    print(
        json.dumps(
            {"corpus": text_probe(lines, early), "sheet": sheet_probe()},
            indent=2,
            ensure_ascii=False,
        )
    )
