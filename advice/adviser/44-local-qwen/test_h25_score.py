from unittest import TestCase
from h25_score import position, summary, table, transitions


class Repeats(TestCase):
    def test_address(self):
        for key, name in (("r0", "a"), ("p2", "c"), ("h1", "b"), ("n1", "n")):
            self.assertEqual(position(key+"-05"), f"set_{name}/judge_{key}/items/05.png")

    def test_order_and_denominator(self):
        rows = [dict(primary="A", group="positive", opus="B", sol="A", sol_score=90, opus_score=91,
                     prior_sol="neither", prior_opus="B"),
                dict(primary="B", group="positive", opus="lost", sol="A", sol_score=89, opus_score=99,
                     prior_sol="B", prior_opus="same")]
        self.assertEqual(summary(rows, 0)["paired"]["matrix"], [[1,0],[1,0]])
        c = summary(rows, 90)
        self.assertEqual((c["total"], c["readers"]["sol"]["retained"]), (2,1))
        self.assertEqual(c["paired"]["matrix"], [[1,0],[0,1]])
        self.assertEqual(c["readers"]["opus"]["counts"], {"lost": 1, "decoy": 1})
        self.assertEqual(transitions(rows, "sol")["matrix"], [[0,1,0],[0,0,0],[1,0,0]])
        with self.assertRaises(ValueError):
            table([("Z","A")], ("A","B"))
