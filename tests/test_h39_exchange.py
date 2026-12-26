"""scripts/h39_exchange_score.py: the counts of another reader's votes against a private scoring table (made-up items)."""
import collections, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "scripts")]
import h39_exchange_score as HX  # noqa: E402

E = "same stem, other ending"
KEY = collections.OrderedDict([
    ("i1", dict(packet="d1", draft="A", h39="A", kind=E)),               # the referee with the draft
    ("i2", dict(packet="d1", draft="A", h39="B", kind=E)),               # the referee with the chain
    ("i3", dict(packet="d1", draft="B", h39="cannot tell", kind=E)),     # the referee without a side
    ("i4", dict(packet="d2", draft="B", h39="B", kind="similar spelling")),
    ("i5", dict(packet="d2", draft="A", h39="neither", kind="different words")),
])


def test_towards_names_the_draft_the_chain_or_no_side():
    assert HX.towards("A", KEY["i1"]) == "draft" and HX.towards("B", KEY["i1"]) == "chain"
    assert HX.towards("other", KEY["i1"]) == "no side" and HX.towards("cannot tell", KEY["i3"]) == "no side"


def test_score_counts_sides_agreement_and_the_paired_check_by_subset():
    votes = dict(i1="B", i2="A", i3="B", i4="other", i5="A")
    subs = HX.subsets_of(KEY, alone=dict(i1=True, i2=False, i3=False, i4=True, i5=True), groups=dict(i1="first", i2="apart"))
    assert {n: len(v) for n, v in subs.items()} == {"all": 5, "endings": 3, "others": 2, "alone on its row": 3, "shares a row": 2, "group apart": 1, "group first": 1}
    r = HX.score(KEY, votes, subs); a = r["all"]
    assert a["items"] == 5 and a["vote: a side"] == 4 and a["vote: other"] == 1
    assert a["towards: draft"] == 3 and a["towards: chain"] == 1 and a["towards: no side"] == 1      # i2, i3, i5 | i1 | i4
    assert a["both chose a side"] == 2 and a["both chose a side: the same side"] == 0               # i1, i2: opposite both times
    assert a["draft chosen here, not by the H39 referee (gain)"] == 3                              # i2, i3, i5
    assert a["draft chosen by the H39 referee, not here (loss)"] == 2 and a["draft chosen by both"] == 0   # i1, i4
    assert a["both chose a side: gain"] == 1 and a["both chose a side: loss"] == 1
    assert a["where the H39 referee chose no side: draft"] == 2
    e = r["endings"]; assert e["items"] == 3 and e["towards: draft"] == 2 and r["others"]["vote: other"] == 1
    assert HX.referee_by_subset(KEY, subs)["all"] == {"chain": 1, "draft": 2, "no side": 2}


def test_witnesses_pair_and_group_counts():
    import h39_witnesses as HW
    v = dict(i1="A", i2="A", i3="B", i4="other", i5="A"); w = dict(i1="A", i2="B", i3="B", i4="B", i5="unclear"); items = list(KEY)
    assert HW.tally(KEY, v, items) == {"draft": 4, "chain": 0, "no side": 1}              # i1, i2, i3, i5 with the draft
    p = HW.pair(KEY, v, w, items); assert p["both chose a side"] == 3 and p["the same side"] == 2 and p["the same side: draft"] == 2
    g = HW.of_one_mind(KEY, dict(v=v, w=w), ["v", "w"], items)
    assert g == {"all for the draft's word": 2, "sides chosen by all, not the same": 1, "some without a side, the others of one mind": 2}


def test_a_spelling_on_the_row_is_not_yet_the_word_at_the_place():
    # the adviser's notes 59-h39/occurrence and 71-layout: forced position, elsewhere on the row, unresolved; ties
    import h39_upstream as U
    lines = [dict(lm_text="die dinge sind den dingen gleich"), dict(lm_text="etwas ganz anderes hier"), dict(lm_text="die dinge sind den dingen gleich")]
    item = dict(A="dinge", B="dingen", row="die ⟦?⟧ sind den dingen gleich")
    assert U.position(item, lines, 0) == {"A": "at the place", "B": "elsewhere on the row"}        # both spellings are on the row; the place has A
    item2 = dict(A="menge", B="dingen", row="die ⟦?⟧ sind den dingen gleich")
    assert U.position(item2, lines, 0) == {"A": "not on the row", "B": "elsewhere on the row"}      # the place has neither word
    assert U.position(dict(A="x", B="y", row="⟦?⟧ ganz ohne halt"), [dict(lm_text="")], 0) is None   # nothing to pair the place with
    assert U.tied(item["row"], lines, 0) and not U.tied(item["row"], lines[:2], 0)
    assert U.link("a b c".split(), "a x c".split(), 1) == 1 and U.link("a b c".split(), "a c".split(), 1) is None


def test_a_place_that_depends_on_an_alignment_tie_is_not_resolved():
    # the adviser's example (59-h39/paths.md): a blank with the words ab and cd against the decoded "ef ab"
    import h39_upstream as U
    lines = [dict(lm_text="ef ab")]; item = dict(A="ab", B="cd", row="⟦?⟧")
    assert U.options(["ab"], ["ef", "ab"], 0) == {1} and U.options(["cd"], ["ef", "ab"], 0) == {0, 1}
    assert U.position_all(item, lines, 0) is None                       # with cd the place pairs as cheaply with ef
    assert U.position_all(dict(A="dinge", B="dingen", row="die ⟦?⟧ sind den dingen gleich"), [dict(lm_text="die dinge sind den dingen gleich")], 0) == {"A": "at the place", "B": "elsewhere on the row"}
    assert U.options("a b c".split(), "a c".split(), 1) == {None}       # the only cheapest alignment leaves b unpaired
    import itertools
    def brute(seq, dec, g):                                             # every monotone alignment, by exhaustion
        best, out = None, set()
        def go(i, j, cost, pair):
            nonlocal best, out
            if i == len(seq) and j == len(dec):
                if best is None or cost < best: best, out = cost, {pair}
                elif cost == best: out.add(pair)
                return
            if i < len(seq) and j < len(dec): go(i + 1, j + 1, cost + (seq[i] != dec[j]), j if i == g else pair)
            if i < len(seq): go(i + 1, j, cost + 1, None if i == g else pair)
            if j < len(dec): go(i, j + 1, cost + 1, pair)
        go(0, 0, 0, "unset"); return out
    for n in range(1, 4):
        for m in range(0, 4):
            for seq in itertools.product("xy", repeat=n):
                for dec in itertools.product("xy", repeat=m):
                    for g in range(n):
                        assert U.options(list(seq), list(dec), g) == brute(list(seq), list(dec), g), (seq, dec, g)
