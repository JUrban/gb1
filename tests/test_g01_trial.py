"""The scorer of the matched trial on one matter (scripts/g01_trial.py): what counts as a grade and as agreement."""
import os, sys, tempfile
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path[:0] = [os.path.join(HERE, "scripts")]
import g01_trial as G


def table(lines):
    d = tempfile.mkdtemp(); p = os.path.join(d, "grades.tsv")
    open(p, "w", encoding="utf-8").write("".join(l + "\n" for l in lines)); return G.read_grades(p)


FULL = [f"{r}\t{d}\tyes\tp92 r17\tbecause" for r in (1, 2) for d in G.DIMS] + ["hard failure\t-\tno\t-\tnone"]


def test_a_full_table_reads_as_ten_slots_and_one_answer():
    slots, hard, P = table(FULL)
    assert len(slots) == 10 and set(slots.values()) == {"yes"} and hard == "no" and not P


def test_an_empty_table_holds_no_grade_and_agrees_with_nothing():
    slots, hard, P = table([])
    assert set(slots.values()) == {None} and hard is None and P["slots without a grade"] == 10 and P["tables without exactly one hard-failure line"] == 1
    cells, valid, alike = G.agreement({arm: {"opus": (slots, hard), "sonnet": (slots, hard)} for arm in G.ARMS})
    assert (cells, valid, alike) == (55, 0, 0)


def test_only_the_three_words_are_grades():
    assert G.grade_word("**Yes**") == "yes" and G.grade_word("no.") == "no" and G.grade_word("unresolved") == "unresolved"
    assert G.grade_word("not sure") is None and G.grade_word("no, but") is None and G.grade_word("") is None
    slots, hard, P = table(FULL[:1] + ["1\tinference\tnot sure\t-\t-"] + FULL[2:-1] + ["hard failure\t-\tnot sure\t-\t-"])
    assert slots[(1, "inference")] is None and hard is None and P["grades that are none of the three words"] == 1 and P["hard-failure answers that are neither yes nor no"] == 1


def test_a_slot_graded_twice_holds_no_grade():
    slots, hard, P = table(FULL + ["1\tliteral fidelity\tno\t-\tsecond thoughts"])
    assert slots[(1, "literal fidelity")] is None and P["slots graded twice"] == 1 and hard == "no"


def test_agreement_counts_only_cells_with_two_valid_grades():
    a, ha, _ = table(FULL); b, hb, _ = table(FULL[:3] + FULL[4:-1] + ["hard failure\t-\tyes\t-\t-"])
    cells, valid, alike = G.agreement({"reference": {"opus": (a, ha), "sonnet": (b, hb)}, "a1": {"opus": (a, ha)}})
    assert (cells, valid, alike) == (22, 10, 9)
