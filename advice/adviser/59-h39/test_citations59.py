import unittest

from citations59 import contains, same_pair, status


class Citations(unittest.TestCase):
    def test_words_must_stay_on_one_line(self):
        lines = ["Die Größe, der", "Menge ist"]
        self.assertTrue(contains("grösse der",lines))
        self.assertFalse(contains("der menge",lines))
        self.assertFalse(contains("grös",lines))
        self.assertFalse(contains("?",lines))
        self.assertEqual(status(dict(choice="X",quote="grösse der"),lines),"lexical_only")
        self.assertEqual(status(dict(choice="Y",quote="Größe,"),lines),"literal")
        self.assertEqual(status(dict(choice="X",quote=""),lines),"empty")
        self.assertEqual(status(dict(choice="unclear",quote=""),lines),"abstain")

    def test_swapped_choices(self):
        only = {"literal"}
        self.assertTrue(same_pair([("literal","X"),("literal","Y")],only))
        self.assertFalse(same_pair([("literal","X"),("literal","X")],only))
        pair = [("unmatched","X"),("literal","Y")]
        self.assertFalse(same_pair(pair,only))
        self.assertTrue(same_pair(pair,only|{"unmatched"}))
