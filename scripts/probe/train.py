"""Small CTC heads on frozen features.
  python train.py --spec JSON      one run;  see runs.py for the list of runs
spec: name fold scheme feat(p1|a1|p1l3) size(0..1) subset seed head(lin|lstm|lstm2) init(cold|warm) steps shuffle aug
Writes runs/<name>.npz: log-probabilities of the held-out scored lines, and runs/<name>.json: spec, readings, loss."""
import argparse, json, os, random, sys, time
sys.path.insert(0, "/project/data/agents/probe")
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from items import bernays, faulhaber, OUT
from schemes import reduce_text
from htr.charset import CHARS, normalize
torch.set_num_threads(1); torch.set_flush_denormal(True)
SYM = CHARS + ["V"]; S2I = {c: i + 1 for i, c in enumerate(SYM)}; NV = len(SYM) + 1
enc = lambda t, s: [S2I[c] for c in reduce_text(t, s)]
dec = lambda ids: "".join(SYM[i - 1] for i in ids)
FE = {}

def feat(job, i, lay="l6"):
    k = (job, i, lay)
    if k not in FE:
        FE[k] = np.load(f"{OUT}/feats/{job}/{i}.npz")[lay]
    return FE[k]

class ConvBlock(nn.Module):
    def __init__(self, d, k, drop):
        super().__init__(); self.n = nn.LayerNorm(d); self.dw = nn.Conv1d(d, d, k, padding=k // 2, groups=d); self.a = nn.Linear(d, 2 * d); self.b = nn.Linear(d, d); self.drop = nn.Dropout(drop)
    def forward(self, x):
        y = self.dw(self.n(x).transpose(1, 2)).transpose(1, 2)
        return x + self.drop(self.b(F.glu(self.a(y), -1)))

class Top(nn.Module):
    """the recogniser's own encoder layers 4-6 (input: layer 3), trainable, starting from its weights; new output layer"""
    def __init__(self):
        super().__init__()
        from autoalign import load_model
        m = load_model("/project/models/p1_fh_r6z_s1/last.pt", "cpu")
        self.layers, self.norm, self.drop = m.layers[3:], m.norm, nn.Dropout(0.1)
        self.o = nn.Linear(256, NV); nn.init.zeros_(self.o.weight)
        with torch.no_grad():                              # spelling symbols start from the trained output layer
            self.o.weight[:m.head.weight.shape[0]] = m.head.weight; self.o.bias[:m.head.bias.shape[0]] = m.head.bias
            v = [S2I[c] for c in "aeiou"]; self.o.weight[-1] = m.head.weight[v].mean(0); self.o.bias[-1] = m.head.bias[v].mean()
    def forward(self, x, l=None):
        T = x.shape[1]; mask = None if l is None else torch.arange(T)[None] < l[:, None]
        for y in self.layers: x = y(x, mask)
        return self.o(self.drop(self.norm(x)))

def make(kind):
    return Top() if kind == "top" else Head(kind)

class Head(nn.Module):
    def __init__(self, kind, d=256, h=128, drop=0.3):
        super().__init__()
        self.kind = kind; self.n = nn.LayerNorm(d); self.drop = nn.Dropout(drop)
        if kind == "lin":
            self.o = nn.Linear(d, NV)
        elif kind == "conv":
            self.i = nn.Linear(2 * d, 192); self.r = nn.Sequential(*[ConvBlock(192, 9, 0.2) for _ in range(4)]); self.o = nn.Linear(192, 2 * NV)     # works on pairs of frames, answers at the full rate
        else:
            self.r = nn.LSTM(d, h, num_layers=int(kind[4:] or 1), bidirectional=True, batch_first=True, dropout=0.0 if kind == "lstm" else drop)
            self.o = nn.Linear(2 * h, NV)
        with torch.no_grad():
            self.o.bias[0] = 2.0
            if kind == 'conv': self.o.bias[NV] = 2.0
    def forward(self, x, l=None):
        x = self.n(x)
        if self.kind == "conv":
            B, T, C = x.shape; x = F.pad(x, (0, 0, 0, T % 2)).reshape(B, -1, 2 * C)
            return self.o(self.r(self.i(x))).reshape(B, -1, NV)[:, :T]
        if self.kind != "lin":
            x = self.drop(self.r(x)[0])
        return self.o(x)

def batches(lens, bs, rng):
    while True:
        ix = list(range(len(lens))); rng.shuffle(ix)
        B = []
        for a in range(0, len(ix), bs * 8):
            c = sorted(ix[a:a + bs * 8], key=lambda i: lens[i]); B += [c[j:j + bs] for j in range(0, len(c), bs)]
        rng.shuffle(B)
        yield from B

def train(model, X, Y, steps, lr, seed, bs=16):
    """X: per line a list of feature versions (one drawn at random each time); time masking; one-cycle AdamW; average of the last quarter's weights."""
    rng = random.Random(seed); npr = np.random.RandomState(seed)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)
    sch = torch.optim.lr_scheduler.OneCycleLR(opt, lr, total_steps=steps, pct_start=0.15)
    it = batches([len(x[0]) for x in X], bs, rng); model.train(); hist = []; avg = None; na = 0
    for st in range(steps):
        b = next(it); xs = [rng.choice(X[i]) for i in b]
        L = [len(x) for x in xs]; T = max(L); A = np.zeros((len(b), T, xs[0].shape[1]), np.float32)
        for k, x in enumerate(xs):
            A[k, :len(x)] = x
            for _ in range(max(1, len(x) // 100)):
                a = npr.randint(0, len(x)); A[k, a:a + npr.randint(2, 9)] = 0
        lp = F.log_softmax(model(torch.from_numpy(A), torch.tensor(L)), -1).transpose(0, 1)
        y = [Y[i] for i in b]
        loss = F.ctc_loss(lp, torch.tensor(sum(y, [])), torch.tensor(L), torch.tensor([len(q) for q in y]), zero_infinity=True)
        opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(model.parameters(), 2.0); opt.step(); sch.step(); hist.append(loss.item())
        if st >= steps * 3 // 4:
            na += 1; sd = model.state_dict()
            avg = {k: v.clone() for k, v in sd.items()} if avg is None else {k: avg[k] + (sd[k] - avg[k]) / na for k in avg}
    if avg:
        model.load_state_dict(avg)
    model.eval(); return hist

def logprobs(model, x):
    with torch.no_grad():
        return F.log_softmax(model(torch.from_numpy(x.astype(np.float32))[None])[0], -1).numpy()

def greedy(lp):
    a = lp.argmax(-1); return " ".join(dec([int(k) for j, k in enumerate(a) if k and (j == 0 or a[j - 1] != k)]).split())

def feats_of(job):
    return dict(p1=("p1", "l6"), p1l3=("p1", "l3"))[job] if job != "a1" else None

def warm_path(scheme, job, head):
    return f"{OUT}/warm/{scheme}_{job}_{head}.pt"

def warm(scheme, job, head, steps=1500, lr=2e-3):
    """head trained on the second hand (Faulhaber) with this scheme"""
    lay = "l3" if job == "p1l3" else "l6"
    I = faulhaber(); n = 2000
    torch.manual_seed(0); m = make(head)
    t = time.time(); h = train(m, [[feat("fh", i, lay)] for i in range(n)], [enc(normalize(I[i]["text"]), scheme) for i in range(n)], steps, lr, 0)
    import editdistance
    e = c = 0
    for i in range(n, n + 200):
        r = reduce_text(normalize(I[i]["text"]), scheme); g = greedy(logprobs(m, feat("fh", i, lay))); e += editdistance.eval(g, r); c += len(r)
    os.makedirs(f"{OUT}/warm", exist_ok=True); torch.save(m.state_dict(), warm_path(scheme, job, head))
    print("warm", scheme, job, head, "loss", round(np.mean(h[-50:]), 3), "symbol error on 200 other lines of the second hand", round(e / c, 4), round(time.time() - t), "s", flush=True)

def subset(items, fold, size, sub):
    ix = [i for i, t in enumerate(items) if t["fold"] != fold]
    random.Random(1000 * fold + sub).shuffle(ix)
    return ix[:round(size * len(ix))]

STEPS = {0.1: 400, 0.25: 600, 0.5: 1000, 1.0: 2000}    # chosen on fold 0, r0 and r2 alike (pilot2.py)

def run(s):
    f = f"{OUT}/runs/{s['name']}"
    if os.path.exists(f + ".json"):
        return
    I = bernays(); k = s["fold"]; job = s["feat"]; lay = "l3" if job == "p1l3" else "l6"
    src = f"a1_f{k}" if job == "a1" else "p1"
    ix = subset(I, k, s["size"], s["subset"]); assert all(I[i]["fold"] != k for i in ix)
    aug = ["aug1"] if s.get("aug") and job != "a1" else []
    torch.manual_seed(s["seed"]); m = make(s["head"]); hist = []; t = time.time()
    if s["init"] == "warm":
        m.load_state_dict(torch.load(warm_path(s["scheme"], "p1" if job == "a1" else job, s["head"])))     # a1 was fine-tuned from p1: same starting head
    if ix:
        Y = [enc(I[i]["text"], s["scheme"]) for i in ix]
        if s.get("shuffle"):
            random.Random(5).shuffle(Y)          # every line gets the transcription of another line
        hist = train(m, [[feat(src, i, lay)] + [feat(a, i, lay) for a in aug] for i in ix], Y, s.get("steps") or STEPS[s["size"]], s.get("lr", 3e-3), s["seed"])
    m.eval()
    te = [i for i, x in enumerate(I) if x["fold"] == k and not x["approx"]]
    LP = {i: logprobs(m, feat(src, i, lay)) for i in te}
    os.makedirs(f"{OUT}/runs", exist_ok=True)
    np.savez(f + ".npz", **{str(i): v.astype(np.float16) for i, v in LP.items()})
    json.dump(dict(s, train_items=ix, loss=float(np.mean(hist[-50:])) if hist else None, sec=round(time.time() - t),
                   read={str(i): greedy(v) for i, v in LP.items()}), open(f + ".json", "w"), ensure_ascii=False)
    print(s["name"], "loss", hist and round(np.mean(hist[-50:]), 3), round(time.time() - t), "s", flush=True)
