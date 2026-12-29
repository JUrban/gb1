"""Applying a collator's edit list to the running text (scripts/ms1927/collate.py)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts", "ms1927"))
import collate as C


def toks(*rows):
    """rows: (row number, "word word ~~struck~~ ...") in the writer's order"""
    out = []
    for r, text in rows:
        for k, w in enumerate(text.split(), 1):
            out.append(dict(text=w.strip("~"), row=r, k=k, struck=w.startswith("~~")))
    return out


def edit(row, op, where, text="", cert=90):
    return dict(row=row, op=op, where=where, text=text, cert=cert, seen="", src="test")


def text(T):
    return " ".join(("~~" + t["text"] + "~~") if t["struck"] else t["text"] for t in T)


BASE = [(3, "wenn von der Formel"), (4, "ab ~~nun~~ gilt ¤ also")]


def test_insert_delete_replace_address_words_by_row_and_number():
    T, skipped = C.apply(toks(*BASE), [edit(3, "insert", "after 2", "nun"), edit(3, "delete", "4"), edit(4, "replace", "1", "aber")])
    assert text(T) == "wenn von nun der aber ~~nun~~ gilt ¤ also" and not skipped


def test_addresses_stay_valid_after_earlier_edits():
    T, _ = C.apply(toks(*BASE), [edit(3, "delete", "1"), edit(3, "insert", "after 3", "die"), edit(3, "insert", "after 3", "ganze"), edit(3, "replace", "4", "Formeln")])
    assert text(T) == "von der die ganze Formeln ab ~~nun~~ gilt ¤ also"


def test_struck_valid_and_struck_writing_inside_an_insertion():
    T, _ = C.apply(toks(*BASE), [edit(4, "valid", "2"), edit(4, "struck", "3"), edit(3, "insert", "after 0", "~~so ist~~ und")])
    assert text(T) == "~~so~~ ~~ist~~ und wenn von der Formel ab nun ~~gilt~~ ¤ also"
    assert C.wordlist(T) == C.S.words("und wenn von der Formel ab nun ¤ also")


def test_formula_takes_the_place_of_the_mark():
    T, _ = C.apply(toks(*BASE), [edit(4, "formula", "4", "a + b = c")])
    assert text(T) == "wenn von der Formel ab ~~nun~~ gilt $a + b = c$ also"
    assert C.wordlist(T) == C.wordlist(toks(*BASE))          # for the word count a formula read is still one formula mark


def test_move_and_new_go_to_another_row():
    T, _ = C.apply(toks(*BASE), [edit(4, "move", "5", "after r03:1"), edit(0, "new", "after r03:4", "hier")])
    assert text(T) == "wenn also von der Formel hier ab ~~nun~~ gilt ¤"


def test_several_moves_to_one_place_stand_in_the_order_of_the_edit_list():
    # the adviser's case (advice/adviser/51-columns): fragments of a left column, all sent after the same word
    rows = [(0, "Seite"), (3, "eins"), (5, "zwei"), (6, "drei rechts"), (7, "vier")]
    e = [edit(3, "move", "1", "after r00:1"), edit(5, "move", "1", "after r00:1"), edit(6, "move", "1", "after r00:1"), edit(7, "move", "1", "after r00:1")]
    T, skipped = C.apply(toks(*rows), e, moves={"order"})
    assert text(T) == "Seite eins zwei drei vier rechts" and not skipped
    assert text(C.apply(toks(*rows), e, moves=())[0]) == "Seite vier drei zwei eins rechts"   # without it: as the pages were built until 26 Dec 2026
    assert text(C.apply(toks(*rows), e)[0]) == "Seite eins zwei drei vier rechts"               # the default has it
    # a new piece of writing between two moves keeps its place in the list too
    e = [edit(3, "move", "1", "after r00:1"), edit(4, "new", "after r00:1", "neu"), edit(5, "move", "1", "after r00:1")]
    T, _ = C.apply(toks(*rows), e, moves={"order"})
    assert text(T) == "Seite eins neu zwei drei rechts vier"


def test_an_insertion_into_moved_words_does_not_break_the_order_of_later_moves():
    rows = [(0, "Seite"), (3, "eins"), (5, "zwei"), (6, "drei")]
    e = [edit(3, "move", "1", "after r00:1"), edit(3, "insert", "after 1", "dazu"), edit(5, "move", "1", "after r00:1"), edit(6, "move", "1", "after r00:1")]
    T, _ = C.apply(toks(*rows), e, moves={"order"})
    assert text(T) == "Seite eins dazu zwei drei"


def test_text_inserted_behind_a_moved_word_stays_in_its_row_whichever_edit_comes_first():
    # two columns: the first word of rows 7 and 8 belongs to the left column, what is added behind it to the right one
    rows = [(0, "Seite"), (7, "links rechts weiter"), (8, "unten mehr")]
    mv, ins = edit(7, "move", "1", "after r00:1"), edit(7, "insert", "after 1", "dazu")
    for e in ([mv, ins], [ins, mv]):
        assert text(C.apply(toks(*rows), e)[0]) == "Seite links dazu rechts weiter unten mehr"           # default (no `stay`): it goes with the word
        assert text(C.apply(toks(*rows), e, moves={"stay"})[0]) == "Seite links rechts weiter unten mehr".replace("rechts", "dazu rechts")
    # before word one, which is moved: stays as well; two such insertions keep the order of the list
    e = [mv, edit(7, "insert", "after 0", "vorn"), edit(7, "insert", "after 1", "dazu")]
    assert text(C.apply(toks(*rows), e, moves={"stay"})[0]) == "Seite links vorn dazu rechts weiter unten mehr"
    # between two words that both move: goes with them under either rule
    e = [edit(7, "insert", "after 1", "mitten"), edit(7, "move", "1-2", "after r08:2")]
    for m in ((), {"stay"}):
        assert text(C.apply(toks(*rows), e, moves=m)[0]) == "Seite weiter unten mehr links mitten rechts"
    # the row held only the word moved (the adviser's page 119: the right column was not read at all): what is
    # inserted is all that stands there now, behind the row above; two such insertions in the order of the list
    rows = [(0, "Seite"), (6, "oben"), (7, "links"), (8, "unten")]
    for e in ([mv, ins], [ins, mv]):
        assert text(C.apply(toks(*rows), e, moves={"stay"})[0]) == "Seite links oben dazu unten"
        assert text(C.apply(toks(*rows), e)[0]) == "Seite links dazu oben unten"
    assert text(C.apply(toks(*rows), [mv, ins, edit(7, "insert", "after 1", "noch")], moves={"stay"})[0]) == "Seite links oben dazu noch unten"
    # no row above of which something is left: it goes with the word
    rows = [(7, "links"), (8, "unten ende")]
    assert text(C.apply(toks(*rows), [edit(7, "move", "1", "after r08:2"), ins], moves={"stay"})[0]) == "unten ende links dazu"


def test_new_writing_keeps_the_row_its_line_names_when_that_row_is_a_frame():
    rows = [(0, "Seite"), (3, "drei"), (6, "sechs")]
    e = [edit(3, "new", "after r00:1", "neu"), edit(6, "new", "after r00:1", "noch")]
    T, _ = C.apply(toks(*rows), e, rows=(0, 3, 6), moves=())
    assert text(T) == "Seite neu noch drei sechs" and [t["row"] for t in T if t.get("new")] == [0, 0]      # without it: the row of the place
    assert [t["row"] for t in C.apply(toks(*rows), e, rows=(0, 3, 6))[0] if t.get("new")] == [3, 6]         # the default has it
    T, _ = C.apply(toks(*rows), e, rows=(0, 3, 6), moves={"source"})
    assert text(T) == "Seite neu noch drei sechs" and [t["row"] for t in T if t.get("new")] == [3, 6]      # same order, own rows
    T, _ = C.apply(toks(*rows), [edit(9, "new", "after r00:1", "neu")], rows=(0, 3, 6), moves={"source"})
    assert [t["row"] for t in T if t.get("new")] == [0]                                                     # row 9 is no frame: the row of the place


def test_an_edit_without_its_word_is_reported_and_changes_nothing():
    T, skipped = C.apply(toks(*BASE), [edit(7, "delete", "2"), edit(4, "move", "1", "somewhere")])
    assert text(T) == text(toks(*BASE)) and len(skipped) == 2


def test_rejected_move_leaves_the_exact_prior_order_including_insertions():
    prior = [edit(3, "insert", "after 2", "auch"), edit(4, "valid", "2")]
    expected, _ = C.apply(toks(*BASE), prior)
    for target in ("after r99:1", "after r03:1"):
        bad = edit(3, "move", "1-2", target)
        result, skipped = C.apply(toks(*BASE), prior + [bad])
        assert skipped == [bad]
        assert result == expected


def test_every_formula_of_the_key_is_counted_and_a_page_without_edits_is_still_collated(tmp_path=None):
    import tempfile
    from unittest.mock import patch
    with patch.object(C, "a", C.Ctx()), patch.object(C, "block_pages", return_value=["one"]):
        C.a.fkey = {"1": [("m", "u"), ("w", "eins"), ("m", "v"), ("w", "zwei"), ("m", "w")]}
        rows = [dict(row=1, k=k, text=x, struck=False) for k, x in enumerate(["eins", "$v$", "zwei"], 1)]
        st, _ = C.formulas(1, {"one": rows}, {"one"})
        assert (st["n"], st["exact"], st["unread"], st["extra"]) == (3, 1, 2, 0)
        C.a.fkey = {"1": [("w", "eins"), ("m", "v"), ("w", "zwei"), ("w", "drei"), ("w", "vier"), ("w", "fuenf")]}
        rows = [dict(row=1, k=k, text=x, struck=False) for k, x in enumerate(["eins", "$v$", "zwei", "$z$", "drei", "vier", "fuenf"], 1)]
        st, _ = C.formulas(1, {"one": rows}, {"one"})
        assert (st["n"], st["exact"], st["unread"], st["extra"]) == (1, 1, 0, 1)
    with tempfile.TemporaryDirectory() as root, patch.object(C, "a", C.Ctx()):
        C.a.names = ["one"]; C.a.mapping = {"one": 1}
        os.makedirs(os.path.join(root, "page001"))
        open(os.path.join(root, "page001", "edits.tsv"), "w").write("row\top\twhere\ttext\tcert\tseen\n")
        assert C.all_edits([root]) == {"one": []}


def test_text_for_a_row_in_which_nothing_was_read_goes_after_the_row_above():
    base = toks((3, "wenn von"), (6, "ab gilt"))
    frames = {1, 2, 3, 4, 5, 6}
    T, skipped = C.apply(base, [edit(5, "insert", "after 0", "und so"), edit(4, "formula", "1", "a = b"), edit(1, "insert", "after 0", "erstens")], frames)
    assert text(T) == "erstens wenn von $a = b$ und so ab gilt" and not skipped
    T, skipped = C.apply(base, [edit(3, "formula", "7", "a = b")], frames)  # a row with words, but no such word: still refused
    assert text(T) == "wenn von ab gilt" and len(skipped) == 1
    T, skipped = C.apply(base, [edit(9, "insert", "after 0", "und"), edit(3, "move", "1", "after r09:1")], frames)   # no such frame
    assert text(T) == "wenn von ab gilt" and len(skipped) == 2


def test_an_edit_addresses_only_words_of_its_own_page():
    """A list can hold rows of another page (taken in at the writer's mark) with the same row and word numbers."""
    T = [dict(text="eins", row=3, k=1, struck=False, pg="A"), dict(text="fremd", row=3, k=1, struck=False, pg="B"),
         dict(text="zwei", row=3, k=2, struck=False, pg="A")]
    e = [dict(row=3, op="replace", where="1", text="neu", cert=90, seen="", src="x:1"), dict(row=3, op="insert", where="after 2", text="dazu", cert=90, seen="", src="x:2")]
    out, sk = C.apply(T, e, {3}, page="B")
    assert [t["text"] for t in out] == ["eins", "neu", "dazu", "zwei"] and not sk       # page B has no word 2 in row 3: after its last word before that, as for any row
    out, sk = C.apply(T, e, {3}, page="A")
    assert [t["text"] for t in out] == ["neu", "fremd", "zwei", "dazu"] and not sk and out[-1]["pg"] == "A"
    out, sk = C.apply(T, [dict(row=3, op="delete", where="1", text="", cert=90, seen="", src="x:3")], {3}, page="C")
    assert [t["text"] for t in out] == ["eins", "fremd", "zwei"] and len(sk) == 1


def test_a_pages_edits_follow_its_words_into_the_text_of_the_page_that_took_them():
    C.a.run = "synthetic"; C.a.lists_of = "synthetic"
    C.a.lists = {"A": [dict(text="a1", row=0, k=1, struck=False, pg="A"), dict(text="b5", row=5, k=1, struck=False, pg="B"), dict(text="a2", row=5, k=1, struck=False, pg="A")],
                 "B": [dict(text="b0", row=0, k=1, struck=False, pg="B")]}
    C.a.holders = {"B": ["A"]}; rows = C.page_rows; C.page_rows = lambda n: {0, 5}
    try:
        ED = {"B": [dict(row=5, op="replace", where="1", text="B5", cert=90, seen="", src="b:1"), dict(row=0, op="replace", where="1", text="B0", cert=90, seen="", src="b:2"),
                    dict(row=7, op="delete", where="1", text="", cert=90, seen="", src="b:3")]}
        out, sk, there = C.apply_pages(ED)
        assert [t["text"] for t in out["A"]] == ["a1", "B5", "a2"] and [t["text"] for t in out["B"]] == ["B0"]
        assert there == {"b:1": "A"} and [e["src"] for e in sk["B"]] == ["b:3"]
        assert [t["text"] for t in C.a.lists["A"]] == ["a1", "b5", "a2"]                     # the run's own lists are not changed
    finally:
        C.page_rows = rows; C.a.lists_of = None


def test_what_was_added_to_words_goes_with_them_when_they_are_moved():
    T = [dict(text=w, row=r, k=k, struck=False) for r, k, w in [(0, 1, "kopf"), (2, 1, "aber"), (2, 2, "ersichtlich"), (2, 3, "rest"), (1, 1, "oben")]]
    E = [dict(row=2, op="insert", where="after 0", text="ist", cert=90, seen="", src="x:1"), dict(row=2, op="insert", where="after 2", text="~~weg~~ dazu", cert=90, seen="", src="x:2"),
         dict(row=2, op="insert", where="after 3", text="bleibt", cert=90, seen="", src="x:3"), dict(row=2, op="move", where="1-2", text="after r01:1", cert=90, seen="", src="x:4")]
    out, sk = C.apply(T, E, {0, 1, 2})
    assert [t["text"] for t in out] == ["kopf", "rest", "bleibt", "oben", "ist", "aber", "ersichtlich", "weg", "dazu"] and not sk
    out, sk = C.apply(T, E[:3] + [dict(E[3], where="2")], {0, 1, 2})                  # only word 2 moved: the word added before the row stays
    assert [t["text"] for t in out] == ["kopf", "ist", "aber", "rest", "bleibt", "oben", "ersichtlich", "weg", "dazu"] and not sk


def test_mixed_coverage_follows_the_photographed_page_including_marks_and_words():
    T = [dict(pg="B", row=2, k=1, text="eins¤", struck=False),
         dict(pg="B", row=2, k=2, text="$x$", struck=False),
         dict(row=3, k=1, text="zwei", struck=False)]
    for pages, expected in [({"A"}, [False, False, False, True]), ({"B"}, [True, True, True, False]),
                            ({"A", "B"}, [True]*4)]:
        assert [x[3] for x in C.mixed_reading(["A"], {"A": T}, pages)] == expected


def test_a_formula_in_another_block_is_scored_once_without_a_dummy_packet():
    from unittest.mock import patch
    with patch.object(C, "a", C.Ctx()), patch.object(C, "page_rows", return_value={1}):
        a = C.a
        a.run = a.lists_of = "synthetic"
        a.names = ["A", "B"]
        a.mapping = {"A": 1, "B": 2}
        a.nums = [1, 2]
        a.lists = {"A": [dict(pg="B", row=1, k=1, text="¤", struck=False)],
                   "B": [dict(pg="B", row=2, k=1, text="eins", struck=False)]}
        a.holders = {"B": ["A"]}
        a.refnc = {1: "¤", 2: "eins"}
        a.ref = [dict(page=n, text=a.refnc[n]) for n in a.nums]
        a.fkey = {"1": [("m", "x")], "2": [("w", "eins")]}
        assert C.tally(1, {"A": []}, 0)[0]["fn"] == 0
        assert C.tally(1, {"B": []}, 0)[0]["fun"] == 1
        for ED in ({"B": [edit(1, "formula", "1", "$x$")]},
                   {"A": [], "B": [edit(1, "formula", "1", "$x$")]}):
            first, a_kinds, _ = C.tally(1, ED, 0)
            second, b_kinds, _ = C.tally(2, ED, 0)
            assert first["fn"] == first["fx"] == 1
            assert second["fn"] == 0
            assert first["edits"] + second["edits"] == 1
            assert sum(a_kinds["formula"].values()) == 1
            assert sum(b_kinds["formula"].values()) == 0


def split_layout():
    """Move words 1 and 3 of B into A. Keep word 2 on B."""
    import layout_pass
    pages = [dict(name="A", number=1, lines=[dict(line=0, lm_text="alpha")], rows=[],
                  marks=[dict(row=0, after_word=1, from_page=2)]),
             dict(name="B", number=2, lines=[dict(line=0, lm_text="beta"), dict(line=5, lm_text="x y z")],
                  rows=[dict(row=5, role="piece", words=[1, 3], target=dict(page=1))], marks=[])]
    text, notes, src = layout_pass.present_run(pages, "mark", True, sources=True)
    assert not notes and text == {"A": {0: "alpha x z"}, "B": {0: "beta", 5: "y"}}
    return {n: [dict(pg=p, row=r, k=k, text=w, struck=False)
                for i, line in T.items() for w, (p, r, k) in zip(line.split(), src[n][i])]
            for n, T in text.items()}


def test_range_across_two_holders_is_never_partly_applied():
    from unittest.mock import patch
    with patch.object(C, "a", C.Ctx()), patch.object(C, "page_rows", return_value={0, 5}):
        C.a.run = C.a.lists_of = "synthetic"
        C.a.lists = split_layout()
        C.a.holders = {"B": ["A"]}
        for op in ("delete", "replace", "struck", "valid", "move"):
            e = edit(5, op, "1-3", "after r00:1" if op == "move" else "new")
            out, skipped, placed = C.apply_pages({"B": [e]})
            assert skipped["B"] == [e] and not placed
            assert {**C.a.lists, **out} == C.a.lists
        e = edit(5, "delete", "2")
        out, skipped, _ = C.apply_pages({"B": [e]})
        assert text(out["B"]) == "beta" and not skipped["B"]


def test_foreign_move_does_not_invent_an_empty_destination():
    from unittest.mock import patch
    with patch.object(C, "a", C.Ctx()), patch.object(C, "page_rows", return_value={0, 5}):
        C.a.run = C.a.lists_of = "synthetic"
        C.a.lists = split_layout()
        C.a.holders = {"B": ["A"]}
        for e in (edit(5, "move", "1", "after r00:1"), edit(5, "move", "1", "after r05:2")):
            out, skipped, placed = C.apply_pages({"B": [e]})
            assert skipped["B"] == [e] and not placed
            assert {**C.a.lists, **out} == C.a.lists


def test_explicit_running_lists_can_route_an_edit_without_global_run_state():
    from unittest.mock import patch
    with patch.object(C, "a", C.Ctx()), patch.object(C, "page_rows", return_value={0, 5}):
        pages = split_layout()
        out, skipped, placed = C.apply_pages({"B": [edit(5, "replace", "3", "neu")]}, lists=pages)
        assert not skipped["B"] and placed == {"test": "A"}
        assert text(out["A"]) == "alpha x neu"
        assert text(pages["A"]) == "alpha x z"


def test_before_first_follows_physical_word_one_on_a_split_row():
    from unittest.mock import patch
    with patch.object(C, "a", C.Ctx()), patch.object(C, "page_rows", return_value={0, 5}):
        pages = split_layout()
        for e in (edit(5, "insert", "after 0", "vor"), edit(0, "new", "after r05:0", "vor")):
            out, skipped, placed = C.apply_pages({"B": [e]}, lists=pages)
            assert not skipped["B"] and placed == {"test": "A"}
            assert text(out["A"]) == "alpha vor x z" and text(out["B"]) == "beta y"
            assert out["A"][1]["pg"] == "B" and out["A"][1]["anchor"] == (5, 0)
            assert text(pages["A"]) == "alpha x z"


def test_quote_matches_the_full_phrase_at_its_physical_source():
    row = dict(line=10, lm_text="das leise das , springt", layout_sources=[
        ("A", 10, 1), ("A", 10, 2), ("B", 20, 1), ("B", 20, 2), ("B", 20, 3)])
    address = lambda phrase: C.doubt_address("A", row, phrase, "über")
    assert address("das leise") == ("A", 10, True)
    assert address("das ^ springt") == ("B", 20, True)
    assert address("springt über") == ("B", 20, True)
    assert address("das") == ("A", 10, False)
    assert address("springt fehlt") == ("A", 10, False)
    assert address("¤") == ("A", 10, False)
    row["layout_sources"].pop()
    assert address("das springt") == ("A", 10, False)


def test_packet_note_does_not_fill_gaps_between_indices():
    assert C.word_numbers([2]) == "word 2"
    assert C.word_numbers([2, 3]) == "words 2-3"
    assert C.word_numbers([1, 3, 5, 6, 8]) == "words 1, 3, 5-6, 8"


def test_machine_confidences_keep_the_original_population_after_collation():
    import indicators as I
    raw = dict(rows=1, words=3, passes=0, H=1, M=1, L=0, U=1, sum_p=1.75)
    for count in (1, 3, 10):
        old = dict(raw, words=count, collated={"applied": 3})
        new = dict(old, confidence_words=3)
        assert I.line("demo", old) == I.line("demo", new) == I.line("demo", raw)
        assert "mean p 0.583" in I.line("demo", old)
    try:
        I.confidence_words(dict(raw, confidence_words=5))
    except ValueError:
        pass
    else:
        raise AssertionError("inconsistent confidence counts")


def test_formula_and_unchanged_fragments_keep_separate_confidence():
    from unittest.mock import patch
    from edition import machine
    with patch.object(machine, "cased", side_effect=lambda t: t):
        for raw, expected in (("¤beta", "$u$ ⟨…⟩"), ("beta¤", "⟨…⟩ $u$"),
                              ("alpha¤beta", "⟨…⟩ $u$ ⟨…⟩"), ("¤.", "$u$."),
                              ("¤,", "$u$,"), ("¤", "$u$")):
            src = [dict(pg="B", row=2, k=1, text=raw, struck=False)]
            calls = []
            def lookup(t):
                calls.append((t["pg"], t["row"], t["k"], t["text"]))
                return dict(tok=raw, cls="U")
            out, skipped = C.apply(src, [edit(2, "formula", "1", "$u$", cert=99)], page="B")
            assert not skipped
            assert C.collated_text(out, lookup) == expected
            assert all(x == ("B", 2, 1, raw) for x in calls)
            assert len(calls) == int("beta" in raw) + int("alpha" in raw)
            assert [x["cert"] for x in out if "cert" in x] == [99]
            assert all(x["pg"] == "B" for x in out)
            assert "cert" not in src[0] and src[0]["text"] == raw


def test_uncertain_formula_does_not_demote_an_unchanged_word():
    from unittest.mock import patch
    from edition import machine
    with patch.object(machine, "cased", side_effect=lambda t: t):
        out, skipped = C.apply(toks((2, "alpha¤.")), [edit(2, "formula", "1", "x + y", cert=70)])
        assert not skipped
        assert C.collated_text(out, lambda t: dict(tok=t["text"], cls="H")) == "alpha [$x + y$?]."


def test_struck_text_is_shown_only_on_request_and_as_whole_runs():
    from unittest.mock import patch
    from edition import machine
    toks = [dict(row=1, k=1, text="alpha", struck=False), dict(row=1, k=2, text="beta", struck=True),
            dict(row=1, k=3, text="gamma,", struck=True), dict(row=1, k=4, text="delta", struck=False),
            dict(row=2, k=1, text="$x$", struck=True, cert=90), dict(row=2, k=2, text="omega.", struck=False)]
    look = lambda t: dict(tok=t["text"], cls="H")
    with patch.object(machine, "cased", side_effect=lambda t: t):
        assert C.collated_text(toks, look) == "alpha delta omega."
        assert C.collated_text(toks, look, struck=True) == "alpha ~~beta gamma,~~ delta ~~$x$~~ omega."
        gaps = [dict(row=1, k=1, text="a", struck=False), dict(row=1, k=2, text="b", struck=True), dict(row=1, k=3, text="c", struck=False)]
        unread = lambda t: dict(tok=t["text"], cls="U")
        assert C.collated_text(gaps, unread) == "⟨…⟩"
        assert C.collated_text(gaps, unread, struck=True) == "⟨…⟩ ~~⟨…⟩~~ ⟨…⟩"
        stop = [dict(row=1, k=1, text="a", struck=True), dict(row=1, k=2, text=".", struck=False, cert=90, fragment_of=dict(k=2, text="¤."))]
        assert C.collated_text(stop, look, struck=True) == "~~a~~."


def test_a_word_the_image_reader_called_unsure_is_printed_as_doubtful():
    from unittest.mock import patch
    from edition import machine
    toks = [dict(row=1, k=i + 1, text=w, struck=False) for i, w in enumerate(["eins", "zwei", "drei", "vier"])]
    src = {"eins": ("M", "K- | unsure"), "zwei": ("H", "K+ | unsure"), "drei": ("M", "K- | unchecked"), "vier": ("U", "C | unsure")}
    look = lambda t: dict(tok=t["text"], cls=src[t["text"]][0], source=src[t["text"]][1])
    with patch.object(machine, "cased", side_effect=lambda t: t):
        assert C.collated_text(toks, look) == "[eins?] [zwei?] drei ⟨…⟩"


def test_inline_formula_is_opaque_to_strikes_and_spacing():
    from tempfile import TemporaryDirectory
    from pathlib import Path
    from ms1927.running_text import running

    with TemporaryDirectory() as d:
        path = Path(d) / "synthetic.md"
        preface = "| quoted in a table | ## Running German text |\n\n"
        path.write_text(preface, encoding="utf-8")
        assert running(path) is None
        header = preface + "## Running German text (collated)\n\nExplanation.\n\n"
        def extract(value):
            path.write_text(header + value + "\n", encoding="utf-8")
            return running(path)
        for math in (r"$a~~b~~c$", r"$a~~b$", r"$\text{a  b}$", r"$\text{⟨…⟩ ⟨…⟩}$",
                     r"$x\ ,y$", r"$x  ;  y$", r"$a\$  ~~b$"):
            for certainty in (79, 80):
                live = C.new_toks(math, 1, certainty)
                gone = C.new_toks("~~" + math + "~~", 2, certainty)
                assert [t["text"] for t in live + gone] == [math, math]
                assert [t["struck"] for t in live + gone] == [False, True]
                shown = math if certainty == 80 else f"[{math}?]"
                for ts in (live + gone, gone + live):
                    page = C.collated_text(ts, lambda _: None, struck=True)
                    assert extract(page) == C.collated_text(ts, lambda _: None) == shown
                assert extract(math + " ~~weg~~ weiter.") == math + " weiter."
                assert extract("~~" + math + "~~ weiter.") == "weiter."
        assert extract("⟨…⟩ ~~aus~~ ⟨…⟩  .") == "⟨…⟩."
        assert extract("~~alles~~") == ""
        assert extract(r"$a\$  ~~b$ ~~weg~~ .") == r"$a\$  ~~b$."


def test_a_long_formula_that_a_second_reader_typed_otherwise_is_printed_as_doubtful():
    tok = lambda text, **kw: dict(dict(text=text, row=1, k=None, struck=False, cert=92), **kw)
    same = tok("$(x)(A(x) \\to B(x))$", second=dict(text="$(x) (A(x) \\to B(x))$", same=True))
    other = tok("$(x)(A(x) \\to B(x))$", second=dict(text="$(y)(A(y) \\to B(y))$", same=False))
    none = tok("$(x)(A(x) \\to B(x))$", second=dict(text=None, same=False))
    short = tok("$\\mathfrak{F}$", second=dict(text="$F$", same=False))
    unread = tok("$(x)(A(x) \\to B(x))$")
    text = lambda t: C.collated_text([t], lambda _: None)
    assert text(same) == "$(x)(A(x) \\to B(x))$" and text(unread) == "$(x)(A(x) \\to B(x))$"
    assert text(other) == "[$(x)(A(x) \\to B(x))$?]" and text(none) == "[$(x)(A(x) \\to B(x))$?]"
    assert text(short) == "$\\mathfrak{F}$"              # a single capital: the second reader's alphabet is no evidence


def test_the_second_reading_is_paired_with_the_first_row_by_row():
    import formula_check as F
    tok = lambda text, row, **kw: dict(dict(text=text, row=row, k=None, struck=False, cert=90), **kw)
    first = [tok("wenn", 1), tok("$a + b = c$", 1), tok("und", 1), tok("$(x) A(x)$", 1), tok("$n'$", 2), tok("$a \\to b$", 3, struck=True)]
    second = [tok("$(x) A(x)$", 1), tok("$a + b = d$", 1)][::-1] + [tok("$m$", 4)]
    cnt, extra = F.compare(first, second, "P")
    assert first[1]["second"] == dict(text="$a + b = d$", same=False) and first[3]["second"] == dict(text="$(x) A(x)$", same=True)
    assert first[4]["second"] == dict(text=None, same=False) and "second" not in first[5] and "second" not in first[0]
    assert extra == [dict(pg="P", row=4, text="$m$")] and cnt[("4-10", "same")] == 1 and cnt[("4-10", "different")] == 1



def test_braces_that_print_nothing_do_not_make_two_readings_of_one_formula():
    import formula_check as F
    tok = lambda text, row, **kw: dict(dict(text=text, row=row, k=None, struck=False, cert=90), **kw)
    first = [tok("$(x) A(x) \\to B \\vee C$", 1), tok("$\\overline{A} \\vee B$", 2), tok("$a_{n+1} = b$", 3)]
    second = [tok("$(x) {A(x) \\to B} \\vee C$", 1), tok("$\\overline{A \\vee B}$", 2), tok("$a_n{+1} = b$", 3)]
    cnt, _ = F.compare(first, second, "P")
    assert first[0]["second"]["same"] and cnt["same, but for braces that print nothing"] == 1                 # a group that is no command's argument
    assert not first[1]["second"]["same"] and not first[2]["second"]["same"]                                   # what a bar or an index reaches is ink
    os.environ["GB_SAME_AS_PRINTED"] = "0"
    try:
        cnt, _ = F.compare(first, second, "P")
        assert not first[0]["second"]["same"] and cnt["same, but for braces that print nothing"] == 0         # as the pages were built before
    finally:
        del os.environ["GB_SAME_AS_PRINTED"]


def test_the_same_signs_divided_differently_are_one_reading():
    import formula_check as F
    tok = lambda text, row, k=None, **kw: dict(dict(text=text, row=row, k=k, struck=False, cert=90), **kw)
    def lists():
        first = [tok("so", 1, 1), tok("$A \\to B \\quad C \\vee D$", 1, 2), tok("und", 1, 3),             # one formula; the second reader: two
                 tok("$\\mathfrak{a} = b$", 2, 1), tok("$c + d$", 2, new=True), tok("ist", 2, 2),             # two pieces; the second reader: one
                 tok("$x + y = z$", 3, 1),                                                                  # the second reader's pieces say something else
                 tok("$p \\to q \\to r$", 4, 1), tok("$u \\to v \\to w$", 5, 1), tok("$f(a) = b + c$", 6, 1)]
        second = [tok("so", 1, 1), tok("$A \\to B$", 1, 2), tok("$C \\vee D$", 1, new=True), tok("und", 1, 3),
                  tok("$\\mathfrak{a} = b \\quad c + d$", 2, 1), tok("ist", 2, 2),
                  tok("$x + y$", 3, 1), tok("$= w$", 3, new=True),
                  tok("$p \\to q$", 4, 1), tok("wobei", 4, new=True), tok("$\\to r$", 4, new=True),        # a word between the pieces
                  tok("$u \\to v$", 5, 1), tok("$\\to w$", 5, 2),                                           # the piece has a mark of its own
                  tok("$f(a) = b$", 6, 1), tok("$+ c$", 6, new=True), tok("$g$", 6, new=True)]              # one piece too many: not the same
        return first, second
    first, second = lists(); cnt, extra = F.compare(first, second, "P")
    assert first[1]["second"] == dict(text="$A \\to B$ $C \\vee D$", same=True, divided=dict(first=1, second=2))
    assert first[3]["second"]["same"] and first[4]["second"]["same"] and first[3]["second"]["divided"] == dict(first=2, second=1)
    assert cnt["same signs, divided differently"] == 3 and not any("C \\vee D" in x["text"] for x in extra)
    assert first[6]["second"] == dict(text="$x + y$", same=False) and dict(pg="P", row=3, text="$= w$") in extra
    assert not first[7]["second"]["same"] and not first[9]["second"]["same"]                                # a word between the pieces; one piece too many
    assert first[8]["second"] == dict(text="$u \\to v$ $\\to w$", same=True, divided=dict(first=1, second=2, joined=0))      # two marks side by side (H107)
    assert cnt["only the second reader"] == len(extra) == 4 and cnt["of the divided: joined with what stands next to the formula"] == 1
    styles = [tok("$\\mathfrak{a} = b \\quad c$", 1, 1)], [tok("$a = b$", 1, 1), tok("$c$", 1, new=True)]
    F.compare(*styles, "P"); assert not styles[0][0]["second"]["same"]                                      # another alphabet is another sign
    sec = "\n".join(C.second_reading_section(dict(tokens=first, second_formula_reading=dict(by="a second reader"))))
    assert "At 3 places the two readers typed the same signs in the same order and divided them differently" in sec
    assert C.collated_text([first[1]], lambda _: None) == "$A \\to B \\quad C \\vee D$"                     # printed plain
    os.environ["GB_SAME_DIVIDED"] = "0"
    try:
        first, second = lists(); cnt, extra = F.compare(first, second, "P")
        assert first[1]["second"] == dict(text="$A \\to B$", same=False) and first[4]["second"] == dict(text=None, same=False) and cnt["same signs, divided differently"] == 0
    finally:
        del os.environ["GB_SAME_DIVIDED"]
    os.environ["GB_SAME_JOINED"] = "0"
    try:
        first, second = lists(); cnt, extra = F.compare(first, second, "P")
        assert cnt["same signs, divided differently"] == 2 and not first[8]["second"]["same"] and len(extra) == 5      # as until 28 Dec 2026
    finally:
        del os.environ["GB_SAME_JOINED"]


def test_the_same_signs_with_a_comma_a_label_or_a_formula_of_its_own_between():
    """H107 (the other worker's note 126): one reader's formula is the other's joined with what stands next to it."""
    import formula_check as F
    tok = lambda text, row, k=None, **kw: dict(dict(text=text, row=row, k=k, struck=False, cert=90), **kw)
    first = [tok("nämlich", 1, 1), tok("$\\mathfrak{A} \\to \\mathfrak{B} 0$", 1, 2), tok(",", 1, new=True), tok("$\\mathfrak{B} 0 \\to (Ea) \\mathfrak{B} a$", 1, new=True),
             tok("so:", 2, 1), tok("a)", 2, new=True), tok("$1 = 0', 2 = 0''$", 2, 2), tok("usw.", 2, 3),                  # a list label outside the formula
             tok("$a) x = y$", 3, 1),                                                                                 # the other way round
             tok("$A \\to B$", 4, 1), tok("⟨…⟩", 4, 2), tok("$B \\to C$", 4, new=True),                                 # an unread place between: not joined
             tok("$A \\to B$", 5, 1), tok(",", 5, new=True), tok("$B \\to C$", 5, new=True), tok("$D$", 5, new=True),     # a piece left over: not the whole
             tok("$A \\to B$", 6, 1), tok(",", 6, new=True), tok("$B \\to C$", 6, new=True),                             # another alphabet: another sign
             tok("$A \\to B$", 7, 1), tok("weg", 7, 2, struck=True), tok("$\\to C$", 7, new=True)]                      # what this reader struck is not there
    second = [tok("nämlich", 1, 1), tok("$\\mathfrak{A} \\to \\mathfrak{B} 0, \\mathfrak{B} 0 \\to (Ea) \\mathfrak{B} a$", 1, 2),
              tok("so:", 2, 1), tok("$a) 1 = 0', 2 = 0''$", 2, 2), tok("usw.", 2, 3),
              tok("a)", 3, new=True), tok("$x = y$", 3, 1),
              tok("$A \\to B, B \\to C$", 4, 1), tok("⟨…⟩", 4, 2),
              tok("$A \\to B, B \\to C$", 5, 1),
              tok("$A \\to B, \\mathfrak{B} \\to C$", 6, 1),
              tok("$A \\to B \\to C$", 7, 1), tok("weg", 7, 2)]
    cnt, extra = F.compare(first, second, "P")
    assert first[1]["second"]["same"] and first[1]["second"]["divided"] == dict(first=2, second=1, joined=1) and first[3]["second"] == first[1]["second"]
    assert first[6]["second"]["same"] and first[6]["second"]["divided"] == dict(first=1, second=1, joined=1)
    assert first[8]["second"]["same"] and first[8]["second"]["text"] == "a) $x = y$" and first[8]["second"]["divided"] == dict(first=1, second=1, joined=1)
    assert not first[9]["second"]["same"] and first[11]["second"] == dict(text=None, same=False)
    assert not first[12]["second"]["same"] and not first[16]["second"]["same"]
    assert first[19]["second"]["same"] and first[21]["second"]["same"]
    assert cnt["of the divided: joined with what stands next to the formula"] == 4 == cnt["same signs, divided differently"] and not extra
    assert C.collated_text(first[:4], lambda _: None).count("(Ea)") == 1                                             # printed once, in the first reader's division
    os.environ["GB_SAME_JOINED"] = "0"
    try:
        for t in first:
            t.pop("second", None)
        cnt, extra = F.compare(first, second, "P"); assert not first[1]["second"]["same"] and first[3]["second"] == dict(text=None, same=False) and not cnt["same signs, divided differently"]
    finally:
        del os.environ["GB_SAME_JOINED"]


def test_the_same_formulas_in_another_order_and_two_commands_for_one_shape_are_one_reading():
    import formula_check as F
    tok = lambda text, row, k=None, **kw: dict(dict(text=text, row=row, k=k, struck=False, cert=90), **kw)
    def lists():
        first = [tok("$M \\to S \\to P$", 1, 1), tok("$\\overline{+(S \\& P)}$", 1, new=True),              # two formulas for one mark; the second reader: the other way round
                 tok("$a \\to b \\to c$", 2, 1), tok("und", 2, 2), tok("$d \\to e \\to f$", 2, 3),          # two marks with a word between: order is no layout matter
                 tok("$p \\to q \\to r$", 3, 1), tok("$u + v = w$", 3, new=True),                            # one of the two is another formula
                 tok("$\\mathfrak{S}_1 : \\Delta$", 4, 1), tok("$x + y = z$", 5, 1), tok("$x + y = z$", 5, new=True)]   # a triangle; the same formula twice
        second = [tok("$\\overline{+(S \\& P)}$", 1, 1), tok("$M \\to S \\to P$", 1, new=True),
                  tok("$d \\to e \\to f$", 2, 1), tok("und", 2, 2), tok("$a \\to b \\to c$", 2, 3),
                  tok("$u + v = x$", 3, 1), tok("$p \\to q \\to r$", 3, new=True),
                  tok("$\\mathfrak{S}_1 : \\triangle$", 4, 1), tok("$x + y = z$", 5, 1), tok("$x + y = w$", 5, new=True)]
        return first, second
    first, second = lists(); cnt, extra = F.compare(first, second, "P")
    assert first[0]["second"] == dict(text="$M \\to S \\to P$", same=True, reordered=True) and first[1]["second"]["same"] and first[1]["second"]["reordered"]
    assert cnt["same formulas at one mark, in another order"] == 1
    assert not first[2]["second"]["same"] and not first[4]["second"]["same"]                               # at two marks: stays a difference
    assert not first[5]["second"]["same"] and not first[6]["second"]["same"]                               # one formula without a partner: nothing is turned
    assert first[7]["second"]["same"] and "reordered" not in first[7]["second"]                            # one shape, two commands
    assert first[8]["second"]["same"] and not first[9]["second"]["same"] and "reordered" not in first[8]["second"]
    sec = "\n".join(C.second_reading_section(dict(tokens=first, second_formula_reading=dict(by="a second reader"))))
    assert "2 formulas the two readers typed alike, sign for sign, but in another order within their row" in sec
    os.environ["GB_SAME_REORDERED"] = "0"; os.environ["GB_SAME_GLYPH"] = "0"
    try:
        first, second = lists(); cnt, extra = F.compare(first, second, "P")
        assert not first[0]["second"]["same"] and not first[7]["second"]["same"] and cnt["same formulas at one mark, in another order"] == 0
    finally:
        del os.environ["GB_SAME_REORDERED"]; del os.environ["GB_SAME_GLYPH"]


def test_the_provenance_record_names_the_stages_each_page_went_through():
    import json, tempfile
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
    import provenance as P
    with tempfile.TemporaryDirectory() as d:
        json.dump([dict(name="A_L", file="p001.md", run="R"), dict(name="A_R", file="p002.md", run="R", collated=dict(applied=3)),
                   dict(name="B_L", file="p003.md", run="R", collated=dict(applied=1), formulas_second=dict(by="m", compared=2, same=1, doubtful=1))],
                  open(d + "/pages.json", "w"))
        R = P.record(d, dict(results="x", first_packet_pages=["A_R"]), dict(name="chain", stages=[]), "abc", "2026-12-25")
    assert R["chain"] == "chain" and R["code_commit"] == "abc" and "first_packet_pages" not in R
    assert R["pages"][0]["stages"][-1] == "apply" and R["pages"][1]["stages"][-2:] == ["editor", "collation"] and R["pages"][1]["collation_packet"].startswith("v1")
    assert R["pages"][2]["stages"][-1] == "formulas_second" and R["pages"][2]["collation_packet"] == "v2" and R["pages"][2]["formulas_second"]["doubtful"] == 1


def test_a_page_taken_out_of_the_run_is_credited_with_no_later_stage():
    """The other worker's check (advice/adviser/44-local-qwen): a page stopped after layout must not carry text and image."""
    import json, tempfile
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
    import provenance as P
    with tempfile.TemporaryDirectory() as d:
        json.dump([dict(name="A_L", file="p001.md", run="R", collated=dict(applied=3)), dict(name="A_R", file="p002.md", run="R")], open(d + "/pages.json", "w"))
        facts = dict(results="x", last_stage={"A_R": dict(stage="layout", why="second photograph of A_L")})
        R = P.record(d, facts, dict(name="chain", stages=[]), "abc", "2026-12-25")
    assert R["pages"][0]["stages"][-1] == "collation" and "stopped_after" not in R["pages"][0]
    assert R["pages"][1]["stages"] == ["rows", "first_reading", "layout"] and R["pages"][1]["stopped_after"]["why"].startswith("second") and "last_stage" not in R


def test_a_formula_is_compared_with_the_second_reading_at_its_own_mark():
    """The other worker's case (advice/adviser/47-formula-marks): the second reader deletes mark 2 and types at mark 1
    what the collator typed at mark 2.  Neither formula of the collator is confirmed."""
    import formula_check as F
    tok = lambda text, k: dict(text=text, row=1, k=k, struck=False, cert=90)
    first = [tok("$a + b = c$", 1), tok("$a + b = d$", 2)]; second = [tok("$a + b = d$", 1)]
    cnt, extra = F.compare(first, second, "P")
    assert first[0]["second"] == dict(text="$a + b = d$", same=False) and first[1]["second"] == dict(text=None, same=False) and not extra
    first = [tok("$a + b = c$", 1), tok("$a + b = d$", None)]; second = [tok("$a + b = d$", None), tok("$a + b = c$", 1)]
    F.compare(first, second, "P")                            # an inserted formula has no mark: paired by likeness
    assert first[0]["second"]["same"] and first[1]["second"]["same"]



def test_the_default_keeps_list_order_and_source_rows_and_not_stay():
    assert C.a.moves == {"order", "source"} or os.environ.get("GB_COLLATE_MOVES") is not None


def test_a_formula_below_the_cutoff_is_kept_when_the_second_reader_has_it_at_the_same_word():
    # p. 49 l19 of 1929/30: the collator's "und $\\overline{M}$" at 50 is dropped whole; the formula reader has the barred letter there at 85
    import formula_check as F
    base = toks((19, "hier kann nur ¤ vertauscht werden"))
    first = [dict(edit(19, "formula", "4", "$M$", 93), src="c:1"), dict(edit(19, "insert", "after 4", "und $\\overline{M}$", 50), src="c:2")]
    T, _ = C.apply(base, [e for e in first if e["cert"] >= 60])
    A = dict(tokens=T, edits=first, min_certainty=60)
    second = [edit(19, "formula", "4", "$M$", 85), edit(19, "insert", "after 4", "$\\overline{M}$", 85)]
    put = F.kept_below_cutoff(A, second, None)
    assert [p["text"] for p in put] == ["$\\overline{M}$"] and text(A["tokens"]) == "hier kann nur $M$ $\\overline{M}$ vertauscht werden"
    # not kept: the second reader has it at another word, or below the cutoff, or has another formula
    for other in ([edit(19, "insert", "after 5", "$\\overline{M}$", 85)], [edit(19, "insert", "after 4", "$\\overline{M}$", 55)], [edit(19, "insert", "after 4", "$\\overline{N}$", 85)]):
        A = dict(tokens=C.apply(base, [e for e in first if e["cert"] >= 60])[0], edits=first, min_certainty=60)
        assert F.kept_below_cutoff(A, other, None) == [] and "overline" not in text(A["tokens"])


def test_an_insertion_and_a_move_to_one_word_stand_in_the_order_of_the_list_and_a_ruling_can_say_otherwise():
    # 1927, p. 91: "von [formula moved here] zu ..."; p. 75: a marginal group moved behind word one of a row whose own words follow that word
    rows = ((0, "Spalte"), (1, "links"), (2, "Rand eins zwei"))
    mv = edit(2, "move", "2-3", "after r1:1", 80); ins = edit(1, "insert", "after 1", "ihr Rest", 80)
    for e in ([mv, ins], [ins, mv]):                         # until 26 Dec 2026: the insertion first, whichever comes first
        assert text(C.apply(toks(*rows), e, moves=())[0]) == "Spalte links ihr Rest eins zwei Rand"
    assert text(C.apply(toks(*rows), [mv, ins])[0]) == "Spalte links eins zwei ihr Rest Rand"       # the default: the order of the list
    assert text(C.apply(toks(*rows), [ins, mv])[0]) == "Spalte links ihr Rest eins zwei Rand"
    # a ruling `own` on the insertion: behind its word, in front of the words moved there
    assert text(C.apply(toks(*rows), [mv, dict(ins, place="own")])[0]) == "Spalte links ihr Rest eins zwei Rand"
    # a ruling `ahead` on a move: in front of what was inserted there before (1929/30, p. 46)
    assert text(C.apply(toks(*rows), [ins, dict(mv, place="ahead")])[0]) == "Spalte links eins zwei ihr Rest Rand"
    # several insertions and a move between them in the list (1927, p. 95): `own` on each insertion gathers them in front
    i2 = edit(1, "insert", "after 1", "noch", 80)
    assert text(C.apply(toks(*rows), [ins, mv, i2])[0]) == "Spalte links ihr Rest eins zwei noch Rand"
    assert text(C.apply(toks(*rows), [ins, mv, dict(i2, place="own")])[0]) == "Spalte links ihr Rest noch eins zwei Rand"
    # two moves under `ahead` keep the order of the list, in front of the insertion
    m0 = edit(0, "move", "1", "after r1:1", 80)
    assert text(C.apply(toks(*rows), [ins, dict(mv, place="ahead"), dict(m0, place="ahead")])[0]) == "links eins zwei Spalte ihr Rest Rand"
    # a ruling `stay` on an insertion at a word that moves: it stays in the row, whichever line comes first
    edge = edit(2, "insert", "after 3", "bleibt", 80)
    for e in ([mv, dict(edge, place="stay")], [dict(edge, place="stay"), mv]):
        assert text(C.apply(toks(*rows), e)[0]) == "Spalte links eins zwei Rand bleibt", e
    assert text(C.apply(toks(*rows), [mv, edge])[0]) == "Spalte links eins zwei bleibt Rand"            # without it: it goes with the word
    # two groups moved there still stand in the order of the list
    mv2 = edit(0, "move", "1", "after r1:1", 80)
    assert text(C.apply(toks(*rows), [mv, ins, mv2], moves=("order",))[0]) == "links eins zwei ihr Rest Spalte Rand"


def test_rulings_are_read_for_the_run_they_name(tmp_path=None):
    import tempfile
    d = tempfile.mkdtemp(); f = os.path.join(d, "r.tsv")
    open(f, "w", encoding="utf-8").write("# run\tedit\truling\tby\twhy\nN79\tn79_19/page075:44\town\tthe collator's note\tx\nG1\tc04/page046:22\tahead\tthe collator's note\ty\n")
    old = os.environ.get("GB_COLLATE_RULINGS"); os.environ["GB_COLLATE_RULINGS"] = f
    try:
        assert C.rulings("data/ms1927/N79") == {"n79_19/page075:44": "own"} and C.rulings("data/gaps2930/G1/") == {"c04/page046:22": "ahead"}
        os.environ["GB_COLLATE_RULINGS"] = "none"; assert C.rulings("data/ms1927/N79") == {}
    finally:
        os.environ.pop("GB_COLLATE_RULINGS") if old is None else os.environ.__setitem__("GB_COLLATE_RULINGS", old)


def test_the_same_formula_one_row_apart_is_the_same_formula():
    import formula_check as F
    f = "$(a)(A a \\to B a)$"
    mk = lambda row, k, text: dict(text=text, row=row, k=k, struck=False, cert=90, by="c")
    first = [mk(3, 1, "also"), mk(3, None, f), mk(5, 1, "$x$")]
    second = [mk(3, 1, "also"), mk(4, None, "$(a) (A a \\to B a)$"), mk(6, None, "$x$")]
    assert F.compare([dict(x) for x in first], second, None)[0]["same, one row apart"] == 0        # only when asked for
    cnt, extra = F.compare(first, second, None, neighbours=True)
    assert first[1]["second"] == dict(text="$(a) (A a \\to B a)$", same=True, row=4) and cnt["same, one row apart"] == 1
    assert first[2]["second"]["text"] is None and [x["text"] for x in extra] == ["$x$"]        # a single letter is not paired across rows
    far = [mk(3, 1, "also"), mk(5, None, f)]
    assert F.compare([mk(3, 1, "also"), mk(3, None, f)], far, None, neighbours=True)[0]["same, one row apart"] == 0  # two rows apart: not


def test_the_words_of_a_replaced_word_move_with_it_also_under_stay():
    # the adviser's note 72-moves: a word replaced by several and then moved was torn apart by `stay` (1929/30 pp. 19, 71)
    rows = ((0, "Seite"), (1, "x unten"), (2, "ziel"))
    rp = edit(1, "replace", "1", "eins zwei drei", 80); mv = edit(1, "move", "1", "after r2:1", 80)
    for moves in ((), ("order", "source"), ("order", "stay", "source")):
        assert text(C.apply(toks(*rows), [rp, mv], moves=moves)[0]) == "Seite unten ziel eins zwei drei", moves
        assert text(C.apply(toks(*rows), [mv, rp], moves=moves)[0]) == "Seite unten ziel eins zwei drei", moves
    # a separate insertion behind the moved word is another matter: it stays under `stay`
    ins = edit(1, "insert", "after 1", "dazu", 80)
    assert text(C.apply(toks(*rows), [rp, ins, mv], moves=("stay",))[0]) == "Seite dazu unten ziel eins zwei drei"


def test_joins_finds_the_places_and_marks_the_piece_that_changes_its_place():
    import joins as J
    mv = dict(edit(2, "move", "2-3", "after r1:1", 80), src="c/p:1"); ins = dict(edit(1, "insert", "after 1", "ihr Rest", 80), src="c/p:2")
    edge = dict(edit(2, "insert", "after 3", "bleibt", 80), src="c/p:3"); low = dict(edit(2, "insert", "after 3", "kaum", 40), src="c/p:4")
    found = J.find_places([mv, ins, edge, low], 60)
    assert [(k, r) for k, r, _ in found] == [("meet", [{"c/p:2": "own"}, {"c/p:1": "ahead"}]), ("edge", [{"c/p:3": "stay"}])]
    assert J.marked(["a b c d e", "d e a b c"]) == ["a b c ⟦ d e ⟧", "⟦ d e ⟧ a b c"]
    assert J.marked(["a b c", "c b a"]) == ["a b c", "c b a"] and J.marked(["a b", "b a", "x"]) == ["a b", "b a", "x"]


def test_joins_writes_a_ruling_only_for_an_open_place_and_only_when_every_reader_qualifies():
    # the adviser's note 73-joins: the first scorer wrote known places too and did not ask whether the readers qualify
    import joins as J, tempfile, argparse, io, contextlib, json
    d = tempfile.mkdtemp(); places = []; key = {}; known = []
    for i in range(6):                                       # places 0-3 known (0, 1 the list's order; 2, 3 another), 4 and 5 open
        places.append(dict(id=f"R/p{i}", run="R", orders=[dict(rulings={}), dict(rulings={f"c/p{i}:1": "stay"})]))
        key[f"q001.{i + 1}"] = dict(place=f"R/p{i}", letters={"A": i % 2, "B": 1 - i % 2})
        if i < 4:
            known.append(f"R/p{i}\t" + ("list" if i < 2 else f"c/p{i}:1=stay") + "\tx")
    json.dump(places, open(f"{d}/places.json", "w")); json.dump(key, open(f"{d}/key.json", "w")); open(f"{d}/known.tsv", "w").write("\n".join(known) + "\n")
    letter = lambda i, order: next(l for l, o in key[f"q001.{i + 1}"]["letters"].items() if o == order)
    def sheet(name, orders, certs):
        open(f"{d}/{name}.tsv", "w").write("".join(f"q001.{i + 1}\t{letter(i, o)}\t{c}\tat the caret\n" for i, (o, c) in enumerate(zip(orders, certs))))
        return f"{d}/{name}.tsv"
    right = [0, 0, 1, 1, 1, 0]                               # the known orders, then `stay` at one open place and the list's order at the other
    def run(a1, a2):
        a = argparse.Namespace(key=f"{d}/key.json", answers=f"{a1},{a2}", places=[f"{d}/places.json"], known=f"{d}/known.tsv", rulings=f"{d}/out.tsv", min=70, by="t", need=3, max_wrong=1, sure=80)
        with contextlib.redirect_stdout(io.StringIO()):
            J.cmd_score(a)
        return [l.split("\t")[1] for l in open(f"{d}/out.tsv")]
    good = sheet("good", right, [90] * 6)
    assert run(good, sheet("same", right, [75] * 6)) == ["c/p4:1"]                              # the open place only, not the two known ones
    assert run(good, sheet("low", right, [75, 75, 75, 75, 69, 75])) == []                        # below the certainty asked
    assert run(good, sheet("slip", [1, 0, 1, 1, 1, 0], [79, 75, 75, 75, 75, 75])) == ["c/p4:1"]    # one known place wrong, not sure: still qualifies
    assert run(good, sheet("sure", [1, 0, 1, 1, 1, 0], [80, 75, 75, 75, 75, 75])) == []            # wrong when sure: no ruling from this pair
    assert run(good, sheet("two", [1, 1, 1, 1, 1, 0], [60, 60, 75, 75, 75, 75])) == []             # two known places wrong


def test_words_out_of_the_order_of_their_numbers_are_moved_as_they_stand_and_a_ruling_moves_them_by_number():
    # 1927 p. 101 (the adviser's note 72-moves): the layout had put word one of a marginal note behind its other
    # words; the collator's move names the words by number and gives the order on the paper in the note
    T = toks((3, "wenn von der Formel"), (7, "dann wie Zahlen wir können"))
    T = T[:4] + [T[4 + i] for i in (2, 3, 4, 0, 1)]                # as an earlier step left the row: Zahlen wir können dann wie
    C.a.out_of_order = []
    try:
        out, _ = C.apply([dict(t) for t in T], [dict(edit(7, "move", "1-5", "after r03:2"), src="c/p:1")])
        assert C.a.out_of_order == ["c/p:1"]                        # joins.py finds the place by this
        assert text(out) == "wenn von Zahlen wir können dann wie der Formel"
        out, _ = C.apply([dict(t) for t in T], [dict(edit(7, "move", "1-5", "after r03:2"), src="c/p:1", place="numbered")])
        assert text(out) == "wenn von dann wie Zahlen wir können der Formel"
        # what was inserted at one of the words goes behind that word
        out, _ = C.apply([dict(t) for t in T], [edit(7, "insert", "after 2", "bei"), dict(edit(7, "move", "1-5", "after r03:2"), src="c/p:1", place="numbered")])
        assert text(out) == "wenn von dann wie bei Zahlen wir können der Formel"
        C.a.out_of_order = []
        C.apply(toks(*BASE), [dict(edit(4, "move", "1-3", "after r03:2"), src="c/p:2")])
        assert C.a.out_of_order == []                               # words in their order: no place
    finally:
        C.a.out_of_order = None


def test_a_divided_word_counts_as_division_only_in_the_order_of_reading():
    # the adviser's note 59-argument: "der bau haus hier" against "der hausbau hier" is no division
    import difference_kinds as DK
    K, _ = DK.kinds("die grössenreihe ist".split(), "die grössen reihe ist".split())
    assert K["division"] == 1 and K["word only the reading has"] == 0
    K, _ = DK.kinds("der hausbau hier".split(), "der bau haus hier".split())
    assert K["division"] == 0
    K, _ = DK.kinds("der hausbau hier".split(), "der bau haus hier".split(), either=True)
    assert K["division"] == 1                                    # as it was counted before


def test_the_same_signs_over_a_row_or_two_rows_divided_differently():
    """H111: one reader ends a formula where the other goes on; the signs of the row, or of two rows, are the same."""
    import formula_check as F
    tok = lambda text, row, k=None, **kw: dict(dict(text=text, row=row, k=k, struck=False, cert=90), **kw)
    def lists():
        first = [tok("also", 1, 1), tok("$A_1, A_2, \\dots$", 1, 2), tok(",", 1, new=True), tok("$A_n$", 1, 3), tok("falsch", 1, 4),       # the boundary between two formulas
                 tok("benutzen:", 2, 1), tok("$(Ex)(y)[y = x \\& (u)(A(u)$", 2, 2), tok("$\\to y = u)]$", 3, 1),                         # the break of a formula over two rows
                 tok("$A \\to B$", 5, 1), tok("und", 5, 2), tok("$C \\vee D$", 5, 3),                                                    # a word between: not this rule
                 tok("$A \\to B$", 6, 1), tok(",", 6, new=True), tok("$C \\vee D$", 6, 2), tok("$E$", 7, 1),                              # the rows 6 and 7 agree singly or not at all
                 tok("$a b$", 8, 1), tok(",", 8, new=True), tok("$c$", 8, 2)]                                                           # under four signs
        second = [tok("also", 1, 1), tok("$A_1$", 1, 2), tok("$A_2, \\dots, A_n$", 1, 3), tok("falsch", 1, 4),
                  tok("benutzen:", 2, 1), tok("$(Ex)(y)[y = x$", 2, 2), tok("$\\& (u)(A(u) \\to y = u)]$", 3, 1),
                  tok("$A \\to$", 5, 1), tok("und", 5, 2), tok("$B C \\vee D$", 5, 3),
                  tok("$A \\to B$", 6, 1), tok("$C \\vee D$", 6, 2), tok("$F$", 7, 1),
                  tok("$a$", 8, 1), tok("$b c$", 8, 2)]
        return first, second
    first, second = lists(); cnt, extra = F.compare(first, second, "P")
    assert first[1]["second"]["same"] and first[3]["second"]["same"] and first[1]["second"]["divided"] == dict(first=2, second=2, rows=1)
    assert first[6]["second"]["same"] and first[7]["second"]["same"] and first[7]["second"]["divided"] == dict(first=2, second=2, rows=2)
    assert not first[8]["second"]["same"] and not first[10]["second"]["same"]
    assert first[11]["second"]["same"] and "divided" not in first[11]["second"] and not first[14]["second"]["same"]
    assert not first[15]["second"]["same"]
    assert cnt["of the divided: the same signs over the whole row"] == 1 == cnt["of the divided: the same signs over two rows"] and not extra
    os.environ["GB_SAME_ROW"] = "0"
    try:
        first, second = lists(); cnt, extra = F.compare(first, second, "P")
        assert not first[1]["second"]["same"] and not first[7]["second"]["same"] and not cnt["same signs, divided differently"]
    finally:
        del os.environ["GB_SAME_ROW"]


def test_one_written_token_cannot_serve_two_joins():
    """The other worker's note 130: `P → M, M → S` beside `P →`, `M`, `→ S` with one M is not twice the same; with two it is."""
    import formula_check as F
    tok = lambda text, row, k=None, **kw: dict(dict(text=text, row=row, k=k, struck=False, cert=90), **kw)
    whole = lambda: [tok("$P \\to M$", 1, 1), tok("$M \\to S$", 1, 4)]
    one = lambda: [tok("$P \\to$", 1, 1), tok("$M$", 1, 2), tok("$\\to S$", 1, 4)]
    two = lambda: [tok("$P \\to$", 1, 1), tok("$M$", 1, 2), tok("$M$", 1, 3), tok("$\\to S$", 1, 4)]
    plain = lambda: [tok("$P \\to$", 1, 1), tok("M", 1, 2), tok("$\\to S$", 1, 4)]
    for first, second in ((whole(), one()), (one(), whole()), (whole(), plain()), (plain(), whole())):
        cnt, extra = F.compare(first, second, "P")
        assert not any(t["second"]["same"] for t in first if "second" in t and t["text"] != "$M$"), (first, second)
        assert cnt["joins held: one written token would serve two formulas"] == 2
    for first, second in ((whole(), two()), (two(), whole())):
        cnt, extra = F.compare(first, second, "P")
        assert all(t["second"]["same"] for t in first) and not extra and not cnt["joins held: one written token would serve two formulas"]


def test_commas_inside_brackets_that_the_comparison_does_not_count_are_noted():
    """The other worker's note 130: `Zw(ca,b)` beside `Zw(c,a,b)` is the same signs to the comparison; the page says so."""
    import formula_check as F
    tok = lambda text, row, k=None, **kw: dict(dict(text=text, row=row, k=k, struck=False, cert=90), **kw)
    first = [tok("(B)", 5, new=True), tok("$a \\neq b \\to Zw(b,a,c) \\vee Zw(c,a,b)$", 5, 1), tok("$f(a, b) = c, d$", 6, 1), tok("$g(a,b)$", 7, 1)]
    second = [tok("$(B) \\quad a \\neq b \\to Zw(b,a,c) \\vee Zw(ca,b)$", 5, 1), tok("$f(a,b) = c d$", 6, 1), tok("$g(a,b)$", 7, 1)]
    F.compare(first, second, "P"); assert all(t["second"]["same"] for t in first[1:])
    assert C.commas_inside("$Zw(c,a,b) \\vee \\{a, b\\}, c$") == 2 and C.commas_differ(first[1]) and not C.commas_differ(first[2]) and not C.commas_differ(first[3])
    sec = "\n".join(C.second_reading_section(dict(tokens=first, second_formula_reading=dict(by="a second reader"))))
    assert "At 1 formula that counts as read alike the two readers put the commas inside brackets differently" in sec and "Zw(ca,b)" in sec
    os.environ["GB_COMMA_NOTE"] = "0"
    try:
        assert "commas inside brackets" not in "\n".join(C.second_reading_section(dict(tokens=first, second_formula_reading=dict(by="a second reader"))))
    finally:
        del os.environ["GB_COMMA_NOTE"]
