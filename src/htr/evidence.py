"""Optical (sign) evidence for individual words, independent of sentence context.

For a line with a known text (expert transcription) the text is force-aligned
to the recogniser's frames; for every written word the frames of its outline
are then scored against a closed list of candidate words (all word types of
the Bernays transcriptions, the 1927 lecture and the Ruess headwords).  The
result is a posterior over candidates that uses *no language model*:

    support   posterior of the transcribed word
    rank      its rank among the candidates
    alts      best competing candidates

This is the "sign evidence" column of the edition; a reading that only the
language model likes shows up as low support here.
"""
from __future__ import annotations

import json, os, re, sys

import numpy as np
import torch
import torch.nn.functional as F

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from htr.charset import encode, normalize  # noqa: E402
from htr.forced import word_spans  # noqa: E402

ROOT = "/project"
WORD = re.compile(r"[a-zäöü]+")


def candidate_vocab(extra_ruess=True, min_len=1, heldout=()):
    """Closed candidate list: word types (normalised) with a source tag.
    heldout: manuscript pages whose transcription must not contribute (reading held-out pages blind)."""
    voc = {}
    held = set(heldout)
    for ln in open(f"{ROOT}/data/lm/bernays_2930.jsonl", encoding="utf-8"):
        r = json.loads(ln)
        if held & set(r.get("pages", [])):
            continue
        for w in WORD.findall(r["text"]):
            voc.setdefault(w, "bernays")
    for w in WORD.findall(open(f"{ROOT}/data/lm/bernays_1927.txt", encoding="utf-8").read()):
        voc.setdefault(w, "bernays1927")
    if extra_ruess and os.path.exists(f"{ROOT}/data/ruess/pairs.jsonl"):
        for ln in open(f"{ROOT}/data/ruess/pairs.jsonl", encoding="utf-8"):
            r = json.loads(ln)
            if r.get("grade") in ("A", "B") and r.get("word"):
                w = normalize(r["word"])
                if WORD.fullmatch(w):
                    voc.setdefault(w, "ruess")
    return {w: s for w, s in voc.items() if len(w) >= min_len}


class WordScorer:
    def __init__(self, vocab: dict, dev=None):
        self.words = sorted(vocab)
        self.src = vocab
        self.dev = dev or ("cuda" if torch.cuda.is_available() else "cpu")
        self.enc = [encode(w) for w in self.words]
        self.maxlen = max(len(e) for e in self.enc)
        self.index = {w: i for i, w in enumerate(self.words)}

    def _targets(self):
        if getattr(self, "Y", None) is None:
            L = torch.tensor([len(e) for e in self.enc])
            Y = torch.zeros(len(self.enc), self.maxlen, dtype=torch.long)
            for k, e in enumerate(self.enc):
                Y[k, : len(e)] = torch.tensor(e)
            self.Y, self.L = Y.to(self.dev), L.to(self.dev)
        return self.Y, self.L

    @torch.no_grad()
    def score(self, lp: torch.Tensor, lead: str = "", trail: str = "", chunk=8192):
        """lp: (T, V) log-probs of the word's frames (torch, on device).
        Returns CTC log-likelihood of lead+word+trail for every candidate (numpy)."""
        T = lp.shape[0]
        Y0, L0 = self._targets()
        le, tr = encode(lead) if lead else [], encode(trail) if trail else []
        N = Y0.shape[0]
        if le or tr:                       # punctuation written with the word: part of the target
            Y = torch.zeros(N, len(le) + self.maxlen + len(tr), dtype=torch.long, device=self.dev)
            if le:
                Y[:, : len(le)] = torch.tensor(le, device=self.dev)
            Y[:, len(le): len(le) + self.maxlen] = Y0
            rows = torch.arange(N, device=self.dev)
            for j, t in enumerate(tr):
                Y[rows, len(le) + L0 + j] = t
            L = L0 + len(le) + len(tr)
        else:
            Y, L = Y0, L0
        out = np.full(N, -1e9, dtype=np.float64)
        idx = torch.nonzero(L <= T)[:, 0]
        lp = lp.to(self.dev).float()
        for s in range(0, len(idx), chunk):
            ii = idx[s:s + chunk]
            B = len(ii)
            l = F.ctc_loss(lp[:, None, :].expand(T, B, lp.shape[1]), Y[ii], torch.full((B,), T), L[ii],
                           blank=0, reduction="none", zero_infinity=False)
            out[ii.cpu().numpy()] = (-l).double().cpu().numpy()
        return out

    def evidence(self, lp_line: torch.Tensor, text: str, pad=2, topk=5):
        """Per-token evidence for a line with known text. Returns list of dicts."""
        spans, total = word_spans(lp_line.cpu().numpy(), text)
        if spans is None:
            return None
        T = lp_line.shape[0]
        res = []
        for k, sp in enumerate(spans):
            tok = sp["tok"]
            m = re.fullmatch(r"([(„]*)([a-zäöü]+)([.,:;!?)“]*)", tok)
            rec = dict(tok=tok, f0=sp["f0"], f1=sp["f1"])
            if not m:
                rec["kind"] = "other"          # formula, number, punctuation only
                res.append(rec); continue
            lead, word, trail = m.groups()
            # frames of this token: from the end of the previous token's emissions to the start of the next one
            a = spans[k - 1]["f1"] if k > 0 else 0
            b = spans[k + 1]["f0"] if k + 1 < len(spans) else T
            a = max(0, min(sp["f0"], a + (sp["f0"] - a) // 2) - 0)
            b = min(T, max(sp["f1"], sp["f1"] + (b - sp["f1"]) // 2))
            sc = self.score(lp_line[a:b], lead, trail)
            mx = sc.max()
            p = np.exp(sc - mx); p /= p.sum()
            order = np.argsort(-sc)
            i = self.index.get(word)
            rec.update(kind="word", word=word, in_vocab=i is not None,
                       support=float(p[i]) if i is not None else 0.0,
                       rank=int(np.nonzero(order == i)[0][0]) + 1 if i is not None else None,
                       alts=[(self.words[j], float(p[j])) for j in order[:topk]])
            res.append(rec)
        return res
