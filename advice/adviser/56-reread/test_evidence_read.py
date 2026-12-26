from types import SimpleNamespace
import unittest

import evidence_read as m


class Evidence(unittest.TestCase):
    def setUp(self):
        rows = [SimpleNamespace(key="00"),SimpleNamespace(key="01")]
        self.req = dict(prompt="same",tag="test",system="unchanged",images=[b"\xff\xd8\xffx"],
                        schema=m.look._schema(1,rows),max_tokens=512)

    def test_change_only_emission_order(self):
        client = m.Client(replay=True)
        changed = m.transpose(self.req)
        self.assertIs(changed["images"],self.req["images"])
        self.assertNotEqual(m.identity(client,changed),m.identity(client,self.req))
        for req,keys in ((changed,["checks","final"]),(self.req,["final","checks"])):
            for row in req["schema"]["properties"]["rows"]["properties"].values():
                self.assertEqual(list(row["properties"]),keys)
                self.assertEqual(row["required"],keys)
        self.assertRaises(ValueError,m.transpose,changed)
        for req in (changed,self.req):
            for row in req["schema"]["properties"]["rows"]["properties"].values():
                row["required"].sort()
        self.assertEqual(changed,self.req)

    def test_reject_misordered_required(self):
        self.req["schema"]["properties"]["rows"]["properties"]["00"]["required"].reverse()
        self.assertRaises(ValueError,m.transpose,self.req)
