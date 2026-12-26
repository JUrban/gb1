"""Two readings side by side (scripts/two_readings.py): every class of difference, on invented pages."""
import collections, json, os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import two_readings as T


def lists(folder, name, *rows):
    """rows: (row number, "word ~~struck~~ $a + b$ ...") in the writer's order"""
    toks = []
    for r, text in rows:
        for k, w in enumerate(T.split_text(text), 1):
            toks.append(dict(text=w.strip("~"), struck=w.startswith("~~"), row=r, k=k, pg=name))
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, name + ".json"), "w", encoding="utf-8") as f:
        json.dump(dict(page=name, tokens=toks), f, ensure_ascii=False)


def plain(folder, name, text):
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, name + ".txt"), "w", encoding="utf-8") as f:
        f.write(text)


def classes(first_rows, second_text, **kw):
    with tempfile.TemporaryDirectory() as d:
        lists(d + "/a", "P1", *first_rows); plain(d + "/b", "P1", second_text)
        pages = T.compare(d + "/a", d + "/b", ["P1"], **kw)
    return collections.Counter(c for c, _, _ in pages[0]["classes"]), pages[0]


def test_same_words_whatever_case_punctuation_and_sharp_s():
    c, p = classes([(1, "Die Formel, daß"), (2, "x gilt.")], "die formel dass X gilt")
    assert c == {"same word": 5} and p["distance"] == 0 and p["words_first"] == 5


def test_form_only_and_another_word_and_part():
    c, _ = classes([(1, "von den elementaren Formeln und der vorigen Regel")], "von den elementare Formeln und der früheren Regel")
    assert c["form only (ending or umlaut)"] == 1 and c["another word: different"] == 1 and c["same word"] == 6
    c, _ = classes([(1, "die normalform ist")], "die normalformel ist")
    assert c["another word: a part of it"] == 1 and c["same word"] == 2


def test_written_together_or_apart_in_both_directions():
    c, p = classes([(1, "wird hinzu genommen und weggelassen")], "wird hinzugenommen und weg gelassen")
    assert c["written together or apart"] == 3 and c["same word"] == 2
    assert not any(k.startswith("only") or k.startswith("another") for k in c)


def test_formula_is_one_position_and_never_a_word():
    c, p = classes([(1, "aus $A(x, y)$ folgt $B$ und so")], "aus $A(x,y)$ folgt b und so")
    assert c["formula on both sides"] == 1 and c["formula against a word"] == 1 and c["same word"] == 4
    assert p["words_first"] == 4 and p["words_second"] == 5


def test_unread_mark_and_one_sided_words_single_and_in_runs():
    c, _ = classes([(1, "wir ¤ nun"), (2, "eine ganze lange zeile mehr"), (3, "am ende")], "wir haben nun am schluss ende")
    assert c["not read (¤) on one side"] == 1
    assert c["only the first has it: in a run of 3 or more"] == 5
    assert c["only the second has it: single"] == 1 and c["same word"] == 4


def test_struck_words_are_left_out_unless_asked():
    rows = [(1, "das ~~ist~~ gilt")]
    c, p = classes(rows, "das gilt")
    assert c == {"same word": 2} and p["struck"] == 1
    c, p = classes(rows, "das gilt", keep_struck=True)
    assert c["only the first has it: single"] == 1


def test_two_token_lists_can_be_compared_and_pages_only_one_side_has_are_named():
    with tempfile.TemporaryDirectory() as d:
        lists(d + "/a", "P1", (1, "eins zwei")); lists(d + "/a", "P2", (1, "drei"))
        lists(d + "/b", "P1", (1, "eins zwo")); plain(d + "/b", "P3", "vier")
        names, only_f, only_s = T.names_of(d + "/a", d + "/b")
        assert (names, only_f, only_s) == (["P1"], ["P2"], ["P3"])
        lines, tally = T.report(T.compare(d + "/a", d + "/b", names))
        assert tally["same word"] == 1 and tally["another word: different"] == 1


def test_key_names_the_row_and_place_and_keeps_struck_ink_in_the_row():
    with tempfile.TemporaryDirectory() as d:
        lists(d + "/a", "P1", (4, "wenn ~~nun~~ die vorige $x$ regel gilt"), (5, "und die regel bleibt"))
        plain(d + "/b", "P1", "wenn die frühere $x$ regel gilt und die formel bleibt")
        pages = T.compare(d + "/a", d + "/b", ["P1"])
        K = T.build_key(pages, "/run", per_judge=20, seed=1)
    by = {it["words"]["first"]: it for it in K}
    assert set(by) == {"vorige", "regel"}
    it = by["vorige"]
    assert it["sent"] == "wenn nun die ____ ¤ regel gilt" and it["addr"] == ["P1", 4] and it["index"] == 3
    assert sorted(it["cand"].values()) == ["frühere", "vorige"] and it["cand"][[s for s in "AB" if it["role"][s] == "first"][0]] == "vorige"
    assert by["regel"]["sent"] == "und die ____ bleibt" and by["regel"]["kind"] == "different"


def test_planted_places_show_a_word_both_have_against_the_other_word_of_a_dispute():
    with tempfile.TemporaryDirectory() as d:
        lists(d + "/a", "P1", (1, "die vorige regel"), (2, "eine frühere formel und die vorige zeile"))
        plain(d + "/b", "P1", "die frühere regel eine frühere formel und die vorige zeile")
        pages = T.compare(d + "/a", d + "/b", ["P1"])
        K = T.build_key(pages, "/run", seed=3, planted=2)
    pl = [it for it in K if it["kind"] == "planted"]
    assert len(pl) == 2 and {it["true_kind"] for it in pl} == {"first", "second"}
    for it in pl:
        true = it["cand"][[s for s in "AB" if it["role"][s] == "true"][0]]
        assert it["sent"].split()[it["index"]] == "____" and true in ("vorige", "frühere")
        assert {it["words"]["true"], it["words"]["decoy"]} == {"vorige", "frühere"}
    assert len({it["id"] for it in K}) == len(K)
