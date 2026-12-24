"""Options of the recogniser (src/htr/model.py, train.py): old checkpoints unchanged, padding independence of
--norm masked, every option trains, checkpoints rebuild the model they were saved from.  CPU only."""
import json, os, shutil, subprocess, sys, tempfile
from argparse import Namespace

os.environ["HIP_VISIBLE_DEVICES"] = os.environ["CUDA_VISIBLE_DEVICES"] = ""       # never touch the GPU
os.environ.setdefault("HTR_THREADS", "3")
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "..", "src")
sys.path.insert(0, SRC)
import numpy as np  # noqa: E402
import torch  # noqa: E402

import autoalign as E  # noqa: E402
from htr.charset import set_units, vocab_size  # noqa: E402
from htr.model import CONFIGS, MaskedGroupNorm, build_model  # noqa: E402
from htr.train import compute_loss  # noqa: E402

CKPT = "/project/models/f2_joint_r2_s1/best.pt"
REF = "/project/data/agents/model/ref/f2_joint_r2_s1.npz"      # logits of the code before the options were added
OPTS = {
    "masked": dict(norm="masked"),
    "kernel": dict(norm="masked", kernel=15),
    "inter": dict(norm="masked", inter="1,2"),
    "shortcut": dict(norm="masked", shortcut=0.1),
    "selfcond": dict(norm="masked", inter="1,2", self_cond=True),
    "sdepth": dict(norm="masked", sdepth=0.2),
    "spanmask": dict(norm="masked", mask_ratio=0.15),
    "smooth": dict(norm="masked", ctc_smooth=0.002),
    "cr": dict(norm="masked", cr=0.2, mask_ratio=0.15),
    "all": dict(norm="masked", kernel=15, inter="1,2", self_cond=True, sdepth=0.1, mask_ratio=0.1, ctc_smooth=0.001, cr=0.2, shortcut=0.1),
    "all_group": dict(norm="group", inter="1,2", self_cond=True, sdepth=0.1, mask_ratio=0.1, cr=0.2),
}


def fake_lines(widths, seed=0):
    """Line-like images: sparse strokes, zero padding to the widest."""
    r = np.random.RandomState(seed)
    X = torch.zeros(len(widths), 1, 96, (max(widths) + 15) // 16 * 16)
    for k, w in enumerate(widths):
        for _ in range(w // 12):
            x, y = r.randint(0, w - 8), r.randint(20, 76)
            for t in range(r.randint(8, 40)):
                xx, yy = x + int(t * r.uniform(-.1, .6)), y + int(t * r.uniform(-.6, .6))
                if 0 <= xx < w - 1 and 0 <= yy < 95:
                    X[k, 0, yy:yy + 2, xx:xx + 2] = r.uniform(.5, 1)
    return X, torch.tensor(widths)


def small(**o):
    a = dict(width=16, rnn=64, layers=3, drop=0.0, hstride=2, heads=4)
    a.update(o)
    return a


def test_old_checkpoint_same_outputs():
    m = E.load_model(CKPT, "cpu")
    assert not m.masked and not m.inter and m.cond is None
    X, xl = fake_lines([700, 431])
    with torch.no_grad():
        lg = m(X, xl)
    assert np.abs(lg.numpy() - np.load(REF)["logits"]).max() < 1e-3


def test_masked_norm_equals_groupnorm_without_padding():
    torch.manual_seed(0)
    x = torch.randn(3, 16, 6, 50) * 3 + 1
    g, m = torch.nn.GroupNorm(8, 16), MaskedGroupNorm(8, 16)
    with torch.no_grad():
        g.weight.uniform_(.5, 2); g.bias.uniform_(-1, 1)
    m.load_state_dict(g.state_dict())
    assert torch.allclose(m(x), g(x), atol=1e-5) and torch.allclose(m(x[:, :, 0]), g(x[:, :, 0]), atol=1e-5)
    lens = torch.tensor([50, 31, 7])
    y = m(x, (torch.arange(50)[None] < lens[:, None]).float())
    for k, n in enumerate(lens.tolist()):
        assert torch.allclose(y[k:k + 1, ..., :n], g(x[k:k + 1, ..., :n]), atol=1e-5)
        assert (y[k, ..., n:] == 0).all()


def _pad_diff(m, widths=(333, 700, 64, 431)):
    """Largest change of a line's logits between: alone, batched with others, batched and 320 more blank columns."""
    X, xl = fake_lines(list(widths))
    worst = 0.0
    with torch.no_grad():
        both = m(X, xl)
        more = m(torch.nn.functional.pad(X, (0, 320)), xl)
        for k, w in enumerate(widths):
            n = int(m.out_len(w))
            one = m(X[k:k + 1, ..., :w], xl[k:k + 1])[0, :n]                 # no padding at all
            worst = max(worst, float((one - both[k, :n]).abs().max()), float((one - more[k, :n]).abs().max()))
    return worst


def test_padding_independence():
    torch.manual_seed(0)
    set_units(None)
    for a in (small(norm="masked"), small(norm="masked", hstride=4), small(norm="masked", inter="1,2", self_cond=True, kernel=15)):
        m = build_model(vocab_size(), a).eval()
        if m.cond is not None:
            torch.nn.init.normal_(m.cond.weight)
        d = _pad_diff(m)
        assert d < 1e-3, d
    old = _pad_diff(build_model(vocab_size(), small()).eval())
    assert old > 1e-2, old                       # the test does see the fault of the old normalisation


def test_padding_independence_trained_weights():
    """The weights of the production checkpoint in the masked model (same parameter names)."""
    ck = torch.load(CKPT, map_location="cpu")
    m = build_model(vocab_size(), dict(ck["args"], norm="masked")).eval()
    m.load_state_dict(ck["model"])
    d = _pad_diff(m)
    assert d < 5e-3, d


def test_each_option_trains():
    set_units(None)
    X, xl = fake_lines([200, 160, 120, 180])
    yl = torch.tensor([6, 5, 3, 5])
    for name, o in OPTS.items():
        torch.manual_seed(0)
        a = small(**o)
        args = Namespace(**{**dict(inter=None, inter_w=0.3, cr=0.0, ctc_smooth=0.0, shortcut=0.0), **a})
        m = build_model(vocab_size(), a).train()
        Y = torch.randint(1, vocab_size(), (int(yl.sum()),))
        opt = torch.optim.AdamW(m.parameters(), lr=3e-3)
        ls = []
        for _ in range(12):
            loss, ctc = compute_loss(m, X, xl, Y, yl, args)
            opt.zero_grad(); loss.backward()
            for n, p in m.named_parameters():
                assert p.grad is not None and torch.isfinite(p.grad).all(), (name, n)
            torch.nn.utils.clip_grad_norm_(m.parameters(), 5.0)
            opt.step(); ls.append((loss.item(), ctc.item()))
        assert np.isfinite(ls).all() and ls[-1][0] < 0.6 * ls[0][0] and ls[-1][1] < 0.6 * ls[0][1], (name, ls)


def test_bf16_autocast():
    set_units(None)
    X, xl = fake_lines([200, 160])
    m = build_model(vocab_size(), small(**OPTS["all"])).train()
    with torch.autocast("cpu", dtype=torch.bfloat16):
        lg, mid = m(X, xl, with_inter=True)
    (lg.float().pow(2).mean() + sum(z.float().pow(2).mean() for z in mid)).backward()
    assert len(mid) == 3 and all(torch.isfinite(p.grad).all() for p in m.parameters())


def test_checkpoint_roundtrip_and_line_logprobs():
    import cv2
    set_units(None)
    tmp = tempfile.mkdtemp()
    try:
        X, xl = fake_lines([333, 700])
        paths = []
        for k in range(2):
            paths.append(f"{tmp}/{k}.png")
            cv2.imwrite(paths[-1], (X[k, 0, :, : xl[k]].numpy() * 255).astype(np.uint8))
        for name, o in OPTS.items():
            a = small(**o)
            m = build_model(vocab_size(), a).eval()
            torch.save(dict(model=m.state_dict(), args=a, units=None, signs=False), f"{tmp}/m.pt")
            m2 = E.load_model(f"{tmp}/m.pt", "cpu")
            with torch.no_grad():
                assert torch.equal(m(X, xl), m2(X, xl)), name
            if a["norm"] == "masked":
                p, q = E.line_logprobs(m2, paths), E.line_logprobs(m2, paths, bs=2, pad=320)
                assert all(torch.allclose(u, v, atol=1e-3) for u, v in zip(p, q)), name
    finally:
        shutil.rmtree(tmp)


def test_configs():
    n = {k: sum(p.numel() for p in build_model(61, dict(c, drop=0.1, hstride=2)).parameters()) / 1e6 for k, c in CONFIGS.items()}
    assert abs(n["base"] - 9.96) < .1 and 18 < n["m20"] < 23 and 28 < n["m30"] < 31 and 32 < n["m35"] < 38, n


def test_train_script():
    """train.py end to end: a run with the options, warm start from the old checkpoint, checkpoint -> load_model."""
    out = "/project/models/_test_model_opts_%d" % os.getpid()      # several people may run the tests at once
    shutil.rmtree(out, ignore_errors=True)
    try:
        env = dict(os.environ, OMP_NUM_THREADS="1", HTR_THREADS="1", OPENCV_FOR_THREADS_NUM="1")
        cmd = [sys.executable, os.path.join(SRC, "htr", "train.py"), "--out", out, "--epochs", "1", "--steps-per-epoch", "3",
               "--bs", "2", "--device", "cpu", "--workers", "1", "--ema", "0.99", "--lr", "1e-4", "--drop", "0.1", "--init", CKPT,
               "--norm", "masked", "--inter", "2,4", "--self-cond", "--sdepth", "0.1", "--mask-ratio", "0.1", "--cr", "0.2", "--shortcut", "0.1"]
        r = subprocess.run(cmd, cwd="/project", env=env, capture_output=True, text=True, timeout=1500)
        assert r.returncode == 0, r.stderr[-3000:]
        rec = json.loads(open(f"{out}/log.jsonl").read().splitlines()[-1])
        assert np.isfinite(rec["loss"]) and rec["dev_cer"] < 0.4, rec       # still the trained model after 3 small steps
        m = E.load_model(f"{out}/last.pt", "cpu")
        assert m.masked and m.inter == (2, 4) and m.cond is not None and m.mask_ratio == 0.1
        print("     train.py:", rec)
    finally:
        shutil.rmtree(out, ignore_errors=True)
