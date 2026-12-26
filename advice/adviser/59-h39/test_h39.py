from pathlib import Path
import tempfile
import unittest

from PIL import Image,ImageDraw

from items import Item, MARK, hide, image_bytes, pictures, ending, encode
from judge import ask, pair, request, validate


def sample(uid="i0001",text="Mit "+MARK+" Beispielen."):
    page = Image.new("L",(1500,354),255)
    draw = ImageDraw.Draw(page)
    draw.rectangle((0,106,430,353),fill=0)
    draw.rectangle((490,120,520,180),fill=63)
    draw.rectangle((490,240,520,306),fill=121)
    raw = image_bytes(Image.new("L",(1500,90),255))
    return Item(uid,("dem","den"),text,(raw,),image_bytes(page))


def reply(v):
    return dict(choice=v,certainty=70,evidence="a",alternative="b",test="c")


class Synthetic(unittest.TestCase):
    def test_mask(self):
        a,b = sample(text=MARK+" auf Papier"),sample("i0002","Zeichen auf "+MARK)
        self.assertEqual(hide([a,b]),{"i0001":"[HERE] auf [...]","i0002":"[...] auf [HERE]"})
        c = sample("i0002","Zeichen zu "+MARK)
        self.assertEqual(hide([a,c]),dict.fromkeys(["i0001","i0002"]))
        self.assertTrue(ending("seiten","seite"))
        self.assertFalse(ending("ist","sind"))

    def test_label_cutting_pair(self):
        it = sample()
        for flip in (0,1):
            order = it.order(flip)
            req = request(it,"Mit [HERE] Beispielen.","ink",flip)
            im = pictures(req["images"][0])
            self.assertEqual(im.getpixel((0,115)),255)
            self.assertEqual(im.getpixel((511,134)),(63,121)[order[0]])
            self.assertEqual(im.getpixel((511,258)),(63,121)[order[1]])
            self.assertIn('"X":"'+it.pair[order[0]]+'"',req["prompt"])
            self.assertNotIn(it.uid,req["prompt"])
            self.assertEqual(request(it,"[HERE]","german",flip)["images"],[])

    def test_reversal(self):
        it = sample()
        self.assertEqual(pair(it,[reply("X"),reply("X")]),"unstable")
        self.assertEqual(pair(it,[reply("X"),reply("Y")]),"AB"[it.order(0)[0]])
        self.assertEqual(pair(it,[reply("unclear")]*2),"unclear")
        self.assertEqual(pair(it,[reply("neither"),None]),"missing")
        self.assertFalse(validate(reply("A")))
        self.assertFalse(validate(dict(reply("X"),certainty=True)))

    def test_offline(self):
        class Fake:
            model = "test"
            def request(self,route,body):
                return {"choices":[dict(finish_reason="stop",message={"content":encode(reply("Y")).decode()})]}
        with tempfile.TemporaryDirectory() as d:
            f = Fake()
            x = ask(f,Path(d),b"first",False)
            f.request = None
            self.assertEqual(x,ask(f,Path(d),b"first",True))
            with self.assertRaises(FileNotFoundError):
                ask(f,Path(d),b"second",True)


if __name__=="__main__":
    unittest.main()
