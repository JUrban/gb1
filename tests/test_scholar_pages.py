"""The page reader on a collated notebook (scripts/ms1927/scholar_pages.py): invented words only."""
import os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, "scripts", "ms1927"), os.path.join(HERE, "scripts"), os.path.join(HERE, "src"), HERE]
import scholar_pages as SP, collate as C


def test_decisions_become_edits_and_the_page_text_keeps_the_addresses():
    E = lambda **k: dict(dict(row=7, k=5, ins=False, verdict="change", new="formel", cert=80, ink="x"), **k)
    assert SP.as_edit(E(verdict="keep")) is None and SP.as_edit(E(verdict="open")) is None
    assert SP.as_edit(E(), "formeln,") == dict(row=7, op="replace", where="5", text="formel,", cert=80, seen="x")
    assert SP.as_edit(E(new="formel."), "formeln,")["text"] == "formel."
    assert SP.as_edit(E(new="-"))["op"] == "delete" and SP.as_edit(E(ins=True, new="nicht"))["op"] == "insert" and SP.as_edit(E(ins=True, new="-")) is None
    T = [dict(text="die", row=7, k=4, struck=False, pg="P"), dict(text="formeln,", row=7, k=5, struck=False, pg="P"), dict(text="alt", row=7, k=6, struck=True, pg="P"),
         dict(text="$A$", row=7, k=None, struck=False, pg="P", new=True), dict(text="von", row=2, k=1, struck=False, pg="Q"), dict(text="ist", row=8, k=1, struck=False, pg="P")]
    segs = SP.segments(T, "P"); assert [k for k, _ in segs] == [("P", 7), ("Q", 2), ("P", 8)] and [t["text"] for t in segs[0][1]] == ["die", "formeln,", "$A$"]
    txt = SP.page_text(3, "P", T, lambda t, n: "L" if t["text"] == "die" else None, {"Q": 4})
    assert "r07  4:die? 5:formeln, +$A$" in txt and "(page 4, r02)  von" in txt and "r08  1:ist" in txt
    g = SP.as_edit(E(), "formeln,"); g["src"] = "t"
    out, sk = C.apply(T, [g], rows={7, 8}, page="P"); assert [t["text"] for t in out if not t["struck"]][:3] == ["die", "formel,", "$A$"] and not sk
    g = dict(SP.as_edit(E(ins=True, new="nicht", k=5)), src="t"); out, sk = C.apply(T, [g], rows={7, 8}, page="P")
    assert [t["text"] for t in out if not t["struck"]][:4] == ["die", "formeln,", "nicht", "$A$"]


def test_formulas_are_numbered_in_reading_order_and_exchanged_in_place():
    T = [dict(text="also", row=4, k=1, struck=False, pg="P"), dict(text="$a<b$,", row=4, k=2, struck=False, pg="P"), dict(text="$x$", row=4, k=3, struck=True, pg="P"),
         dict(text="$c$", row=1, k=1, struck=False, pg="Q"), dict(text="wo¤", row=5, k=None, struck=False, pg="P", new=True)]
    text, fmap = SP.formula_text(7, "P", T, {"Q": 8})
    assert fmap == {1: 1, 2: 4} and "r04  also F1:$a<b$," in text and "(page 8, r01)  $c$" in text and "r05  F2:wo¤" in text
    assert SP.put_formula("$a<b$,", "$a \\leq b$") == "$a \\leq b$," and SP.put_formula("wo¤", "a+b") == "wo$a+b$" and SP.put_formula("$a$", " $b$ ") == "$b$"


def test_formula_answers_are_read_with_their_numbers(tmp=None):
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        open(f"{d}/formulas.tsv", "w", encoding="utf-8").write("F1\tkeep\t$a<b$\t95\tclear\tfits\nF2\tchange\t$a+b$\t70 %\tplus seen\tneeded\nnote\tx\ty\tz\n")
        open(f"{d}/expectations.tsv", "w", encoding="utf-8").write("F2\t$a+b$\tthe sum is meant\n")
        A = SP.formula_answers(d); assert [(q["n"], q["verdict"], q["cert"]) for q in A] == [(1, "keep", 95), (2, "change", 70)]
        assert SP.doubts(d) == [dict(n=2, expected="$a+b$", reason="the sum is meant")]


def test_a_compound_divided_otherwise_is_one_place_and_no_unpaired_word():
    import difference_kinds as DK
    K, _ = DK.kinds("die grössenreihe ist stetig".split(), "die grössen reihe ist stetig".split())
    assert dict(K) == {"division": 1}
    K, _ = DK.kinds("von den axiomen der addition".split(), "vonden axiomen der addition".split())
    assert dict(K) == {"division": 1}
    K, _ = DK.kinds("wir zeigen nun dass es gilt".split(), "wir zeigten nun auch dass er gilt".split())
    assert dict(K) == {"another form (same first four letters)": 1, "word only the reading has": 1, "another word": 1}


def test_two_forms_of_one_word_are_told_from_two_words():
    sys.path.insert(0, os.path.join(HERE, "scripts"))
    import frames_second_word as FS
    assert FS.same_stem("formel", "formeln") and FS.same_stem("zeigt", "zeigte") and FS.same_stem("mengen", "menge") and FS.same_stem("ersetzen", "ersetzt")
    assert not FS.same_stem("beweis", "bewegung") and not FS.same_stem("der", "den") and not FS.same_stem("satz", "satz") and not FS.same_stem("zeigt", "folgt")
    q = dict(x="mengen", y="menge", in_lex=True, support=0.01, alts=[("mengen", 0.5), ("menge", 0.01)])
    assert FS.best_form(q) == ("mengen", 50.0) and dict(FS.rule([q], 10)) == {"changed": 1, "mended": 1} and not FS.rule([q], 100)


def test_a_run_of_words_only_the_reading_has_is_not_scored():
    import word_kind as WK
    ok = WK.scored("a b c d".split(), "x a b q c m n o d y".split())
    assert ok == {1: True, 2: True, 3: False, 4: True, 8: True}          # q is charged; m n o is text the draft does not have; x and y lie outside
    assert WK.scored("a b".split(), "c d".split()) == {}


def test_two_words_are_joined_by_the_manuscripts_own_use_and_never_across_a_stop():
    import join_compounds as JC
    JC._F.update({"takt": 500, "gefühl": 90000, "taktgefühl": 400, "wieder": 800000, "holen": 90000, "wiederholen": 9000, "viel": 900000, "mehr": 900000, "vielmehr": 9000})
    assert JC.by_rule("takt", "gefühl,", None, None) == "A" and JC.by_rule("viel", "mehr", None, None) == "" and JC.by_rule("takt,", "gefühl", None, None) == ""
    V1, V2 = JC.own([["das", "schnittaxiom", "gilt"], ["schnittaxiom", "und"], ["ein", "schnitt", "axiom"]])
    assert JC.by_rule("schnitt", "axiom", V1, V2) == "B" and JC.by_rule("ein", "schnitt", V1, V2) == ""
    row = ["ein", "schnitt", "axiom", "ist"]; assert JC.joins(row, V1, V2) == [(1, "B")] and JC.joined(row, [1]) == ["ein", "schnittaxiom", "ist"]
    assert JC.dist("a b c".split(), "a c".split()) == 1
