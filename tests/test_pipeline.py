"""Pipeline defaults, the switch that leaves out the 1927 lecture, labels kept out of galleries.  No model is loaded."""
import json, os, subprocess, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path[:0] = [ROOT, os.path.join(ROOT, "src"), os.path.join(ROOT, "scripts")]


def test_defaults_resolve():
    import pipeline
    d = pipeline.defaults()
    assert set(d) == {"model", "lm", "calibration", "rescore"}
    assert all(os.path.isabs(d[k]) for k in ("model", "lm", "calibration"))
    cfg = json.load(open(os.path.join(ROOT, "config", "pipeline.json")))
    assert set(cfg["fallback"]) == {"model", "lm", "calibration", "rescore"}
    assert os.path.exists(os.path.join(ROOT, cfg["calibration"]))            # the calibration is part of the repository


def test_calibration_file():
    c = json.load(open(os.path.join(ROOT, "config", "calibration_a1.json")))
    assert c["method"] in ("logistic", "isotonic") and c["n"] > 3000


def test_no_1927_switch():
    code = ("import sys; sys.path.insert(0, %r); import sources27; "
            "print(int(sources27.without_1927()), len(sources27.lecture_1927()))" % os.path.join(ROOT, "src"))
    env = {k: v for k, v in os.environ.items() if k not in ("GB_NO_1927", "GB_1927_PART")}
    off = subprocess.run([sys.executable, "-c", code], env=dict(env, GB_NO_1927="1"), capture_output=True, text=True).stdout.split()
    assert off == ["1", "0"], off
    import tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".txt", encoding="utf-8") as f:      # a named part stands in for the lecture
        f.write("zwölf zeichen"); f.flush()
        part = subprocess.run([sys.executable, "-c", code], env=dict(env, GB_NO_1927="1", GB_1927_PART=f.name), capture_output=True, text=True).stdout.split()
        assert part == ["1", "13"], part
        if os.path.exists("/project/data/lm/bernays_1927.txt"):                       # and is ignored unless the lecture is switched off
            both = subprocess.run([sys.executable, "-c", code], env=dict(env, GB_1927_PART=f.name), capture_output=True, text=True).stdout.split()
            assert both[0] == "0" and int(both[1]) > 10000, both
    if os.path.exists("/project/data/lm/bernays_1927.txt"):
        on = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True).stdout.split()
        assert on[0] == "0" and int(on[1]) > 10000, on


def test_disputed_labels_not_in_gallery():
    import look_again
    doubts = look_again.label_doubts()
    assert (39, 2, 0) in doubts and len(doubts) >= 14
    recs = [dict(id="a", page=39, line=2, k=0, tok="ding", logp_char=0.0), dict(id="b", page=68, line=2, k=7, tok="ding", logp_char=-1.0),
            dict(id="c", page=25, line=1, k=0, tok="ding", logp_char=0.0)]
    got = look_again.gallery_choice(recs, banned_pages={25})
    assert [r["id"] for r in got["ding"]] == ["b"], got


def _written_run(tmp, first_row="eins zwei drei"):
    """A run folder with one page: row 2 is an insertion into row 0, row 1 is struck out."""
    def row(n, toks, ps):
        return dict(line=n, corrected=dict(text=" ".join(toks), words=[dict(tok=t, p=p, cat="K- | confirmed 85+", alts=[]) for t, p in zip(toks, ps)]))
    base = [row(0, first_row.split(), [0.95, 0.95, 0.95]), row(1, ["weg", "damit"], [0.9, 0.9]),
            row(2, ["einschub"], [0.45]), row(3, ["vier", "fünf"], [0.95, 0.1])]
    os.makedirs(f"{tmp}/r"); os.makedirs(f"{tmp}/r_layout_survive")
    json.dump(dict(lines=base), open(f"{tmp}/r/A.json", "w"))
    surv = [dict(line=0, corrected=dict(text="eins einschub zwei drei"), layout_sources=[["A", 0, 1], ["A", 2, 1], ["A", 0, 2], ["A", 0, 3]]),
            dict(line=1, corrected=dict(text=""), layout_sources=[]),
            dict(line=2, corrected=dict(text=""), layout_sources=[]),
            dict(line=3, corrected=dict(text="vier fünf"), layout_sources=[["A", 3, 1], ["A", 3, 2]])]
    json.dump(dict(lines=surv, layout=dict(answers="x", presentation="survive")), open(f"{tmp}/r_layout_survive/A.json", "w"))


def test_running_text_follows_the_writer_and_keeps_each_words_mark():
    import tempfile
    import pipeline
    with tempfile.TemporaryDirectory() as tmp:
        _written_run(tmp)
        rows, why = pipeline.written_text(tmp, "r", "A", {})
        assert why is None
        assert [r.lower() for r in rows] == ["eins [einschub?] zwei drei", "vier ⟨…⟩"]      # struck row gone, insertion in place, marks kept
        assert pipeline.written_text(tmp, "r", "B", {}) == (None, "no layout record")


def test_running_text_refuses_a_record_made_for_another_reading():
    import tempfile
    import pipeline
    with tempfile.TemporaryDirectory() as tmp:
        _written_run(tmp, first_row="eins zwo drei")              # the reading changed after the record was applied
        rows, why = pipeline.written_text(tmp, "r", "A", {})
        assert rows is None and "zwei" in why
