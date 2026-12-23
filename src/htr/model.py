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


class Block(nn.Module):
    def __init__(self, cin, cout, stride=(1, 1), drop=0.0):
        super().__init__()
        self.c1 = nn.Conv2d(cin, cout, 3, stride, 1, bias=False)
        self.b1 = nn.GroupNorm(8, cout)
        self.c2 = nn.Conv2d(cout, cout, 3, 1, 1, bias=False)
        self.b2 = nn.GroupNorm(8, cout)
        self.sc = None
        if stride != (1, 1) or cin != cout:
            self.sc = nn.Sequential(nn.Conv2d(cin, cout, 1, stride, bias=False), nn.GroupNorm(8, cout))
        self.drop = nn.Dropout2d(drop)

    def forward(self, x):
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
    def __init__(self, d, heads, drop, kernel=9):
        super().__init__()
        self.h = heads
        self.n1 = nn.LayerNorm(d)
        self.qkv = nn.Linear(d, 3 * d)
        self.o = nn.Linear(d, d)
        self.n2 = nn.LayerNorm(d)
        self.pw1 = nn.Conv1d(d, d, 1)
        self.dw = nn.Conv1d(d, d, kernel, padding=kernel // 2, groups=d)
        self.gn = nn.GroupNorm(8, d)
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
        c = self.pw2(F.silu(self.gn(self.dw(self.pw1(c)))))
        x = x + self.drop(c.transpose(1, 2))
        return x + self.drop(self.ff(self.n3(x)))


class CRNN(nn.Module):
    """Kept under the old name; the recurrent part is now a Conformer-style encoder."""

    def __init__(self, vocab: int, width: int = 64, rnn: int = 256, layers: int = 6, drop: float = 0.2, hstride: int = 2,
                 heads: int = 4):
        super().__init__()
        w = width
        self.hstride = hstride
        s2 = (2, 2) if hstride == 4 else (2, 1)
        self.stem = nn.Sequential(nn.Conv2d(1, w // 2, 3, 1, 1, bias=False), nn.GroupNorm(8, w // 2), nn.SiLU())
        self.cnn = nn.Sequential(
            Block(w // 2, w, (2, 2), drop * 0.25),      # 48 x W/2
            Block(w, w, (1, 1), drop * 0.25),
            Block(w, 2 * w, s2, drop * 0.5),            # 24
            Block(2 * w, 2 * w, (1, 1), drop * 0.5),
            Block(2 * w, 4 * w, (2, 1), drop * 0.5),    # 12
            Block(4 * w, 4 * w, (1, 1), drop * 0.5),
            Block(4 * w, 4 * w, (2, 1), drop * 0.5),    # 6
        )
        self.proj = nn.Linear(4 * w * 6, rnn)
        self.layers = nn.ModuleList([Layer(rnn, heads, drop) for _ in range(layers)])
        self.norm = nn.LayerNorm(rnn)
        self.drop = nn.Dropout(drop)
        self.head = nn.Linear(rnn, vocab)

    def out_len(self, w):
        """Number of output frames for input width w (tensor or int)."""
        w = (w + 1) // 2
        if self.hstride == 4:
            w = (w + 1) // 2
        return w

    def features(self, x, xl=None):
        f = self.cnn(self.stem(x))                 # B, C, 6, T
        b, c, h, t = f.shape
        f = f.permute(0, 3, 1, 2).reshape(b, t, c * h)
        f = self.drop(self.proj(f))
        mask = None
        if xl is not None:
            T = self.out_len(xl).to(f.device)
            mask = torch.arange(t, device=f.device)[None, :] < T[:, None]
        for lay in self.layers:
            f = lay(f, mask)
        return self.norm(f)

    def forward(self, x, xl=None):
        return self.head(self.drop(self.features(x, xl)))   # B, T, V (logits)
