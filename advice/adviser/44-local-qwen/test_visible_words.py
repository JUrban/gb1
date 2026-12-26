from itertools import combinations, product
import unittest

from paired_content import Diplomatic
from visible_words import common, compare, retain, unmarked


def oracle(a,b):
    for k in range(min(len(a),len(b)), -1, -1):
        opts = [set(zip(i,j))
                for i in combinations(range(len(a)),k) for j in combinations(range(len(b)),k)
                if all(a[p] == b[q] for p,q in zip(i,j))]
        if opts:
            return k, set.intersection(*opts)


class Reading(unittest.TestCase):
    def test_exact_oracle(self):
        short = [a for k in range(6) for a in product("ab",repeat=k)]
        for a,b in product(short,repeat=2):
            self.assertEqual(common(a,b),oracle(a,b))

    def test_no_frags(self):
        self.assertEqual(unmarked("Den ab[…]en Text […], a… ...bc Straße"), ("den","text","strasse"))
        self.assertEqual(unmarked("eins […] [nur?] ⟨vier⟩ ⟦fünf [a?]⟧ zwei"),("eins","zwei"))
        self.assertEqual(unmarked("links$1$rechts $x_{i}...$ 12"),("links","rechts","12"))
        self.assertEqual(unmarked("A\u0308 pf⟨a⟩d 4"), ("ä","4"))
        self.assertEqual(unmarked("⟦abc⟧"), ())

    def test_broken(self):
        for x in ("a [b]", "x ⟨z⟦ y⟩⟧", "a [b?", "a $b", "b⟧", "a ~~", "↑ a", "¤", "a $?$"):
            self.assertIsNone(unmarked(x),x)
        words,c = retain([Diplomatic("a","cancellation","high"), Diplomatic("a","rule","high"),
                          Diplomatic("broken $","body","high"),Diplomatic("hier","body","low")])
        self.assertEqual(words, ("hier",))
        self.assertEqual((c["regions"],c["with_words"],c["excluded_role"],c["excluded_syntax"]),(4,1,2,1))

    def test_offsetting_changes(self):
        c = compare(("a","b","c"),("a","b"),("b","c"))
        self.assertEqual((c["tied"],c["shared"],c["gain"],c["loss"]),(1,1,1,1))
        c = compare(("a","b"),("a","a","b"),("a","b"))
        self.assertEqual((c["tied"],c["shared"],c["gain"],c["loss"]),(1,1,1,0))
