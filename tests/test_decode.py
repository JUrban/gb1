"""Sanity tests for the lexicon/LM decoder on synthetic CTC outputs."""
import math, os, sys
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from htr.charset import STOI, VOCAB  # noqa: E402
from htr.decode import Decoder, Lexicon, confusion  # noqa: E402


class ToyLM:
    def __init__(self, probs):
        self.p = probs

    def logp(self, w, ctx=()):
        return math.log(self.p.get(w, 1e-6))


def synth(text, confuse=None, frames=3, eps=0.02):
    """Frame log-probs spelling `text`; confuse = {position: (other_char, prob)}."""
    rows = []
    for i, c in enumerate(text):
        for f in range(frames):
            r = np.full(VOCAB, eps / VOCAB)
            if f == 0:
                if confuse and i in confuse:
                    oc, pr = confuse[i]
                    r[STOI[oc]] += pr; r[STOI[c]] += 1 - eps - pr
                else:
                    r[STOI[c]] += 1 - eps
            else:
                r[0] += 1 - eps
            rows.append(r / r.sum())
    return np.log(np.array(rows))


def test_exact():
    lex = Lexicon(["die", "formel", "ist", "wahr", "war"])
    lm = ToyLM({"die": 0.2, "formel": 0.2, "ist": 0.2, "wahr": 0.1, "war": 0.05, ".": 0.2, "<unk>": 1e-4})
    dec = Decoder(lm, lex)
    out = dec.decode(synth("die formel ist wahr."))
    assert out[0]["text"] == "die formel ist wahr.", out[0]


def test_lm_resolves_ambiguity():
    # optical evidence slightly prefers "wahx" (not a word); lexicon must pick "wahr" and keep the alternative ranked below
    lex = Lexicon(["die", "formel", "ist", "wahr"])
    lm = ToyLM({"die": 0.2, "formel": 0.2, "ist": 0.2, "wahr": 0.1, ".": 0.2, "<unk>": 1e-4})
    dec = Decoder(lm, lex)
    text = "ist wahx"
    out = dec.decode(synth(text, confuse={7: ("r", 0.45)}))
    assert out[0]["text"] == "ist wahr", out[:3]
    assert any(d["text"] == "ist wahx" for d in out), "optically preferred reading must stay in the n-best"


def test_optical_evidence_wins_when_clear():
    # LM prefers "war" but the optical model is certain about "wahr": context must not override sign evidence
    lex = Lexicon(["wahr", "war", "ist"])
    lm = ToyLM({"war": 0.5, "wahr": 0.001, "ist": 0.2, "<unk>": 1e-4})
    dec = Decoder(lm, lex)
    out = dec.decode(synth("ist wahr"))
    assert out[0]["text"] == "ist wahr", out[:3]


def test_confusion():
    lex = Lexicon(["ist", "wahr", "war"])
    lm = ToyLM({"war": 0.1, "wahr": 0.1, "ist": 0.2, "<unk>": 1e-4})
    dec = Decoder(lm, lex)
    out = dec.decode(synth("ist wahr", confuse={6: ("r", 0.4)}, frames=2))
    cn = confusion(out)
    assert cn[0][0] == "ist" and cn[0][1] > 0.9
    assert cn[1][0] in ("wahr",) and cn[1][1] < 0.999


if __name__ == "__main__":
    for k, v in list(globals().items()):
        if k.startswith("test_"):
            v(); print("ok", k)


def test_ctx_after_known_text():
    lex = Lexicon(["die", "formel", "ist", "wahr"])
    lm = ToyLM({"die": 0.2, "formel": 0.2, "ist": 0.2, "wahr": 0.1, ".": 0.2, "<unk>": 1e-4})
    dec = Decoder(lm, lex)
    assert dec.ctx_after("die formel") == ("die", "formel")
    assert dec.ctx_after("ist wahr.") == ("wahr", ".")
    assert dec.ctx_after("die xyz") == ("die", "<unk>")


def test_forced_alignment_word_spans():
    from htr.forced import word_spans
    lp = synth("die formel ist wahr.")
    spans, score = word_spans(lp, "die formel ist wahr.")
    assert [s["tok"] for s in spans] == ["die", "formel", "ist", "wahr."]
    assert all(a["f1"] <= b["f0"] for a, b in zip(spans, spans[1:]))
