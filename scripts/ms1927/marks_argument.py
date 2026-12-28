#!/usr/bin/env python
"""What must stand at an unread formula mark, from the argument alone (the other half of stage 8g on the 1927 notebook).

    marks_argument.py packet LISTS DEST [--per-page 2 --planted 8 --seed 91 --readers opus]
    marks_argument.py score DEST BLIND [--controls]     DEST against its hidden controls and against the blind readers of BLIND
    marks_argument.py check DEST                        evaluator: the formula score of the held-back blocks, sums only
    marks_argument.py publish DEST BLIND OUT [--applied]

A reader gets the collated text of the pages, row by row, with numbered places ⟦n⟧ where a formula stands untyped,
and no picture.  The reader names the formula that the sentence and the argument fix, or `not determined`, or
`nothing`.  Hidden controls: typed formulas of the same pages taken out (the collator and the second formula reader
typed them alike), and places set between two plain words.  The blind readers of marks.py saw the ink and no
argument; this reader sees the argument and no ink, and neither sees the other's answers.  A mark is settled only
where the two agree: the mathematics may choose among readings the ink allows, and here it is asked first what it
would choose, before it is told what the ink allows.
"""
import argparse, collections, itertools, json, os, random, re, shutil, sys

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [f"{HERE}/scripts/ms1927", f"{HERE}/scripts", f"{HERE}/src", HERE]
import marks as MK  # noqa: E402

PLACE = "⟦{}⟧"


def page_rows(tokens, pname):
    rows = collections.defaultdict(list)
    for i, t in enumerate(tokens):
        if (t.get("pg") or pname) == pname:
            rows[t["row"]].append(i)
    return dict(sorted(rows.items()))


def piece(t):
    """A token as the edition prints it (collate.collated_text), without the classes of the first reading: a word or
    formula of the collator plain from certainty 80 and as `[…?]` below, a formula that the second formula reader
    typed otherwise as doubtful, an outline seen and not read as ⟨…⟩."""
    import collate as C
    from formulas import fnorm
    x = t["text"]
    if t.get("cert") is None or MK.MARK in x or (t.get("fragment_of") and not any(ch.isalnum() for ch in x)):
        return x
    sure = t["cert"] >= 80
    if x.startswith("$"):
        second = t.get("second")
        if second is not None and not second["same"] and len(fnorm(x) or ()) >= C.SECOND_FROM and not C.settled(t):
            sure = False
        return x if sure else f"[{x} ?]"
    if not x.strip("?.,;:!()"):
        return "⟨…⟩"
    return x if sure else f"[{x}?]"


def row_text(tokens, idx, at=None, before=None):
    """A row with numbered places: `at` {token index: id} for a mark or a formula taken out, `before` {token index:
    id} for a place set before a word; any other unread mark as ◌, struck text as ~~…~~."""
    at, before = at or {}, before or {}; parts = []
    for i in idx:
        t = tokens[i]; x = t["text"]
        if i in before:
            parts.append((PLACE.format(before[i]), False))
        if i in at:
            s = x.replace(MK.MARK, PLACE.format(at[i])) if MK.MARK in x else PLACE.format(at[i])
        else:
            s = piece(t).replace(MK.MARK, MK.OTHER)
        parts.append((s, bool(t["struck"])))
    out = []
    for gone, group in itertools.groupby(parts, key=lambda p: p[1]):
        run = " ".join(p[0] for p in group)
        out.append(f"~~{run}~~" if gone else run)
    return " ".join(out)


def controls(lists, pages, per_page, n_planted, rng, taken):
    """Hidden controls on the given pages: up to per_page typed formulas taken out a page, and n_planted places set
    between two plain words (at most one a page)."""
    import loop_marks as LM
    formula, planted = [], []
    for n in sorted(pages, key=lambda n: lists[n]["page"]):
        T = lists[n]["tokens"]; cand = []; gaps = []
        for r, idx in page_rows(T, n).items():
            if (n, r) in taken or any(T[i]["struck"] or MK.MARK in T[i]["text"] or "⟨" in T[i]["text"] for i in idx):
                continue
            fs = [i for i in idx if T[i]["text"].startswith("$")]
            for i in fs:
                t = T[i]; nm = LM.norm(t["text"]) if t["text"].endswith("$") else None
                if isinstance(nm, tuple) and 1 <= len(nm) <= 6 and (t.get("cert") or 0) >= 80 and (t.get("second") or {}).get("same") is True:
                    cand.append((r, i))
            plain = [i for i in idx if T[i].get("cert") is None and re.fullmatch(r"[^\W\d_]+[.,;:]?", T[i]["text"])]
            if not fs and len(plain) == len(idx) >= 6:
                gaps.append((r, idx[rng.randrange(2, len(idx) - 1)]))
        rng.shuffle(cand); used = set()
        for r, i in cand:
            if len(used) < per_page and not any(abs(r - u) <= 1 for u in used):
                formula.append(dict(pname=n, page=lists[n]["page"], row=r, i=i, kind="control", key=T[i]["text"])); used.add(r)
        if gaps:
            r, i = rng.choice(gaps); planted.append(dict(pname=n, page=lists[n]["page"], row=r, i=i, kind="control", key="nothing", planted=True))
    rng.shuffle(planted)
    rows_f = {(c["pname"], c["row"]) for c in formula}
    planted = [p for p in planted if (p["pname"], p["row"]) not in rows_f][:n_planted]
    return formula + planted


BRIEF = """# What must stand at the place?

You get pages of lecture notes of a logician, written in the 1920s in shorthand, as a program and several readers
have typed them: German words in lower case, formulas in `$…$` (LaTeX; `\\mathfrak{A}` is a German capital,
`\\overline{A}` a bar for negation, `(Ex)` "there is an x", `(x)` "for all x", `\\to`, `\\&`, `\\vee`).  The typing
has mistakes: a word can be wrong or missing; `⟨…⟩` is an outline nobody read, `[…?]` a doubtful reading, `~~…~~`
text the writer struck out, `◌` a formula nobody typed (not your concern).

At the numbered places `⟦1⟧`, `⟦2⟧`, … something stands in the manuscript that is not shorthand (a formula, a
single letter, a numeral, a name in ordinary letters) and it is not typed here.  **You do not get the
manuscript.  From the sentence and the argument alone, say what stands at each place.**

## How to answer

* If the sentence and the argument fix what stands there, type it as the pages type formulas, in `$…$`.  Fixed
  means: a reader who follows the argument would write this and nothing else, down to the letters (the letter
  that the sentence has just introduced, the formula it goes on to use, the term the rule is applied to).
* If the text does not fix it (several formulas would do, a free choice of letter, or you cannot follow the
  passage as typed), answer `not determined`.  **This is a full answer, and a wrong formula costs far more.**
  You may add the likeliest candidates in the last column.
* If the sentence is complete as it stands and nothing is missing at the place, answer `nothing`.

Some of the places are known to us and some are not; you cannot tell which.  Do not try to guess what a reader
of the ink might have seen: we want what the argument requires, so that it can be compared with the ink
afterwards.

## In your folder

`pages.md`: the pages in order, row by row (`l07:` is row 7 of the page).  Before and after some pages a few
rows of the neighbouring page are given for the context; they hold no places.

## Hand-in

`answers.tsv`, tab-separated, no header, one line for every place:

    number<TAB>$...$ (or not determined, or nothing)<TAB>certainty 0 to 100<TAB>what in the text fixes it, or why it is not fixed

Last, `done.txt` with one line: how many formulas, how many `not determined`, how many `nothing`.
"""


def cmd_packet(a):
    rng = random.Random(a.seed); lists = MK.load_lists(a.lists)
    asked = MK.asked_places(lists); pages = sorted({x["pname"] for x in asked}, key=lambda n: lists[n]["page"])
    ctl = controls(lists, pages, a.per_page, a.planted, rng, taken={(x["pname"], x["row"]) for x in asked})
    places = sorted(asked + ctl, key=lambda x: (x["page"], x["row"], x["i"]))
    for k, x in enumerate(places, 1):
        x["id"] = k
    order = sorted(lists, key=lambda n: lists[n]["page"]); md = []
    for n in pages:
        T = lists[n]["tokens"]; rows = page_rows(T, n); k = order.index(n)
        at = {x["i"]: x["id"] for x in places if x["pname"] == n and not x.get("planted")}; before = {x["i"]: x["id"] for x in places if x["pname"] == n and x.get("planted")}
        prev = order[k - 1] if k and lists[order[k - 1]]["page"] == lists[n]["page"] - 1 and order[k - 1] not in pages else None
        nxt = order[k + 1] if k + 1 < len(order) and lists[order[k + 1]]["page"] == lists[n]["page"] + 1 and order[k + 1] not in pages else None
        md += [f"## Page {lists[n]['page']}", ""]
        if prev:
            R = page_rows(lists[prev]["tokens"], prev)
            md += [f"(the end of page {lists[prev]['page']}, for the context)", ""] + [f"    l{r:02d}: {row_text(lists[prev]['tokens'], idx)}" for r, idx in list(R.items())[-6:]] + [""]
        md += [f"    l{r:02d}: {row_text(T, idx, at, before)}" for r, idx in rows.items()] + [""]
        if nxt:
            R = page_rows(lists[nxt]["tokens"], nxt)
            md += [f"(the beginning of page {lists[nxt]['page']}, for the context)", ""] + [f"    l{r:02d}: {row_text(lists[nxt]['tokens'], idx)}" for r, idx in list(R.items())[:6]] + [""]
    os.makedirs(a.dest, exist_ok=False)
    for name in a.readers.split(","):
        os.makedirs(f"{a.dest}/{name}")
        open(f"{a.dest}/{name}/pages.md", "w", encoding="utf-8").write("# The pages\n\n" + "\n".join(md) + "\n")
        open(f"{a.dest}/{name}/TASK.md", "w", encoding="utf-8").write(BRIEF)
    json.dump(dict(seed=a.seed, lists=os.path.abspath(a.lists), places=places), open(f"{a.dest}/host-only.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    text = "\n".join(md); C = [x for x in places if x["kind"] == "control"]
    assert all(text.count(PLACE.format(x["id"])) == 1 for x in places), "a place is missing from the pages or stands twice"
    print(f"places: {len(places)}: asked {len(asked)} on {len(pages)} pages, hidden controls {len(C)}: {sum(not x.get('planted') for x in C)} formulas taken out, "
          f"{sum(bool(x.get('planted')) for x in C)} places between words; controls on pages inside held-back blocks: {sum(x['page'] in MK.HELD for x in C)}; "
          f"words in pages.md: {len(text.split())}")


def read_answers(path):
    out = {}
    if os.path.exists(path):
        for ln in open(path, encoding="utf-8"):
            c = ln.rstrip("\n").split("\t")
            m = re.fullmatch(r"\D*(\d+)\D*", c[0].strip()) if c else None
            if m and len(c) >= 2:
                out[int(m.group(1))] = (c[1].strip(), c[2].strip() if len(c) > 2 else "", c[3].strip() if len(c) > 3 else "")
    return out


def kind_of(answer):
    import loop_marks as LM
    a = answer.strip().lower().strip("`.")
    if a.startswith("not determined") or a in ("undetermined", "cannot tell"):
        return "not determined", None
    n = LM.norm(MK.plain(answer))
    if n == "nothing":
        return "nothing", None
    return ("formula", n) if isinstance(n, tuple) and n else ("not determined", None)


def judge(dest, blind):
    """(places, answers by reader, score): the controls, and each asked mark against the blind readers of BLIND."""
    import loop_marks as LM
    host = json.load(open(f"{dest}/host-only.json", encoding="utf-8")); places = host["places"]
    B = {x["name"]: x for x in json.load(open(f"{blind}/score.json", encoding="utf-8"))["asked"]}
    readers = sorted(n for n in os.listdir(dest) if os.path.isdir(f"{dest}/{n}") and os.path.exists(f"{dest}/{n}/answers.tsv"))
    ans = {n: read_answers(f"{dest}/{n}/answers.tsv") for n in readers}; score = dict(readers={}, asked=[])
    for n in readers:
        F = [x for x in places if x["kind"] == "control" and not x.get("planted")]; Pl = [x for x in places if x.get("planted")]
        k = {x["id"]: kind_of(ans[n].get(x["id"], ("not determined",))[0]) for x in places}
        com = [x for x in F if k[x["id"]][0] == "formula"]; right = [x for x in com if k[x["id"]][1] == LM.norm(x["key"])]
        score["readers"][n] = dict(answers=len(ans[n]), of=len(places), formula_controls=len(F), committed=len(com), committed_right=len(right),
                                   said_nothing_at_a_formula=sum(k[x["id"]][0] == "nothing" for x in F), planted=len(Pl),
                                   planted_no_formula=sum(k[x["id"]][0] != "formula" for x in Pl), planted_nothing=sum(k[x["id"]][0] == "nothing" for x in Pl),
                                   wrong_controls=sorted(x["id"] for x in com if x not in right))
    for x in places:
        if x["kind"] != "asked":
            continue
        b = B[x["name"]]; bl = {n: MK.plain(v["answer"]) for n, v in b["answers"].items()}; bn = {n: LM.norm(v) for n, v in bl.items()}
        row = dict(name=x["name"], id=x["id"], page=x["page"], pname=x["pname"], row=x["row"], k=x["k"], ord=b["ord"], group=b["group"], blind=b["decision"], same_place=b["same_place"],
                   answers=b["answers"], argument={n: dict(answer=ans[n].get(x["id"], ("", "", ""))[0], certainty=ans[n].get(x["id"], ("", "", ""))[1], reason=ans[n].get(x["id"], ("", "", ""))[2]) for n in readers})
        score["asked"].append(row)
    return places, ans, readers, score


def decide(row, counting):
    """What the edition does at a mark once both halves are in.  Printed as a doubtful formula only where both blind
    readers typed the same at the same place and every counting reader of the argument names that formula; taken out
    only where both blind readers found nothing and every counting reader of the argument says `nothing`."""
    import loop_marks as LM
    if not counting:
        return "the mark stays", None, "no reader of the argument counts"
    arg = [kind_of(row["argument"][n]["answer"]) for n in counting]
    if row["blind"] == "printed as doubtful":
        typed = LM.norm(MK.plain(next(iter(row["answers"].values()))["answer"]))
        if all(k == "formula" and v == typed for k, v in arg):
            first = sorted(row["answers"])[0]
            return "printed as doubtful", f"[{row['answers'][first]['answer'].strip()}?]", "both blind readers typed it at the same place, and a reader who had the argument and no ink named the same formula"
        if any(k == "formula" for k, v in arg):
            return "the mark stays", None, "both blind readers typed the same; the reader of the argument named another formula"
        if any(k == "nothing" for k, v in arg):
            return "the mark stays", None, "both blind readers typed the same; the reader of the argument misses nothing there"
        return "the mark stays", None, "both blind readers typed the same; the argument does not fix the formula"
    if row["blind"] == "taken out":
        if all(k == "nothing" for k, v in arg):
            return "taken out", "", "both blind readers found nothing of the row's own at the mark, and the reader of the argument misses nothing there"
        return "the mark stays", None, "both blind readers found nothing at the mark; the reader of the argument expects something there"
    one = [n for n, v in row["answers"].items() if any(k == "formula" and LM.norm(MK.plain(v["answer"])) == f for k, f in arg)]
    if one and row["same_place"] is not False:
        return "the mark stays", None, "one of the two blind readers typed what the reader of the argument named: a candidate, listed"
    return "the mark stays", None, "the blind readers did not agree"


def passes(v, a):
    return (v["committed"] >= a.min_committed and v["committed_right"] >= a.share * v["committed"] and v["planted_no_formula"] >= a.min_planted)


def cmd_score(a):
    places, ans, readers, score = judge(a.dest, a.blind)
    for n in readers:
        v = score["readers"][n]
        print(f"{n}: answers {v['answers']} of {v['of']}; formulas taken out: named a formula at {v['committed']} of {v['formula_controls']}, the one that stood there at {v['committed_right']}; "
              f"answered `nothing` where a formula stood: {v['said_nothing_at_a_formula']}; places between words: no formula named at {v['planted_no_formula']} of {v['planted']} (`nothing` at {v['planted_nothing']})")
    counting = [n for n in readers if passes(score["readers"][n], a)]
    print("counting readers of the argument:", ", ".join(counting) or "none")
    tally = collections.Counter()
    for row in score["asked"]:
        row["decision"], row["printed"], row["why"] = decide(row, counting)
        kinds = "/".join(kind_of(row["argument"][n]["answer"])[0] for n in readers)
        tally[("blind: " + row["blind"], "argument: " + kinds, "-> " + row["decision"] + ((": " + row["why"]) if row["decision"] == "the mark stays" else ""))] += 1
        tally[(row["group"], row["decision"], "")] += 1
    json.dump(score, open(f"{a.dest}/score.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    for k, v in sorted(tally.items()):
        print("  " + " | ".join(x for x in k if x) + f": {v}")
    if a.controls:
        for x in places:
            if x["kind"] == "control" and x["page"] not in MK.HELD:
                print(f"  {x['id']:>3} p{x['page']:03d} l{x['row']:02d} ({'between words' if x.get('planted') else 'formula'}) key {x['key']} | " +
                      " | ".join(f"{n}: {ans[n].get(x['id'], ('-', '', ''))[0]} ({ans[n].get(x['id'], ('', '-', ''))[1]})" for n in readers))


def cmd_check(a):
    """Evaluator.  Opens the transcription; prints sums over the held-back blocks and nothing else."""
    import collate as C
    host = json.load(open(f"{a.dest}/host-only.json", encoding="utf-8")); score = json.load(open(f"{a.dest}/score.json", encoding="utf-8"))
    lists = MK.load_lists(host["lists"]); marks = score["asked"]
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
            A1[n], done = MK.apply_outcome(A0[n], n, marks) if n in lists else ([], []); applied += len(done)
        f0, f1 = C.formulas(b, A0, read)[0], C.formulas(b, A1, read)[0]
        T["blocks"] += 1; T["pages"] += len(read)
        for k in ("n", "exact", "off", "unread", "extra", "wrong", "symbols"):
            T[f"{k} before"] += f0.get(k, 0); T[f"{k} after"] += f1.get(k, 0)
    print(f"held-back blocks with pages of the edition: {T['blocks']} ({T['pages']} pages); marks changed by the outcome on them: {applied}")
    for k in ("n", "exact", "off", "unread", "extra", "wrong", "symbols"):
        print(f"  formulas, {k}: {T[k + ' before']} -> {T[k + ' after']}")
    ok = T["exact after"] >= T["exact before"]
    h90 = ok and (T["off after"] + T["extra after"]) - (T["off before"] + T["extra before"]) <= T["exact after"] - T["exact before"]
    print("gate as registered for this round (no formula that agreed with the transcription symbol for symbol is lost):", "met" if ok else "NOT met")
    print("the rule of H90 beside it (and formulas read otherwise or where the transcription has none rise by no more than exact rises):", "met" if h90 else "NOT met")
    json.dump(dict(T, gate_met=ok, rule_of_h90_met=h90, changed=applied), open(f"{a.dest}/check.json", "w", encoding="utf-8"), indent=1)


def cmd_publish(a):
    """publish DEST BLIND OUT: the round without the blind round's pictures: places, pages, answers, the outcome of the two halves."""
    os.makedirs(a.out, exist_ok=True)
    host = json.load(open(f"{a.dest}/host-only.json", encoding="utf-8")); score = json.load(open(f"{a.dest}/score.json", encoding="utf-8"))
    blind = json.load(open(f"{a.blind}/score.json", encoding="utf-8"))
    with open(f"{a.out}/places.tsv", "w", encoding="utf-8") as f:
        f.write("number\tpage\tphoto side\trow\tkind\tkey\n")
        for x in host["places"]:
            f.write("\t".join(str(v) for v in (x["id"], x["page"], x["pname"], x["row"], ("place between words" if x.get("planted") else "formula taken out") if x["kind"] == "control" else "asked: " + x["name"],
                                               x["key"] if x["kind"] == "control" else "-")) + "\n")
    readers = sorted(score["readers"])
    for n in readers:
        os.makedirs(f"{a.out}/{n}", exist_ok=True); shutil.copy(f"{a.dest}/{n}/answers.tsv", f"{a.out}/{n}/answers.tsv")
    shutil.copy(f"{a.dest}/{readers[0]}/pages.md", f"{a.out}/pages.md"); shutil.copy(f"{a.dest}/{readers[0]}/TASK.md", f"{a.out}/TASK.md")
    out = dict(applied_to_the_edition=bool(a.applied), readers=blind["readers"],
               argument_readers={n: dict({"model": MK.MODELS.get(n, n)}, **score["readers"][n]) for n in readers},
               marks=[{k: x.get(k) for k in ("name", "id", "page", "pname", "row", "k", "ord", "decision", "printed", "why", "blind", "same_place", "answers", "argument")} for x in score["asked"]])
    json.dump(out, open(f"{a.out}/outcome.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    if os.path.exists(f"{a.dest}/check.json"):
        shutil.copy(f"{a.dest}/check.json", f"{a.out}/check.json")
    print(f"{a.out}: {len(host['places'])} places, {len(readers)} readers;", dict(collections.Counter(x["decision"] for x in out["marks"])), "| no pictures")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0]); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("packet"); p.add_argument("lists"); p.add_argument("dest"); p.add_argument("--per-page", type=int, default=2); p.add_argument("--planted", type=int, default=8)
    p.add_argument("--seed", type=int, default=91); p.add_argument("--readers", default="opus"); p.set_defaults(f=cmd_packet)
    p = sub.add_parser("score"); p.add_argument("dest"); p.add_argument("blind"); p.add_argument("--controls", action="store_true"); p.add_argument("--min-committed", type=int, default=10)
    p.add_argument("--share", type=float, default=0.8); p.add_argument("--min-planted", type=int, default=6); p.set_defaults(f=cmd_score)
    p = sub.add_parser("check"); p.add_argument("dest"); p.set_defaults(f=cmd_check)
    p = sub.add_parser("publish"); p.add_argument("dest"); p.add_argument("blind"); p.add_argument("out"); p.add_argument("--applied", action="store_true"); p.set_defaults(f=cmd_publish)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
