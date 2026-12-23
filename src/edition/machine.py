"""Machine readings in the edition: proposals for untranscribed lines, evidence for transcribed ones.

Source: data/readings/pNNN.json (src/htr/read_pages.py) and the calibration of the
confidences on held-out pages (src/htr/calibrate.py -> models/lm/calibration.json).

Confidence classes (calibrated probability that the word is right):

    H >= 0.90   printed plainly
    M >= 0.60   printed plainly, alternatives listed
    L >= 0.30   printed as [Wort?], alternatives listed
    U <  0.30   printed as ⟨Wort?⟩; treated as unread in the running text and never translated

A proposal is a reading of the ink by a recogniser that was trained on the expert
transcription of other lines of this manuscript.  It is never merged into the
expert transcription: block D shows it under the line, block G gives the evidence.
"""
from __future__ import annotations

import json, os, re, sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from alignfmt import ROOT, blocks  # noqa: E402
from htr.calibrate import apply_cal, conf_class, line_words  # noqa: E402

FORMULA = "¤"
PUNCT = ".,:;!?()„“"
_CACHE = {}


def calibration(path=None):
    path = path or f"{ROOT}/models/lm/calibration.json"
    if path not in _CACHE:
        _CACHE[path] = json.load(open(path)) if os.path.exists(path) else dict(method="raw", temperature=1, missing=True)
    return _CACHE[path]


def truecase():
    """lower-case form -> usual written form (German capitalises nouns; the recogniser works in lower case).
    Learnt from the expert transcription and the logic/mathematics articles, sentence-initial words ignored."""
    if "tc" in _CACHE:
        return _CACHE["tc"]
    f = f"{ROOT}/data/lm/truecase.json"
    if os.path.exists(f):
        _CACHE["tc"] = json.load(open(f, encoding="utf-8"))
        return _CACHE["tc"]
    cnt = {}

    def feed(words):
        prev_end = True
        for w in words:
            if re.fullmatch(r"[A-Za-zÄÖÜäöüß-]+", w):
                if not prev_end:
                    cnt.setdefault(w.lower().replace("ß", "ss"), Counter())[w] += 1
                prev_end = False
            else:
                prev_end = w in (".", ":", "!", "?", "„", "(") or not w.strip()
    for b in blocks():
        feed([t["t"] for t in b["tokens"] if t["k"] in ("w", "p")])
    p = f"{ROOT}/data/ext/dewiki/articles.jsonl"
    if os.path.exists(p):
        for ln in open(p, encoding="utf-8"):
            feed(re.findall(r"[A-Za-zÄÖÜäöüß-]+|[^\sA-Za-zÄÖÜäöüß-]", json.loads(ln)["text"]))
    tc = {}
    for low, c in cnt.items():
        form, n = c.most_common(1)[0]
        if form != low and n >= 2:
            tc[low] = form
    json.dump(tc, open(f, "w", encoding="utf-8"), ensure_ascii=False)
    _CACHE["tc"] = tc
    return tc


def cased(tok: str) -> str:
    m = re.fullmatch(r"([(„]*)(.*?)([.,:;!?)“]*)", tok)
    lead, core, trail = m.groups()
    return lead + truecase().get(core, core) + trail


def words_of(line, cal=None):
    """Tokens of the machine reading of a line with calibrated confidence and alternatives."""
    cal = cal or calibration()
    out = []
    for w in line_words(line, cal.get("temperature", 1)):
        p = 1.0 if w["tok"] == FORMULA or not w["tok"].strip(PUNCT) else apply_cal(cal, w)
        out.append(dict(tok=w["tok"], p=p, cls=conf_class(p), alts=[(a, q) for a, q in w["alts"] if a != "∅"],
                        drop=sum(q for a, q in w["alts"] if a == "∅"), support=w["support"], in_vocab=w["in_vocab"]))
    return out


def markup(words) -> str:
    """German text of a proposal with the edition's markup; formulas are shown as ¤ (see block C)."""
    parts = []
    for w in words:
        t = cased(w["tok"])
        if w["tok"] == FORMULA:
            parts.append("¤")
        elif w["cls"] in ("H", "M"):
            parts.append(t)
        elif w["cls"] == "L":
            parts.append(f"[{t}?]")
        else:
            parts.append(f"⟨{t}?⟩")
    return " ".join(parts)


def for_translation(words) -> str:
    """The proposal as it may be translated: words of class U become an unread gap."""
    parts = []
    for w in words:
        t = cased(w["tok"])
        if w["tok"] == FORMULA:
            parts.append("¤")
        elif w["cls"] in ("H", "M"):
            parts.append(t)
        elif w["cls"] == "L":
            parts.append(f"[{t}?]")
        elif not parts or parts[-1] != "⟨…⟩":
            parts.append("⟨…⟩")
    return " ".join(parts)


def alternatives(words, max_alts=3) -> str:
    out = []
    for w in words:
        if w["tok"] == FORMULA or w["cls"] == "H" or not w["tok"].strip(PUNCT):
            continue
        alts = ", ".join(f"{cased(a)} {q:.2f}" for a, q in w["alts"][:max_alts])
        out.append(f"{cased(w['tok'])} {w['p']:.2f}" + (f" (or: {alts})" if alts else ""))
    return "; ".join(out)


def load_page(page: int, sub="readings"):
    p = f"{ROOT}/data/{sub}/p{page:03d}.json"
    if not os.path.exists(p):
        return None
    R = json.load(open(p, encoding="utf-8"))
    return {l["line"]: l for l in R["lines"]}, R.get("model", "")


def proposal(line, cal=None):
    """dict(text, for_mt, alts, classes, mean_p, n_words) for an untranscribed line, or None when
    the reading is empty or consists of formula placeholders only."""
    ws = words_of(line, cal)
    real = [w for w in ws if w["tok"] != FORMULA and w["tok"].strip(PUNCT)]
    if not real:
        return None
    return dict(text=markup(ws), for_mt=for_translation(ws), alts=alternatives(ws), words=ws,
                classes=dict(Counter(w["cls"] for w in real)), mean_p=sum(w["p"] for w in real) / len(real), n_words=len(real))


def transcription_evidence(line):
    """For a transcribed line: the words whose optical support is poor.
    Returns (n_words, n_first, [dict(word, rank, support, better)])."""
    ev = line.get("evidence") or []
    words = [e for e in ev if e.get("kind") == "word"]
    weak = []
    for e in words:
        if not e["in_vocab"]:
            continue
        if e["rank"] is not None and e["rank"] > 3 and e["support"] < 0.05:
            weak.append(dict(word=e["word"], rank=e["rank"], support=e["support"], better=[(a, q) for a, q in e["alts"][:3]]))
    return len(words), sum(1 for e in words if e.get("rank") == 1), weak
