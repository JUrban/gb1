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


def test_braces_that_print_nothing_are_no_difference_between_two_typings():
    from formulas import fprinted, fnorm
    same = [("${A \\to B}$", "$A \\to B$"), ("$(x){A(x) \\to B}$", "$(x) A(x) \\to B$"), ("$A \\to {B \\vee C}$", "$A \\rightarrow B \\vee C$"),
            ("$a_n{+1}$", "$a_n+1$"), ("$\\mathfrak{A}{(x)}$", "$\\mathfrak A(x)$"), ("${{A \\vee B}} \\to C$", "$A \\vee B \\to C$"),
            ("$\\neg{A \\vee B}$", "$\\neg A \\vee B$"), ("$\\overline{A}{} \\vee B$", "$\\overline A \\vee B$")]
    for a, b in same:
        assert fprinted(a) == fprinted(b), (a, b)
        assert fnorm(a) != fnorm(b) or a.count("{}"), (a, b)                # the strict comparison holds them apart
    other = [("$\\overline{A \\vee B}$", "$\\overline{A} \\vee B$"), ("$a_{n+1}$", "$a_n+1$"), ("$a_{n}{+1}$", "$a_{n+1}$"), ("$x^{a+b}$", "$x^a+b$"),
             ("$\\frac{a}{b+c}$", "$\\frac{a}{b}+c$"), ("$\\overline{A}{B \\vee C}$", "$\\overline{A B} \\vee C$"), ("$\\underline{ab}c$", "$\\underline{a}bc$"),
             ("${a \\over b} + c$", "$a \\over b + c$"), ("$\\sqrt[3]{x+y}$", "$\\sqrt[3]x+y$"), ("${\\bf A} B$", "$\\bf A B$"),
             ("$(A \\to B)$", "$A \\to B$"), ("$\\{A, B\\}$", "$A, B$"), ("$\\widetilde{ab}$", "$\\widetilde{a}b$")]
    for a, b in other:
        assert fprinted(a) != fprinted(b), (a, b)
    for a in ["$\\overline{A \\vee B} \\to \\mathfrak{A}$", "$a_{n+1} \\leq b^{2}$", "$(x)(Ey) F(x,y)$", "$\\{a, b\\}$", "$A {$", "$\\frac{a}{b}$"]:
        assert fprinted(a) == fnorm(a), a                                  # nothing to drop: the same list as the strict one


def test_what_two_typings_differ_in():
    from formulas import fit, differ_in, fnorm
    n = lambda x: tuple(fnorm(x))
    assert fit(n("A \\to B"), n("(x) A \\to B \\lor C")) == 0 and fit(n("A \\to B"), n("A \\to C")) == 1 and fit((), n("A")) == 0
    assert differ_in("$A \\to B \\lor C$", "$A \\to B$") == ("ends", 2) and differ_in("$A \\to B$", "$A \\to B \\lor C$") == ("ends", -2)
    assert differ_in("$\\mathfrak{A} \\to B$", "$A \\to B$") == ("style", 0)
    assert differ_in("$\\mathfrak{A} \\to B \\lor C$", "$A \\to B$")[0] == "ends and style"
    assert differ_in("$A \\to B$", "$A \\to C$") == ("signs", 0) and differ_in("$A \\to B \\lor C \\lor D$", "$A \\& C$")[0] == "signs"


def test_a_letter_command_over_several_letters_is_those_letters():
    # the other worker's note 117: `\mathfrak{Xyz}` was taken apart into `\mathfr`, the letter a, a k and a group in braces
    from formulas import differ_in, from_group, fprinted
    assert fnorm(r"\mathfrak{Xyz}") == fnorm(r"\mathfrak{X}\mathfrak{y}\mathfrak{z}") == ["FRX", "FRy", "FRz"]
    assert fnorm(r"\frak{ A b }(x)") == fnorm(r"\mathfrak A \mathfrak b (x)") and fnorm(r"\mathcal{Xy}") == ["SCX", "SCy"]
    assert fprinted(r"\mathfrak{Xyz}") == ["FRX", "FRy", "FRz"] and "k" not in fnorm(r"\mathfrak{Xyz} \to a")
    # single letters as before, braced or bare; the brace of an outer bar is not the letter's
    assert fnorm(r"\mathfrak{X}") == fnorm(r"\mathfrak X") == ["FRX"] and fnorm(r"\overline{\mathfrak A \vee B}") == ["‾", "{", "FRA", "∨", "B", "}"]
    # a group under a bar keeps the bar's braces; an index or an exponent after the group stays where it is
    assert fnorm(r"\overline{\mathfrak{Xy}}") == ["‾", "{", "FRX", "FRy", "}"] != fnorm(r"\overline{\mathfrak{X}}\mathfrak{y}")
    assert fnorm(r"\mathfrak{Xy}_1") == ["FRX", "FRy", "_", "1"] and fnorm(r"\mathfrak{X}_1") == ["FRX", "_", "1"]
    # a group of anything but letters (an index, an accent inside) stays a unit as typed and equals only itself
    assert fnorm(r"\mathfrak{X_1}") == ["\\mathfrak", "{", "X", "_", "1", "}"] != fnorm(r"\mathfrak{X}_1")
    assert fnorm(r"\mathfrak{\bar A b}") == ["\\mathfrak", "{", "‾", "A", "b", "}"] and "FRa" not in fnorm(r"\mathfrak{\bar A b}")
    # against the same name in Latin letters the difference is one of style, not of signs
    assert differ_in(r"\mathfrak{Xyz}(a) \to b", r"Xyz(a) \to b") == ("style", 0)
    assert from_group(r"\mathfrak{Xy}(\mathfrak{a})") == [True, True, False, False, False] and from_group(r"\mathfrak{X}\mathfrak{y}") == [False, False]
    os.environ["GB_STYLE_GROUPS"] = "0"                             # as until 28 Dec 2026
    try:
        assert fnorm(r"\mathfrak{Xyz}") == ["FRa", "k", "{", "X", "y", "z", "}"] and fnorm(r"\mathfrak{X}") == ["FRX"]
        assert differ_in(r"\mathfrak{Xyz}(a) \to b", r"Xyz(a) \to b")[0] == "signs"
    finally:
        os.environ.pop("GB_STYLE_GROUPS")
