"""Sanity tests for the lexicon/LM decoder on synthetic CTC outputs."""
import math, os, sys
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from htr.charset import STOI, VOCAB  # noqa: E402
from htr.decode import Decoder, Lexicon, confusion  # noqa: E402


class ToyLM:
    def __init__(self, probs):
        self.p = probs

    def logp(self, w, ctx=()):
        return math.log(self.p.get(w, 1e-6))


def synth(text, confuse=None, frames=3, eps=0.02):
    """Frame log-probs spelling `text`; confuse = {position: (other_char, prob)}."""
    rows = []
    for i, c in enumerate(text):
        for f in range(frames):
            r = np.full(VOCAB, eps / VOCAB)
            if f == 0:
                if confuse and i in confuse:
                    oc, pr = confuse[i]
                    r[STOI[oc]] += pr; r[STOI[c]] += 1 - eps - pr
                else:
                    r[STOI[c]] += 1 - eps
            else:
                r[0] += 1 - eps
            rows.append(r / r.sum())
    return np.log(np.array(rows))


def test_exact():
    lex = Lexicon(["die", "formel", "ist", "wahr", "war"])
    lm = ToyLM({"die": 0.2, "formel": 0.2, "ist": 0.2, "wahr": 0.1, "war": 0.05, ".": 0.2, "<unk>": 1e-4})
    dec = Decoder(lm, lex)
    out = dec.decode(synth("die formel ist wahr."))
    assert out[0]["text"] == "die formel ist wahr.", out[0]


def test_lm_resolves_ambiguity():
    # optical evidence slightly prefers "wahx" (not a word); lexicon must pick "wahr" and keep the alternative ranked below
    lex = Lexicon(["die", "formel", "ist", "wahr"])
    lm = ToyLM({"die": 0.2, "formel": 0.2, "ist": 0.2, "wahr": 0.1, ".": 0.2, "<unk>": 1e-4})
    dec = Decoder(lm, lex)
    text = "ist wahx"
    out = dec.decode(synth(text, confuse={7: ("r", 0.45)}))
    assert out[0]["text"] == "ist wahr", out[:3]
    assert any(d["text"] == "ist wahx" for d in out), "optically preferred reading must stay in the n-best"


def test_optical_evidence_wins_when_clear():
    # LM prefers "war" but the optical model is certain about "wahr": context must not override sign evidence
    lex = Lexicon(["wahr", "war", "ist"])
    lm = ToyLM({"war": 0.5, "wahr": 0.001, "ist": 0.2, "<unk>": 1e-4})
    dec = Decoder(lm, lex)
    out = dec.decode(synth("ist wahr"))
    assert out[0]["text"] == "ist wahr", out[:3]


def test_confusion():
    lex = Lexicon(["ist", "wahr", "war"])
    lm = ToyLM({"war": 0.1, "wahr": 0.1, "ist": 0.2, "<unk>": 1e-4})
    dec = Decoder(lm, lex)
    out = dec.decode(synth("ist wahr", confuse={6: ("r", 0.4)}, frames=2))
    cn = confusion(out)
    assert cn[0][0] == "ist" and cn[0][1] > 0.9
    assert cn[1][0] in ("wahr",) and cn[1][1] < 0.999


if __name__ == "__main__":
    for k, v in list(globals().items()):
        if k.startswith("test_"):
            v(); print("ok", k)


def test_ctx_after_known_text():
    lex = Lexicon(["die", "formel", "ist", "wahr"])
    lm = ToyLM({"die": 0.2, "formel": 0.2, "ist": 0.2, "wahr": 0.1, ".": 0.2, "<unk>": 1e-4})
    dec = Decoder(lm, lex)
    assert dec.ctx_after("die formel") == ("die", "formel")
    assert dec.ctx_after("ist wahr.") == ("<s>", "<s>")       # a sentence mark ends the sentence: the next line starts a new one
    assert dec.ctx_after("ist wahr. die formel") == ("die", "formel")
    assert dec.ctx_after("wahr, die") == (",", "die")         # a comma does not
    assert dec.ctx_after("die xyz") == ("die", "<unk>")


def test_a_sentence_mark_inside_a_line_starts_a_new_sentence():
    """After ". " the next word is scored as the first word of a sentence, not as a continuation of "."."""
    import htr.decode as D

    class CtxLM:
        def __init__(self): self.seen = []
        def logp(self, w, ctx):
            self.seen.append((w, tuple(ctx))); return -1.0

    lex = Lexicon(["wahr", "die"])
    lm = CtxLM(); dec = Decoder(lm, lex)
    assert dec.ctx_after("wahr. die") == (D.close_ctx(("<s>", "die")))
    assert ("die", ("<s>", "<s>")) in lm.seen
    old = D.SENT_RESET
    try:
        D.SENT_RESET = False
        lm2 = CtxLM(); dec2 = Decoder(lm2, lex)
        assert dec2.ctx_after("wahr. die") == (".", "die") and ("die", ("wahr", ".")) in lm2.seen
    finally:
        D.SENT_RESET = old


def test_forced_alignment_word_spans():
    from htr.forced import word_spans
    lp = synth("die formel ist wahr.")
    spans, score = word_spans(lp, "die formel ist wahr.")
    assert [s["tok"] for s in spans] == ["die", "formel", "ist", "wahr."]
    assert all(a["f1"] <= b["f0"] for a, b in zip(spans, spans[1:]))


def test_every_module_on_the_reading_path_can_be_imported():
    """A misplaced line once broke src/autoalign.py for some minutes while the other tests still passed."""
    import importlib
    for name in ("autoalign", "fh_align", "fh_export", "fh_pages", "fh_parse", "htr.decode", "htr.evaluate", "htr.read_pages",
                 "htr.score", "htr.rescore", "htr.buckets", "htr.eval_jsonl", "htr.paired", "htr.train", "lm.build"):
        importlib.import_module(name)


def test_word_crops_of_held_out_pages_are_not_used():
    """Cross-validation holds out pages that the word bank was built from: their crops must go too
    (found by the cross-validation harness, 24 Dec 2026: 634 of 3,508 crops for one fold)."""
    import tempfile, json as _json
    from htr.synth import BankLines
    with tempfile.TemporaryDirectory() as d:
        recs = [dict(id=f"x_p{p:03d}_l01_w{k:02d}", tok=t, page=p, line=1, k=k, x0=0, x1=40, logp_char=-0.5, approx=False)
                for p in (7, 8, 9) for k, t in enumerate(("und", "die", "menge"))]
        with open(os.path.join(d, "index.jsonl"), "w", encoding="utf-8") as f:
            for r in recs:
                f.write(_json.dumps(r) + "\n")
        full = BankLines(d, [["und"]], None, min_logp=-9)
        part = BankLines(d, [["und"]], None, min_logp=-9, heldout=(8,))
        assert sum(len(v) for v in full.bank.values()) == 9
        paths = [p for v in part.bank.values() for p in v]
        assert len(paths) == 6 and not any("_p008_" in p for p in paths)


def test_a_rare_word_keeps_its_best_crop_when_asked():
    """The score cut is relative to all crops and removes most crops of words seen once; --bank-rare keeps
    the best crop of a form that would otherwise have none, if it is above a lower quantile."""
    import tempfile, json as _json
    from htr.synth import BankLines
    with tempfile.TemporaryDirectory() as d:
        recs = [dict(id=f"x_p007_l01_w{k:02d}", tok="und", page=7, line=1, k=k, x0=0, x1=40, logp_char=-0.1 - 0.01 * k, approx=False) for k in range(8)]
        recs += [dict(id="x_p007_l02_w00", tok="menge", page=7, line=2, k=0, x0=0, x1=60, logp_char=-0.9, approx=False),      # rare, mediocre
                 dict(id="x_p007_l03_w00", tok="wahrheitsfunktion", page=7, line=3, k=0, x0=0, x1=90, logp_char=-5.0, approx=False)]  # rare, bad
        with open(os.path.join(d, "index.jsonl"), "w", encoding="utf-8") as f:
            for r in recs:
                f.write(_json.dumps(r) + "\n")
        old = BankLines(d, [["und"]], None)
        new = BankLines(d, [["und"]], None, rare_floor=0.05)
        assert "menge" not in old.bank and "wahrheitsfunktion" not in old.bank
        assert "menge" in new.bank and "wahrheitsfunktion" not in new.bank and new.n_rescued == 1
        assert new.bank["und"] == old.bank["und"]


def test_typing_errors_of_the_transcription_are_corrected_in_the_labels():
    import re
    from htr.charset import fix_typos
    from htr.data import bernays_items
    ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    assert fix_typos("noch nicth über") == "noch nicht über"
    assert fix_typos("eingesetzt undinnerhalb ¤") == "eingesetzt und innerhalb ¤"
    assert fix_typos("nichts, nicht.") == "nichts, nicht."            # whole words only
    wrong = {ln.split("\t")[0] for ln in open(os.path.join(ROOT, "annotations", "typos.tsv"), encoding="utf-8") if "\t" in ln and not ln.startswith("#")}
    assert len(wrong) == 19
    if not os.path.exists(os.path.join(ROOT, "data", "transcript", "pages.json")):   # made from the supplied files (not in git): a fresh checkout has no labels yet
        print("      (the labels of three pages are not checked: data/transcript is not built)"); return
    for it in bernays_items(pages=[62, 104, 119]):
        assert not wrong & set(re.findall(r"[a-zäöüß]+", it["text"])), it["text"]


def test_written_form_schemes():
    """src/htr/signs.py: the schemes beyond silent letters; frequent words keep their spelling; r1 stays the default."""
    from htr import charset, signs
    try:
        for name, key in {"r1": "warheitsfunktion", "r2": "werhetsfenkten", "r3": "wrhtsfnktn"}.items():
            signs.set_scheme(name)
            assert signs.reduce_word("wahrheitsfunktion") == key
        signs.set_scheme("r2")
        assert signs.reduce_word("nicht") == "nicht" and signs.reduce_text("die aussage, nicht") == "die esege, nicht"
        charset.set_units([], signs="r3")
        assert charset.signs_on() == "r3" and signs.scheme() == "r3" and charset.vocab_size() == charset.VOCAB
        assert charset.encode("aussage") == charset.encode("esg")
        charset.set_units([], signs=True)
        assert charset.signs_on() is True and signs.scheme() == "r1"
    finally:
        charset.set_units([], signs=False)
        signs.set_scheme("r1")
    assert charset.signs_on() is False and signs.scheme() == "r1"


def test_second_output_layer_and_outside_schemes():
    """A second output layer on a middle encoder layer; its targets are the written form of the spelling targets.
    A model without it is unchanged (same parameters, same forward result as before the option existed)."""
    import torch
    from htr import charset, signs
    from htr.model import build_model
    from htr.train import second_targets
    a = dict(width=16, rnn=32, layers=4, drop=0.0, hstride=2, heads=2)
    torch.manual_seed(0)
    plain = build_model(charset.vocab_size(), a)
    torch.manual_seed(0)
    two = build_model(charset.vocab_size(), dict(a, aux2_layer=2))
    assert plain.head2 is None and [k for k in two.state_dict() if k not in plain.state_dict()] == ["head2.weight", "head2.bias"]
    two.load_state_dict(plain.state_dict(), strict=False)
    x, xl = torch.rand(2, 1, 96, 256), torch.tensor([256, 200])
    plain.eval(); two.eval()
    with torch.no_grad():
        y0 = plain(x, xl)
        y1, mid, z2 = two(x, xl, with_aux2=True)
    assert torch.allclose(y0, y1, atol=1e-5) and mid == [] and z2.shape == y1.shape
    texts = ["die wahrheitsfunktion, nicht", "aussage"]
    ids = [charset.encode(t) for t in texts]
    Y, yl = torch.tensor(sum(ids, [])), torch.tensor([len(i) for i in ids])
    Y2, yl2 = second_targets(Y, yl, "r3")
    assert charset.decode(Y2.tolist()) == "die wrhtsfnktn, nicht" + "esg" and yl2.tolist() == [21, 3]
    Y0, yl0 = second_targets(Y, yl, "r0")
    assert Y0.tolist() == Y.tolist() and yl0.tolist() == yl.tolist()
    assert signs.reduce_word("aussage", "r0") == "aussage" and signs.scheme() == "r1"
    try:
        signs.set_scheme("no-such-scheme")
        raise AssertionError("an undefined scheme was accepted")
    except ValueError:
        pass
    assert signs.scheme() == "r1"


def test_second_pass_and_calibration_tools():
    """scripts/look_again.py and correct.py calibrate: which outlines may be shown to an image reader, how its
    answers replace the text pass, and where each token of a corrected row comes from."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
    import correct, look_again
    rec = lambda i, tok, page, lp, **kw: dict(id=i, tok=tok, page=page, logp_char=lp, approx=False, auto=False, **kw)
    R = [rec("a", "Menge,", 7, -0.5), rec("b", "menge", 8, -0.2), rec("c", "menge", 9, -0.1),      # page 9 is banned
         dict(rec("d", "menge", 7, -0.05), approx=True), dict(rec("e", "zahl", 7, -0.3), auto=True), rec("f", "¤", 7, -0.1)]
    g = look_again.gallery_choice(R, {9})
    assert list(g) == ["menge"] and [r["id"] for r in g["menge"]] == ["b", "a"]     # best-aligned first; no banned page
    s1 = {"03": {"strict": "die mengen", "best": "die menge", "changes": [{"from": "dinge", "to": "mengen"}]},
          "04": {"strict": "x", "best": "x", "changes": []}}
    m = look_again.merged(s1, {"3": {"final": "die menge", "checks": [{"word": "menge", "verdict": "corrected"}]},
                               "5": {"final": "neu"}, "6": {"final": "  "}})
    assert m["03"]["strict"] == m["03"]["best"] == "die menge" and m["03"]["changes"] == s1["03"]["changes"]
    assert m["04"] == s1["04"] and m["05"]["strict"] == "neu" and "06" not in m and "checks" not in m["04"]
    text, n = look_again.page_text(3, [dict(line=1, lm_text="die dinge", greedy="di mnge", nbest=[dict(text="die dinge"), dict(text="die menge")]),
                                       dict(line=2, lm_text=None)], {(3, 1): {"strict": "die mengen", "best": "die menge",
                                       "changes": [{"from": "dinge", "to": "mengen", "kind": "raw", "sure": 80}]}}, lambda li: li == 1)
    assert n == 1 and "  now   : die mengen" in text and "  guess : die menge" in text and "  alt 2 : die menge" in text
    assert "row 02   [not read by the recogniser]  (no image)" in text and "changed: dinge -> mengen   (raw, 80 %)" in text
    wm = correct.word_marks("die dinge sind".split(), [0.99, 0.6, 0.3], "die mengen sind hier".split(), [(["mengen"], "raw", 80)])
    assert wm == [("die", "kept p95+", "die"), ("mengen", "raw s75-89", "dinge"), ("sind", "kept p<50", "sind"), ("hier", "undeclared s?", None)]


def test_two_words_corrected_to_the_same_word_keep_their_own_certainty():
    """The other worker's case (advice/adviser/44-local-qwen/confidence-audit.md): two declarations end in the same
    word.  Each changed word takes the declaration that also names the word it replaces; without an old wording, or
    when the old wording settles nothing, the first declaration holding the new word counts, as before."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
    import correct
    first, final = "der satz den sinn".split(), "die satz die sinn".split()
    decl = [(["die"], "raw", 95, ["der"]), (["die"], "context", 40, ["den"])]
    wm = correct.word_marks(first, None, final, decl)
    assert [c for _, c, _ in wm] == ["raw s90+", "kept p?", "context s<50", "kept p?"]
    assert [c for _, c, _ in correct.word_marks(first, None, final, [d[:3] for d in decl])] == ["raw s90+", "kept p?", "raw s90+", "kept p?"]
    assert [c for _, c, _ in correct.word_marks(first, None, final, [(["die"], "raw", 95, ["das"]), (["die"], "context", 40, ["dem"])])][2] == "raw s90+"
    d = correct.declarations({"changes": [{"from": "Der", "to": "die", "kind": "raw", "sure": 95}]})
    assert d == [(["die"], "raw", 95, ["der"])] and correct.declarations(None) == []


def test_ditto_marks_are_spelled_out():
    """look_again.expand_dittos: a run of marks takes the words of the row above; anything unclear stays."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
    import look_again as L
    t = {5: "¤ ist dieselbe wahrheitsfunktion wie ¤", 6: "¤ „ „ „ „ ¤", 7: "¤ „ „ „ „ ¤",     # a chain of repeats
         10: "¤ dasselbe wie ¤", 11: "¤ ¤ „ „ ¤", 20: "ferner: ¤ überführbar in ¤", 21: "¤ „ „ ¤ .",
         30: "wird noch hinzugenommen ¤ , so haben wir", 31: "„ „ „ „ ¤",                       # 4 marks, 3 words: left
         40: "in dem man „oder“ „und“ setzte", 41: "„ ¤“ und „¤ “. die leistungen",              # quotation marks: left
         50: "a b ¤ c d ¤ e f", 51: "„ „ ¤ x y ¤ „ „", 61: "¤ „ „ ¤"}                           # no row above: left
    r = L.expand_dittos(t)
    assert sorted(r) == [6, 7, 11, 21, 51]
    assert r[6][0] == r[7][0] == t[5] and r[7][1] == 6 and r[11][0] == "¤ ¤ dasselbe wie ¤"
    assert r[21] == ("¤ überführbar in ¤ .", 20, [(1, "überführbar"), (2, "in")])
    assert r[51][0] == "a b ¤ x y ¤ e f"
    lines = [dict(line=5, corrected=dict(text=t[5], words=[dict(tok=w, cat="K+ | unlisted", p=0.9) for w in t[5].split()])),
             dict(line=6, corrected=dict(text=t[6], words=[dict(tok=w, cat="image 70-84", p=0.7) for w in t[6].split()]))]
    assert L.spell_out_dittos(lines) == 1
    c = lines[1]["corrected"]
    assert c["text"] == t[5] and c["as_written"] == t[6] and c["repeats"] == 5
    assert c["words"][2] == dict(tok="dieselbe", cat="repeated", p=0.63, first="„") and c["words"][0]["tok"] == "¤"


def test_second_witness_line():
    """scripts/eye.py: the eye reader's row is added to the text pass's page file after `raw`, and only there."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
    import eye
    page = "PAGE 007\n\nrow 01\n  known : a b\n\nrow 02\n  raw   : di mnge\n  first : die dinge\n\nrow 03\n  raw   : x\n  first : y\n"
    text, n, m = eye.with_eye(page, {1: "a b", 2: "die menge ⟨?:s-n-d⟩"})
    assert (n, m) == (2, 1) and "  raw   : di mnge\n  eye   : die menge ⟨?:s-n-d⟩\n  first : die dinge" in text
    assert text.count("eye   :") == 1 and "known : a b\n\nrow 02" in text
    assert eye.eye_text({"reading": " x "}) == "x" and eye.eye_text("junk") == ""


def test_two_pass_marks():
    """scripts/look_again.py: where each token of a row comes from after the image pass, and the entry written
    into a reading line."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
    import look_again
    first, conf = "die dinge sind hier".split(), [0.99, 0.6, 0.97, 0.5]
    now, decl = "die mengen sind hier".split(), [(["mengen"], "raw", 80)]
    checks = [dict(word="mengen", verdict="confirmed", sure=90), dict(word="hier", verdict="corrected", to="leer.", sure=75),
              dict(word="sind", verdict="unsure", sure=40)]
    m = look_again.marks2(first, conf, now, decl, "die mengen sind leer. ¤".split(), checks)
    assert m == [("die", "K+ | unchecked"), ("mengen", "C | confirmed 85+"), ("sind", "K+ | unsure"), ("leer.", "image 70-84"), ("¤", "image ?")]
    assert look_again.marks2(first, conf, now, decl, None, None) == [("die", "K+ | unlisted"), ("mengen", "C | unlisted"),
                                                                    ("sind", "K+ | unlisted"), ("hier", "K- | unlisted")]
    cell = lambda p: dict(n=10, right=5, p=p)
    cal = dict(overall=0.8, kinds={"K+": 0.95, "K-": 0.8, "C": 0.75, "image": 0.6},
               categories={"K+ | unchecked": cell(0.95), "C | confirmed 85+": cell(0.79), "image 70-84": cell(0.69)})
    line = dict(line=2, lm_text=" ".join(first), confusion=[["die", 0.99, [["der", 0.01]]], ["dinge", 0.6, []], ["sind", 0.97, [["und", 0.02]]], ["hier", 0.5, []]])
    v1 = dict(strict="die mengen sind hier", best="die mengen sind hier oben", changes=[dict(to="mengen", kind="raw", sure=80)])
    c = look_again.corrected_line2(line, v1, dict(final="die mengen sind leer.", checks=checks), cal)
    assert c["text"] == "die mengen sind leer." and c["looked"] and c["changed"] and "best" not in c
    assert [(w["tok"], w["p"]) for w in c["words"]] == [("die", 0.95), ("mengen", 0.79), ("sind", 0.95), ("leer.", 0.69)]
    assert c["words"][0]["alts"] == [["der", 0.01]] and c["words"][1]["first"] == "dinge" and c["words"][3]["first"] == "hier"
    c = look_again.corrected_line2(line, v1, None, cal)                     # row the image reader did not list
    assert c["text"] == "die mengen sind hier" and not c["looked"] and c["best"] == "die mengen sind hier oben"
    assert look_again.corrected_line2(dict(line=3, lm_text=None), None, None, cal) is None


def test_corrector_in_the_edition():
    """scripts/correct.py pages / apply and src/edition/machine.py: page files from any reading (transcribed rows
    are shown only when the reading is not blind), the corrector's answer written into a reading line, and the
    edition's words and markup made from it."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
    import correct
    from edition import machine
    L = [dict(line=1, spec="T", text="die menge ist leer", lm_text="die menge ist leer", greedy="die menge ist ler", nbest=[dict(text="die menge ist leer")]),
         dict(line=2, spec="U", text="", lm_text="die dinge sind", greedy="di mnge sind", nbest=[dict(text="die dinge sind"), dict(text="die menge sind")],
              confusion=[["die", 0.99, [["der", 0.01]]], ["dinge", 0.6, [["menge", 0.3]]], ["sind", 0.4, [["∅", 0.2], ["und", 0.3]]]]),
         dict(line=3, spec="F", text="", lm_text=None)]
    text, n, k = correct.page_file(dict(blind=False, lines=L), 7, known=True)
    assert (n, k) == (1, 1) and "row 01\n  known : die menge ist leer" in text and "  raw   : di mnge sind" in text
    assert "  alt 2 : die menge sind" in text and "row 03\n  formula : ¤" in text      # a formula row: context, not read
    text, n, k = correct.page_file(dict(blind=True, lines=L), 7)
    assert (n, k) == (2, 0) and "known" not in text and "  raw   : die menge ist ler" in text       # blind: the reading, never the truth
    try:
        correct.page_file(dict(blind=True, lines=L), 7, known=True)
        raise RuntimeError("a blind reading showed its transcription")
    except AssertionError:
        pass
    cell = lambda p: dict(n=10, right=5, p=p)
    table = dict(overall=0.8, kinds=dict(kept=0.85, raw=0.7, conjecture=0.4),
                 categories={"kept p95+": cell(0.93), "kept p<50": cell(0.45), "raw s75-89": cell(0.68)})
    cal = dict(strict=table, best=dict(table, categories=dict(table["categories"], **{"conjecture s<50": cell(0.35)})))
    assert correct.category_p(table, "raw s75-89") == 0.68 and correct.category_p(table, "raw s?") == 0.7 and correct.category_p(table, "new x") == 0.8
    ans = dict(strict="die mengen sind", best="die mengen sind hier",
               changes=[dict(to="mengen", kind="raw", sure=80), {"from": "", "to": "hier", "kind": "conjecture", "sure": 40}])
    c = correct.corrected_line(L[1], ans, cal)
    assert c["text"] == "die mengen sind" and c["best"] == "die mengen sind hier" and c["changed"]
    assert [(w["tok"], w["cat"], w["p"]) for w in c["words"]] == [("die", "kept p95+", 0.93), ("mengen", "raw s75-89", 0.68), ("sind", "kept p<50", 0.45)]
    assert c["words"][1]["first"] == "dinge" and "alts" not in c["words"][1] and c["words"][0]["alts"] == [["der", 0.01]]
    same = correct.corrected_line(L[1], None, cal)
    assert same["text"] == "die dinge sind" and not same["changed"] and "best" not in same and correct.corrected_line(L[2], None, cal) is None
    ws = machine.words_of(dict(L[1], corrected=c))
    assert [(w["tok"], w["cls"]) for w in ws] == [("die", "H"), ("mengen", "M"), ("sind", "L")]
    assert ws[1]["alts"] == [("dinge", machine.SPOILED)] and ws[2]["alts"] == [("und", 0.3)] and abs(ws[2]["drop"] - 0.2) < 1e-9
    assert machine.markup(ws) == "die mengen [sind?]" and ws[1]["source"] == "raw s75-89"
    assert "(or: dinge 0.08)" in machine.alternatives(ws)


def test_corrector_tools():
    """scripts/correct.py and correct_api.py: alignment, letter alternatives from frame posteriors, grouping of
    page files, and the conversion of a model reply into answer files."""
    import tempfile
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
    import correct, correct_api
    assert correct.pairs("a b c".split(), "a x c d".split()) == [(0, 0), (1, 1), (2, 2), (None, 3)]
    # frames: 'd' sure | 'a' weak with rival 'e' | blank with 'l' nearly written | 'l' weak, no rival | 'e' sure
    V = VOCAB; P = np.full((5, V), 1e-6)
    d, a, e, l = (STOI[c] for c in "dael")
    P[0, d] = 0.99; P[1, a] = 0.5; P[1, e] = 0.4; P[2, 0] = 0.55; P[2, l] = 0.44; P[3, l] = 0.5; P[3, 0] = 0.45; P[4, e] = 0.99
    P /= P.sum(1, keepdims=True)
    assert correct.raw_with_alternatives(np.log(P)) == "d[a|e]l?e"      # the near-letter equals its neighbour: not shown
    P[2, l] = 1e-6; P[2, STOI["s"]] = 0.44; P /= P.sum(1, keepdims=True)
    assert correct.raw_with_alternatives(np.log(P)) == "d[a|e](s)l?e"
    with tempfile.TemporaryDirectory() as t:
        for p in (3, 4, 5, 24, 26):
            open(f"{t}/p{p:03d}.txt", "w").write(f"PAGE {p:03d}\n")
        g = correct_api.groups(t, 2)
        assert [[p for p, _ in x] for x in g] == [[3, 4], [5], [24], [26]]
        system, user = correct_api.build_request(g[0], "INSTRUCTIONS", "EXAMPLES")
        assert system[0]["text"] == "INSTRUCTIONS\n\nEXAMPLES" and system[0]["cache_control"] == {"type": "ephemeral"}
        assert "PAGE 003" in user and "PAGE 004" in user and "PAGE 005" not in user
    reply = {"pages": [{"page": 3, "rows": [{"row": "7", "strict": "a b", "best": "a c", "changes": [{"from": "x", "to": "b", "kind": "raw", "sure": 80, "why": ""}]},
                                            {"row": "09", "strict": "", "best": "", "changes": []}]},
                       {"page": 99, "rows": [{"row": "01", "strict": "q", "best": "q", "changes": []}]}]}
    files, problems = correct_api.to_answer_files(reply, [3, 4], {3: {"07", "09"}, 4: {"00"}})
    assert sorted(files) == [3, 4] and files[4] == {"page": 4, "rows": {}}
    assert list(files[3]["rows"]) == ["07"] and files[3]["rows"]["07"]["best"] == "a c"
    # an answer is accepted only when every page of the request is answered once and every row exists
    assert problems == ["page 3: row 09 without a strict text", "page 99 is not in the request", "page 4 has no entry in the answer"]
    good = {"pages": [{"page": 3, "rows": [{"row": "07", "strict": "a b"}]}, {"page": 4, "rows": []}]}
    assert correct_api.to_answer_files(good, [3, 4], {3: {"07"}, 4: {"00"}})[1] == []
    assert correct_api.to_answer_files(good, [3, 4], {3: {"08"}, 4: {"00"}})[1] == ["page 3: row 07 is not in the page file"]
    with tempfile.TemporaryDirectory() as t:
        open(f"{t}/p.txt", "w").write("PAGE 003\n\nrow 00\n  raw   : x\n  first : x\n\nrow 12\n  first : y\n\nrow 13\n  known : z\n\nrow 14\n  formula : ¤\n")
        assert correct_api.page_rows(f"{t}/p.txt") == {"00", "12"}
    assert correct_api.SCHEMA["properties"]["pages"]["items"]["additionalProperties"] is False


def test_row_left_empty_by_the_image_reader():
    """look_again.corrected_line2: a row the image reader lists with an empty `final` (struck out, or ink of a
    neighbouring row) has no reading; what stood there and what the reader saw are kept.  A row it does not
    list keeps the text pass's reading."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
    import json
    import look_again as L
    cal = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "config", "look_again_calibration.json")))
    line = dict(line=6, lm_text="wenn jedes werd fünf füsse hat")
    v1 = dict(strict="wenn jedes pferd fünf füsse hat", best="wenn jedes pferd fünf füsse hat",
              changes=[{"from": "werd", "to": "pferd", "kind": "raw", "sure": 80}])
    v2 = dict(final="", checks=[dict(word="whole row", verdict="corrected", to="(empty)", seen="struck out by one line: wenn jedes pferd 5 füsse hat", sure=75)])
    c = L.corrected_line2(line, v1, v2, cal)
    assert c["text"] == "" and c["words"] == [] and c["looked"] and c["changed"]
    assert c["emptied"] == dict(was="wenn jedes pferd fünf füsse hat", seen="struck out by one line: wenn jedes pferd 5 füsse hat")
    kept = L.corrected_line2(line, v1, None, cal)
    assert kept["text"] == "wenn jedes pferd fünf füsse hat" and "emptied" not in kept and not kept["looked"]
    from edition import machine
    assert machine.proposal(dict(line, corrected=c)) is None            # no proposal for such a row
