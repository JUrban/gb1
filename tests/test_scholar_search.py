"""config/scholar_search/search.py (the search tool of a loop reader, H63) and its rows file (scholar_loop.py searchcorpus)."""
import contextlib, importlib.util, io, json, os, sys, tempfile
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, "scripts")]
spec = importlib.util.spec_from_file_location("scholar_search", os.path.join(HERE, "config", "scholar_search", "search.py"))
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)

ROWS = [("c1", 10, "r01", "T", "1:Die 2:Regel 3:der 4:Einsetzung 5:lautet"),
        ("c1", 10, "r02", "M", r"1:$(Ex) A(x) \vee (Ex) B(x) \to (Ex)(A(x) \vee B(x))$"),
        ("c1", 12, "r05", "T", r"1:Nach 2:den 3:Regeln 4:der 5:Einsetzungen 6:$(Ex) A(x) \,\&\, (Ex) B(x)$"),
        ("c2", 40, "r03", "M", r"1:$(Ey) \mathfrak{A}(a,y) \vee (Ey) \mathfrak{B}(a,y)$ 2:folgt"),
        ("c2", 40, "r04", "T", "1:Die 2:Bildung 3:der 4:Negation"),
        ("c2", 41, "r09", "T", r"1:hier 2:$(x) A(x) \vee (x) B(x)$ 3:Negation")]


def corpus(d):
    f = os.path.join(d, "lecture_rows.tsv")
    open(f, "w", encoding="utf-8").write("unit\tpage\trow\tlayer\ttext\n" + "".join("\t".join(map(str, r)) + "\n" for r in ROWS))
    return f


def run(d, *argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        S.main(list(argv), corpus=corpus(d) if not os.path.exists(os.path.join(d, "lecture_rows.tsv")) else os.path.join(d, "lecture_rows.tsv"), folder=d)
    return buf.getvalue().split("\n")


def test_the_shape_of_a_formula_keeps_signs_and_forgets_letters():
    sh = lambda t: " ".join(S.shape(t))
    assert sh(r"(Ex) A(x) \vee (Ex) B(x)") == "∃ P ∨ ∃ P" == sh(r"(Ey) \mathfrak{A}(a,y) \lor (Ey) \mathfrak{B}(a,y)")
    assert sh(r"(Ex)(A(x) \vee B(x))") == "∃ ( P ∨ P )"                     # the merged sign is another shape
    assert sh(r"(x)(Ey) R(x,y) \to (Ey)(x) R(x, y)") == "∀ ∃ P → ∃ ∀ P"      # (x) after a quantifier is a quantifier, after a letter an argument
    assert sh(r"\overline{(x) A_1(x)} \sim (Ex) \overline{A_1(x)}") == "¬ ∀ P ↔ ∃ ¬ P"
    assert sh(r"A \,\&\, B") == "P ∧ P" != sh(r"A \vee B")
    assert sh(r"A \sim B") == "P ↔ P" == sh(r"A \equiv B")                    # between two operands: the equivalence (the adviser's note 76)
    assert sh(r"(A \vee B) \sim \sim C") == "( P ∨ P ) ↔ ¬ P" and sh(r"\sim A \to B") == "¬ P → P"


def test_among_rows_of_one_shape_the_same_pattern_of_letters_stands_first():
    assert S.pattern(S.shape(r"A \& B \to A", letters=True)[1]) == (0, 1, 0) != S.pattern(S.shape(r"A \& B \to B", letters=True)[1])
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "lecture_rows.tsv")
        open(f, "w", encoding="utf-8").write("unit\tpage\trow\tlayer\ttext\n" + "c1\t5\tr01\tT\t1:$C \\& D \\to D$\n" + "c1\t6\tr02\tT\t1:$C \\& D \\to C$\n")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            S.main(["formula", r"A \& B \to A"], corpus=f, folder=d)
        hits = [l for l in buf.getvalue().split("\n") if l.startswith("p. ")]
        assert hits[0].startswith("p. 6 r02") and "(3.5)" in hits[0] and hits[1].startswith("p. 5 r01") and "(3.0)" in hits[1]


def test_the_rows_file_may_be_packed():
    import zlib
    with tempfile.TemporaryDirectory() as d:
        raw = open(corpus(d), "rb").read(); os.remove(os.path.join(d, "lecture_rows.tsv"))
        open(os.path.join(d, "lecture_rows.bin"), "wb").write(zlib.compress(raw))
        C = S.Corpus(os.path.join(d, "lecture_rows.bin"))
        assert len(C.rows) == len(ROWS) and C.rows[1]["shapes"][0][:5] == ["∃", "P", "∨", "∃", "P"]


def test_words_are_compared_without_their_endings_and_formulas_are_set_apart():
    words, formulas = S.split_row(r"1:Nach 2:den 3:Regeln 4:der 5:Einsetzungen 6:$(Ex) A(x)$")
    assert words == ["regel", "einsetzung"] and formulas == ["(Ex) A(x)"]


def test_a_formula_search_finds_the_shape_whatever_the_letters_and_keeps_near_and_far_apart():
    with tempfile.TemporaryDirectory() as d:
        out = run(d, "formula", r"(Ex) F(x) \vee (Ex) G(x)", "--from", "12")
        near = out[out.index(next(l for l in out if l.startswith("## NEAR"))):out.index(next(l for l in out if l.startswith("## ELSEWHERE")))]
        far = out[out.index(next(l for l in out if l.startswith("## ELSEWHERE"))):]
        assert any(l.startswith("p. 10 r02") for l in near) and not any(l.startswith("p. 40") for l in near)
        assert any(l.startswith("p. 40 r03") for l in far)
        assert not any("r05" in l or "r09" in l for l in out)                   # ∃ with and, ∀ with or: other shapes
        log = open(os.path.join(d, "search_log.tsv"), encoding="utf-8").read().split("\t")
        assert log[0] == "formula" and log[2] == "12" and log[3] == "1" and log[4].strip() == "1"     # every call is logged with its two counts


def test_a_row_search_leaves_its_own_page_out_and_uses_the_neighbours():
    with tempfile.TemporaryDirectory() as d:
        out = run(d, "row", "10", "r02")
        assert not any(l.startswith("p. 10 ") for l in out)
        assert any(l.startswith("p. 12 r05") for l in out)                      # through the words of r01, the neighbour
        assert any(l.startswith("p. 40 r03") for l in out)                      # through the shape
        assert run(d, "row", "99", "r01")[0] == "p. 99 r01 is not in the file"


def test_a_word_search_puts_the_row_with_more_of_the_words_first():
    with tempfile.TemporaryDirectory() as d:
        out = [l for l in run(d, "words", "Bildung Negation") if l.startswith("p. ")]
        assert out[0].startswith("p. 40 r04") and out[1].startswith("p. 41 r09")
        assert run(d, "open", "40")[:2] == ["p. 40 r03 [M] " + ROWS[3][4], "p. 40 r04 [T] " + ROWS[4][4]]
        assert "held back" in run(d, "open", "25")[0]


def test_the_rows_file_is_made_from_the_units_and_a_reserved_page_stops_it():
    import scholar_loop as SL
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(f"{d}/led/readers/c01/page010"); os.makedirs(f"{d}/led/readers/c01/page011")
        json.dump([dict(reader="c01", pages=[dict(pid="page010", name="p010", number=10), dict(pid="page011", name="p011", number=11)])], open(f"{d}/led/readers/index.json", "w"))
        open(f"{d}/led/readers/c01/page010/text.md", "w", encoding="utf-8").write("# Page 10, as it stands\n\nr00 | – | (not text)\n      note: page number\nr01 | T | 1:Die 2:Regel\nr02 | M | 1:$A \\to B$\n")
        open(f"{d}/led/readers/c01/page011/text.md", "w", encoding="utf-8").write("r01 | T | 1:weiter\n")
        rows = SL.search_rows([f"{d}/led"])
        assert rows == [("c01", 10, "r01", "T", "1:Die 2:Regel"), ("c01", 10, "r02", "M", "1:$A \\to B$"), ("c01", 11, "r01", "T", "1:weiter")]
        try:
            SL.search_rows([f"{d}/led"], reserved={11}); raise SystemExit("a reserved page went through")
        except AssertionError:
            pass


def test_the_tool_waits_for_the_first_view_where_the_folder_asks_for_it():
    import shutil
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(f"{d}/tools"); shutil.copy(os.path.join(HERE, "config", "scholar_search", "search.py"), f"{d}/tools/search.py")
        import zlib
        open(f"{d}/tools/lecture_rows.bin", "wb").write(zlib.compress(open(corpus(d), "rb").read())); open(f"{d}/tools/NEED_FIRST", "w").write("x")
        sp = importlib.util.spec_from_file_location("search_in_folder", f"{d}/tools/search.py"); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            assert T.main(["words", "Negation"]) is None                       # no first.md: refused, and the refusal is logged
        assert "first.md" in buf.getvalue() and open(f"{d}/search_log.tsv").read().startswith("refused\twords")
        open(f"{d}/first.md", "w").write("too short")
        with contextlib.redirect_stdout(io.StringIO()):
            assert T.main(["words", "Negation"]) is None
        open(f"{d}/first.md", "w").write("The claim, the stop, the alternatives. " * 10)
        with contextlib.redirect_stdout(io.StringIO()):
            assert T.main(["words", "Negation"]) is not None
        last = open(f"{d}/search_log.tsv").read().strip().split("\n")[-1].split("\t")
        assert last[0] == "words" and len(last[5]) == 12                        # the call carries the mark of first.md as it was


def test_the_folder_builders_and_the_scorer_know_the_search():
    import scholar_loop as SL, argparse, collections
    src = open(os.path.join(HERE, "scripts", "scholar_loop.py"), encoding="utf-8").read()
    assert 'open(f"{d}/tools/NEED_FIRST", "w")' in src and "scholar_search" in src and "REFEREE.md" in src
    for f in ("READER.md", "REFEREE.md", "search.py"):
        assert os.path.exists(os.path.join(HERE, "config", "scholar_search", f))
    assert not os.path.exists(os.path.join(HERE, "config", "scholar_tools", "search.py"))     # folders of other rounds do not get it


def test_pages_a_step_names_are_read_with_their_rows():
    import scholar_loop as SL
    assert SL.cited_pages("from the lecture (p074 r26)") == [(74, True)]
    assert SL.cited_pages("from the lecture (pp. 95-97)") == [(95, False), (96, False), (97, False)]
    assert SL.cited_pages("p125 r04-r07 ; from the lecture (page 111)") == [(125, True), (111, False)]
    assert SL.cited_pages("supplied") == []
