"""Bind a fabricated page to both real reader schemas and test physical identities."""
from dataclasses import replace
from hashlib import sha256
import json
import struct
import unittest

from paired_adapter import Bindings, page_counts


def encoded(value):
    return json.dumps(value, ensure_ascii=False).encode()


def digest(raw):
    return sha256(raw).hexdigest()


class Adapter(unittest.TestCase):
    def setUp(self):
        self.image = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"+struct.pack(">II", 300, 240)
        b = [0, 0, 300, 80]
        self.geometry = [dict(line=0, bbox=b), dict(line=2, bbox=[1, 80, 298, 140])]
        self.optical = dict(page="B001", lines=[dict(line=0, lm_text="Foo ¤"),
                                                   dict(line=2, lm_text="")])
        self.strict = dict(page="B001", layer="strict", parent=digest(encoded(self.optical)), lines=[
            dict(line=0, status="read", text="Bar ¤"), dict(line=2, status="context", text="")])
        self.diplomatic = dict(page="B001", image_sha256=digest(self.image),
            geometry_sha256=digest(encoded(self.geometry)), image_size=[300, 240],
            stage="diplomatic", model="gpt-6.3-astra", pipeline="astra-independent-v1", lines=[
                dict(id=1, rows=[0], role="text", bbox=b, confidence="high", text="Bar $x$",
                     note="secret", conjecture="Foo"),
                dict(id=2, rows=[2], role="discard", bbox=[2, 79, 300, 140], confidence="low", text="Foo"),
                dict(id=3, rows=[], role="margin", bbox=[0, 7, 3, 73], confidence="low", text="secret")])

    def blobs(self):
        return dict(image=self.image, geometry=encoded(self.geometry), optical=encoded(self.optical),
                    strict=encoded(self.strict), diplomatic=encoded(self.diplomatic))

    def test_cells(self):
        results = self.run_page()
        self.assertEqual(results["layout"]["rows"], 2)
        self.assertEqual(results["all"]["eligible"], 1)
        self.assertEqual(results["all"]["strict_exact"], 1)
        self.assertEqual(results["all"]["first_exact"], 0)
        self.assertEqual(results["all"]["closer"], 1)
        self.assertEqual(results["all"]["exclude_nontext"], 1)
        self.assertEqual(results["supplemental"]["nonblank_margin"], 1)
        self.assertNotIn("secret", json.dumps(results))
        self.diplomatic["lines"][0].update(note="other", conjecture="Bar")
        self.assertEqual(results, self.run_page())

    def run_page(self, **overrides):
        raw = self.blobs()
        pins = Bindings(rows=2, **{k: digest(v) for k, v in raw.items()})
        return page_counts("B001", replace(pins, **overrides), **raw)

    def test_explicit_roles_before_reading_text(self):
        first = self.diplomatic["lines"][0]
        for role in ("background", "mark", "archive"):
            first.update(role=role)
            counts = self.run_page()["all"]
            self.assertEqual((counts["exclude_nontext"], counts.get("eligible", 0)), (2, 0))
        for role in ("annotation", "aside", "reference", "marginal"):
            first.update(role=role)
            self.assertEqual(self.run_page()["all"]["eligible"], 1)

    def test_marked_roles_keep_formula_counts_and_exclude_once(self):
        for flag, roles, wrapped in (("addition", ["insertion", "addition"], "⟨$x$⟩"),
                                     ("cancellation", ["cancel", "cancelled", "cancellation"], "⟦$x$⟧")):
            for role in roles:
                for text in ("$x$", wrapped):
                    self.diplomatic["lines"][0].update(role=role, text=text)
                    c = self.run_page()["all"]
                    self.assertEqual((c["exclude_"+flag], c["excluded"], c["diplomatic_marks"]), (1, 2, 1))

    def test_receipt_mismatch(self):
        for k in self.blobs():
            with self.assertRaisesRegex(ValueError, "changed page input"):
                self.run_page(**{k: "0"*64})
        with self.assertRaises(ValueError):
            self.run_page(rows=3)

    def test_fresh_hash_wrong_identity(self):
        for item, name, wrong in [
            (self.diplomatic, "page", "A001"), (self.diplomatic, "stage", "contextual"),
            (self.diplomatic, "model", "other"), (self.diplomatic, "pipeline", "unknown"),
            (self.diplomatic, "image_sha256", "0"*64), (self.diplomatic, "geometry_sha256", "1"*64),
            (self.diplomatic, "image_size", [240, 300]), (self.strict, "layer", "best"),
            (self.strict, "parent", "2"*64), (self.strict, "page", "B002"),
            (self.strict["lines"][0], "line", False), (self.strict["lines"][0], "status", "invalid"),
            (self.diplomatic["lines"][0], "id", True), (self.diplomatic["lines"][0], "rows", [1]),
            (self.diplomatic["lines"][0], "role", "novel"), (self.diplomatic["lines"][0], "bbox", [0,0,301,80]),
            (self.strict, "lines", self.strict["lines"][::-1]), (self.strict, "lines", self.strict["lines"][:1]),
        ]:
            with self.subTest(field=name), self.assertRaises(ValueError):
                old = item[name]
                item[name] = wrong
                try:
                    self.run_page()
                finally:
                    item[name] = old

    def test_duplicate_keys(self):
        raw = self.blobs()
        raw["strict"] = b'{"page":"B001",'+raw["strict"][1:]
        pins = Bindings(rows=2, **{k: digest(v) for k, v in raw.items()})
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            page_counts("B001", pins, **raw)
