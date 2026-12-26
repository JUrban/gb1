"""scripts/ms1927/letters.py: the third look at one letter (H15)."""
import json, os, sys, tempfile
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, "scripts", "ms1927"), os.path.join(HERE, "scripts"), os.path.join(HERE, "src")]
import letters as L  # noqa: E402
from formulas import fnorm  # noqa: E402


def test_a_letter_is_blanked_at_the_places_asked_and_nowhere_in_words():
    box = lambda x: L.BOX
    assert L.swap(r"\mathfrak{K}(a) \to \mathfrak{K}(b)", "FRK", box) == ("☐(a) \\to ☐(b)", 2)
    assert L.swap(r"\mathfrak{K}(a) \to \mathfrak{K}(b)", "FRK", box, {1}) == (r"\mathfrak{K}(a) \to ☐(b)", 2)
    assert L.swap(r"f(x) \to \frac{f}{g}", "f", box) == (r"☐(x) \to \frac{☐}{g}", 2)          # not the f of \frac
    assert L.swap(r"\text{falls } f = \mathfrak{f}", "f", box) == (r"\text{falls } ☐ = \mathfrak{f}", 1)   # words and other alphabets stay
    assert L.swap(r"\varphi(a) = \phi", "\\phi", box)[1] == 2                                  # two names of one sign
    assert L.swap(r"\mathfrak{Sol} A", "FRS", box)[1] == 0                                     # a word typed as one group: not askable


def test_disputed_places_are_numbered_among_the_letters_of_the_first_reading():
    a, b = fnorm(r"$\mathfrak{K}(a) \to \mathfrak{K}(b) \to \mathfrak{K}$"), fnorm(r"$\mathfrak{K}(a) \to \mathfrak{L}(b) \to \mathfrak{L}$")
    assert L.disputed(a, b, "FRK", "FRL") == {1, 2} and L.disputed(a, b, "FRK", "FRA") == set()
    assert list(L.letter_pairs(a, b)) == [("FRK", "FRL"), ("FRK", "FRL")]
    assert L.kind("FRg", "g") == "one letter, two alphabets" and L.kind("FRK", "FRL") == "two German letters" and L.kind("\\phi", "f") == "Greek against Latin"


def test_a_verdict_needs_four_fifths_of_the_rows_at_certainty_sixty():
    q = dict(q=1, label=dict(A="second", B="collator"), rows=[dict(row=f"x{i:02d}") for i in range(1, 6)])
    A = {(1, f"x{i:02d}"): ("B", 90, "") for i in range(1, 6)}
    assert L.verdict(q, A)[:3] == ("collator", 5, 5)
    A[(1, "x05")] = ("A", 90, ""); assert L.verdict(q, A)[:3] == ("collator", 4, 5)
    A[(1, "x04")] = ("B", 50, ""); assert L.verdict(q, A)[0] is None                       # three of five at the certainty asked
    A[(1, "x04")] = ("?", 0, ""); assert L.verdict(q, A)[0] is None


def test_answers_with_a_bad_certainty_or_given_twice_are_refused():
    with tempfile.TemporaryDirectory() as d:
        for body in ("1\tx01\tA\t6.0\tloop\n", "1\tx01\tA\t90\tloop\n1\tx01\tB\t80\thook\n", "1\tx01\tA\t190\t-\n"):
            open(f"{d}/answers.tsv", "w").write(body)
            try: L.answers_of([d]); raise AssertionError(body)
            except ValueError: pass
        open(f"{d}/answers.tsv", "w").write("q1\tx01_a\tB\t85 %\thook\n"); assert L.answers_of([d]) == {(1, "x01"): ("B", 85, "hook")}


def _lists(d):
    tok = lambda text, second, same, row: dict(text=text, struck=False, row=row, k=1, cert=90, second=dict(text=second, same=same))
    toks = [tok(r"$\mathfrak{B}(a) \to \mathfrak{B}(b)$", r"$\mathfrak{L}(a) \to \mathfrak{L}(b)$", False, 1),      # differs in the letter only
            tok(r"$\mathfrak{B}(a) \lor c$", r"$\mathfrak{L}(a) \& c$", False, 2),                                    # and in a sign
            tok(r"$\mathfrak{K}(a, b)$", r"$\mathfrak{A}(a, b)$", False, 3),
            tok(r"$a \to b \to a$", r"$a \to b \to a$", True, 4)]
    json.dump(dict(tokens=toks, second_formula_reading=dict(by="second-model", formulas_only_the_second_reader_has=[])), open(f"{d}/lists/P1.json", "w"))
    key = [dict(q=1, page="P1", collator="FRB", second="FRL", label=dict(A="second", B="collator"), references=dict(A=0, B=3),
                rows=[dict(row="x01", tokens=[dict(k=0, places=[0, 1])]), dict(row="x02", tokens=[dict(k=1, places=[0])])]),
           dict(q=2, page="P1", collator="FRK", second="FRA", label=dict(A="collator", B="second"), references=dict(A=2, B=3),
                rows=[dict(row="x01", tokens=[dict(k=2, places=[0])])])]
    json.dump(key, open(f"{d}/KEY.json", "w"))
    open(f"{d}/answers/j1/answers.tsv", "w").write("1\tx01\tA\t92\tloop\n1\tx02\tA\t88\tloop\n2\tx01\tA\t95\thook\n")


def test_the_verdicts_change_a_letter_settle_a_formula_and_show_in_the_page():
    """Question 1 goes to the second reader's letter: the printed formulas take it; the one that differed in nothing
    else is settled, the one that also differs in a sign stays doubtful.  Question 2 goes to the collator's letter:
    nothing is retyped and the formula is settled.  Applying twice changes nothing more."""
    import collate as C
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(f"{d}/lists"); os.makedirs(f"{d}/answers/j1"); _lists(d)
        for _ in range(2):
            L.cmd_apply([f"{d}/KEY.json", f"{d}/answers", f"{d}/lists", "--by", "judge-model"])
            A = json.load(open(f"{d}/lists/P1.json")); t = A["tokens"]
            assert fnorm(t[0]["text"]) == fnorm(r"$\mathfrak{L}(a) \to \mathfrak{L}(b)$") and t[0]["third"]["settles"] and t[0]["third"]["was"].count("mathfrak{B}") == 2
            assert fnorm(t[1]["text"]) == fnorm(r"$\mathfrak{L}(a) \lor c$") and not t[1]["third"]["settles"]
            assert t[2]["text"] == r"$\mathfrak{K}(a, b)$" and t[2]["third"]["settles"] and "was" not in t[2]["third"] and "third" not in t[3]
            assert [q["judged"] for q in A["third_look"]["questions"]] == ["second", "collator"] and A["third_look"]["by"] == "judge-model"
        text = C.collated_text(A["tokens"], lambda t: None)
        assert text.count("?]") == 1 and r"[$\mathfrak{L}(a) \lor c$?]" in text
        sec = "\n".join(C.second_reading_section(A))
        assert "of the other 3, 2 differ only in a letter that a third look settled" in sec and "third look at one letter" in sec
        assert "Verdict: `\\mathfrak{L}` in 2 of 2 rows" in sec and "Verdict: `\\mathfrak{K}` in 1 of 1 rows" in sec and "0 for `\\mathfrak{L}`" in sec
        # five rows, four for the second reader's letter and one for the collator's: the dissenting row is not touched
        key = json.load(open(f"{d}/KEY.json")); A0 = json.load(open(f"{d}/lists/P1.json"))
        for t in A0["tokens"]:
            if t.get("third"): t["text"] = t["third"].get("was") or t["text"]; del t["third"]
        A0["tokens"] += [dict(A0["tokens"][0], row=10 + i) for i in range(3)]; json.dump(A0, open(f"{d}/lists/P1.json", "w"))
        key[0]["rows"] += [dict(row=f"x{3 + i:02d}", tokens=[dict(k=4 + i, places=[0, 1])]) for i in range(3)]; json.dump(key, open(f"{d}/KEY.json", "w"))
        open(f"{d}/answers/j1/answers.tsv", "a").write("1\tx03\tA\t90\t-\n1\tx04\tA\t90\t-\n1\tx05\tB\t90\tbowl\n")
        L.cmd_apply([f"{d}/KEY.json", f"{d}/answers", f"{d}/lists", "--by", "judge-model"]); t = json.load(open(f"{d}/lists/P1.json"))["tokens"]
        assert t[4]["third"]["settles"] and t[5]["third"]["settles"] and "mathfrak{L}" in t[5]["text"]
        assert not t[6]["third"]["settles"] and t[6]["text"].count("mathfrak{B}") == 2 and t[6]["third"]["looks"][0]["judged"] is None
        L.cmd_apply([f"{d}/KEY.json", f"{d}/answers", f"{d}/lists", "--by", "judge-model", "--skip", "1"])       # a verdict held back
        t = json.load(open(f"{d}/lists/P1.json"))["tokens"]
        assert t[0]["text"].count("mathfrak{B}") == 2 and not t[0]["third"]["settles"] and t[2]["third"]["settles"]


def test_two_verdicts_on_one_formula_do_not_move_each_others_places():
    """The other worker's case (advice/adviser/49-letters): the first reading is A+B=C, the second B+C=C, both letter
    questions go to the second reader.  The result is B+C=C whatever the order of the questions; a letter that is to
    become two different letters at two places does so; a Greek command is not glued to the letter after it."""
    assert L.swap_many("A+B=C", {"A": {0: "B"}, "B": {0: "C"}}) == ("B+C=C", 2)
    assert L.swap_many(r"\mathfrak{K}a \to \mathfrak{K}b", {"FRK": {0: r"\mathfrak{L}", 1: "R"}}) == (r"\mathfrak{L}a \to Rb", 2)
    assert fnorm(L.swap_many("fx = fy", {"f": {1: r"\phi"}})[0]) == fnorm(r"fx = \phi y")
    for order in ((0, 1), (1, 0)):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(f"{d}/lists"); os.makedirs(f"{d}/answers/j1")
            toks = [dict(text="$A+B=C$", struck=False, row=r, k=1, cert=90, second=dict(text="$B+C=C$", same=False)) for r in (1, 2, 3)]
            json.dump(dict(tokens=toks, second_formula_reading=dict(by="m", formulas_only_the_second_reader_has=[])), open(f"{d}/lists/P.json", "w"))
            qs = [dict(q=1, page="P", collator="A", second="B", label=dict(A="collator", B="second"), references=dict(A=1, B=1),
                       rows=[dict(row=f"x{i + 1:02d}", tokens=[dict(k=i, places=[0])]) for i in range(3)]),
                  dict(q=2, page="P", collator="B", second="C", label=dict(A="second", B="collator"), references=dict(A=1, B=1),
                       rows=[dict(row=f"x{i + 1:02d}", tokens=[dict(k=i, places=[0])]) for i in range(3)])]
            json.dump([qs[i] for i in order], open(f"{d}/KEY.json", "w"))
            open(f"{d}/answers/j1/answers.tsv", "w").write("".join(f"1\tx{i:02d}\tB\t99\t-\n2\tx{i:02d}\tA\t99\t-\n" for i in (1, 2, 3)))
            L.cmd_apply([f"{d}/KEY.json", f"{d}/answers", f"{d}/lists", "--by", "m"])
            for t in json.load(open(f"{d}/lists/P.json"))["tokens"]:
                assert fnorm(t["text"]) == fnorm("$B+C=C$") and t["third"]["settles"] and t["third"]["was"] == "$A+B=C$"


def test_a_blind_question_says_so_on_the_page_and_a_question_without_rows_changes_nothing():
    """The key of a packet built with --blind carries `blind` and the number of rows not asked; the page's paragraph
    says what the judge had and that those rows keep their mark.  A question no row of which could be asked gives no
    verdict and touches nothing."""
    import collate as C
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(f"{d}/lists"); os.makedirs(f"{d}/answers/j1"); _lists(d)
        key = json.load(open(f"{d}/KEY.json")); key[0].update(blind=True, left_out=2); key[1].update(blind=True, left_out=1, rows=[])
        json.dump(key, open(f"{d}/KEY.json", "w"))
        L.cmd_apply([f"{d}/KEY.json", f"{d}/answers", f"{d}/lists", "--by", "judge-model"])
        A = json.load(open(f"{d}/lists/P1.json")); t = A["tokens"]; sec = "\n".join(C.second_reading_section(A))
        assert t[0]["third"]["settles"] and "third" not in t[2] and [q["judged"] for q in A["third_look"]["questions"]] == ["second", None]
        assert "the photographs of 2 rows and nothing typed about them" in sec and "with the letter blanked" not in sec
        assert "2 more rows of the page, in which one of the two letters also stands at another place, were not asked and keep the mark." in sec
        assert "Such rows are not asked; nothing changed." in sec and "0 rows" not in sec


def test_two_questions_that_show_the_same_row_do_not_share_a_judge_folder():
    # the adviser's note 52-letter-sites: where rows are printed as typed, the letter one question blanks
    # stands in the other question's row
    rows = [{("p1", 3), ("p1", 4)}, {("p1", 4)}, {("p2", 1)}, {("p1", 3)}, {("p3", 2)}]
    assert L.judge_folders(rows, 3, apart=False) == [1, 1, 1, 2, 2]          # as the packets were built
    got = L.judge_folders(rows, 3)
    assert got == [1, 2, 1, 2, 1]
    for i in range(len(rows)):
        for j in range(i):
            assert got[i] != got[j] or not rows[i] & rows[j]
    assert max(got.count(k) for k in set(got)) <= 3
    free = [{("p", n)} for n in range(7)]
    assert L.judge_folders(free, 3) == L.judge_folders(free, 3, apart=False) == [1, 1, 1, 2, 2, 2, 3]   # nothing shared: the same folders
