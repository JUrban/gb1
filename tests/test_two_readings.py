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
    return collections.Counter(c[0] for c in pages[0]["classes"]), pages[0]


def test_same_words_whatever_case_punctuation_and_sharp_s():
    c, p = classes([(1, "Die Formel, daß"), (2, "x gilt.")], "die formel dass X gilt")
    assert c == {"same word": 5} and p["distance"] == 0 and p["words_first"] == 5


def test_same_stem_and_another_word_and_part():
    c, _ = classes([(1, "von den elementaren Formeln und der vorigen Regel")], "von den elementare Formeln und der früheren Regel")
    assert c[T.STEM] == 1 and c["another word: different"] == 1 and c["same word"] == 6
    c, _ = classes([(1, "er ist ab")], "er isst aber")            # the suffix rule, not a lemma: both stay visible as their own class
    assert c[T.STEM] == 2 and c["same word"] == 1
    c, _ = classes([(1, "die normalform ist")], "die normalformel ist")
    assert c["another word: a part of it"] == 1 and c["same word"] == 2


def test_written_together_or_apart_in_both_directions():
    c, p = classes([(1, "wird hinzu genommen und weggelassen")], "wird hinzugenommen und weg gelassen")
    assert c["written together or apart"] == 2 and c["same word"] == 2
    assert not any(k.startswith("only") or k.startswith("another") for k in c)


def test_formula_is_one_position_and_never_a_word():
    c, p = classes([(1, "aus $A(x, y)$ folgt $B$ und so")], "aus $A(x,y)$ folgt b und so")
    assert c[T.F_BOTH] == 1 and c[T.F_WORD] == 1 and c["same word"] == 4
    assert p["words_first"] == 4 and p["words_second"] == 5


def test_marks_keep_their_own_classes():
    c, _ = classes([(1, "aus ¤ folgt ¤ und ¤ so ¤")], "aus ¤ folgt $x$ und wort so")
    assert c[T.M_BOTH] == 1 and c[T.F_MARK] == 1 and c[T.F_WORD] == 1 and c[T.F_ONE] == 1 and c["same word"] == 4


def test_a_joined_word_does_not_swallow_its_neighbours():
    # the second worker's cases (advice/adviser/52-merge): every token of both sides is in exactly one entry
    c, _ = classes([(1, "haus tür")], "haustür rot")
    assert c == {T.DIV: 1, "only the second has it: single": 1}
    c, _ = classes([(1, "haustür rot")], "haus tür")
    assert c == {T.DIV: 1, "only the first has it: single": 1}
    c, _ = classes([(1, "haus tür")], "haustür rot blau grün")
    assert c == {T.DIV: 1, "only the second has it: in a run of 3 or more": 3}
    c, p = classes([(1, "vor haus tür endet")], "nach haustür beginnt")
    assert c == {T.DIV: 1, T.DIFF: 2}
    assert sum(i1 - i0 for _, i0, i1, _, _ in p["classes"]) == 4 and sum(j1 - j0 for _, _, _, j0, j1 in p["classes"]) == 3


def test_distance_by_runs_counts_a_hyphenated_word_as_two():
    _, p = classes([(1, "die x-achse hier")], "die x achse hier")
    assert p["distance"] == 2 and p["runs_distance"] == 0


def test_unread_mark_and_one_sided_words_single_and_in_runs():
    c, _ = classes([(1, "wir ¤ nun"), (2, "eine ganze lange zeile mehr"), (3, "am ende")], "wir haben nun am schluss ende")
    assert c[T.F_WORD] == 1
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
    assert len(pl) == 2 and {it["agreed_kind"] for it in pl} == {"first", "second"}
    for it in pl:
        agreed = it["cand"][[s for s in "AB" if it["role"][s] == "agreed"][0]]
        assert it["sent"].split()[it["index"]] == "____" and agreed in ("vorige", "frühere")
        assert {it["words"]["agreed"], it["words"]["other"]} == {"vorige", "frühere"}
    assert len({it["id"] for it in K}) == len(K)
    assert len({(it["page"], tuple(it["addr"]), it["index"]) for it in pl}) == len(pl)          # no place of the paper twice


def test_a_pair_that_depends_on_a_tie_of_the_alignment_is_not_sent_to_a_judge():
    # the second worker's case: 'gelb blau' against 'rot' -- either word may face 'rot'
    with tempfile.TemporaryDirectory() as d:
        lists(d + "/a", "P1", (1, "das gelb blau haus und rot rot ende"), (2, "eine vorige regel"))
        plain(d + "/b", "P1", "das rot haus und rot ende eine frühere regel")
        pages = T.compare(d + "/a", d + "/b", ["P1"])
        K = T.build_key(pages, "/run", seed=2, planted=5)
    assert [it["words"] for it in K if it["kind"] == "different"] == [dict(first="vorige", second="frühere")]
    assert T.build_key.withheld.get("different") == 1 and T.build_key.withheld.get("agreement") == 1      # gelb|blau against rot; rot rot against rot
    assert T.forced(["vor", "haus", "tür", "endet"], ["nach", "haustür", "beginnt"]) == {(0, 1, 0, 1), (1, 3, 1, 2), (3, 4, 2, 3)}
