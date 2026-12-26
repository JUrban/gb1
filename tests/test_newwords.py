"""Tests of the stage that makes "the readers had no labelled outline of this word" part of a word's probability
(scripts/newwords.py, src/edition/machine.py; reports/newwords.md)."""
import collections, os, sys
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src")); sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
import newwords  # noqa: E402
from edition import machine  # noqa: E402

VOCAB = collections.Counter({"formel": 5, "regel": 1, "die": 40})


def test_kind_of_a_word():
    k = lambda t: newwords.kind(t, VOCAB)
    assert k("Formel,") == "known" and k("regel") == "once" and k("tripel.") == "new"
    assert k("¤") == "other" and k("„¤“") == "other" and k("12.") == "other" and k("a") == "other" and k(",") == "other"


def test_a_cell_is_pulled_towards_its_category():
    rows = [("K- | unchecked", "known", True, 1)] * 90 + [("K- | unchecked", "known", False, 1)] * 10 \
         + [("K- | unchecked", "new", True, 1)] * 2 + [("K- | unchecked", "new", False, 1)] * 2 \
         + [("K- | unchecked", "other", False, 1)] * 3
    T = newwords.table(rows)
    cat = newwords.p_cat(T, "K- | unchecked")
    new, known = newwords.p_kind(T, "K- | unchecked", "new"), newwords.p_kind(T, "K- | unchecked", "known")
    assert 0.5 < new < cat < known < 0.9                     # four tokens move the cell only part of the way to 50 %
    assert abs(new - (2 + 8 * cat) / (4 + 8)) < 1e-9
    assert newwords.p_kind(T, "K- | unchecked", "other") == cat          # marks and numbers keep the category's value
    assert newwords.p_kind(T, "K- | unchecked", "once") == cat           # a cell never seen: the category
    assert newwords.p_kind(T, "K- | never seen", "new") == T["G"]["K-"]  # a category never seen: its group


def test_stored_table_falls_back_from_cell_to_category_to_group():
    cal = dict(cells={"C | x || new": dict(p=0.7)}, categories={"C | x": dict(p=0.8)}, kinds={"C": 0.75}, overall=0.85)
    assert newwords.kind_p(cal, "C | x", "new") == 0.7 and newwords.kind_p(cal, "C | x", "known") == 0.8
    assert newwords.kind_p(cal, "C | y", "new") == 0.75 and newwords.kind_p(cal, "Q | y", "new") == 0.85


def test_errors_among_the_least_sure_count_ties_in_proportion():
    ps = [0.5] * 4 + [0.9] * 6
    oks = [False, False, True, True] + [True] * 5 + [False]
    assert abs(newwords.caught(ps, oks, 0.2) - 1.0) < 1e-9   # two of the four tokens at 0.5: half of their two errors
    assert abs(newwords.caught(ps, oks, 0.4) - 2.0) < 1e-9
    assert abs(newwords.caught(ps, oks, 1.0) - 3.0) < 1e-9


def test_raised_question_mark_stands_before_the_closing_punctuation():
    machine._CACHE["tc"] = {"tripel": "Tripel"}
    ws = [dict(tok="die", cls="H", p=0.95, alts=[]), dict(tok="tripel,", cls="M", p=0.72, alts=[], mid=True),
          dict(tok="sind", cls="M", p=0.85, alts=[], mid=False), dict(tok="da", cls="L", p=0.4, alts=[], mid=False)]
    assert machine.markup(ws) == "die Tripel<sup>?</sup>, sind [da?]"
    assert machine.for_translation(ws) == "die Tripel, sind [da?]"       # the translator gets the word, not the mark
    assert machine.mid_marked("(„so“)") == "(„so<sup>?</sup>“)" and machine.mid_marked(".") == "."


def test_other_readings_do_not_load_the_gallery():
    line = dict(corrected=dict(words=[dict(tok="die", cat="C | confirmed 85+", p=0.73)]))
    with patch.object(machine, "kind_table", side_effect=AssertionError("unexpected gallery lookup")):
        word, = machine.corrected_words(line)
    assert word["kind"] is None and not word["mid"] and word["p"] == 0.73


@patch.dict(machine._CACHE, clear=True)
@patch.object(newwords, "vocabulary", new=lambda without: VOCAB)
def test_words_of_the_image_pass_take_the_cell_of_their_kind():
    kt, vocab, kind_of, kind_p = machine.kind_table()
    if kt is None:                                           # the table is a config file; without it the stage is off
        return
    new_word = "zzqxtripelwort"                              # no spelling of the transcription
    assert vocab.get(new_word, 0) == 0 and vocab.get("die", 0) > 1
    line = dict(corrected=dict(words=[dict(tok="die", cat="C | confirmed 85+", p=0.7868), dict(tok=new_word, cat="C | confirmed 85+", p=0.7868),
                                      dict(tok="¤", cat="K+ | unchecked", p=0.95), dict(tok="so", cat="kept p95+", p=0.93)]))
    ws = machine.corrected_words(line, None, True)           # a row without transcription
    known, new, mark, other = ws
    assert known["kind"] == "known" and new["kind"] == "new" and new["p"] < 0.7868 < known["p"]
    assert new["mid"] and new["cls"] == "M" and not known["mid"]         # under 0.80: the raised question mark
    assert mark["p"] == 1.0 and not mark["mid"]
    assert other["p"] == 0.93 and other["kind"] is None                  # a category of the text pass's own table is left alone
    same = machine.corrected_words(line)                     # any other reading (1927, 1934, transcribed rows): untouched
    assert [w["p"] for w in same] == [0.7868, 0.7868, 1.0, 0.93] and not any(w["mid"] for w in same)


def test_translation_input_leaves_the_raised_mark_out():
    import gaps2930
    assert gaps2930.FOR_MT("also<sup>?</sup> statt $a \\to b$ ~~weg~~ [so?]") == "also statt $a \\to b$ [so?]"
