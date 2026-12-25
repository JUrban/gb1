"""scripts/ms1927/word_gain.py: classes of reference words by where they were seen, matched words per reading."""
import collections, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "scripts", "ms1927"), os.path.join(ROOT, "scripts")]
import word_gain as W  # noqa: E402


def test_class_is_the_places_that_hold_the_word():
    src = [("old", collections.Counter(menge=3)), ("rows", collections.Counter(menge=1, masszahl=2))]
    assert W.where("menge", src) == ("old", "rows")
    assert W.where("masszahl", src) == ("rows",)
    assert W.where("schnitt", src) == ()


def test_related_word_needs_a_stem_of_four_letters_and_simple_endings():
    v = {"menge", "zahlen", "vertauschung", "ab"}
    assert W.related("mengen", v) and W.related("zahl", v) and W.related("vertauscht", v)
    assert not W.related("menge", v)            # the word itself is no relative
    assert not W.related("abt", v)              # stem too short
    assert not W.related("zahlreich", v)        # not a simple ending


def test_matched_words_and_errors_are_two_sides_of_one_alignment():
    ref = "die menge der zahlen ist abzählbar".split()
    f, c = W.matched(ref, "x die menge von zahlen ist".split())
    assert f == [True, True, False, True, True, False]
    assert c["="] == 4 and c["s"] + c["d"] == 2
    f, c = W.matched(ref, [])
    assert not any(f) and c["d"] == len(ref)


def test_table_counts_words_only_one_reading_matched():
    src = [("rows of B", collections.Counter(menge=1))]
    ref = "die menge der zahlen".split()
    T, tot = W.tally([(ref, {"A": "die x der zahlen".split(), "B": "die menge der y".split()})], src, stems=True)
    seen = T[("rows of B",)]
    assert seen["n"] == 1 and seen["A"] == 0 and seen["B"] == 1 and seen["B", "A"] == 1 and seen["A", "B"] == 0
    short = T[("-", "short")]
    assert short["n"] == 2 and short["A"] == 2 and short["B"] == 2      # die, der
    new = T[("-", "new stem")]
    assert new["n"] == 1 and new["A", "B"] == 1                        # zahlen: only A has it
    assert tot["A"]["words"] == 4 and tot["A"]["="] == 3 and tot["B"]["="] == 3
