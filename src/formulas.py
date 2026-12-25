"""Formulas as symbol lists, so that two ways of typing the same formula compare equal and nothing else does.

    fnorm(tex) -> list of symbols        dist(a, b) -> edit distance between two symbol lists

Used to compare a formula read from a photograph with the formula of a transcription (scripts/ms1927/collate.py).
Unified: spacing commands, \\cdot and \\times, the ways of writing dots, arrows, primes, Fraktur letters, bars,
"and" / "or" / "not" signs.  Kept: every letter, digit, bracket, index and exponent sign, and **grouping braces
around more than one symbol** (a bar or an exponent over "A or B" is not the same formula as one over "A").
Punctuation between formulas (, . ; :) belongs to the sentence and is dropped."""
import re

SYN = [(r"\\(?:hskip|vskip)\s*-?\d+(?:\.\d+)?\s*pt", " "), (r"\\(?:textstyle|displaystyle|left|right|quad|qquad|,|;|!|:)(?![a-zA-Z])", " "), (r"\\ ", " "), (r"~", " "),
       (r"\\(?:mathfrak|frak|mathfr)\s*\{?\s*([A-Za-z])\s*\}?", r" FR\1 "), (r"\\(?:mathrm|mathit|text|mbox|rm|it)\b", " "),
       (r"\\(?:cdot|times)(?![a-zA-Z])", " · "), (r"\\(?:ldots|cdots|dots)(?![a-zA-Z])|\.\.\.|…", " … "), (r"\\(?:to|rightarrow|longrightarrow|Rightarrow)(?![a-zA-Z])|→", " → "),
       (r"\\supset(?![a-zA-Z])", " ⊃ "), (r"\\(?:vee|lor)(?![a-zA-Z])|∨", " ∨ "), (r"\\(?:wedge|land)(?![a-zA-Z])|\\&|∧", " & "),
       (r"\\(?:neq|ne)(?![a-zA-Z])|\\not\s*=|≠", " ≠ "), (r"\\(?:leq|le)(?![a-zA-Z])|≤", " ≤ "), (r"\\(?:geq|ge)(?![a-zA-Z])|≥", " ≥ "),
       (r"\\(?:overline|bar)(?![a-zA-Z])", " ‾ "), (r"\^\s*\{?\s*\\prime\s*\}?|′", "'"), (r"\\(?:sim|neg|lnot)(?![a-zA-Z])|¬", " ¬ "), (r"\\equiv(?![a-zA-Z])", " ≡ "),
       (r"\\varepsilon(?![a-zA-Z])", r"\\epsilon"), (r"\\varphi(?![a-zA-Z])", r"\\phi"), (r"\\lt(?![a-zA-Z])", "<"), (r"\\gt(?![a-zA-Z])", ">"), (r"\\in(?![a-zA-Z])", " ∈ ")]
def fnorm(tex):
    s = tex.replace("$", " ")
    for a, b in SYN:
        s = re.sub(a, b, s)
    toks = re.findall(r"FR[A-Za-z]|\\[a-zA-Z]+|[^\s]", s)
    toks = [t for t in toks if t not in (",", ".", ";", ":")]           # punctuation between formulas is the sentence's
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
def dist(a, b):
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i] + [0] * len(b)
        for j, y in enumerate(b, 1):
            cur[j] = min(prev[j - 1] + (x != y), prev[j] + 1, cur[j - 1] + 1)
        prev = cur
    return prev[-1]
