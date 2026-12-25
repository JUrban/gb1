"""Line recogniser: CNN front-end + Conformer-style encoder + CTC head.

Design notes
* Shorthand packs a whole word into one small outline, so the output frame
  rate must be much higher than in ordinary HTR: one frame per 2 px of a line
  normalised to 96 px height (text scale 30 px).
* No LSTM: on the ROCm/MIOpen stack used here recurrent layers cost 2-10 s per
  step, and MIOpen convolutions need a 20-40 s search for every new input
  shape.  We therefore switch MIOpen off (torch.backends.cudnn.enabled=False;
  the native GPU convolution is shape-agnostic) and use attention + 1-D
  convolutions for the sequence model.
* norm="masked": GroupNorm statistics over the valid columns of each line only, and padding columns
  kept at zero, so that the output of a line does not depend on what it is batched with.  Parameters
  have the same names and shapes as with norm="group"; old checkpoints can be fine-tuned with it.
* All options below default to the model as it was; `build_model` rebuilds one from a checkpoint's args.
"""
import math

import os

import torch
import torch.nn as nn
import torch.nn.functional as F

torch.backends.cudnn.enabled = False
# CPU budget of this project: at most 20 cores in total.  Without a limit PyTorch uses every
# core of the machine for CPU inference (112 here).
torch.set_num_threads(min(torch.get_num_threads(), int(os.environ.get("HTR_THREADS", "8"))))


class MaskedGroupNorm(nn.GroupNorm):
    """GroupNorm of (B, C, [H,] T) over the valid columns; padding columns come out as zero.

    m: (B, T) float mask, 1 = valid; None = everything valid.  Written as x * scale + shift with
    scale and shift from two sums, so that autograd keeps one copy of x, as the built-in layer does."""

    def forward(self, x, m=None):
        with torch.autocast(x.device.type, enabled=False):
            x = x.float()
            B, C = x.shape[:2]
            G = self.num_groups
            per = C // G * (x.shape[2] if x.dim() == 4 else 1)          # values per group and column
            if m is None:
                n = x.new_full((B, 1), float(per * x.shape[-1]))
            else:
                mm = m.float().view(B, *([1] * (x.dim() - 2)), -1)
                x = x * mm
                n = m.float().sum(1, keepdim=True).clamp(min=1.0) * per
            rest = tuple(range(2, x.dim()))
            s1 = x.sum(rest).view(B, G, -1).sum(-1) / n                 # B, G
            s2 = (x * x).sum(rest).view(B, G, -1).sum(-1) / n
            rstd = ((s2 - s1 * s1).clamp(min=0.0) + self.eps).rsqrt()
            k = C // G
            scale = rstd.repeat_interleave(k, 1) * self.weight.float()
            shift = self.bias.float() - s1.repeat_interleave(k, 1) * scale
            shp = (B, C) + (1,) * (x.dim() - 2)
            y = x * scale.view(shp) + shift.view(shp)
            return y if m is None else y * mm


def make_norm(kind, groups, ch):
    return MaskedGroupNorm(groups, ch) if kind == "masked" else nn.GroupNorm(groups, ch)


def col_mask(lens, T, device):
    return (torch.arange(T, device=device)[None, :] < lens.to(device)[:, None]).float()


class Block(nn.Module):
    def __init__(self, cin, cout, stride=(1, 1), drop=0.0, norm="group"):
        super().__init__()
        self.masked = norm == "masked"
        self.c1 = nn.Conv2d(cin, cout, 3, stride, 1, bias=False)
        self.b1 = make_norm(norm, 8, cout)
        self.c2 = nn.Conv2d(cout, cout, 3, 1, 1, bias=False)
        self.b2 = make_norm(norm, 8, cout)
        self.sc = None
        if stride != (1, 1) or cin != cout:
            self.sc = nn.Sequential(nn.Conv2d(cin, cout, 1, stride, bias=False), make_norm(norm, 8, cout))
        self.drop = nn.Dropout2d(drop)

    def forward(self, x, m=None):
        """m: mask of the valid OUTPUT columns (norm="masked" only)."""
        if self.masked:                            # silu(0) = 0: padding stays zero throughout
            y = self.drop(F.silu(self.b1(self.c1(x), m)))
            y = self.b2(self.c2(y), m)
            return F.silu(y + (x if self.sc is None else self.sc[1](self.sc[0](x), m)))
        y = F.silu(self.b1(self.c1(x)))
        y = self.drop(y)
        y = self.b2(self.c2(y))
        return F.silu(y + (x if self.sc is None else self.sc(x)))


def rotary(T: int, dh: int, device, dtype):
    inv = 1.0 / (10000 ** (torch.arange(0, dh, 2, device=device, dtype=torch.float32) / dh))
    ang = torch.arange(T, device=device, dtype=torch.float32)[:, None] * inv[None]
    return ang.cos().to(dtype), ang.sin().to(dtype)


def apply_rot(x, cs):
    c, s = cs
    x1, x2 = x[..., 0::2], x[..., 1::2]
    return torch.stack((x1 * c - x2 * s, x1 * s + x2 * c), -1).flatten(-2)


class Layer(nn.Module):
    def __init__(self, d, heads, drop, kernel=9, norm="group"):
        super().__init__()
        self.masked = norm == "masked"
        self.h = heads
        self.n1 = nn.LayerNorm(d)
        self.qkv = nn.Linear(d, 3 * d)
        self.o = nn.Linear(d, d)
        self.n2 = nn.LayerNorm(d)
        self.pw1 = nn.Conv1d(d, d, 1)
        self.dw = nn.Conv1d(d, d, kernel, padding=kernel // 2, groups=d)
        self.gn = make_norm(norm, 8, d)
        self.pw2 = nn.Conv1d(d, d, 1)
        self.n3 = nn.LayerNorm(d)
        self.ff = nn.Sequential(nn.Linear(d, 4 * d), nn.GELU(), nn.Dropout(drop), nn.Linear(4 * d, d))
        self.drop = nn.Dropout(drop)
        self.p = drop

    def forward(self, x, mask):
        B, T, D = x.shape
        q, k, v = self.qkv(self.n1(x)).view(B, T, 3, self.h, D // self.h).permute(2, 0, 3, 1, 4)
        cs = rotary(T, D // self.h, x.device, x.dtype)
        q, k = apply_rot(q, cs), apply_rot(k, cs)
        am = None if mask is None else mask[:, None, None, :]
        a = F.scaled_dot_product_attention(q, k, v, attn_mask=am, dropout_p=self.p if self.training else 0.0)
        x = x + self.drop(self.o(a.transpose(1, 2).reshape(B, T, D)))
        c = self.n2(x).transpose(1, 2)
        if mask is not None:
            c = c * mask[:, None, :]
        if self.masked:
            c = self.pw1(c)
            if mask is not None:                   # pw1 has a bias: clear the padding again before the wide kernel
                c = c * mask[:, None, :]
            c = self.pw2(F.silu(self.gn(self.dw(c), mask)))
        else:
            c = self.pw2(F.silu(self.gn(self.dw(self.pw1(c)))))
        x = x + self.drop(c.transpose(1, 2))
        return x + self.drop(self.ff(self.n3(x)))


class CRNN(nn.Module):
    """Kept under the old name; the recurrent part is now a Conformer-style encoder."""

    def __init__(self, vocab: int, width: int = 64, rnn: int = 256, layers: int = 6, drop: float = 0.2, hstride: int = 2,
                 heads: int = 4, kernel: int = 9, norm: str = "group", inter=(), self_cond: bool = False,
                 sdepth: float = 0.0, mask_ratio: float = 0.0, mask_span: int = 12, shortcut: bool = False, aux2: int = 0):
        """aux2: encoder layer (1-based, 0 = none) with a SECOND output layer of its own, for a second target (the written
        form of the words, while the top layer keeps the spelling); used in training and for inspection, not by the decoder.
        norm: "group" (old) or "masked" (padding-independent).  inter: encoder layers (1-based) whose output
        also goes through norm + head for an auxiliary CTC loss; self_cond: feed those predictions back into the
        encoder; shortcut: a CTC head of its own on the front end's output (training only).  Training only: sdepth = drop probability of the last layer (linear from the first);
        mask_ratio / mask_span = share of frames replaced by a learned token, in spans of up to mask_span frames."""
        super().__init__()
        if norm not in ("group", "masked"):
            raise ValueError(f"unknown norm {norm!r}")
        inter = tuple(sorted(set(inter)))
        if inter and not (1 <= inter[0] and inter[-1] < layers):
            raise ValueError(f"intermediate layers {inter} must lie between 1 and {layers - 1}")
        if self_cond and not inter:
            raise ValueError("self_cond needs intermediate layers")
        if rnn % heads or (rnn // heads) % 2 or rnn % 8:
            raise ValueError(f"rnn={rnn} must be a multiple of 8 and give an even size per head ({heads} heads)")
        if kernel % 2 == 0:
            raise ValueError("kernel must be odd")
        self.masked = norm == "masked"
        self.inter, self.sdepth, self.mask_ratio, self.mask_span = inter, sdepth, mask_ratio, mask_span
        if not 0 <= aux2 <= layers:
            raise ValueError(f"layer of the second output ({aux2}) must lie between 1 and {layers}")
        self.aux2 = aux2
        w = width
        self.hstride = hstride
        s2 = (2, 2) if hstride == 4 else (2, 1)
        self.stem = nn.Sequential(nn.Conv2d(1, w // 2, 3, 1, 1, bias=False), make_norm(norm, 8, w // 2), nn.SiLU())
        self.cnn = nn.Sequential(
            Block(w // 2, w, (2, 2), drop * 0.25, norm),      # 48 x W/2
            Block(w, w, (1, 1), drop * 0.25, norm),
            Block(w, 2 * w, s2, drop * 0.5, norm),            # 24
            Block(2 * w, 2 * w, (1, 1), drop * 0.5, norm),
            Block(2 * w, 4 * w, (2, 1), drop * 0.5, norm),    # 12
            Block(4 * w, 4 * w, (1, 1), drop * 0.5, norm),
            Block(4 * w, 4 * w, (2, 1), drop * 0.5, norm),    # 6
        )
        self.proj = nn.Linear(4 * w * 6, rnn)
        self.layers = nn.ModuleList([Layer(rnn, heads, drop, kernel, norm) for _ in range(layers)])
        self.norm = nn.LayerNorm(rnn)
        self.drop = nn.Dropout(drop)
        self.head = nn.Linear(rnn, vocab)
        if self_cond:                              # starts at zero: adding it to a trained model changes nothing at first
            self.cond = nn.Linear(vocab, rnn)
            nn.init.zeros_(self.cond.weight); nn.init.zeros_(self.cond.bias)
        else:
            self.cond = None
        self.short = nn.Conv1d(rnn, vocab, 3, padding=1) if shortcut else None
        self.head2 = nn.Linear(rnn, vocab) if aux2 else None
        if mask_ratio > 0:
            self.mask_tok = nn.Parameter(torch.zeros(rnn))

    def out_len(self, w):
        """Number of output frames for input width w (tensor or int)."""
        w = (w + 1) // 2
        if self.hstride == 4:
            w = (w + 1) // 2
        return w

    def frontend(self, x, xl=None):
        if not self.masked:
            return self.cnn(self.stem(x))
        if xl is None:
            xl = torch.full((x.shape[0],), x.shape[3])
        m = col_mask(xl, x.shape[3], x.device)
        x = self.stem[2](self.stem[1](self.stem[0](x), m))
        for blk in self.cnn:
            if blk.c1.stride[1] == 2:
                xl = (xl + 1) // 2
                m = col_mask(xl, (x.shape[3] + 1) // 2, x.device)
            x = blk(x, m)
        return x

    def span_mask(self, lens, T):
        """(B, T) bool: frames hidden in training, about mask_ratio of each line (a little less: spans may overlap)."""
        dev = lens.device
        per = lens.float() * self.mask_ratio / ((1 + self.mask_span) / 2)         # expected number of spans
        N = int(math.ceil(T * self.mask_ratio / ((1 + self.mask_span) / 2))) + 1
        B = lens.shape[0]
        on = torch.arange(N, device=dev)[None] < (per + torch.rand(B, device=dev)).floor()[:, None]
        s = (torch.rand(B, N, device=dev) * lens[:, None]).floor()
        e = s + torch.randint(1, self.mask_span + 1, (B, N), device=dev)
        t = torch.arange(T, device=dev)[None, None]
        return ((t >= s[..., None]) & (t < e[..., None]) & on[..., None]).any(1)

    def features(self, x, xl=None, out=None, out2=None):
        """out: a list that receives the logits of the shortcut (if any) and of the intermediate layers;
        out2: a list that receives the logits of the second output layer (if the model has one)."""
        f = self.frontend(x, xl)                   # B, C, 6, T
        b, c, h, t = f.shape
        f = f.permute(0, 3, 1, 2).reshape(b, t, c * h)
        f = self.drop(self.proj(f))
        mask = None
        if xl is not None:
            T = self.out_len(xl).to(f.device)
            mask = torch.arange(t, device=f.device)[None, :] < T[:, None]
        if self.short is not None and out is not None:
            g = f if mask is None else f * mask[..., None]
            out.append(self.short(g.transpose(1, 2)).transpose(1, 2))
        if self.training and self.mask_ratio > 0:
            lens = torch.full((b,), t, device=f.device) if xl is None else T
            f = torch.where(self.span_mask(lens, t)[..., None], self.mask_tok.to(f.dtype), f)
        for i, lay in enumerate(self.layers, 1):
            if self.training and self.sdepth > 0:  # stochastic depth, one draw per line
                keep = 1.0 - self.sdepth * i / len(self.layers)
                on = (torch.rand(b, 1, 1, device=f.device) < keep).to(f.dtype) / keep
                f = f + on * (lay(f, mask) - f)
            else:
                f = lay(f, mask)
            if i == self.aux2 and out2 is not None:
                out2.append(self.head2(self.drop(self.norm(f))))
            if i in self.inter and (out is not None or self.cond is not None):
                z = self.head(self.drop(self.norm(f)))
                if out is not None:
                    out.append(z)
                if self.cond is not None:
                    f = f + self.cond(z.float().softmax(-1))
        return self.norm(f)

    def forward(self, x, xl=None, with_inter=False, with_aux2=False):
        """B, T, V (logits); with_inter=True: (logits, [logits of the intermediate layers]);
        with_aux2=True: (logits, [logits of the intermediate layers], logits of the second output layer)."""
        if not with_inter and not with_aux2:
            return self.head(self.drop(self.features(x, xl)))
        out, out2 = [], []
        f = self.features(x, xl, out, out2 if with_aux2 else None)
        if with_aux2:
            return self.head(self.drop(f)), out, out2[0]
        return self.head(self.drop(f)), out


# Named sizes for `train.py --config`: the growth goes into the encoder (the front end takes most of the time).
CONFIGS = {
    "base": dict(width=64, rnn=256, layers=6, heads=4),
    "m20": dict(width=64, rnn=384, layers=8, heads=6),
    "m30": dict(width=64, rnn=384, layers=12, heads=6),
    "m35": dict(width=64, rnn=512, layers=8, heads=8),
}


def build_model(vocab, a):
    """Model from the args of a training run or a checkpoint (options missing in old checkpoints = off)."""
    inter = [int(s) for s in (a.get("inter") or "").split(",") if s.strip()]
    return CRNN(vocab, a["width"], a["rnn"], a["layers"], a["drop"], a["hstride"], heads=a.get("heads", 4),
                kernel=a.get("kernel", 9), norm=a.get("norm", "group"), inter=inter, self_cond=a.get("self_cond", False),
                sdepth=a.get("sdepth", 0.0), mask_ratio=a.get("mask_ratio", 0.0), mask_span=a.get("mask_span", 12),
                shortcut=a.get("shortcut", 0.0) > 0, aux2=int(a.get("aux2_layer") or 0))
