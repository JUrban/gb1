"""Train the CTC line recogniser.

Example:
  python src/htr/train.py --out models/base1 --epochs 150
Data: hand/auto-aligned Bernays lines (annotations/align) minus dev/test pages,
plus optional extra JSONL sets (--extra path[:weight]) with fields img,text.
"""
from __future__ import annotations

import argparse, json, math, os, random, sys, time

import numpy as np
import torch
import torch.nn.functional as F
from torch.utils.data import DataLoader

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from htr.charset import decode, load_units, normalize, set_units, signs_on, units, vocab_size  # noqa: E402
from htr.data import BucketSampler, LineSet, bernays_items, collate, DEV_PAGES, TEST_PAGES  # noqa: E402
from htr.metrics import cer, wer  # noqa: E402
from htr.model import CONFIGS, build_model  # noqa: E402

ROOT = "/project"


def greedy(logits, lens):
    out = []
    am = logits.argmax(-1).cpu().numpy()
    for k in range(am.shape[0]):
        seq = am[k, : int(lens[k])]
        prev, ids = 0, []
        for c in seq:
            if c != prev and c != 0:
                ids.append(int(c))
            prev = c
        out.append(decode(ids))
    return out


@torch.no_grad()
def evaluate(model, items, dev, bs=32):
    model.eval()
    ds = LineSet(items, train=False)
    import cv2
    widths = [cv2.imread(it["img"], 0).shape[1] if "arr" not in it else it["arr"].shape[1] for it in items]
    dl = DataLoader(ds, batch_sampler=BucketSampler(widths, bs, shuffle=False), collate_fn=collate, num_workers=2)
    hyp = {}
    for X, xl, Y, yl, idx in dl:
        with torch.autocast("cuda", dtype=torch.bfloat16):
            lg = model(X.to(dev), xl)
        for i, h in zip(idx.tolist(), greedy(lg.float(), model.out_len(xl))):
            hyp[i] = h
    ref = (lambda t: t)
    if signs_on():                       # a sign-level model is scored against the sign-level form of the transcription
        from htr.signs import reduce_text as ref
    pairs = [(hyp[i], ref(items[i]["text"])) for i in range(len(items))]
    return cer(pairs), wer(pairs), pairs


def line_loss(lp, Y, T, yl):
    return F.ctc_loss(lp, Y, T, yl, blank=0, zero_infinity=True)


AUX2 = [0.0, 0]                                    # sum and count of the second output's loss since the last log line


def second_targets(Y, yl, scheme):
    """Targets of the second output: every line's text (read back from its spelling targets) in the written form."""
    from htr.charset import encode
    from htr.signs import reduce_text
    ids, out, lens, p = Y.tolist(), [], [], 0
    for n in yl.tolist():
        t = encode(reduce_text(decode(ids[p:p + n]), scheme))
        p += n
        out += t; lens.append(len(t))
    return torch.tensor(out, dtype=torch.long), torch.tensor(lens)


def compute_loss(model, X, xl, Y, yl, args):
    """(total loss, plain CTC loss of the output layer).  The second is what the log reports, so that
    curves of runs with different options stay comparable.  Y, X on the device; xl, yl on the CPU.

    All terms are per target symbol like F.ctc_loss(reduction="mean")."""
    if args.cr > 0:                                # CR-CTC: two views of every line (span masks and dropout differ)
        X, xl, yl, Y = torch.cat([X, X]), torch.cat([xl, xl]), torch.cat([yl, yl]), torch.cat([Y, Y])
    z2 = None
    with torch.autocast("cuda", dtype=torch.bfloat16):
        if getattr(args, "aux2_layer", 0):
            lg, mid, z2 = model(X, xl, with_aux2=True)
        else:
            lg, mid = model(X, xl, with_inter=True) if args.inter or args.shortcut > 0 else (model(X, xl), [])
    lp = F.log_softmax(lg.float(), -1).transpose(0, 1)
    T = model.out_len(xl).clamp(max=lp.shape[0])
    ctc = line_loss(lp, Y, T, yl)
    loss = ctc
    if z2 is not None:                             # second output: the same lines in the written form of the words
        Y2, yl2 = second_targets(Y, yl, args.aux2_scheme)
        aux2 = line_loss(F.log_softmax(z2.float(), -1).transpose(0, 1), Y2.to(Y.device), T, yl2)
        loss = loss + args.aux2_w * aux2
        AUX2[0] += float(aux2); AUX2[1] += 1
    short = mid.pop(0) if args.shortcut > 0 else None
    if mid:                                        # intermediate CTC (Lee & Watanabe 2021)
        aux = sum(line_loss(F.log_softmax(z.float(), -1).transpose(0, 1), Y, T, yl) for z in mid) / len(mid)
        loss = (1 - args.inter_w) * loss + args.inter_w * aux
    if short is not None:                          # CTC shortcut on the front end (Retsinas et al. 2024)
        loss = loss + args.shortcut * line_loss(F.log_softmax(short.float(), -1).transpose(0, 1), Y, T, yl)
    if args.cr > 0 or args.ctc_smooth > 0:
        valid = (torch.arange(lp.shape[0], device=lp.device)[:, None] < T.to(lp.device)[None, :]).float()
        per = yl.to(lp.device).clamp(min=1).float()
    if args.ctc_smooth > 0:                        # KL(P || uniform) per frame: penalty on over-confident frames
        kl = (lp.exp() * lp).sum(-1) + math.log(lp.shape[-1])
        loss = loss + args.ctc_smooth * ((kl * valid).sum(0) / per).mean()
    if args.cr > 0:                                # each view predicts the other's (detached) frame distributions
        a, b = lp.chunk(2, 1)
        kl = (b.detach().exp() * (b.detach() - a)).sum(-1) + (a.detach().exp() * (a.detach() - b)).sum(-1)
        h = a.shape[1]
        loss = loss + args.cr * 0.5 * ((kl * valid[:, :h]).sum(0) / per[:h]).mean()
    return loss, ctc


def load_extra(spec):
    path, _, w = spec.partition(":")
    items = [json.loads(l) for l in open(path, encoding="utf-8")]
    for it in items:
        it["text"] = normalize(it["text"])
    items = [it for it in items if it["text"]]
    return items, float(w) if w else 1.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--epochs", type=int, default=150)
    ap.add_argument("--bs", type=int, default=24)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--wd", type=float, default=1e-2)
    ap.add_argument("--width", type=int, default=64)
    ap.add_argument("--rnn", type=int, default=256)
    ap.add_argument("--layers", type=int, default=6)
    ap.add_argument("--drop", type=float, default=0.2)
    ap.add_argument("--hstride", type=int, default=2)
    ap.add_argument("--aug", type=float, default=1.0)
    ap.add_argument("--aug-set", type=int, default=1, choices=(1, 2), help="2: augmentation of src/htr/aug2.py (coherent changes only), seeded per epoch")
    ap.add_argument("--synth-geom", type=int, default=1, choices=(1, 2), help="2: synthetic lines with size and slant per line, less vertical jitter, sub-pixel thickening")
    ap.add_argument("--bank-offsets", default=None, help="json with the height of the writing line of each source line (with --synth-geom 2)")
    ap.add_argument("--init", default=None)
    ap.add_argument("--ema", type=float, default=0.0, help="decay of an exponential moving average of the weights (0 = off); the average is evaluated and saved")
    ap.add_argument("--hand-dir", default="align", help="folder below annotations/ with the hand alignments (a snapshot for controlled comparisons)")
    ap.add_argument("--units", default=None, help="json with BPE merges (src/htr/make_units.py); default: characters")
    ap.add_argument("--signs", action="store_true", help="sign-level targets (src/htr/signs.py) instead of spelling")
    ap.add_argument("--scheme", default=None, choices=["r1", "r2", "r3", "r4"],
                    help="written-form targets (src/htr/signs.py): r1 = --signs; r2 vowels as one class, r3 consonant skeleton, "
                         "r4 r2 without inflection ending.  r2-r4 keep the letters as output symbols (no merged units), so a "
                         "start model trained on spelling fits")
    ap.add_argument("--extra", action="append", default=[], help="jsonl[:sampling weight per item]")
    ap.add_argument("--no-bernays", action="store_true")
    ap.add_argument("--formula-weight", type=float, default=1.0,
                    help="sampling weight of manuscript lines that hold a formula only (target '¤'): 755 of the 1,744 lines, "
                         "so at 1.0 they take 43 %% of the draws from the manuscript")
    ap.add_argument("--approx-weight", type=float, default=1.0,
                    help="sampling weight of manuscript lines whose transcription is flagged approximate (image and text do not match fully)")
    ap.add_argument("--all-pages", action="store_true",
                    help="production model: train on every transcribed line, dev and test pages included; "
                         "its quality cannot be measured on held-out pages (use the split model's figures as a lower bound)")
    ap.add_argument("--exclude-lines", default=None,
                    help="TSV with columns page, line: lines that are not used for training, so that the model's reading "
                         "of them is independent of their transcription (annotations/examine/lines.tsv)")
    ap.add_argument("--line-actions", default=None,
                    help="tsv with columns page, line, action, file_or_box (e.g. data/agents/segment/train_actions.tsv): "
                         "drop = leave the line and its word crops out; weightX = sampling weight times X; mask / reimage = "
                         "use the image named in the fourth column (relative to the tsv) instead of the line image")
    ap.add_argument("--bank-rare", type=float, default=None,
                    help="word bank: a word form whose crops all fall below the score cut keeps its best crop if that is above "
                         "this quantile of all scores (e.g. 0.05); default: such forms get no crop (56 %% of the forms seen once)")
    ap.add_argument("--heldout", default=None, help="comma list of pages to hold out in addition to dev/test (k-fold)")
    ap.add_argument("--eval-pages", default=None, help="comma list; default: DEV_PAGES")
    ap.add_argument("--steps-per-epoch", type=int, default=0)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--eval-every", type=int, default=5)
    ap.add_argument("--warmup", type=float, default=0.08)
    ap.add_argument("--synth", type=float, default=0.0, help="probability that a step uses a synthetic batch")
    ap.add_argument("--synth-grades", default="AB")
    ap.add_argument("--synth-jsonl", default=None, help="dictionary index for synthetic lines (default: data/ruess/train.jsonl); "
                    "a file of outlines rescaled to the manuscript's size (src/ruess_rescale.py) also switches off most of the thickening")
    ap.add_argument("--mem-frac", type=float, default=0.0)
    ap.add_argument("--bank", default=None, help="word bank directory for cut-and-paste lines (built from training pages only)")
    ap.add_argument("--bank-prob", type=float, default=0.6)
    ap.add_argument("--synth-no-1927", action="store_true",
                    help="cut-and-paste lines take no sentence of the 1927 lecture as template (for a recogniser to be tested on the 1927 photographs)")
    ap.add_argument("--auto-dir", default=None, help="annotations/<dir> with automatic alignments for pages without hand alignment")
    ap.add_argument("--auto-min-score", type=float, default=None)
    # ---- model and loss options (all off by default; stored in the checkpoint's args, see model.build_model)
    ap.add_argument("--config", choices=sorted(CONFIGS), default=None,
                    help="named size (width, rnn, layers, heads); flags given explicitly win over it")
    ap.add_argument("--heads", type=int, default=4)
    ap.add_argument("--kernel", type=int, default=9, help="kernel of the depthwise convolution in the encoder (frames)")
    ap.add_argument("--norm", choices=["group", "masked"], default="group", help="masked: a line's output does not depend on its padding")
    ap.add_argument("--inter", default=None, help="comma list of encoder layers (1-based) with an auxiliary CTC loss, e.g. 2,4")
    ap.add_argument("--inter-w", type=float, default=0.3, help="share of the auxiliary CTC losses in the total")
    ap.add_argument("--shortcut", type=float, default=0.0, help="weight of a CTC loss on the front end's output (paper: 0.1)")
    ap.add_argument("--self-cond", action="store_true", help="feed the intermediate predictions back into the encoder (needs --inter)")
    ap.add_argument("--sdepth", type=float, default=0.0, help="stochastic depth: drop probability of the last encoder layer")
    ap.add_argument("--mask-ratio", type=float, default=0.0, help="share of encoder input frames hidden in training")
    ap.add_argument("--mask-span", type=int, default=12, help="longest hidden span in frames (1 frame = 2 px)")
    ap.add_argument("--ctc-smooth", type=float, default=0.0, help="weight of KL(output || uniform); summed over frames, so keep it small (0.001-0.01)")
    ap.add_argument("--cr", type=float, default=0.0, help="CR-CTC consistency weight (paper: 0.2); every line is read twice, so halve --bs")
    ap.add_argument("--device", default="cuda", help="cpu for tests")
    ap.add_argument("--workers", type=int, default=12, help="data loader processes")
    ap.add_argument("--lr-mult", default=None, metavar="PREFIX:M,...",
                    help="learning-rate multipliers by parameter-name prefix, e.g. 'layers:0.1,head:0.1' (adapt the hand in the "
                         "front end, keep what the upper layers learned elsewhere); 0 freezes; first matching prefix wins")
    ap.add_argument("--aux2", default=None, metavar="SCHEME@LAYER",
                    help="second output layer on encoder layer LAYER, trained with CTC on the written form of the words in "
                         "SCHEME (src/htr/signs.py, config/schemes.json; r0 = the spelling again, as a control), while the top "
                         "layer keeps the spelling; e.g. b1@4")
    ap.add_argument("--aux2-w", type=float, default=0.3, help="weight of the second output's loss (added to the total)")
    ap.add_argument("--partial-init", action="store_true",
                    help="allow a start model of another architecture (tensors that do not fit start fresh); without it that is an error")
    known, _ = ap.parse_known_args()
    if known.config:
        ap.set_defaults(**CONFIGS[known.config])
    args = ap.parse_args()
    if args.init:
        # A start model brings its architecture with it.  Before 24 Dec 2026 a 29.5 M checkpoint passed to a recipe without
        # the size flags was loaded into the default 10 M network: load_state_dict(strict=False) kept what fitted and the
        # rest of the encoder started fresh, without a word (pointed out by an outside reader of the repository).
        ca = torch.load(args.init, map_location="cpu").get("args", {})
        given = {a_.split("=")[0] for a_ in sys.argv[1:] if a_.startswith("--")}
        taken = {}
        for k, flag in (("width", "--width"), ("rnn", "--rnn"), ("layers", "--layers"), ("heads", "--heads"), ("kernel", "--kernel"),
                        ("hstride", "--hstride"), ("norm", "--norm"), ("inter", "--inter"), ("self_cond", "--self-cond"), ("shortcut", "--shortcut")):
            if flag not in given and not (known.config and k in CONFIGS[known.config]) and k in ca and getattr(args, k, None) != ca[k]:
                taken[k] = ca[k]; setattr(args, k, ca[k])
        if taken:
            print("architecture taken from the start model:", taken, flush=True)
    os.makedirs(args.out, exist_ok=True)
    args.aux2_scheme, args.aux2_layer = None, 0
    if args.aux2:
        if args.signs or args.scheme or args.cr > 0:
            raise SystemExit("--aux2 goes with spelling targets on the top layer (not with --signs, --scheme, --cr)")
        args.aux2_scheme, _, lay = args.aux2.partition("@")
        args.aux2_layer = int(lay)
        from htr.signs import reduce_text as _rt
        print(f"second output on layer {args.aux2_layer}: scheme {args.aux2_scheme}, weight {args.aux2_w}; e.g.",
              repr(_rt("die widerspruchsfreiheit der axiome", args.aux2_scheme)), flush=True)
    if args.scheme and args.scheme != "r1":     # written-form targets beyond silent letters: plain letters as symbols
        set_units([], signs=args.scheme)
        print(f"written-form targets, scheme {args.scheme}:", vocab_size() - 1, "symbols")
    elif args.signs or args.scheme:     # sign-level targets: reduced spelling + single symbols for single signs
        from htr.signs import MERGES
        set_units(MERGES, signs=True)
        print("sign-level targets:", vocab_size() - 1, "symbols")
    elif args.units:                    # before any dataset / worker process is created
        set_units(load_units(args.units))
        print("units:", vocab_size() - 1, "symbols")
    torch.manual_seed(args.seed); random.seed(args.seed); np.random.seed(args.seed)
    dev = args.device
    if args.mem_frac > 0:
        torch.cuda.set_per_process_memory_fraction(args.mem_frac)

    eval_pages = [int(x) for x in args.eval_pages.split(",")] if args.eval_pages else DEV_PAGES
    held = set(TEST_PAGES) | set(DEV_PAGES) | set(eval_pages)
    if args.heldout:
        held |= {int(x) for x in args.heldout.split(",")}
    if args.all_pages:                  # production model: nothing is held out (the dev figures it logs are in-sample)
        held = {int(x) for x in args.heldout.split(",")} if args.heldout else set()
    excluded = set()
    if args.exclude_lines:
        import csv
        excluded = {(int(r["page"]), int(r["line"])) for r in csv.DictReader(open(args.exclude_lines, encoding="utf-8"), delimiter="\t")}
        print("excluded lines:", len(excluded))
    line_w, line_img = {}, {}
    if args.line_actions:
        import csv
        base = os.path.dirname(os.path.abspath(args.line_actions))
        for r in csv.DictReader(open(args.line_actions, encoding="utf-8"), delimiter="\t"):
            key, act = (int(r["page"]), int(r["line"])), r["action"]
            for part in act.split("+"):
                if part == "drop":
                    excluded.add(key)
                elif part.startswith("weight"):
                    line_w[key] = float(part[len("weight"):])
                elif part in ("mask", "reimage"):
                    f = os.path.join(base, r["file_or_box"].split()[0])
                    assert os.path.exists(f), f
                    line_img[key] = f
                else:
                    raise ValueError(f"unknown action {part!r} in {args.line_actions}")
        print("line actions: %d dropped, %d re-weighted, %d with another image" % (
            sum(1 for r in csv.DictReader(open(args.line_actions, encoding="utf-8"), delimiter="\t") if "drop" in r["action"]), len(line_w), len(line_img)))
    train_items, weights = [], []
    if not args.no_bernays:
        b = [it for it in bernays_items(auto_dir=args.auto_dir, auto_min_score=args.auto_min_score, hand_dir=args.hand_dir)
             if it["page"] not in held and (it["page"], it["line"]) not in excluded]
        print("bernays lines: hand %d, auto %d" % (sum(not it["auto"] for it in b), sum(it["auto"] for it in b)))
        fonly = [it["text"].strip() == "¤" for it in b]
        for it in b:
            if (it["page"], it["line"]) in line_img:
                it["img"] = line_img[(it["page"], it["line"])]
        train_items += b
        weights += [(args.formula_weight if fo else (args.approx_weight if it["approx"] else 1.0)) * line_w.get((it["page"], it["line"]), 1.0)
                    for it, fo in zip(b, fonly)]
        print("bernays lines with text %d, formula only %d (sampling weight %.2f), flagged approximate %d (weight %.2f)" % (
            len(b) - sum(fonly), sum(fonly), args.formula_weight, sum(bool(it["approx"]) and not fo for it, fo in zip(b, fonly)), args.approx_weight))
    for spec in args.extra:
        items, w = load_extra(spec)
        train_items += items; weights += [w] * len(items)
        print(f"extra {spec}: {len(items)} items")
    dev_items = bernays_items(pages=eval_pages, include_approx=False, include_formula_only=False)
    print(f"train items {len(train_items)}  dev items {len(dev_items)} (pages {eval_pages})", flush=True)

    model = build_model(vocab_size(), vars(args)).to(dev)
    if args.init:
        sd = torch.load(args.init, map_location="cpu")["model"]
        own = model.state_dict()
        drop = [k for k, v in sd.items() if k in own and own[k].shape != v.shape]
        if drop:                                   # e.g. the output layer when the target scheme differs
            for k in drop:
                if k.startswith("head.") and own[k].shape[0] > sd[k].shape[0] and own[k].shape[1:] == sd[k].shape[1:]:
                    own[k][: sd[k].shape[0]] = sd[k]   # keep the rows of the shared (character) symbols
                    sd[k] = own[k]
                else:
                    del sd[k]
        res = model.load_state_dict(sd, strict=False)
        fresh = [k for k in own if k not in sd]
        n_all = sum(v.numel() for v in own.values()); n_fresh = sum(own[k].numel() for k in fresh)
        print("init:", res, "resized:", drop)
        print("start model: %.1f %% of the parameters loaded; starting fresh: %s" % (100 * (1 - n_fresh / n_all), fresh[:8] + (["..."] if len(fresh) > 8 else [])), flush=True)
        dropped = [k for k in drop if k not in sd]
        if (dropped or [k for k in fresh if not k.startswith(("cond.", "mask_tok", "short.", "head2."))]) and not args.partial_init:
            raise SystemExit("the start model does not fit this architecture (see above); give the size flags of the start model, or --partial-init")
    print("params %.1fM" % (sum(p.numel() for p in model.parameters()) / 1e6))
    ema = None
    if args.ema > 0:
        import copy
        ema = copy.deepcopy(model).eval()
        for p_ in ema.parameters():
            p_.requires_grad_(False)
    n_upd = 0

    import cv2
    widths = []
    for it in train_items:
        if "w" not in it:
            it["w"] = cv2.imread(it["img"], 0).shape[1]
        widths.append(it["w"])
    ds = LineSet(train_items, train=True, aug_strength=args.aug, seed=args.seed, aug_set=args.aug_set)
    n_ep_items = args.steps_per_epoch * args.bs if args.steps_per_epoch else len(train_items)
    wsum = np.array(weights) / np.sum(weights)
    steps_per_epoch = math.ceil(n_ep_items / args.bs)
    max_lr = args.lr
    if args.lr_mult:                    # parameter groups with their own share of the learning rate
        mult = [(a.split(":")[0], float(a.split(":")[1])) for a in args.lr_mult.split(",") if a.strip()]
        groups, frozen = {}, 0
        for name, p_ in model.named_parameters():
            m = next((v for pre, v in mult if name.startswith(pre)), 1.0)
            if m == 0:
                p_.requires_grad_(False); frozen += p_.numel()
            else:
                groups.setdefault(m, []).append(p_)
        ms = sorted(groups)
        opt = torch.optim.AdamW([dict(params=groups[m], lr=args.lr * m) for m in ms], lr=args.lr, weight_decay=args.wd)
        max_lr = [args.lr * m for m in ms]
        print("learning-rate multipliers:", {m: f"{sum(p_.numel() for p_ in groups[m]) / 1e6:.2f}M" for m in ms},
              f"frozen {frozen / 1e6:.2f}M", flush=True)
    else:
        opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=args.wd)
    # the bucket sampler makes a few more batches than items/bs (wide lines go into smaller batches): leave room,
    # and never step past the end of the schedule (run b5 died that way two epochs before its end)
    # Wide lines make batches of fewer than --bs lines (max_px), so an epoch has more optimiser steps than
    # n_ep_items / bs: 108 instead of 100 on the diary lines cut at 1.35 x.  Counting them here keeps the
    # learning-rate curve on the whole run instead of ending it early (before: last 5 % at the minimum).
    if args.steps_per_epoch or len(set(weights)) > 1:
        _w = np.asarray(weights, dtype=float); _rng = np.random.RandomState(0)
        _n = [len(list(BucketSampler([widths[i] for i in _rng.choice(len(train_items), size=n_ep_items, replace=True, p=_w / _w.sum())],
                                     args.bs, shuffle=True, seed=k, max_px=args.bs * 1300))) for k in range(3)]
        if max(_n) > steps_per_epoch:
            print(f"optimiser steps per epoch: about {max(_n)} (nominal {steps_per_epoch})", flush=True)
            steps_per_epoch = max(_n)
    total_steps = int(args.epochs * steps_per_epoch * 1.03) + 10
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=max_lr, total_steps=total_steps, pct_start=args.warmup)
    log = open(os.path.join(args.out, "log.jsonl"), "a")
    json.dump(vars(args), open(os.path.join(args.out, "args.json"), "w"), indent=1)
    best = 9.9
    rng = np.random.RandomState(args.seed)
    synth_it = None
    if args.synth > 0:
        from htr.synth import SynthBatches
        freq = {}
        for ln in open(f"{ROOT}/data/ext/freq/de_full.txt", encoding="utf-8"):
            p_ = ln.split()
            if len(p_) == 2 and p_[1].isdigit():
                w_ = normalize(p_[0])
                if w_:
                    freq[w_] = freq.get(w_, 0) + int(p_[1])
        tot_ = sum(freq.values()); freq = {k: v / tot_ for k, v in freq.items()}
        skw = dict(jsonl=args.synth_jsonl, max_word_w=640, thick_p=(0.3, 0.0)) if args.synth_jsonl else {}
        sds = SynthBatches(bs=args.bs, seed=args.seed, max_px=args.bs * 1300, grades=args.synth_grades, aug=args.aug, freq=freq, **skw,
                           bank=args.bank, bank_prob=args.bank_prob, heldout=sorted(held), excluded_lines=sorted(excluded), bank_rare=args.bank_rare,
                           aug_set=args.aug_set, geom=args.synth_geom, offsets=args.bank_offsets, with_1927=not args.synth_no_1927)
        synth_it = iter(DataLoader(sds, batch_size=None, num_workers=6, prefetch_factor=4))
    t0 = time.time()
    for ep in range(1, args.epochs + 1):
        model.train()
        ds.epoch = ep
        sel = rng.choice(len(train_items), size=n_ep_items, replace=True, p=wsum) if (args.steps_per_epoch or len(set(weights)) > 1) else rng.permutation(len(train_items))
        sub = torch.utils.data.Subset(ds, sel.tolist())
        sampler = BucketSampler([widths[i] for i in sel], args.bs, shuffle=True, seed=ep, max_px=args.bs * 1300)
        dl = DataLoader(sub, batch_sampler=sampler, collate_fn=collate, num_workers=args.workers, persistent_workers=False)
        tot = n = 0
        src_loss = {"line": [0.0, 0], "word": [0.0, 0], "synth": [0.0, 0]}
        for X, xl, Y, yl, _ in dl:
            src = "line" if X.shape[3] >= 450 else "word"
            if synth_it is not None and rng.rand() < args.synth:
                X, xl, Y, yl, _ = next(synth_it)
                src = "synth"
            X = X.to(dev, non_blocking=True)
            loss, ctc = compute_loss(model, X, xl, Y.to(dev), yl, args)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            opt.step()
            if sched.last_epoch < total_steps - 1:
                sched.step()
            if ema is not None:
                n_upd += 1
                d = min(args.ema, (1 + n_upd) / (10 + n_upd))
                with torch.no_grad():
                    for pe, pm in zip(ema.parameters(), model.parameters()):
                        pe.mul_(d).add_(pm.detach(), alpha=1 - d)
                    for be, bm in zip(ema.buffers(), model.buffers()):
                        be.copy_(bm)
            ctc = ctc.item()
            tot += ctc * X.shape[0]; n += X.shape[0]
            src_loss[src][0] += ctc; src_loss[src][1] += 1
        rec = dict(ep=ep, loss=round(tot / max(n, 1), 4), lr=sched.get_last_lr()[0], t=round(time.time() - t0),
                   **{"loss_" + k: round(v[0] / v[1], 3) for k, v in src_loss.items() if v[1]})
        if AUX2[1]:
            rec["loss_aux2"] = round(AUX2[0] / AUX2[1], 3)
            AUX2[0], AUX2[1] = 0.0, 0
        if ep % args.eval_every == 0 or ep == args.epochs:
            c, w, pairs = evaluate(model, dev_items, dev)
            rec.update(dev_cer=c, dev_wer=w)
            keep = model
            if ema is not None:                    # the averaged weights are the model that is kept
                rec.update(raw_cer=c, raw_wer=w)
                c, w, pairs = evaluate(ema, dev_items, dev)
                rec.update(dev_cer=c, dev_wer=w)
                keep = ema
            torch.save(dict(model=keep.state_dict(), raw=model.state_dict(), args=vars(args), units=units(), signs=signs_on(), ep=ep, heldout=sorted(held), excluded_lines=sorted(excluded)), os.path.join(args.out, "last.pt"))
            if c < best:
                best = c
                torch.save(dict(model=keep.state_dict(), args=vars(args), units=units(), signs=signs_on(), dev_cer=c, dev_wer=w, ep=ep, heldout=sorted(held), excluded_lines=sorted(excluded)), os.path.join(args.out, "best.pt"))
                with open(os.path.join(args.out, "dev_best.txt"), "w") as f:
                    for h, r in pairs:
                        f.write(f"REF {r}\nHYP {h}\n\n")
        print(json.dumps(rec), flush=True)
        log.write(json.dumps(rec) + "\n"); log.flush()
    print("best dev CER %.4f" % best)


if __name__ == "__main__":
    main()
