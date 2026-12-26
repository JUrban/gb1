"""Run the standard trainer on one private training-only fold. Never open a target page."""
from argparse import ArgumentParser
import json
import math
import os
from pathlib import Path
import sys
import time
from unittest.mock import patch

from fold_lm import inputs
from project_fold import CODE, digest, require, write
from htr import synth, train
import torch

ROOT = Path("/project")
INIT = ROOT/"models/p1_fh_r6z_s1/last.pt"
PIN = "fa11253f23038259734135c1b4edd889fc9703eab3b710cc3abbf6e0b4b075ac"
EXTRA = ("data/ruess/train_AB.jsonl:0.03", "data/fh/train_r6z.jsonl:0.04")
SETTINGS = dict(cpu=(2, 2, 2), timing=(3, 10, 24), full=(100, 100, 24))


def check_start():
    require(digest(INIT) == PIN, "Unrecognized training initializer")
    ck = torch.load(INIT, map_location="cpu", weights_only=True)
    args = ck["args"]
    require(not args.get("init") and not args.get("bank") and args["no_bernays"]
            and "dev_cer" not in ck and ck["ep"] == args["epochs"]
            and args["extra"] == [EXTRA[0], "data/fh/train_r6z.jsonl:1.0"], "Different pretraining")
    for rel, prefix in [("ruess/train_AB", "ruess/norm"), ("ruess/train", "ruess/norm"),
                        ("fh/train_r6z", "fh/lines_z")]:
        base = ROOT/"data"/prefix
        with (ROOT/"data"/(rel+".jsonl")).open(encoding="utf-8") as f:
            require(all(Path(it["img"]).is_relative_to(base) and ".." not in Path(it["img"]).parts
                        for it in map(json.loads, f)), "Different auxiliary source")


def providers(folder, m, blocks):
    roster = set(m["train"])
    require(set(m["monitor"]) <= roster and len(m["monitor"]) == 2, "Unsafe monitor")
    rows = json.loads((folder/"lines.json").read_bytes())
    require(len(rows) == m["aligned"] and {r["page"] for r in rows} == roster, "Bad training pages")
    for r in rows:
        path = ROOT/f"data/lines/p{r['page']:03d}/l{r['line']:02d}.png"
        require(r["img"] == str(path) and not r["auto"] and path.is_file(), "Unexpected crop")
    with (folder/"bank/index.jsonl").open(encoding="utf-8") as stream:
        crops = list(map(json.loads, stream))
    require(len(crops) == m["crops"] and all(r["page"] in roster for r in crops)
            and (folder/"bank/img").resolve() == ROOT/"data/wordbank_b4a/img", "Bad word bank")
    sentences = [s.split() for r in blocks for s in r["text"].split("\n") if s.split()]

    def lines(pages=None, include_approx=True, include_formula_only=True, auto_dir=None,
              auto_min_score=None, hand_dir="align"):
        require(not auto_dir and auto_min_score is None and hand_dir == "align", "Unexpected alignments")
        if pages is None:
            require(include_approx and include_formula_only, "Different training selection")
            return [r.copy() for r in rows]
        require(pages == m["monitor"] and not include_approx and not include_formula_only, "Unsafe evaluation")
        return [r.copy() for r in rows if r["page"] in pages and not r["approx"]]

    def templates(heldout, with_1927=True):
        require(sorted(heldout) == m["heldout"] and not with_1927, "Wrong template exclusions")
        return sentences
    return lines, templates


def arguments(folder, out, m, kind):
    epochs, steps, batch = SETTINGS[kind]
    device = "cpu" if kind == "cpu" else "cuda"
    return ["train.py", "--out", str(out), "--init", str(INIT), "--epochs", str(epochs),
            "--steps-per-epoch", str(steps), "--lr", "0.0004", "--warmup", "0.02", "--bs", str(batch),
            "--wd", "0.01", "--drop", "0.1", "--aug", "0.8", "--ema", "0.999", "--eval-every", "5",
            "--synth", "0.35", "--synth-no-1927", "--mem-frac", "0" if device == "cpu" else "0.45",
            "--bank-prob", "0.8", "--extra", EXTRA[0], "--extra", EXTRA[1], "--seed", "1",
            "--bank", str(folder/"bank"), "--all-pages", "--heldout", ",".join(map(str, m["heldout"])),
            "--eval-pages", ",".join(map(str, m["monitor"])), "--device", device,
            "--workers", "2" if device == "cpu" else "12"]


def run(folder, out, kind):
    require(not out.exists(), "Use a fresh destination")
    m, blocks = inputs(folder)
    check_start()
    lines, templates = providers(folder, m, blocks)
    require(lines() and lines(m["monitor"], False, False) and templates(m["heldout"], False), "Empty input")
    if kind == "check":
        print("Checked training inputs for fold", m["fold"])
        return
    if kind == "cpu":
        require(not torch.cuda.is_available(), "Hide the GPU for the smoke test")
    else:
        require(torch.version.hip and torch.cuda.is_available(), "Expected an AMD GPU")
        free, total = torch.cuda.mem_get_info()
        require(free > total*.75, "Wait for the other GPU queue to finish")
        torch.cuda.reset_peak_memory_stats()
    args = arguments(folder, out, m, kind)
    out.mkdir(mode=0o700)
    evaluations = []
    evaluate = train.evaluate
    def measured(*a, **kw):
        start = time.monotonic()
        result = evaluate(*a, **kw)
        evaluations.append(round(time.monotonic()-start, 3))
        return result

    started = time.monotonic()
    with patch.object(train, "bernays_items", lines), patch.object(synth, "lm_sentences", templates), \
         patch.object(train, "evaluate", measured), patch.object(sys, "argv", args):
        train.main()
    elapsed = time.monotonic()-started
    ck = torch.load(out/"last.pt", map_location="cpu", weights_only=True)
    require(ck["ep"] == SETTINGS[kind][0] and ck["heldout"] == m["heldout"]
            and ck["args"]["synth_no_1927"] and ck["args"]["ema"] == .999 and "raw" in ck,
            "Incomplete training")
    with (out/"log.jsonl").open(encoding="utf-8") as f:
        logs = list(map(json.loads, f))
    require(len(logs) == ck["ep"] and all(math.isfinite(x["loss"]) for x in logs), "Bad losses")
    receipt = dict(kind=kind, fold=m["fold"], epochs=ck["ep"], wall=round(elapsed, 2),
                   training_clock=[x["t"] for x in logs], projection=digest(folder/"projection.json"),
                   init=PIN, last=digest(out/"last.pt"), args=digest(out/"args.json"),
                   peak_reserved=torch.cuda.max_memory_reserved() if kind != "cpu" else None,
                   evaluation_seconds=evaluations, log=digest(out/"log.jsonl"),
                   trainer=digest(CODE/"src/htr/train.py"))
    write(out/"receipt.json", receipt)
    print("Complete", kind, m["fold"], receipt["wall"], "seconds", receipt["peak_reserved"], "peak bytes")


if __name__ == "__main__":
    os.umask(0o077)
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("kind", choices=("check", *SETTINGS))
    cli.add_argument("--folder", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    a = cli.parse_args()
    folder, out = a.folder.resolve(), a.out.resolve()
    os.chdir(ROOT)
    run(folder, out, a.kind)
