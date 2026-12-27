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
