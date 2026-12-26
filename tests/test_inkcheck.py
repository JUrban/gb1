"""The blind check of an ink prediction (scripts/inkcheck.py): how a row is cut, when two spans name the same
outline, and how a judge's lines are scored."""
import os, sys
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path[:0] = [os.path.join(HERE, "scripts")]
import inkcheck as K

TASK = dict(kind="test", rows={"A": dict(partners=[[1420, 1590]], rivals=[]), "B": dict(partners=[], rivals=[[1335, 1555]]), "C": dict(partners=[], rivals=[])})


def test_pieces_cover_the_row_and_overlap():
    assert K.pieces(600) == [0]
    for w in (781, 1362, 1940, 2400):
        c = K.pieces(w)
        assert c[0] == 0 and c[-1] + K.PIECE == w and all(b - a <= K.PIECE - K.LAP for a, b in zip(c, c[1:]))


def test_spans_hit_when_they_overlap_by_half_of_the_shorter():
    assert K.hits((377, 590), (435, 495)) and K.hits((440, 470), (435, 495)) and not K.hits((300, 440), (435, 495))
    assert not K.hits(None, (1, 2)) and K.span_of("B 1040-1180") == (1040, 1180) and K.span_of("none") is None


def test_best_answer_of_a_judge():
    assert K.judge_find(TASK, ["t01", "A 1430-1580", "same beginning", "80", "no"], [])[0] == "right"
    assert K.judge_find(TASK, ["t01", "B 1340-1550", "same beginning", "70", "no"], [])[0] == "rival"
    assert K.judge_find(TASK, ["t01", "none", "none", "60", "no"], [])[0] == "none named"
    assert K.judge_find(TASK, ["t01", "C 100-200", "same sign", "60", "no"], [])[0] == "another outline"
    assert K.judge_find(TASK, None, [])[0] == "no answer" and K.judge_find(dict(TASK, kind="negative"), None, [])[0] == "no answer"
    same = dict(TASK, relation="same sign")
    assert K.judge_find(same, ["t01", "A 1430-1580", "same beginning", "80", "no"], [])[0] == "partner, but not called the same sign"
    assert K.judge_find(same, ["t01", "A 1430-1580", "same sign", "80", "no"], [])[0] == "right"
    assert K.judge_find(TASK, ["t01", "none", "none", "", ""], [["t01", "C", "100-200", "same sign", "no", "60", ""]])[1]["another outline, called the same sign"] == 1
    neg = dict(TASK, kind="negative")
    assert K.judge_find(neg, ["t01", "none", "none", "60", "no"], [])[0] == "right" and K.judge_find(neg, ["t01", "A 1-9", "same sign", "60", "no"], [])[0].startswith("wrong")
    v, listed = K.judge_find(TASK, ["t01", "A 1430-1580", "", "", ""], [["t01", "A", "1430-1580", "", "", ""], ["t01", "B", "1340-1550", "", "", ""], ["t01", "C", "none", "", "", ""]])
    assert listed == {"partner": 1, "rival": 1}


def test_signs_of_a_row():
    row = dict(expect=[dict(sign="A", span=[295, 355]), dict(sign="b", span=[575, 615])], absent=["A"])
    L = lambda sign, span: ["s01", sign, span, "a shorthand outline", "90"]
    assert K.judge_signs(row, [L("A", "300-350"), L("b", "570-610")]) == (2, 2, 0)
    assert K.judge_signs(row, [L("A", "300-350"), L("`A`", "860-900")]) == (1, 2, 1)
    assert K.judge_signs(dict(expect=[], absent=["A"]), [["s02", "none", "", "", ""]]) == (0, 0, 0)
    assert K.sign_of("$a_0$") == "a" and K.sign_of("`(`") == "("
    two = dict(expect=[dict(sign="a", span=[1490, 1540]), dict(sign="a", span=[1670, 1730])], absent=[])
    assert K.judge_signs(two, [L("a", "1495-1535")]) == (1, 2, 0)                     # one report does not answer two places
    assert K.judge_signs(two, [L("a", ""), L("a", "1675-1725")]) == (1, 2, 0)        # a sign expected at a place needs a place
    assert K.judge_signs(dict(expect=[dict(sign="x", span=None), dict(sign="x", span=None)], absent=[]), [L("x", ""), L("x", "")]) == (2, 2, 0)


def test_tokens_of_a_page_text_and_places():
    import tempfile
    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(__file__))) as d:
        open(f"{d}/text.md", "w", encoding="utf-8").write("# page\n\nr11 | – | (not text)\nr12 | T | 1:[Evidenz?] 2:ein 3:unabhängiges 4:$a_0 \\seq a_k$ 5:herzustellen\nr03 | 1:eins 2:zwei\n")
        T = K.row_tokens(f"{d}/text.md")
    assert T[12] == ("T", ["[Evidenz?]", "ein", "unabhängiges", "$a_0 \\seq a_k$", "herzustellen"]) and T[3] == ("", ["eins", "zwei"]) and 11 not in T
    assert K.norm("[Evidenz?]") == "evidenz" and K.norm("$a_0$") == "¤" and K.norm("Dingen<sup>?</sup>") == "dingen"
    assert K.place_of("p098 r18.6") == (98, 18, 6) and K.place_of("p038 r11.9-11") == (38, 11, 9, 11) and K.place_of("p. 40, r12") == (40, 12) and K.place_of("A") is None


def test_tokens_are_aligned_with_the_recognisers_words():
    toks = ["geordnetes", "Paar", "$u,v$", "zugeordnet<sup>?</sup>.", "bestimmte<sup>?</sup>", "Auswahl<sup>?</sup>."]
    spans = [("geordnetes", 57, 169), ("paar", 183, 203), ("¤", 259, 263), ("zu", 375, 383), ("werden.", 443, 603), ("bestimmte", 607, 661), ("auswahl.", 701, 795)]
    A = K.align_spans(toks, spans)
    assert A[0] == (57, 169) and A[1] == (183, 203) and A[4] == (607, 661) and A[5] == (701, 795)
    assert K.align_spans(["eins", "(Zusatz!)", "zwei"], [("eins", 1, 5), ("zwei", 9, 14)]) == [(1, 5), None, (9, 14)]
    assert K.judge_find(dict(kind="negative", rows={}), ["t01", "A 1-9", "same beginning", "40", "no"], [])[0].endswith("(as same beginning)")


def test_how_a_word_begins_for_the_negative_controls():
    assert K.begins("Unabhängiges") == {"u", "n"} and K.begins("Zerlegung") == {"z"} and K.begins("") == set()
    assert K.begins("Ableitung") & K.begins("beweisbar") == {"b"} and not K.begins("Formel") & K.begins("Satz")
