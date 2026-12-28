"""Formulas as symbol lists, so that two ways of typing the same formula compare equal and nothing else does.

    fnorm(tex) -> list of symbols        dist(a, b) -> edit distance between two symbol lists

Used to compare a formula read from a photograph with the formula of a transcription (scripts/ms1927/collate.py).
Unified: spacing commands, \\cdot and \\times, the ways of writing dots, arrows, primes, Fraktur letters, bars,
"and" / "or" / "not" signs.  Kept: every letter, digit, bracket, index and exponent sign, and **grouping braces
around more than one symbol** (a bar or an exponent over "A or B" is not the same formula as one over "A").
Punctuation between formulas (, . ; :) belongs to the sentence and is dropped.

    macros_of(tex_source) -> {name: body}      expand(tex, macros) -> tex

A transcription types formulas with its own shorthand (`\\frA` for a German capital A, `\\seq` for the arrow of a
sequent, `\\geqs` ...).  `macros_of` reads the commands without arguments that the file defines before
`\\begin{document}`, `expand` writes them out, so that a formula of the key is compared as what it prints.

    plain_letters(symbols) -> symbols           the same formula with every letter in the plain alphabet

Which alphabet a capital stands in (plain, German, script) is a choice of the person typing as much as of the
writer; a count "right but for the alphabet of a letter" is given beside the strict one."""
import os, re

SYN = [(r"\\(?:hskip|vskip)\s*-?\d+(?:\.\d+)?\s*pt", " "), (r"\\(?:textstyle|displaystyle|left|right|quad|qquad)(?![a-zA-Z])", " "), (r"\\[,;!:>]", " "), (r"\\ ", " "), (r"~", " "),
       # a letter command takes its letter with its own braces or bare; a brace that closes an outer group (a bar over a bare letter) is not its
       # (a command is its whole name: `\mathfrak{Abc}` is three German letters, not `\mathfr` with the letter a; a group of
       #  anything but letters stays as it was typed, the command and its braces, and compares equal only to itself)
       (r"\\(mathfrak|frak|mathfr|mathcal|mathscr|cal)(?![a-zA-Z])\s*\{((?:\s*[A-Za-z]){2,})\s*\}", lambda m: " " + " ".join(LETTER[m.group(1)] + c for c in m.group(2).split() for c in c) + " "),
       (r"\\(?:mathfrak|frak|mathfr)(?![a-zA-Z])\s*(?:\{\s*([A-Za-z])\s*\}|([A-Za-z]))", lambda m: f" FR{m.group(1) or m.group(2)} "),
       (r"\\(?:mathcal|mathscr|cal)(?![a-zA-Z])\s*(?:\{\s*([A-Za-z])\s*\}|([A-Za-z]))", lambda m: f" SC{m.group(1) or m.group(2)} "), (r"\\(?:mathrm|mathit|text|mbox|rm|it)\b", " "),
       (r"\\(?:cdot|times)(?![a-zA-Z])", " · "), (r"\\(?:ldots|cdots|dots)(?![a-zA-Z])|\.\.\.|…", " … "), (r"\\(?:to|rightarrow|longrightarrow|Rightarrow)(?![a-zA-Z])|→", " → "),
       (r"\\supset(?![a-zA-Z])", " ⊃ "), (r"\\(?:vee|lor)(?![a-zA-Z])|∨", " ∨ "), (r"\\(?:wedge|land)(?![a-zA-Z])|\\&|∧", " & "),
       (r"\\(?:neq|ne)(?![a-zA-Z])|\\not\s*=|≠", " ≠ "), (r"\\(?:leq|le)(?![a-zA-Z])|≤", " ≤ "), (r"\\(?:geq|ge)(?![a-zA-Z])|≥", " ≥ "),
       (r"\\(?:overline|bar)(?![a-zA-Z])", " ‾ "), (r"\^\s*\{?\s*\\prime\s*\}?|′", "'"), (r"\\(?:sim|neg|lnot)(?![a-zA-Z])|¬", " ¬ "), (r"\\equiv(?![a-zA-Z])", " ≡ "),
       (r"\\varepsilon(?![a-zA-Z])", r"\\epsilon"), (r"\\varphi(?![a-zA-Z])", r"\\phi"), (r"\\lt(?![a-zA-Z])", "<"), (r"\\gt(?![a-zA-Z])", ">"), (r"\\in(?![a-zA-Z])", " ∈ "),
       (r"\\(?:scriptsize|scriptstyle|small|footnotesize|normalsize)(?![a-zA-Z])", " "), (r"\\geqslant(?![a-zA-Z])", " ≥ "), (r"\\leqslant(?![a-zA-Z])", " ≤ "),
       (r"\\(?:vert|mid)(?![a-zA-Z])", " | "), (r"\\gets(?![a-zA-Z])", r" \\leftarrow "), (r"\\(?:lbrace|\{)", " ⦃ "), (r"\\(?:rbrace|\})", " ⦄ ")]
STYLES = ("\\mathcal", "\\mathscr", "\\cal", "\\mathbf", "\\bf", "\\mathsf", "\\mathbb", "\\boldsymbol")
LETTER = {"mathfrak": "FR", "frak": "FR", "mathfr": "FR", "mathcal": "SC", "mathscr": "SC", "cal": "SC"}
GROUP = re.compile(r"\\(mathfrak|frak|mathfr|mathcal|mathscr|cal)(?![a-zA-Z])\s*\{((?:\s*[A-Za-z]){2,})\s*\}")     # one command over two or more letters
# as until 28 Dec 2026 (GB_STYLE_GROUPS=0): a letter command over a group of letters was taken apart into `\mathfr`, the letter a, a k
# and the group in braces, so that two typings of the same German name counted as different signs (the other worker's note 117)
_FR = lambda m: f" FR{m.group(1) or m.group(2)} "                     # noqa: E731
_SC = lambda m: f" SC{m.group(1) or m.group(2)} "                     # noqa: E731
_OLD = [x for x in SYN if x[0] != GROUP.pattern]
_OLD = [(r"\\(?:mathfrak|frak|mathfr)\s*(?:\{\s*([A-Za-z])\s*\}|([A-Za-z]))", _FR) if x[0].startswith(r"\\(?:mathfrak|") else
        (r"\\(?:mathcal|mathscr|cal)\s*(?:\{\s*([A-Za-z])\s*\}|([A-Za-z]))", _SC) if x[0].startswith(r"\\(?:mathcal|") else x for x in _OLD]


def macros_of(source):
    """{name: body} of the commands without arguments defined before \\begin{document} (or in the whole text)."""
    head = source.split("\\begin{document}", 1)[0]; out = {}
    for m in re.finditer(r"^\\newcommand\{\\([A-Za-z]+)\}\{", head, flags=re.M):
        i = m.end(); depth = 1; j = i
        while j < len(head) and depth:
            depth += (head[j] == "{" and head[j - 1] != "\\") - (head[j] == "}" and head[j - 1] != "\\"); j += 1
        out[m.group(1)] = head[i:j - 1]
    return out


def expand(tex, macros, rounds=4):
    for _ in range(rounds):
        new = re.sub(r"\\([A-Za-z]+)", lambda m: (" " + macros[m.group(1)] + " ") if m.group(1) in macros else m.group(0), tex)
        if new == tex:
            break
        tex = new
    return tex


def plain_letters(symbols):
    return [t[2:] if t[:2] in ("FR", "SC") and len(t) == 3 else t for t in symbols if t not in STYLES]
def fit(a, b):
    """The fewest signs to change so that the shorter of two sign sequences stands somewhere inside the longer one:
    0 where two typings differ only in where the formula begins and ends."""
    if len(a) > len(b):
        a, b = b, a
    prev = [0] * (len(b) + 1)                                   # the longer one may begin earlier
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return min(prev)                                            # and end later


def differ_in(first, second):
    """What two typings of one formula differ in -> (kind, n).  `style`: the same signs once the style of letters
    (German, script, Latin) is taken off.  `ends`: no sign differs, one typing stands inside the other; n > 0: the
    first has n signs more, n < 0 the second.  `ends and style`: both.  `signs`: a sign differs; n is the
    difference in length.  (Notebook H94: of 119 such places of the 1927 notebook 46 are `ends`, 30 `style`,
    4 both and 39 `signs`.)"""
    f, s = tuple(fnorm(first) or ()), tuple(fnorm(second) or ()); pf, ps = tuple(plain_letters(f)), tuple(plain_letters(s))
    if pf == ps:
        return "style", 0
    if fit(f, s) == 0:
        return "ends", len(f) - len(s)
    if fit(pf, ps) == 0:
        return "ends and style", len(pf) - len(ps)
    return "signs", len(f) - len(s)


def _signs(tex):
    s = tex.replace("$", " ")
    for a, b in (SYN if os.environ.get("GB_STYLE_GROUPS", "1") != "0" else _OLD):
        s = re.sub(a, b, s)
    toks = re.findall(r"FR[A-Za-z]|SC[A-Za-z]|\\[a-zA-Z]+|[^\s]", s)
    return [t for t in toks if t not in (",", ".", ";", ":")]           # punctuation between formulas is the sentence's


def _single(toks):
    # braces: a pair around a single symbol (or nothing) is typing; a pair around more is scope and stays
    while True:
        for i, t in enumerate(toks):
            if t == "{":
                if i + 1 < len(toks) and toks[i + 1] == "}":
                    del toks[i:i + 2]; break
                if i + 2 < len(toks) and toks[i + 2] == "}" and toks[i + 1] not in "{}":
                    del toks[i + 2]; del toks[i]; break
        else:
            break
    return toks


def fnorm(tex):
    return _single(_signs(tex))


def from_group(tex):
    """For each sign of `fnorm(tex)`: is it a letter of a name typed as one command over two or more letters
    (`\\mathfrak{Abc}`)?  Such a name is one decision of the person typing, however many letters it has."""
    a = fnorm(tex); b = fnorm(GROUP.sub(lambda m: " " + " ".join(c for c in m.group(2) if c.isalpha()) + " ", tex))
    return [x != y for x, y in zip(a, b)] if len(a) == len(b) else [False] * len(a)


# commands whose reach is set by the braces around them or after them in a way the rule below does not follow
REACH = re.compile(r"\\(?:frac|dfrac|tfrac|binom|stackrel|overset|underset|sqrt|substack|over|atop|above|choose|brace|brack)(?![a-zA-Z])")


def fprinted(tex):
    """`fnorm` of the formula as it prints: without the brace pairs that are the argument of nothing.

    `{A \\to B} \\vee C` and `A \\to B \\vee C` print the same signs in the same places; the braces say something only
    where they are the argument of a bar, an index or exponent sign or a command (`\\overline{A \\vee B}`,
    `a_{n+1}`, `\\underline{ab}`), or the second argument of one (`\\frac{a}{b+c}`).  So a pair is dropped only if
    the sign before its opening brace is an ordinary one (or there is none): not a bar, `^`, `_`, a closing brace
    or anything that begins with a backslash; never in a formula with a command of two arguments or one written
    between its arguments (`\\over`), and never where a font switch stands first inside the pair.

    For comparing two typings of one piece of writing (scripts/ms1927/formula_check.py): two readers who typed the
    same signs and grouped them differently for no command read the same formula.  The score against a
    transcription keeps `fnorm`."""
    toks = _signs(tex)
    if not REACH.search(tex):
        while True:
            for i, t in enumerate(toks):
                if t != "{" or (i and (toks[i - 1] in ("‾", "^", "_", "}") or toks[i - 1].startswith("\\"))):
                    continue
                if i + 1 < len(toks) and toks[i + 1] in STYLES + ("\\rm", "\\it", "\\sf", "\\tt"):
                    continue
                d, j = 0, None
                for k in range(i, len(toks)):
                    d += (toks[k] == "{") - (toks[k] == "}")
                    if d == 0:
                        j = k; break
                if j is None:
                    continue
                del toks[j]; del toks[i]; break
            else:
                break
    return _single(toks)


def dist(a, b):
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i] + [0] * len(b)
        for j, y in enumerate(b, 1):
            cur[j] = min(prev[j - 1] + (x != y), prev[j] + 1, cur[j - 1] + 1)
        prev = cur
    return prev[-1]
