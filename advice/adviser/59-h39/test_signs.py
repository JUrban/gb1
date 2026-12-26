import unittest

from signs import Forms, PRONOUN, group_summary, relation
from by_signs import IDS, group_table, load_table, compare, paired


def made(*tokens,last_e=False):
    return Forms(tokens,tokens[:-1],frozenset([tokens,tokens[:-1]]),last_e)


class Signs(unittest.TestCase):
    def test_tokens_and_drops(self):
        a,b,c = made("a"),made("a","e",last_e=True),made("a","n")
        self.assertEqual(relation(a,a),"first")
        self.assertEqual(relation(b,a),"one_drops")
        self.assertEqual(relation(a,b,True),"apart")
        self.assertEqual(relation(c,b),"both_drop")
        self.assertEqual(relation(c,b,True),"apart")
        self.assertEqual(relation(made("ae"),b),"apart")
        self.assertEqual(relation(a,None),"outside")

    def test_pronouns(self):
        for w in "meine deinem seines unsrer euren ihrer welche solcher".split():
            self.assertTrue(PRONOUN.fullmatch(w))
        for w in "meinenfalls manchen irren".split():
            self.assertFalse(PRONOUN.fullmatch(w))

    def test_page_and_pair_denominators(self):
        row = (1,("a","b"),"first",True,True)
        rows = [row,row,(2,("c","d"),"apart",False,True)]
        report = group_summary(rows)
        self.assertEqual(report["unique_shared"],1)
        self.assertEqual(report["drop_page_shared"],[0,2])
        self.assertEqual(report["all_b1"],3)

    def test_paired(self):
        x = ["A","B","A","unstable","neither","missing"]
        y = ["A","A","unclear","B","missing","missing"]
        out = paired(range(6),x,y)
        self.assertEqual(out["paired"],dict(
            same=1,conflict=1,ink_only=1,german_only=1,no_choice=2))
        self.assertEqual(out["german"]["missing"],2)
        self.assertEqual(out["ink"]["choice"],3)

    def test_table(self):
        groups = {k:("endings" if i<71 else "others","first" if i<48 else "apart")
                  for i,k in enumerate(IDS)}
        raw = group_table(groups)
        self.assertEqual(load_table(raw),groups)
        with self.assertRaises(ValueError):
            load_table(raw+raw.splitlines(keepends=True)[1])
        a = dict.fromkeys(IDS,"A")
        b = dict.fromkeys(IDS,"B")
        self.assertEqual(compare(groups,a,b)["distinct_sequence"]["paired"]["conflict"],23)
