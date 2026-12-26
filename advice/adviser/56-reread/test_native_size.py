from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

import native_size as n


class Native(unittest.TestCase):
    def test_exact_images(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td).resolve()
            d = root/"rows/p008"
            d.mkdir(parents=True)
            sizes = [(1710,320),(634,99)]
            targets = []
            images,full = [],[]
            for i,size in enumerate(sizes,1):
                file = d/f"r{i:02d}.jpg"
                Image.new("RGB",size,"white").save(file,quality=95)
                full.append(file.read_bytes())
                targets.append(SimpleNamespace(key=f"{i:02d}"))
                images.append(n.look._jpeg(n.look._thumbnail(file,n.look.ROW_SIZE)))
            req = dict(images=images+[b"bank"],system="guide",prompt="wording")
            versions,areas = n.views(root,8,targets,req)
            self.assertIs(versions["repeat"],req)
            self.assertEqual(versions["native"],dict(req,images=full+[b"bank"]))
            self.assertEqual(versions["guided"],dict(versions["native"],system="guide\n\n"+n.GUIDE))
            summary = n.area_summary(areas)
            self.assertEqual((summary["reduced"],summary["minimum_pct"]),(1,25.0))
            with self.assertRaises(ValueError):
                n.views(root,8,targets,dict(req,images=images[::-1]))

    def test_no_inference(self):
        client = n.Sizing()
        with patch.object(n.Client,"request") as http:
            with self.assertRaises(ValueError):
                client.request("/v1/chat/completions")
            http.assert_not_called()

    def test_receipt_before_image(self):
        with tempfile.TemporaryDirectory() as td,patch.object(n,"ink") as original:
            root = Path(td)
            with self.assertRaises((ValueError,FileNotFoundError)):
                list(n.panel(root,root,root))
            original.assert_not_called()
