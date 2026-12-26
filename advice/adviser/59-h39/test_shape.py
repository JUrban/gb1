import unittest

import numpy as np

from shape import comparison, distances, key, means


class Shape(unittest.TestCase):
    def test_strata(self):
        self.assertEqual(key("abcd","abce"),key("zzze","zzzd"))
        self.assertNotEqual(key("abcd","abce"),key("xyzd","xyzf"))
        self.assertNotEqual(key("abcd","abce"),key("zzzzd","zzzze"))
        self.assertEqual(key("abcde","abcd"),(4,("","e")))

    def test_weight_pages_before_examples(self):
        a,b = np.array([[0.],[1.]]),np.array([[2.],[1.]])
        x = distances({1:[a],2:[b,b,b],3:[a]},{1:[a]})
        self.assertEqual(set(x),{(2,1),(3,1)})
        np.testing.assert_array_equal(means({"t":x})["t"],[2,0,2])
        np.testing.assert_array_equal(means({"t":x},2)["t"],[0,0,0])
        self.assertEqual(means({"t":x},1),{})

    def test_ties_overlaps_and_direction(self):
        u,v,w = ("a","b"),("c","d"),("c","e")
        groups = {(1,("a","b")):[[(u,"apart"),(w,"apart")],[(v,"one_drops")]]}
        mu = {u:np.array([3,5,-2]),v:np.array([2,4,-2]),w:np.array([0,0,0])}
        report = comparison(groups,mu)
        self.assertEqual(report["comparisons"],1)
        self.assertEqual(report["primary"],dict(right=1.,left=1.,difference=.5))
        self.assertIsNone(comparison(groups,mu,True))
