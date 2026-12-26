from unittest import TestCase
from h25_read import targets
from h25_inputs import same_prompt


class Substitution(TestCase):
    def test_only_query_changes(self):
        base = dict(images=["gallery", "query"], prompt="text", tag="a")
        same_prompt(base, dict(base, tag="b"), new_target=False)
        same_prompt(base, dict(base, images=["gallery","new"]), new_target=True)
        for alt in (base, dict(base, images=["new","query"]), dict(base, prompt="leak"),
                    dict(base, images=["gallery"]), dict(base, extra=True)):
            with self.assertRaises(ValueError):
                same_prompt(base, alt, new_target=True)

    def test_skip_reused(self):
        jobs = [(f"{arm}/{o}/001", dict(images=[1,2]))
                for arm in ("target","gallery") for o in ("forward","reverse")]
        self.assertEqual(targets(jobs, 1), jobs[:2])
        for bad in (jobs[1:], jobs+jobs, [jobs[0], jobs[0]]):
            with self.assertRaises(ValueError):
                targets(bad, 1)
