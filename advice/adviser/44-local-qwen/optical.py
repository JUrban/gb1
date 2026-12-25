"""Private CPU reader for predeclared Qwen context and short-word checks."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import math
import time

import cv2
import torch
from torch.nn.functional import ctc_loss

from collation import RUNS, WORDS, contexts, project
from next_pages import TARGETS, require
from qwen_local import decode, encoded, save_new
from qwen_text import page_rows, FIRST
from htr.charset import encode, normalize, signs_on, vocab_size
from htr.read_pages import model_heldout
from autoalign import line_logprobs, load_model

WEIGHTS = "5cc87c9e764bbfca4a87287ade6f49985b20268210c8b59e5bc6f3aa5415f3f5"


def proposals(run):
    """Project frozen answers only. No raw CV records or rows from the evaluator."""
    near = {}
    for group in RUNS:
        near.update(project(run, group)[1])
    choices = {}
    frozen = decode((run / "frozen.json").read_bytes())
    for p in TARGETS:
        name = f"p{p:03d}"
        folder = run / "far/passes/text"
        page = (folder / f"pages/{name}.txt").read_bytes()
        require(page == (run / f"near/passes/text/pages/{name}.txt").read_bytes(), "Different inputs")
        far = decode((folder / f"answers/{name}.json").read_bytes())
        require(sha256(encoded(far)).hexdigest() == frozen["far/" + name], "Changed far answer")
        for key, block in page_rows(page.decode(), p).items():
            first = FIRST.search(block)
            alt = far["rows"].get(key)
            out = normalize(alt["strict"]) if alt else (first[1].strip() if first else "")
            k = p, int(key)
            choices[k] = (" ".join(near[k]), " ".join(out.split()))
    require(choices.keys() == near.keys(), "Source coverage changed")
    rotated = {(c["p"], c["i"]): (c["p"], c["source"]) for c in contexts(near) if c["arm"] == "rotated"}
    require(len(rotated) == 213 and set(rotated.values()) == set(rotated), "Expected paired H5 inputs")
    return choices, rotated


def scores(lp, texts, batch=48):
    """Log sum over all CTC paths. An impossible reading gets minus infinity."""
    require(lp.ndim == 2 and lp.device.type == "cpu", "Expected one CPU matrix")
    result = []
    lp = lp.double()
    for start in range(0, len(texts), batch):
        labels = [encode(s) for s in texts[start:start+batch]]
        targets = torch.tensor([i for seq in labels for i in seq], dtype=torch.long)
        n = len(labels)
        loss = ctc_loss(lp[:, None, :].expand(-1, n, -1), targets,
                        [len(lp)] * n, list(map(len, labels)), reduction="none")
        require(not torch.isnan(loss).any(), "Invalid CTC scores")
        result.extend((-loss).tolist())
    return result


def inserts(text, vocabulary=WORDS):
    table = {}
    seq = text.split()
    for i in range(len(seq)+1):
        for word in vocabulary:
            other = " ".join(seq[:i] + [word] + seq[i:])
            table.setdefault(other, (i, word))
    return table


def decide(pair):
    return "far" if pair[1] > pair[0] else "near"


def insertion(candidates, values):
    baseline, *rest = values
    if not math.isfinite(baseline) or max(rest) - baseline < math.log(10):
        return None
    i = rest.index(max(rest))
    slot, word = list(candidates.values())[i]
    return dict(after=slot, word=word, gain=round(rest[i]-baseline, 8))


def reader(root, data, checkpoint, dest, threads):
    require(1 <= threads <= 16, "Use at most 16 CPU threads here")
    torch.set_num_threads(threads)
    cv2.setNumThreads(1)
    require(sha256(checkpoint.read_bytes()).hexdigest() == WEIGHTS, "Unexpected fold checkpoint")
    require(set(TARGETS) <= set(model_heldout(str(checkpoint))), "Not withheld by checkpoint")
    choices, rotated = proposals(root)
    keys = sorted(rotated)
    paths = [data / f"lines/p{p:03d}/l{i:02d}.png" for p, i in keys]
    require(all(p.is_file() and not p.is_symlink() and not p.parent.is_symlink() for p in paths),
            "Need the original grayscale lines")
    model = load_model(str(checkpoint), "cpu")
    require(not signs_on() and vocab_size() == 60, "Unexpected alphabet")
    start = time.monotonic()
    lp = dict(zip(keys, line_logprobs(model, list(map(str, paths)), dev="cpu", bs=1), strict=True))
    print(f"Forward passes {len(lp)}, {time.monotonic()-start:.1f} s", flush=True)
    records, additions = [], []
    for k, path in zip(keys, paths, strict=True):
        pair = choices[k]
        row = dict(page=k[0], row=k[1], control=rotated[k][1],
                   input_sha256=sha256(encoded(pair)).hexdigest(), image_sha256=sha256(path.read_bytes()).hexdigest())
        if pair[0] != pair[1]:
            for arm, source in [("actual", k), ("rotated", rotated[k])]:
                values = scores(lp[source], pair)
                row[arm] = decide(values)
                row[arm+"_scores"] = [round(v, 8) if math.isfinite(v) else None for v in values]
        records.append(row)
    dest.mkdir(parents=True, exist_ok=True)
    metadata = dict(checkpoint=WEIGHTS, torch=str(torch.__version__), threads=threads, cv2=cv2.__version__,
                    source_sha256=sha256((root / "frozen.json").read_bytes()).hexdigest())
    save_new(dest / "context.json", dict(**metadata, rows=records))
    print("Frozen context decisions", flush=True)
    for k in keys:
        line = choices[k][0]
        candidates = inserts(line)
        values = scores(lp[k], [line, *candidates])
        additions.append(dict(page=k[0], row=k[1], count=len(candidates),
                              finite=math.isfinite(values[0]), choice=insertion(candidates, values)))
    save_new(dest / "insert.json", dict(**metadata, rows=additions))
    print(f"Frozen insertions, total {time.monotonic()-start:.1f} s", flush=True)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    for key in ("source", "data", "checkpoint", "out"):
        parser.add_argument("--"+key, type=Path, required=True)
    parser.add_argument("--threads", type=int, default=8)
    args = parser.parse_args()
    reader(args.source, args.data, args.checkpoint, args.out, args.threads)
