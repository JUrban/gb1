from pathlib import Path
import unittest

from evidence_score import wire_order


class Orders(unittest.TestCase):
    def test_wire_order_versus_request(self):
        plan = dict(records=[dict(pins={"evidence":["a","b"]},page=8,rows=["01"])])
        data = {"a":(dict(pins=["a","b"],response="hash",retry=True,status="read"),"decision"),
                "b":(dict(sha256="b",answer=dict(page=8,rows={"01":dict(final="a",checks=[])})),"hash")}
        read = lambda path:data[path.stem]
        answers = {8:{"01":dict(checks=[],final="a")}}
        args = read,Path("dir"),plan,"evidence",answers
        self.assertEqual(wire_order(*args),dict(read=1,rows=1,checks_first=0))
        data["b"][0]["answer"]["rows"]["01"] = dict(checks=[],final="a")
        self.assertEqual(wire_order(*args),dict(read=1,rows=1,checks_first=1))
        data["a"][0]["response"] = "else"
        self.assertRaises(ValueError,wire_order,*args)
