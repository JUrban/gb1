import tempfile
from pathlib import Path
import unittest

from audit import audit, tally
from reproduce import submission


class Audit(unittest.TestCase):
    def test_incomplete(self):
        with tempfile.TemporaryDirectory() as d:
            result = audit(*submission(Path(d),"s3"))["ordinary"]
        self.assertEqual(result["answer_mended"],1)
        self.assertEqual(result["answer_unanswered"],1)
        self.assertEqual(result["extra_rows"],1)
        self.assertEqual(result["joint_unanswered_unlisted"],1)
        self.assertEqual(result["joint_mended_yes"],1)

    def test_missing_and_duplicate(self):
        self.assertEqual(tally(["a"],None,None)["joint_not_submitted_not_submitted"],1)
        self.assertEqual(tally(["a","a"],[],[])["answer_duplicate_original"],2)
        row = ["a","corrected","why","no","-"]
        self.assertEqual(tally(["a"],[row,row],[])["answer_multiple"],1)
        self.assertEqual(tally(["a"],[row[:3]],[])["answer_review"],1)

    def test_old_and_new(self):
        marks = ["a","b"]
        m = [["a","struck","why","no","-"],["b","kept","why","yes","-"]]
        steps = [["b","yes","x","no: exception"],["c","yes","y","no"],["d","yes","z","not decided"]]
        q = tally(marks,m,steps)
        self.assertEqual(q["joint_struck_unlisted"],1)
        self.assertEqual(q["joint_kept_no"],1)
        self.assertEqual(q["second_no_elsewhere"],1)
