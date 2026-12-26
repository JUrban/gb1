"""The word-level scholar stage (notebook H27): applying a reader's decisions to a row."""
import os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [f"{HERE}/scripts", f"{HERE}/src", HERE]
import scholar_words as SW

ROW = "die menge aller ¤ ist endlich .".split()
D = lambda k, new, verdict="change", cert=90, ins=False: dict(row=1, k=k, ins=ins, verdict=verdict, new=new, cert=cert)


def test_replace_delete_insert():
    assert SW.apply_decisions(ROW, [D(2, "klasse")]) == "die klasse aller ¤ ist endlich .".split()
    assert SW.apply_decisions(ROW, [D(3, "-")]) == "die menge ¤ ist endlich .".split()
    assert SW.apply_decisions(ROW, [D(5, "nicht", ins=True)]) == "die menge aller ¤ ist nicht endlich .".split()
    assert SW.apply_decisions(ROW, [D(0, "also", ins=True)]) == "also die menge aller ¤ ist endlich .".split()
    assert SW.apply_decisions(ROW, [D(6, "un endlich")]) == "die menge aller ¤ ist un endlich .".split()      # one outline read as one word, but two


def test_several_changes_keep_their_places():
    got = SW.apply_decisions(ROW, [D(2, "klasse"), D(2, "ganze", ins=True), D(6, "unendlich"), D(1, "-")])
    assert got == "klasse ganze aller ¤ ist unendlich .".split()


def test_keep_open_and_low_certainty_change_nothing():
    assert SW.apply_decisions(ROW, [D(2, "klasse", "keep"), D(3, "alle", "open"), D(6, "unendlich", cert=40)]) == ROW
    assert SW.apply_decisions(ROW, [D(9, "x"), D(12, "y", ins=True)]) == ROW                                 # a number outside the row


def test_errors_counts_differences_to_the_transcription():
    ref = "die klasse aller ¤ ist nicht endlich .".split()
    assert SW.errors(ref, ROW) == 2
    assert SW.errors(ref, SW.apply_decisions(ROW, [D(2, "klasse")])) == 1
    assert SW.errors(ref, ref) == 0


def test_answer_files_are_read_with_or_without_the_r(tmp=None):
    import tempfile
    d = tempfile.mkdtemp()
    open(f"{d}/forecasts.tsv", "w", encoding="utf-8").write("r07\t5\tmenge\tklasse | gesamtheit\tsense\tbecause\n7\t0+\t\talso\tmissing\tx\nnot a line\n")
    open(f"{d}/decisions.tsv", "w", encoding="utf-8").write("r07\t5\tchange\tklasse\t85\tloop\tneeded\nr07\t0+\tkeep\t\t70\tnothing there\t\n")
    f, ds = SW.forecasts(d), SW.decisions(d)
    assert [(x["row"], x["k"], x["ins"], x["cands"]) for x in f] == [(7, 5, False, ["klasse", "gesamtheit"]), (7, 0, True, ["also"])]
    assert [(x["row"], x["k"], x["ins"], x["verdict"], x["cert"]) for x in ds] == [(7, 5, False, "change", 85), (7, 0, True, "keep", 70)]


def test_a_replaced_word_keeps_the_stop_that_followed_it():
    row = "den wert wahr habe.".split()
    assert SW.apply_decisions(row, [D(4, "hat")]) == "den wert wahr hat.".split()
    assert SW.apply_decisions(row, [D(4, "hat,")]) == "den wert wahr hat,".split()          # the reader's own punctuation stands
    assert SW.apply_decisions(row, [D(4, "-")]) == "den wert wahr".split()
