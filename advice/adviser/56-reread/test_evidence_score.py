from pathlib import Path
import unittest

from evidence_score import wire_order
from order_fallback import group


class Orders(unittest.TestCase):
    def test_scored_fallback_requires_the_strict_reading(self):
        samples = {"repeat":{7:{"01":{}}}, "evidence":{7:{}}}
        sizes = {(7,"01"):"unreduced"}
        values = dict(repeat="b", strict="a", evidence="a")
        self.assertEqual(group(samples,sizes,7,"01",values),"fallback")
        values["evidence"] = "b"
        self.assertRaises(ValueError,group,samples,sizes,7,"01",values)
        samples["evidence"][7]["01"] = {}
        self.assertEqual(group(samples,sizes,7,"01",values),"both")
        self.assertRaises(ValueError,group,samples,sizes,7,"02",values)
        values.update(repeat="a", evidence="a")
        self.assertEqual(group(samples,sizes,7,"02",values),"no_request")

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
