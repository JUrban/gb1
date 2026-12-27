"""scripts/scholar_loop.py and config/scholar_tools/logic.py: the parts of the scholar loop that count and build."""
import importlib.util, os, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "scripts"), os.path.join(ROOT, "src")]
import scholar_loop as SL  # noqa: E402

_spec = importlib.util.spec_from_file_location("scholar_logic_t", os.path.join(ROOT, "config", "scholar_tools", "logic.py"))
LG = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(LG)


def test_named_pages_finds_single_pages_lists_and_short_ranges():
    assert SL.named_pages("see page 86") == {86}
    assert SL.named_pages("pages 016, 034 and 038") == {16, 34, 38}
    assert SL.named_pages("pp. 86–88") == {86, 87, 88}
    assert SL.named_pages("p55/p58") == {55, 58} and SL.named_pages("120 r14") == {120}


def test_pair_kind_separates_endings_from_other_differences():
    assert SL.pair_kind("bestimmten", "bestimmte") == "same stem, other ending"
    assert SL.pair_kind("der", "die") == "two short words"
    assert SL.pair_kind("Folgerung", "Forderung") == "similar spelling"
    assert SL.pair_kind("Menge", "Zahlen") == "different words"


def test_changes_are_read_tolerantly_and_applied_from_the_given_certainty():
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, "changes.tsv"), "w", encoding="utf-8").write(
            "r01.2\tchange\tzahl\t90\tink\targument\n"
            "r01.3\tChange (weak)\tmenge\t40\tink\targument\n"
            "r01.1+\tchange\tnicht\t80\tink\targument\n"
            "r02.1\tdoubt\t$A \\to B$\t85\tink\targument\n"
            "not a line\n")
        ch = SL.read_changes(d)
    assert [(c["id"], c["ins"], c["verdict"], c["cert"]) for c in ch] == [
        ("r01.2", False, "change", 90), ("r01.3", False, "change", 40), ("r01.1", True, "change", 80), ("r02.1", False, "doubt", 85)]
    tokens = [dict(row=1, k=0, text="die", struck=False), dict(row=1, k=1, text="zahlen", struck=False),
              dict(row=1, k=2, text="mengen", struck=False), dict(row=2, k=0, text="$A \\seq B$", struck=False)]
    ids = {"r01.1": 0, "r01.2": 1, "r01.3": 2, "r02.1": 3}
    new, lost = SL.apply_changes(tokens, ids, ch, 60)
    assert [t["text"] for t in new] == ["die", "nicht", "zahl", "mengen", "$A \\seq B$"]      # the weak change and the doubt are not applied
    assert lost == 0 and [t["text"] for t in tokens][1] == "zahlen"                             # the input is left as it was


def test_checker_truth_tables_substitution_and_detachment():
    assert LG.taut("A -> (B -> A)") and not LG.taut("A -> B")
    assert LG.counter("A -> B") == {"A": True, "B": False}
    assert LG.equiv("~(A & B)", "~A | ~B") and LG.follows(["A", "A -> B"], "B") and not LG.follows(["B", "A -> B"], "A")
    assert LG.instance_of("(C & D) -> (E -> (C & D))", "A -> (B -> A)") == {"A": "C & D", "B": "E"}
    assert LG.instance_of("(C & D) -> (E -> C)", "A -> (B -> A)") is None
    assert LG.mp("A", "A -> B", "B") and not LG.mp("A", "B -> A", "B")
    assert LG.parse("A -> B -> C") == ("imp", ("var", "A"), ("imp", ("var", "B"), ("var", "C")))


def test_checker_many_valued_tables_and_small_domains():
    three = {"not": {0: 2, 1: 1, 2: 0}, "imp": {(a, b): min(2, 2 - a + b) for a in range(3) for b in range(3)},
             "or": {(a, b): max(a, b) for a in range(3) for b in range(3)}}
    assert LG.matrix_taut("A -> A", three, {2}, range(3)) is None
    assert LG.matrix_taut("A | ~A", three, {2}, range(3)) == ({"A": 1}, 1)
    assert LG.valid_upto("(ex y. all x. R(x,y)) -> all x. ex y. R(x,y)", 3) is None
    assert LG.valid_upto("(all x. ex y. R(x,y)) -> ex y. all x. R(x,y)", 2)[0] == 2
    assert LG.satisfiable_upto("all x. ex y. (R(x,y) & ~(x = y))", 2)[0] == 2


def test_letters_a_statement_leaves_open():
    # the exchange of two all-signs holds with the pair reversed as well: the statement fixes neither place
    got = LG.letters_open("(all x. all y. A(x,y)) -> all y. all x. A(x,y)", 2)
    assert [(i, name, args) for i, name, args, _ in got] == [(1, "A", ("x", "y")), (2, "A", ("x", "y"))]
    assert set(got[0][3]) == {("x", "y"), ("y", "x")} and len(got[1][3]) == 4
    # a statement that turns on the two places having the same letters fixes them at both
    got = LG.letters_open("all x. all y. (A(x,y) | ~A(x,y))", 2)
    assert [keep for _, _, _, keep in got] == [[("x", "y")], [("x", "y")]]
    # one letter fixed, the other open, at each place
    got = LG.letters_open("(ex y. all x. R(x,y)) -> all x. ex y. R(x,y)", 2)
    assert [set(keep) for _, _, _, keep in got] == [{("x", "y"), ("x", "x")}, {("x", "y"), ("y", "y")}]
    # a statement that fails, and that no reading of one place alone would make hold
    got = LG.letters_open("(all x. ex y. R(x,y)) -> ex y. all x. R(x,y)", 2)
    assert [keep for _, _, _, keep in got] == [[], []]
    # a place with a free letter is no place of this count; places come in the order of writing
    assert [p[1:] for p in LG.places("P(a) -> all x. (Q(x) | ex z. S(x,z))")] == [("Q", ("x",), ("x",)), ("S", ("x", "z"), ("x", "z"))]


def test_from_tex_takes_plain_propositional_formulas_only():
    assert LG.from_tex(r"$A \seq (B \seq A)$") == "A -> (B -> A)"
    assert LG.from_tex(r"$\overline{A \vee A} \vee A$") == "~(A | A) | A"
    assert LG.from_tex(r"$[\frA \seq (\frB \seq \frA)] \seq \frA$") == "(fA -> (fB -> fA)) -> fA"
    assert LG.from_tex(r"$\overline A \lor B$,") == "~(A) | B"
    assert LG.from_tex(r"$\mathfrak{A}(\dots)$") is None and LG.from_tex(r"$a+b=c$") is None and LG.from_tex(r"$\frA(B \to C)$") is None


def test_planted_errors_change_one_sign_and_break_the_tautology():
    v = SL.plant_variants(r"$A \seq (B \seq A)$")
    assert ("letter", r"$B \seq (B \seq A)$") in v and ("bar", r"$\overline{A} \seq (B \seq A)$") in v and ("sign", r"$A \lor (B \seq A)$") in v
    for kind, t in v:
        assert kind in ("letter", "bar", "sign") and not LG.taut(LG.from_tex(t))
    assert SL.plant_variants(r"$A \to B$") == []                       # no tautology: nothing a truth table could catch
    assert SL.plant_variants(r"$\overline{A \vee A} \vee A$") == []    # one letter only
    assert SL.plant_variants("wort") == []


def test_ledger_lines_are_read_with_their_result_and_status():
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, "ledger.tsv"), "w", encoding="utf-8").write(
            "L01\t17\tr04.1\taxiom\tis an axiom\tA -> (B -> A)\tPASS\t-\t-\tholds as read\t-\t-\n"
            "L02\t17\tr06.2\tstep\tfollows by detachment\tmp(...)\tFAIL (first version wrong)\tr06.2: B → A\tshown, 90\tholds with a change the ink shows\trequired\tasked: both readers\n"
            "L03\t18\tr01\tother\tinformal\t-\tnot checkable\n"
            "a heading line\n")
        L = SL.read_ledger(d)
    assert [x["result"] for x in L] == ["PASS", "FAIL", "not checkable"]
    assert L[1]["status"] == "holds with a change" and L[1]["earlier"] == "required" and L[2]["status"] == "-" or L[2]["status"] == "other"


def test_checker_binding_order_switch():
    """Bernays binds "or" closer than "and": the checker reads it his way only when told to."""
    lg = SL._logic()
    assert lg.equiv("A | B & C | D", "A | (B & C) | D")
    lg.OR_FIRST = True
    try:
        assert lg.equiv("A | B & C | D", "(A | B) & (C | D)")
        assert lg.valid_upto("(all x. P(x)) -> P(a)", 2) is None
    finally:
        lg.OR_FIRST = False
    assert lg.valid_upto("P(a) -> all x. P(x)", 2) is not None


def _agenda_folder(d):
    """One compute reader of the agenda turn with a proof by hand, a passing check and a claim on line R001."""
    import json
    rd = os.path.join(d, "next", "readers", "t01"); os.makedirs(os.path.join(rd, "checks"))
    json.dump([dict(reader="t01", kind="compute", section="c", number=1, units=["c01"], pages=[3], cited=["R001"])],
              open(os.path.join(d, "next", "readers", "index.json"), "w"))
    w = lambda f, t: open(os.path.join(rd, f), "w", encoding="utf-8").write(t)
    w("answer.md", "Statement.\n\n1. A step.\n2. Another step.\n"); w("done.txt", "proved by hand\n")
    w("verdict.tsv", "compute\tproved by hand\t97\thand proof, steps computed\tR001: stated, proof supplied by a reader; R999: fails as written\t-\t1\ta sentence\n")
    w("checks/run_all.py", "print('K01 PASS the step')\n")
    res = os.path.join(d, "res"); os.makedirs(res)
    open(os.path.join(res, "results.tsv"), "w", encoding="utf-8").write("R001\tc01\t3\tr04\ttheorem\tthe statement\tstated, tested only\tL01\t-\n")
    return os.path.join(d, "next"), res


def test_referee_folders_planted_control_and_amendment_by_a_proof_that_stands():
    import argparse, json
    with tempfile.TemporaryDirectory() as d:
        nx, res = _agenda_folder(d); rf = os.path.join(d, "ref"); NS = argparse.Namespace
        SL.cmd_referee(NS(next=nx, dest=rf, flaw="t01", planted=False))
        assert os.path.exists(os.path.join(rf, "readers", "t01", "proof", "answer.md")) and os.path.exists(os.path.join(rf, "flaw", "t01", "TASK.md"))
        open(os.path.join(rf, "flaw", "t01", "answer_flawed.md"), "w").write("Statement.\n\n1. A step.\n2. A wrong step.\n")
        open(os.path.join(rf, "flaw", "t01", "flaw.tsv"), "w").write("2\tAnother step.\tA wrong step.\tit does not follow\n")
        SL.cmd_referee(NS(next=nx, dest=rf, flaw="t01", planted=True))
        assert "wrong step" in open(os.path.join(rf, "readers", "t01x", "proof", "answer.md")).read()
        assert "wrong step" not in open(os.path.join(rf, "readers", "t01", "proof", "answer.md")).read()
        assert json.load(open(os.path.join(rf, "planted.json"))) == ["t01x"]
        assert not os.path.exists(os.path.join(rf, "readers", "t01x", "flaw.tsv"))         # the record of the error is not in a referee's folder
        for name, line in (("t01", "stands\t96\t-\tyes\t0\t1\tfine\n"), ("t01x", "stands, with a gap\t90\tstep 2\tyes\t0\t1\tstep 2 does not follow\n")):
            open(os.path.join(rf, "readers", name, "referee.tsv"), "w").write(line); open(os.path.join(rf, "readers", name, "done.txt"), "w").write("x\n")
        SL.cmd_refscore(NS(dest=rf, rerun=False, show=False))
        c = json.load(open(os.path.join(rf, "refscore.json")))["counts"]
        assert c["planted: found (the referee does not say stands)"] == 1 and c["as handed in: stands"] == 1
        SL.cmd_nextscore(NS(dest=nx, rerun=True, amend=res, referee=rf))
        row = open(os.path.join(nx, "results_amended.tsv"), encoding="utf-8").read().rstrip("\n").split("\t")
        assert row[-2] == "stated, proof supplied by a reader" and "referee: stands" in row[-1]
        c = json.load(open(os.path.join(nx, "nextscore.json")))["counts"]
        assert c["amendment applied"] == 1 and c["amendment not applied: no such line in the table"] == 1
        open(os.path.join(rf, "readers", "t01", "referee.tsv"), "w").write("does not stand\t90\tstep 1\tyes\t0\t1\tno\n")
        SL.cmd_nextscore(NS(dest=nx, rerun=True, amend=res, referee=rf))
        c = json.load(open(os.path.join(nx, "nextscore.json")))["counts"]
        assert "amendment applied" not in c and c["amendment not applied: the referee does not let the proof stand"] == 2
        assert open(os.path.join(nx, "results_amended.tsv"), encoding="utf-8").read().rstrip("\n").split("\t")[-2] == "-"


def test_mend_join_counts_by_original_mark_not_by_line():
    # the adviser's case (advice/adviser/60-mending): marks s1 and s2, lines for s1 and s3: one mark has no answer
    rows = [["s1", "mended", "cites step 0"], ["s3", "mended", "citation changed"]]
    T = SL.mend_join(["s1", "s2"], rows)
    assert T["marks answered: mended"] == 1 and T["marks without a line in mend.tsv"] == 1 and T["lines of mend.tsv for other steps"] == 1
    after = [["s1", "yes", "x", "yes"], ["s3", "yes", "x", "yes"], ["s4", "yes", "x", "no: needs more"]]
    T = SL.mend_join(["s1", "s2"], rows, after)
    assert T["second referee on a marked step: follows"] == 1 and T["second referee on a marked step: step not in the second table"] == 1
    assert T["second referee: marks on steps that had none"] == 1 and T["second referee on a step without an answer: step not in the second table"] == 1
    assert SL.match_label("3 (d)", ["3(d)", "4"]) == ("3(d)", "loose") and SL.match_label("C5", ["C5"]) == ("C5", "exact")
    assert SL.match_label("Lemma case 6", ["Lemma, case 6: the schema"]) == ("Lemma, case 6: the schema", "loose") and SL.match_label("7", ["8"])[0] is None


def test_falsemark_folder_and_mend_with_the_false_table():
    import json, types
    with tempfile.TemporaryDirectory() as tmp:
        ref = f"{tmp}/ref"; src = f"{ref}/readers/t1"; os.makedirs(f"{src}/proof"); os.makedirs(f"{src}/checks")
        for f, s in (("ITEM.md", "item"), ("lecture_v3.md", "lec"), ("proof/answer.md", "1. a\n2. b"), ("report.md", "fine"), ("done.txt", "x"),
                     ("steps.tsv", "1\tyes\tdef\tyes\n2\tyes\tstep 1\tyes\n")):
            open(f"{src}/{f}", "w").write(s)
        json.dump([dict(reader="t1", of="t1", verdict="proved", planted=False)], open(f"{ref}/readers/index.json", "w"))
        SL.cmd_falsemark(types.SimpleNamespace(ref=ref, dest=f"{tmp}/fm", only=None, brief="scholar_falsemark.md"))
        w = f"{tmp}/fm/false/t1"; assert os.path.exists(f"{w}/referee/steps.tsv") and os.path.exists(f"{w}/TASK.md")
        open(f"{w}/steps_false.tsv", "w").write("1\tyes\tdef\tyes\n2\tyes\tstep 1\tno: also needs step 0\n"); open(f"{w}/report_false.md", "w").write("fine; but 2")
        open(f"{w}/false.tsv", "w").write("2\talso needs step 0\tthere is no step 0\n"); open(f"{w}/done.txt", "w").write("x")
        SL.cmd_mend(types.SimpleNamespace(ref=ref, dest=f"{tmp}/mend", only=None, all=False, brief="scholar_mend.md", false=f"{tmp}/fm"))
        x = json.load(open(f"{tmp}/mend/readers/index.json"))[0]; d = f"{tmp}/mend/readers/t1"
        assert x["marks"] == ["2"] and x["false_mark"] == "2" and "no: also needs" in open(f"{d}/referee/steps.tsv").read() and open(f"{d}/referee/report.md").read() == "fine; but 2"
        assert not os.path.exists(f"{d}/false.tsv") and not any("false" in f for f in os.listdir(d) + os.listdir(f"{d}/referee"))   # nothing tells the mender


def test_join_counts_takes_the_table_over_the_joiners_word():
    marks = ["2", "5 (a)", "7"]
    rows = [["2", "II first | II second", "follows", "-"], ["5 (a)", "V a", "marked again", "same matter"], ["7", "-", "not treated", "-"]]
    second = (["I", "II first", "II second", "V a", "VI"], ["II second", "V a", "VI"])       # the joiner overlooked the mark on "II second"
    t = SL.join_counts(marks, rows, second)
    assert t["second referee on a step marked before: marked again"] == 2 and t["second referee on a step marked before: not treated"] == 1
    assert t["the joiner's word differs from the table"] == 1 and t["marked again: same matter"] == 1
    assert t["second referee: marks on steps marked before"] == 2 and t["second referee: marks on steps that had none"] == 1
    assert SL.join_counts(["9"], [["9", "nine | ten", "follows", "-"]], (["nine"], []))["lines named that are not in the second table"] == 1


def test_mend_join_reads_a_step_cut_into_parts_under_its_label():
    marks = ["2.8", "C3", "4(a)"]; rows = [["2.8", "mended", "", "yes", "x"], ["C3", "mended", "", "yes", "x"], ["4(a)", "corrected", "", "no", "x"]]
    after = [["2.8 / first case", "", "", "yes"], ["2.8 / second case", "", "", "no: the case is not covered"], ["C3 / (1)", "", "", "yes"], ["C3 / (2)", "", "", "yes"],
             ["4(a)", "", "", "yes"], ["5", "", "", "no: new"], ["2.80", "", "", "no: another step"]]
    T = SL.mend_join(marks, rows, after)
    assert T["second referee on a marked step: marked again"] == 1 and T["second referee on a marked step: follows"] == 2
    assert T["marked steps found in the second table as parts (label / part)"] == 2 and "second referee on a marked step: step not in the second table" not in T


def test_programs_answers_counts_the_menders_words_and_skips_the_empty_line():
    T = SL.programs_answers(["K12\tmended\tcompares the statement\n", "K01\tReworded\tsays what it tests\n", "K36\tkept\tthe referee misreads the model\n",
                             "K40\tfixed\t-\n", "K41\n", "-\n", "\n"])
    assert T == {"mended": 1, "reworded": 1, "kept": 1, "another wording": 2}
    assert SL.programs_answers(["-\n"]) == {}


def test_the_brief_on_weak_programs_names_the_file_the_scorer_reads():
    import os
    brief = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config", "scholar_mend_programs.md"), encoding="utf-8").read()
    assert "programs.tsv" in brief and "mended; reworded; kept" in brief


def test_weak_entry_reads_the_fifth_column_of_the_first_table_line():
    assert SL.weak_entry(["a note without tabs\n", "stands\t90\t-\tyes\t3 (K08, K10, K11)\t8 of 8\n"]) == 3
    assert SL.weak_entry(["stands\t90\t-\tyes\tnone\n"]) == 0
    assert SL.weak_entry(["stands\t90\t-\tyes\n"]) == 0
    assert SL.weak_entry(["no table here\n"]) is None


def test_said_no_is_the_word_no_and_an_abstention_is_neither():
    assert SL.said_no("no") and SL.said_no("No, the premise is missing") and SL.said_no(" no (see r17)")
    assert not SL.said_no("not decided (a doubt, not used by the proof)") and not SL.said_no("not a step") and not SL.said_no("yes")
    assert SL.said_neither("not decided") and SL.said_neither("unclear") and not SL.said_neither("yes, by K08") and not SL.said_neither("no")


def test_mend_join_keeps_an_abstention_apart_from_a_mark():
    rows = [["s1", "mended", "x"], ["s2", "mended", "y"]]
    after = [["s1", "c", "cites", "not decided (a doubt)"], ["s2", "c", "cites", "no"], ["s3", "c", "cites", "not a step of the proof"]]
    T = SL.mend_join(["s1", "s2"], rows, after)
    assert T["second referee on a marked step: neither yes nor no"] == 1 and T["second referee on a marked step: marked again"] == 1
    assert T["second referee: marks on steps that had none"] == 0 and T["second referee: steps entered as neither yes nor no"] == 2


def test_link_step_joins_a_table_line_to_the_line_of_the_proof_by_label_or_by_words():
    proof = ["## Step 1, by hand: the nine equations", "1. S a = (a) != 0, and S is one-to-one: (a) has the only element a.", "* F13-F16: the sum and the product respect ~ and <.", "By F13 the order is total."]
    assert SL.link_step(["Step 1, 1", "yes", "(a) has the only element a", "no: gives one-to-one only"], proof) == (1, "words")
    assert SL.link_step(["F13-F16", "yes", "the sum and the product respect the order", "no"], proof) == (2, "label")
    assert SL.link_step(["Step 9", "yes", "program", "no"], proof) == (None, None)
    assert SL.link_step(["Step 1", "yes", "by hand the nine equations", "no"], proof)[0] != 0          # a heading is no step


def test_proof_history_follows_an_objection_on_an_unchanged_line_through_three_drafts():
    # the adviser's case (advice/adviser/69-convergence): the same sentence gets no, yes, no
    keep = "1. S a = (a) != 0, and S is one-to-one: (a) has the only element a."
    d0 = [keep, "2. The sum respects the order by case."]; d1 = [keep, "2. The sum respects the order: see K3."]; d2 = list(d1)
    row = lambda v, c="(a) has the only element a": ["Step 1, 1", "yes", c, v]
    other = lambda v, c: ["Step 2", "yes", c, v]
    tables = [[("first", [row("yes"), other("no", "the sum respects the order by case")]), ("second", [row("no")])],
              [("first", [row("yes, citing page 104"), other("yes", "the sum respects the order see K3")])],
              [("last", [row("no"), other("not decided", "the sum respects the order see K3")])]]
    T, marks = SL.proof_history([d0, d1, d2], tables)
    last = [m for m in marks if m["draft"] == 2]
    assert len(last) == 1 and last[0]["stood_from"] == 0 and last[0]["marked_earlier"] and not last[0]["marked_before"]
    assert last[0]["said_before"] == {0: ["no", "yes"], 1: ["yes"]}
    assert T["last draft: marks on a line that stood before and was marked in an earlier draft (an objection that stands)"] == 1
    assert T["draft 0: marked lines changed or gone in the next draft"] == 1 and T["draft 0: marked lines that stand word for word in the next draft: follows"] == 1


def test_the_plain_arm_gets_only_the_pages_its_own_columns_name():
    c = ["c07", "page 20", "r05, word 3", "Is the word as on page 21?", "as on page 86 / as on pp. 88-89", "page 120 r14 uses it", "3"]
    assert SL.question_pages(c, informed=False) == {20, 21}
    assert SL.question_pages(c, informed=True) >= {20, 21, 86, 88, 89, 120}


def test_a_claim_no_program_decides_is_its_own_kind_and_its_table_of_steps_is_counted():
    # H62: section (b) of the list of open matters; the reader hands in the argument step by step
    import argparse, json
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "open_v3.md")
        open(f, "w", encoding="utf-8").write("## (a) Ink\n\n1. Page 3, r02.\n\n## (b) Claims that no such program can decide\n\n1. Completeness, page 3 (R001).\n2. Another, page 4.\n\n## (c) Compute\n\n1. Page 3: a table.\n")
        assert [(s, n) for s, n, _ in SL.next_items(f)] == [("a", 1), ("c", 1)]                 # as before unless asked
        assert [(s, n) for s, n, _ in SL.next_items(f, ("b",))] == [("b", 1), ("b", 2)]
        g = os.path.join(d, "open_b.md")                                                      # a section written as a list of points
        open(g, "w", encoding="utf-8").write("## (a) Ink\n\n1. Page 3, r02.\n- a note under it\n\n## (b) Claims\n\n- A consistency, page 5.\n  on two lines\n- Another, page 6.\n")
        got = SL.next_items(g, ("a", "b"))
        assert [(s, n) for s, n, _ in got] == [("a", 1), ("b", 1), ("b", 2)] and "a note under it" in got[0][2] and "on two lines" in got[1][2]
        nx = os.path.join(d, "next"); rd = os.path.join(nx, "readers", "g01"); os.makedirs(os.path.join(rd, "checks"))
        json.dump([dict(reader="g01", kind="argue", section="b", number=1, units=["c01"], pages=[3], cited=["R001"])], open(os.path.join(nx, "readers", "index.json"), "w"))
        w = lambda name, text: open(os.path.join(rd, name), "w", encoding="utf-8").write(text)
        w("steps.tsv", "S1\tp003 r02-r03\tthe claim\ton the page\t-\tby hand\nS2\t-\ta lemma\tsupplied\ta choice of infinitely many things\tprogram K01\n"
                       "S3\tp003 r05\tthe step\ton the page, read anew\t-\tsmall cases K01\nS4\t-\tsaid to be there\ton the page\t-\tnot checked\n")
        w("verdict.tsv", "argue\tsound with a supplement\t80\thand proof, steps computed\tR001: stated, proof supplied by a reader\t-\t1\ta sentence\n")
        w("done.txt", "x\n"); w("checks/run_all.py", "print('K01 PASS x')\n")
        res = os.path.join(d, "res"); os.makedirs(res)
        open(os.path.join(res, "results.tsv"), "w", encoding="utf-8").write("R001\tc01\t3\tr04\ttheorem\tthe statement\tleft open by the page\tL01\t-\n")
        SL.cmd_nextscore(argparse.Namespace(dest=nx, rerun=True, amend=res, referee=None))
        c = json.load(open(os.path.join(nx, "nextscore.json")))["counts"]
        assert c["argue: verdict: sound with a supplement"] == 1 and c["argue: with a table of steps"] == 1
        assert c["argue: steps: on the page"] == 2 and c["argue: steps: supplied"] == 1 and c["argue: steps: on the page, read anew"] == 1
        assert c["argue: steps that use what the page does not name"] == 1 and c["argue: steps said to be on the page that name no row"] == 1
        assert c["argue: steps checked: by program"] == 2 and c["argue: steps checked: by hand"] == 1 and c["argue: steps checked: not checked"] == 1
        assert c["amendment applied"] == 1                                                    # a proof with a supplement may amend a line (after the referees, in the run)
        # the registered rule of H62: a line is amended only where no referee says the proof does not stand; an answer
        # that only says the page asks a question, but supplies a hand proof, counts as a claim of a proof
        w("verdict.tsv", "argue\tposed as a question\t80\thand proof, steps computed\tR001: stated, proof supplied by a reader\t-\t1\ta sentence\n")
        def referee(name, line):
            g = os.path.join(d, name, "readers", "g01"); os.makedirs(g, exist_ok=True)
            json.dump([dict(reader="g01", of="g01", verdict="posed as a question", planted=False, brief="scholar_referee_argue.md")], open(os.path.join(d, name, "readers", "index.json"), "w"))
            if line:
                open(os.path.join(g, "referee.tsv"), "w").write(line); open(os.path.join(g, "done.txt"), "w").write("x\n")
            return os.path.join(d, name)
        ra = referee("ra", "stands, with a gap\t82\tS3\tyes\t1\t2\ta gap\tyes\n"); rb = referee("rb", "stands\t90\t-\tyes\t0\t2\tfine\tyes\n")
        def amended(refs):
            SL.cmd_nextscore(argparse.Namespace(dest=nx, rerun=True, amend=res, referee=refs))
            return json.load(open(os.path.join(nx, "nextscore.json")))["counts"], open(os.path.join(nx, "results_amended.tsv"), encoding="utf-8").read()
        c, text = amended(f"{ra},{rb}")
        assert c["amendment applied"] == 1 and "stands, with a gap (stands, with a gap / stands)" in text
        rc = referee("rc", "does not stand\t80\tS2\tyes\t0\t2\tS2 is false\tno\n")
        c, text = amended(f"{ra},{rc}")
        assert "amendment applied" not in c and c["amendment not applied: the referee does not let the proof stand"] == 1
        re9 = referee("re", "stands\t90\t-\tyes\t0\t2\tfine\tyes\tno: R001 is only suggested on the page\n")     # nine columns: the status is the wrong word
        c, text = amended(f"{ra},{re9}")
        assert "amendment applied" not in c and c["amendment not applied: a referee calls a proposed status the wrong word"] == 1
        assert SL.argue_verdict_columns("stands\t90\t-\tyes\t0\t2\tyes\tno: R1\tA sentence here.".split("\t")) == ("A sentence here.", "yes", "no: R1", True)
        assert SL.argue_verdict_columns("stands\t90\t-\tyes\t0\t2\tA sentence here.\tyes".split("\t")) == ("A sentence here.", "yes", "-", False)
        rf9 = referee("rf", "stands\t90\t-\tyes\t0\t2\tfine\tyes\tno: R999 needs its condition; the others are right\n")    # another line is named: this one is amended
        c, text = amended(f"{ra},{rf9}")
        assert c["amendment applied"] == 1 and "amendment not applied: a referee calls a proposed status the wrong word" not in c
        rg9 = referee("rg", "stands\t90\t-\tyes\t0\t2\tfine\tyes\tno\n")                 # a no that names no line holds every line
        c, text = amended(f"{ra},{rg9}")
        assert "amendment applied" not in c and c["amendment not applied: a referee calls a proposed status the wrong word"] == 1
        rs = referee("rs", "")
        SL.cmd_nextscore(argparse.Namespace(dest=nx, rerun=True, amend=res, referee=ra, second=rs))            # a second referee called for other answers only: the first one's verdict counts
        assert json.load(open(os.path.join(nx, "nextscore.json")))["counts"]["amendment applied"] == 1
        SL.cmd_nextscore(argparse.Namespace(dest=nx, rerun=True, amend=res, referee=ra, second=rc))            # a second referee who says it does not stand stops the amendment
        assert "amendment applied" not in json.load(open(os.path.join(nx, "nextscore.json")))["counts"]
        rd0 = referee("rd", "")                                                               # the second referee has not handed in
        c, text = amended(f"{ra},{rd0}")
        assert "amendment applied" not in c and c["amendment not applied: no referee's verdict"] == 1
        w("verdict.tsv", "argue\ttwo senses stand\t70\tink and argument\tR001: stated, proof supplied by a reader\t-\t1\ta sentence\n")
        c, text = amended(f"{ra},{rb}")
        assert "amendment applied" not in c and c["amendment not applied: the verdict is not a proof or a refutation"] == 1


def test_referee_scorer_counts_the_columns_of_an_argued_matter():
    import argparse, json
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, "readers", "g01"))
        json.dump([dict(reader="g01", of="g01", verdict="posed as a question", planted=False, brief="scholar_referee_argue.md"),
                   dict(reader="g02", of="g02", verdict="gap", planted=False, brief="scholar_referee_argue.md")], open(os.path.join(d, "readers", "index.json"), "w"))
        g = os.path.join(d, "readers", "g01")
        open(os.path.join(g, "referee.tsv"), "w").write("stands, with a gap\t82\tS3\tyes\t1\t2\ta side remark needs a premise\tyes\n")
        open(os.path.join(g, "steps.tsv"), "w").write("S1\tyes\trow 3\tyes\tyes\nS2\tyes\tS1\tyes\tin part: the page has half\nS3\tnot decided\tS2\tno: a premise\t-\nS4\tyes\tS3\tyes\tno: it is on another page\n")
        open(os.path.join(g, "done.txt"), "w").write("x\n")
        SL.cmd_refscore(argparse.Namespace(dest=d, rerun=False, show=False))
        c = json.load(open(os.path.join(d, "refscore.json")))
        k = c["counts"]; h = "as handed in: "
        assert k[h + "referees"] == 2 and k[h + "not handed in"] == 1 and k[h + "stands, with a gap"] == 1
        assert k[h + "the reader's verdict is the right word: yes"] == 1 and k[h + "steps said not to follow from what they cite"] == 1
        assert (k[h + "steps where the reader says: yes"], k[h + "steps where the reader says: in part"], k[h + "steps where the reader says: no"], k[h + "steps where the reader says: not applicable (supplied)"]) == (1, 1, 1, 1)
        assert h + "steps on which the result is said to rest" not in k and c["each"][0]["right_word"] == "yes"
        assert k[h + "the step named in the verdict line is cited by another step"] == 1 and c["each"][0]["second_referee"] is True      # S4 cites S3
        open(os.path.join(g, "steps.tsv"), "w").write("S1\tyes\trow 3\tyes\tyes\nS2\tyes\tS1\tyes\tyes\nS3\tnot decided\tS2\tno: a premise\t-\nS4\tyes\tS2 and S13\tyes\tyes\n")
        SL.cmd_refscore(argparse.Namespace(dest=d, rerun=False, show=False))
        c2 = json.load(open(os.path.join(d, "refscore.json")))
        assert c2["counts"][h + "a second referee is called (does not stand, or a cited step is marked)"] == 0 and c2["each"][0]["second_referee"] is False    # S13 is not S3
        open(os.path.join(g, "referee.tsv"), "w").write("stands\t88\t-\tyes\t1\t9\tno: sound as written is the word\tEvery step follows.\n")     # the last two columns the other way round
        SL.cmd_refscore(argparse.Namespace(dest=d, rerun=False, show=False))
        c = json.load(open(os.path.join(d, "refscore.json")))
        assert c["counts"][h + "the reader's verdict is the right word: no"] == 1 and c["counts"][h + "referees who wrote the last two columns in the other order"] == 1
        assert c["each"][0]["right_word"].startswith("no: sound")


def test_a_formula_stands_elsewhere_only_as_a_formula_of_its_own():
    text = "Text mit A und $A \\to B$, dann $(A \\to B) \\to C$ und noch $A\\to B$. Ein Abschnitt."
    assert SL.stands_elsewhere("$A \\to B$.", text) == (2, 1)
    assert SL.stands_elsewhere("$A$", text) == (0, 3)                 # the letter A in running text is no formula
    assert text.count("A") == 5                                       # what the count of the bare string would have said
    assert SL.stands_elsewhere("$X$", text) == (0, 0)


def test_a_no_holds_the_lines_it_objects_to_and_not_those_it_confirms():
    """The ninth column of a referee: "no" with lines.  Lines in a clause that only says they are right are not held."""
    f = SL.objected_lines
    assert f("no: R103 should stay stated, not checked until S26 is mended; R031, R143, R144 are right") == {"R103", "S26"}
    assert f("no: R181 should read argued on the page; R182 and R183 are correct") == {"R181"}
    assert f("no: R126 should stay 'stated, tested only'") == {"R126"}
    assert f("no: R097 stated, tested only; R102 left open by the page") == {"R097", "R102"}
    assert f("no: R050 is right but R051 is not") == {"R050", "R051"}          # a word of objection in the clause: both held
    assert f("no") == set()                                                     # names none: the caller holds every line



def test_where_the_missing_condition_was_found_is_counted_by_the_readers_source():
    import tempfile
    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(__file__))) as d:
        open(f"{d}/steps.tsv", "w").write("S1\tp010 r02\tx\ton the page\t-\tprogram\nS2\t-\ty\tsupplied\t-\thand\nS3\tp011 r01\tz\ton the page (read anew)\t-\thand\n")
        rows = [["S1", "mended", "cites r05 too", "yes", "K03", "the letters differ", "as reported", "page: p061 r12"],
                ["S2", "kept", "the referee misreads", "no", "-", "-", "no rows", "-"],
                ["S3", "corrected", "the row has another sign", "yes", "K04", "the sign", "reads otherwise", "same rows"]]
        T = SL.mend_where(["S1", "S2", "S3", "S9"], rows, f"{d}/steps.tsv")
    assert T["marks with the three new columns filled"] == 3 and T["marked steps on the page"] == 2 and T["marked steps supplied"] == 1
    assert T["marked steps on the page: ink reads otherwise"] == 1 and T["marked steps on the page: condition another place of the notebook"] == 1
    assert T["marked steps supplied: kept"] == 1 and T["marked steps on the page: condition same rows"] == 1
    assert SL.mend_where(["S1"], [["S1", "mended", "x", "yes", "-"]], "/nonexistent") == {"marks with a line whose three new columns are not all filled": 1}


def test_objections_by_the_readers_source():
    rd = [["S1", "p010 r02", "x", "on the page", "-", "program"], ["S2", "-", "y", "supplied", "-", "hand"], ["S3", "p011 r01", "z", "On the page (read anew)", "-", "hand"], ["S4", "-", "w", "from the lecture (p005 r03)", "-", "hand"]]
    rf = [["S1", "yes", "r02", "no: the row gives less", "yes"], ["S2", "no", "-", "yes", "-"], ["S3", "yes", "r01", "yes", "in part"]]
    T = SL.ref_split(rd, rf)
    assert T["on the page: steps"] == 2 and T["on the page: objected"] == 1 and T["supplied: claim entered as not true"] == 1 and T["supplied: objected"] == 0
    assert T["on the page, where the reader says: yes, objected"] == 1 and T["on the page, where the reader says: in part"] == 1 and T["steps of the reader's table without a line of the referee"] == 1


def test_a_line_answers_one_mark_and_s1_is_no_part_of_s11():
    """The adviser's note 78: with the lines of S1 and S2 only, the marks S11, S12, S15 are not answered."""
    fake = lambda k: [k, "mended", "a condition", "yes", "-", "a missing hypothesis", "as reported", "same rows"]
    marks = ["S1", "S2", "S5", "S11", "S12", "S15"]
    assert SL.match_label("S11", ["S1", "S2"])[0] is None and SL.match_label("S1", ["S11"])[0] is None and SL.match_label("S1", ["S1.1", "S1a"])[0] is None
    assert SL.match_label("S1", ["S1 / the base case"]) == ("S1 / the base case", "loose") and SL.match_label("**S3**.", ["S3"]) == ("S3", "loose")
    J = SL.mend_join(marks, [fake("S1"), fake("S2")])
    assert J["marks answered: mended"] == 2 and J["marks without a line in mend.tsv"] == 4
    assert SL.mend_where(marks, [fake("S1"), fake("S2")], "/nonexistent")["marks with the three new columns filled"] == 2
    A = SL.assign_labels(["S3", "S3 (b)"], ["S3"])                    # the exact pair first; the line is not used again
    assert A["S3"] == ("S3", "exact") and A["S3 (b)"][0] is None
    assert SL.assign_labels(["S4"], ["S4", "S4"])["S4"] == (None, "twice")
    blank = [fake("S1")[:5] + ["", "", ""], fake("S2")[:7] + ["page: somewhere"], ["S5", "kept", "the referee misreads", "no", "-", "-", "no rows", "-"]]
    W = SL.mend_where(marks, blank, "/nonexistent")
    assert W["marks with the three new columns filled"] == 1 and W["marks with a line whose three new columns are not all filled"] == 2
    after = [["S1", "yes", "-", "yes", "-"], ["S11", "yes", "-", "no: the case is missing", "-"], ["S2 / first part", "yes", "-", "yes", "-"], ["S2 / second part", "yes", "-", "no", "-"]]
    J = SL.mend_join(["S1", "S2", "S11"], [fake("S1"), fake("S2"), fake("S11")], after)
    assert J["second referee on a marked step: marked again"] == 2 and J["second referee on a marked step: follows"] == 1 and J["second referee: marks on steps that had none"] == 0


def test_the_control_folder_holds_the_answer_as_it_was_before_mending():
    import tempfile, argparse, json
    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(__file__))) as d:
        src = f"{d}/mend/readers/g01"; os.makedirs(f"{src}/proof/checks"); os.makedirs(f"{src}/checks"); os.makedirs(f"{src}/tools")
        for name, text in (("ITEM.md", "item"), ("lecture_v3.md", "lecture"), ("done.txt", "done"), ("answer_v2.md", "the mended answer"), ("steps_v2.tsv", "S1\tx\ty\tsupplied\t-\thand\n"),
                           ("proof/answer.md", "the first answer"), ("proof/steps.tsv", "S1\tx\ty\ton the page\t-\thand\n"), ("proof/checks/run_all.py", "print('first')\n"),
                           ("checks/run_all.py", "print('mended')\n"), ("tools/search.py", "pass\n"), ("tools/NEED_FIRST", "")):
            open(f"{src}/{name}", "w").write(text)
        json.dump([dict(reader="g01", of="g01", marks=["S1"])], open(f"{d}/mend/readers/index.json", "w"))
        for dest, plain in (("ref", False), ("ctl", True)):
            SL.cmd_mendref(argparse.Namespace(mend=f"{d}/mend", dest=f"{d}/{dest}", brief="scholar_referee_argue.md", unmended=plain, labels=False))
        rd = lambda p: open(f"{d}/{p}").read()
        assert rd("ref/readers/g01/proof/answer.md") == "the mended answer" and rd("ctl/readers/g01/proof/answer.md") == "the first answer"
        assert "supplied" in rd("ref/readers/g01/proof/steps.tsv") and "on the page" in rd("ctl/readers/g01/proof/steps.tsv")
        assert "mended" in rd("ref/readers/g01/proof/checks/run_all.py") and "first" in rd("ctl/readers/g01/proof/checks/run_all.py")
        assert "revised once" in rd("ref/readers/g01/TASK.md") and "revised once" not in rd("ctl/readers/g01/TASK.md") and "tools/search.py" in rd("ctl/readers/g01/TASK.md")
        assert not os.path.exists(f"{d}/ctl/readers/g01/tools/NEED_FIRST") and not os.path.exists(f"{d}/ctl/readers/g01/mend.tsv")
        i = json.load(open(f"{d}/ctl/readers/index.json"))[0]
        assert i["mended"] is False and i["marks_before"] == ["S1"]


def test_the_status_of_a_line_is_the_last_amendment_and_the_sweep_lists_what_is_still_unproved():
    first = [["R001", "c01", "3", "t", "s", "f", "stated, tested only", "-", "-"], ["R002", "c01,c02", "4-5 (insert)", "t", "s", "f", "stated, not checked", "-", "-"],
             ["R003", "c02", "7", "t", "s", "f", "proved on the page", "-", "-"], ["R004", "c02", "8", "t", "s", "f", "stated, tested only", "-", "-"]]
    a1 = [r + ["stated, proof supplied by a reader", "t01"] if r[0] == "R001" else r + ["-", "-"] for r in first]
    a2 = [r + ["stated, tested only", "g02"] if r[0] == "R003" else r + ["-", "-"] for r in first]
    now = SL.status_now(first, [a1, a2])
    assert now == {"R001": "stated, proof supplied by a reader", "R002": "stated, not checked", "R003": "stated, tested only", "R004": "stated, tested only"}
    assert SL.sweep_items(first, now) == [("c01", [4, 5], ["R002"]), ("c02", [7, 8], ["R003", "R004"])]
    assert SL.sweep_items(first, now, per_item=1)[1:] == [("c02", [7], ["R003"]), ("c02", [8], ["R004"])]
    assert SL.next_pages("1. Unit c02, pages 7, 8: the results R003, R004 stand") == [7, 8]


def test_scope_notes_are_read_by_result_line_and_other_lines_are_left_out():
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "scope.tsv")
        open(f, "w", encoding="utf-8").write("# a comment\nR287\tthe wording that fails is   the table's\nR300\t\nnot a line\tx\n")
        assert SL.scope_notes(f) == {"R287": "the wording that fails is the table's"}


def _letter_check():
    spec = importlib.util.spec_from_file_location("letter_check", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "letter_check.py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def test_letter_check_keeps_labels_from_the_asked_places_and_orders_items_by_judge():
    LC = _letter_check()
    P = [dict(row=1, role="a", u=0, v=0, label="x", use="shown"), dict(row=1, role="b", u=0, v=0, label="y", use="hidden"),
         dict(row=2, role="c", u=0, v=0, label=None, use="asked"), dict(row=2, role="d", u=0, v=0, label=None, use="asked")]
    shown, hidden, asked = LC.split_places(P)
    assert [len(shown), len(hidden), len(asked)] == [1, 1, 2]
    o1, o2 = LC.item_order(hidden, asked, 7, "A"), LC.item_order(hidden, asked, 7, "A")
    assert o1 == o2 and sorted(k for k, _ in o1) == [1, 2, 3] and all(p["use"] != "shown" for _, p in o1)
    for bad in (dict(P[2], label="x"), dict(P[0], label=None), dict(P[0], use="other")):
        try:
            LC.split_places([bad]); assert False
        except ValueError:
            pass


def test_letter_check_counts_only_the_permitted_words_and_one_line_an_item():
    LC = _letter_check()
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "answers.tsv")
        open(f, "w", encoding="utf-8").write("1\tx\t90\tcross\n2\tY\t80\ttail\n3\tprobably x\t40\t-\n4\tcannot tell\t10\t-\n5\tx\t50\t-\n5\ty\t50\t-\n9\tx\t1\t-\n")
        got = LC.read_answers(f, ["x", "y"], 6)
        assert got == {1: "x", 2: "y", 3: None, 4: "cannot tell", 5: None, 6: None}
        T, asked = LC.tally({1: ("r1 a", "x"), 2: ("r1 b", "x"), 3: ("r1 c", "y"), 4: ("r1 d", "y"), 5: ("r2 a", None), 6: ("r2 b", None)}, got)
        assert T["hidden controls"] == 4 and T["hidden controls: right"] == 1 and T["hidden controls: wrong"] == 1 and T["hidden controls: no answer"] == 1 and T["hidden controls: cannot tell"] == 1
        assert asked == {"r2 a": "no answer", "r2 b": "no answer"}


def test_a_line_changes_only_where_the_readers_own_word_calls_for_the_status():
    assert SL.line_fits("proved", "stated, proof supplied by a reader") and SL.line_fits("proved by hand", "proved on the page with a repair")
    assert SL.line_fits("refuted", "fails as written")
    for w, st in (("nothing to prove", "stated, proof supplied by a reader"), ("refuted", "stated, proof supplied by a reader"), ("proved", "fails as written"),
                  ("not reached", "stated, proof supplied by a reader"), (None, "fails as written"), ("proved", "stated, tested only")):
        assert not SL.line_fits(w, st)
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, "lines.tsv"), "w", encoding="utf-8").write("R26\tProved by hand.\tx\nR030\tnothing to prove\tx\nR031\tperhaps\tx\nR032\tproved\tx\nR032\trefuted\tx\nnote\tproved\n")
        assert SL.line_words(d) == {"R026": "proved by hand", "R030": "nothing to prove", "R031": None, "R032": None}
        assert SL.line_words(os.path.join(d, "none")) == {}


def test_page_yes_is_a_plain_yes_for_every_part():
    assert SL.page_yes("yes") and SL.page_yes("Yes, as written") and SL.page_yes("yes / yes")
    assert not SL.page_yes("in part") and not SL.page_yes("yes / in part") and not SL.page_yes("no") and not SL.page_yes("-")


def test_the_pages_of_a_source_column_leave_out_rows_and_brackets():
    assert SL.source_pages("43-44, 46") == [43, 44, 46] and SL.source_pages("12 (struck)") == [12]
    assert SL.source_pages("p59 r29-r39") == [59] and SL.source_pages("p5 r18, p6 r00") == [5, 6]
    assert SL.source_pages("p50 r36-r40 (p46 r36-r41)") == [50] and SL.source_pages("p3 r08-p4 r02") == [3, 4]


def test_blind_referee_for_lines_called_nothing_to_prove_has_hidden_controls_and_no_status():
    import json, types
    with tempfile.TemporaryDirectory() as tmp:
        sw = f"{tmp}/sweep"; os.makedirs(f"{sw}/readers/u01/units/c01/page003"); os.makedirs(f"{sw}/readers/u01/units/c01/page004")
        for q in (3, 4):
            open(f"{sw}/readers/u01/units/c01/page{q:03d}/text.md", "w", encoding="utf-8").write(f"r01 | text of page {q}\n")
        line = lambda k, pages, st, am="-": "\t".join([k, "c01", pages, "title " + k, "statement " + k, "-", st, "c01:L01", "a note", am, "-"]) + "\n"
        open(f"{sw}/results_amended.tsv", "w", encoding="utf-8").write(
            line("R001", "3", "stated, tested only") + line("R002", "3-4", "proved on the page") + line("R003", "4", "stated, tested only", "stated, proof supplied by a reader")
            + line("R004", "4", "stated, not checked") + line("R005", "9", "stated, tested only") + line("R006", "3", "stated, tested only"))
        json.dump([dict(reader="u01", cited=["R001", "R004", "R005", "R006"])], open(f"{sw}/readers/index.json", "w"))
        open(f"{sw}/readers/u01/lines.tsv", "w", encoding="utf-8").write("R001\tnothing to prove\tx\nR004\tnothing to prove\tx\nR005\tnothing to prove\tx\nR006\tproved\tx\n")
        SL.cmd_noproof(types.SimpleNamespace(sweep=sw, dest=f"{tmp}/np", per=11, controls=2, seed=1, same=None))
        d = f"{tmp}/np/readers/n01"; lines = [ln.rstrip("\n").split("\t") for ln in open(f"{d}/LINES.tsv", encoding="utf-8")]
        assert [c[0] for c in lines] == ["R001", "R002", "R003", "R004"] and all(len(c) == 5 for c in lines)      # R005: its page is in no folder; R006: another word
        assert not any("stated" in x or "proved" in x or "note" in x for c in lines for x in c)
        assert sorted(os.listdir(f"{d}/pages")) == ["page003.md", "page004.md"] and os.path.exists(f"{d}/TASK.md")
        key = json.load(open(f"{tmp}/np/key.json"))
        assert key["left_out"] == ["R005"] and {e["line"]: e["kind"] for e in key["key"]} == {
            "R001": "asked", "R004": "asked", "R002": "control: proved on the page", "R003": "control: proof supplied by a reader"}
        open(f"{d}/noproof.tsv", "w", encoding="utf-8").write(
            "R001\tlaid down\tAxiom\t95\tp3 r01\tx\nR002\tclaimed and proved on the page\ttheorem\t90\tp3\tx\n"
            "R003\tclaimed, no proof on the page\tconsequence\t85\tp4\tx\nR004\tlaid down\tdefinition\t60\tp4\tx\n")
        open(f"{d}/done.txt", "w").write("done\n")
        SL.cmd_noproofscore(types.SimpleNamespace(dest=f"{tmp}/np", amend=True, certainty=80, second=None))
        sc = json.load(open(f"{tmp}/np/noproofscore.json"))
        assert sc["asked: laid down"] == 2 and sc["controls: as the table has them"] == 2 and sc["folders with a control called laid down"] == 0
        am = {c[0]: c for c in (ln.rstrip("\n").split("\t") for ln in open(f"{tmp}/np/results_amended.tsv", encoding="utf-8"))}
        assert am["R001"][9] == SL.LAID and "axiom" in am["R001"][10] and am["R004"][9] == "-" and am["R002"][9] == "-"
        assert not SL.UNPROVED.search(SL.LAID)
        # a control called laid down spoils its folder: nothing is amended there
        open(f"{d}/noproof.tsv", "a", encoding="utf-8").write("")
        txt = open(f"{d}/noproof.tsv", encoding="utf-8").read().replace("R002\tclaimed and proved on the page", "R002\tlaid down")
        open(f"{d}/noproof.tsv", "w", encoding="utf-8").write(txt)
        SL.cmd_noproofscore(types.SimpleNamespace(dest=f"{tmp}/np", amend=True, certainty=80, second=None))
        am = {c[0]: c for c in (ln.rstrip("\n").split("\t") for ln in open(f"{tmp}/np/results_amended.tsv", encoding="utf-8"))}
        assert am["R001"][9] == "-" and json.load(open(f"{tmp}/np/noproofscore.json"))["folders with a control called laid down"] == 1
        # a second referee on the same folders: the rule is then agreement of the two, and the table's word on the controls is not used
        SL.cmd_noproof(types.SimpleNamespace(sweep=sw, dest=f"{tmp}/np2", per=11, controls=2, seed=1, same=f"{tmp}/np"))
        d2 = f"{tmp}/np2/readers/n01"
        assert sorted(os.listdir(d2)) == ["LINES.tsv", "TASK.md", "pages"] and open(f"{d2}/LINES.tsv").read() == open(f"{d}/LINES.tsv").read()
        open(f"{d2}/noproof.tsv", "w", encoding="utf-8").write(
            "R001\tlaid down\taxiom\t90\tp3\tx\nR002\tlaid down\tdefinition\t90\tp3\tx\n"
            "R003\tclaimed and proved on the page\ttheorem\t85\tp4\tx\nR004\tclaimed, no proof on the page\tremark\t60\tp4\tx\n")
        open(f"{d2}/done.txt", "w").write("done\n")
        SL.cmd_noproofscore(types.SimpleNamespace(dest=f"{tmp}/np", amend=True, certainty=80, second=f"{tmp}/np2"))
        sc = json.load(open(f"{tmp}/np/noproofscore2.json"))
        assert sc["controls, two referees: both laid down"] == 1 and sc["controls, two referees: both claimed"] == 1
        assert sc["asked, two referees: both laid down"] == 1 and sc["asked, two referees: first laid down, second claimed"] == 1
        am = {c[0]: c for c in (ln.rstrip("\n").split("\t") for ln in open(f"{tmp}/np/results_amended.tsv", encoding="utf-8"))}
        assert am["R001"][9] == SL.LAID and "two blind referees" in am["R001"][10] and am["R004"][9] == "-"


def test_the_status_of_a_proof_in_a_narrower_form_is_no_debt_and_no_proof_status():
    assert not SL.UNPROVED.search(SL.NARROW) and SL.NARROW not in SL.NARROW_FROM and SL.NARROW != SL.LAID
    assert not SL.line_fits("proved", SL.NARROW)          # no reader can propose it: only the scorer enters it


def test_a_decider_gets_both_answers_with_their_referees_and_a_later_table_changes_open_lines_only():
    import json, types
    with tempfile.TemporaryDirectory() as tmp:
        for nx, rf, r, word in ((f"{tmp}/A", f"{tmp}/AR", "u03", "refuted"), (f"{tmp}/B", f"{tmp}/BR", "o01", "proved")):
            d = f"{nx}/readers/{r}"; os.makedirs(f"{d}/checks"); os.makedirs(f"{d}/units/h01"); os.makedirs(f"{d}/tools"); os.makedirs(f"{d}/tables"); os.makedirs(f"{rf}/readers/{r}/checks")
            open(f"{d}/TASK.md", "w").write("the standing brief\n"); open(f"{d}/ITEM.md", "w").write("item\n"); open(f"{d}/units/h01/whole.md", "w").write("text\n")
            open(f"{d}/answer.md", "w").write(word); open(f"{d}/lines.tsv", "w").write(f"R026\t{word}\tx\n"); open(f"{d}/checks/run_all.py", "w").write("print('K01 PASS')\n")
            open(f"{rf}/readers/{r}/report.md", "w").write("report on " + word); open(f"{rf}/readers/{r}/steps.tsv", "w").write("1\tx\n")
            json.dump([dict(reader=r, kind="compute", section="c", number=3, units=["h01"], pages=[11], cited=["R026"])], open(f"{nx}/readers/index.json", "w"))
        SL.cmd_decide(types.SimpleNamespace(a_next=f"{tmp}/A", a_ref=f"{tmp}/AR", b_next=f"{tmp}/B", b_ref=f"{tmp}/BR", dest=f"{tmp}/D", a="u03", b="o01", prefix="d"))
        d = f"{tmp}/D/readers/d01"
        assert open(f"{d}/TASK.md").read().startswith("the standing brief") and "settled twice" in open(f"{d}/TASK.md").read()
        assert open(f"{d}/a/answer.md").read() == "refuted" and open(f"{d}/b/answer.md").read() == "proved"
        assert open(f"{d}/a/referee/report.md").read() == "report on refuted" and os.path.exists(f"{d}/b/checks/run_all.py") and os.path.exists(f"{d}/units/h01/whole.md")
        assert not os.path.exists(f"{d}/answer.md") and not os.path.exists(f"{d}/checks")          # the decider starts with no hand-in of its own
        x = json.load(open(f"{tmp}/D/readers/index.json"))[0]
        assert x["reader"] == "d01" and x["cited"] == ["R026"] and x["kind"] == "compute"
        line = lambda k, st, am="-", why="-": "\t".join([k, "h01", "11", "t", "s", "-", st, "L", "n", am, why]) + "\n"
        open(f"{tmp}/base.tsv", "w").write(line("R026", "stated, tested only") + line("R027", "proved on the page") + line("R028", "stated, tested only", "laid down by the page", "x"))
        open(f"{tmp}/later.tsv", "w").write(line("R026", "stated, tested only", "fails as written", "d01") + line("R027", "proved on the page", "fails as written", "d01") + line("R028", "stated, tested only", "fails as written", "d01"))
        SL.cmd_mergeamend(types.SimpleNamespace(base=f"{tmp}/base.tsv", later=f"{tmp}/later.tsv", out=f"{tmp}/out.tsv"))
        got = {c[0]: c[9] for c in (ln.rstrip("\n").split("\t") for ln in open(f"{tmp}/out.tsv"))}
        assert got == {"R026": "fails as written", "R027": "-", "R028": "laid down by the page"}
