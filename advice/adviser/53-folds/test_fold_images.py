import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

from fold_images import check_ids, images, stage_page, targets


class DetectorImages(unittest.TestCase):
    def test_lists(self):
        self.assertEqual(list(map(len, map(targets,(3,4)))), [24,14])
        self.assertFalse(set(targets(3)) & set(targets(4)))
        with self.assertRaises(ValueError):
            targets(2)

    def test_exclude_before_open(self):
        for p, allow in [(25,[25]), (3,[3,25]), (3,[4])]:
            with self.assertRaisesRegex(ValueError,"Unexpected page"):
                stage_page(None,None,p,allow)

    def test_projection(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            src = root/"data/lines/p011"
            src.mkdir(parents=True)
            dest = root/"blind"
            dest.mkdir()
            info = dict(page=11,lines=[dict(line=0,w=48,text="secret",tokens=["secret"])])
            src.with_suffix(".json").write_text(json.dumps(info))
            img = src/"l00.png"
            Image.new("L",(48,96),0).save(img)
            item = stage_page(root,dest,11,[11])
            self.assertNotIn("secret",json.dumps(item))
            line, = images(dest,item)
            self.assertEqual(set(line), {"line","w","img"})
            item["lines"][0]["text"] = "stray"
            with self.assertRaises(ValueError):
                images(dest,item)
            del item["lines"][0]["text"]
            Image.new("L",(48,96),255).save(line["img"])
            with self.assertRaises(ValueError):
                images(dest,item)
            Image.new("L",(48,97),0).save(line["img"])
            with self.assertRaisesRegex(ValueError,"geometry"):
                images(dest,item)

    def test_bad_rows(self):
        for bad in ([],[1],[False],[0,2],[0,0]):
            with self.assertRaises(ValueError):
                check_ids([dict(line=i) for i in bad])
