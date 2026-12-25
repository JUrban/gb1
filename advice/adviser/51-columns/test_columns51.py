import unittest
from collections import Counter
from itertools import product

import columns51 as c
import destinations51 as d
import proof51 as p


def token(r, word):
    return {"row": r, "k": 1, "text": word, "struck": False, "pg": c.NAME}


def edit(row, op, where, text):
    return {
        "row": row,
        "op": op,
        "where": where,
        "text": text,
        "cert": 90,
        "src": "control",
    }


class Synthetic(unittest.TestCase):
    def test_two_moves_vs_two_new(self):
        words = [token(i, w) for i, w in enumerate(["head", "body", "one", "two"])]
        moves = [edit(i, "move", "1", "after r00:1") for i in (2, 3)]
        out, skip = c.apply(words, moves)
        self.assertFalse(skip)
        self.assertEqual([t["text"] for t in out], ["head", "two", "one", "body"])
        added = [edit(i, "new", "after r00:1", words[i]["text"]) for i in (2, 3)]
        out, skip = c.apply(words[:2], added)
        self.assertFalse(skip)
        self.assertEqual([t["text"] for t in out], ["head", "one", "two", "body"])
        self.assertEqual([t["row"] for t in out], [0, 0, 0, 1])

    def test_interleaved_same_anchor(self):
        for pattern in product(["new", "move"], repeat=5):
            words = [token(0, "head"), token(1, "body")]
            ops = []
            expected = []
            for r, kind in enumerate(pattern, 2):
                if kind == "move":
                    words.append(token(r, str(r)))
                    ops.append(edit(r, kind, "1", "after r00:1"))
                    expected.insert(sum(o["op"] == "new" for o in ops), str(r))
                else:
                    ops.append(edit(r, kind, "after r00:1", str(r)))
                    expected.insert(sum(o["op"] == "new" for o in ops) - 1, str(r))
            out, sk = c.apply(words, ops)
            self.assertFalse(sk)
            self.assertEqual([t["text"] for t in out], ["head", *expected, "body"])

    def test_insert_goes_with_word_in_either_order(self):
        words = [token(0, "head"), token(1, "body"), token(2, "left")]
        move = edit(2, "move", "1", "after r00:1")
        add = edit(2, "insert", "after 1", "right")
        for ops in ([move, add], [add, move]):
            out, sk = c.apply(words, ops)
            self.assertFalse(sk)
            self.assertEqual(
                [t["text"] for t in out], ["head", "left", "right", "body"]
            )

    def test_distinct_destinations(self):
        words = [token(i, w) for i, w in enumerate(["head", "body", "one", "two"])]
        out, skip = c.apply(
            words,
            [edit(2, "move", "1", "after r00:1"), edit(3, "move", "1", "after r01:1")],
        )
        self.assertFalse(skip)
        self.assertEqual([t["text"] for t in out], ["head", "one", "body", "two"])

    def test_one_unmarked_addition(self):
        words = [token(0, "head"), token(1, "body")]
        a, _ = c.apply(words, [edit(1, "new", "after r00:1", "$A+B=C$")])
        b, _ = c.apply(words, [edit(1, "insert", "after 0", "$A+B=C$")])
        self.assertEqual([t["text"] for t in a], [t["text"] for t in b])
        self.assertEqual(c.compare(a, b)["same"], 0)
        self.assertEqual(c.compare(a, b)["extra_rows"], [1])
        self.assertEqual(c.compare(a, a)["same"], 1)


class Packet(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.words, cls.ops = c.packet()
        cls.raw, cls.skip = c.apply(cls.words, cls.ops)
        cls.fixed = c.arrange(cls.raw, cls.ops, source=True, stay=True, order=True)
        cls.run_data = c.run()

    def test_reading_order(self):
        self.assertEqual(self.skip, 0)
        self.assertEqual(self.run_data["applicable"], 32)
        self.assertEqual(self.run_data["observed_left"], [3, 6, 10, 9, 8, 7, 5])
        self.assertEqual(self.run_data["right_before_prose"], [10, 7])
        self.assertEqual(
            self.run_data["residuals"], [[6, 9, 3], [16, 11, 1], [18, 14, 1]]
        )
        self.assertEqual(c.arrange(self.raw, self.ops), self.raw)

    def test_build_independently_from_local_formula_only_inserts(self):
        simple, skip = c.apply(self.words, c.other_ops(self.ops), 0)
        self.assertEqual(skip, 0)
        # Physical addresses from the note. Picks the local additions by position,
        # never by text, and takes the numbered left words out of the original rows.
        positions = {
            (3, None),
            (5, 1),
            (5, 2),
            (6, None),
            (7, 1),
            (8, 1),
            (9, 1),
            (10, 1),
        }

        def side(t):
            return (t["row"], t["k"]) in positions

        self.assertEqual(sum(map(side, simple)), 8)
        expected = (
            simple[:1]
            + [t for t in simple if side(t)]
            + [t for t in simple[1:] if not side(t)]
        )

        def visible(tokens):
            return [
                (t["text"], t["row"], t["k"], t["struck"], t.get("cert"))
                for t in tokens
            ]

        self.assertEqual(visible(expected), visible(self.fixed))
        self.assertEqual(c.C.wordlist(self.raw), c.C.wordlist(self.fixed))

    def test_all_settings(self):
        variants = self.run_data["variants"]
        self.assertEqual(len(variants), 8)
        for key, v in variants.items():
            for name, n, words in [("all", 24, 70), ("strict", 16, 44)]:
                t = v[name]
                self.assertEqual(t["n"], n)
                self.assertEqual(t["words"], words)
                self.assertEqual(t["word_edits"], 10)
                self.assertEqual(n, t["exact"] + t["off"] + t["unread"])
            self.assertEqual(v["echo"]["same"], 24 if "source" in key else 22)
        self.assertEqual(
            (variants["base"]["all"]["exact"], variants["base"]["all"]["wrong"]),
            (14, 79),
        )
        final = variants["source+order+stay"]
        self.assertEqual((final["all"]["exact"], final["all"]["wrong"]), (21, 5))
        self.assertEqual((final["strict"]["exact"], final["strict"]["wrong"]), (13, 5))

    def test_no_loss_or_resurrection(self):
        def census(tokens):
            return Counter(
                (t["text"], t["struck"], t.get("cert"), t["pg"]) for t in tokens
            )

        self.assertEqual(census(self.raw), census(self.fixed))
        self.assertEqual(len(c.live(self.fixed)), 24)
        self.assertFalse(any(t["row"] == 12 for t in c.live(self.fixed)))

    def test_partial_group_refused(self):
        for trial in (
            [o for o in self.ops if o["op"] != "new"],
            [dict(o, cert=59) if o["op"] == "move" else o for o in self.ops],
        ):
            with self.assertRaises(ValueError):
                c.labels(trial)


class Addresses(unittest.TestCase):
    def test_published_indices(self):
        self.assertEqual(len(set(d.published())), 92)

    def test_overlap(self):
        sample = [
            "r03\tmove\t1-2\tafter r01:3\t60\t",
            "r04\tnew\tafter r01:3\tfoo\t60\t",
            "r03\tinsert\tafter 0\tbar\t60\t",
            "r03\tinsert\tafter 2\tbar\t60\t",
            "r03\tinsert\tafter 3\tbar\t60\t",
            "r03\tinsert\tafter 1\tbar\t59\t",
        ]
        stats = d.counts(sample)
        self.assertEqual(stats["repeated_move_new"], 1)
        self.assertEqual(stats["insert_on_moved_word"], 2)
        self.assertEqual(stats["new_other_row"], 1)
        self.assertEqual(stats["insert"], 3)
        self.assertEqual(stats["new_to_row_zero"], 0)

    def test_no_cross_page_pairing(self):
        a = d.counts(["r03\tmove\t1-2\tafter r01:3\t60\t"])
        b = d.counts(["r04\tnew\tafter r01:3\tfoo\t60\t"])
        self.assertEqual((a + b)["repeated_move_new"], 0)


class Proof(unittest.TestCase):
    def test_bad_chain(self):
        a, b, c1 = [p.split(tuple(s)) for s in ("P→Q", "Q→R", "P→R")]
        self.assertTrue(p.chain(a, b, c1))
        self.assertFalse(p.chain(b, a, c1))
        with self.assertRaises(ValueError):
            p.split(tuple("P→Q→R"))

    def test_permutations(self):
        data = p.run()["left"]
        self.assertFalse(any(data["observed"].values()))
        self.assertTrue(all(data["declared"].values()))
        self.assertEqual(data["counts"]["both_blocks"], 2)
        self.assertEqual(data["counts"]["forward_first"], 1)
        self.assertEqual(data["counts"]["forward"], 120)
        self.assertEqual(data["counts"]["reverse"], 24)

    def test_semantic_tie_and_middle_term(self):
        rows = p.run()["right"]["assignments"]
        for k, v in rows.items():
            self.assertEqual(v["models"], 30)
            self.assertEqual(v["final_true"], 30)
            self.assertEqual(v["same_truth_13_14"], 30 if k.endswith("and") else 0)
            self.assertEqual(v["both_links"], 30 if k == "and/and" else 0)


if __name__ == "__main__":
    unittest.main()
