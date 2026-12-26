from pathlib import Path
import tempfile
import unittest

import export1934 as e
import map_places as m


def item(text,rows=(2,),role="formula",k=1):
    return dict(id=k,role=role,text=text,rows=list(rows),confidence="medium",bbox=[0,0,50,12])


def question(n=1,total=1,symbols=3,letters=2,i=2,j=1):
    return dict(formula=n,formulas_in_row=total,letters=letters,symbols=symbols,
                letter_index=[j],symbol_index=[i],struck=False)


def align(lines,*queries):
    row = dict(row=2,group="test",page="B001",asked=True,occurrences=queries)
    return m.align(row,dict(lines=lines))["places"]


class Blind(unittest.TestCase):
    def test_strict_no_reading(self):
        a,b = [align([item(t)],question())[0] for t in (r"$x+\mathfrak{y}$",r"$m+\mathcal{b}$")]
        self.assertEqual(a,b)
        self.assertEqual((a["target"],a["status"],a["axis"]),([1,1,2],"located","both"))
        c, = align([item("$xy+$")],question())
        self.assertEqual(c["status"],"conflict")
        self.assertIsNone(c["target"])

    def test_unreliable(self):
        p, = align([item(r"$x+[y?]$")],question())
        self.assertEqual(p["status"],"abstain")
        p, = align([item("⟦$x+y$⟧")],question())
        self.assertEqual(p["status"],"unlocated")
        p, = align([item("$x+y$",role="discard")],question())
        self.assertEqual(p["status"],"unlocated")
        self.assertRaises(ValueError,align,[item("$x+y")],question())

    def test_anchors_and_intervening_cancellation(self):
        p, = align([item(r"\$ $x$ ⟦$z$⟧ $y$")],question())
        self.assertEqual((p["target"],p["axis"],p["kind"]),([1,3,0],"letters","joined"))
        p, = align([item("$x+z$ $r+s$",rows=(1,2))],question())
        self.assertEqual(p["kind"],"ambiguous")
        p, = align([item("$x+z$ $s$",rows=(1,2))],question())
        self.assertEqual(p["kind"],"unique")
        p, = align([item("$x+y+z$")],question())
        self.assertIsNone(p["target"])

    def test_shared_rows_exact_split(self):
        q = (question(1,2),question(2,2))
        a,b = align([item("$x+yx+z$",rows=(2,3))],*q)
        self.assertEqual((a["target"],b["target"]),([1,1,2],[1,1,5]))
        self.assertEqual(a["kind"],"split")
        a,b = align([item("$xy+x+z$",rows=(2,3))],*q)
        self.assertTrue(all(x["target"] is None for x in (a,b)))
        a, = align([item("$x+yx+z$",rows=(2,3))],q[0])
        self.assertIsNone(a["target"])

    def test_export_whitelist(self):
        d = dict(page="B001",image_size=[1,1],stage="diplomatic",geometry_sha256="hash",
                 page_notes="SECRET",lines=[dict(item("$x+y$"),note="SECRET",conjecture="SECRET")])
        self.assertNotIn(b"SECRET",e.encode(e.subset(d)))
        self.assertEqual(e.subset(d)["lines"][0],item("$x+y$"))

    def test_deterministic_tar(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            for p in e.PAGES:
                (root/f"{p}.json").write_bytes(e.encode(dict(page=p)))
            for n in ("a","b"):
                e.bundle(root,root/n)
            self.assertEqual((root/"a").read_bytes(),(root/"b").read_bytes())
            self.assertRaises(FileExistsError,e.bundle,root,root/"a")
