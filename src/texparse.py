"""Parse the expert working transcription (PB-MathLog27-30.tex) of the
1929/30 lecture into per-page token streams.

Token kinds
  w    a German word (longhand expansion of one or more shorthand outlines)
  p    punctuation
  m    a mathematical formula span (kept as raw LaTeX; one token per $...$ span)
  gap  the transcriber's "TBC" / "-formulas" markers: material present on the
       page that is NOT in the transcription
Flags
  unc        transcriber marked the reading as uncertain ("Wort?")
  cancelled  struck out in the manuscript (from "\\edl cancelled: ...\\edr")
  emph       underlined in the manuscript ({\\it ...} / \\underline{...})
  ed         editorial supplement, i.e. NOT written by Bernays (dropped from
             alignment targets but kept for the reading text)

The transcription is a working document, not a diplomatic one, so this parser
is tolerant: unknown LaTeX layout commands are stripped.
"""
from __future__ import annotations

import json
import re
import sys

START_MARK = r"\section*{Mathematische Logik 1929/30}"
END_MARK = "References"

PAGE_RE = re.compile(r"^\s*(?:\\npar\s*)?(?:\\hfill\s*)?\(?\s*(\d{1,3})\s*\.?\s*\)?\.?\s*$")


PAGE_RE2 = re.compile(r"^\s*(?:\\npar\s*)?(?:\\hfill\s*)?\(?\s*(\d{2,3})\s*\.\)?(?=\s|\\)(.*)$")
PAGE_NOTES: dict = {}       # page -> transcriber's remark on the page marker line ("unsharp", "blurred")


def strip_balanced(s: str, cmd: str, keep=None):
    """Remove (or transform) every \\cmd{...} with balanced braces."""
    out, i, found = [], 0, []
    key = "\\" + cmd + "{"
    while True:
        j = s.find(key, i)
        if j < 0:
            out.append(s[i:])
            break
        out.append(s[i:j])
        k = j + len(key)
        depth = 1
        while k < len(s) and depth:
            if s[k] == "{":
                depth += 1
            elif s[k] == "}":
                depth -= 1
            k += 1
        inner = s[j + len(key):k - 1]
        found.append(inner)
        out.append(keep(inner) if keep else " ")
        i = k
    return "".join(out), found


_DE = set("der die das von zur zum mit des und den dem eine einer ist nicht für auf wird".split())
_EN = set("the is of an at with looks and that are each by professor author meant like added points text error".split())


def footnotes(txt: str):
    """Footnotes of a block: [dict(at, t, ms)].  `at` = number of tokens that precede
    the footnote mark; `ms` = the footnote is Bernays's own text (a German footnote
    without editorial brackets), as opposed to a remark of the transcriber."""
    out, i, key = [], 0, "\\footnote{"
    while True:
        j = txt.find(key, i)
        if j < 0:
            break
        k, depth = j + len(key), 1
        while k < len(txt) and depth:
            depth += {"{": 1, "}": -1}.get(txt[k], 0)
            k += 1
        inner = re.sub(r"^\\\s+", "", txt[j + len(key):k - 1].strip())
        words = re.findall(r"[A-Za-zÄÖÜäöüß]+", MATH_RE.sub(" ", inner).lower())
        ms = "\\edl" not in inner and sum(w in _DE for w in words) > sum(w in _EN for w in words)
        out.append(dict(at=len(tokenize_block(txt[:j])), t=inner, ms=ms))
        i = k
    return out


def split_pages(lines: list[str]):
    """Yield (page_numbers, text).  A block may cover several manuscript pages
    when the transcriber did not write a marker for every page."""
    blocks, cur, cur_pg, last = [], [], None, 0
    for ln in lines:
        # page marker followed by a remark or by text on the same line:
        #   "28.) \edl unsharp\edr", "\hfill (29. \edl unsharp\edr", "58.) blurred", "36.) Ausschaltung ..."
        m2 = PAGE_RE2.match(ln)
        if m2 and int(m2.group(1)) == last + 1 and last >= 9 and not PAGE_RE.match(ln):
            n = int(m2.group(1))
            rest = m2.group(2)
            remark = re.fullmatch(r"\s*(?:\\edl\s*(.*?)\\edr\\?|(blurred|unsharp))\s*", rest)
            if cur_pg is not None:
                blocks.append((cur_pg, "\n".join(cur)))
            cur_pg, cur, last = n, [], n
            if remark:
                PAGE_NOTES[n] = (remark.group(1) or remark.group(2)).strip()
            elif rest.strip():
                cur.append(rest)
            continue
        m = PAGE_RE.match(ln)
        if m:
            n = int(m.group(1))
            # a real page marker continues the page count; list labels "2)" "3)" do not
            is_marker = (last < n <= last + 3) and (("." in ln) or ("hfill" in ln) or n > 9)
            if is_marker:
                if cur_pg is not None:
                    blocks.append((cur_pg, "\n".join(cur)))
                cur_pg, cur, last = n, [], n
                continue
        cur.append(ln)
    if cur_pg is not None:
        blocks.append((cur_pg, "\n".join(cur)))
    out = []
    for i, (pg, txt) in enumerate(blocks):
        nxt = blocks[i + 1][0] if i + 1 < len(blocks) else pg + 1
        out.append((list(range(pg, nxt)), txt))
    return out


LAYOUT = re.compile(
    r"\\(?:npar|Npar|vsk|Vsk|hsk|noindent|noin|hfill|vfill|pagebreak|hrulefill|quad|qquad|small|hind|textstyle)\b"
    r"|\\(?:hskip|vskip)\s*-?\d+(?:\.\d+)?\s*pt"
)

WORD_RE = re.compile(r"[A-Za-zÄÖÜäöüßéèàç]+(?:[-'’][A-Za-zÄÖÜäöüß]+)*\.?|\d+(?:[.,]\d+)*|§|[^\sA-Za-zÄÖÜäöüß\d]")

ABBR = {"zb", "bzw", "dh", "usw", "s", "vgl", "etc", "wh", "pr", "math", "russ", "u", "r", "ev", "evtl",
        "symb", "mathem", "ind", "def", "bsp", "fr", "lukasiew", "nr", "sc", "eg", "th", "bd"}


def tokenize_text(txt: str, flags: dict) -> list[dict]:
    toks = []
    txt = txt.replace("``", " „ ").replace("''", " “ ").replace("\\ss ", "ß").replace("\\ss", "ß")
    txt = txt.replace("\\S", "§").replace("\\,", " ").replace("\\ ", " ").replace("\\-", "").replace("~", " ")
    txt = txt.replace("\\&", "&").replace("\\dots", "…").replace("---", "—").replace("--", "–")
    txt = re.sub(r"\\[A-Za-z]+\*?", " ", txt)
    txt = txt.replace("{", " ").replace("}", " ")
    pos = 0
    for m in WORD_RE.finditer(txt):
        t = m.group(0)
        if t[0].isalpha():
            w = t
            trailing_dot = False
            if w.endswith("."):
                if w[:-1].lower() in ABBR:
                    pass
                else:
                    w, trailing_dot = w[:-1], True
            tok = dict(k="w", t=w, **flags)
            # uncertainty marker: "Wort?" directly attached, followed by lowercase / punctuation
            rest = txt[m.end():m.end() + 3]
            toks.append(tok)
            if trailing_dot:
                toks.append(dict(k="p", t=".", **flags))
        elif t[0].isdigit() or t == "§":
            toks.append(dict(k="w", t=t, **flags))
        else:
            if t == "?" and toks and toks[-1]["k"] == "w" and m.start() > 0 and not txt[m.start() - 1].isspace():
                nxt = txt[m.end():].lstrip()
                attached_more = txt[m.end():m.end() + 1] == "?"
                if attached_more or (nxt[:1] and (nxt[0].islower() or nxt[0] in ",;:)„“") ):
                    toks[-1]["unc"] = True
                    continue
                # sentence-final "?" directly attached: ambiguous; keep as punctuation but note it
                toks.append(dict(k="p", t="?", amb=True, **flags))
                continue
            if t == "?" and toks and toks[-1].get("unc") and not txt[m.start() - 1].isspace():
                continue  # second ? of "??"
            if t in "_^\\":
                continue
            toks.append(dict(k="p", t=t, **flags))
    return toks


MATH_RE = re.compile(r"\$\$(.+?)\$\$|\$(.+?)\$", re.S)


def clean_math(m: str) -> str:
    m = re.sub(r"\\(?:hskip|vskip)\s*-?\d+(?:\.\d+)?\s*pt", " ", m)
    m = re.sub(r"\s+", " ", m).strip()
    return m


def tokenize_block(txt: str) -> list[dict]:
    # footnotes are editorial
    txt, _ = strip_balanced(txt, "footnote")
    txt = re.sub(r"(?m)^%.*$", "", txt)
    txt = re.sub(r"(?<!\\)%.*", "", txt)
    # layout of a heading, not text: without this the word "center" entered the token stream twice per heading
    txt = re.sub(r"\\(?:begin|end)\{center\}", " ", txt)
    # a transcriber's remark on the legibility of the photograph standing alone on a line (p. 59)
    txt = re.sub(r"(?m)^[ \t]*(blurred|unsharp)[ \t]*$", r"\\edl \1\\edr", txt)
    # emphasis: {\it ...} and \underline{...} outside math -> markers
    txt = re.sub(r"\{\\it\s+([^{}]*)\}", lambda m: " \x01" + m.group(1) + "\x02 ", txt)
    toks: list[dict] = []
    # split by editorial brackets first
    parts = re.split(r"(\\edl.*?\\edr)", txt, flags=re.S)
    for part in parts:
        if part.startswith("\\edl"):
            inner = part[4:-4].strip()
            low = inner.lower()
            if low.startswith("cancelled:"):
                toks += _tok_mixed(inner[len("cancelled:"):], dict(cancelled=True))
            elif low.startswith("added:"):
                toks += _tok_mixed(inner[len("added:"):], dict(added=True))
            elif re.match(r"^[a-zäöüß?]{1,12}\??$", inner) and inner.lower() not in ("unsharp", "blurred"):
                # short German supplement by the editor, e.g. \edl hat\edr
                toks += _tok_mixed(inner, dict(ed=True))
            else:
                toks.append(dict(k="note", t=re.sub(r"\s+", " ", inner)))
        else:
            toks += _tok_mixed(part, {})
    return toks


def _tok_mixed(txt: str, flags: dict) -> list[dict]:
    toks = []
    pos = 0
    for m in MATH_RE.finditer(txt):
        toks += _tok_plain(txt[pos:m.start()], flags)
        body = clean_math(m.group(1) or m.group(2))
        # emphasis markers set by tokenize_block must not leak into formulas
        body = re.sub(r" ?\x01", r"{\\it ", body)
        body = re.sub(r"\x02 ?", "}", body)
        core = re.sub(r"\\(?:left|right|begin|end|hskip|vskip|line|array|textstyle)\b\.?(?:\{[^}]*\})?", "", body)
        if body and "\\put" not in body and re.search(r"[A-Za-z0-9<>=+*/|]", core):
            toks.append(dict(k="m", t=body, **flags))
        pos = m.end()
    toks += _tok_plain(txt[pos:], flags)
    return toks


def _tok_plain(txt: str, flags: dict) -> list[dict]:
    toks = []
    # gap markers
    # "YBC" (p. 105) is a typing slip of the source for "TBC"
    pieces = re.split(r"(\b[TY]BC\b|(?<![A-Za-z])['.-]formulas?\b|\x01|\x02)", txt)
    emph = False
    for pc in pieces:
        if pc is None or pc == "":
            continue
        if pc in ("TBC", "YBC"):
            toks.append(dict(k="gap", t="TBC"))
        elif re.fullmatch(r"['.-]formulas?", pc):
            toks.append(dict(k="gap", t="formulas"))
        elif pc == "\x01":
            emph = True
        elif pc == "\x02":
            emph = False
        else:
            pc = LAYOUT.sub(" ", pc)
            pc, und = strip_balanced(pc, "underline", keep=lambda s: " \x03" + s + "\x04 ")
            pc, _ = strip_balanced(pc, "fbox", keep=lambda s: " " + s + " ")
            for sub in re.split(r"(\x03|\x04)", pc):
                if sub == "\x03":
                    emph = True
                elif sub == "\x04":
                    emph = False
                else:
                    f = dict(flags)
                    if emph:
                        f["emph"] = True
                    # runs of dashes used as rules
                    sub = re.sub(r"-{3,}", " ", sub)
                    toks += tokenize_text(sub, f)
    return toks


def parse(path: str):
    src = open(path, encoding="utf-8").read().split("\n")
    a = next(i for i, l in enumerate(src) if l.strip().startswith(START_MARK))
    b = next(i for i, l in enumerate(src) if i > a and l.strip() == END_MARK)
    blocks = split_pages(src[a + 1:b])
    pages = []
    for pgs, txt in blocks:
        toks = tokenize_block(txt)
        par = paragraph_starts(txt, toks)
        fns = footnotes(txt)
        # Bernays's own footnotes are manuscript text: appended to the block (so that
        # the indices of the other tokens do not depend on them), flagged fn
        for f in fns:
            if f["ms"]:
                if par is not None:
                    par.append(len(toks))
                toks += [dict(t, fn=True) for t in tokenize_block(f["t"])]
        pages.append(dict(pages=pgs, tokens=toks, raw=txt, par=par, footnotes=fns,
                          note="; ".join(PAGE_NOTES[p] for p in pgs if p in PAGE_NOTES) or None))
    return pages


def paragraph_starts(txt: str, toks: list[dict]):
    """Token indices at which a new paragraph of the transcription starts (without
    changing the token list, whose indices are used by the line alignments).
    Returns None if the paragraph-wise tokenisation does not reproduce the block's tokens."""
    paras = re.split(r"\n\s*\n|\\[nN]par\b", txt)
    starts, acc = [], []
    for p in paras:
        t = tokenize_block(p)
        if not t:
            continue
        starts.append(len(acc))
        acc += t
    if [(a["k"], a["t"]) for a in acc] == [(a["k"], a["t"]) for a in toks]:
        return starts
    return None


if __name__ == "__main__":
    pages = parse(sys.argv[1])
    out = sys.argv[2] if len(sys.argv) > 2 else None
    tot = dict(w=0, p=0, m=0, gap=0, note=0)
    for pg in pages:
        c = dict(w=0, p=0, m=0, gap=0, note=0)
        for t in pg["tokens"]:
            c[t["k"]] += 1
            tot[t["k"]] += 1
        pg["counts"] = c
    print("blocks", len(pages), "totals", tot)
    multi = [p["pages"] for p in pages if len(p["pages"]) > 1]
    print("multi-page blocks:", multi)
    print("uncertain words:", sum(1 for p in pages for t in p["tokens"] if t.get("unc")),
          "cancelled:", sum(1 for p in pages for t in p["tokens"] if t.get("cancelled")),
          "editorial:", sum(1 for p in pages for t in p["tokens"] if t.get("ed")))
    if out:
        json.dump(pages, open(out, "w"), ensure_ascii=False, indent=0)
