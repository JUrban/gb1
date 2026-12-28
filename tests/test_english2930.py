"""English for the machine-read rows of 1929/30: what goes to the translator and when its English is printed."""
import hashlib, json, os, sys, tempfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, "scripts"), os.path.join(HERE, "scripts", "ms1927"), os.path.join(HERE, "src")]
import english2930 as E2                                                     # noqa: E402

PAGE = """# p

## E. Normalized

Machine proposals:

- l01: Formen<sup>?</sup> $a, e$ hat.
- l02: $e, a, e$
- l03: [$M \\to S$?] ¤
- l04: erste [Schlussweise?]
- l05: ein Wort

## F. English translation

- l01: forms $a, e$ has.
- l02: $e, a, e$

## G. Evidence
"""


def test_rows_for_the_translator_are_the_rows_with_words_without_raised_marks():
    de, en = E2.machine_rows(PAGE)
    assert sorted(de) == [1, 2, 3, 4, 5] and sorted(en) == [1, 2]
    assert E2.has_words(de[1]) and not E2.has_words(de[2]) and not E2.has_words(de[3]) and E2.has_words(de[4])
    assert E2.for_translator(de[1]) == "Formen $a, e$ hat."
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, "annotations/gaps2930"))
        json.dump(dict(rows={"5": dict(english="a word"), "4": dict()}), open(os.path.join(d, "annotations/gaps2930/p007.json"), "w"))
        assert [l for l, _ in E2.page_rows(7, PAGE, root=d)] == [1, 4]             # formulas only: out; the second pass's own English: out
        assert [l for l, _ in E2.page_rows(8, PAGE, root=d)] == [1, 4, 5]


def test_the_later_english_is_printed_only_while_the_german_is_the_text_translated():
    from edition import machine as M
    h = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]
    table = {(7, 1): (h("Formen<sup>?</sup> $a, e$ hat."), "has forms $a, e$.", "a translator")}
    assert M.row_english(7, 1, "Formen<sup>?</sup> $a, e$ hat.", "older", table=table) == ("has forms $a, e$.", "a translator")
    assert M.row_english(7, 1, "Normen $a, e$ hat.", "older", table=table) == ("older", None)          # the German changed: the older route
    assert M.row_english(7, 1, "Formen<sup>?</sup> $a, e$ hat.", "its own", own=True, table=table) == ("its own", None)
    assert M.row_english(7, 2, "x", None, table=table) == (None, None)


def test_the_table_is_read_as_written():
    from edition import machine as M
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "t.tsv")
        open(p, "w", encoding="utf-8").write("id\tpage\tline\tgerman_sha\tenglish\tby\nx\t7\t1\tabc\tforms $a$\tm\n")
        assert M.rows_english(p) == {(7, 1): ("abc", "forms $a$", "m")}
