import unittest

from local_proof import accept, schema


class LocalProof(unittest.TestCase):
    def setUp(self):
        self.data = dict(passages=[dict(position="TARGET",page=8,rows={"01":"","02":"abc"})])
        self.obj = dict(row="01",prediction="ist",kind="math",constraint="test",
                        expect="dot",against="soft\u00adhyphen")

    def test_distinct(self):
        reply = dict(page=8,rows=[self.obj])
        self.assertEqual(list(accept("forecast",8,self.data,None,reply)),["01"])
        self.assertRaises(ValueError,accept,"forecast",8,self.data,None,dict(page=8,rows=[self.obj]*2))
        self.assertRaises(ValueError,accept,"forecast",8,self.data,None,dict(page=8,rows=[dict(self.obj,row="05")]))
        self.assertEqual(schema(8,["01","02"],False)["properties"]["rows"]["maxItems"],2)

    def test_retention_even_on_empty_optical_line(self):
        data = dict(self.data,forecast={"01":self.obj})
        reply = dict(page=8,rows={"01":dict(decision="open",final="ist",seen="gap",conjecture="ist")})
        result = accept("proof",8,data,None,reply)
        self.assertEqual(result["01"]["final"],"")
        self.assertEqual(result["01"]["conjecture"],"ist")
        self.assertRaises(ValueError,accept,"proof",8,data,None,dict(page=8,rows={}))
