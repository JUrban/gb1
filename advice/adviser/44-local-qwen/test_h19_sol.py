from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from h19_packet import FOLDERS, IDS, scope
from h19_sol import export, parse


class Reader(TestCase):
    def test_format(self):
        item = "001\tA\t75\t\tshort loop"
        self.assertEqual(parse([item]), {"001": ("A", "75", "short loop")})
        for bad in [item+"\textra", item[1:], item.replace("75", "110"), item[:-10], item.replace("A", "Z")]:
            with self.assertRaises(ValueError):
                parse([bad])
        with self.assertRaises(ValueError):
            parse([item, item])

    def test_output(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            table = {k: {i: ("same", "62", "similar strokes") for i in IDS} for k in FOLDERS}
            self.assertEqual(export(table, root), export(table, root))
            table[FOLDERS[0]]["01"] = ("lost", "10", "missing")
            with self.assertRaises(ValueError):
                export(table, root)

    def test_scope(self):
        entry = dict(places=66, gallery_crops=5, gallery_source_prefixes={"Hs973-212": 5},
                     target_pages=[1, 2], gallery_pages=[40], folds={"1": [2], "2": [1]},
                     targets_on_test_pages=0, gallery_crops_from_the_target_own_page=0,
                     gallery_crops_on_dev_pages_30_53_89_118=[], gallery_crops_on_test_pages=[])
        scope(dict(set_a=entry, set_c=entry))
        for bad in (dict(gallery_pages=[25]), dict(gallery_crops_from_the_target_own_page=1),
                    dict(target_pages=[1, 64]), dict(gallery_crops_on_test_pages=[1])):
            with self.assertRaises(ValueError):
                scope(dict(set_a=entry, set_c=dict(entry, **bad)))
