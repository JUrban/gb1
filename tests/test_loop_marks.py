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
