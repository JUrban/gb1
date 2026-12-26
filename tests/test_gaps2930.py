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
    # the formula fits by number but stands at another place among the words than in the reading translated: no English
    moved = dict(kind="U", formulas_only=False, text="$\\to P(y))$ hinzuzunehmen<sup>?</sup>?", at_marks=["$\\to P(y))$"])
    assert machine.second_pass_english(moved, "to add? ¤", "hinzuzunehmen<sup>?</sup>? ¤") is None
    assert machine.second_pass_english(moved, "¤ to add?", "¤ hinzuzunehmen<sup>?</sup>?") == "$\\to P(y))$ to add?"
    assert machine.formula_places("wenn $a$ und ¤, so [$b$ ?].") == ["w", "m", "w", "m", "w", "m"]
    assert machine.formula_places("$a$ wahr, ~~[$b, c$?]~~") == ["m", "w"]                    # a struck formula is no place
    assert machine.second_pass_english(dict(kind="F", formulas_only=True, text="$a$"), None) == "$a$"
    assert machine.second_pass_english(dict(kind="U", formulas_only=False, text="x $a$"), None) is None


def test_a_kept_word_keeps_the_class_of_the_reading_it_comes_from():
    """The second worker's check (advice/adviser/54-gaps, test_publish_source.py) on the rewritten publisher: the
    words and their classes come from one reading, so a doubtful word that the collator left alone stays doubtful."""
    words = [W("ist", "L"), W("wahr")]
    assert G.row_text([dict(text="ist", k=1, row=7, struck=False), dict(text="wahr", k=2, row=7, struck=False)], words) == "[ist?] wahr"
    text, st, diffs, _ = G.merge_row(words, [T("und"), T("wahr")])        # another starting text, word untouched by the collator
    assert text == "[ist?] wahr" and not diffs and not st["words of the edition now printed as doubtful"]


def test_a_formula_line_with_a_label_or_a_struck_part_is_typed_again():
    assert G.split_formula_line(r"1) $a_{k+n} \to a_k$") == [("1)", False), (r"$a_{k+n} \to a_k$", False)]
    assert G.split_formula_line(r"~~$A$~~ $C, D$") == [("$A$", True), ("$C, D$", False)]
    broken = [dict(text="$1) $", cert=88, struck=False, k=1, row=7), dict(text="a_{k+n}", cert=88, struck=False, k=None, row=7),
              dict(text=r"\to", cert=88, struck=False, k=None, row=7), dict(text="a_k$$", cert=88, struck=False, k=None, row=7)]
    toks, n = G.repair_formula_lines(broken, [dict(row=7, op="formula", where="1", text=r"1) $a_{k+n} \to a_k$", cert=88)])
    assert n == 1 and [t["text"] for t in toks] == ["1)", r"$a_{k+n} \to a_k$"] and toks[1]["uncompared"] and toks[0]["k"] == 1
    assert G.formula_doubt(toks[1]) and G.row_text(toks, []) == r"1) [$a_{k+n} \to a_k$?]"
    whole = [dict(text="$a = b$", cert=90, struck=False, k=1, row=3)]
    assert G.repair_formula_lines(whole, []) == (whole, 0)


def test_a_mark_inside_quotation_marks_takes_the_formula_and_keeps_them():
    text, st, _, at = G.merge_row([W("„¤“", "L"), W("stehen.")], [T("„"), T("$f$", 82), T("“"), T("stehen.")])
    assert text == "„$f$“ stehen." and st["formulas at a mark of the edition"] == 1 and not st["formulas put between words"], text


def test_a_third_reading_that_is_the_collators_formula_clears_the_mark_and_no_other():
    other = dict(same=False, text="$a+b = d$")
    base = dict(text="$a+b = c$", cert=90, struck=False, k=2, row=1, second=other)
    assert G.formula_doubt(base)
    assert not G.formula_doubt(dict(base, third_reading=dict(same_as="collator")))
    for same in ("second", "neither", "none"):
        assert G.formula_doubt(dict(base, third_reading=dict(same_as=same))), same
    unsure = dict(text="$a+b = c$", cert=70, struck=False, k=2, row=1, second=dict(same=True, text="$a+b = c$"))
    assert G.formula_doubt(unsure) and not G.formula_doubt(dict(unsure, third_reading=dict(same_as="collator")))


def test_what_a_translation_of_a_row_must_keep():
    g = G.FOR_MT("also ~~nicht~~ [$a = b$?] ⟨Wort?⟩ und ¤ [wahr?]")
    assert g == "also [$a = b$?] ⟨…⟩ und ¤ [wahr?]"
    assert G.MT_FEATS(g) == G.MT_FEATS("thus [$a = b$?] ⟨…⟩ and ¤ [true?]")
    for bad in ("thus [$a = c$?] ⟨…⟩ and ¤ [true?]", "thus [$a = b$?] and ¤ [true?]", "thus [$a = b$?] ⟨…⟩ and ¤ true", "thus [$a = b$?] ⟨…⟩ and [true?]"):
        assert G.MT_FEATS(g) != G.MT_FEATS(bad), bad


def test_a_kept_mark_stays_although_the_third_reading_is_the_first():
    t = dict(text="$m$", cert=70, struck=False, k=2, row=1, second=dict(same=False, text="$n$"))
    assert not G.formula_doubt(dict(t, third_reading=dict(same_as="collator")))
    assert G.formula_doubt(dict(t, third_reading=dict(same_as="collator", kept="a small sign above the letter")))


def test_a_word_or_a_colon_inside_the_typed_formula_is_not_printed_again_behind_it():
    # p. 12 l13: the chain had a mark with a word glued to it; the second pass typed the word inside the formula
    text, st, _, at = G.merge_row([W("¤falsch")], [T("$\\underline{\\mathfrak{S}_1 = \\text{falsch}}$", 90), T("$\\mathfrak{S}_2 \\dots$", 90)])
    assert "¤" not in text and text.count("falsch") == 1 and st["formulas"] == 2
    assert G.merge_row([W("¤wahr")], [T("$a = b$", 90)])[0].endswith("wahr")              # a word the formula does not hold stays
    # p. 13 l24: the formula ends in a colon and the chain's mark had one behind it
    text, _, _, _ = G.merge_row([W("¤:"), W("die"), W("höhen")], [T("$\\mathfrak{T}:$", 90), T("die"), T("höhen")])
    assert text.startswith("$\\mathfrak{T}:$ die")
    text, _, _, _ = G.merge_row([W("¤:"), W("die")], [T("$\\mathfrak{T}$", 90), T("die")])
    assert text.startswith("$\\mathfrak{T}$: die")                                     # a colon the formula does not hold stays


def test_opening_mark_before_a_formula():
    """p. 47 l08: the collator wrote a low quotation mark before the formula; the edition's own tokens have only the
    closing one, as a token of its own.  The opening mark is put before the formula, in the row and in its English;
    nothing is added where the edition's tokens close nothing or open the mark themselves."""
    from edition import machine
    leads = []
    text, st, _, at = G.merge_row([W("mit"), W("¤"), W("“!)")], [T("mit"), T("„"), T("$\\to$", 88), T("“!)")], leads)
    assert text.endswith("mit „$\\to$“!)") and at == ["$\\to$"] and leads == ["„"], (text, at, leads)
    assert st["opening marks of the collator put before a formula"] == 1
    row = dict(kind="U", at_marks=at, lead_marks=leads, words_changed=False, text=text)
    assert machine.second_pass_english(row, "with ¤ “!)") == "with „$\\to$ “!)"
    assert machine.second_pass_english(dict(row, lead_marks=None), "with ¤ “!)") == "with $\\to$ “!)"
    leads = []
    text, st, _, _ = G.merge_row([W("mit"), W("¤"), W("gilt")], [T("mit"), T("„"), T("$a$", 88), T("gilt")], leads)      # nothing closes it
    assert "„" not in text and leads == [""], (text, leads)
    leads = []
    text, st, _, _ = G.merge_row([W("„¤“", "L"), W("stehen.")], [T("„"), T("$f$", 82), T("“"), T("stehen.")], leads)       # the edition opens it itself
    assert text.count("„") == 1 and leads == [""], (text, leads)

