import unittest

from sign_preference import preference


def result(tokens):
    top = [{"token": k, "logprob": v} for k, v in tokens]
    return {"choices": [dict(finish_reason="length", message={"content": "1"},
                             logprobs={"content": [dict(token="1", top_logprobs=top)]})]}


class TestDigit(unittest.TestCase):
    def test_digits(self):
        scored = preference(result([("1", -0.5), ("x", -1.5), ("0", -2.0)]))
        self.assertEqual(scored, dict(preference=1.5, censored=False))
        bounded = preference(result([("1", -0.5), ("x", -1.5)]))
        self.assertEqual(bounded, dict(preference=1, censored=True))
        with self.assertRaises(ValueError):
            preference(result([("x", -0.5)]))


class TestCalibration(unittest.TestCase):
    def test_support(self):
        import numpy as np
        from sign_score import decisions
        matrix = np.array([[True, False, False], [False, True, True], [False, False, True]])
        results = decisions(matrix)
        self.assertEqual(results["present"], {"correct": 1, "wrong": 1, "neither": 1, "competing": 0})
        self.assertEqual(results["absent"], {"correct": 0, "wrong": 1, "neither": 1, "competing": 1})

    def test_equal_negative_scores_never_pass(self):
        import numpy as np
        from sign_score import evaluate
        def data(groups, size):
            return np.array([(i, j, j != 0, j == 0, j == 0, 1 if j == 0 else 0)
                             for i in range(groups) for _ in range(size) for j in range(size)], dtype=float)
        results = evaluate(data(128, 2), data(48, 3))
        qwen = results["qwen"]
        self.assertTrue(qwen["qualified"])
        self.assertEqual(qwen["present"]["correct"], 144)
        self.assertEqual(qwen["calibration_false"], 0)
        self.assertEqual(qwen["absent"]["neither"], 144)

    def test_feature_scales(self):
        from PIL import Image
        from sign_score import HOG, describe
        if HOG is None:
            self.skipTest("HOGDescriptor unavailable. See confidence-plan.md.")
        im = Image.new("L", (48, 96), 0)
        im.paste(255, (12, 12, 24, 76))
        w, pixels, hog = describe(im)
        self.assertEqual((w, len(pixels), len(hog)), (48, 1024, 756))
        self.assertAlmostEqual(pixels @ pixels, 1)
        self.assertAlmostEqual(hog @ hog, 1)
