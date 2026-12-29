#!/usr/bin/env python
"""Two typed formulas at one place, and the argument as arbiter (stage 8h of the scholar loop, on the 1927 notebook).

    arbiter.py packet LISTS DEST [--seed 92 --near 12 --ends 8 --other 8 --neither 6 --third 6 --readers opus --sittings 2]
                                  [--ink 1.5 --kinds signs,style --style 4]   with photographs of every place (H99)
    arbiter.py score DEST [--controls]          counts; --controls prints the hidden controls outside held-back blocks
    arbiter.py check DEST                       evaluator: the formula score of the held-back blocks before and after, sums only
    arbiter.py apply OUTCOME.json LISTS [...]   the outcome into collated token lists (rebuild_edition.sh, after marks.py)
    arbiter.py publish DEST OUT [--applied]     the round's tables

LISTS is a folder built by scripts/ms1927/rebuild_edition.sh: its v79 and v20 hold the collated token lists.

Where the collator and the second formula reader typed different formulas at one place, each formula has one
reader of the ink behind it.  A reader who gets the typed pages and no picture is shown the two, in an order drawn
at random and without whose they are, and says which one the sentence and the argument require: `A`, `B`,
`either` (the argument does not decide) or `neither` (it rules out both).  The mathematics may choose between
readings that the ink allows; it is not asked what the ink shows.

Hidden controls, which the reader cannot tell from the places asked: formulas that both readers typed alike, shown
beside a wrong one.  The wrong one is made from what the two readers really did to each other's formulas (a change
of one to three signs taken from a real pair of readings; a run of signs at one end more or less; another formula
of the same page), so that a control pair looks like a real pair.  At some controls both candidates are wrong
(`neither`).  Formulas whose letters a third look at the ink settled are natural pairs and are counted apart.

With `--ink` (notebook H99) the reader also gets photographs of every place and is asked which of the two the ink
has: the argument says what to look for, the ink decides.  `--kinds` asks only the long places whose two typings
differ in that way (`formulas.differ_in`); `--style N` adds controls whose wrong candidate has one letter in the
other alphabet.  Only then a first reading that the reader finds in the ink loses its doubt mark.
"""
import argparse, collections, glob, json, os, random, re, shutil, sys

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [f"{HERE}/scripts/ms1927", f"{HERE}/scripts", f"{HERE}/src", HERE]
import marks as MK  # noqa: E402

PLACE = "⟦{}⟧"
BY = "a reader of the argument (H92)"
BY_INK = "a reader who had both typings, the argument and the photograph (H99)"
FIRST_SEEN = "first reading found in the ink, mark off"
ANSWERS = ("A", "B", "either", "neither")
PAIR = {"(": ")", "[": "]", "{": "}"}


# ------------------------------------------------------------------------------------------- formulas as typed

SPACING = {"\\,", "\\;", "\\!", "\\:", "\\>", "\\ ", "~", "\\quad", "\\qquad", "\\left", "\\right", "\\displaystyle", "\\textstyle", "\\scriptstyle", "\\scriptsize", "\\small",
           "\\footnotesize", "\\normalsize"}
SAME = {"\\rightarrow": "\\to", "\\longrightarrow": "\\to", "\\Rightarrow": "\\to", "\\lor": "\\vee", "\\land": "\\&", "\\wedge": "\\&", "\\bar": "\\overline", "\\ne": "\\neq",
        "\\le": "\\leq", "\\ge": "\\geq", "\\leqslant": "\\leq", "\\geqslant": "\\geq", "\\lnot": "\\neg", "\\varepsilon": "\\epsilon", "\\varphi": "\\phi",
        "\\frak": "\\mathfrak", "\\mathfr": "\\mathfrak", "\\cal": "\\mathcal", "\\mathscr": "\\mathcal", "\\times": "\\cdot", "\\cdots": "\\ldots", "\\dots": "\\ldots",
        "\\lt": "<", "\\gt": ">", "\\mid": "|", "\\vert": "|", "\\lbrace": "\\{", "\\rbrace": "\\}"}


# `\\sim` is not in SAME: the scorer takes it for a negation sign, but between two formulas it is "equivalent", and a
# reader of the argument must see which was typed (found on the 1929/30 pages, 28 Dec 2026; the packet of H92 held none).
def signs(text):
    """The signs of a typed formula in order, in one typing for every reader: a command, an escaped sign or one
    character; commands that only space the formula are left out, commands that the scorer takes for one sign are
    written as one, and braces around a single sign are dropped.  Commas and dots stay.  A German or script
    letter (`\\mathfrak A`) is one sign, as it is for the scorer: a change between two readings then turns a letter
    into its German form or back, and never leaves the command without its letter (the fault of the controls of
    H92, where a bare `\\mathfrak` was put into formulas)."""
    s = re.sub(r"\\(?:hskip|vskip)\s*-?\d+(?:\.\d+)?\s*pt", " ", (text or "").replace("$", " "))
    s = re.sub(r"\\(?:left|right)\s*\.", " ", s)              # TeX's invisible delimiter is no point on the page (the other worker's note 126: `\right.` was shown to readers as a point)
    sg = [SAME.get(x, x) for x in re.findall(r"\\[a-zA-Z]+|\\.|[^\s]", s) if x not in SPACING]
    while True:
        for i, t in enumerate(sg):
            if t == "{" and i + 1 < len(sg) and sg[i + 1] == "}":
                del sg[i:i + 2]; break
            if t == "{" and i + 2 < len(sg) and sg[i + 2] == "}" and sg[i + 1] not in "{}":
                del sg[i + 2]; del sg[i]; break
        else:
            break
    out = []
    for t in sg:                                                 # \mathfrak + letter -> one sign
        if out and out[-1] in LETTER_COMMANDS and re.fullmatch(r"[A-Za-z]", t):
            out[-1] = f"{out[-1]} {t}"
        else:
            out.append(t)
    return out


LETTER_COMMANDS = ("\\mathfrak", "\\mathcal")
NEEDS = LETTER_COMMANDS + ("\\overline", "^", "_", "\\neg")            # signs that cannot end a formula


def show(sg):
    """Signs typed out, the same way for every candidate, so that the typing does not say whose a formula is."""
    out = []
    for k, s in enumerate(sg):
        out.append(s)
        if k + 1 < len(sg) and ((re.fullmatch(r"\\[a-zA-Z]+", s) and sg[k + 1][0].isalnum()) or s == "\\\\" or s == ","):
            out.append(" ")                                      # after a command before a letter, after a line break, after a comma
    return "$" + "".join(out) + "$"


def norm(text):
    from formulas import fnorm
    return tuple(fnorm(text) or ())


def depth(sg):
    """For each kind of bracket: (how many are open at the end, whether one closes that was not open)."""
    out = {}
    for o, c in PAIR.items():
        d = low = 0
        for s in sg:
            d += (s == o) - (s == c); low = min(low, d)
        out[o] = (d, low < 0)
    return out


STRICT_START = False                                            # H100: a wrong candidate may not begin with an index or a prime unless the true one does


def sound(decoy, truth):
    """A wrong candidate must be a formula, differ from the true one as the scorer counts, keep the braces of the
    typing closed and be no worse in its round and square brackets than the true one is."""
    if not decoy or not norm(show(decoy)) or norm(show(decoy)) == norm(show(truth)):
        return False
    if STRICT_START and decoy[0] in ("_", "^", "'") and truth[0] != decoy[0]:
        return False
    bare = lambda sg: sum(x in LETTER_COMMANDS for x in sg)       # a letter command whose letter is not a single letter (\mathfrak{ab}) or is missing
    if bare(decoy) > bare(truth) or (decoy[-1] in NEEDS and truth[-1] not in NEEDS):
        return False
    d, t = depth(decoy), depth(truth)
    return d["{"] == (0, False) and all(d[o] == t[o] or d[o] == (0, False) for o in "([")


def differences(a, b):
    """What turns the signs a into b with the fewest signs changed: (sign before, run taken, run put) for every
    stretch that differs."""
    n, m = len(a), len(b); D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        D[i][0] = i
    for j in range(m + 1):
        D[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i][j] = min(D[i - 1][j - 1] + (a[i - 1] != b[j - 1]), D[i - 1][j] + 1, D[i][j - 1] + 1)
    i, j, steps = n, m, []                                       # (index in a, sign taken or None, sign put or None), from the end
    while i or j:
        if i and j and D[i][j] == D[i - 1][j - 1] + (a[i - 1] != b[j - 1]):
            steps.append((i - 1, a[i - 1], b[j - 1], a[i - 1] == b[j - 1])); i -= 1; j -= 1
        elif i and D[i][j] == D[i - 1][j] + 1:
            steps.append((i - 1, a[i - 1], None, False)); i -= 1
        else:
            steps.append((i, None, b[j - 1], False)); j -= 1
    out, run = [], None
    for at, x, y, same in steps[::-1]:
        if same:
            run = None; continue
        if run is None:
            run = [a[at - 1] if at else None, [], []]; out.append(run)
        if x is not None:
            run[1].append(x)
        if y is not None:
            run[2].append(y)
    return [(c, tuple(x), tuple(y)) for c, x, y in out]


def pools(pairs, shortest=2):
    """From the real pairs of readings: `near`, the changes of up to three signs on each side (both directions),
    and `ends`, the runs of two (shortest) to six signs that one reading has more than the other at its left or right end."""
    near, ends = [], []
    for a, b in pairs:
        for x, y in ((a, b), (b, a)):
            for ctx, src, dst in differences(x, y):
                if len(src) <= 3 and len(dst) <= 3 and all(depth(r)["{"] == (0, False) and "\\\\" not in r for r in (src, dst)):   # (a line break is typing, not ink)
                    near.append((ctx, src, dst))
            if shortest <= len(y) - len(x) <= 6 and len(x) >= 1:
                if y[:len(x)] == x:
                    ends.append(("right", tuple(y[len(x):])))
                elif y[len(y) - len(x):] == x:
                    ends.append(("left", tuple(y[:len(y) - len(x)])))
    return near, ends


def near_decoy(truth, near, rng, tries=200):
    """The true formula with one real change put into it: a run that a reader typed for another run, where that
    other run stands in the true formula (or, for a run put in, after the sign it was put after)."""
    can = []
    for ctx, src, dst in near:
        if src:
            at = [i for i in range(len(truth) - len(src) + 1) if tuple(truth[i:i + len(src)]) == src]
        else:
            at = [0] if ctx is None else [i + 1 for i, s in enumerate(truth) if s == ctx]
        if at:
            can.append((src, dst, at))
    for _ in range(tries if can else 0):
        src, dst, at = rng.choice(can); i = rng.choice(at)
        d = list(truth[:i]) + list(dst) + list(truth[i + len(src):])
        if sound(d, truth):
            return d
    return None


def ends_decoy(truth, ends, rng, tries=200, longer=None, shortest=2):
    """The true formula with a run at one end more (a run that a real reading had more at that end) or less;
    longer: True for more, False for less, None for either at random."""
    for _ in range(tries):
        if (rng.random() < 0.5 if longer is None else not longer) and len(truth) >= 4:
            k = rng.randint(shortest, max(2, min(6, len(truth) // 2))); d = list(truth[:-k]) if rng.random() < 0.5 else list(truth[k:])
        elif ends and longer is not False:
            side, run = rng.choice(ends); d = list(truth) + list(run) if side == "right" else list(run) + list(truth)
        else:
            continue
        if sound(d, truth):
            return d
    return None


def style_decoy(truth, rng, german=None):
    """The true formula with one letter in the other alphabet, wherever it stands in the formula: a German letter in
    Latin script (german=False), a Latin capital in German script (german=True), or whichever is there."""
    ger = sorted({s for s in truth if re.fullmatch(r"\\mathfrak [A-Za-z]", s)}); lat = sorted({s for s in truth if re.fullmatch(r"[A-Z]", s)})
    ways = ([("to latin", x) for x in ger] if german is not True else []) + ([("to german", x) for x in lat] if german is not False else [])
    if not ways:
        return None
    way, x = rng.choice(ways); y = x[-1] if way == "to latin" else f"\\mathfrak {x}"
    d = [y if s == x else s for s in truth]
    return d if sound(d, truth) else None


def other_decoy(truth, others, rng):
    """Another formula of the same page, of a like length."""
    n = len(norm(show(truth))); fit = [o for o in others if sound(o, truth) and 0.5 * n <= len(norm(show(o))) <= 2 * n + 1]
    return list(rng.choice(fit)) if fit else None


# ------------------------------------------------------------------------------------------- the places

def formula_token(t):
    return not t["struck"] and t.get("cert") is not None and bool(re.fullmatch(r"\$[^$]+\$", t["text"]))


def differs(t):
    """The second formula reader typed a formula at this place and not the collator's; no third look settled it."""
    import collate as C
    s = t.get("second")
    return (formula_token(t) and s is not None and not s["same"] and bool(s.get("text")) and bool(norm(s["text"])) and bool(norm(t["text"]))
            and not C.settled(t))


def ordinal(tokens, pname, i):
    """Which typed formula of its row a token is (from 1): the address of a place that outlives a rebuild."""
    key = lambda t: (t.get("pg") or pname, t["row"])
    return sum(1 for t in tokens[:i + 1] if formula_token(t) and key(t) == key(tokens[i]))


def asked_places(lists, kinds=None):
    """The places where two typings differ and nothing settled it.  kinds: only formulas of four or more signs whose
    typings differ in one of these ways (`formulas.differ_in`: signs, style, ends, ends and style)."""
    import collate as C
    from formulas import differ_in
    out = []
    for n, L in sorted(lists.items(), key=lambda kv: kv[1]["page"]):
        per = collections.Counter()
        for i, t in enumerate(L["tokens"]):
            if differs(t) and (not kinds or (len(norm(t["text"])) >= C.SECOND_FROM and differ_in(C.first_reading(t), t["second"]["text"])[0] in kinds)):
                per[t["row"]] += 1
                out.append(dict(page=L["page"], pname=n, pg=t.get("pg") or n, row=t["row"], i=i, ord=ordinal(L["tokens"], n, i), kind="asked",
                                sub="long" if len(norm(t["text"])) >= C.SECOND_FROM else "short", first=t["text"], second=t["second"]["text"].strip(),
                                name=f"p{L['page']:03d}_l{t['row']:02d}_f{ordinal(L['tokens'], n, i)}"))
    return out


def control_places(lists, pages, asked, quota, rng, per_page=2, only=None, groups=None):
    """Hidden controls on the pages of the packet.  quota: {kind: how many}.  A control stands at a formula that the
    collator typed with certainty 80 or more and the second reader typed alike, in a row without a place asked,
    a mark, struck text or an unread outline, and not next to another control's row."""
    import collate as C
    pairs = [(signs(x["first"]), signs(x["second"])) for x in asked]
    for n, L in lists.items():                                   # the pairs a third look settled are real pairs too
        pairs += [(signs(C.first_reading(t)), signs(t["second"]["text"])) for t in L["tokens"]      # (settled since H94 also without a third look)
                  if formula_token(t) and C.settled(t) and (t.get("second") or {}).get("text")]
    near, ends = pools(pairs, shortest=1 if quota.get("balance_ends") else 2)   # H100: where the work is about ends, a single sign more counts
    global STRICT_START
    STRICT_START = bool(quota.get("balance_ends")); runs_used = set()
    taken = {(x["pname"], x["pg"], x["row"]) for x in asked}; cand, third = [], []
    for n in pages:
        T = lists[n]["tokens"]; rows = collections.defaultdict(list)
        for i, t in enumerate(T):
            rows[(t.get("pg") or n, t["row"])].append(i)
        for (pg, r), idx in rows.items():
            if (n, pg, r) in taken or any(T[i]["struck"] or MK.MARK in T[i]["text"] or "⟨" in T[i]["text"] for i in idx):
                continue
            for i in idx:
                t = T[i]
                if not formula_token(t) or not norm(t["text"]):
                    continue
                if C.settled(t) and (t.get("second") or {}).get("text") and norm(t["second"]["text"]):
                    if t.get("third"):                           # a pair that a third look at single letters settled
                        third.append((n, pg, r, i))
                elif t["cert"] >= 80 and (t.get("second") or {}).get("same") is True:
                    cand.append((n, pg, r, i))
    rng.shuffle(cand); rng.shuffle(third)
    kinds = [k for k in ("near", "ends", "other", "neither", "style") for _ in range(quota.get(k, 0))]; rng.shuffle(kinds)
    to_german = drawn(quota.get("style", 0), rng)                # as many controls whose true letter is Latin as German
    to_longer = drawn(quota.get("ends", 0), rng) if quota.get("balance_ends") else []   # as many wrong candidates with a run more as with a run less (H100)
    # as large a share of short formulas (one to three signs) among the controls as among the places asked; only a
    # change of signs can be put into a short formula
    n_short = round(sum(x["sub"] == "short" for x in asked) / max(1, len(asked)) * (len(kinds) + quota.get("third", 0)))
    short_at = set([k for k, kind in enumerate(kinds) if kind in ("near", "neither")][:n_short])
    flips = drawn(len(kinds) + quota.get("third", 0), rng)
    out, used, unmet = [], collections.defaultdict(set), collections.Counter()

    def free(n, pg, r):
        return len(used[n]) < per_page and not any(p == pg and abs(r - u) <= 1 for p, u in used[n])

    def page_formulas(n, i):
        return [signs(t["text"]) for j, t in enumerate(lists[n]["tokens"]) if j != i and formula_token(t) and t["cert"] >= 80 and norm(t["text"])]

    def make(kind, truth, n, i):
        if kind == "near":
            d = near_decoy(truth, near, rng)
            if d is not None and len(norm(show(truth))) >= C.SECOND_FROM and rng.random() < 0.4:   # two real changes, as real pairs often have
                d2 = near_decoy(d, near, rng)
                d = d2 if d2 is not None and sound(d2, truth) else d
            return d
        if kind == "ends":
            if not quota.get("balance_ends"):
                return ends_decoy(truth, ends, rng)
            fresh = sorted(set(ends) - runs_used) or ends           # a real run is added to one control only, while there are others
            d = ends_decoy(truth, fresh, rng, longer=to_longer[-1] if to_longer else None, shortest=1)
            if d is not None and len(d) > len(truth):
                runs_used.update(e for e in fresh if (list(truth) + list(e[1]) if e[0] == "right" else list(e[1]) + list(truth)) == d)
            return d
        if kind == "other":
            return other_decoy(truth, page_formulas(n, i), rng)
        if kind == "style":
            return style_decoy(truth, rng, german=to_german[-1] if to_german else None)
        return None

    for kth, kind in enumerate(kinds):
        want_short = kth in short_at; done = False
        for c in cand:
            n, pg, r, i = c; t = lists[n]["tokens"][i]; truth = signs(t["text"]); ln = len(norm(t["text"]))
            if not free(n, pg, r) or (ln < C.SECOND_FROM) != want_short or (kind in ("ends", "other", "style") and ln < C.SECOND_FROM):
                continue
            if only and c not in only:                           # with photographs: only formulas whose row the page picture places
                continue
            if groups and n not in groups[kth % len(groups)]:    # the sittings in turn, so that each has its share of the controls
                continue
            if kind == "neither":
                a = near_decoy(truth, near, rng); b = other_decoy(truth, page_formulas(n, i), rng) or ends_decoy(truth, ends, rng) or near_decoy(truth, near, rng)
                if a is None or b is None or norm(show(a)) == norm(show(b)):
                    continue
                pair, key = [a, b], "neither"
            else:
                d = make(kind, truth, n, i)
                if d is None:
                    continue
                if kind == "style":
                    to_german.pop()
                if kind == "ends" and to_longer:
                    to_longer.pop()
                pair, key = [truth, d], None
            flip = flips.pop()
            if flip:
                pair.reverse()
            out.append(dict(page=lists[n]["page"], pname=n, pg=pg, row=r, i=i, ord=ordinal(lists[n]["tokens"], n, i), kind="control", sub=kind,
                            key=t["text"], A=show(pair[0]), B=show(pair[1]), truth=key or ("B" if flip else "A")))
            used[n].add((pg, r)); cand.remove(c); done = True; break
        unmet[kind] += not done
    for n, pg, r, i in third:
        if sum(x["sub"] == "third" for x in out) >= quota.get("third", 0):
            break
        if not free(n, pg, r):
            continue
        t = lists[n]["tokens"][i]; a, b = signs(t["third"].get("was") or t["text"]), signs(t["second"]["text"])
        ta, tb = norm(show(a)) == norm(t["text"]), norm(show(b)) == norm(t["text"])
        if ta == tb:
            continue
        pair = [a, b]; flip = flips.pop()
        if flip:
            pair.reverse()
        out.append(dict(page=lists[n]["page"], pname=n, pg=pg, row=r, i=i, ord=ordinal(lists[n]["tokens"], n, i), kind="control", sub="third",
                        key=t["text"], A=show(pair[0]), B=show(pair[1]), truth=("B" if ta else "A") if flip else ("A" if ta else "B")))
        used[n].add((pg, r))
    return out, dict(unmet), dict(near=len(near), ends=len(ends))


# ------------------------------------------------------------------------------------------- the packet

def drawn(n, rng):
    """n draws of heads or tails with as many heads as tails (one more tail if n is odd), in random order."""
    f = [True] * (n // 2) + [False] * (n - n // 2); rng.shuffle(f)
    return f


def rows_in_order(tokens, pname):
    """[(label, token indices)] as the text runs: a new line where the row changes; rows written on another page
    and read in here at the writer's mark are labelled with `+`."""
    out = []
    for i, t in enumerate(tokens):
        key = (t.get("pg") or pname, t["row"])
        if out and out[-1][0] == key:
            out[-1][1].append(i)
        else:
            out.append((key, [i]))
    return [((f"l{r:02d}" if pg == pname else f"+l{r:02d}"), idx) for (pg, r), idx in out]


def row_text(tokens, idx, at=None):
    """A row with numbered places at the tokens of `at` {index: number}; any unread formula mark as ◌, struck text
    as ~~…~~; everything else as the edition prints it."""
    import itertools
    import marks_argument as MA
    at = at or {}; parts = []
    for i in idx:
        t = tokens[i]
        parts.append((PLACE.format(at[i]) if i in at else MA.piece(t).replace(MK.MARK, MK.OTHER), bool(t["struck"])))
    out = []
    for gone, group in itertools.groupby(parts, key=lambda p: p[1]):
        run = " ".join(p[0] for p in group)
        out.append(f"~~{run}~~" if gone else run)
    return " ".join(out)


BRIEF = """# Which of the two formulas does the argument require?

You get pages of lecture notes of a logician, written in the 1920s in shorthand, as a program and several readers
have typed them: German words in lower case, formulas in `$…$` (LaTeX; `\\mathfrak{A}` is a German capital,
`\\overline{A}` a bar for negation, `(Ex)` "there is an x", `(x)` "for all x", `\\to`, `\\&`, `\\vee`).  The typing
has mistakes: a word can be wrong or missing; `⟨…⟩` is an outline nobody read, `[…?]` a doubtful reading, `~~…~~`
text the writer struck out, `◌` a formula nobody typed.

At the numbered places `⟦1⟧`, `⟦2⟧`, … a formula stands in the manuscript, and two readers of the handwriting
have typed it differently.  Under each page the two typings are listed as `A` and `B`, in an order drawn at
random.  A program has typed all candidates out in one uniform way (`\\overline A` for a bar over A,
`\\mathfrak A`, no spaces); how a candidate is typed can differ from the typing of the same formula in the text and
says nothing.  **You do not get the manuscript.  From the sentence and the argument alone, say which of the two
the writer needs at the place.**

## How to answer

* `A` or `B`: the sentence and the argument require this one and rule the other out: a reader who follows the
  argument would write this one (the letter the sentence has just introduced, the formula the next step uses,
  the term the rule is applied to, the formula that makes the statement true).
* `either`: the argument does not decide.  Both would do; or the two differ only in the way of writing (a
  bracket, an argument such as `(x)` written out or left off, a dot, a letter where either letter is a free
  choice); or you cannot follow the passage as typed.  **This is a full answer, and a wrong choice costs far more
  than an `either`.**
* `neither`: the argument rules out both.  Then give, in the fourth column, the formula it requires.

Some of the places are known to us and some are not; you cannot tell which.  Do not try to guess what the ink
looks like or which reader is the better one; we want what the argument requires.  The two typings of a place can
both be wrong, and one of them can be much longer than the other (one reader may have taken in a neighbouring
formula, or left the end off).  The text between the places is not certain either: do not let one doubtful word
decide a place.

## In your folder

`pages.md`: the pages in order, row by row (`l07:` is row 7 of the page; `+l07:` is a row that was written on
another page and belongs here by the writer's mark).  Before and after some pages a few rows of the neighbouring
page are given for the context; they hold no places.  The candidates stand under each page.

## Hand-in

`answers.tsv`, tab-separated, no header, one line for every place:

    number<TAB>A, B, either or neither<TAB>certainty 0 to 100<TAB>for neither: the formula required, else -<TAB>what in the text decides it, or why it is not decided

Last, `done.txt` with one line: how many `A`, `B`, `either`, `neither`.
"""


BRIEF_INK = """# Which of the two formulas stands in the manuscript?

You get pages of lecture notes of a logician, written in the 1920s in shorthand, as a program and several readers
have typed them: German words in lower case, formulas in `$…$` (LaTeX; `\\mathfrak{A}` is a German capital,
`\\overline{A}` a bar for negation, `(Ex)` "there is an x", `(x)` "for all x", `\\to`, `\\&`, `\\vee`).  The typing
has mistakes: a word can be wrong or missing; `⟨…⟩` is an outline nobody read, `[…?]` a doubtful reading, `~~…~~`
text the writer struck out, `◌` a formula nobody typed.

At the numbered places `⟦1⟧`, `⟦2⟧`, … a formula stands in the manuscript, and two readers of the handwriting
have typed it differently.  Under each page the two typings are listed as `A` and `B`, in an order drawn at
random.  A program has typed all candidates out in one uniform way (`\\overline A` for a bar over A,
`\\mathfrak A`, no spaces); how a candidate is typed can differ from the typing of the same formula in the text and
says nothing.  For every place you have photographs of the manuscript.  **Say which of the two the ink has.**

## How to work (the order matters)

1. **Read the page as text first** and follow what it does: what is defined, claimed, derived; which letters
   stand for what; which formula a later row takes up again.
2. **For each place, find where exactly `A` and `B` differ**: a letter, a sign, a bar, an index, a bracket, a
   piece that one has and the other lacks, a name in German or in Latin script.  Work out what each version says
   and which one the sentence or the step needs, if it needs one.  Write down for yourself what stroke of ink
   would tell the two apart.
3. **Then look at the photograph at that spot.**  Where one typing has a sign that the other lacks, settle first
   whether there is ink at the spot at all, and whose: the row's own, the tail of a letter of the row above or
   below, an addition written above or below the line and led in by a mark, something written over or struck
   out.  Compare the stroke with the same letter or sign where both typings agree, in this row or the rows
   next to it in the picture.
4. **Go back and forth.**  If the ink does not show what the argument needs, think about the argument again; if
   the argument needs something that neither typing has, look in the ink for exactly that.
5. **Before you answer `A` or `B`, check the one you chose against the ink sign by sign**, also where the two
   typings agree, and the alphabet of every letter (a German capital typed as a Latin one is another formula).
   If the ink has your candidate but for one sign, the answer is `neither`, with the formula you see.

Where one typing only has more at an end than the other, the question is whether that ink is there, next to
the formula on the row, and reads as typed.  Whether the writer meant it as part of the same formula or as the
next one is not asked: if the ink is there and reads so, the longer typing is the one the ink has; if there is
no such ink at that end (or it belongs to another row, or is a word), the shorter one.

The rule: the mathematics tells you what to look for and may choose between readings that the ink allows.  It
may not put on the page what the ink does not show.  An answer `A` or `B` means: I saw it.

## How to answer

* `A` or `B`: the ink has this one where the two differ.  Say which stroke decides it.
* `either`: the photograph does not decide (the stroke can be read both ways, the spot is not in the pictures,
  or the two differ only in the way of typing).  Say in the last column what the argument would prefer, if
  anything.  **This is a full answer, and a wrong choice costs far more than an `either`.**
* `neither`: the ink has another formula than both.  Then type, in the fourth column, the formula you see.

Some of the places are known to us and some are not; you cannot tell which.  Do not guess which reader is the
better one.  The two typings of a place can both be wrong, and one of them can be much longer than the other
(one reader may have taken in a neighbouring formula, or left the end off).  The text between the places is
not certain either.

## In your folder

* `pages.md`: the pages in order, row by row (`l07:` is row 7 of the page; `+l07:` is a row that was written on
  another page and belongs here by the writer's mark).  Before and after some pages a few rows of the neighbouring
  page are given for the context; they hold no places.  The candidates stand under each page, and with each place
  the names of its pictures.
* `placeNNN_1.png`, …: the pictures of place NNN.  First the band of the row over the whole width of the page,
  reduced (black arrowheads at both ends mark the row; red ticks at the top mark the stretch enlarged below);
  then that stretch enlarged in tiles with rulers in the page's own pixels.  The formula asked for lies in that
  stretch, between the words typed next to it.  The pictures show a little of the rows above and below.
* `notation.md` with `notation_1.png`, `notation_2.png`: rows of the same writer from another manuscript and how
  an editor typed their formulas (his plain and German capitals, bars, arrows, brackets).

Open nothing outside your folder and write nothing outside it: no temporary or scratch folder either; a helper
file or an enlarged cutting you make goes into your own folder.  No network, no programs other than what you need
to look at the files, no helpers of your own (no sub-agents).  Never leave a command waiting for input; never end
a command with a bare `cat` or an unclosed here-document.

## Hand-in

`answers.tsv`, tab-separated, no header, one line for every place:

    number<TAB>A, B, either or neither<TAB>certainty 0 to 100<TAB>for neither: the formula you see, else -<TAB>where the two differ; what the ink shows there (with the ruler's x); what the argument says

Last, `done.txt` with one line: how many `A`, `B`, `either`, `neither`.
"""


def place_pictures(lists, x, zoom):
    """The pictures of one place (third.pictures: the row's band, then the stretch between the neighbouring typed
    words enlarged in tiles) -> (images, megapixels, the stretch) or None where the page picture does not place the row."""
    import third as TH
    st = TH.stretch(lists, x["pname"], x["i"])
    if st is None:
        return None
    s0, s1, fr, how, run, pg = st
    img, _ = MK.wide_page(pg)
    pics, boxes, (s, e), (y0, y1) = TH.pictures(img, fr, s0, s1, zoom=zoom)
    return pics, sum(im.width * im.height for im in pics) / 1e6, dict(stretch=[s, e], row_y=[y0, y1], tiles=len(boxes), how=how)


def cmd_packet(a):
    rng = random.Random(a.seed); lists = MK.load_lists(a.lists)
    kinds = [k.strip() for k in (a.kinds or "").split(",") if k.strip()]
    asked = asked_places(lists, kinds)
    if a.only:                                                   # H103: only the places named in a file (those an earlier round decided)
        names = set(json.load(open(a.only, encoding="utf-8"))); asked = [x for x in asked if x["name"] in names]
        print(f"places named in {os.path.basename(a.only)}: {len(names)}; found among the open places of the lists: {len(asked)}")
    pages = sorted({x["pname"] for x in asked}, key=lambda n: lists[n]["page"])
    only = None
    if a.ink:                                                    # a place needs its row in the page picture
        import third as TH
        framed = lambda n, i: TH.stretch(lists, n, i) is not None
        left_out = [x for x in asked if not framed(x["pname"], x["i"])]; asked = [x for x in asked if x not in left_out]
        only = {(n, t.get("pg") or n, t["row"], i) for n in pages for i, t in enumerate(lists[n]["tokens"]) if formula_token(t) and framed(n, i)}
        print(f"places asked that the page picture does not place, left out: {len(left_out)}")
    for x, flip in zip(asked, drawn(len(asked), rng)):           # the order of the two is drawn; both are typed out in one way
        pair = [show(signs(x["first"])), show(signs(x["second"]))]
        assert norm(pair[0]) == norm(x["first"]) and norm(pair[1]) == norm(x["second"]), "typing a candidate out changed its signs"
        x["A"], x["B"] = pair[::-1] if flip else pair; x["first_is"] = "B" if flip else "A"
    quota = dict(near=a.near, ends=a.ends, other=a.other, neither=a.neither, third=a.third, style=a.style, **(dict(balance_ends=1) if a.balance_ends else {}))
    groups = None
    if a.even_controls and a.sittings > 1:                       # H100: the sittings are fixed first, by the places asked, and the controls dealt out to them in turn
        per0 = collections.Counter(x["pname"] for x in asked); groups, tot = [[]], 0
        for n in pages:
            if len(groups) < a.sittings and tot >= len(asked) * len(groups) / a.sittings:
                groups.append([])
            groups[-1].append(n); tot += per0[n]
    ctl, unmet, pool = control_places(lists, pages, asked, quota, rng, only=only, groups=groups)
    places = sorted(asked + ctl, key=lambda x: (x["page"], x["i"]))
    for k, x in enumerate(places, 1):
        x["id"] = k
    pics, mp = {}, collections.Counter()
    if a.ink:
        for x in places:
            got = place_pictures(lists, x, a.ink)
            assert got is not None, f"place {x['id']} has no row frame"
            pics[x["id"]], m, x["ink"] = got; x["files"] = [f"place{x['id']:03d}_{j}.png" for j in range(1, len(got[0]) + 1)]
            mp[x["kind"]] += m; mp["all"] += m
    order = sorted(lists, key=lambda n: lists[n]["page"]); md = {}
    for n in pages:
        md[n] = []; page_md(md[n], n, lists, order, pages, places)
    per = collections.Counter(x["pname"] for x in places); sit, tot = [[]], 0       # consecutive pages, about as many places a sitting
    for n in pages:
        if len(sit) < a.sittings and tot >= len(places) * len(sit) / a.sittings:
            sit.append([])
        sit[-1].append(n); tot += per[n]
    sit = groups or sit
    os.makedirs(a.dest, exist_ok=False); folders = {}
    for name in a.readers.split(","):
        for k, group in enumerate(sit, 1):
            fo = name if a.sittings == 1 else f"{name}_{k}"; os.makedirs(f"{a.dest}/{fo}"); folders[fo] = dict(reader=name, pages=group, places=[x["id"] for x in places if x["pname"] in group])
            open(f"{a.dest}/{fo}/pages.md", "w", encoding="utf-8").write("# The pages\n\n" + "\n".join(l for n in group for l in md[n]) + "\n")
            open(f"{a.dest}/{fo}/TASK.md", "w", encoding="utf-8").write(BRIEF_INK if a.ink else BRIEF)
            if a.ink:
                for x in places:
                    if x["pname"] in group:
                        for fn, im in zip(x["files"], pics[x["id"]]):
                            im.save(f"{a.dest}/{fo}/{fn}")
                for fn in ("notation.md", "notation_1.png", "notation_2.png"):
                    shutil.copy(f"{HERE}/config/notation/{fn}", f"{a.dest}/{fo}/{fn}")
    json.dump(dict(seed=a.seed, lists=os.path.abspath(a.lists), quota=quota, ink=a.ink or 0, kinds=kinds, folders=folders, places=places), open(f"{a.dest}/host-only.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    text = "\n".join(l for n in pages for l in md[n]); C = [x for x in places if x["kind"] == "control"]
    assert all(text.count(PLACE.format(x["id"])) == 2 for x in places), "a place must stand once in the text and once in the candidates"
    assert all(x["A"] != x["B"] for x in places), "two candidates typed alike"
    sub = collections.Counter(x["sub"] for x in places)
    print(f"places: {len(places)}: asked {len(asked)} ({sub['long']} of four or more signs, {sub['short']} shorter) on {len(pages)} pages; hidden controls {len(C)}: "
          + ", ".join(f"{k} {sub[k]}" for k in ("near", "ends", "other", "neither", "third", "style")) + f"; not found: {unmet}; on pages inside held-back blocks: {sum(x['page'] in MK.HELD for x in C)}")
    en = [x for x in ctl if x["sub"] == "ends"]
    if en:
        more = sum(len(signs(x["B"] if x["truth"] == "A" else x["A"])) > len(signs(x["A"] if x["truth"] == "A" else x["B"])) for x in en)
        print(f"controls with a changed end: the wrong candidate has a run more at {more}, a run less at {len(en) - more}")
    if a.ink:
        tl = collections.Counter((x["kind"], x["ink"]["tiles"]) for x in places)
        print(f"pictures: {sum(len(x['files']) for x in places)}; megapixels: asked {mp['asked']:.1f}, controls {mp['control']:.1f}, all {mp['all']:.1f}; tiles a place: "
              + ", ".join(f"{k[0]} {k[1]}: {v}" for k, v in sorted(tl.items())) + f"; asked places on pages inside held-back blocks: {sum(x['page'] in MK.HELD for x in asked)}")
    print(f"real changes to draw from: {pool['near']} of up to three signs, {pool['ends']} runs at an end; words in the pages: {len(text.split())}; first reading shown as A at {sum(x['first_is'] == 'A' for x in asked)} of {len(asked)}; "
          f"true formula shown as A at {sum(x['truth'] == 'A' for x in C)} of {sum(x['truth'] in ('A', 'B') for x in C)} controls that have one")
    for fo, v in folders.items():
        print(f"  {fo}: {len(v['pages'])} pages, {len(v['places'])} places, of them controls {sum(x['kind'] == 'control' for x in places if x['id'] in set(v['places']))}, "
              f"words {len(open(f'{a.dest}/{fo}/pages.md', encoding='utf-8').read().split())}")
    look(places)


def page_md(md, n, lists, order, pages, places):
    """The lines of one page: its rows with numbered places, six rows of a neighbouring page that is not in the
    packet for the context, and the two candidates of every place."""
    T = lists[n]["tokens"]; k = order.index(n); at = {x["i"]: x["id"] for x in places if x["pname"] == n}
    prev = order[k - 1] if k and lists[order[k - 1]]["page"] == lists[n]["page"] - 1 and order[k - 1] not in pages else None
    nxt = order[k + 1] if k + 1 < len(order) and lists[order[k + 1]]["page"] == lists[n]["page"] + 1 and order[k + 1] not in pages else None
    md += [f"## Page {lists[n]['page']}", ""]
    if prev:
        md += [f"(the end of page {lists[prev]['page']}, for the context)", ""] + [f"    {lab}: {row_text(lists[prev]['tokens'], idx)}" for lab, idx in rows_in_order(lists[prev]["tokens"], prev)[-6:]] + [""]
    md += [f"    {lab}: {row_text(T, idx, at)}" for lab, idx in rows_in_order(T, n)] + [""]
    if nxt:
        md += [f"(the beginning of page {lists[nxt]['page']}, for the context)", ""] + [f"    {lab}: {row_text(lists[nxt]['tokens'], idx)}" for lab, idx in rows_in_order(lists[nxt]["tokens"], nxt)[:6]] + [""]
    md += [f"Candidates on page {lists[n]['page']}:", ""]
    for x in places:
        if x["pname"] == n:
            md.append(f"    {PLACE.format(x['id'])}  A: {x['A']}   B: {x['B']}")
            if x.get("files"):
                md.append(f"          row l{x['row']:02d}; pictures: " + ", ".join(x["files"]) + f" (stretch enlarged: x {x['ink']['stretch'][0]} to {x['ink']['stretch'][1]}; the row's own ink about y {x['ink']['row_y'][0]} to {x['ink']['row_y'][1]})")
    md.append("")


def look(places):
    """How like the asked pairs the control pairs are (the other worker's lesson of H91: a control that a plain rule
    tells from the work measures nothing): signs that differ, and the length of the longer candidate."""
    from formulas import dist
    band = lambda d: "1" if d == 1 else "2-3" if d <= 3 else "4+"
    size = lambda n: "1-3" if n <= 3 else "4-9" if n <= 9 else "10+"
    broken = lambda f: any(x in LETTER_COMMANDS and (i + 1 >= len(sg) or sg[i + 1] != "{") for sg in [signs(f)] for i, x in enumerate(sg)) or signs(f)[-1] in NEEDS
    for name, sel in (("asked", [x for x in places if x["kind"] == "asked"]), ("controls", [x for x in places if x["kind"] == "control"])):
        D = collections.Counter(); L = collections.Counter()
        print(f"  {name}: candidates with a command that lacks its letter or ends the formula: {sum(broken(x[k]) for x in sel for k in 'AB')}")
        for x in sel:
            a, b = norm(x["A"]), norm(x["B"]); D[band(dist(list(a), list(b)))] += 1; L[size(max(len(a), len(b)))] += 1
        print(f"  {name:8s} {len(sel):3d} | signs that differ: " + ", ".join(f"{k}: {D[k]}" for k in ("1", "2-3", "4+")) + " | longer candidate, signs: " + ", ".join(f"{k}: {L[k]}" for k in ("1-3", "4-9", "10+")))


# ------------------------------------------------------------------------------------------- the answers

def read_answers(path):
    out = {}
    if os.path.exists(path):
        for ln in open(path, encoding="utf-8"):
            c = ln.rstrip("\n").split("\t")
            m = re.fullmatch(r"\D*(\d+)\D*", c[0].strip()) if c else None
            if m and len(c) >= 2:
                c += [""] * (5 - len(c))
                out[int(m.group(1))] = dict(answer=kind_of(c[1]), certainty=c[2].strip(), formula=c[3].strip(), reason=c[4].strip())
    return out


def kind_of(answer):
    a = answer.strip().strip("`.*").strip()
    return a.upper() if a.upper() in ("A", "B") else a.lower() if a.lower() in ("either", "neither") else "no answer"


def judge(dest):
    host = json.load(open(f"{dest}/host-only.json", encoding="utf-8")); places = host["places"]
    folders = host.get("folders") or {n: dict(reader=n) for n in os.listdir(dest) if os.path.isdir(f"{dest}/{n}")}
    ans = collections.defaultdict(dict); sat = collections.defaultdict(dict)
    for fo, v in sorted(folders.items()):                        # a reader's sittings are one reader
        if os.path.exists(f"{dest}/{fo}/answers.tsv"):
            got = read_answers(f"{dest}/{fo}/answers.tsv"); mine = set(v.get("places") or got)
            ans[v["reader"]].update({k: x for k, x in got.items() if k in mine}); sat[v["reader"]][fo] = dict(answers=sum(k in mine for k in got), of=len(mine))
    readers = sorted(ans); score = dict(readers={}, asked=[])
    get = lambda n, x: ans[n].get(x["id"], dict(answer="no answer", certainty="", formula="", reason=""))
    for n in readers:
        syn = [x for x in places if x["kind"] == "control" and x["sub"] in ("near", "ends", "other", "style")]
        nei = [x for x in places if x["kind"] == "control" and x["sub"] == "neither"]; thi = [x for x in places if x["kind"] == "control" and x["sub"] == "third"]
        v = dict(answers=len(ans[n]), of=len(places), sittings=sat[n])
        for tag, sel in (("made", syn), ("third", thi)):
            dec = [x for x in sel if get(n, x)["answer"] in ("A", "B")]
            v[f"{tag}_controls"] = len(sel); v[f"{tag}_decided"] = len(dec); v[f"{tag}_right"] = sum(get(n, x)["answer"] == x["truth"] for x in dec)
            v[f"{tag}_either"] = sum(get(n, x)["answer"] == "either" for x in sel); v[f"{tag}_neither"] = sum(get(n, x)["answer"] == "neither" for x in sel)
        for k in ("near", "ends", "other"):
            dec = [x for x in syn if x["sub"] == k and get(n, x)["answer"] in ("A", "B")]
            v[f"{k}"] = [sum(x["sub"] == k for x in syn), len(dec), sum(get(n, x)["answer"] == x["truth"] for x in dec)]
        v["neither_controls"] = len(nei); v["neither_chose_one"] = sum(get(n, x)["answer"] in ("A", "B") for x in nei)
        v["neither_said_neither"] = sum(get(n, x)["answer"] == "neither" for x in nei)
        v["wrong_controls"] = sorted(x["id"] for x in syn + thi if get(n, x)["answer"] in ("A", "B") and get(n, x)["answer"] != x["truth"])
        score["readers"][n] = v
    for x in places:
        if x["kind"] == "asked":
            score["asked"].append(dict({k: x[k] for k in ("name", "id", "page", "pname", "pg", "row", "ord", "sub", "first", "second", "first_is")},
                                       argument={n: get(n, x) for n in readers}))
    for n in readers:                                            # each sitting by itself, for the record (the rule is on the reader)
        for fo, w in sat[n].items():
            mine = set(folders[fo].get("places") or []); syn = [x for x in places if x["id"] in mine and x["kind"] == "control" and x["sub"] in ("near", "ends", "other", "style")]
            dec = [x for x in syn if get(n, x)["answer"] in ("A", "B")]
            w.update(made_controls=len(syn), made_decided=len(dec), made_right=sum(get(n, x)["answer"] == x["truth"] for x in dec))
            nei = [x for x in places if x["id"] in mine and x["kind"] == "control" and x["sub"] == "neither"]
            w.update(neither_controls=len(nei), neither_chose_one=sum(get(n, x)["answer"] in ("A", "B") for x in nei), places=sorted(mine))
    return places, ans, readers, score


def counts(v, a):
    """The reader counts if it chose at enough of the made controls, chose the true formula at nearly all of those,
    and did not take one of two wrong formulas too often."""
    return v["made_decided"] >= a.min_decided and v["made_right"] >= a.share * v["made_decided"] and v["neither_chose_one"] <= a.max_forced


def ends_rule(rows, places, answers, limit=2):
    """Where the two typings differ in where the formula ends, a reader can err in two directions: take a run that is
    not there, or leave one off that is.  The controls with a changed end measure each by itself: if the reader chose
    the longer wrong candidate at `limit` or more of them, none of its choices of a longer typing is acted on, and
    likewise for the shorter (H100).  answers: {place id: 'A', 'B', …} of one reader.
    -> ({'longer': wrong choices, 'shorter': …, 'longer_controls': n, 'shorter_controls': n}, rows held back)."""
    ln = lambda x, k: len(signs(x[k]))
    st = dict(longer=0, shorter=0, longer_controls=0, shorter_controls=0)
    for x in places:
        if x["kind"] == "control" and x["sub"] == "ends":
            wrong = "B" if x["truth"] == "A" else "A"; d = "longer" if ln(x, wrong) > ln(x, x["truth"]) else "shorter"
            st[d + "_controls"] += 1; st[d] += answers.get(x["id"]) == wrong
    by_id = {x["id"]: x for x in places}; held = []
    for r in rows:
        x = by_id[r["id"]]; a = answers.get(r["id"])
        if a in ("A", "B") and ln(x, "A") != ln(x, "B"):
            d = "longer" if ln(x, a) > ln(x, "B" if a == "A" else "A") else "shorter"
            if st[d] >= limit:
                held.append((r, d))
    return st, held


def extra_runs(tokens, pname, i, first, second):
    """Where the second reading has more at an end than the first: [(side, the run's signs, what stands next to it in
    the first reading's row: 'edge', 'word', 'unread', 'formula', or 'same formula' where the neighbouring formula
    shares half or more of the run's signs in a row, also the formula behind a comma or one unread place; 'same
    word' where a word next to it does (a list label)].  Printing the second reading at such a run would put ink
    into the text twice (H100; the two places that the first version of this check let through: H107)."""
    import difflib
    from formulas import fnorm
    a, b = fnorm(first) or [], fnorm(second) or []
    if len(b) <= len(a):
        return []
    blocks = [m for m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks() if m.size]
    left = blocks[0].b if blocks else 0; right = len(b) - (blocks[-1].b + blocks[-1].size) if blocks else 0
    t = tokens[i]; out = []
    for side, run, step in (("left", b[:left], -1), ("right", b[len(b) - right:] if right else [], 1)):
        if not run:
            continue
        j = i + step
        while 0 <= j < len(tokens) and tokens[j].get("struck"):
            j += step
        here = lambda j: tokens[j] if 0 <= j < len(tokens) and (tokens[j].get("pg") or pname) == (t.get("pg") or pname) and tokens[j]["row"] == t["row"] else None
        shared = lambda text: difflib.SequenceMatcher(None, run, fnorm(text) or [], autojunk=False).find_longest_match(0, len(run), 0, len(fnorm(text) or [])).size
        nb = here(j)
        if nb is None:
            kind = "edge"
        elif formula_token(nb):
            ov = shared(nb["text"]); kind = "same formula" if ov >= 1 and 2 * ov >= len(run) else "formula"
        else:
            kind = "unread" if "⟨" in nb["text"] or MK.MARK in nb["text"] else "word"
            if kind == "word" and "$" not in nb["text"] and (ov := shared(f"${nb['text']}$")) >= 1 and 2 * ov >= len(run):
                kind = "same word"                                # a list label that one reader typed into the formula (H107)
            elif kind == "unread" or re.fullmatch(r"[,;.:]+", nb["text"].strip()):
                j += step                                         # past a comma or one unread place (H107: the next formula stood there)
                while 0 <= j < len(tokens) and tokens[j].get("struck"):
                    j += step
                far = here(j)
                if far is not None and formula_token(far) and (ov := shared(far["text"])) >= 1 and 2 * ov >= len(run):
                    kind = "same formula"
        out.append((side, run, kind))
    return out


def sitting_counts(w, a):
    """A sitting counts by itself (H100, after H99: one sitting of a reader was cautious and one was not): it chose at
    half or more of its controls with a true candidate, and of all its controls it answered at most `per_sitting`
    wrongly (a wrong candidate chosen, or one of two wrong ones taken)."""
    wrong = (w["made_decided"] - w["made_right"]) + w["neither_chose_one"]
    return 2 * w["made_decided"] >= w["made_controls"] and wrong <= a.per_sitting


def decide(row, counting, ink=False, min_cert=80):
    """What the edition does at a place.  The argument ranks two readings that each have a reader of the ink; it
    lifts no doubt.  Only where every counting reader requires the second reading is that one printed, as doubtful.
    With the ink (H99): a reader who had both typings, the argument and the photograph has looked at the spot where
    they differ; where every counting reader finds the first reading there with certainty min_cert or more, the
    doubt mark comes off; the second reading found so is printed, as doubtful."""
    if not counting:
        return "as it was", "no reader counts" if ink else "no reader of the argument counts"
    cert = lambda n: int(str(row["argument"][n].get("certainty", "")).strip()) if str(row["argument"][n].get("certainty", "")).strip().isdigit() else 0
    if ink:
        got = {("first" if row["argument"][n]["answer"] == row["first_is"] else "second") if row["argument"][n]["answer"] in ("A", "B") else row["argument"][n]["answer"] for n in counting}
        sure = all(cert(n) >= min_cert for n in counting)
        if got == {"first"}:
            return (FIRST_SEEN, "the reader found the first reading in the ink") if sure else ("as it was", f"the reader found the first reading in the ink, with certainty under {min_cert}")
        if got == {"second"}:
            return ("second reading printed, as doubtful", "the reader found the second reading in the ink") if sure else ("as it was", f"the reader found the second reading in the ink, with certainty under {min_cert}")
        if got == {"neither"}:
            return "as it was", "the reader found another formula in the ink than both"
        if got == {"either"}:
            return "as it was", "the photograph does not decide"
        return "as it was", "no answer" if got == {"no answer"} else "the readers differ"
    got = {("first" if row["argument"][n]["answer"] == row["first_is"] else "second") if row["argument"][n]["answer"] in ("A", "B") else row["argument"][n]["answer"] for n in counting}
    if got == {"second"}:
        return "second reading printed, as doubtful", "the argument requires the second reading and rules out the first"
    if got == {"first"}:
        return "as it was", "the argument requires the first reading" + ("" if row["sub"] == "short" else "; the formula stays marked as doubtful, since the two readers of the ink differ")
    if got == {"neither"}:
        return "as it was", "the argument fits neither reading"
    if got == {"either"}:
        return "as it was", "the argument does not decide"
    return "as it was", "no answer" if got == {"no answer"} else "the readers of the argument differ"


def name_rule(rows, readers, counting):
    """Places that differ in the alphabet of letters alone are, after the style rule, one name typed as a group and
    repeated down a page: one decision, not as many as there are rows.  They are acted on only if every counting
    reader chose the true alphabet at 3 or more of the alphabet controls, at least once in each direction, and its
    answers at these places are one and the same at five in six or more, with none for the other side (H99, rule 3).
    -> (the rows of the name, met, why not)."""
    from formulas import differ_in
    name = [r for r in rows if differ_in(r["first"], r["second"])[0] == "style"]
    if not name or not counting:
        return name, bool(name) and bool(counting), "no reader counts"
    for n in counting:
        v = readers[n]
        if not (v.get("style", [0, 0, 0])[2] >= 3 and v.get("style_true_german", [0, 0])[1] >= 1 and v.get("style_true_latin", [0, 0])[1] >= 1):
            return name, False, "the reader did not choose the true alphabet at enough of the alphabet controls"
        side = collections.Counter(("first" if r["argument"][n]["answer"] == r["first_is"] else "second") for r in name if r["argument"][n]["answer"] in ("A", "B"))
        top = max(side.values(), default=0)
        if len(side) > 1 or 6 * top < 5 * len(name):
            return name, False, "the reader's answers at the rows of the one name are not one and the same"
    return name, True, ""


def cmd_score(a):
    places, ans, readers, score = judge(a.dest)
    for n in readers:
        v = score["readers"][n]
        print(f"{n}: answers {v['answers']} of {v['of']}; made controls: chose at {v['made_decided']} of {v['made_controls']}, the true formula at {v['made_right']} "
              f"(near {v['near'][2]}/{v['near'][1]} of {v['near'][0]}, ends {v['ends'][2]}/{v['ends'][1]} of {v['ends'][0]}, other {v['other'][2]}/{v['other'][1]} of {v['other'][0]}; "
              f"either {v['made_either']}, neither {v['made_neither']}); both wrong: chose one at {v['neither_chose_one']} of {v['neither_controls']} (said neither at {v['neither_said_neither']}); "
              f"pairs a third look settled: chose at {v['third_decided']} of {v['third_controls']}, as the third look at {v['third_right']}")
        for fo, w in v["sittings"].items():
            print(f"    {fo}: answers {w['answers']} of {w['of']}; made controls: chose at {w['made_decided']} of {w['made_controls']}, the true formula at {w['made_right']}")
    counting = [n for n in readers if counts(score["readers"][n], a)]
    if a.per_sitting is not None:                                # H100: the gate is on each sitting; a reader counts with any sitting that does
        for n in readers:
            for fo, w in score["readers"][n]["sittings"].items():
                w["counts"] = sitting_counts(w, a)
        counting = [n for n in readers if any(w["counts"] for w in score["readers"][n]["sittings"].values())]
    ink = bool(json.load(open(f"{a.dest}/host-only.json", encoding="utf-8")).get("ink"))
    for n in readers if ink else []:                             # the alphabet controls, by the true letter's alphabet
        st = [x for x in places if x["kind"] == "control" and x["sub"] == "style"]; g = lambda x: ans[n].get(x["id"], {}).get("answer")
        fr = lambda x, side: (x["A"] if (x["truth"] == "A") == side else x["B"]).count("\\mathfrak")      # German letters of the true (side) or the wrong candidate
        true_german = lambda x: fr(x, True) > fr(x, False)
        v = score["readers"][n]; v["style"] = [len(st), sum(g(x) in ("A", "B") for x in st), sum(g(x) == x["truth"] for x in st)]
        v["style_true_german"] = [sum(true_german(x) for x in st), sum(g(x) == x["truth"] for x in st if true_german(x))]
        v["style_true_latin"] = [sum(not true_german(x) for x in st), sum(g(x) == x["truth"] for x in st if not true_german(x))]
        print(f"    {n}: alphabet controls: chose at {v['style'][1]} of {v['style'][0]}, the true one at {v['style'][2]} (true letter German: {v['style_true_german'][1]} of {v['style_true_german'][0]}; Latin: {v['style_true_latin'][1]} of {v['style_true_latin'][0]})")
    print("counting readers" + ("" if ink else " of the argument") + ":", ", ".join(counting) or "none")
    tally = collections.Counter()
    for row in score["asked"]:
        row["decision"], row["why"] = decide(row, counting, ink=ink, min_cert=a.min_cert)
    if a.per_sitting is not None:                                # each sitting gated by itself: the places of one that fails stay as they were
        failed = set()
        for n in counting:
            for fo, w in score["readers"][n]["sittings"].items():
                print(f"    {fo}: controls with a true candidate: chose at {w['made_decided']} of {w['made_controls']}, the true one at {w['made_right']}; both wrong: took one at "
                      f"{w['neither_chose_one']} of {w['neither_controls']}; the sitting {'counts' if w['counts'] else 'does NOT count'}")
                if not w["counts"]:
                    failed |= set(w["places"])
        for row in score["asked"]:
            if row["id"] in failed:
                row["decision"], row["why"] = "as it was", "the sitting that had this place did not pass its controls"
    if a.ends_rule is not None:                                  # the two directions of an end, each measured by its own controls
        for n in counting:
            st, held = ends_rule(score["asked"], places, {k: v["answer"] for k, v in ans[n].items()}, a.ends_rule)
            score["readers"][n]["ends_rule"] = st
            print(f"    {n}: controls with a changed end: took a run that is not there at {st['longer']} of {st['longer_controls']}, left one off that is there at {st['shorter']} of {st['shorter_controls']}; "
                  f"choices not acted on for that: {len(held)}")
            for row, d in held:
                if row["decision"] != "as it was":
                    row["decision"], row["why"] = "as it was", f"the reader chose the {d} typing, and at the controls it chose a wrong {d} one too often"
    if a.no_doubles:                                             # a longer second reading whose extra run already stands in the text as the next formula is not printed
        lists = MK.load_lists(json.load(open(f"{a.dest}/host-only.json", encoding="utf-8"))["lists"]); by_id = {x["id"]: x for x in places}; nb = collections.Counter(); held = 0
        for row in score["asked"]:
            x = by_id[row["id"]]; runs = extra_runs(lists[x["pname"]]["tokens"], x["pname"], x["i"], row["first"], row["second"])
            if row["decision"].startswith("second"):
                nb.update(k for _, _, k in runs)
                if any(k in ("same formula", "same word") for _, _, k in runs):
                    row["decision"], row["why"] = "as it was", "the reader found the second reading in the ink; not printed, because its extra run stands in the text as the next formula"; held += 1
        print("    second readings to print: what stands next to their extra runs in the first reading: " + (", ".join(f"{k} {v}" for k, v in sorted(nb.items())) or "no run")
              + f"; not printed for a run that stands in the text already: {held}")
    if ink:
        name, met, why_not = name_rule(score["asked"], score["readers"], counting)
        score["name_rule"] = dict(places=len(name), met=met, why_not=why_not)
        if name:
            print(f"places that differ in the alphabet of one name: {len(name)}; the rule for a name is {'met' if met else 'not met: ' + why_not}")
        for row in name if not met else []:
            row["decision"], row["why"] = "as it was", "one name on several rows: " + why_not
    for row in score["asked"]:
        held = "pages of held-back blocks" if row["page"] in MK.HELD else "other pages"
        tally[(row["sub"], row["why"].split(";")[0])] += 1; tally[(held, row["decision"])] += 1
    score["counting"] = counting; score["ink"] = ink
    json.dump(score, open(f"{a.dest}/score.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    for k, v in sorted(tally.items()):
        print("  " + " | ".join(k) + f": {v}")
    if a.controls:
        for x in places:
            if x["kind"] == "control" and x["page"] not in MK.HELD:
                print(f"  {x['id']:>3} p{x['page']:03d} l{x['row']:02d} ({x['sub']}) A {x['A']} | B {x['B']} | true: {x['truth']} | " +
                      " | ".join(f"{n}: {ans[n].get(x['id'], {}).get('answer', '-')} ({ans[n].get(x['id'], {}).get('certainty', '-')})" for n in readers))


def confirm(rows, outcomes, name_rows=()):
    """A second round by a reader of another make over the places earlier rounds decided.  rows: the asked rows of
    this round's score (answer, certainty, and the why of a sitting that failed); outcomes: {path: outcome}.
    A decision stands where the reader chose the same typing ("confirmed") or said `either`; it is taken back where
    the reader chose the other typing or `neither`.  A place of a sitting that failed its controls, or one that was
    not asked again, is "not checked" and stands.  One name on several rows (H99) is one decision: taken back on
    every row if it is taken back on one.  -> [dict(name, outcome, earlier, now, certainty, status, why)]"""
    by = {r["name"]: r for r in rows}; out = []
    for path, o in outcomes.items():
        for x in o["places"]:
            if x["decision"] not in ("second reading printed, as doubtful", FIRST_SEEN):
                continue
            earlier = "first" if x["decision"] == FIRST_SEEN else "second"; r = by.get(x["name"])
            if r is None:
                out.append(dict(name=x["name"], outcome=path, earlier=earlier, now="not asked", certainty=None, status="not checked", why="not asked again")); continue
            n = next(iter(r["argument"])); v = r["argument"][n]; a = v.get("answer", "no answer")
            now = ("first" if a == r["first_is"] else "second") if a in ("A", "B") else a
            cert = int(str(v.get("certainty", "")).strip()) if str(v.get("certainty", "")).strip().isdigit() else None
            if r.get("why") == "the sitting that had this place did not pass its controls" or now == "no answer":
                st, why = "not checked", "the second reader's sitting did not pass its controls" if now != "no answer" else "no answer of the second reader"
            elif "at the controls it chose a wrong" in (r.get("why") or ""):       # the ends rule of H100: this reader's choices of that direction are not used
                st, why = "not checked", "the second reader took a wrong candidate of that length too often at its controls"
            elif now == earlier:
                st, why = "confirmed", "a reader of another make chose the same typing"
            elif now == "either":
                st, why = "stands", "for a reader of another make the photograph does not decide"
            else:
                st, why = "taken back", "a reader of another make " + ("found another formula than both" if now == "neither" else f"chose the {now} reading")
            out.append(dict(name=x["name"], outcome=path, earlier=earlier, now=now, certainty=cert, status=st, why=why))
    names = {r["name"] for r in name_rows}
    if any(c["status"] == "taken back" for c in out if c["name"] in names):
        for c in out:
            if c["name"] in names and c["status"] != "taken back":
                c["status"], c["why"] = "taken back", "one name on several rows, and a reader of another make chose otherwise on one of them"
    return out


def cmd_confirm(a):
    score = json.load(open(f"{a.dest}/score.json", encoding="utf-8")); readers = sorted(score["readers"])
    assert len(readers) == 1, "one reader a round"
    outcomes = {os.path.relpath(os.path.abspath(p), HERE): json.load(open(p, encoding="utf-8")) for p in a.rounds}
    name, _, _ = name_rule(score["asked"], score["readers"], score["counting"]) if score.get("ink") else ([], True, "")
    C = confirm(score["asked"], outcomes, name_rows=name); T = collections.Counter()
    for c in C:
        rnd = (re.search(r"arbiter_ink_(h\d+)", c["outcome"]) or [None, "?"])[1].upper(); held = "pages of held-back blocks" if int(c["name"][1:4]) in MK.HELD else "other pages"
        for k in (("all", c["status"]), (rnd, c["status"]), ("earlier " + c["earlier"], c["status"]), ("earlier " + c["earlier"], "now " + c["now"]), (held, c["status"]),
                  ("certainty of the second reader", c["status"], "80 or more" if (c["certainty"] or 0) >= 80 else "under 80")):
            T[k] += 1
    for k, v in sorted(T.items()):
        print("  " + " | ".join(k) + f": {v}")
    json.dump(dict(round=a.round, model=MK.MODELS.get(readers[0], readers[0]), reader=readers[0], counting=score["counting"], places=C),
              open(a.out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"{a.out}: {len(C)} decided places; taken back {sum(c['status'] == 'taken back' for c in C)}")


# ------------------------------------------------------------------------------------------- into the edition

def apply_outcome(tokens, pname, places, by=BY):
    """A page's token list with the outcome: where the second reading is printed, the token takes its typing and
    keeps the first under `arbiter.was`; a short formula gets certainty 70, so that it is printed as doubtful
    like the long ones.  A place is found by its row and its number among the row's typed formulas, and only if
    the first reading still stands there.  -> (tokens, names of the places changed)."""
    out = [dict(t) for t in tokens]; done = []
    for t in out:
        if (t.get("seen") or {}).get("by") == by:                # a second run of the same round marks the same; another round's marks stay
            t.pop("seen")
    for x in places:
        if x["pname"] != pname or x["decision"] not in ("second reading printed, as doubtful", FIRST_SEEN):
            continue
        cand = [i for i, t in enumerate(tokens) if formula_token(t) and (t.get("pg") or pname) == x["pg"] and t["row"] == x["row"] and ordinal(tokens, pname, i) == x["ord"]]
        if len(cand) != 1 or norm(tokens[cand[0]]["text"]) != norm(x["first"]) or now_the_same(tokens[cand[0]]):
            continue
        t = out[cand[0]]
        if x["decision"] == FIRST_SEEN:                          # collate.settled: the formula is printed plain
            t["seen"] = dict(settles=True, name=x["name"], by=by); done.append(x["name"]); continue
        t["arbiter"] = dict(was=t["text"], name=x["name"], by=by); t["text"] = x["second"]
        if x["sub"] == "short":
            t["cert"] = min(t["cert"], 70)
        done.append(x["name"])
    return out, done


def now_the_same(t):
    """The two typings at a place that a round asked about are the same signs, divided differently (H107: the
    comparison of the two readers joins a formula with a comma, a label or a formula next to it): there is
    nothing to choose, and the round's outcome is not applied there."""
    return bool((t.get("second") or {}).get("same"))


def taken_back(out, check, rel):
    """The outcome of a round (rel: its file, from the repository's root) after a reader of another make has looked
    at its decided places (`confirm`): a place where that reader chose otherwise is as it was before the round, and
    the table says so.  -> (outcome, note)."""
    if not check:
        return out, None
    by = {x["name"]: x for x in check["places"] if x["outcome"] == rel}
    if not by:
        return out, None
    places = []
    for x in out["places"]:
        c = by.get(x["name"])
        if c is None:
            places.append(x)
        elif c["status"] == "taken back":
            places.append(dict(x, decision="as it was", why=x["why"] + f"; taken back: {c['why']} ({check['round']})"))
        else:
            places.append(dict(x, why=x["why"] + f"; {c['why']} ({check['round']})"))
    n = collections.Counter(c["status"] for c in by.values())
    return dict(out, places=places), dict(round=check["round"], model=check["model"], looked_at=len(by), confirmed=n["confirmed"], taken_back=n["taken back"], other=len(by) - n["confirmed"] - n["taken back"])


def cmd_apply(a):
    out = json.load(open(a.outcome, encoding="utf-8")); n = 0
    out, note = taken_back(out, json.load(open(a.without, encoding="utf-8")) if a.without and os.path.exists(a.without) else None, a.as_round or os.path.relpath(os.path.abspath(a.outcome), HERE))
    for d in a.lists:
        for f in sorted(glob.glob(f"{d}/*.json")):
            A = json.load(open(f, encoding="utf-8")); pname = os.path.basename(f)[:-5]
            mine = [x for x in out["places"] if x["pname"] == pname]
            if not mine or "tokens" not in A:
                continue
            same = {x["name"] for x in mine for i, t in enumerate(A["tokens"]) if formula_token(t) and (t.get("pg") or pname) == x["pg"] and t["row"] == x["row"]
                    and ordinal(A["tokens"], pname, i) == x["ord"] and norm(t["text"]) == norm(x["first"]) and now_the_same(t)}
            mine = [dict(x, why=x["why"] + "; not applied: the two typings are the same signs, divided differently (H107)") if x["name"] in same else x for x in mine]
            A["tokens"], done = apply_outcome(A["tokens"], pname, mine, by=a.by)
            rec = dict(by=a.by, readers=out["readers"], counting=out["counting"], ink=bool(out.get("ink")), **(dict(checked=note) if note else {}),
                       places=[{k: x.get(k) for k in ("name", "row", "pg", "ord", "sub", "first", "second", "first_is", "argument", "decision", "why")} | dict(found=x["name"] in done) for x in mine])
            if out.get("ink") and (A.get("arbiter_ink") or rec)["by"] != a.by:      # a page with places of two rounds: one section a round
                A["arbiter_ink_more"] = [r for r in A.get("arbiter_ink_more") or [] if r["by"] != a.by] + [rec]
            else:
                A["arbiter_ink" if out.get("ink") else "arbiter"] = rec
            json.dump(A, open(f, "w", encoding="utf-8"), ensure_ascii=False); n += len(done)
    print(f"{n} formulas changed or settled in the lists ({sum(x['decision'] == 'second reading printed, as doubtful' for x in out['places'])} to change, "
          f"{sum(x['decision'] == FIRST_SEEN for x in out['places'])} first readings found in the ink)")


def arbiter_section(A, ink=False, rec=None):
    """The section of a page file on its formulas that two readers typed differently (cmd_edition of collate.py);
    ink: the section of the round in which the reader had the photographs too (H99)."""
    R = rec or A.get("arbiter_ink" if ink else "arbiter")
    if not R:
        return []
    rnd = (re.search(r"\((H\d+)\)", R.get("by") or "") or [None, "H99"])[1]
    cell = lambda x: str(x).replace("|", "\\|").replace("\n", " ")
    rd = R["readers"]; names = sorted(rd); M = lambda n: MK.MODELS.get(n, n)

    def said(x, n):
        v = (x.get("argument") or {}).get(n) or {}; a = v.get("answer", "no answer")
        w = ("first" if a == x["first_is"] else "second") if a in ("A", "B") else a
        return f"{w} ({v.get('certainty', '')})" + (f": {cell(v['formula'])}" if a == "neither" and v.get("formula", "-") not in ("", "-") else "")

    rows = ["| row | first reading | second reading | " + " | ".join(f"{M(n)}, {'argument and photograph' if ink else 'from the argument'}" for n in names) + " | printed | |", "|---|---|---|" + "---|" * len(names) + "---|---|"]
    for x in R["places"]:
        printed = "second" if x["decision"].startswith("second") and x["found"] else "first, plain" if x["decision"] == FIRST_SEEN and x["found"] else "first"
        rows.append(f"| l{x['row']:02d} | {cell(x['first'])} | {cell(x['second'])} | " + " | ".join(said(x, n) for n in names) + f" | {printed} | {cell(x['why'])} |")
    c = collections.Counter(("second" if x["decision"].startswith("second") and x["found"] else "first") for x in R["places"])
    ctl = "; ".join(f"{M(n)} chose at {rd[n]['made_decided']} of {rd[n]['made_controls']} pairs of a true and a made-up formula, the true one at {rd[n]['made_right']}, "
                    f"and took one of two made-up formulas at {rd[n]['neither_chose_one']} of {rd[n]['neither_controls']}" for n in names)
    if ink:
        plain = sum(x["decision"] == FIRST_SEEN and x["found"] for x in R["places"])
        return ["## Formulas that two readers typed differently, before a reader with the argument and the photograph" + (f", a further round ({rnd})" if rec else ""), "",
                f"Where the collator and the second formula reader typed different formulas at a place of this page, a reader ({', '.join(M(n) for n in names)}) who had the typed pages "
                "and enlarged photographs of the place was shown the two, in an order drawn at random and without whose they are.  The reader works out from the text where the two "
                "differ and what the argument needs there, then looks at that spot in the ink, and answers with the one the ink has, `either` (the photograph does not decide) or "
                f"`neither` (the ink has another formula) (`scripts/ms1927/arbiter.py`, notebook {rnd}).  **Where the reader finds the first reading in the ink with certainty 80 or "
                "more, the formula is printed plain; where it finds the second, the second is printed, as doubtful; everything else stays as it was.**  "
                f"On this page: {len(R['places'])} places, the first reading printed plain at {plain}, the second reading printed at {c['second']}.  Hidden controls of the round: " + ctl + "."
                + (f"  **A reader of another make ({R['checked']['model']}) then looked at the places this round had decided, in the same way and with controls of its own "
                   f"(notebook {R['checked']['round']}): a decision stands where that reader chose the same typing or said `either`, and is taken back where it chose the other "
                   "typing or `neither`** (last column)." if R.get("checked") else ""), ""] + rows + [""]
    return ["## Formulas that two readers typed differently, before a reader of the argument", "",
            f"Where the collator and the second formula reader typed different formulas at a place of this page, a reader ({', '.join(M(n) for n in names)}) who had the typed pages "
            "and no photograph was shown the two, in an order drawn at random and without whose they are, and asked which one the sentence and the argument require: one of them, "
            "`either` (the argument does not decide) or `neither` (`scripts/ms1927/arbiter.py`, notebook H92).  **The argument ranks two readings that each have a reader of the ink "
            "behind it; it lifts no doubt.  Where it requires the second reading and rules out the first, the second is printed, as doubtful; everything else stays as it was.**  "
            f"On this page: {len(R['places'])} places, the second reading printed at {c['second']}.  Hidden controls of the round: " + ctl + ".", ""] + rows + [""]


def cmd_check(a):
    """Evaluator.  Opens the transcription; prints sums over the held-back blocks and nothing else."""
    import collate as C
    host = json.load(open(f"{a.dest}/host-only.json", encoding="utf-8")); score = json.load(open(f"{a.dest}/score.json", encoding="utf-8"))
    lists = MK.load_lists(host["lists"])
    C.setup(f"{HERE}/data/ms1927/N79", f"{HERE}/annotations/ms1927/collation/edition_map.json", key=True)
    T = collections.Counter(); applied = 0
    for b in MK.BLOCKS:
        if b not in C.a.nums or str(b) not in C.a.fkey:
            continue
        pg = C.block_pages(b); read = {n for n in pg if n in lists}
        if not read:
            continue
        A0 = {n: (lists[n]["tokens"] if n in lists else []) for n in pg}; A1 = {}
        for n in pg:
            A1[n], done = apply_outcome(A0[n], n, score["asked"]) if n in lists else ([], []); applied += len(done)
        f0, f1 = C.formulas(b, A0, read)[0], C.formulas(b, A1, read)[0]
        T["blocks"] += 1; T["pages"] += len(read)
        for k in ("n", "exact", "off", "unread", "extra", "wrong", "symbols"):
            T[f"{k} before"] += f0.get(k, 0); T[f"{k} after"] += f1.get(k, 0)
    print(f"held-back blocks with pages of the edition: {T['blocks']} ({T['pages']} pages); formulas changed or settled by the outcome on them: {applied}")
    for k in ("n", "exact", "off", "unread", "extra", "wrong", "symbols"):
        print(f"  formulas, {k}: {T[k + ' before']} -> {T[k + ' after']}")
    ok = T["exact after"] >= T["exact before"]
    print("gate (no formula that agreed with the transcription symbol for symbol is lost):", "met" if ok else "NOT met")
    json.dump(dict(T, gate_met=ok, changed=applied), open(f"{a.dest}/check.json", "w", encoding="utf-8"), indent=1)


def cmd_publish(a):
    os.makedirs(a.out, exist_ok=True)
    host = json.load(open(f"{a.dest}/host-only.json", encoding="utf-8")); score = json.load(open(f"{a.dest}/score.json", encoding="utf-8"))
    with open(f"{a.out}/places.tsv", "w", encoding="utf-8") as f:
        f.write("number\tpage\tphoto side\trow\tkind\tA\tB\ttrue (controls)\tfirst reading shown as (asked)\tphoto side the row's ink is on\n")
        for x in host["places"]:
            f.write("\t".join(str(v) for v in (x["id"], x["page"], x["pname"], x["row"], ("asked: " + x["name"]) if x["kind"] == "asked" else "control, " + x["sub"], x["A"], x["B"],
                                               x.get("truth", "-"), x.get("first_is", "-"), x.get("pg") or x["pname"])) + "\n")
    readers = sorted(score["readers"]); folders = sorted(fo for n in readers for fo in score["readers"][n]["sittings"])
    for fo in folders:
        os.makedirs(f"{a.out}/{fo}", exist_ok=True)
        for name in ("answers.tsv", "pages.md"):
            shutil.copy(f"{a.dest}/{fo}/{name}", f"{a.out}/{fo}/{name}")
    shutil.copy(f"{a.dest}/{folders[0]}/TASK.md", f"{a.out}/TASK.md")
    out = dict(applied_to_the_edition=bool(a.applied), ink=bool(score.get("ink")), readers={n: dict({"model": MK.MODELS.get(n, n)}, **score["readers"][n]) for n in readers}, counting=score["counting"],
               places=[{k: x.get(k) for k in ("name", "id", "page", "pname", "pg", "row", "ord", "sub", "first", "second", "first_is", "argument", "decision", "why")} for x in score["asked"]])
    json.dump(out, open(f"{a.out}/outcome.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    if os.path.exists(f"{a.dest}/check.json"):
        shutil.copy(f"{a.dest}/check.json", f"{a.out}/check.json")
    print(f"{a.out}: {len(host['places'])} places, {len(readers)} readers;", dict(collections.Counter(x["decision"] for x in out["places"])))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0]); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("packet"); p.add_argument("lists"); p.add_argument("dest"); p.add_argument("--seed", type=int, default=92); p.add_argument("--readers", default="opus")
    p.add_argument("--sittings", type=int, default=2)
    for k, v in (("near", 12), ("ends", 8), ("other", 8), ("neither", 6), ("third", 6), ("style", 0)):
        p.add_argument(f"--{k}", type=int, default=v)
    p.add_argument("--ink", type=float, default=0, help="with photographs of every place, enlarged so many times (1.5)")
    p.add_argument("--kinds", help="ask only long places whose typings differ in these ways, comma-separated: signs, style, ends, ends and style")
    p.add_argument("--balance-ends", action="store_true", help="of the controls with a changed end, as many with a run more as with a run less (H100)")
    p.add_argument("--even-controls", action="store_true", help="divide the pages between the sittings by the places asked and deal the controls out to the sittings in turn (H100)")
    p.add_argument("--only", help="a JSON list of place names: ask only these (the places an earlier round decided, H103)")
    p.set_defaults(f=cmd_packet)
    p = sub.add_parser("score"); p.add_argument("dest"); p.add_argument("--controls", action="store_true"); p.add_argument("--min-decided", type=int, default=15)
    p.add_argument("--share", type=float, default=0.9); p.add_argument("--max-forced", type=int, default=2)
    p.add_argument("--min-cert", type=int, default=80, help="with the ink: the certainty from which an answer A or B is acted on")
    p.add_argument("--per-sitting", type=int, default=None, help="gate each sitting by itself: how many of its controls it may answer wrongly (H100)")
    p.add_argument("--ends-rule", type=int, default=None, help="from so many wrong choices of a longer (shorter) candidate at the end controls, no choice of a longer (shorter) typing is acted on (H100)")
    p.add_argument("--no-doubles", action="store_true", help="do not print a longer second reading whose extra run stands in the text as the next formula (H100)")
    p.set_defaults(f=cmd_score)
    p = sub.add_parser("check"); p.add_argument("dest"); p.set_defaults(f=cmd_check)
    p = sub.add_parser("apply"); p.add_argument("outcome"); p.add_argument("lists", nargs="+"); p.add_argument("--by", default=BY)
    p.add_argument("--without", help="the file of `confirm`: decisions a reader of another make did not confirm are taken back (H103)")
    p.add_argument("--as-round", help="the outcome's path as the file of `confirm` names it, if the outcome is read from elsewhere"); p.set_defaults(f=cmd_apply)
    p = sub.add_parser("confirm"); p.add_argument("dest"); p.add_argument("--rounds", nargs="+", required=True, help="the outcome files of the rounds whose decisions were asked again")
    p.add_argument("--out", required=True); p.add_argument("--round", default="H103"); p.set_defaults(f=cmd_confirm)
    p = sub.add_parser("publish"); p.add_argument("dest"); p.add_argument("out"); p.add_argument("--applied", action="store_true"); p.set_defaults(f=cmd_publish)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
