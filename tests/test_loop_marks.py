"""Unread formula marks of the edition with the scholar loop's readings (scripts/loop_marks.py, block G of a page)."""
import json, os, sys, tempfile
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, "src"), os.path.join(HERE, "scripts"), HERE]
import loop_marks as LM  # noqa: E402


def led(line, change, ink, verdict="holds with a change the ink shows"):
    return [line, "page018", "r16", "step", "a claim", "a check", "FAIL", change, ink, verdict]


def test_a_reading_is_taken_only_at_an_unread_mark_of_the_row_and_only_if_the_ink_is_said_to_show_it():
    pages = {18: {16: 1}, 19: {12: 1}, 20: {}}
    ledgers = {("c05", "L17"): led("L17", "r16.10: ¤ → $\\mathfrak{F}$", "shown 97"),
               ("c05", "L18"): led("L18", "r16.2: der → die", "shown 90"),                    # a word of the row, not the mark
               ("c05", "L31"): led("L31", "r12.3: ¤ → $\\mathfrak{G}$", "not shown 95", "fails on the paper"),
               ("c05", "L40"): led("L40", "r05.1: unread -> $x$", "shown 90")}                  # a row without an unread mark
    changes = {("c05", 18): [["r16.10", "change", "$\\mathfrak{F}$", "97", "a German F", "L17"], ["r16.2", "change", "die", "90", "an e", "L18"]],
               ("c05", 19): [["r12.3", "change", "$\\mathfrak{G}$", "95", "round head", "L31"]],
               ("c05", 20): [["r05.1", "change", "$x$", "90", "a cross", "L40"]]}
    got = LM.readings(pages, ledgers, changes)
    assert got == [dict(page=18, row=16, reading="$\\mathfrak{F}$", certainty=97, seen="a German F", ledger="c05 L17", verdict="holds with a change the ink shows")]


def test_block_g_lists_the_loops_reading_and_leaves_the_mark():
    from edition import machine as M
    with tempfile.TemporaryDirectory() as tmp:
        f = f"{tmp}/unread_marks.json"
        json.dump(dict(readings=[dict(page=18, row=16, reading="$\\mathfrak{F}$", certainty=97, seen="a German F | hooked stem", ledger="c05 L17", verdict="holds with a change the ink shows")]), open(f, "w"))
        lines = M.loop_marks(18, f)
        assert lines[0].startswith("**Formula mark left unread, as a reader of the scholar loop read it**") and "the mark `¤` stays" in lines[0]
        assert lines[3] == "| l16 | $\\mathfrak{F}$ | 97 | a German F / hooked stem | c05 L17: holds with a change the ink shows |"
        assert M.loop_marks(19, f) == []


def test_what_is_printed_at_a_mark_after_the_round():
    F = "$\\mathfrak{F}$"; two = ["opus", "sonnet"]
    assert LM.decide(dict(opus=F, sonnet="$\\frF$"), F, [], two) == ("printed", F, "both readers typed what the reader of the loop read")
    assert LM.decide(dict(opus="$I$", sonnet="$S I$"), "S I.", [], two)[:2] == ("printed as doubtful", "[S I?]")
    assert LM.decide(dict(opus="$x$", sonnet="nothing"), F, [], two)[0] == "the mark stays"
    assert LM.decide(dict(opus=F, sonnet=F), F, [], ["opus"])[0] == "printed as doubtful"          # one counting reader is never enough to print
    # a mark the loop has not read: doubtful if both typed the same
    assert LM.decide(dict(opus="$P$", sonnet="$P$"), None, [LM.norm("$S$") + LM.norm("$P$")], two)[:2] == ("printed as doubtful", "[$P$?]")
    assert LM.decide(dict(opus="$P$", sonnet="cannot read"), None, [], two)[0] == "the mark stays"
    assert LM.decide(dict(opus="nothing", sonnet="nothing"), None, [], two)[0] == "the mark stays"
    # ... unless both typed a run of four or more signs of a neighbouring row, however they cut it into formulas
    near = [LM.norm("$+(M \\& S)$") + LM.norm("$+(M \\& P)$") + LM.norm("$+(M \\& \\overline{P})$")]
    got = LM.decide(dict(opus="$+(M \\& P) \\ +(M \\& \\overline{P})$", sonnet="$+ (M \\& P)$ $+ (M \\& \\overline{P})$"), None, near, two)
    assert got[0] == "the mark stays" and "already has" in got[2]
    assert LM.decide(dict(opus="$A \\to B \\to C$", sonnet="$A \\to B \\to C$"), None, near, two)[0] == "printed as doubtful"


def test_the_edition_fills_a_mark_and_keeps_the_second_passs_counts():
    from edition import machine as M
    rows = {16: dict(text="in $x$ steht ¤<sup>?</sup> die Formel", formulas=1, doubtful_formulas=0, marks_left=1, at_marks=["$x$", None]),
            17: dict(text="¤ und ¤", formulas=0, doubtful_formulas=0, marks_left=2, at_marks=[None, None]),
            18: dict(text="sich ¤ durch", formulas=0, doubtful_formulas=0, marks_left=1, at_marks=[None]),
            19: dict(text="bleibt ¤", formulas=0, doubtful_formulas=0, marks_left=1, at_marks=[None])}
    marks = [dict(row=16, decision="printed", printed="$\\mathfrak{F}$"), dict(row=17, decision="printed", printed="$y$"),
             dict(row=18, decision="printed as doubtful", printed="[$\\mathfrak{G}$?]"), dict(row=19, decision="the mark stays", printed=None)]
    assert M.apply_marks(rows, marks) == 2
    assert rows[16]["text"] == "in $x$ steht $\\mathfrak{F}$ die Formel" and rows[16]["at_marks"] == ["$x$", "$\\mathfrak{F}$"] and rows[16]["marks_left"] == 1
    assert rows[17]["text"] == "¤ und ¤" and "marks_read_later" not in rows[17]                    # two marks in a row: which is which is not known
    assert rows[18]["text"] == "sich [$\\mathfrak{G}$?] durch" and rows[18]["at_marks"] == [None] and rows[18]["marks_read_later"] == 1
    assert rows[19]["text"] == "bleibt ¤"


def test_block_g_lists_what_each_reader_typed_at_a_mark():
    from edition import machine as M
    with tempfile.TemporaryDirectory() as tmp:
        f = f"{tmp}/blind.json"
        json.dump(dict(notebook="H83", readers=dict(opus="model-a", sonnet="model-b"), controls=dict(opus=[8, 8], sonnet=[7, 8]),
                       marks=[dict(page=18, row=16, loop=dict(reading="$F$", certainty=97, ledger="c05 L17"), answers=dict(opus=dict(answer="$F$", certainty="90"), sonnet=dict(answer="$F$", certainty="70")),
                                   decision="printed", printed="$F$", why="both"),
                              dict(page=18, row=20, loop=None, answers=dict(opus=dict(answer="nothing", certainty="55"), sonnet=dict(answer="$x | y$", certainty="")),
                                   decision="the mark stays", printed=None, why="not the same")]), open(f, "w"))
        lines = M.mark_lines(18, f)
        assert "model-a typed 8 of 8 as the edition has them; model-b typed 7 of 8" in lines[0]
        assert lines[1] == "| row | reader of the scholar loop | model-a | model-b | now printed at the mark | why |"
        assert lines[3] == "| l16 | $F$ (97; ledger c05 L17) | $F$ (90) | $F$ (70) | $F$ | both |"
        assert lines[4] == "| l20 | not read | nothing (55) | $x / y$ | the mark `¤` | not the same |"
        assert M.mark_lines(19, f) == []


def test_the_rule_of_the_round_with_the_neighbouring_rows():
    two = ["opus", "sonnet"]; F = "$\\mathfrak{A}$"
    # the loop found nothing of the row's own at a typed item
    assert LM.decide2(dict(opus="nothing", sonnet="nothing"), "-", "[$x$?]", [], two)[:2] == ("taken out", "")
    assert LM.decide2(dict(opus="nothing", sonnet="$x$"), "-", "[$x$?]", [], two)[:2] == ("the row stays as it is", None)
    # the loop reads a typed item otherwise
    assert LM.decide2(dict(opus=F, sonnet=F), F, "$a$", [], two)[:2] == ("printed", F)
    assert LM.decide2(dict(opus=F, sonnet="$a$"), F, "$a$", [], two)[:2] == ("the row stays as it is", None)        # one reader is not enough to change a typed item
    assert LM.decide2(dict(opus="$a$", sonnet="$a$"), F, "$a$", [], two) == ("the row stays as it is", None, "both readers typed what the row has")
    # an unread mark
    assert LM.decide2(dict(opus="$n$", sonnet="nothing"), "„$n$", None, [], two)[:2] == ("printed as doubtful", "[$n$?]")
    assert LM.decide2(dict(opus="nothing", sonnet="nothing"), None, None, [], two)[:2] == ("taken out", "")
    assert LM.decide2(dict(opus="$\\xi$", sonnet="$\\xi$"), None, None, [], two)[:2] == ("printed as doubtful", "[$\\xi$?]")
    assert LM.decide2(dict(opus="$\\xi$", sonnet="nothing"), None, None, [], two)[:2] == ("the mark stays", None)
    assert LM.decide2(dict(opus="nothing", sonnet="nothing"), None, None, [], ["opus"])[0] == "the mark stays"            # one counting reader settles nothing
    near = [LM.norm("$A \\lor B \\to A \\circ B$")]
    assert LM.decide2(dict(opus="$A \\lor B \\to A \\circ B$", sonnet="$A \\lor B \\to A \\circ B$"), None, None, near, two)[0] == "the mark stays"


def test_a_mark_is_not_put_into_a_formula_or_a_doubtful_row():
    import random
    rows = {28: {"07": dict(text="ersetzen wir $A \\lor B$ durch $A \\to B$, so bekommen wir aus III."), "08": dict(text="$x$ und $y$ sind es"),
                 "09": dict(text="ein [zwei?] drei vier fünf"), "10": dict(text="¤ eins zwei drei vier")}}
    got = LM.planted(rows, {28}, 3, random.Random(1), set())
    assert len(got) == 1 and got[0][:2] == (28, 7)                                                     # one a page; rows 8 (too few words), 9 (doubtful), 10 (a mark) are out
    t = got[0][2]; assert t.count("¤") == 1 and t.replace("¤ ", "") == rows[28]["07"]["text"]
    before, after = t.split("¤ "); assert before.count("$") % 2 == 0 and not before.rstrip().endswith("$") and not after.startswith("$")


def test_the_edition_takes_out_an_item_and_changes_a_typed_one():
    from edition import machine as M
    rows = {23: dict(text="nun vertauschen wir [$\\mathfrak{B}^*(a)$?] durch", formulas=1, doubtful_formulas=1, marks_left=0),
            28: dict(text="vertauscht<sup>?</sup> werden: ¤", formulas=0, doubtful_formulas=0, marks_left=1, at_marks=[None]),
            1: dict(text="dass [statt?] $a$ auch $a$", formulas=2, doubtful_formulas=0, marks_left=0),
            30: dict(text="mit Hilfe von i<sup>?</sup> 4", formulas=0, doubtful_formulas=0, marks_left=0)}
    marks = [dict(row=23, old="[$\\mathfrak{B}^*(a)$?]", now="[$\\mathfrak{B}^*(a)$?]", decision="taken out", printed=""),
             dict(row=28, old="¤", now=None, decision="taken out", printed=""),
             dict(row=1, old="$a$", now="$a$", decision="printed", printed="$\\mathfrak{A}$"),             # the row has the item twice: which one is not known
             dict(row=30, old="i<sup>?</sup>", now="i<sup>?</sup>", decision="printed", printed="I")]
    assert M.apply_marks(rows, marks) == 3
    assert rows[23]["text"] == "nun vertauschen wir durch" and rows[28]["text"] == "vertauscht<sup>?</sup> werden:" and rows[28]["marks_read_later"] == 1
    assert rows[1]["text"] == "dass [statt?] $a$ auch $a$" and rows[30]["text"] == "mit Hilfe von I 4"


def test_block_g_of_a_round_with_typed_items():
    from edition import machine as M
    with tempfile.TemporaryDirectory() as tmp:
        f = f"{tmp}/blind_h84.json"
        json.dump(dict(notebook="H84", file="unread_marks_blind_h84.json", intro="Two readers.", readers=dict(opus="model-a", sonnet="model-b"), controls=dict(opus=[8, 8], sonnet=[8, 8]),
                       marks=[dict(page=66, row=23, old="[$x$?]", now="[$x$?]", loop=dict(reading="-", certainty=None, ledger=None),
                                   answers=dict(opus=dict(answer="nothing", certainty="80"), sonnet=dict(answer="nothing", certainty="70")), decision="taken out", printed="", why="both nothing"),
                              dict(page=66, row=28, old="¤", now=None, loop=None, answers=dict(opus=dict(answer="$y$", certainty="60"), sonnet=dict(answer="nothing", certainty="50")),
                                   decision="the mark stays", printed=None, why="not the same")]), open(f, "w"))
        lines = M.mark_lines(66, f)
        assert lines[0].startswith("**Places of the second pass before two readers who did not know the argument, with the rows above and below** (`annotations/gaps2930/unread_marks_blind_h84.json`; notebook H84).  Two readers.")
        assert lines[1] == "| row | the second pass had | reader of the scholar loop | model-a | model-b | now printed at the mark | why |"
        assert lines[3] == "| l23 | [$x$?] | nothing of the row's own | nothing (80) | nothing (70) | nothing (taken out) | both nothing |"
        assert lines[4] == "| l28 | a mark `¤` | not read | $y$ (60) | nothing (50) | the mark `¤` | not the same |"


def test_other_proposals_of_the_ledgers_for_rows_of_the_second_pass():
    texts = {26: {30: "$A \\to B$ mit Hilfe von i<sup>?</sup> 4<sup>?</sup>)."}, 12: {13: "$x$ $y$"}, 49: {19: "hier kann nur $M$ mit<sup>?</sup> $\\overline{M}$"},
             51: {4: "$a$"}, 38: {7: "1) $a_k$"}, 18: {16: "in ¤ die"}, 66: {23: "wir [$\\mathfrak{B}^*(a)$?] durch"}}
    led = lambda n, wording, ink: ["L%02d" % n, "p", "r", "step", "claim", "check", "PASS", wording, ink, "holds"]
    ledgers = {("c1", "L25"): led(25, "-", "shown 96"), ("c1", "L40"): led(40, "r13.3: falsch → (nothing)", "shown 95"), ("c1", "L38"): led(38, "r19.4", "shown 97"),
               ("c1", "L03"): led(3, "r04.1", "shown 98"), ("c1", "L05"): led(5, "r07.2+: missing → brace", "shown 97"), ("c1", "L50"): led(50, "r23.4", "shown 85")}
    changes = {("c1", 26): [["r30.5", "change", "I", "96", "capital I", "L25 (allowed, not required)"]],
               ("c1", 12): [["r13.3", "change", "-", "95", "nothing there", "L40"]],                        # the row has two items now: built again since
               ("c1", 49): [["r19.4", "change", "$M$", "97", "an M", "L38"]],                               # the row already shows it at that item
               ("c1", 51): [["r04.1", "change", "$b$", "98", "a bar", "L03"]],                              # the scholar note names the row
               ("c1", 38): [["r07.2+", "change", "$\\Big\\}$", "96", "a brace", "L05"]],
               ("c1", 18): [["r16.2", "change", "$\\mathfrak{F}$", "97", "F", "L17"]],                     # a reading at a mark: in the other file
               ("c1", 66): [["r23.2", "change", "-", "85", "no formula", "L50"], ["r23.9", "doubt", "x", "50", "", "L50"]]}
    got = LM.proposals(texts, {51: "The bars of l04 are a ruled line."}, ledgers, changes, {(18, 16)})
    assert [(x["page"], x["at"], x["text"]) for x in got] == [(26, "r30.5", "I"), (38, "r07.2+", "$\\Big\\}$"), (66, "r23.2", "-")]
    assert got[0]["ledger"] == "c1 L25 (allowed, not required)" and got[0]["ink"] == "shown 96" and got[2]["certainty"] == 85


def test_block_g_lists_the_loops_other_proposals():
    from edition import machine as M
    with tempfile.TemporaryDirectory() as tmp:
        f = f"{tmp}/p.json"
        json.dump(dict(proposals=[dict(page=66, row=23, at="r23.4", kind="change", text="-", certainty=85, seen="no formula", ledger="c16 L50", ink="shown 92"),
                                  dict(page=66, row=30, at="r30.2+", kind="change", text="von", certainty=88, seen="angular sign", ledger="c16 L51", ink="shown 92"),
                                  dict(page=66, row=31, at="r31.1", kind="open", text="aus | und", certainty=60, seen="s-shaped", ledger="c16 L52", ink="unclear")]), open(f, "w"))
        lines = M.proposal_lines(66, f)
        assert "The rows above are not changed" in lines[0]
        assert lines[3] == "| l23, 4 | change | take out | 85 | no formula | c16 L50: shown 92 |"
        assert lines[4] == "| l30, 2+ | change | put in after item 2: von | 88 | angular sign | c16 L51: shown 92 |"
        assert lines[5] == "| l31, 1 | open | aus / und | 60 | s-shaped | c16 L52: unclear |"
        assert M.proposal_lines(67, f) == []


def test_the_translation_follows_a_mark_taken_out_and_a_sign_read_otherwise():
    from edition import machine as M
    rows = {28: dict(kind="U", text="$x$ ferner kann $S$ vertauscht<sup>?</sup> werden: ¤", marks_left=1, at_marks=["$x$", "$S$", None]),
            30: dict(kind="U", text="$y$ mit Hilfe von i<sup>?</sup> 4<sup>?</sup>).", marks_left=0, at_marks=["$y$"])}
    marks = [dict(row=28, old="¤", now=None, decision="taken out", printed=""), dict(row=30, old="i<sup>?</sup>", now="i<sup>?</sup>", decision="printed", printed="I")]
    assert M.apply_marks(rows, marks) == 2
    assert M.second_pass_english(rows[28], "¤ further ¤ can be interchanged: ¤", "¤ ferner kann ¤ vertauscht werden: ¤") == "$x$ further $S$ can be interchanged:"
    assert M.second_pass_english(rows[30], "¤ with the help of i 4).", "¤ mit Hilfe von i 4).") == "$y$ with the help of I 4)."
    assert M.second_pass_english(dict(kind="U", text="in $x$", at_marks=["$x$"], signs_changed=[("i", "I")]), "in ¤ it is in i", "in ¤") == "in $x$ it is in I"
    assert M.second_pass_english(dict(kind="U", text="i $x$", at_marks=["$x$"], signs_changed=[("i", "I")]), "i and i ¤", "i ¤") == "i and i $x$"      # twice: which one is not known


def test_two_answers_are_two_readings_of_one_sign_only_at_the_same_ink():
    import numpy as np
    assert LM.place_of("(1495, 230): large letter") == (1495, 230, 1495, 230)
    assert LM.place_of("(400-950, 750-880): only shorthand") == (400, 750, 950, 880)
    assert LM.place_of("after the word, no place") is None
    assert LM.same_place((720, 1795, 720, 1795), (730, 1795, 730, 1795)) is True
    assert LM.same_place((1495, 230, 1495, 230), (1620, 240, 1620, 240)) is False        # page 67 row 1 in H84
    assert LM.same_place((1000, 500, 1000, 500), (1063, 500, 1063, 500)) is False         # the next letter of a formula (page 123 row 10, note 99)
    assert LM.same_place((1000, 500, 1000, 500), (1020, 540, 1020, 540)) is False         # within reach across, too far down
    assert LM.same_place(None, (1, 1, 1, 1)) is None
    lab = np.zeros((300, 400), np.int32); lab[100:110, 50:250] = 1; lab[100:110, 300:340] = 2
    assert LM.same_place((60, 105, 60, 105), (240, 105, 240, 105), (lab, None)) is False    # two single places far apart: one stroke does not join them
    assert LM.same_place((55, 100, 70, 110), (240, 105, 240, 105), (lab, None)) is True     # a range and a place on one stroke
    assert LM.same_place((55, 100, 70, 110), (320, 105, 320, 105), (lab, None)) is False    # on two strokes
    two = dict(opus="$\\mathfrak{A}$", sonnet="$a$"); both = ["opus", "sonnet"]
    assert "same ink" in LM.decide2(two, "$\\mathfrak{A}$", "$a$", [], both, same_ink=False)[2]
    assert "same ink" not in LM.decide2(two, "$\\mathfrak{A}$", "$a$", [], both, same_ink=True)[2]
    assert LM.decide2(two, "$\\mathfrak{A}$", "$a$", [], both, same_ink=False)[:2] == LM.decide2(two, "$\\mathfrak{A}$", "$a$", [], both)[:2]
    alike = dict(opus="$\\mathfrak{A}$", sonnet="$\\mathfrak{A}$"); none = dict(opus="nothing", sonnet="nothing")
    assert LM.decide2(alike, "$\\mathfrak{A}$", "$a$", [], both)[0] == "printed"             # no place given: the old path
    for answers, loop, now in ((alike, "$\\mathfrak{A}$", "$a$"), (alike, None, None), (none, "-", "$a$"), (none, None, None)):
        d = LM.decide2(answers, loop, now, [], both, same_ink=False)                         # alike answers at two places: nothing is done (note 99)
        assert d[1] is None and "same ink" in d[2] and d[0] in ("the mark stays", "the row stays as it is")
        assert LM.decide2(answers, loop, now, [], both, same_ink=True)[0] in ("printed", "printed as doubtful", "taken out")


def test_the_rows_a_reader_is_given_include_the_first_reading():
    rows = LM.page_rows(106, {})
    assert 16 in rows and "Durchschnitt" in rows[16]                 # the words that name the operation (note 85)
    assert 16 not in LM.page_rows(106, {}, first=False)
    assert LM.page_rows(25, {}) == LM.page_rows(25, {}, first=False)   # a reserved page gets nothing from it
