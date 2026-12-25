"""Regression tests for the LaTeX parser (each one is a bug that actually happened)."""
import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from texparse import parse, split_pages, tokenize_block  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def kinds(toks):
    return [(t["k"], t["t"]) for t in toks]


def test_single_letter_formula_is_kept():
    assert ("m", "k") in kinds(tokenize_block("im $k$ - zähligen Bereich"))


def test_symbol_only_formula_is_kept():
    # "$<$" was dropped because it contains no letter or digit
    t = kinds(tokenize_block("auf die Beziehung $<$ bei den Zahlen"))
    assert t == [("w", "auf"), ("w", "die"), ("w", "Beziehung"), ("m", "<"), ("w", "bei"), ("w", "den"), ("w", "Zahlen")]


def test_layout_only_math_is_dropped():
    assert all(k != "m" for k, _ in kinds(tokenize_block("Text $\\hskip 20pt$ weiter")))


def test_emphasis_does_not_leak_into_formulas():
    toks = tokenize_block("Wert $A({\\it a})$ und {\\it Logische Funktion}.")
    for t in toks:
        assert "\x01" not in t["t"] and "\x02" not in t["t"]
    assert any(t.get("emph") for t in toks if t["k"] == "w")


def test_gap_and_doubt_marks():
    toks = tokenize_block("eines Kalküls müsse? das logische Schliessen \n\nTBC\n")
    assert toks[-1]["k"] == "gap"
    assert any(t["k"] == "w" and t.get("unc") and t["t"] == "müsse" for t in toks)
    # a question mark at the end of a clause is ambiguous (doubt or question) and is kept as punctuation
    toks = tokenize_block("Dann aber ist die Formel entbehrlich? \n")
    assert toks[-1] == {"k": "p", "t": "?", "amb": True}


def _numbered(upto):
    out = []
    for n in range(1, upto + 1):
        out += [f"{n}.", f"text{n}"]
    return out


def test_page_marker_with_remark_starts_a_page():
    lines = _numbered(10) + ["11.) \\edl unsharp\\edr", "elf", "\\hfill (12. \\edl unsharp\\edr", "zwölf",
                             "13.) blurred", "dreizehn", "14.) Ausschaltung abgeleiteter Obersätze.", "15.", "x"]
    blocks = split_pages(lines)
    assert [p for p, _ in blocks] == [[n] for n in range(1, 16)]
    txt = dict((p[0], t) for p, t in blocks)
    assert "Ausschaltung" in txt[14] and "unsharp" not in txt[11] and txt[12].strip() == "zwölf"


def test_numbered_item_is_not_a_page_marker():
    lines = _numbered(10) + ["1) Entfernung von a", "2.) Verlegung der Negation", "3) Anwendung", "11.", "elf"]
    blocks = split_pages(lines)
    assert [p[0] for p, _ in blocks] == list(range(1, 12))
    assert "Verlegung" in dict((p[0], t) for p, t in blocks)[10]


def test_whole_transcription_has_every_page():
    P = parse(os.path.join(ROOT, "PB-MathLog27-30.tex"))
    covered = sorted(p for b in P for p in b["pages"])
    assert covered == list(range(1, 126))
    n_words = sum(t["k"] == "w" for b in P for t in b["tokens"])
    n_gaps = sum(t["k"] == "gap" for b in P for t in b["tokens"])
    assert 7000 < n_words < 7400 and n_gaps == 110


def test_source_slips_and_footnotes():
    P = parse(os.path.join(ROOT, "PB-MathLog27-30.tex"))
    blk = {tuple(b["pages"]): b for b in P}
    # "YBC" on p. 105 is a typing slip for the gap marker "TBC"
    assert blk[(105,)]["tokens"][0]["k"] == "gap"
    # "blurred" alone on a line (p. 59) is a remark of the transcriber, not a word
    assert blk[(59,)]["tokens"][0] == dict(k="note", t="blurred")
    # Bernays's own footnote (p. 124) is manuscript text, appended to the block;
    # the transcriber's English footnotes are kept apart and yield no tokens
    fn = [t for t in blk[(124,)]["tokens"] if t.get("fn")]
    assert fn[0]["t"] == "Übergang" and fn[-2]["t"] == "Zahlentheorie"
    assert not any(t.get("fn") for t in blk[(25,)]["tokens"])
    assert [f["ms"] for f in blk[(25,)]["footnotes"]] == [False, False]
    assert sum(f["ms"] for b in P for f in b["footnotes"]) == 1


def test_centred_heading_leaves_no_markup_word():
    # "\begin{center} ... \end{center}" around a heading put the word "center" into the text twice per heading
    # (three headings of the 1927 lecture: two errors in blocks 1 and 20 of its reference for every reading)
    toks = tokenize_block("\\begin{center}\n{\\it Vorlesung}\n\\end{center}\nWenn von Hilbert")
    assert [t["t"] for t in toks if t["k"] == "w"] == ["Vorlesung", "Wenn", "von", "Hilbert"]
    assert [t["t"] for t in tokenize_block("\\begin{center}\n\\S 2.\n\\end{center}\nDie Realisierung")][-2:] == ["Die", "Realisierung"]
