"""The layout step moves and removes words and changes none (scripts/layout_pass.py)."""
import importlib.util, os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
spec = importlib.util.spec_from_file_location("layout_pass", f"{ROOT}/scripts/layout_pass.py")
lp = importlib.util.module_from_spec(spec); spec.loader.exec_module(lp)

LINES = [dict(line=0, lm_text="titel"),
         dict(line=1, lm_text="a b c d e"),
         dict(line=2, lm_text="x y z", corrected=dict(text="x y")),
         dict(line=3, lm_text="weg damit ganz"),
         dict(line=4, lm_text="und weiter"),
         dict(line=5, lm_text="p q")]
ANS = [dict(row=3, struck="all", sure="sure"),
       dict(row=1, struck=[2, 9], sure="probable"),
       dict(row=2, role="insertion", target=dict(row=1, after_word=3), continues=[5], sure="sure"),
       dict(row=4, struck="all", sure="unsure"),
       dict(row=0, role="heading", sure="sure")]


def texts(struck, moves):
    used = [e for e in ANS if lp.used(e)]
    return lp.present(LINES, used, struck, moves)


def test_layers_moves_only():
    t = texts(False, True)
    assert t == {0: "titel", 1: "a b c x y p q d e", 2: "", 3: "weg damit ganz", 4: "und weiter", 5: ""}


def test_nostruck_removes_only():
    t = texts(True, False)
    assert t == {0: "titel", 1: "a c d e", 2: "x y", 3: "", 4: "und weiter", 5: "p q"}


def test_survive_does_both_and_keeps_every_other_word():
    t = texts(True, True)
    assert t == {0: "titel", 1: "a c x y p q d e", 2: "", 3: "", 4: "und weiter", 5: ""}
    before = sorted(w for l in LINES for w in lp.row_text(l).split())
    after = sorted(w for v in texts(False, True).values() for w in v.split())
    assert before == after                                  # moving loses and invents nothing


def test_insertion_into_an_insertion_travels_with_it():
    ans = [dict(row=2, role="insertion", target=dict(row=5, after_word=1), sure="sure"),
           dict(row=5, role="insertion", target=dict(row=1, after_word=0), sure="sure")]
    t = lp.present(LINES, ans, False, True)
    assert t[1] == "p x y q a b c d e" and t[2] == "" and t[5] == ""
    ring = [dict(row=2, role="insertion", target=dict(row=5, after_word=0), sure="sure"),
            dict(row=5, role="insertion", target=dict(row=2, after_word=0), sure="sure")]
    t = lp.present(LINES, ring, False, True)                   # the second closes a ring and is left out
    assert t[5] == "x y p q" and t[2] == ""
    before = sorted(w for l in LINES for w in lp.row_text(l).split())
    assert sorted(w for v in t.values() for w in v.split()) == before


def test_chain_over_three_pages():
    A = dict(name="A", lines=[dict(line=0, lm_text="a1 a2 zeichen"), dict(line=1, lm_text="a3")], number="12", order=None,
             rows=[], marks=[dict(row=0, after_word=2, from_page="11", sure="sure")])
    B = dict(name="B", lines=[dict(line=0, lm_text="zu s. 12"), dict(line=1, lm_text="b1 b2 siehe 15")], number="11", order=None,
             rows=[dict(row=0, role="insertion", target=dict(page="12"), continues=[1], sure="sure")], marks=[dict(row=1, after_word=2, from_page="15", sure="sure")])
    C = dict(name="C", lines=[dict(line=0, lm_text="c1 c2"), dict(line=1, lm_text="rest")], number="15", order=None,
             rows=[dict(row=0, role="insertion", target=dict(page="11"), sure="sure")], marks=[])
    t, notes = lp.present_run([B, A, C], False, True)
    assert t["A"][0] == "a1 a2 zu s. 12 b1 b2 c1 c2 siehe 15 zeichen" and t["B"] == {0: "", 1: ""} and t["C"] == {0: "", 1: "rest"} and not notes


def test_part_of_a_row_and_a_piece():
    ans = [dict(row=4, words=[2], role="insertion", target=dict(row=1, after_word=5), sure="sure"),
           dict(row=5, role="piece", target=dict(row=4, after_word=0), sure="sure")]
    t = lp.present(LINES, ans, False, True)
    assert t[1] == "a b c d e weiter" and t[4] == "p q und" and t[5] == ""


def test_block_goes_to_its_mark_on_another_page():
    A = dict(name="A", lines=[dict(line=0, lm_text="11"), dict(line=1, lm_text="zu s. 12"), dict(line=2, lm_text="eins zwei"), dict(line=3, lm_text="text a")],
             rows=[dict(row=1, role="insertion", target=dict(page="12"), continues=[2], sure="probable")], marks=[], number="11", order=None)
    B = dict(name="B", lines=[dict(line=0, lm_text="vor dem zeichen danach"), dict(line=1, lm_text="ende")], rows=[],
             marks=[dict(row=0, after_word=3, from_page="11", sure="sure")], number="12.", order=None)
    t, notes = lp.present_run([A, B], False, True)
    assert t["A"] == {0: "11", 1: "", 2: "", 3: "text a"} and t["B"][0] == "vor dem zeichen zu s. 12 eins zwei danach" and not notes
    B["marks"] = []
    t, notes = lp.present_run([A, B], False, True)
    assert t["B"] == {0: "vor dem zeichen danach", 1: "ende zu s. 12 eins zwei"} and len(notes) == 1
    t, notes = lp.present_run([A], False, True)                 # the other page is not there: nothing moves
    assert t["A"][1] == "zu s. 12" and len(notes) == 1
    B["marks"] = [dict(row=0, after_word=3, from_page="15", sure="sure")]
    t, notes = lp.present_run([B], False, True)                 # a mark nobody answers is reported
    assert len(notes) == 1 and "calls for text from page 15" in notes[0]


def test_marked_keeps_struck_words_visible():
    used = [e for e in ANS if lp.used(e)]
    t = lp.present_run([dict(name="p", lines=LINES, rows=used, marks=[], number=None, order=None)], "mark", True)[0]["p"]
    assert t[1] == "a ~~b~~ c x y p q d e" and t[3] == "~~weg~~ ~~damit~~ ~~ganz~~"


def test_repeated_position_or_row_does_not_duplicate_ink():
    # Keep two identical words at *different* positions and each source position once.
    lines = [dict(line=0, lm_text="ziel"),
             dict(line=1, lm_text="ein ein zwei"),
             dict(line=2, lm_text="drei")]
    move = dict(row=1, role="insertion", target=dict(row=0, after_word=1), sure="sure")
    t = lp.present(lines, [dict(move, words=[2, 1, 2])], False, True)
    assert t == {0: "ziel ein ein", 1: "zwei", 2: "drei"}
    t = lp.present(lines, [dict(move, continues=[2, 1, 2])], False, True)
    assert t == {0: "ziel ein ein zwei drei", 1: "", 2: ""}

def test_every_word_keeps_its_location():
    used = [e for e in ANS if lp.used(e)]
    P = [dict(name="p", lines=LINES, rows=used, marks=[], number=None, order=None)]
    t, _, src = lp.present_run(P, True, True, sources=True)
    toks = {l["line"]: lp.row_text(l).split() for l in LINES}
    for line, locs in src["p"].items():
        assert t["p"][line] == " ".join(toks[r][x - 1] for _, r, x in locs)
    assert src["p"][1] == [("p", 1, 1), ("p", 1, 3), ("p", 2, 1), ("p", 2, 2), ("p", 5, 1), ("p", 5, 2), ("p", 1, 4), ("p", 1, 5)]


def test_record_carried_to_another_reading_of_the_same_rows():
    old = {0: "a b c d".split(), 1: "x y".split(), 2: "p q r".split()}
    rec = dict(page_number="3", rows=[dict(row=1, role="insertion", target=dict(row=0, after_word=2), sure="sure"),
                                      dict(row=2, words=[2, 3], role="piece", target=dict(row=0, after_word=4), sure="sure"),
                                      dict(row=0, struck=[3], sure="sure")],
               marks=[dict(row=0, after_word=1, from_page="7", sure="sure")])
    same, notes = lp.carry_record(rec, old, old)
    assert same == rec and not notes                                    # to its own reading: the same record
    assert lp.owners("a b c d".split(), "a neu b C1 C2 d".split()) == [1, 1, 2, 3, 3, 4]
    new = {0: "a neu b C1 C2 d".split(), 1: "x y z".split(), 2: "p Q r r2".split()}
    got, notes = lp.carry_record(rec, old, new)
    assert got["rows"][0]["target"] == dict(row=0, after_word=3)        # after "b", which is now the third word
    assert got["rows"][1]["words"] == [2, 3, 4] and got["rows"][1]["target"]["after_word"] == 6
    assert got["rows"][2]["struck"] == [4, 5] and got["marks"][0]["after_word"] == 2 and not notes
    lines = lambda d: [dict(line=r, lm_text=" ".join(w)) for r, w in d.items()]
    P = lambda d, rc: [dict(name="p", lines=lines(d), rows=rc["rows"], marks=[], number=None, order=None)]
    assert lp.present_run(P(old, rec), True, True)[0]["p"] == {0: "a b x y d q r", 1: "", 2: "p"}
    assert lp.present_run(P(new, got), True, True)[0]["p"] == {0: "a neu b x y z d Q r r2", 1: "", 2: "p"}
    gone, notes = lp.carry_record(rec, old, {**new, 2: ["p"]})    # the words of the piece are not in the new reading
    assert "role" not in gone["rows"][1] and len(notes) == 1
    assert lp.present_run(P({**new, 2: ["p"]}, gone), True, True)[0]["p"][2] == "p"


def test_rows_in_the_writers_order_for_the_text_reader():
    import layout_text as lt
    mk = lambda name, texts: [dict(line=i, lm_text=t) for i, t in enumerate(texts)]
    A = dict(name="A", number="11", order=None, marks=[], lines=mk("A", ["zu s. 12", "block eins", "block zwei", "eigener text"]),
             rows=[dict(row=0, role="insertion", target=dict(page="12"), continues=[1, 2], sure="sure")])
    B = dict(name="B", number="12", order=None, lines=mk("B", ["anfang a b", "rand", "", "ende x y stück"]),
             marks=[dict(row=0, after_word=1, from_page="11", sure="sure")],
             rows=[dict(row=1, role="insertion", target=dict(row=3, after_word=0), sure="sure"),
                   dict(row=3, words=[4], role="piece", target=dict(row=0, after_word=3), sure="sure"),
                   dict(row=3, struck=[2], sure="sure")])
    seq, _ = lt.stream([A, B])
    assert seq["A"] == [("A", 3)]                                        # the block is read on the other page
    assert seq["B"] == [("B", 0), ("A", 0), ("A", 1), ("A", 2), ("B", 2), ("B", 1), ("B", 3)]
    assert sorted(seq["A"] + seq["B"]) == sorted((P["name"], l["line"]) for P in (A, B) for l in P["lines"])
    N = lt.notes_for([A, B], {"A": 11, "B": 12})
    assert N[("A", 0)] == ["insertion: read on page 012"] and N[("A", 2)] == ["continues row 00 (insertion)"]
    assert N[("B", 1)] == ['insertion: read in row 03 before the first word ("ende x")']
    assert N[("B", 3)] == ['the words "stück" are part of another row\'s line: read in row 00 after the last word ("a b")', 'struck out by the writer: "x"']
    assert N[("B", 0)] == ['here the writer calls for text from page 11 (after "anfang", before "a b")']


def test_answers_shown_on_another_page_are_sorted_back(tmp_path=None):
    import argparse, json, tempfile, layout_text as lt
    d = tempfile.mkdtemp()
    import os
    os.makedirs(f"{d}/dest/answers")
    json.dump({"011": ["00", "14"], "012": ["00", "p011.01", "p011.02", "01"]}, open(f"{d}/dest/keys.json", "w"))
    json.dump(dict(page=12, rows={"00": dict(best="a"), "p011.02": dict(best="b"), "p013.05": dict(best="x")}), open(f"{d}/dest/answers/p012.json", "w"))
    lt.route(argparse.Namespace(dest=f"{d}/dest", answers=f"{d}/out"))
    assert json.load(open(f"{d}/out/p012.json")) == dict(page=12, rows={"00": dict(best="a")})
    assert json.load(open(f"{d}/out/p011.json")) == dict(page=11, rows={"02": dict(best="b")})      # the key no page file has is left out


def test_carry_refuses_other_rows_and_keeps_the_record_on_the_same_ones():
    import argparse, json, os, tempfile
    d = tempfile.mkdtemp()
    run, old, new = f"{d}/run", f"{d}/old", f"{d}/new"
    for x in (f"{run}/a", f"{run}/b", f"{run}/lines", f"{old}/pages", f"{old}/answers"):
        os.makedirs(x)
    json.dump([dict(name="P1"), dict(name="P2")], open(f"{run}/pages.json", "w"))
    for name in ("P1", "P2"):
        json.dump(dict(lines=[dict(line=0, bbox=[0, 0, 9, 9]), dict(line=1, bbox=[0, 10, 9, 19])]), open(f"{run}/lines/{name}.json", "w"))
        json.dump(dict(lines=[dict(line=0, lm_text="eins zwei drei"), dict(line=1, lm_text="rand")]), open(f"{run}/a/{name}.json", "w"))
    json.dump(dict(lines=[dict(line=0, lm_text="eins neu zwei drei"), dict(line=1, lm_text="rand")]), open(f"{run}/b/P1.json", "w"))
    json.dump(dict(lines=[dict(line=0, lm_text="eins zwei drei")]), open(f"{run}/b/P2.json", "w"))               # a row is gone
    json.dump({"001": "P1", "002": "P2"}, open(f"{old}/pages.json", "w"))
    for key in ("001", "002"):
        open(f"{old}/pages/p{key}.txt", "w").write("PAGE\n\nrow 00 | 1:eins 2:zwei 3:drei\nrow 01 | 1:rand\n")
        json.dump(dict(rows=[dict(row=1, role="insertion", target=dict(row=0, after_word=1), sure="sure")]), open(f"{old}/answers/p{key}.json", "w"))
    n = lp.carry(argparse.Namespace(run=run, out=new, source=old, sub="b", only=None, pages=None))
    assert n == 1 and not os.path.exists(f"{new}/answers/p002.json")
    assert json.load(open(f"{new}/answers/p001.json"))["rows"][0]["target"] == dict(row=0, after_word=2)
    assert lp.apply(argparse.Namespace(run=run, out=new, sub="b", only=None, pages=None, to=None)) == 1
    assert json.load(open(f"{run}/b_layout_layers/P1.json"))["lines"][0]["corrected"]["text"] == "eins neu rand zwei drei"


def test_partial_routing_does_not_invent_answers_for_missing_pages():
    import argparse, json, tempfile, layout_text as lt
    from pathlib import Path
    with tempfile.TemporaryDirectory() as d:
        dest, output = Path(d) / "text", Path(d) / "routed"
        answers = dest / "answers"
        answers.mkdir(parents=True)
        (dest / "keys.json").write_text(json.dumps({"010": ["01"], "011": ["00"], "012": ["p011.02"], "013": []}))
        (answers / "p012.json").write_text(json.dumps({"page": 12, "rows": {"p011.02": {"best": "eins"}}}))
        (answers / "p013.json").write_text(json.dumps({"page": 13, "rows": {}}))
        lt.route(argparse.Namespace(dest=dest, answers=output))
        # passes look uses the existence of files to decide which page images to send.
        assert not (output / "p010.json").exists()
        assert json.loads((output / "p011.json").read_text())["rows"] == {"02": {"best": "eins"}}
        assert json.loads((output / "p012.json").read_text())["rows"] == {}
        assert json.loads((output / "p013.json").read_text())["rows"] == {}


def _two_pages_numbered_33():
    old = dict(name="old", number="033.", lines=[dict(line=0, lm_text="cancelled")],
               rows=[dict(row=0, struck="all")], marks=[], order=None)
    new = dict(name="new", number="33", lines=[dict(line=0, lm_text="before after")],
               rows=[], marks=[dict(row=0, after_word=1, from_page="40")], order=None)
    extra = dict(name="extra", number="40", lines=[dict(line=0, lm_text="inserted")],
                 rows=[dict(row=0, role="insertion", target=dict(page="33"))], marks=[], order=None)
    return old, new, extra


def test_reused_number_ignores_a_cancelled_page_in_both_orders():
    import layout_text as lt
    old, new, extra = _two_pages_numbered_33()
    for pages in ([old, new, extra], [new, old, extra]):
        for struck in (False, True, "mark"):
            words, notes, origins = lp.present_run(pages, struck, True, sources=True)
            assert words["new"][0] == "before inserted after" and not words["extra"][0]
            assert origins["new"][0][1] == ("extra", 0, 1)
            assert not notes
        assert lt.stream(pages)[0]["new"] == [("new", 0), ("extra", 0)]
        assert lt.notes_for(pages, {"old": 29, "new": 35, "extra": 42})["extra", 0] == ["insertion: read on page 035"]


def test_ambiguous_number_does_not_move_or_claim_a_destination():
    import layout_text as lt
    old, new, extra = _two_pages_numbered_33()
    old["rows"] = [dict(row=0, struck=[])]
    for pages in ([old, new, extra], [new, old, extra]):
        words, notes = lp.present_run(pages, False, True)
        assert words["extra"][0] == "inserted"
        assert any("ambiguous" in note for note in notes)
        assert "read on page" not in lt.notes_for(pages, {"old": 29, "new": 35, "extra": 42})["extra", 0][0]


def test_cancelled_only_and_unreadable_numbers_are_not_targets():
    old, new, extra = _two_pages_numbered_33()
    assert lp.present_run([old, extra], False, True)[0]["extra"][0] == "inserted"
    new["number"] = "?"
    extra["rows"][0]["target"]["page"] = "?"
    assert lp.present_run([new, extra], False, True)[0]["extra"][0] == "inserted"


def test_explicit_cancellation_survives_carry_and_both_loaders():
    import argparse, json, tempfile, layout_text as lt
    from pathlib import Path
    old, new, extra = _two_pages_numbered_33()
    old.update(rows=[], cancelled=True)  # a page number or other stray ink can survive the strike
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "layout/answers").mkdir(parents=True)
        (root / "reading").mkdir()
        (root / "pages.json").write_text(json.dumps([dict(name=P["name"]) for P in (old, new, extra)]))
        for i, P in enumerate((old, new, extra), 1):
            (root / "reading" / (P["name"] + ".json")).write_text(json.dumps(dict(lines=P["lines"])))
            A = dict(page_number=P["number"], rows=[dict(e, sure="sure") for e in P["rows"]],
                     marks=[dict(m, sure="sure") for m in P["marks"]], cancelled=P.get("cancelled", False))
            record, _ = lp.carry_record(A, {0: ["x"]}, {0: ["x"]})
            (root / "layout/answers" / f"p{i:03}.json").write_text(json.dumps(record))
        pages, nums = lt.load(td, "reading", str(root / "layout"))
        assert lt.notes_for(pages, nums)["extra", 0] == ["insertion: read on page 002"]
        lp.apply(argparse.Namespace(run=td, out=str(root / "layout"), sub="reading", only=None, pages=None, to=None))
        new_out = json.loads((root / "reading_layout_layers/new.json").read_text())
        assert new_out["lines"][0]["corrected"]["text"] == "before inserted after"
