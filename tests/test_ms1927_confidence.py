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


def _score():
    spec2 = importlib.util.spec_from_file_location("score1927", f"{ROOT}/scripts/score1927.py")
    sc = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(sc)
    return sc


def test_without_a_cut_the_pieces_measure_is_the_one_window_measure():
    sc, rng = _score(), random.Random(5)
    for _ in range(60):
        ref = [rng.choice("abcdefg") for _ in range(rng.randint(1, 12))]
        hyp = [rng.choice("abcdefg") for _ in range(rng.randint(0, 25))]
        e, cut = sc.pieces(ref, hyp, 0)
        assert e == sc.infix(ref, hyp)[0] and len(cut) == 1 and cut[0][:2] == (0, len(ref)) and cut[0][4] == e
        last = e
        for k in (1, 2, 3):                                     # a cut more never costs, and the pieces add up
            ek, ck = sc.pieces(ref, hyp, k, gap=4)
            assert ek <= last and sum(p[4] for p in ck) == ek and len(ck) <= k + 1
            assert [p[0] for p in ck] == [0] + [p[1] for p in ck[:-1]] and ck[-1][1] == len(ref)      # the pieces tile the block
            assert all(b[2] - a[3] >= 4 for a, b in zip(ck, ck[1:]))                                 # and skip `gap` words or more
            last = ek


def test_a_block_of_two_passages_is_found_as_two_pieces():
    sc = _score()
    one, two = "a b c d e f g h".split(), "p q r s t u v w".split()
    between = [f"x{i}" for i in range(40)]                      # rows the editors left out
    hyp = ["lead"] * 3 + one + between + two + ["tail"] * 2
    assert sc.infix(one + two, hyp)[0] == 8                      # the one window gives up a passage
    e, cut = sc.pieces(one + two, hyp, 1)
    assert e == 0 and [(p[0], p[1]) for p in cut] == [(0, 8), (8, 16)]
    assert hyp[cut[0][2]:cut[0][3]] == one and hyp[cut[1][2]:cut[1][3]] == two


def test_a_short_stretch_inside_a_passage_cannot_be_skipped():
    sc = _score()
    ref = "a b c d e f g h i j k l".split()
    struck = ["s1", "s2", "s3", "s4", "s5"]                     # struck text that the reading kept
    hyp = ref[:6] + struck + ref[6:]
    assert sc.infix(ref, hyp)[0] == 5
    assert sc.pieces(ref, hyp, 2, gap=15)[0] == 5               # still charged
    assert sc.pieces(ref, hyp, 2, gap=5)[0] == 0                # only a gap as small as the stretch frees it


def test_judging_by_pieces_judges_no_word_between_them():
    sc = _score()
    one, two = "a b c d e f g h".split(), "p q r s t u v w".split()
    hyp = one[:3] + ["WRONG"] + one[4:] + [f"x{i}" for i in range(30)] + two
    e, cut = sc.pieces(one + two, hyp, 1)
    judged = []
    for i0, i1, j0, j1, _ in cut:
        pe, s, t, verdict, missing = cf.path_of((one + two)[i0:i1], hyp[j0:j1])
        judged += verdict
    assert e == 1 and len(judged) == 16 and sum(judged) == 15
