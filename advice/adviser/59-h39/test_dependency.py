import unittest

from dependency import retrieve, cited, valid, CITE, preference, locations, bind
from pathlib import Path
from tempfile import TemporaryDirectory
from test_h39 import sample, reply


class Language(unittest.TestCase):
    def setUp(self):
        self.pool = {(p,i):f"Zeile {i}" for p in ("A001","A002","A003","A004")
                     for i in [2,3,7,9,10,12,13,14]}

    def query(self,source):
        return retrieve(self.pool,("A001",8),source,"Der [HERE] Begriff",("Seite","Seiten"))

    def test_direction(self):
        self.assertEqual(self.query("before")["requested"],[("A001",i) for i in (2,3,7)])
        self.assertEqual(self.query("after")["requested"],[("A001",i) for i in (9,10,12)])
        self.assertIsNone(self.query("none"))
        self.assertIsNone(self.query("parallel"))

    def test_disjoint_parallel(self):
        self.pool["A003",12] = "Begriff"
        found = self.query("parallel")
        self.assertEqual(found["requested"],[("A003",12)])
        self.assertEqual(len(found["control"]),1)
        self.assertNotIn(found["control"][0][0],("A001","A003"))

    def test_citation(self):
        self.assertTrue(cited("zum Begriff",["zum  Begriff der Zahl"]))
        self.assertFalse(cited("zum Begriff",["zum","Begriff der Zahl"]))
        self.assertFalse(cited("Zahl",["zahl"]))
        self.assertFalse(cited("",["Test"]))
        self.assertFalse(valid({"choice":"X"},CITE))

    def test_locations_replay(self):
        record = {"locations":locations(self.query("before"))}
        with TemporaryDirectory() as d:
            path = Path(d)/"record.json"
            self.assertEqual(bind(path,record,False),bind(path,record,True))
            with self.assertRaises(ValueError):
                bind(path,{"locations":locations(self.query("after"))},True)

    def test_reversal(self):
        it = sample()
        self.assertEqual(preference(it,[reply("X"),reply("X")]),"unstable")
        self.assertEqual(preference(it,[reply("X"),reply("Y")]),"AB"[it.order(0)[0]])
        self.assertEqual(preference(it,[reply("Y"),None]),"missing")


if __name__=="__main__":
    unittest.main()
