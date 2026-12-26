"""A third look at one letter (H15 in notes/NOTEBOOK.md).

Where the collator and the second formula reader type different letters at three or more places of one page, that
is one question.  A judge gets the rows with the letter blanked, the two candidates in an order drawn at random,
and rows of the same manuscript where both readers typed each candidate.

    letters.py pairs LISTS [LISTS ...] [--min 3]            counts of such letter pairs (no reader, no text)
    letters.py planted OUT KEY.json [--judges 3] [--one-sided]   the test: planted questions on 1929/30 rows, key apart
                                                            (--one-sided: one candidate without reference rows;
                                                            --blind: the judge is not shown the typed row)
    letters.py score KEY.json FOLDER [FOLDER ...]           judges' answers against the key of the planted test
    letters.py packet OUT KEY.json RUN:LISTS [...] [--blind]   the stage: one question per letter pair and page, key apart
                                                            (--blind: no typed row; only rows that hold the pair nowhere else)
    letters.py apply KEY.json ANSWERS LISTS [...] --by M    the verdicts into the lists (token["third"], list["third_look"])

LISTS are folders of collated token lists with the second reading (collate.py apply, then formula_check.py).
Test pages of 1929/30 are never used.
"""
import collections, difflib, json, os, random, re, sys
HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [f"{HERE}/src", f"{HERE}/scripts"]
from formulas import fnorm, macros_of, expand  # noqa: E402

TEST = {25, 45, 64, 85, 91, 113}
GREEK = "alpha|beta|gamma|delta|varphi|phi|psi|chi|omega|xi|eta|pi|rho|sigma|tau|lambda|mu|nu|theta|zeta|kappa|epsilon|varepsilon|Gamma|Delta|Phi|Psi|Omega|Sigma|Lambda|Pi|Theta|Xi"
LETTER = re.compile(rf"[A-Za-z]|FR[A-Za-z]|SC[A-Za-z]|\\({GREEK})")
BOX = "☐"


def tex_of(sym):
    """a symbol of formulas.fnorm as the readers type it"""
    return f"\\mathfrak{{{sym[2]}}}" if sym.startswith("FR") else f"\\mathcal{{{sym[2]}}}" if sym.startswith("SC") else sym


def kind(u, v):
    if u[-1] == v[-1] and len(u) != len(v): return "one letter, two alphabets"
    if u[:2] == v[:2] == "FR": return "two German letters"
    if (u[0] == "\\") != (v[0] == "\\"): return "Greek against Latin"
    return "two other letters"


def letter_pairs(a, b):
    """(letter of a, letter of b) at the places where two symbol lists differ by a letter for a letter"""
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "replace" and i2 - i1 == j2 - j1:
            for u, v in zip(a[i1:i2], b[j1:j2]):
                if LETTER.fullmatch(u) and LETTER.fullmatch(v):
                    yield u, v


def scan(dirs):
    """{page: {(collator's letter, second reader's letter): [places, set of token numbers]}}, doubtful formulas per page"""
    P = collections.defaultdict(dict); doubtful = collections.Counter()
    for d in dirs:
        for f in sorted(os.listdir(d)):
            if not f.endswith(".json"): continue
            name = f[:-5]
            for k, t in enumerate(json.load(open(f"{d}/{f}", encoding="utf-8"))["tokens"]):
                x = t.get("second")
                if x is None or t.get("struck") or x["same"]: continue
                a = fnorm(t["text"])
                if len(a) < 4: continue
                doubtful[name] += 1
                for pr in letter_pairs(a, fnorm(x["text"] or "")):
                    e = P[name].setdefault(pr, [0, set()]); e[0] += 1; e[1].add(k)
    return P, doubtful


def cmd_pairs(argv):
    dirs = [x for x in argv if not x.startswith("--")]; mn = int(argv[argv.index("--min") + 1]) if "--min" in argv else 3
    dirs = [d for d in dirs if os.path.isdir(d)]
    P, doubtful = scan(dirs); kinds = collections.Counter(); forms = set(); pages = set(); q = 0
    for name in P:
        for (u, v), (n, toks) in P[name].items():
            if n >= mn:
                q += 1; pages.add(name); kinds[kind(u, v)] += 1; forms |= {(name, k) for k in toks}
    print(f"doubtful formulas of 4+ symbols: {sum(doubtful.values())} on {len(doubtful)} pages")
    print(f"letter pairs with {mn}+ places on one page: {q} on {len(pages)} pages; doubtful formulas that hold one: {len(forms)}")
    print("kinds:", dict(kinds.most_common()))


# ---------------------------------------------------------------- the row as typed, with a letter blanked or marked

def clean(tex, M):
    s = expand(tex, M)
    s = re.sub(r"\\(?:textstyle|displaystyle)\b", " ", s); s = re.sub(r"\\mbox\s*\{\s*(?:\\scriptsize)?\s*\$([^$]*)\$\s*\}", r" \1 ", s)
    s = re.sub(r"\\mathfrak\s+([A-Za-z])", r"\\mathfrak{\1}", s); s = re.sub(r"\\mathcal\s+([A-Za-z])", r"\\mathcal{\1}", s)
    s = re.sub(r"\\rightarrow\b", r"\\to", s); s = re.sub(r"\\hskip\s*-?[\d.]+\s*pt", " ", s); s = re.sub(r"\\[,;!]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


WORDS = ("\\text", "\\mbox", "\\mathrm", "\\textrm", "\\textit", "\\mathit", "\\hbox", "\\rm", "\\it", "\\bf")


def swap_many(tex, changes):
    """`tex` with letters replaced at places counted in the formula as it stands: changes = {letter: {place: new TeX}}.
    All places are found first and replaced together, so one replacement cannot move the address of another (the
    other worker's case, advice/adviser/49-letters: A+B=C with A -> B and B -> C must give B+C=C)."""
    toks = re.findall(r"\\[a-zA-Z]+|\\.|.", tex); out = []; n = collections.Counter(); i = 0; wordy = []; depth = 0; done = 0
    def hit(sym, piece):
        nonlocal done
        new = (changes.get(sym) or {}).get(n[sym]); n[sym] += 1
        if new is None: return piece
        done += 1; return new
    while i < len(toks):
        t = toks[i]
        if t == "{":
            depth += 1
        elif t == "}":
            if wordy and wordy[-1] == depth: wordy.pop()
            depth -= 1
        if t in WORDS:
            if i + 1 < len(toks) and toks[i + 1] == "{": wordy.append(depth + 1)
            elif depth: wordy.append(depth)
            out.append(t); i += 1; continue
        if t in ("\\mathfrak", "\\mathcal") and i + 3 < len(toks) and toks[i + 1] == "{" and toks[i + 3] == "}":
            out.append(hit(("FR" if t == "\\mathfrak" else "SC") + toks[i + 2], "".join(toks[i:i + 4]))); i += 4; continue
        if not wordy and (len(t) > 1 or t.isalpha()):
            f = fnorm(t) if t.startswith("\\") and len(t) > 2 else [t]
            new = hit(f[0], t) if len(f) == 1 else t
            out.append(new + (" " if new != t and new.startswith("\\") and new[-1].isalpha() and i + 1 < len(toks) and toks[i + 1].isalpha() else ""))
        else:
            out.append(t)
        i += 1
    return "".join(out), done


def swap(tex, sym, how, which=None):
    """`tex` (clean LaTeX of one formula) with the places of the letter `sym` passed through `how`; the number of places
    found.  `which`: only the places with these numbers (0, 1, ... in the order of writing).  Letters inside
    \\text{...} and the like are words and stay."""
    toks = re.findall(r"\\[a-zA-Z]+|\\.|.", tex); out = []; n = 0; i = 0; wordy = []        # wordy: brace depths that hold words
    depth = 0
    while i < len(toks):
        t = toks[i]
        if t == "{":
            depth += 1
        elif t == "}":
            if wordy and wordy[-1] == depth: wordy.pop()
            depth -= 1
        if t in WORDS:
            if i + 1 < len(toks) and toks[i + 1] == "{": wordy.append(depth + 1)
            elif depth: wordy.append(depth)                                             # {\it Sol}: to the end of the group
            out.append(t); i += 1; continue
        if t in ("\\mathfrak", "\\mathcal") and i + 3 < len(toks) and toks[i + 1] == "{" and toks[i + 3] == "}":
            s = ("FR" if t == "\\mathfrak" else "SC") + toks[i + 2]
            if s == sym:
                out.append(how("".join(toks[i:i + 4])) if which is None or n in which else "".join(toks[i:i + 4])); n += 1
            else: out.append("".join(toks[i:i + 4]))
            i += 4; continue
        if not wordy and (t == sym or (t.startswith("\\") and len(t) > 2 and fnorm(t) == [sym])) and (len(t) > 1 or t.isalpha()):
            out.append(how(t) if which is None or n in which else t); n += 1
        else:
            out.append(t)
        i += 1
    return "".join(out), n


def row_text(toks, M, sym=None, how=None):
    """(the row as typed: words, and formulas in LaTeX; number of places of `sym` passed through `how`)"""
    parts = []; n = 0
    for t in toks:
        if t["k"] != "m":
            parts.append(t["t"]); continue
        c = clean(t["t"], M)
        if not fnorm(c): continue
        if sym is not None:
            c, k = swap(c, sym, how); n += k
        parts.append(f"${c}$")
    s = re.sub(r"\s+([,.;:!?)“])", r"\1", " ".join(parts)); return re.sub(r"([(„])\s+", r"\1", s), n


def strips(pg, box, wide=True):
    """a row enlarged as the collators had it: whole if narrow, else in two overlapping halves"""
    from PIL import Image, ImageOps
    x0, y0, x1, y1 = box; w = x1 - x0; out = []
    for u, v in ([(x0, x1)] if (w < 700 or not wide) else [(x0, x0 + int(w * 0.55)), (x0 + int(w * 0.45), x1)]):
        im = pg.crop((max(0, u - 12), max(0, y0 - 14), min(pg.width, v + 12), min(pg.height, y1 + 14)))
        sc = min(2.4 if wide else 1.5, (1450 if wide else 1380) / im.width)
        out.append(ImageOps.autocontrast(im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS), cutoff=1))
    return out


BRIEF_BLIND = open(f"{HERE}/config/letter_judge_blind.md", encoding="utf-8").read()   # the judge who is not shown the typed row
BRIEF = open(f"{HERE}/config/letter_judge.md", encoding="utf-8").read()      # the judge's brief, word for word

PLAN = [  # (letter, letter, rows questioned of each, reference rows of each)
    ("f", "\\phi", (5, 1), (3, 2)), ("c", "r", (3, 3), (3, 3)), ("FRB", "FRS", (3, 3), (3, 3)), ("FRC", "FRE", (3, 3), (3, 3)),
    ("FRA", "FRU", (4, 1), (3, 2)), ("FRA", "FRK", (5, 0), (3, 0)), ("FRA", "A", (3, 3), (3, 3)), ("FRB", "B", (3, 3), (3, 3)),
]


PLAN_ONE_SIDED = [  # the first letter has no reference rows: can a judge say "not the referenced letter"?
    ("FRE", "FRC", (3, 2), (0, 3)), ("FRS", "FRB", (3, 2), (0, 3)), ("FRA", "A", (3, 2), (0, 3)), ("c", "r", (3, 2), (0, 3)),
]


def cmd_planted(argv):
    """Planted questions on 1929/30: rows whose formulas hold one of two letters by the key, never both."""
    from PIL import Image
    import alignfmt
    out, keyfile = argv[0], argv[1]; nj = int(argv[argv.index("--judges") + 1]) if "--judges" in argv else 3
    one = "--one-sided" in argv; plan = PLAN_ONE_SIDED if one else PLAN; blind = "--blind" in argv
    rnd = random.Random(1517 if one else 1515); M = macros_of(open(f"{HERE}/PB-MathLog27-30.tex", encoding="utf-8").read())
    RB = json.load(open(f"{HERE}/annotations/row_boxes.json"))["pages"]
    rows = []                                                # (page, row, tokens, symbols of its formulas)
    for page in range(1, 126):
        if page in TEST: continue
        al = alignfmt.load(page); blk = alignfmt.block_of(page)
        if al is None or blk is None: continue
        for lid, rec in sorted(al.items()):
            if not isinstance(rec["spec"], list) or rec.get("approx") or lid >= len(RB[f"{page:03d}"]["rows"]): continue
            toks = [blk["tokens"][i] for i in rec["spec"] if i < len(blk["tokens"])]
            toks = [t for t in toks if not (t.get("ed") or t["k"] in ("gap", "note"))]
            syms = [s for t in toks if t["k"] == "m" for s in fnorm(clean(t["t"], M))]
            if syms: rows.append((page, lid, toks, syms))
    key = []; folders = [f"{out}/j{k + 1}" for k in range(nj)]; used = set()
    for qi, (X, Y, (nx, ny), (rx, ry)) in enumerate(plan, 1):
        d = f"{folders[(qi - 1) % nj]}/q{qi}"; os.makedirs(f"{d}/rows", exist_ok=True); os.makedirs(f"{d}/refs", exist_ok=True)

        def pool(s, o, alone):
            """rows whose formulas hold the letter s (alone: and not the letter o), every place of it markable"""
            ok = []
            for r in rows:
                if s in r[3] and not (alone and o in r[3]) and (r[0], r[1]) not in used and not any("\\begin" in t["t"] for t in r[2] if t["k"] == "m"):
                    _, n = row_text(r[2], M, s, lambda x: BOX)
                    if n == r[3].count(s): ok.append(r)
            rnd.shuffle(ok); return ok
        px, py, fx, fy = pool(X, Y, True), pool(Y, X, True), pool(X, Y, False), pool(Y, X, False)
        # questioned rows hold one of the two letters only; reference rows come from pages without a questioned row
        best = None
        for _ in range(400):
            pages = sorted({r[0] for r in px + py + fx + fy}); askp = {p for p in pages if rnd.random() < 0.55}
            ax, ay = [r for r in px if r[0] in askp][:nx], [r for r in py if r[0] in askp][:ny]
            ex, ey = [r for r in fx if r[0] not in askp][:rx], [r for r in fy if r[0] not in askp][:ry]
            score = (min(len(ax), nx) + min(len(ay), ny)) * 3 + len(ex) + len(ey) - 5 * ((nx > 0 and not ax) + (ny > 0 and not ay) + (rx > 0 and not ex) + (ry > 0 and not ey))
            if best is None or score > best[0]: best = (score, ax, ay, ex, ey)
        _, ax, ay, ex, ey = best
        ask = [(r, X) for r in ax] + [(r, Y) for r in ay]; ref = {X: ex, Y: ey}
        rnd.shuffle(ask); used |= {(r[0], r[1]) for r, _ in ask} | {(r[0], r[1]) for v in ref.values() for r in v}
        lab = dict(zip("AB", rnd.sample([X, Y], 2))); inv = {v: k for k, v in lab.items()}
        q = [f"# Question {qi}", "", f"* **A** = `{tex_of(lab['A'])}`", f"* **B** = `{tex_of(lab['B'])}`", "", "## The rows", ""]
        for n, (r, truth) in enumerate(ask, 1):
            pg = Image.open(f"{HERE}/data/pages/p{r[0]:03d}.png").convert("L"); ims = strips(pg, RB[f"{r[0]:03d}"]["rows"][r[1]])
            for im, s in zip(ims, "ab"): im.save(f"{d}/rows/x{n:02d}_{s}.png")
            text, places = row_text(r[2], M, truth, lambda x: BOX)
            q.append(f"* **x{n:02d}** ({'one image' if len(ims) == 1 else 'two halves'}; {places} place{'s' if places != 1 else ''})" + ("" if blind else f": {text}"))
            key.append(dict(q=qi, row=f"x{n:02d}", truth=inv[truth], letter=truth, other=Y if truth == X else X, page=r[0], line=r[1], judge=os.path.basename(folders[(qi - 1) % nj]),
                            refs_both=bool(ref[X]) and bool(ref[Y])))
        open(f"{d}/question.md", "w", encoding="utf-8").write("\n".join(q) + "\n")
        rf = [f"# Question {qi}: reference rows", ""]
        for L in "AB":
            rr = ref[lab[L]]; rf += [f"## Candidate {L} = `{tex_of(lab[L])}`", ""]
            if not rr: rf += ["No reference rows: this letter stands nowhere in the manuscript where both readers typed it.", ""]
            for n, r in enumerate(rr, 1):
                pg = Image.open(f"{HERE}/data/pages/p{r[0]:03d}.png").convert("L"); strips(pg, RB[f"{r[0]:03d}"]["rows"][r[1]], wide=False)[0].save(f"{d}/refs/{L.lower()}{n}.png")
                rf.append(f"* **{L.lower()}{n}**: {row_text(r[2], M, lab[L], lambda x: '⟦' + x + '⟧')[0]}")
            rf.append("")
        open(f"{d}/refs.md", "w", encoding="utf-8").write("\n".join(rf))
        print(f"q{qi} {X} / {Y}: rows {len(ax)} + {len(ay)} (pool {len(px)} / {len(py)}), references {len(ref[X])} / {len(ref[Y])} -> {d}")
    for f in folders:
        open(f"{f}/BRIEF.md", "w", encoding="utf-8").write(BRIEF_BLIND if blind else BRIEF)
    os.makedirs(os.path.dirname(os.path.abspath(keyfile)), exist_ok=True)
    json.dump(key, open(keyfile, "w", encoding="utf-8"), indent=0)
    print(len(key), "planted rows in", len(plan), "questions; key ->", keyfile)


def typed(tex):
    """a reader's formula, tidied the way the key's formulas are for the planted test"""
    s = tex.strip().strip("$").strip()
    s = re.sub(r"\\mathfrak\s+([A-Za-z])", r"\\mathfrak{\1}", s); s = re.sub(r"\\mathcal\s+([A-Za-z])", r"\\mathcal{\1}", s)
    return re.sub(r"\s+", " ", s)


def disputed(a, b, u, v):
    """numbers of the places of the letter u in the symbol list a (0, 1, ... among the u's) where b has v instead"""
    out = set()
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "replace" and i2 - i1 == j2 - j1:
            for d in range(i2 - i1):
                if a[i1 + d] == u and b[j1 + d] == v: out.add(a[:i1 + d].count(u))
    return out


def judge_folders(rows, per, apart=True):
    """The judge folder (1, 2, …) of each question, `per` to a folder in the order given.  `rows` is, for each
    question, the set of rows it shows.  With `apart`, two questions that show the same row never share a folder:
    where the rows are printed as typed, the letter one question blanks stands in the other's row (the adviser's
    note 52-letter-sites).  Without questions that share a row the folders are the same either way."""
    if not apart:
        return [i // per + 1 for i in range(len(rows))]
    have = []; out = []
    for rs in rows:
        rs = set(rs)
        for j, (n, seen) in enumerate(have):
            if n < per and not seen & rs:
                have[j] = (n + 1, seen | rs); out.append(j + 1); break
        else:
            have.append((1, rs)); out.append(len(have))
    return out


def cmd_packet(argv):
    """Questions from collated lists: letters.py packet OUT KEY.json RUN:LISTS [RUN:LISTS ...] [--min 3] [--per-judge 3]"""
    from PIL import Image
    out, keyfile = argv[0], argv[1]; pairs_ = [x.split(":") for x in argv[2:] if ":" in x and not x.startswith("--")]
    mn = int(argv[argv.index("--min") + 1]) if "--min" in argv else 3; per = int(argv[argv.index("--per-judge") + 1]) if "--per-judge" in argv else 3
    rnd = random.Random(1516); L = {}; run_of = {}; blind = "--blind" in argv
    for run, lists in pairs_:
        for f in sorted(os.listdir(lists)):
            if f.endswith(".json"):
                L[f[:-5]] = json.load(open(f"{lists}/{f}", encoding="utf-8"))["tokens"]; run_of[f[:-5]] = run
    order = sorted(L)

    def row_tokens(name, pg, row):
        return [t for t in L[name] if (t.get("pg") or name) == pg and t["row"] == row]

    def row_typed(name, pg, row, marks):
        """the row as the collator's reading has it; marks: {id(token): (letter, places or None, how)}"""
        parts = []
        for t in row_tokens(name, pg, row):
            x = t["text"]
            if "$" in x and id(t) in marks:
                sym, which, how = marks[id(t)]; x = "$" + swap(typed(x), sym, how, which)[0] + "$"
            elif "$" in x:
                x = "$" + typed(x) + "$"
            parts.append(f"~~{x}~~" if t.get("struck") else x)
        return " ".join(parts)

    def image(pg, row, wide):
        run = run_of[pg]; im = Image.open(f"{run}/pages/{pg}.png").convert("L")
        boxes = {l["line"]: l["bbox"] for l in json.load(open(f"{run}/lines/{pg}.json"))["lines"]}
        return strips(im, boxes[row], wide) if row in boxes else []

    agreed = collections.defaultdict(list)                   # letter -> [(name, token)] where both readers typed it
    for name in order:
        for t in L[name]:
            x = t.get("second")
            if x and x["same"] and not t.get("struck") and "$" in t["text"]:
                for s_ in set(fnorm(t["text"])):
                    if LETTER.fullmatch(s_): agreed[s_].append((name, t))
    P, _ = scan([lists for _, lists in pairs_]); Q = []
    for name in order:
        for (u, v), (n, toks) in sorted(P.get(name, {}).items()):
            if n >= mn: Q.append((name, u, v, sorted(toks)))
    def askable(name, u, toks):
        """a letter inside a word typed in German letters (\\mathfrak{Sol}) cannot be blanked: a question of typing, left out"""
        return any(swap(typed(L[name][k]["text"]), u, lambda x: BOX)[1] == fnorm(L[name][k]["text"]).count(u) for k in toks)
    left = [q for q in Q if not askable(q[0], q[1], q[3])]; Q = [q for q in Q if askable(q[0], q[1], q[3])]
    if left: print(len(left), "pair(s) left out: the letter stands inside a word typed as one group")
    def shown_rows(name, u, v, toks):
        """the rows a question shows (as the loop below finds them)"""
        rs = set()
        for k in toks:
            t = L[name][k]; a, b = fnorm(t["text"]), fnorm(t["second"]["text"])
            if swap(typed(t["text"]), u, lambda x: BOX)[1] == a.count(u) and disputed(a, b, u, v):
                rs.add((t.get("pg") or name, t["row"]))
        return rs
    jof = judge_folders([shown_rows(*q) for q in Q], per, apart=not blind)     # blind judges see no typed row: their folders stay as they were built
    key = []; nj = max(jof, default=1)
    for qi, (name, u, v, toks) in enumerate(Q, 1):
        jf = f"{out}/j{jof[qi - 1]}"; d = f"{jf}/q{qi}"; os.makedirs(f"{d}/rows", exist_ok=True); os.makedirs(f"{d}/refs", exist_ok=True)
        lab = dict(zip("AB", rnd.sample([u, v], 2))); marks = {}; rows_ = collections.OrderedDict()
        for k in toks:
            t = L[name][k]; a, b = fnorm(t["text"]), fnorm(t["second"]["text"]); w = disputed(a, b, u, v)
            if swap(typed(t["text"]), u, lambda x: BOX)[1] == a.count(u) and w:
                marks[id(t)] = (u, w, lambda x: BOX); rows_.setdefault((t.get("pg") or name, t["row"]), []).append((k, sorted(w)))
        q = [f"# Question {qi}", "", f"* **A** = `{tex_of(lab['A'])}`", f"* **B** = `{tex_of(lab['B'])}`", "", "## The rows", ""]; kr = []; n = 0

        def clean_row(pg, row, items):
            """neither reading has one of the two letters in this row outside the disputed places"""
            want = collections.Counter({k: len(w) for k, w in items}); ks = {id(L[name][k]): k for k in want}
            for t in row_tokens(name, pg, row):
                if t.get("struck") or "$" not in t["text"]: continue
                a = fnorm(t["text"]); b = fnorm((t.get("second") or {}).get("text") or ""); d = want.get(ks.get(id(t)), 0)
                if a.count(u) != d or v in a or (b and (b.count(v) != d or u in b)): return False
            return True
        left = 0
        for (pg, row), items in rows_.items():
            if blind and not clean_row(pg, row, items):
                left += 1; continue
            ims = image(pg, row, True)
            if not ims: continue
            n += 1
            for im, s_ in zip(ims, "ab"): im.save(f"{d}/rows/x{n:02d}_{s_}.png")
            places = sum(len(w) for _, w in items)
            q.append(f"* **x{n:02d}** ({'one image' if len(ims) == 1 else 'two halves'}; {places} place{'s' if places != 1 else ''})" + ("" if blind else f": {row_typed(name, pg, row, marks)}"))
            kr.append(dict(row=f"x{n:02d}", page=pg, line=row, tokens=[dict(k=k, places=w) for k, w in items]))
        open(f"{d}/question.md", "w", encoding="utf-8").write("\n".join(q) + "\n")
        rf = [f"# Question {qi}: reference rows", ""]; nref = {}
        for Lb in "AB":
            s_ = lab[Lb]; rf += [f"## Candidate {Lb} = `{tex_of(s_)}`", ""]; pool = [(nm, t) for nm, t in agreed[s_] if nm != name and (t.get("pg") or nm) != name]
            rnd.shuffle(pool); pool.sort(key=lambda e: -min(len(fnorm(e[1]["text"])), 6)); seen = set(); m = 0
            for nm, t in pool:
                pg = t.get("pg") or nm
                if pg in seen or pg not in run_of: continue
                ims = image(pg, t["row"], False)
                if not ims: continue
                seen.add(pg); m += 1; ims[0].save(f"{d}/refs/{Lb.lower()}{m}.png")
                rf.append(f"* **{Lb.lower()}{m}**: {row_typed(nm, pg, t['row'], {id(t): (s_, None, lambda x: '⟦' + x + '⟧')})}")
                if m == 3: break
            if not m: rf.append("No reference rows: this letter stands nowhere in the manuscript where both readers typed it.")
            rf.append(""); nref[Lb] = m
        open(f"{d}/refs.md", "w", encoding="utf-8").write("\n".join(rf))
        key.append(dict(q=qi, judge=os.path.basename(jf), page=name, collator=u, second=v, label={Lb: ("collator" if lab[Lb] == u else "second") for Lb in "AB"}, rows=kr, references=nref,
                        **(dict(blind=True, left_out=left) if blind else {})))
        print(f"q{qi}: {kind(u, v)}; rows {len(kr)}, places {sum(len(w) for r in kr for w in [x['places'] for x in r['tokens']])}, references {nref['A']} / {nref['B']} -> {d}")
    for k in range(nj):
        if os.path.isdir(f"{out}/j{k + 1}"): open(f"{out}/j{k + 1}/BRIEF.md", "w", encoding="utf-8").write(BRIEF_BLIND if blind else BRIEF)
    os.makedirs(os.path.dirname(os.path.abspath(keyfile)), exist_ok=True); json.dump(key, open(keyfile, "w", encoding="utf-8"), indent=0)
    print(len(key), "questions in", nj, "folders; key ->", keyfile)


def verdict(q, A, share=0.8, minc=60):
    """('collator' | 'second' | None, rows for the winner or the larger side, rows, detail) of one question of the key"""
    c = collections.Counter()
    for r in q["rows"]:
        a = A.get((q["q"], r["row"]))
        v = a[0].upper() if a else "-"
        if v in ("A", "B") and a[1] >= minc: c[q["label"][v]] += 1
        elif v in ("A", "B"): c["below the certainty asked"] += 1
        else: c["no answer" if a is None else "neither or cannot tell"] += 1
    n = len(q["rows"]); win = [w for w in ("collator", "second") if n and c[w] >= share * n]
    detail = ", ".join(f"{k} {v}" for k, v in sorted(c.items()))
    return (win[0] if win else None), (c[win[0]] if win else max(c["collator"], c["second"])), n, detail


def cmd_apply(argv):
    """The verdicts into the lists: letters.py apply KEY.json ANSWERS LISTS [LISTS ...] --by MODEL [--skip Q,Q --why TEXT]
    ANSWERS: folder that holds the judges' folders (each with answers.tsv).  A letter is taken over when four fifths
    of the rows of its question went to one candidate at certainty 60 or more, and then only in those rows: a row
    that went the other way, or was not decided, keeps both readings and its mark.  The lists are changed in place:
    token["third"] = {looks: [...], settles, was}, list["third_look"] = {by, questions}."""
    key = json.load(open(argv[0], encoding="utf-8")); ans = argv[1]; by = argv[argv.index("--by") + 1] if "--by" in argv else "?"
    skip = {int(x) for x in argv[argv.index("--skip") + 1].split(",") if x} if "--skip" in argv else set()
    why = argv[argv.index("--why") + 1] if "--why" in argv else "verdict not applied"
    dirs = [x for x in argv[2:] if os.path.isdir(x) and x != ans]
    A = answers_of(sorted(f"{ans}/{d}" for d in os.listdir(ans) if os.path.isdir(f"{ans}/{d}")))
    where = {f[:-5]: d for d in dirs for f in os.listdir(d) if f.endswith(".json")}; T = collections.Counter()
    for name in sorted({q["page"] for q in key}):
        if name not in where:
            print("no list for", name); continue
        path = f"{where[name]}/{name}.json"; D = json.load(open(path, encoding="utf-8")); toks = D["tokens"]
        for t in toks:                                       # start from the two readings as they were
            if t.get("third"):
                t["text"] = t["third"].get("was") or t["text"]; del t["third"]
        qs = []
        for q in [q for q in key if q["page"] == name]:
            w, n_for, n, detail = verdict(q, A)
            if q["q"] in skip: w, detail = None, f"{why}: " + detail
            if not n: detail = "no row could be asked: in every row one of the two letters also stands at another place"
            u, v = q["collator"], q["second"]; places = 0
            for r in q["rows"]:
                a = A.get((q["q"], r["row"])); mine = bool(w and a and a[0].upper() in ("A", "B") and q["label"][a[0].upper()] == w and a[1] >= 60)
                for e in r["tokens"]:                        # a row that did not go to the winner keeps both readings and its mark
                    t = toks[e["k"]]; places += len(e["places"])
                    t.setdefault("third", dict(looks=[]))["looks"].append(dict(question=q["q"], collator=tex_of(u), second=tex_of(v), judged=w if mine else None, places=e["places"], u=u, v=v))
            qs.append(dict(question=q["q"], collator=tex_of(u), second=tex_of(v), judged=w, rows=n, places=places, detail=detail, blind=bool(q.get("blind")), left_out=q.get("left_out", 0),
                           references=f"{q['references'][next(L_ for L_ in 'AB' if q['label'][L_] == 'collator')]} for `{tex_of(u)}`, {q['references'][next(L_ for L_ in 'AB' if q['label'][L_] == 'second')]} for `{tex_of(v)}`", **{"for": n_for}))
            T["questions"] += 1; T[f"for the {w}" if w else "not settled"] += 1
        for t in toks:
            th = t.get("third")
            if not th: continue
            a, b = fnorm(t["text"]), fnorm(t["second"]["text"] or ""); a2, b2 = list(a), list(b); changes = {}; wanted = 0
            for k in th["looks"]:
                if not k["judged"]: continue
                u, v = k["u"], k["v"]; win = u if k["judged"] == "collator" else v
                for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
                    if op == "replace" and i2 - i1 == j2 - j1:
                        for d in range(i2 - i1):
                            if a[i1 + d] == u and b[j1 + d] == v: a2[i1 + d] = b2[j1 + d] = win
                if k["judged"] == "second":                  # the printed formula takes the second reader's letter at those places
                    for pl in k["places"]: changes.setdefault(u, {})[pl] = tex_of(v); wanted += 1
            for k in th["looks"]:
                k.pop("u"); k.pop("v")
            ok = True
            if changes:                                      # every place addressed in the first reading as it was typed, all replaced together
                m = re.fullmatch(r"(\s*\$)(.*)(\$\s*)", t["text"], re.S)
                new, n = swap_many(typed(m.group(2)), changes) if m else (None, 0)
                if m and n == wanted and fnorm(new) == a2:
                    th["was"] = t["text"]; t["text"] = m.group(1) + new + m.group(3); T["formulas with a letter changed"] += 1
                else:
                    ok = False; th["withheld"] = "the letter could not be placed in the typed formula; nothing changed"; T["changes withheld"] += 1
                    for k in th["looks"]:
                        if k["judged"] == "second": k["judged"] = None
            th["settles"] = bool(ok and a2 == b2 and any(k["judged"] for k in th["looks"])); T["formulas looked at"] += 1; T["formulas settled"] += th["settles"]
        D["third_look"] = dict(by=by, questions=qs)
        json.dump(D, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(dict(T))


def answers_of(folders):
    """{(question, row): (answer, certainty, remark)} from the judges' answers.tsv.  A certainty that is not a whole
    number from 0 to 100 and a row answered twice are refused (the other worker's points, 49-letters)."""
    A = {}
    for f in folders:
        p = f"{f}/answers.tsv"
        if not os.path.exists(p): continue
        for ln in open(p, encoding="utf-8"):
            c = [x.strip() for x in ln.rstrip("\n").split("\t")]
            if len(c) >= 3 and re.fullmatch(r"q?\d+", c[0]):
                cs = c[3].rstrip("%").strip() if len(c) > 3 else "0"
                if not re.fullmatch(r"\d{1,3}", cs) or int(cs) > 100: raise ValueError(f"{p}: certainty {c[3]!r} in the line of {c[0]} {c[1]}")
                k = (int(c[0].lstrip("q")), c[1].split("_")[0])
                if k in A: raise ValueError(f"{p}: {c[0]} {c[1]} answered twice")
                A[k] = (c[2].strip("* ").split()[0] if c[2] else "?", int(cs), c[4] if len(c) > 4 else "")
    return A


def cmd_score(argv):
    key = json.load(open(argv[0], encoding="utf-8")); A = answers_of(argv[1:]); T = collections.Counter(); byq = collections.defaultdict(collections.Counter)
    bins = collections.defaultdict(collections.Counter)
    for k in key:
        a = A.get((k["q"], k["row"])); q = byq[k["q"]]; q["rows"] += 1; q["name"] = f"{tex_of(k['letter'])}" if False else 0
        if a is None: q["no answer"] += 1; continue
        v = a[0].upper() if a[0].upper() in ("A", "B") else a[0].lower()
        if v in ("A", "B"):
            ok = v == k["truth"]; q["decided"] += 1; q["right"] += ok; b = "90+" if a[1] >= 90 else "60-89" if a[1] >= 60 else "below 60"
            bins[b]["n"] += 1; bins[b]["right"] += ok
            if a[1] >= 60: q["decided60"] += 1; q["right60"] += ok
        elif v.startswith("other"): q["other"] += 1
        else: q["cannot tell"] += 1
    names = {}
    for k in key: names.setdefault(k["q"], set()).update([k["letter"], k["other"]])
    both = {k["q"]: k["refs_both"] for k in key}
    print("question | letters | rows | decided | right | decided at 60+ | right | other | cannot tell | no answer")
    for qi in sorted(byq):
        q = byq[qi]; T.update({x: q[x] for x in ("rows", "decided", "right", "decided60", "right60", "other", "cannot tell", "no answer")})
        print(f"{qi} | {' / '.join(tex_of(s) for s in sorted(names[qi]))}{'' if both[qi] else ' (one side without references)'} | {q['rows']} | {q['decided']} | {q['right']} | {q['decided60']} | {q['right60']} | {q['other']} | {q['cannot tell']} | {q['no answer']}")
    print(f"all | | {T['rows']} | {T['decided']} | {T['right']} | {T['decided60']} | {T['right60']} | {T['other']} | {T['cannot tell']} | {T['no answer']}")
    print("by certainty:", {b: f"{v['right']} of {v['n']}" for b, v in sorted(bins.items())})
    bad = [qi for qi in byq if both[qi] and byq[qi]["decided"] - byq[qi]["right"] > 1]
    if T["decided"]:
        print(f"decided {T['decided']} of {T['rows']} = {100 * T['decided'] / T['rows']:.0f} %; right {T['right']} of {T['decided']} = {100 * T['right'] / T['decided']:.0f} %; questions with references for both letters and more than one decided row wrong: {bad or 'none'}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "pairs": cmd_pairs(sys.argv[2:])
    elif cmd == "planted": cmd_planted(sys.argv[2:])
    elif cmd == "score": cmd_score(sys.argv[2:])
    elif cmd == "packet": cmd_packet(sys.argv[2:])
    elif cmd == "apply": cmd_apply(sys.argv[2:])
    else: sys.exit(__doc__)
