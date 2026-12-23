"""Tests of the confidence chain: calibration, review stage, markup of proposals."""
import math, os, sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from htr import calibrate, review_cal  # noqa: E402
from edition import machine  # noqa: E402


def test_pav_is_monotone_and_pools_violators():
    xs, ys = calibrate.pav([0.1, 0.2, 0.3, 0.4], [0, 1, 0, 1])
    assert ys == sorted(ys)
    assert abs(ys[1] - 0.5) < 1e-9 and len(xs) == 3          # the violating pair (1, 0) is pooled


def test_logistic_recovers_a_separable_signal():
    rng = np.random.RandomState(0)
    x = rng.normal(size=400)
    y = (rng.uniform(size=400) < 1 / (1 + np.exp(-(2 * x - 0.5)))).astype(float)
    w = calibrate.fit_logistic(np.stack([np.ones(400), x], 1), y, l2=0.01)
    assert abs(w[1] - 2) < 0.5 and abs(w[0] + 0.5) < 0.4


def test_classes():
    assert [calibrate.conf_class(p) for p in (0.95, 0.9, 0.89, 0.6, 0.59, 0.3, 0.29, 0.0)] == list("HHMMLLUU")


def test_reliability_counts_every_word_once():
    P = [0.95, 0.7, 0.4, 0.1, 0.92]
    r = calibrate.reliability(P, [1, 1, 0, 0, 1])
    assert sum(row["n"] for row in r["rows"]) == 5 and r["rows"][0]["n"] == 2 and r["accuracy"] == 0.6


def test_line_words_features():
    line = dict(greedy="die formeln gint", nbest=[dict(text="die formeln gilt", score=-1.0), dict(text="die formel gilt", score=-2.0)],
                evidence_hyp=[dict(tok="die", kind="word", support=0.9, in_vocab=True), dict(tok="formeln", kind="word", support=0.5, in_vocab=True),
                              dict(tok="gilt", kind="word", support=0.1, in_vocab=True)])
    ws = calibrate.line_words(line, 1.0, {"die": 100, "formeln": 7})
    assert [w["tok"] for w in ws] == ["die", "formeln", "gilt"]
    assert ws[0]["greedy"] and not ws[2]["greedy"]            # "gilt" is not in the raw reading
    assert ws[1]["freq"] == 7 and ws[2]["freq"] == 0
    assert ws[1]["post"] < ws[0]["post"]                      # the n-best list disagrees about "formeln"
    assert ws[1]["alts"][0][0] == "formel"


def test_verdict_only_for_the_reviewed_word():
    v = {(74, 5, 3): dict(reading="regel", verdict="same", better="", note="")}
    assert review_cal.verdict_for(v, 74, 5, 3, "regel") == "same"
    assert review_cal.verdict_for(v, 74, 5, 3, "Regel,") == "same"     # punctuation and case do not matter
    assert review_cal.verdict_for(v, 74, 5, 3, "regeln") is None       # another word now stands there
    assert review_cal.verdict_for(v, 74, 5, 4, "regel") is None


def test_review_moves_confidence_in_the_right_direction():
    rc = dict(w=[0.9, 0.8, 0.1, -3.0, -0.5])
    p = 0.8
    assert review_cal.apply_review(rc, p, "same") > p > review_cal.apply_review(rc, p, "rejected")
    assert review_cal.apply_review(rc, p, None) == p and review_cal.apply_review(None, p, "same") == p


def test_markup_and_translation_text():
    machine._CACHE["tc"] = {"regel": "Regel"}
    ws = [dict(tok="die", cls="H", p=0.95, alts=[]), dict(tok="regel", cls="M", p=0.7, alts=[("regeln", 0.2)]),
          dict(tok="für", cls="L", p=0.4, alts=[]), dict(tok="konto", cls="U", p=0.1, alts=[]),
          dict(tok="unt", cls="U", p=0.1, alts=[]), dict(tok="¤", cls="H", p=1.0, alts=[])]
    assert machine.markup(ws) == "die Regel [für?] ⟨konto?⟩ ⟨unt?⟩ ¤"
    assert machine.for_translation(ws) == "die Regel [für?] ⟨…⟩ ¤"      # unreliable words are one gap, never text
    assert "Regel 0.70 (or: regeln 0.20)" in machine.alternatives(ws)


def test_translation_check_rejects_invented_text():
    import mt
    src = "Ableitung von Formeln."
    assert mt.implausible(src, "Derivation of formulas.") == ""
    assert mt.implausible(src, "Der Begriff der Ableitung ist der zentrale Begriff der Beweistheorie. " * 3) == "length"
    assert mt.implausible("die Regel für Konjunktion und Disjunktion zunächst für Formeln",
                          "die Regel für Konjunktion und Disjunktion zunächst für Formeln") == "language"
    assert mt.implausible("es gilt ⟨…⟩ die Formel $A$", "the formula $A$ holds") == "structure"          # gap mark dropped
    assert mt.implausible("es gilt ⟨…⟩ die Formel $A$", "there holds ⟨…⟩ the formula $A$") == ""


def test_unreviewed_words_of_untranscribed_lines_get_the_measured_correction():
    from edition import machine
    assert machine.u_shift(None, 0.8) == 0.8 and machine.u_shift({}, 0.8) == 0.8          # no correction stored: unchanged
    rc = dict(u_shift=dict(a=0.9, b=0.0))
    assert 0.5 < machine.u_shift(rc, 0.9) < 0.9                                              # slope < 1 pulls towards 0.5
    assert abs(machine.u_shift(rc, 0.5) - 0.5) < 1e-9
    assert machine.u_shift(rc, 0.2) > 0.2


def test_transkribus_scorer_returns_our_own_figures_for_our_own_reading():
    import importlib.util, os
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if not os.path.exists(f"{root}/data/readings_blind_rs/p025.json"):
        return                                         # derived data not built
    spec = importlib.util.spec_from_file_location("tk", f"{root}/scripts/transkribus_compare.py")
    tk = importlib.util.module_from_spec(spec); spec.loader.exec_module(tk)
    tk.selftest()
    assert tk.norm("Die Formel ¤ ist, »wahr«.") == ["die", "formel", "ist", "wahr"]


def test_sign_level_keys_and_their_expansion():
    from htr import charset
    from htr.signs import Members, reduce_text, reduce_word
    assert reduce_word("allgemeinen") == "algemeinen" and reduce_word("wahrheit") == "warheit"
    assert reduce_word("beziehung") == "bezihung" and reduce_word("mathematik") == "matematik"
    assert reduce_word("ihn") == "ihn" and reduce_word("dass") == "dass"          # frequent words keep their spelling
    assert reduce_text("die zahl, (stücke)") == "die zal, (stüke)"
    try:
        from htr.signs import MERGES
        charset.set_units(MERGES, signs=True)
        assert charset.pieces("schnell stehen") == ["sch", "n", "e", "l", " ", "st", "e", "h", "e", "n"]
    finally:
        charset.set_units(None)
    assert charset.pieces("schnell") == list("schnell")

    class LM:                                  # "wahr" is likelier than "war" after "ist"
        def logp(self, w, ctx=()):
            return {("wahr", "ist"): -1.0, ("war", "ist"): -5.0}.get((w, ctx[-1] if ctx else ""), -3.0 if w in ("war",) else -4.0)
    m = Members(LM(), ["war", "wahr", "ist", "satz"])
    assert m.members["war"] == ["war", "wahr"] or sorted(m.members["war"]) == ["wahr", "war"]
    assert m.expand("satz ist war") == "satz ist wahr"
