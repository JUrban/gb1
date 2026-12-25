"""Public metadata only."""
from unittest import TestCase

from addendum import audit, public


class Published(TestCase):
    def test_release(self):
        params = public()
        d = audit(**params)
        self.assertEqual((d["original_files"], d["same_list_names"], d["addendum_files"]), (131, 61, 82))

    def test_changing_metadata(self):
        params = public()
        for key in ("manifest", "original", "prov"):
            with self.assertRaises(ValueError):
                audit(**{**params, key: params[key]+b" "})
        params["current"]["stages"][-1]["model"] = "other"
        with self.assertRaises(ValueError):
            audit(**params)
