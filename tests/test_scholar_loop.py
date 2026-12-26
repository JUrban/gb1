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
