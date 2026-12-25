"""The formula comparison of src/formulas.py: what counts as the same formula and what does not."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from formulas import fnorm, dist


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
