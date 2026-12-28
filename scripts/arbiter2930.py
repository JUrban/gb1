#!/usr/bin/env python
"""Stage 8h of the scholar loop, tested where the answer is known: the argument as arbiter between two typed
formulas, on places of the 1929/30 lecture where the transcription's formula and a blind reader's formula differ
and the photograph or a second blind reader has said which one the ink has.

    arbiter2930.py packet DEST [--seed 93]     DEST/opus/{TASK.md, pages.md}, DEST/host-only.json
    arbiter2930.py score DEST                  counts; DEST/score.json
    arbiter2930.py publish DEST OUT            the round's tables (no picture is involved)

The places come from the third, blind reading of formulas on transcribed rows and its re-check by a reader of
another model (scripts/gaps2930.py third-score, third-recheck, third-doubts; data/gaps2930/G3, G4;
annotations/gaps2930/answers/recheck):

    readers     two blind readers of two models typed the same formula, not the transcription's, and the photograph,
                looked at on 26 Dec 2026, has the readers' formula                               (the ink: the readers')
    made        a formula that the transcription and both blind readers typed alike, beside the same formula with one
                real change put into it: a letter that one typed where another has another letter, or a sign of
                connection for another, taken from the places of this run                        (the ink: the agreed one)
    garbled     two readers the same, the transcription's formula unbalanced or garbled as typed   (decided by form)
    typing      two readers the same, another way of typing the same ink                            (no choice to make)
    open        two readers the same, looked at and not decided from the photograph

Left out: places where the three typed three formulas, and places where one blind reader typed another formula and
the second the transcription's: looked at in the dry build, 11 of those 15 are one row of two formulas that the
transcription types as one and the reader as two, which is no dispute about a sign.

The reader of the argument gets the page as the edition has it in German (the transcription's rows, and the rows
the transcription leaves out as the second pass typed them), with the asked formula taken out, and the two
candidates in an order drawn at random, typed out by a program in one uniform way.  It is not told that one of
them is a transcription's.  Nothing of a test page is put into a packet.  Nothing in the edition or in the
transcription is changed by this program.
"""
import argparse, collections, glob, hashlib, json, os, random, re, shutil, sys, tempfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [f"{HERE}/scripts/ms1927", f"{HERE}/scripts", f"{HERE}/src", HERE]
os.environ.setdefault("GB_NO_1927", "1")

G3, G4 = f"{HERE}/data/gaps2930/G3", f"{HERE}/data/gaps2930/G4"
RECHECK = f"{HERE}/annotations/gaps2930/answers/recheck/o01"
PUBLISHED = f"{HERE}/annotations/gaps2930"
TEST = {25, 45, 64, 85, 91, 113}
KIND = {"photograph: the readers' formula": "readers", "unbalanced or garbled as typed": "garbled",
        "another way of typing the same ink": "typing", "not decided from the photograph": "open"}
TRUTH = {"readers": "reader", "made": "transcription", "garbled": "reader", "typing": None, "open": None}

BRIEF = """# Which of the two formulas does the argument require?

You get pages of a lecture on mathematical logic of 1929/30, typed from a manuscript in shorthand: German words,
formulas in `$…$` (LaTeX; `\\mathfrak A` is a German capital, `\\overline A` a bar for negation, `(Ex)` "there is an
x", `(x)` "for all x", `\\to`, `\\&`, `\\vee`, `\\sim` between two formulas "equivalent").  Rows marked `r07:` were typed by a transcriber; rows marked `m07:`
are rows the transcriber left out, as a program and two readers typed them: less certain (`[…?]` is a doubtful
reading, `⟨…⟩` an outline nobody read, `¤` a formula nobody typed, `[…]` a gap).  Any typing can have a slip.

At the numbered places `⟦1⟧`, `⟦2⟧`, … a formula stands in the manuscript, and it has been typed in two ways.
Under each page the two typings are listed as `A` and `B`, in an order drawn at random.  A program has typed all
formulas out in one uniform way (`\\overline A` for a bar over A, `\\mathfrak A`, no spaces); how a formula is typed
says nothing.  **You do not get the manuscript.  From the sentence and the argument alone, say which of the two
the writer needs at the place.**

## How to answer

* `A` or `B`: the sentence and the argument require this one and rule the other out: a reader who follows the
  argument would write this one (the letter the sentence has just introduced, the formula the next step uses,
  the term the rule is applied to, the formula that makes the statement true).
* `either`: the argument does not decide.  Both would do; or the two differ only in the way of writing (a
  bracket that changes nothing, a line under a formula, dots written out, a word typed letter by letter); or you
  cannot follow the passage as typed.  **This is a full answer, and a wrong choice costs far more than an
  `either`.**
* `neither`: the argument rules out both.  Then give, in the fourth column, the formula it requires.

Some of the places are known to us and some are not; you cannot tell which.  Do not try to guess what the ink
looks like or who typed which; we want what the argument requires.  The two typings of a place can both be
wrong.  The text between the places is not certain either: do not let one doubtful word decide a place.

## In your folder

`pages.md`: the pages in order, row by row.  Before and after some pages a few rows of the neighbouring page are
given for the context; a place of that page shows there with its number.  The candidates stand under the page a
place belongs to.

## Hand-in

`answers.tsv`, tab-separated, no header, one line for every place:

    number<TAB>A, B, either or neither<TAB>certainty 0 to 100<TAB>for neither: the formula required, else -<TAB>what in the text decides it, or why it is not decided

Last, `done.txt` with one line: how many `A`, `B`, `either`, `neither`.
"""


def uniform(tex):
    """A formula typed out the uniform way; as it was typed if that would change a sign (-> text, changed?).  A wide
    blank between two formulas typed as one (`\\quad`) stays, as one `\\quad`: it is what holds them apart."""
    import arbiter as AR
    t = tex if tex.strip().startswith("$") else f"${tex}$"
    try:
        parts = [AR.show(AR.signs(x))[1:-1] for x in re.split(r"\\q?quad(?![a-zA-Z])", t.strip()[1:-1])]
        u = "$" + "\\quad ".join(x for x in parts if x) + "$"
    except Exception:
        return t, True
    return (u, False) if AR.norm(u) == AR.norm(t) else (t, True)


LINKS = ("\\to", "\\&", "\\vee", "\\sim")
LETTER = re.compile(r"[A-Za-z]|\\mathfrak [A-Za-z]|\\(?:alpha|beta|gamma|delta|epsilon|phi|psi|chi|xi|eta|zeta|Phi|Psi|Gamma|Delta)")


def swap(src, dst):
    """A change that leaves a formula a formula: one or two signs for as many, a letter for a letter or a sign of
    connection for another.  (Runs put in or left out were tried first, in the dry build: an arrow put before a
    formula and an arrow left out between two were decided by the form alone.)"""
    kind = lambda x: "letter" if LETTER.fullmatch(x) else "link" if x in LINKS else None
    return 1 <= len(src) == len(dst) <= 2 and all(kind(x) and kind(x) == kind(y) for x, y in zip(src, dst))


def lopsided(p):
    """Exactly one of the two candidates has a bracket too many or too few: such a place can be decided by the form."""
    import arbiter as AR
    bad = [any(v != (0, False) for k, v in AR.depth(AR.signs(p[c])).items() if k in "([") for c in "AB"]
    return bad[0] != bad[1]


def recheck_folder():
    """The re-check reader's published lists in the layout collate.read_edits expects."""
    d = tempfile.mkdtemp(prefix="recheck_")
    for f in sorted(glob.glob(f"{RECHECK}/page*.edits.tsv")):
        pid = os.path.basename(f).split(".")[0]; os.makedirs(f"{d}/o01/{pid}"); shutil.copyfile(f, f"{d}/o01/{pid}/edits.tsv")
    return f"{d}/o01"


def all_places():
    """Every formula of a transcribed row that the first blind reader typed otherwise than the transcription, with what
    the second blind reader typed and, where two readers agree, how the place was sorted on 26 Dec 2026."""
    import gaps2930 as G
    import formula_check as FC
    from formulas import fnorm, fprinted
    lists, ED = G.third_lists(G4, recheck_folder())
    diff = {(r["name"], r["row"]): r for r in json.load(open(f"{G3}/differing.json", encoding="utf-8"))}
    sorted_ = {(d["page"], d["row"], d["transcription"], d["first"]): d["kind"] for d in json.load(open(f"{G4}/doubts.json", encoding="utf-8"))}
    out = []
    for r in json.load(open(f"{G4}/third.json", encoding="utf-8")):
        name, lid = r["name"], r["row"]
        if (name, lid) not in diff or name not in ED:
            continue
        mine, _ = G.repair_formula_lines([t for t in lists.get(name, []) if t["row"] == lid and (t.get("pg") or name) == name], ED[name])
        at = {f[3]: f for f in G.row_formulas(mine) if f[3] is not None}
        for d in diff[(name, lid)]["formulas"]:
            f = at.get(d["mark"])
            if f is None or not d["third"]:
                continue
            tr, first, second = (tuple(fprinted(x)) for x in (d["transcription"], d["third"], f[2]))
            if second == first and first != tr:
                group = KIND.get(sorted_.get((r["page"], lid, d["transcription"], d["third"])), "unsorted")
            elif second == tr and first != tr:
                group = "transcript"
            else:
                group = "three"
            out.append(dict(page=r["page"], name=name, row=lid, mark=d["mark"], given=r["given"], transcription=d["transcription"], reader=d["third"], second=f[2], group=group))
    agreed = []                                                  # formulas of four or more signs that the transcription and both readers typed alike
    import alignfmt
    from formulas import macros_of, expand
    M = macros_of(open(f"{HERE}/PB-MathLog27-30.tex", encoding="utf-8").read())
    for r in json.load(open(f"{G4}/third.json", encoding="utf-8")):
        name, lid = r["name"], r["row"]
        if (name, lid) in diff or name not in ED:
            continue
        mine, _ = G.repair_formula_lines([t for t in lists.get(name, []) if t["row"] == lid and (t.get("pg") or name) == name], ED[name])
        at = {f[3]: f for f in G.row_formulas(mine) if f[3] is not None}
        al = alignfmt.load(r["page"]); blk = alignfmt.block_of(r["page"])
        key = [expand(t["t"], M) for t in (blk["tokens"][i] for i in al[lid]["spec"] if i < len(blk["tokens"])) if t["k"] == "m" and not t.get("cancelled")]
        marks = [k for k, w in enumerate(r["given"].split(), 1) if "¤" in w]
        if len(marks) != len(key):
            continue
        for k, tex in zip(marks, key):
            f = at.get(k)
            if f is not None and len(fnorm(tex) or ()) >= 4 and tuple(fprinted(tex)) == tuple(fprinted(f[2])):
                agreed.append(dict(page=r["page"], name=name, row=lid, mark=k, given=r["given"], transcription=tex, reader=None, second=f[2], group="made"))
    return out, agreed


def made_places(P, agreed, n, rng, every=()):
    """n places of the group `made`: an agreed formula of a page of the packet, at most two a page and none in a row that
    holds a place, with a wrong candidate made by one real change."""
    import arbiter as AR
    S = lambda p, k: AR.signs(uniform(p[k])[0])
    near, _ = AR.pools([(S(p, k1), S(p, k2)) for p in list(every) or P for k1, k2 in (("transcription", "reader"), ("transcription", "second"), ("reader", "second")) if p.get(k1) and p.get(k2)])
    near = sorted(set((None, a, b) for c, a, b in near if swap(a, b)))
    pages = collections.Counter(p["page"] for p in P); taken = {(p["page"], p["row"]) for p in P}; per = collections.Counter(); out = []
    cand = [x for x in agreed if x["page"] in pages and x["page"] not in TEST and (x["page"], x["row"]) not in taken and "\\quad" not in x["transcription"]]
    rng.shuffle(cand)
    for x in cand:
        if len(out) >= n:
            break
        if per[x["page"]] >= 2 or (x["page"], x["row"]) in taken:
            continue
        truth = S(x, "transcription"); d = AR.near_decoy(truth, near, rng)
        if d is None or uniform(AR.show(d))[1] or len(d) != len(truth):
            continue
        x["reader"] = AR.show(d); out.append(x); per[x["page"]] += 1; taken.add((x["page"], x["row"]))
    return out, len(near), len(cand)


def page_rows(page, asked=()):
    """[(label, text)] of a page in row order: the transcription's rows (`r`), with the formulas at the marks in `asked`
    ({(row, mark): place number}) taken out, and the rows it leaves out as the second pass typed them (`m`)."""
    import alignfmt
    import gaps2930 as G
    from formulas import macros_of
    from lmtext import toks_to_text
    M = page_rows.M = getattr(page_rows, "M", None) or macros_of(open(f"{HERE}/PB-MathLog27-30.tex", encoding="utf-8").read())
    al = alignfmt.load(page) or {}; blk = alignfmt.block_of(page) if al else None; rows = {}; changed = 0
    for lid, rec in sorted(al.items()):
        if not isinstance(rec["spec"], list):
            continue
        toks = [blk["tokens"][i] for i in rec["spec"] if i < len(blk["tokens"])]
        if not toks:
            continue
        marks = [k for k, w in enumerate(toks_to_text(toks).split(), 1) if "¤" in w]; j = [0]

        def fm(tex):
            nonlocal changed
            k = marks[j[0]] if j[0] < len(marks) else None; j[0] += 1
            if (lid, k) in asked:
                return f"⟦{asked[(lid, k)]}⟧"
            u, ch = uniform(tex); changed += ch
            return u
        rows[lid] = ("r", G.expert_text(toks, fm, M))
    pp = f"{PUBLISHED}/{G.name_of(page)}.json"
    if os.path.exists(pp):
        for lid, r in json.load(open(pp, encoding="utf-8"))["rows"].items():
            if int(lid) not in rows and r.get("text"):
                rows[int(lid)] = ("m", r["text"])
    return [(f"{k}{lid:02d}", t) for lid, (k, t) in sorted(rows.items())], changed


def cmd_packet(a):
    import arbiter as AR
    rng = random.Random(a.seed); every, agreed = all_places()
    P = [p for p in every if p["group"] in TRUTH and p["page"] not in TEST]
    left = collections.Counter(p["group"] for p in every if not (p["group"] in TRUTH and p["page"] not in TEST))
    made, n_changes, n_agreed = made_places(P, agreed, a.made, rng, every); P += made
    P.sort(key=lambda p: (p["page"], p["row"], p["mark"]))
    sides = {}
    for g in sorted(set(p["group"] for p in P)):                # as many of each group with the transcription's formula as A as as B
        sel = [p for p in P if p["group"] == g]
        for p, s in zip(sel, AR.drawn(len(sel), rng)):
            sides[id(p)] = s
    for n, p in enumerate(P, 1):
        p["id"] = n; tr, ch1 = uniform(p["transcription"]); rd, ch2 = uniform(p["reader"])
        assert not ch1 and not ch2, "a candidate cannot be typed the uniform way"
        p["transcription_is"] = "A" if sides[id(p)] else "B"
        p["A"], p["B"] = (tr, rd) if sides[id(p)] else (rd, tr)
        assert AR.norm(p["A"]) != AR.norm(p["B"])
    dest = f"{a.dest}/opus"; os.makedirs(dest, exist_ok=False); md = []; changed = 0; words = 0
    pages = sorted({p["page"] for p in P})
    of = lambda page: {(p["row"], p["mark"]): p["id"] for p in P if p["page"] == page}       # a place is taken out wherever its row is shown
    for page in pages:
        asked = of(page)
        rows, ch = page_rows(page, asked); changed += ch
        assert sum(t.count("⟦") for _, t in rows) == len(asked), f"page {page}: a place was not found in its row"
        md += [f"## Page {page}", ""]
        if page - 1 not in TEST and page > 1:
            before, _ = page_rows(page - 1, of(page - 1))
            if before:
                md += [f"(the last rows of page {page - 1}, for the context)", ""] + [f"    {l}: {t}" for l, t in before[-5:]] + [""]
        md += [f"    {l}: {t}" for l, t in rows] + [""]
        if page + 1 not in TEST:
            after, _ = page_rows(page + 1, of(page + 1))
            if after:
                md += [f"(the first rows of page {page + 1}, for the context)", ""] + [f"    {l}: {t}" for l, t in after[:3]] + [""]
        md += ["Candidates:", ""]
        for p in P:
            if p["page"] == page:
                md += [f"* ⟦{p['id']}⟧  A: `{p['A']}`   B: `{p['B']}`"]
        md += [""]
    text = "\n".join(md) + "\n"; words = len(text.split())
    open(f"{dest}/pages.md", "w", encoding="utf-8").write(text); open(f"{dest}/TASK.md", "w", encoding="utf-8").write(BRIEF)
    json.dump(dict(seed=a.seed, places=[{k: v for k, v in p.items() if k != "given"} for p in P]), open(f"{a.dest}/host-only.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    g = collections.Counter(p["group"] for p in P)
    print(f"places: {len(P)} on {len(pages)} pages: " + ", ".join(f"{k} {v}" for k, v in sorted(g.items())) + f"; left out: {dict(left)}; on test pages: {sum(p['page'] in TEST for p in P)}")
    print(f"for the group `made`: {n_changes} different real changes of a letter or a sign of connection to draw from, {n_agreed} agreed formulas on the packet's pages")
    print(f"words in the pages: {words}; context formulas left as typed because the uniform typing would change a sign: {changed}; "
          f"the transcription's formula shown as A at {sum(p['transcription_is'] == 'A' for p in P)} of {len(P)}")
    # does the typing give the transcription's candidate away?  signs that only one side's candidates use
    use = {s: collections.Counter() for s in ("transcription", "reader")}
    for p in P:
        for s in use:
            use[s].update(set(x for x in AR.signs(uniform(p[s])[0]) if x.startswith("\\")))
    only = {s: sorted(k for k, v in use[s].items() if v >= 3 and not use[o][k]) for s, o in (("transcription", "reader"), ("reader", "transcription"))}
    print("commands that three or more candidates of one side use and none of the other:", only)
    for g in sorted(set(p["group"] for p in P)):                # the same, group by group, from two candidates on
        u = {s: collections.Counter() for s in use}
        for p in P:
            if p["group"] == g:
                for s in u:
                    u[s].update(set(x for x in AR.signs(uniform(p[s])[0]) if x.startswith("\\")))
        print(f"   {g}:", {s: sorted(k for k, v in u[s].items() if v >= 2 and not u[o][k]) for s, o in (("transcription", "reader"), ("reader", "transcription"))},
              "| the transcription's longer at", sum(len(AR.norm(p["transcription"])) > len(AR.norm(p["reader"])) for p in P if p["group"] == g),
              "shorter at", sum(len(AR.norm(p["transcription"])) < len(AR.norm(p["reader"])) for p in P if p["group"] == g))
    full = text.replace(" ", "")                                 # a candidate must not stand in the pages outside its own line
    for p in P:
        for s in "AB":
            n = full.count(p[s].replace(" ", ""))
            if n > 1 and len(AR.norm(p[s])) >= 6:
                print(f"   place {p['id']} ({p['group']}): candidate {s} ({'the transcription' if p['transcription_is'] == s else 'the reader'}'s) stands {n - 1} more time(s) in the pages")
    L = lambda s: [len(AR.norm(p[s])) for p in P]
    print(f"signs in a candidate, median: the transcription's {sorted(L('transcription'))[len(P) // 2]}, the reader's {sorted(L('reader'))[len(P) // 2]}; "
          f"the transcription's is the longer one at {sum(a_ > b for a_, b in zip(L('transcription'), L('reader')))}, the shorter at {sum(a_ < b for a_, b in zip(L('transcription'), L('reader')))}")
    print("places where exactly one candidate has a bracket too many or too few:", dict(collections.Counter(p["group"] for p in P if lopsided(p))))
    for f in ("TASK.md", "pages.md"):
        print(f"  {f}: sha256 {hashlib.sha256(open(f'{dest}/{f}', 'rb').read()).hexdigest()[:16]}")


def copies(dest):
    """{place: the candidate (A or B) that stands elsewhere in the text of its own page's section and the other does not}:
    a rule that needs no understanding, to hold beside the reader (the other worker's note 111-arbiter measured
    this shortcut on H92).  Typed formulas are compared without blanks; the candidate lines are not text."""
    host = json.load(open(f"{dest}/host-only.json", encoding="utf-8")); out = {}
    sec = re.split(r"^## Page (\d+)\s*$", open(f"{dest}/opus/pages.md", encoding="utf-8").read(), flags=re.M)
    text = {int(sec[i]): "".join(l for l in sec[i + 1].split("\n") if not l.startswith("* ⟦")).replace(" ", "") for i in range(1, len(sec), 2)}
    for p in host["places"]:
        has = {c: p[c].replace(" ", "")[1:-1] in text[p["page"]] for c in "AB"}
        if has["A"] != has["B"]:
            out[p["id"]] = "A" if has["A"] else "B"
    return out


def judge(dest):
    import arbiter as AR
    host = json.load(open(f"{dest}/host-only.json", encoding="utf-8")); ans = AR.read_answers(f"{dest}/opus/answers.tsv"); rows = []
    for p in host["places"]:
        x = ans.get(p["id"]) or dict(answer="no answer", certainty="", formula="", reason="")
        took = {"A": "transcription" if p["transcription_is"] == "A" else "reader", "B": "transcription" if p["transcription_is"] == "B" else "reader"}.get(x["answer"], x["answer"])
        truth = TRUTH[p["group"]]
        res = "no choice" if took in ("either", "neither", "no answer") else ("no truth" if truth is None else "right" if took == truth else "wrong")
        rows.append(dict(p, took=took, result=res, certainty=x["certainty"], required=x["formula"], reason=x["reason"]))
    return rows


def cmd_score(a):
    rows = judge(a.dest); T = collections.Counter()
    for r in rows:
        T[(r["group"], r["took"])] += 1; T[(r["group"], "places")] += 1
    print(f"answers: {sum(r['took'] != 'no answer' for r in rows)} of {len(rows)}")
    print("| group | places | took the transcription's | the reader's | either | neither |")
    for g in ("readers", "made", "garbled", "typing", "open"):
        print(f"| {g} | {T[(g, 'places')]} | {T[(g, 'transcription')]} | {T[(g, 'reader')]} | {T[(g, 'either')]} | {T[(g, 'neither')]} |")
    key = [r for r in rows if r["group"] in ("readers", "made")]; dec = [r for r in key if r["result"] in ("right", "wrong")]
    right = sum(r["result"] == "right" for r in dec)
    wrong = {g: sum(r["result"] == "wrong" for r in dec if r["group"] == g) for g in ("readers", "made")}
    print(f"the two groups where the ink is known: {len(key)} places, decided {len(dec)}, right {right} ({100 * right / max(1, len(dec)):.0f} %); wrong: {wrong}")
    sub = [r for r in dec if not lopsided(r)]
    print(f"   of them with both candidates balanced in their brackets, or both not: {sum(not lopsided(r) for r in key)} places, decided {len(sub)}, right {sum(r['result'] == 'right' for r in sub)}")
    side = collections.Counter((r["group"], r["took"]) for r in dec)
    print(f"   took the transcription's formula: where it is the ink's (made) {side[('made', 'transcription')]} of {sum(r['group'] == 'made' for r in dec)} decided, "
          f"where it is not (readers) {side[('readers', 'transcription')]} of {sum(r['group'] == 'readers' for r in dec)} decided")
    cp = copies(a.dest); side = lambda r, c: "transcription" if r["transcription_is"] == c else "reader"
    for g in ("readers", "made"):
        sel = [r for r in key if r["group"] == g and r["id"] in cp]
        print(f"   without understanding, the candidate that stands elsewhere on the page ({g}): decides {len(sel)} of {sum(r['group'] == g for r in key)}, "
              f"right {sum(side(r, cp[r['id']]) == TRUTH[g] for r in sel)}; the reader took the same candidate at {sum(r['took'] == side(r, cp[r['id']]) for r in sel)}")
    ok = len(dec) >= a.min_decided and right >= a.share * len(dec) and max(wrong.values()) <= a.max_wrong
    print(f"rule (decided at {a.min_decided} or more, right at {round(100 * a.share)} % or more of them, wrong at no more than {a.max_wrong} in either group): {'met' if ok else 'not met'}")
    cert = lambda sel: sorted(int(r["certainty"]) for r in sel if str(r["certainty"]).strip().isdigit())
    for name, sel in (("right", [r for r in dec if r["result"] == "right"]), ("wrong", [r for r in dec if r["result"] == "wrong"])):
        c = cert(sel); print(f"certainty where {name}: " + (f"median {c[len(c) // 2]}, lowest {c[0]}, highest {c[-1]}" if c else "-"))
    json.dump(dict(rows=rows, rule_met=ok, decided=len(dec), right=right, wrong=wrong), open(f"{a.dest}/score.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def cmd_publish(a):
    rows = json.load(open(f"{a.dest}/score.json", encoding="utf-8")); os.makedirs(a.out, exist_ok=True)
    for f in ("TASK.md", "pages.md", "answers.tsv"):
        shutil.copyfile(f"{a.dest}/opus/{f}", f"{a.out}/{f}")
    with open(f"{a.out}/places.tsv", "w", encoding="utf-8") as f:
        f.write("place\tpage\trow\tgroup\tA\tB\tthe transcription's is\tthe reader took\tresult\tcertainty\tformula required (neither)\treason\n")
        for r in rows["rows"]:
            f.write("\t".join(str(r[k]) for k in ("id", "page", "row", "group", "A", "B", "transcription_is", "took", "result", "certainty", "required", "reason")) + "\n")
    json.dump({k: v for k, v in rows.items() if k != "rows"}, open(f"{a.out}/outcome.json", "w", encoding="utf-8"), indent=1)
    print(f"{a.out}: {len(rows['rows'])} places")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0]); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("packet"); p.add_argument("dest"); p.add_argument("--seed", type=int, default=93); p.add_argument("--made", type=int, default=15); p.set_defaults(f=cmd_packet)
    p = sub.add_parser("score"); p.add_argument("dest"); p.add_argument("--min-decided", type=int, default=15); p.add_argument("--share", type=float, default=0.85)
    p.add_argument("--max-wrong", type=int, default=3); p.set_defaults(f=cmd_score)
    p = sub.add_parser("publish"); p.add_argument("dest"); p.add_argument("out"); p.set_defaults(f=cmd_publish)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
