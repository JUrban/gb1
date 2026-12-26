"""Host replay for H51. Only aggregate counts and digests leave this process."""

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

import torch

from audit68 import SIDES, compare
from panel68 import HERE, RESERVED, contests, load, sites, strata, vote

# isort: split
# panel68 adds the project source directory to sys.path.
from htr.charset import encode, signs_on, vocab_size

PINS = json.loads((HERE.parent / "44-local-qwen/readers.json").read_text())[
    "a1-pilot-ctc"
]["weights_sha256_by_fold"]


def sequences(s, siblings):
    """Return the two alternatives in each of two contexts, dropping other test slots."""
    assert all(q.a == s.a and q.b == s.b for q in siblings)

    def texts(words, index, remove):
        assert index in remove
        return tuple(
            " ".join(
                candidate if k == index else word
                for k, word in enumerate(words)
                if k == index or k not in remove
            )
            for candidate in s.pair
        )

    return (
        texts(s.a, s.i, {q.i for q in siblings}),
        texts(s.b, s.j, {q.j for q in siblings}),
    )


def ctc(lp, pair):
    """Difference of log likelihoods for the complete strings, in A minus B order."""
    labels = [encode(x.replace("$", "¤")) for x in pair]
    if not all(labels) or labels[0] == labels[1]:
        return None
    assert lp.ndim == 2 and lp.device.type == "cpu"
    costs = torch.nn.functional.ctc_loss(
        lp.double()[:, None, :].expand(-1, 2, -1),
        torch.tensor(labels[0] + labels[1], dtype=torch.long),
        [len(lp)] * 2,
        list(map(len, labels)),
        reduction="none",
    )
    if not torch.isfinite(costs).all():
        return None
    return float(costs[1] - costs[0])


def sign(delta):
    if delta is None or delta == 0:
        return "no_side"
    return "a" if delta > 0 else "b"


def variants(pair, real, rotated):
    a = ctc(real, pair)
    b = ctc(rotated, pair)
    return {
        "actual": sign(a),
        "rotated": sign(b),
        "difference": sign(a - b if a is not None and b is not None else None),
    }


def rotate(keys):
    groups = defaultdict(list)
    for k in sorted(set(keys)):
        groups[k[0]].append(k)
    out = {}
    for group in groups.values():
        if len(group) < 2:
            raise ValueError("need at least two distinct rows per fold")
        out.update(zip(group, group[1:] + group[:1], strict=True))
    return out


def score(batch, frames):
    by_row = defaultdict(list)
    for r, s in batch:
        by_row[r.address].append(s)
    shifted = rotate(by_row)
    for r, s in batch:
        k = r.address
        a, b = sequences(s, by_row[k])
        left = variants(a, frames[k], frames[shifted[k]])
        right = variants(b, frames[k], frames[shifted[k]])
        for test, choice in left.items():
            yield r, s, test, "a", choice
            yield r, s, test, "b", right[test]
            yield r, s, test, "stable", choice if right[test] == choice else "no_side"


def summarize(batch, frames, refs=None):
    # Only the text disputes need a subsequent join to an independent reference.
    results = defaultdict(lambda: defaultdict(Counter))
    for r, s, test, context, pick in score(batch, frames):
        upstream = vote(s, r.first)
        if refs is not None:
            key = vote(s, refs[r.address])
            final = vote(s, r.final)
            counts = compare(key, final, pick)
            if final in SIDES and final == pick and key in SIDES | {"other"}:
                first = "echo" if upstream == final else "not_echo"
                counts[
                    first + "_same_as_key"
                    if final == key
                    else first + "_different_from_key"
                ] += 1
        else:
            counts = Counter(n=1)
            counts[{"a": "final", "b": "key", "no_side": "no_side"}[pick]] += 1
            if upstream == "a":
                counts["decoded_final_" + pick] += 1
            if vote(s, r.text) == "a" and upstream == "a":
                counts["inherited_" + pick] += 1
        for group in strata(r, s):
            results[test + "_" + context][group].update(counts)
    return results


def check_weights(path, fold):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PINS[fold]:
        raise ValueError(f"unexpected A1 checkpoint for fold {fold}")


def infer(keys, models, lines):
    import cv2
    from autoalign import line_logprobs, load_model
    from htr.read_pages import model_heldout

    cv2.setNumThreads(1)
    torch.set_num_threads(1)
    frames = {}
    inputs = hashlib.sha256()
    outputs = hashlib.sha256()
    for fold in sorted({k[0] for k in keys}):
        selected = sorted(k for k in keys if k[0] == fold)
        ckpt = models / f"a1_f{fold}" / "last.pt"
        check_weights(ckpt, fold)
        pages = {k[1] for k in selected}
        if pages & RESERVED or not pages <= set(model_heldout(str(ckpt))):
            raise ValueError("expected withheld development pages")
        model = load_model(str(ckpt), "cpu")
        if signs_on() or vocab_size() != 60:
            raise ValueError("expected character A1")
        paths = []
        for k in selected:
            path = lines / f"p{k[1]:03d}" / f"l{k[2]:02d}.png"
            raw = path.read_bytes()
            if cv2.imread(str(path), 0).shape[0] != 96:
                raise ValueError("wrong strip height")
            inputs.update(str(k).encode() + hashlib.sha256(raw).digest())
            paths.append(str(path))
        for k, lp in zip(
            selected, line_logprobs(model, paths, dev="cpu", bs=1), strict=True
        ):
            assert torch.isfinite(lp).all()
            frames[k] = lp
            outputs.update(
                str(k).encode() + hashlib.sha256(lp.cpu().numpy().tobytes()).digest()
            )
    return frames, {
        "n": len(keys),
        "images": inputs.hexdigest(),
        "scores": outputs.hexdigest(),
        "weights": PINS,
        "torch": str(torch.__version__),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("models", type=Path, help="models/cv with a1_f0, a1_f1 and a1_f2")
    ap.add_argument(
        "lines", type=Path, help="data/lines, 96-pixel grayscale PNG strips"
    )
    args = ap.parse_args()
    rows, refs = load()
    offers = contests(rows)
    errors = [(r, s) for r in rows for s in sites(r.final, refs[r.address])]
    frames, meta = infer(
        {r.address for r, _ in offers + errors}, args.models, args.lines
    )
    result = {
        "inputs": meta,
        "text_disputes": summarize(offers, frames, refs),
        "final_differences": summarize(errors, frames),
    }
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
