"""CRNN line recogniser with CTC output.

Shorthand packs a whole word into one small outline, so the output frame rate
must be much higher than in ordinary HTR: horizontal stride is 4 px (at 96 px
line height, text scale 30 px), vertical stride 16.
"""
import torch
import torch.nn as nn
import torch.nn.functional as F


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


class CRNN(nn.Module):
    """hstride: horizontal downsampling of the frame sequence (2 or 4)."""

    def __init__(self, vocab: int, width: int = 64, rnn: int = 256, layers: int = 3, drop: float = 0.2, hstride: int = 2):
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
        self.rnn = nn.LSTM(rnn, rnn, num_layers=layers, bidirectional=True, batch_first=True, dropout=drop)
        self.drop = nn.Dropout(drop)
        self.head = nn.Linear(2 * rnn, vocab)

    def out_len(self, w):
        """Number of output frames for input width w (tensor or int)."""
        w = (w + 1) // 2
        if self.hstride == 4:
            w = (w + 1) // 2
        return w

    def features(self, x):
        f = self.cnn(self.stem(x))                 # B, C, 6, T
        b, c, h, t = f.shape
        f = f.permute(0, 3, 1, 2).reshape(b, t, c * h)
        f = self.drop(F.silu(self.proj(f)))
        y, _ = self.rnn(f)
        return y

    def forward(self, x):
        return self.head(self.drop(self.features(x)))   # B, T, V (logits)
