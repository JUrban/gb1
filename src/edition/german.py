"""Render transcription tokens as marked-up German text.

Markup (shared by the German and English layers of the edition):
  $...$          formula (LaTeX, copied from the expert transcription)
  ⟨…⟩            span not transcribed (gap in the expert transcription)
  [Wort?]        doubtful reading (marked "?" by the transcriber, or by this project)
  ~~Wort~~       text struck out in the manuscript
  [Wort]         editorial supplement, not written in the manuscript
  _Wort_         underlined in the manuscript
  {Ed.: ...}     editorial note of the transcriber
  [Fußnote:]     the author's own footnote follows (placed at the end of the page)
"""
from __future__ import annotations

import re


def _wrap(tok):
    t = tok["t"]
    if tok["k"] == "m":
        return f"${t}$"
    if tok["k"] == "gap":
        return "⟨…⟩"
    if tok["k"] == "note":
        return "{Ed.: " + t + "}"
    return t


def render(tokens, idx=None, paragraphs=None, diplomatic=False):
    """tokens: block token list; idx: token indices to render (default all);
    paragraphs: token indices that start a paragraph (-> blank line)."""
    idx = list(range(len(tokens))) if idx is None else list(idx)
    par = set(paragraphs or [])
    out = []          # list of (text, flagkey)
    for i in idx:
        t = tokens[i]
        if i in par and out:
            out.append(("\n\n", None))
        if t.get("fn") and not (i > 0 and tokens[i - 1].get("fn")):
            out.append(("[Fußnote:]", None))      # the author's own footnote
        s = _wrap(t)
        key = None
        if t["k"] in ("w", "p", "m"):
            if t.get("cancelled"):
                key = "c"
            elif t.get("ed"):
                key = "e"
            elif t.get("emph"):
                key = "u"
        if t["k"] == "w" and t.get("unc"):
            s = f"[{s}?]"
        out.append((s, key))
    # merge runs with the same flag
    parts, k = [], 0
    while k < len(out):
        s, key = out[k]
        if key is None:
            parts.append(s); k += 1
            continue
        j = k
        run = []
        while j < len(out) and out[j][1] == key:
            run.append(out[j][0]); j += 1
        txt = _join(run)
        parts.append({"c": f"~~{txt}~~", "e": f"[{txt}]", "u": f"_{txt}_"}[key])
        k = j
    return _join(parts)


def _join(parts):
    s = ""
    for p in parts:
        if p == "\n\n":
            s = s.rstrip() + "\n\n"
            continue
        if not s or s.endswith("\n"):
            s += p
        elif re.match(r"^[,.;:!?)“]", p) and len(p) <= 2:
            s += p
        elif s.endswith(("(", "„")):
            s += p
        else:
            s += " " + p
    return s
