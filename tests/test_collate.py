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
