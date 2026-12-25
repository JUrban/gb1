"""Judging the words of a reading against a block reference, and the two-number fit (scripts/ms1927/confidence.py)."""
import importlib.util, math, os, random

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
spec = importlib.util.spec_from_file_location("confidence27", f"{ROOT}/scripts/ms1927/confidence.py")
cf = importlib.util.module_from_spec(spec); spec.loader.exec_module(cf)


def test_words_outside_the_window_are_not_judged():
    ref = "b c d".split()
    hyp = "x y b c d z".split()
    e, s, t, verdict, missing = cf.path_of(ref, hyp)
    assert (e, s, t, verdict, missing) == (0, 2, 5, [True, True, True], 0)


def test_substituted_and_extra_words_are_wrong_and_missing_words_are_counted():
    ref = "a b c d e f".split()
    hyp = "a b q d extra e".split()            # c read as q, one extra word, f missing at the end
    e, s, t, verdict, missing = cf.path_of(ref, hyp)
    assert e == 3 and missing == 1
    assert verdict == [True, True, False, True, False, True]
    assert len(verdict) == t - s
    assert verdict[2] is not cf.EXTRA and verdict[4] is cf.EXTRA      # q stands for c; "extra" stands for nothing


def test_errors_equal_the_score_of_the_infix_measure():
    spec2 = importlib.util.spec_from_file_location("score1927", f"{ROOT}/scripts/score1927.py")
    sc = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(sc)
    rng = random.Random(3)
    for _ in range(40):
        ref = [rng.choice("abcdefg") for _ in range(rng.randint(1, 12))]
        hyp = [rng.choice("abcdefg") for _ in range(rng.randint(0, 20))]
        e, s, t, verdict, missing = cf.path_of(ref, hyp)
        assert e == sc.infix(ref, hyp)[0]
        assert e == sum(1 for v in verdict if not v) + missing      # every error is a wrong word or a missing one
        assert sum(verdict) + sum(1 for v in verdict if not v) == t - s


def test_fit_recovers_a_known_distortion():
    rng = random.Random(1)
    pairs = []
    for _ in range(6000):
        p = rng.uniform(0.05, 0.99)
        true = 1 / (1 + math.exp(-(0.6 * math.log(p / (1 - p)) - 0.4)))      # the marks are too confident
        pairs.append((p, rng.random() < true))
    a, b = cf.fit_platt(pairs)
    assert abs(a - 0.6) < 0.08 and abs(b + 0.4) < 0.1
    after = [(cf.remap(p, (a, b)), v) for p, v in pairs]
    gap = sum(p for p, _ in after) / len(after) - sum(v for _, v in after) / len(after)
    assert abs(gap) < 0.01


def test_classes():
    assert [cf.cls_of(p) for p in (0.95, 0.9, 0.6, 0.59, 0.3, 0.1)] == ["H", "H", "M", "L", "L", "U"]
