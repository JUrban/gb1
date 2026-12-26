"""The second pass over the rows of 1929/30 without transcription (scripts/gaps2930.py): how its formulas are put
into a row whose words are the edition's, and how the English of such a row is kept."""
import os, sys
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path[:0] = [os.path.join(HERE, "src"), os.path.join(HERE, "scripts"), os.path.join(HERE, "scripts", "ms1927"), HERE]
import gaps2930 as G
from edition import machine

W = lambda tok, cls="H": dict(tok=tok, cls=cls, p=0.95, alts=[])
T = lambda text, cert=None, struck=False, second=None: dict(text=text, cert=cert, struck=struck, **({"second": second} if second else {}))


def test_alignment_pairs_a_formula_place_only_with_a_formula_place():
    E = [("w", "also"), ("m",), ("w", "wahr")]; Q = [("w", "also"), ("w", "ist"), ("m",), ("w", "wahr")]
    assert G.align_rows(E, Q) == [(0, 0), (None, 1), (1, 2), (2, 3)]
    assert G.align_rows([("m",)], [("w", "x")]) in ([(0, None), (None, 0)], [(None, 0), (0, None)])
    assert G.align_rows([], []) == [] and G.align_rows([("w", "a")], []) == [(0, None)]


def test_formula_goes_to_the_mark_and_the_words_stay():
    words = [W("beides"), W("dasselbe"), W("wie"), W("¤"), W(".")]
    toks = [T("beide"), T("dasselbe"), T("wie"), T(r"$\overline{A} \vee B$", 90, second=dict(same=True))]
    text, st, diffs, at = G.merge_row(words, toks)
    assert text == r"beides dasselbe wie $\overline{A} \vee B$." and at == [r"$\overline{A} \vee B$"] and not diffs
    assert st["formulas"] == st["formulas at a mark of the edition"] == 1 and not st["marks left"]


def test_a_formula_without_a_mark_is_put_between_the_words_and_a_mark_without_formula_stays():
    text, st, _, at = G.merge_row([W("auch"), W("wahr")], [T("auch"), T("$a = b$", 90), T("wahr")])
    assert text == "auch $a = b$ wahr" and st["formulas put between words"] == 1
    text, st, _, at = G.merge_row([W("statt"), W("¤")], [T("statt")])
    assert text == "statt ¤" and st["marks left"] == 1 and at == [None]


def test_doubt_from_the_second_reader_or_from_low_certainty():
    other = dict(same=False, text="$a+b = d$")
    for tok in (T("$a+b = c$", 90, second=other), T("$a+b = c$", 70, second=dict(same=True))):
        text, st, _, at = G.merge_row([W("also"), W("¤")], [T("also"), tok])
        assert text == "also [$a+b = c$?]" and st["doubtful formulas"] == 1 and at == [None], text
    assert not G.formula_doubt(T("$a$", 90, second=dict(same=False, text="$b$")))        # under four symbols the chain does not compare


def test_another_word_from_the_collator_marks_the_printed_word_and_never_replaces_it():
    text, st, diffs, _ = G.merge_row([W("die"), W("äquivalenz"), W("wahr", "L")], [T("die"), T("umkehrung", 60), T("falsch", 85)])
    assert text.startswith("die [") and "mkehrung" not in text and "falsch" not in text
    assert [d[1:] for d in diffs] == [("umkehrung", 60), ("falsch", 85)] and st["words of the edition now printed as doubtful"] == 1
    text, st, diffs, _ = G.merge_row([W("die"), W("regel")], [T("die"), T("Regel", 90)])
    assert not diffs and st["words the collator wrote that are the edition's"] == 1 and "[" not in text


def test_struck_tokens_of_the_second_pass_are_not_merged():
    text, st, diffs, _ = G.merge_row([W("also"), W("¤")], [T("also"), T("$x$", 90, struck=True), T("$y = z$", 90)])
    assert text == "also $y = z$" and st["formulas"] == 1


def test_english_of_a_row_after_the_second_pass():
    row = dict(kind="U", at_marks=["$a = b$", None], words_changed=False)
    assert machine.second_pass_english(row, "also ¤ instead of ¤") == "also $a = b$ instead of ¤"
    assert machine.second_pass_english(dict(row, at_marks=["$a = b$"]), "also ¤ instead of ¤") == "also ¤ instead of ¤"   # does not fit: left as it was
    assert machine.second_pass_english(dict(row, words_changed=True), "also ¤") is None
    assert machine.second_pass_english(dict(kind="F", formulas_only=True, text="$a$"), None) == "$a$"
    assert machine.second_pass_english(dict(kind="U", formulas_only=False, text="x $a$"), None) is None


def test_a_kept_word_keeps_the_class_of_the_reading_it_comes_from():
    """The second worker's check (advice/adviser/54-gaps, test_publish_source.py) on the rewritten publisher: the
    words and their classes come from one reading, so a doubtful word that the collator left alone stays doubtful."""
    words = [W("ist", "L"), W("wahr")]
    assert G.row_text([dict(text="ist", k=1, row=7, struck=False), dict(text="wahr", k=2, row=7, struck=False)], words) == "[ist?] wahr"
    text, st, diffs, _ = G.merge_row(words, [T("und"), T("wahr")])        # another starting text, word untouched by the collator
    assert text == "[ist?] wahr" and not diffs and not st["words of the edition now printed as doubtful"]
