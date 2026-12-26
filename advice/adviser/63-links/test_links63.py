"""Independent enumeration, real scoring functions and invented host inputs."""

import itertools
import tempfile
import unittest
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

import host63
from links63 import ROOT, compare, page, worker
from public63 import bounds, demonstration, toy
from rotation63 import check


def sequences(alphabet):
    return [s for n in range(4) for s in itertools.product(alphabet, repeat=n)]


def enumerate_pairs(a, b):
    """List every common ordered matching, including the empty match."""
    for n in range(min(len(a), len(b)) + 1):
        for left in itertools.combinations(range(len(a)), n):
            for right in itertools.combinations(range(len(b)), n):
                pairs = set(zip(left, right, strict=True))
                if all(a[i][0] == b[j][0] for i, j in pairs):
                    yield pairs


class Geometry(unittest.TestCase):
    def test_all_short_link_patterns(self):
        regions = sequences(list(itertools.product("ab", ((0,), (1,), (0, 1)))))
        local = sequences(list(itertools.product("ab", (0, 1))))
        self.assertEqual(len(regions) * len(local), 22015)
        for a, b in itertools.product(regions, local):
            valid = {
                (i, j)
                for i, (_, links) in enumerate(a)
                for j, (_, r) in enumerate(b)
                if r in links
            }
            paths = list(enumerate_pairs(a, b))
            free = max(map(len, paths))
            fixed = set.intersection(*(s for s in paths if len(s) == free))
            direct = max(len(s) for s in paths if s <= valid)
            c = compare(a, b)
            self.assertEqual(
                (c["matched"], c["mandatory"], c["indirect_mandatory"], c["direct"]),
                (free, len(fixed), len(fixed - valid), direct),
            )

    def test_transitive(self):
        for join, swap, reverse in itertools.product((False, True), repeat=3):
            c = page(*toy(join, swap, reverse))
            e = c["layout"]
            self.assertEqual(e["struck_all_cancelled_there"], int(join))
            self.assertEqual(e["struck_all_cancelled_there_direct"], 0)
        d = demonstration()["joined_swapped_reverse"]
        self.assertEqual(
            (d["exact"], d["exact_direct"], d["words"], d["words_direct"]), (2, 0, 4, 1)
        )

    def test_different_directions(self):
        # Local (a,b,c) and diplomatic (b,c,a), three disjoint rows.
        rows, dip = toy(False, False, False)
        rows["lines"].append(dict(rows["lines"][0], line=2))
        dip["lines"].append(dict(dip["lines"][0], id=3, rows=[2]))
        for r, w in zip(rows["lines"], "abc", strict=True):
            r.update({k: w for k in worker.LAYERS})
            r["tokens"] = [{"text": w, "formula": False, "cls": "H", "struck": False}]
        for r, w in zip(dip["lines"], "bca", strict=True):
            r["text"] = w
        t = check(rows, dip)["visible:first"]
        self.assertEqual((t["next_region"], t["next_local"], t["matched"]), (0, 3, 0))

    def test_no_text_is_universal(self):
        rows, dip = toy(True, False, False)
        rows["lines"][1]["layout"] = {"roles": ["apart"], "struck": None}
        dip["lines"][1].update(role="nontext", text="")
        c = page(rows, dip)["layout"]
        self.assertEqual(c["apart_no_text_there"], 0)
        self.assertEqual(c["apart_no_text_there_direct"], 1)

    def test_merged_region(self):
        rows, dip = toy(False)
        dip["lines"] = [dict(dip["lines"][0], rows=[0, 1], role="cancelled")]
        c = page(rows, dip)["layout"]
        self.assertEqual(c["struck_all_cancelled_there_direct"], 1)
        self.assertEqual(c["not_struck_cancelled_there_direct"], 1)
        self.assertEqual(c["extended"], 0)


class Host(unittest.TestCase):
    def test_public_totals(self):
        d = bounds()
        self.assertEqual(d["all"]["max_indirect_cancellations"], 118)
        self.assertEqual(d["alice_61"]["shifted"], 426)
        self.assertEqual(d["outside_all_repeats"]["pages"], 54)
        self.assertIn(
            host63.EXCHANGE,
            (ROOT / "annotations/ms1934/exchange/README.md").read_text(),
        )

    def test_population_and_rotations(self):
        pages = {}
        rows, dip = toy(False)
        for pos, key in enumerate(host63.KEYS, 1):
            chain = deepcopy(rows)
            rows["page"] = dip["page"] = chain["page"] = key
            if pos in (24, 42):
                chain["layers"] = ["first"]
            chain["lines"][0]["first"] = "anders"
            pages[key] = host63.join(rows, dip, chain)
        out = host63.summarize(pages)
        for name, pages_n, full in (
            ("all_63", 63, 61),
            ("alice_61", 61, 61),
            ("outside_repeats_53", 53, 53),
        ):
            c = out[name]
            self.assertEqual(c["layout"]["rows"], 2 * pages_n)
            self.assertEqual(c["comparison"]["changed_first_words"], pages_n)
            self.assertEqual(c["original"]["components"], 2 * pages_n)
            self.assertEqual(c["optical_all_positions"]["components"], 2 * pages_n)
            self.assertEqual(c["visible:first"]["components"], 2 * full)
            self.assertGreater(
                c["visible:text_pass"]["matched"], c["visible:first"]["matched"]
            )
            self.assertEqual(c["pages"]["full"], full)
        self.assertEqual(
            out["all_63"]["visible:first"], out["alice_61"]["visible:first"]
        )
        pages.pop("B002")
        with self.assertRaises(ValueError):
            host63.summarize(pages)

    def test_digest_and_manifest(self):
        import exchange as writer

        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "rows").mkdir()
            index = {"schema": "gb1-rows-v1", "pages": []}
            for pos, key in enumerate(host63.KEYS, 1):
                layers = ["first"] if pos in (24, 42) else list(worker.LAYERS)
                item = {"page": key, "layers": layers, "rows": 1}
                index["pages"].append(item)
                writer.dump(
                    dict(**item, lines=[{}], schema=index["schema"]),
                    folder / "rows" / (key + ".json"),
                )
            writer.dump(index, folder / "INDEX.json")
            # Close each synthetic file immediately while testing the original manifest format.
            with patch.object(
                writer, "sha", lambda path: sha256(Path(path).read_bytes()).hexdigest()
            ):
                n, digest = writer.sums(tmp)
            self.assertEqual(n, 64)
            with self.assertRaises(ValueError):
                host63.exchange(folder)
            with patch.object(host63, "EXCHANGE", digest):
                self.assertEqual(len(host63.exchange(folder)), 63)
                (folder / "rows/B002.json").write_bytes(b"{}")
                with self.assertRaises(ValueError):
                    host63.exchange(folder)

    def test_first_only_and_wrong_coordinates(self):
        rows, dip = toy()
        result = host63.join(rows, dip)
        self.assertEqual(set(result), {"groups", "original"})
        chain = deepcopy(rows)
        chain["lines"][0]["bbox"][0] += 1
        with self.assertRaises(ValueError):
            host63.join(rows, dip, chain)


if __name__ == "__main__":
    unittest.main()
