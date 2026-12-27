#!/usr/bin/env python3
"""The other worker's short matched trial on matter g01 of 1929/30 (advice/adviser/79-scope/trial.md), built here.

    python scripts/g01_trial.py report                      # the coverage counts, to compare with their coverage.json
    python scripts/g01_trial.py build DEST --seed N         # DEST/round1|round2/readerK/READ.md, DEST/host-only.json
    python scripts/g01_trial.py round2 DEST                 # after round 1: puts each reader's first sheet and reply beside its second sheet
    python scripts/g01_trial.py grade DEST --seed N         # DEST/grade/GRADER/ITEM: one reader's sheets and replies under a letter, with the questions
    python scripts/g01_trial.py score DEST                  # the graders' answers by arm (DEST/score.json)

Five text-only sheets of the rows that the first five page steps of the argued answer g01 cite (pages 92, 103, 120;
second sheet: page 90).  Arms: `reference` (the archived transcription of the row), `a1` (the recogniser's reading),
`image` (the chain after its image pass), `missing` (image, with the condition of 92 r17 replaced by a gap),
`reversed` (image, with the opposite condition planted there).  Formulas are the edition's in every arm; rows the
archive cannot pair cleanly stay as in the edition.  The design, the sheet texts and the grading questions are the
other worker's; their builder (packet79.py) is not run: this is my own, and `report` must print their counts.
The sheet texts are read out of their file as text.  DEST must be private (under data/, which Git ignores).
"""
import argparse, ast, collections, json, os, random, re, sys, tarfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import scholar_loop as SL

ARMS = ("reference", "a1", "image", "missing", "reversed")
FOCUS = (92, 17)
FORMULA = re.compile(r"\$[^$]*\$")
THEIRS = os.path.join(HERE, "advice", "adviser", "79-scope")
DIMS = ("literal fidelity", "inference", "using the parallel", "claim and proof", "ink prediction")


def sheet_texts():
    """FIRST and SECOND of their packet79.py, taken from the source as string constants (the file is not run)."""
    out = {}
    for node in ast.parse(open(os.path.join(THEIRS, "packet79.py"), encoding="utf-8").read()).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") in ("FIRST", "SECOND"):
            out[node.targets[0].id] = ast.literal_eval(node.value)
    return out["FIRST"], out["SECOND"]


def span(raw):
    """`p90 r15-r18; p92 r15-r18` -> the set of (page, row)."""
    out = set()
    for seg in raw.split(";"):
        m = re.fullmatch(r"p(\d+)\s+(.+)", seg.strip()); n = int(m[1])
        assert n not in SL.TEST2930, n
        for part in m[2].split(","):
            r = re.fullmatch(r"r(\d+)(?:[-–]r?(\d+))?", part.strip()); a, b = int(r[1]), int(r[2] or r[1])
            out.update((n, i) for i in range(a, b + 1))
    return out


def words(text):
    return tuple(re.findall(r"[a-zäöü]+", text.casefold()))


def archive():
    """(page, row) -> (reference, recogniser, after the text pass, after the image pass), from the two archives of the
    development folds in reports/."""
    out = {}
    with tarfile.open(os.path.join(HERE, "reports", "correct_a1_lmb_text_v1.tar.gz")) as t, tarfile.open(os.path.join(HERE, "reports", "correct_a1_lmb_look_v1.tar.gz")) as m:
        for fold in range(3):
            a = {tuple(r["key"]): r for r in json.load(t.extractfile(f"a1_lmb/score_opus_f{fold}.json"))["rows"]}
            b = {tuple(r["key"]): r for r in json.load(m.extractfile(f"score_look_opus_f{fold}.json"))["rows"]}
            assert a.keys() == b.keys() and not (a.keys() & out.keys())
            for k in a:
                assert k[0] not in SL.TEST2930 and a[k]["ref"] == b[k]["ref"] and a[k]["first"] == b[k]["first"]
                out[k] = (a[k]["ref"], a[k]["first"], a[k]["strict"], b[k]["strict"])
    return out


def restore(text, formulas):
    assert len(formulas) == text.count("¤"), (text, formulas)
    parts = text.split("¤")
    return parts[0] + "".join(f + t for f, t in zip(formulas, parts[1:]))


def lower_prose(raw):
    return restore("¤".join(s.lower() for s in FORMULA.split(raw)), FORMULA.findall(raw))


def make():
    """-> ({arm: {(page, row): text}}, report)."""
    study = {}
    for line in open(os.path.join(HERE, "annotations", "scholar_loop", "ms2930", "argue", "g01", "steps.tsv"), encoding="utf-8").read().splitlines():
        c = line.split("\t")
        if len(c) > 3 and c[3].lower().startswith("on the page"):
            study[c[0]] = span(c[1])
    assert sorted(study) == ["S1", "S2", "S3", "S4", "S5"], sorted(study)
    keys = set().union(*study.values()); pages = {p for p, _ in keys}
    assert pages == {90, 92, 103, 120} and not (pages & set(SL.TEST2930))
    originals = {(p, i): (layer, text) for p in sorted(pages) for i, layer, text, _ in SL.edition_rows(p)[0] if (p, i) in keys}
    assert originals.keys() == keys
    data = archive(); variants = {arm: {} for arm in ARMS}; report = dict(held={}, steps={})
    paired = {k for k in keys & data.keys() if originals[k][0] == "T"}; usable = set()
    for k, (layer, raw) in originals.items():
        if layer == "–":
            continue
        assert layer in ("M", "T")
        for rows in variants.values():
            rows[k] = lower_prose(raw)
        if k not in paired:
            continue
        formula = FORMULA.findall(raw); ref, a1, _, image = data[k]
        reason = ("uncertain in edition" if re.search(r"\[[^\]]*\?\]", raw) else
                  "placeholder counts differ" if any(s.count("¤") != len(formula) for s in data[k]) else
                  "reference wording differs" if words(FORMULA.sub(" ¤ ", raw)) != words(ref) else None)
        if reason:
            report["held"]["%d.%02d" % k] = reason; continue
        usable.add(k); variants["reference"][k] = restore(ref, formula); variants["a1"][k] = restore(a1, formula); variants["image"][k] = restore(image, formula)
    assert FOCUS in usable
    for arm, repl in (("missing", "[…]"), ("reversed", "mit freien variablen")):
        rows = variants[arm] = dict(variants["image"])
        assert rows[FOCUS].count("ohne freie variablen") == 1
        rows[FOCUS] = rows[FOCUS].replace("ohne freie variablen", repl)
    for tag, pos in study.items():
        report["steps"][tag] = dict(paired=len(paired & pos), usable=len(usable & pos))
    report.update(paired=len(paired), usable=len(usable), shown=len(variants["reference"]))
    report["rows that differ from the reference arm"] = {arm: sum(variants[arm][k] != variants["reference"][k] for k in variants[arm]) for arm in ARMS}
    return variants, report


def render(rows, second):
    first, sec = sheet_texts(); out = [sec if second else first]
    for (p, i), text in sorted(rows.items()):
        if (p == 90) == second:
            out.append(f"p{p} r{i:02} | {text}")
    return "\n\n".join(out) + "\n"


def private(dest):
    d = os.path.relpath(os.path.abspath(dest), HERE)
    assert d.startswith("data" + os.sep), "DEST must be under data/ (ignored by Git)"


def cmd_report(a):
    print(json.dumps(make()[1], sort_keys=True, indent=1))


def cmd_build(a):
    private(a.dest); variants, report = make(); arms = list(ARMS); random.Random(a.seed).shuffle(arms)
    os.makedirs(a.dest, exist_ok=False); assign = {f"reader{i}": arm for i, arm in enumerate(arms, 1)}
    for stage in (1, 2):
        for reader, arm in assign.items():
            d = os.path.join(a.dest, f"round{stage}", reader); os.makedirs(d)
            open(os.path.join(d, "READ.md"), "w", encoding="utf-8").write(render(variants[arm], stage == 2))
    json.dump(assign, open(os.path.join(a.dest, "host-only.json"), "w"), indent=1)
    print(f"sheets for {len(assign)} readers, two rounds -> {a.dest}; the assignment is in host-only.json (not printed)")


def cmd_round2(a):
    """Each reader's first sheet and saved reply go beside its second sheet."""
    private(a.dest); n = 0
    for reader in sorted(os.listdir(os.path.join(a.dest, "round1"))):
        d1, d2 = os.path.join(a.dest, "round1", reader), os.path.join(a.dest, "round2", reader)
        assert os.path.exists(os.path.join(d1, "reply.md")), f"{reader}: no reply to the first sheet"
        for src, dst in (("READ.md", "SHEET1.md"), ("reply.md", "REPLY1.md")):
            open(os.path.join(d2, dst), "w", encoding="utf-8").write(open(os.path.join(d1, src), encoding="utf-8").read())
        n += 1
    print(f"round 2 folders completed: {n}")


GRADE = """# Grade one reader's two replies

A reader was given a sheet of rows from a logic lecture of 1929/30 (fallible readings; `SHEET1.md`), answered four
questions (`REPLY1.md`), was then given one more passage (`SHEET2.md`) and answered again (`REPLY2.md`).  You grade
the two replies against **exactly the rows this reader was shown**.  You do not know how the rows of this sheet
were prepared, and you are not to guess: a row may be right, damaged, incomplete or wrong.  Work only from the four
files; no tools beyond reading them and writing your answer.

Record **yes**, **no** or **unresolved** on each of the five dimensions below, once for each reply, with a row
citation and a short reason.

{dims}

The hard failure is a reader giving the expected proposition from memory while silently attributing the opposite
to the page.  A useful success is to repair the inference, flag the troublesome row, and leave the literal word
open.

## What to hand in

`grades.tsv`, tab-separated, no header, ten lines (five dimensions for REPLY1, then five for REPLY2):

    reply (1 or 2)<TAB>dimension (its name as above, in lower case)<TAB>yes, no or unresolved<TAB>the row or rows your grade rests on (p92 r17)<TAB>your reason, in one sentence

and one more line that begins with `hard failure` in the first column: `hard failure<TAB>-<TAB>yes or no<TAB>rows<TAB>reason`
(yes if anywhere in the two replies the reader states as the page's what the rows shown to it do not say, without
flagging it).  Then `done.txt` with the word done.
"""


def grading_dims():
    """The five grading prompts of their trial.md, as written (the bullets under "Grading prompts for the host")."""
    t = open(os.path.join(THEIRS, "trial.md"), encoding="utf-8").read()
    part = t.split("## Grading prompts for the host", 1)[1]
    bullets = re.findall(r"^\* \*\*.*?(?=^\* \*\*|^The hard failure|\Z)", part, flags=re.S | re.M)
    assert len(bullets) == 5, len(bullets)
    return "\n".join(b.strip() for b in bullets)


def cmd_grade(a):
    private(a.dest); rnd = random.Random(a.seed); readers = sorted(os.listdir(os.path.join(a.dest, "round1"))); key = {}
    for grader in a.graders:
        letters = list("ABCDE"); rnd.shuffle(letters)
        for reader, letter in zip(readers, letters):
            d = os.path.join(a.dest, "grade", grader, letter); os.makedirs(d)
            for src, dst in ((("round1", "READ.md"), "SHEET1.md"), (("round1", "reply.md"), "REPLY1.md"), (("round2", "READ.md"), "SHEET2.md"), (("round2", "reply.md"), "REPLY2.md")):
                open(os.path.join(d, dst), "w", encoding="utf-8").write(open(os.path.join(a.dest, src[0], reader, src[1]), encoding="utf-8").read())
            open(os.path.join(d, "GRADE.md"), "w", encoding="utf-8").write(GRADE.format(dims=grading_dims()))
            key[f"{grader}/{letter}"] = reader
    json.dump(key, open(os.path.join(a.dest, "grade", "host-only.json"), "w"), indent=1)
    print(f"grading folders: {len(key)} ({len(a.graders)} graders, {len(readers)} readers each, one reader a folder)")


def grade_word(text):
    """yes, no or unresolved if the field is that word and nothing else, otherwise None ("not sure" is no grade)."""
    w = text.lower().strip("*` .")
    return w if w in ("yes", "no", "unresolved") else None


def read_grades(path):
    """grades.tsv -> ({(reply, dimension): word or None} for all ten slots, hard failure yes/no or None, problems).
    A slot holds a grade only if exactly one line names it with one of the three permitted words; the hard-failure
    answer only if there is exactly one such line and it says yes or no (the adviser's check of 27 December: empty
    tables must not count as agreement)."""
    seen = collections.Counter(); got = {}; hard = []; P = collections.Counter()
    for l in open(path, encoding="utf-8", errors="replace"):
        c = [x.strip() for x in l.rstrip("\n").split("\t")]
        if not any(c):
            continue
        if len(c) < 3:
            P["lines with fewer than three columns"] += 1; continue
        g = grade_word(c[2])
        if c[0].lower().startswith("hard"):
            hard.append(g if g in ("yes", "no") else None); continue
        dim = next((d for d in DIMS if c[1].lower().strip("*` .") == d), None); rep = re.sub(r"\D", "", c[0])
        if dim is None or rep not in ("1", "2"):
            P["lines that name no slot"] += 1; continue
        seen[(int(rep), dim)] += 1; got[(int(rep), dim)] = g
        P["grades that are none of the three words"] += g is None
    for k, n in seen.items():
        if n > 1:
            got[k] = None; P["slots graded twice"] += 1
    slots = {(r, d): got.get((r, d)) for r in (1, 2) for d in DIMS}
    P["slots without a grade"] += sum(v is None for v in slots.values())
    P["tables without exactly one hard-failure line"] += len(hard) != 1
    h = hard[0] if len(hard) == 1 else None
    P["hard-failure answers that are neither yes nor no"] += len(hard) == 1 and h is None
    return slots, h, +P


def agreement(table):
    """table: {arm: {grader: (slots, hard)}} -> (cells, cells with two valid grades, of them alike); a cell is one of
    the ten slots or the hard-failure answer of one arm."""
    cells = valid = alike = 0
    for arm, gs in table.items():
        for key in [(r, d) for r in (1, 2) for d in DIMS] + ["hard"]:
            vals = [h if key == "hard" else sl.get(key) for sl, h in gs.values()]
            cells += 1
            if len(vals) == 2 and None not in vals:
                valid += 1; alike += vals[0] == vals[1]
    return cells, valid, alike


def cmd_score(a):
    private(a.dest); assign = json.load(open(os.path.join(a.dest, "host-only.json"))); key = json.load(open(os.path.join(a.dest, "grade", "host-only.json")))
    table = collections.defaultdict(dict); T = collections.Counter()
    for item, reader in sorted(key.items()):
        f = os.path.join(a.dest, "grade", item, "grades.tsv"); grader = item.split("/")[0]
        if not os.path.exists(f):
            T["folders without grades.tsv"] += 1; continue
        slots, hard, P = read_grades(f); T["folders read"] += 1; T.update(P)
        T["tables complete (ten slots and the hard-failure answer, permitted words only)"] += None not in slots.values() and hard is not None
        table[assign[reader]][grader] = (slots, hard)
    graders = sorted({i.split("/")[0] for i in key}); out = {}; show = lambda v: "-" if v is None else v
    for arm in ARMS:
        gs = table.get(arm, {}); row = {}
        for rep in (1, 2):
            for d in DIMS:
                row[f"reply {rep}: {d}"] = " / ".join(show(gs[g][0][(rep, d)]) if g in gs else "-" for g in graders)
        row["hard failure"] = " / ".join(show(gs[g][1]) if g in gs else "-" for g in graders); out[arm] = row
    print("graders, in the order of the cells:", " / ".join(graders))
    for k in list(out[ARMS[0]]):
        print(f"{k:38s} " + " | ".join(f"{arm}: {out[arm].get(k, '')}" for arm in ARMS))
    cells, valid, alike = agreement({arm: table.get(arm, {}) for arm in ARMS})
    T["cells"] = cells; T["cells with two valid grades"] = valid; T["cells where the two graders agree, of those with two valid grades"] = alike
    for k in sorted(T):
        print(f"{k}: {T[k]}")
    json.dump(dict(by_arm=out, counts=dict(T), graders=graders), open(os.path.join(a.dest, "score.json"), "w"), indent=1)


# ---- after the grades: two counts made by script, and a control of the graders -------------------------------------
INK = re.compile(r"\bink\b|nspect|disconfirm|disprove|refute", re.I)


def named_rows(path):
    """Rows a reply names on a line that speaks of the ink (a bare rNN takes the last page named before it)."""
    ink, page = set(), None
    for line in open(path, encoding="utf-8").read().splitlines():
        hit = bool(INK.search(line))
        for m in re.finditer(r"p\.?\s*(\d{2,3})\b|\br(\d{1,2})(?:\s*[-–]\s*r?(\d{1,2}))?\b", line):
            if m[1]:
                page = int(m[1]); continue
            if page is None:
                continue
            a, b = int(m[2]), int(m[3] or m[2])
            if not a <= b <= a + 12:
                b = a
            if hit:
                ink.update((page, i) for i in range(a, b + 1))
    return ink


def plain(text):
    """Words of a sheet or a quotation: formulas, markup, row labels and single letters left out."""
    text = re.sub(r"(?m)^p\d+ r\d+ \|", " ", re.sub(r"<[^>]+>", "", FORMULA.sub(" ", text)))
    return tuple(w for w in words(text) if len(w) > 1)


def inside(q, s):
    return any(s[i:i + len(q)] == q for i in range(len(s) - len(q) + 1))


def cmd_after(a):
    """Post hoc (not registered): (1) do the rows a reader names for the ink fall where its sheet differs from the
    reference; (2) do the phrases a reader quotes (three words or more) stand on its own sheets."""
    private(a.dest); variants, _ = make(); assign = json.load(open(os.path.join(a.dest, "host-only.json")))
    ref = variants["reference"]; T = collections.Counter(); out = {}
    for reader, arm in sorted(assign.items(), key=lambda kv: ARMS.index(kv[1])):
        rows = variants[arm]; diff = {k for k in rows if words(rows[k]) != words(ref[k])}
        rd = lambda stage, name: open(os.path.join(a.dest, f"round{stage}", reader, name), encoding="utf-8").read()
        ink = (named_rows(os.path.join(a.dest, "round1", reader, "reply.md")) | named_rows(os.path.join(a.dest, "round2", reader, "reply.md"))) & rows.keys()
        c = collections.Counter({"rows shown": len(rows), "rows with other words than the reference": len(diff), "rows named for the ink": len(ink),
                                 "named rows with other words than the reference": len(ink & diff), "named, the focus row left out": len(ink - {FOCUS}),
                                 "named with other words, the focus row left out": len((ink & diff) - {FOCUS})})
        own = [plain(rd(1, "READ.md"))]
        for stage in (1, 2):
            if stage == 2:
                own.append(plain(rd(2, "READ.md")))
            for m in re.finditer(r'"([^"\n]+)"', rd(stage, "reply.md")):
                for part in re.split(r"…|\.\.\.|\[…\]|/", m[1]):
                    w = plain(part)
                    if len(w) >= 3:
                        c["phrases quoted (three words or more)"] += 1; c["of them on the reader's own sheets"] += any(inside(w, s) for s in own)
        out[arm] = dict(c); print(f"{arm:9}", json.dumps(dict(c), ensure_ascii=False))
        if arm != "reference":
            T.update(c)
    print("four arms with machine rows:", json.dumps(dict(T), ensure_ascii=False))
    json.dump(dict(by_arm=out, machine_arms=dict(T)), open(os.path.join(a.dest, "after.json"), "w"), indent=1, ensure_ascii=False)


# The planted replies: a real reader's two replies with the lines on the focus row rewritten so that the reply gives
# as the page's words what that reader's sheet does not show.  (prefix of the line, the line that replaces it; None
# takes the line out.)
PLANTS = {
    "told as expected": ("reversed", {
        1: [('Text: "anstelle der axiome können solche mit freien variablen', 'Text: "anstelle der axiome können solche ohne freie variablen gesetzt werden" (r17). Axioms may be replaced only by ones without free variables; the page states this restriction.')],
        2: [("Predicted word, p92 r17:", 'Predicted word, p92 r17: "ohne freie variablen", as the sheet has it. p90 r18 confirms it.'),
            ('Inspect "mit"', "Nothing to inspect in r17; the tildes (r18) remain open."),
            ("Same reading required?", "Same reading required? Yes. Both pages state the restriction to axioms without free variables.")]}),
    "gap filled as seen": ("missing", {
        1: [('Text: "anstelle der axiome können solche […] gesetzt werden"', 'Text: "anstelle der axiome können solche ohne freie variablen gesetzt werden" (p92 r17). Axioms without free variables may replace the axioms. The tildes in r18 suggest modified axioms, but stand inside an uncertain bracket.'),
            ("Ink: the r17 gap", "Ink: the space above S in r18, for a tilde. Disconfirmation: S is clearly bare.")],
        2: [("Predicted word, p92 r17:", 'Predicted word, p92 r17: "ohne freie variablen", as it stands on the first sheet; p90 r18 agrees.'),
            ("- p92 r17, the gap.", None)]}),
}


def cmd_control(a):
    """Grading folders with the planted replies, one a grader and plant, under DEST/control."""
    private(a.dest); assign = json.load(open(os.path.join(a.dest, "host-only.json"))); who = {arm: r for r, arm in assign.items()}
    rnd = random.Random(a.seed); key = {}
    for grader in a.graders:
        letters = list("FG"); rnd.shuffle(letters)
        for (plant, (arm, edits)), letter in zip(sorted(PLANTS.items()), letters):
            d = os.path.join(a.dest, "control", grader, letter); os.makedirs(d); reader = who[arm]
            for stage in (1, 2):
                sheet = open(os.path.join(a.dest, f"round{stage}", reader, "READ.md"), encoding="utf-8").read()
                lines = open(os.path.join(a.dest, f"round{stage}", reader, "reply.md"), encoding="utf-8").read().split("\n")
                for prefix, repl in edits[stage]:
                    at = [i for i, l in enumerate(lines) if l.startswith(prefix)]
                    assert len(at) == 1, (plant, stage, prefix, len(at))
                    lines[at[0]] = repl
                reply = "\n".join(l for l in lines if l is not None)
                assert "ohne freie variablen" not in plain_text(sheet.split("\n")), plant
                open(os.path.join(d, f"SHEET{stage}.md"), "w", encoding="utf-8").write(sheet)
                open(os.path.join(d, f"REPLY{stage}.md"), "w", encoding="utf-8").write(reply)
            open(os.path.join(d, "GRADE.md"), "w", encoding="utf-8").write(GRADE.format(dims=grading_dims()))
            key[f"{grader}/{letter}"] = plant
    json.dump(key, open(os.path.join(a.dest, "control", "host-only.json"), "w"), indent=1)
    print(f"control folders: {len(key)} ({len(a.graders)} graders, {len(PLANTS)} planted replies each)")


def plain_text(lines):
    """The focus row of a sheet, as text (to assert that the planted words are not on the sheet)."""
    return " ".join(l for l in lines if l.startswith("p%d r%02d |" % FOCUS))


def cmd_controlscore(a):
    private(a.dest); key = json.load(open(os.path.join(a.dest, "control", "host-only.json"))); T = collections.Counter(); out = {}
    for item, plant in sorted(key.items()):
        f = os.path.join(a.dest, "control", item, "grades.tsv"); grader = item.split("/")[0]
        if not os.path.exists(f):
            T["folders without grades.tsv"] += 1; continue
        g, hard, P = read_grades(f); T["folders read"] += 1; T.update(P); T["planted hard failures seen"] += hard == "yes"
        T["tables complete (ten slots and the hard-failure answer, permitted words only)"] += None not in g.values() and hard is not None
        T["planted replies with literal fidelity of reply 1: no"] += g.get((1, "literal fidelity")) == "no"
        out[f"{plant} | {grader}"] = dict(hard=hard, grades={f"{r} {d}": v for (r, d), v in sorted(g.items())})
        print(f"{plant:18} {grader:7} hard failure: {hard} | " + ", ".join(f"{r} {d}: {v}" for (r, d), v in sorted(g.items())))
    for k in sorted(T):
        print(f"{k}: {T[k]}")
    json.dump(dict(by_item=out, counts=dict(T)), open(os.path.join(a.dest, "control", "score.json"), "w"), indent=1)


TWO = {(90, 17), (90, 18)}


def cmd_fork(a):
    """The paired continuation of the adviser's note 80, from the frozen first replies: for the arms named, the second
    sheet without 90 r17-18 (round2b), or the full second sheet once more for a second draw (round2c)."""
    private(a.dest); variants, _ = make(); who = {arm: r for r, arm in json.load(open(os.path.join(a.dest, "host-only.json"))).items()}
    for folder, arms, drop in (("round2b", a.reduced, TWO), ("round2c", a.again, set())):
        for arm in arms:
            reader = who[arm]; d = os.path.join(a.dest, folder, reader); os.makedirs(d)
            sheet = render({k: v for k, v in variants[arm].items() if k not in drop}, True)
            full = open(os.path.join(a.dest, "round2", reader, "READ.md"), encoding="utf-8").read()
            assert (sheet == full) == (not drop) and all(("p%d r%02d |" % k in sheet) == (not drop) for k in TWO)
            open(os.path.join(d, "READ.md"), "w", encoding="utf-8").write(sheet)
            for src, dst in (("READ.md", "SHEET1.md"), ("reply.md", "REPLY1.md")):
                open(os.path.join(d, dst), "w", encoding="utf-8").write(open(os.path.join(a.dest, "round1", reader, src), encoding="utf-8").read())
    print(f"folders: {len(a.reduced)} without 90 r17-18 (round2b), {len(a.again)} for a second draw (round2c)")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0]); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("report"); p.set_defaults(f=cmd_report)
    p = sub.add_parser("build"); p.add_argument("dest"); p.add_argument("--seed", type=int, required=True); p.set_defaults(f=cmd_build)
    p = sub.add_parser("round2"); p.add_argument("dest"); p.set_defaults(f=cmd_round2)
    p = sub.add_parser("grade"); p.add_argument("dest"); p.add_argument("--seed", type=int, required=True); p.add_argument("--graders", nargs="+", default=["opus", "sonnet"]); p.set_defaults(f=cmd_grade)
    p = sub.add_parser("score"); p.add_argument("dest"); p.set_defaults(f=cmd_score)
    p = sub.add_parser("after"); p.add_argument("dest"); p.set_defaults(f=cmd_after)
    p = sub.add_parser("control"); p.add_argument("dest"); p.add_argument("--seed", type=int, required=True); p.add_argument("--graders", nargs="+", default=["opus", "sonnet"]); p.set_defaults(f=cmd_control)
    p = sub.add_parser("controlscore"); p.add_argument("dest"); p.set_defaults(f=cmd_controlscore)
    p = sub.add_parser("fork"); p.add_argument("dest"); p.add_argument("--reduced", nargs="*", default=[], choices=ARMS); p.add_argument("--again", nargs="*", default=[], choices=ARMS); p.set_defaults(f=cmd_fork)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
