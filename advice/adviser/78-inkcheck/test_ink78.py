"""Invented examples for the two independent checks. No judge sheets required."""
import unittest

import ink78 as k
import marks78 as m
import paired78 as p


class TestInk(unittest.TestCase):
    def test_overlap(self):
        for s in ["", "21-20", "2-2", "11", "10-20 or 22-25"]:
            self.assertIsNone(k.span(s))
        self.assertEqual(k.span(" 9 – 12 "), (9,12))
        for strict in (True,False):
            self.assertFalse(k.hit((11,11),(10,20),strict))
            self.assertFalse(k.hit((25,30),(10,20),strict))
            self.assertTrue(k.hit((10,15),(10,20),strict))
        self.assertTrue(k.hit((1,100),(10,20),False))
        self.assertFalse(k.hit((1,100),(10,20),True))

    def test_assignment(self):
        expected = [dict(sign="x",span=(10,20)),dict(sign="x",span=(50,60))]
        broad = ("x",(5,65),"")
        narrow = ("x",(10,20),"")
        self.assertEqual(k.count_matches(expected,[broad],False),1)
        self.assertEqual(k.count_matches(expected,[broad,narrow],False),2)
        self.assertEqual(k.count_matches(expected,[broad,narrow],True),1)
        self.assertEqual(k.count_matches(expected,[("X",(10,20),""),("x",None,"")],False),0)

    def test_negative(self):
        t = dict(id="N1",kind="negative",rows={})
        for row in (None,["t01"],["t01","",""],["t01","A 21-40","same sign"]):
            self.assertFalse(k.shape(t,row,False))
        self.assertTrue(k.shape(t,["t01","none","none"],False))

    def test_relation(self):
        task = dict(id="P1", kind="test",rows={"A":{"partners":[[20,40]], "rivals":[[50,60]]}})
        start = ["t01","A 21-40","same beginning"]
        self.assertFalse(k.shape(task,start,False))
        self.assertTrue(k.shape(task,["t01","A 21-40","same sign"],True))
        self.assertTrue(k.shape(dict(task,id="P3"),start,True))
        self.assertFalse(k.shape(dict(task,id="P3"),["t01","A 50-60","same sign"],True))

    def test_single_located_letter(self):
        empty = [("none",None,"")]
        good = [("A",(10,20),"a shorthand outline")]
        self.assertTrue(k.p2(empty,good,(10,20),False))
        self.assertTrue(k.p2([("a",(1,2),"")],good,(10,20),False))
        for earlier in ([],good,[("",None,"")]):
            self.assertFalse(k.p2(earlier,good,(10,20),False))
        for later in ([],good*2,empty+good,[("A",None,good[0][2])],[("A",(10,20),"")]):
            self.assertFalse(k.p2(empty,later,(10,20),False))


class TestMarks(unittest.TestCase):
    def test_return_forms(self):
        row = m.fake("A")
        self.assertTrue(p.filled(row[:-1]+["supplied with an explanation"]))
        self.assertFalse(p.filled(row[:-1]+["suppliedness"]))
        self.assertFalse(p.filled(row[:-1]))
        self.assertTrue(p.filled(row[:-1]+["page: p061 r12"]))

    def test_pairing(self):
        r = {"S1":["S1","","","no, unsupported"], "S11":["S11","","","yes"]}
        self.assertEqual(p.marks(r,r),{"S1"})
        self.assertEqual(p.cells(r,{"S1"},{"S11","S1"},{"S11"}),{"110":1,"011":1})
        self.assertRaises(AssertionError,p.marks,r,{"S1":r["S1"]})
        self.assertRaises(AssertionError,p.marks,r,dict(r,S1=["S1","","","not clear"]))

    def test_labels(self):
        marks = ["S1","S11"]
        one, eleven = map(m.fake,marks)
        self.assertEqual(m.exact(marks,[one]),{"S1"})
        self.assertEqual(m.exact(marks,[eleven]),{"S11"})
        self.assertEqual(m.exact(marks,[[],one,eleven,m.fake(" S1 ")]),{"S11"})
        self.assertEqual(m.exact(marks,[one,eleven,["S11"]]),{"S1"})

    def test_fields(self):
        row = m.fake("S1")
        self.assertTrue(m.complete(row))
        for index in (1,5,6,7):
            blank = row.copy()
            blank[index] = " "
            self.assertFalse(m.complete(blank))
        for bad in (row[:5],row+["extra"],row[:6]+["yes","supplied"],row[:-1]+["page:"]):
            self.assertFalse(m.complete(bad))
        self.assertTrue(m.complete(row[:-1]+["page: p061 r12"]))
        row[5] = "-"
        self.assertFalse(m.complete(row))
        row[1] = "kept"
        self.assertTrue(m.complete(row))


if __name__=="__main__":
    unittest.main()
