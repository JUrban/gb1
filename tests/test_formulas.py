"""The formula comparison of src/formulas.py: what counts as the same formula and what does not."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from formulas import fnorm, dist, macros_of, expand, plain_letters


def test_same_formula_typed_two_ways():
    for a, b in [(r"a + n^{\prime}", "a+n'"), (r"\frak A \rightarrow \overline{B}", r"\mathfrak{A} \to \bar{B}"), (r"a\cdot n'", r"a \cdot n^\prime"),
                 (r"1, 2, 3, \dots", "1,2,3 ..."), (r"(a + n)'", "(a+n)′"), (r"a_{1}", "a_1"), (r"\frac{a}{b}", r"\frac a b"), (r"$a \, b$", "a b")]:
        assert fnorm(a) == fnorm(b), (a, b, fnorm(a), fnorm(b))


def test_scope_is_kept():
    for a, b in [(r"\overline{A \vee B}", r"\overline{A} \vee B"), (r"a^{b+c}", r"a^b+c"), (r"a_{n+1}", r"a_n+1"), ("(a+b)c", "a+bc"), ("a'", "a")]:
        assert fnorm(a) != fnorm(b), (a, b)


def test_distance_counts_symbols():
    assert dist(fnorm("a+b"), fnorm("a+c")) == 1
    assert dist(fnorm("a'+c = c'"), fnorm("a'+c = a'")) == 1
    assert dist(fnorm(r"\alpha \cdot m"), fnorm(r"m \cdot \alpha")) == 2
    assert dist(fnorm("a<b"), fnorm("a<b")) == 0


def test_a_thin_space_before_a_letter_leaves_nothing_behind():
    assert fnorm(r"a\,b") == fnorm("a b") == ["a", "b"] and fnorm(r"x\;\varepsilon\!y") == ["x", "\\epsilon", "y"]
    assert fnorm(r"a \mid b") == fnorm(r"a \vert b") == fnorm("a | b")


def test_macros_of_a_transcription_are_written_out():
    src = "\\newcommand{\\frA}{\\mathfrak A}\n\\newcommand{\\seq}{\\rightarrow}\n\\newcommand{\\geqs}{\\mbox{\\scriptsize $\\ \\geqslant\\ $}}\n\\newcommand{\\bew}{\\frA\\frA}\n\\begin{document}\n\\newcommand{\\later}{x}"
    M = macros_of(src)
    assert set(M) == {"frA", "seq", "geqs", "bew"}
    assert fnorm(expand(r"\frA \seq \frA", M)) == fnorm(r"\mathfrak{A} \to \mathfrak{A}") == ["FRA", "→", "FRA"]
    assert fnorm(expand(r"a \geqs b", M)) == fnorm(r"a \geq b") and fnorm(expand(r"\bew", M)) == ["FRA", "FRA"]
    assert fnorm(expand(r"\frAx", M)) == fnorm(r"\frAx")          # a longer command name is another command


def test_the_alphabet_of_a_letter_is_a_difference_that_can_be_set_aside():
    a, b = fnorm(r"\mathfrak{M} \to N"), fnorm(r"M \to \mathcal N")
    assert a != b and plain_letters(a) == plain_letters(b) == ["M", "→", "N"]
    assert plain_letters(fnorm(r"\mathfrak{A} \vee B")) != plain_letters(fnorm(r"\mathfrak{B} \vee B"))


def test_letter_command_leaves_outer_brace():
    """A bar over a bare German letter, as a macro of the transcription expands (`\\overline{ \\mathfrak A }`): the
    brace that closes the bar is not the letter's.  Before, the letter took it and a stray `{` stayed in the symbols."""
    assert fnorm(r"\overline{ \mathfrak A }") == fnorm(r"\overline{\mathfrak{A}}") == ["‾", "FRA"]
    assert fnorm(r"\overline{ \mathcal S }") == fnorm(r"\overline{\mathcal{S}}") == ["‾", "SCS"]
    assert fnorm(r"\overline{ \mathfrak A \lor \mathfrak B }") == ["‾", "{", "FRA", "∨", "FRB", "}"]
    assert fnorm(r"\mathfrak A}") == ["FRA", "}"] and fnorm(r"\mathfrak{A}}") == ["FRA", "}"]
