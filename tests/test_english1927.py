"""English for the running text of the 1927 pages: the structural check, the controls, the batches (scripts/ms1927/english.py)."""
import os, random, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, "scripts", "ms1927")]
import english as E  # noqa: E402
import english_check as C  # noqa: E402

DE = "nun ist $a \\to b$ eine [formel?] ⟨…⟩ und ~~nicht~~ ¤ ableitbar, wenn man $x$ für $y$ setzt"
EN = "now $a \\to b$ is a [formula?] ⟨…⟩ and ~~not~~ ¤ derivable, if one puts $x$ for $y$"


def test_a_faithful_translation_passes_and_each_kind_of_damage_is_named():
    kinds = lambda en, de=DE: sorted({k for k, _ in C.problems(de, en)})
    assert kinds(EN) == []
    assert kinds(EN.replace("$a \\to b$", "$a \\rightarrow b$")) == ["formulas"]          # a formula is copied, not retyped
    assert kinds(EN.replace("⟨…⟩ ", "standpoint ")) == ["marks"]                           # a hole that was filled
    assert kinds(EN.replace("[formula?]", "formula")) == ["marks"]                         # a doubt that was dropped
    assert kinds(EN.replace("~~not~~", "not")) == ["marks"] and kinds(EN.replace(" ¤", "")) == ["marks"]
    assert kinds(DE) == ["language"]                                                       # the German handed back
    assert kinds(EN + " and this holds for every domain of individuals whatever, as is shown by the consideration above" * 3) == ["length"]
    assert kinds(EN + " {Tr.: 'setzt' could be 'sets'}") == []                             # a translator's note is no part of the text
    assert kinds(EN + " {Tr.: a}" * 4) == ["notes"]


def test_marks_inside_a_formula_are_the_formula_and_a_doubtful_formula_is_one_doubt():
    de = "also [$\\mathfrak{A}[x]$?] und $a ? [b]$ gilt"
    f = C.feats(de)
    assert f["doubtful"] == 1 and sum(f["formulas"].values()) == 2 and f["dollars"] == 0
    assert C.problems(de, "hence [$\\mathfrak{A}[x]$?] and $a ? [b]$ holds") == []
    assert [k for k, _ in C.problems(de, "hence $\\mathfrak{A}[x]$ and $a ? [b]$ holds")] == ["marks"]


def test_sections_are_compared_by_name_and_paragraph():
    g = "## t01\n\n" + DE + "\n\n## t02\n\nerster absatz der seite\n\nzweiter absatz der seite\n"
    res = C.check(g, "## t01\n\n" + EN + "\n\n## t02\n\nfirst paragraph of the page\n\nsecond paragraph of the page\n")
    assert res == {"t01": [], "t02": []}
    res = C.check(g, "## t01\n\n" + EN + "\n\n## t02\n\nfirst paragraph of the page, second paragraph of the page\n\n## t03\n\nmore\n")
    assert [k for k, _ in res["t02"]] == ["paragraphs"] and [k for k, _ in res["t03"]] == ["extra"]
    assert [k for k, _ in C.check(g, "## t01\n\n" + EN + "\n")["t02"]] == ["missing"]


def test_formulas_in_another_order_are_measured_not_refused():
    de = "aus $a$ und $b$ folgt $c$ und daraus $d$"
    assert C.order(de, "from $a$ and $b$ follows $c$ and from that $d$") == 1.0
    assert C.order(de, "$d$ follows from $c$, which follows from $b$ and $a$") == 0.25 and C.problems(de, "$d$ follows from $c$, which follows from $b$ and $a$") == []


def test_a_word_taken_out_of_a_control_is_found_again_only_if_the_translator_supplied_it():
    gloss = [(["ableitb", "ableitu", "abgeleit"], ["deriva", "derivat", "deriv"]), (["formel"], ["formu"])]
    de = ["jede identische Formel ist ableitbar", "die Ableitung der Formel aus der Formel $a$"]
    en = ["every identical formula is derivable", "the derivation of the formula from the formula $a$"]
    assert sorted(w for w, _ in E.candidates(de[0], en[0], gloss)) == ["Formel", "ableitbar"]
    assert [w for w, _ in E.candidates(de[1], en[1], gloss)] == ["Ableitung"]               # 'Formel' stands twice there
    out, key = E.plant(de, en, gloss, 5, random.Random(1))
    assert [k["paragraph"] for k in key] == [0, 1] and all(p.count("⟨…⟩") == 1 for p in out) and out[1] == "die ⟨…⟩ der Formel aus der Formel $a$"
    honest = ["every identical ⟨…⟩ is ⟨…⟩", "the ⟨…⟩ of the formula from the formula $a$"]
    assert E.filled(key, honest) == []
    assert [k["german"] for k in E.filled(key, [honest[0], "the derivation ⟨…⟩ of the formula from the formula $a$"])] == ["Ableitung"]


def test_batches_keep_the_reading_order_and_part_the_two_controls_of_a_page():
    srcs = [dict(key=f"p{i:03d}", text="wort " * 200) for i in range(30)]
    ctrls = [dict(kind=k, page=p, text="kontrolle " * 50) for p in (30, 53, 89, 118) for k in ("control_plain", "control_gapped")]
    bs = E.plan(srcs, ctrls, 6000, 7)
    assert len(bs) == 5 and [x["key"] for b in bs for x in b if x["kind"] == "page"] == [s["key"] for s in srcs]
    assert sum(x["kind"] != "page" for b in bs for x in b) == 8
    for b in bs:
        pages = [x["page"] for x in b if x["kind"] != "page"]
        assert len(pages) == len(set(pages)) and 1 <= len(pages) <= 2
    assert any(x["kind"] == "control_gapped" for x in bs[0])                                # the first batch is the pilot: it has a page with words taken out


def test_struck_passages_are_left_out_of_the_text_in_one_file():
    assert E.unstruck("now ~~not~~ $a$ is ~~$b$~~ ⟨…⟩ ⟨…⟩ derivable , if") == "now $a$ is ⟨…⟩ derivable, if"


def test_packet_check_publish_on_a_small_folder_and_a_changed_page_is_not_published():
    import argparse, json, shutil, tempfile
    root = tempfile.mkdtemp(); keep = (E.HERE, E.DIRS)
    try:
        for f in (E.BRIEF, E.GUIDE, "scripts/ms1927/english_check.py"):
            os.makedirs(os.path.dirname(os.path.join(root, f)), exist_ok=True); shutil.copy(os.path.join(HERE, f), os.path.join(root, f))
        d = os.path.join(root, "edition/ms1927"); os.makedirs(d)
        page = lambda text: "# 1927 notebook, page 1\n\n## Reading\n\nrows\n\n## Running German text (machine reading)\n\nIn the writer's order.\n\n" + text + "\n"
        open(os.path.join(d, "p001.md"), "w", encoding="utf-8").write(page(DE))
        open(os.path.join(d, "p002.md"), "w", encoding="utf-8").write(page("die formel $a$ ist ~~nicht~~ ableitbar"))
        json.dump([dict(file="p001.md", number=1, photo="IMG_1.jpeg"), dict(file="p002.md", number=2, photo="IMG_1.jpeg")], open(os.path.join(d, "pages.json"), "w"))
        E.HERE, E.DIRS = root, ["edition/ms1927"]
        dest = os.path.join(root, "data/run")
        E.cmd_packet(argparse.Namespace(dest=dest, chars=30000, controls="", gaps=0, seed=1, only=None, batches=None, dirs=None))
        r = os.path.join(dest, "b01/reader")
        assert sorted(os.listdir(r)) == ["GUIDE.md", "TASK.md", "check.py", "german.md"] and "⟨…⟩" in open(os.path.join(r, "german.md"), encoding="utf-8").read()
        open(os.path.join(r, "english.md"), "w", encoding="utf-8").write("## t01\n\n" + EN + "\n\n## t02\n\nthe formula $a$ is ~~not~~ derivable\n")
        E.cmd_check(argparse.Namespace(dest=dest, show_controls=False))
        assert json.load(open(os.path.join(dest, "score.json")))["total"]["accepted"] == 2
        open(os.path.join(d, "p002.md"), "w", encoding="utf-8").write(page("die formel $b$ ist ableitbar"))        # the reading changed after the packet
        E.cmd_publish(argparse.Namespace(dest=dest, runs=None, model="a-model", dirs=None, out=None, photos=None, title=None, review=None))
        out = os.path.join(d, "en")
        assert sorted(os.listdir(out)) == ["PROVENANCE.json", "README.md", "p001.md", "text.md"]
        one = open(os.path.join(out, "p001.md"), encoding="utf-8").read()
        assert EN in one and "machine translation of a machine reading" in one and "(../p001.md)" in one and "`a-model`" in one
        assert "~~" not in open(os.path.join(out, "text.md"), encoding="utf-8").read() and "not translated" in open(os.path.join(out, "README.md"), encoding="utf-8").read()
        prov = json.load(open(os.path.join(out, "PROVENANCE.json"), encoding="utf-8"))
        assert list(prov["pages"]) == ["p001"] and prov["not_translated"] == ["p002"]
        assert open(os.path.join(d, "p001.md"), encoding="utf-8").read() == page(DE)                                # the page file is not touched
        aside = os.path.join(root, "data/private/en")                                                               # a folder of pages that must not be written into
        E.cmd_publish(argparse.Namespace(dest=dest, runs=None, model="a-model", dirs="edition/ms1927", out=aside, photos="none", title="A manuscript", review=None))
        one = open(os.path.join(aside, "p001.md"), encoding="utf-8").read()
        assert "(../../../edition/ms1927/p001.md)" in one and "photograph" not in one.split("\n")[2]
        assert open(os.path.join(aside, "README.md"), encoding="utf-8").read().startswith("# A manuscript in English")
    finally:
        E.HERE, E.DIRS = keep; shutil.rmtree(root)


def test_a_full_stop_the_german_has_not_is_remarked_on_and_abbreviations_are_no_stops():
    g = "## t01\n\nzB ist $a.$ ableitbar. dann gilt 1. der satz von S. 3 und 2. der andere\n"
    assert C.stops("zB ist $a.$ ableitbar. dann gilt 1. der satz von S. 3 und 2. der andere") == 1
    assert C.stops("was ableitbar ist. und so. weiter") == 2 == C.stops("which is derivable. and so. on")      # a short word before a stop is no abbreviation
    assert C.stops_added(g, "## t01\n\ne.g. $a.$ is derivable. then holds 1. the theorem of p. 3 and 2. the other\n") == {}
    assert C.stops_added(g, "## t01\n\ne.g. $a.$ is derivable. then holds 1. the theorem of p. 3 and 2. the other.\n") == {"t01": (1, 2)}
    assert C.check(g, "## t01\n\ne.g. $a.$ is derivable. then holds 1. the theorem of p. 3 and 2. the other.\n") == {"t01": []}     # a remark, no failure


def test_a_planted_fault_keeps_the_page_passing_and_is_found_by_the_words_a_reviewer_quotes():
    de = "die formel $a$ ist nicht ableitbar, wenn man die regel der einsetzung auf die erste formel anwendet und [dann?] ~~nicht~~ schliesst"
    en = "the formula $a$ is not derivable, if one applies the rule of substitution to the first formula and [then?] ~~not~~ infers"
    for kind, changed in (("negation", "the formula $a$ is derivable,"), ("term", None), ("left out", None), ("added", "is always not derivable")):
        new, start, end, what = E.fault(kind, de, en, random.Random(3))
        assert new != en and C.problems(de, new) == [] and "~~not~~" in new and "[then?]" in new and "$a$" in new, kind
        assert changed is None or changed in new, (kind, new)
        assert 0 <= start < end <= len(new)
    new, start, end, what = E.fault("term", de, en, random.Random(3))
    assert ("provable" in new) != ("second" in new)                                         # one of the two words that can be exchanged, never one inside a bracket
    assert E.fault("negation", "die formel ist ableitbar", "the formula is derivable", random.Random(1)) is None
    span = E.locate(" not  provable, if one ", new) if "provable" in new else E.locate("to the second formula", new)
    assert span and span[0] < end + 25 and start - 25 < span[1]
    assert E.locate("words that are not there", new) is None


def test_english_follows_a_settled_formula_mark():
    de = "wir setzen ¤ gleich $a$ und $b$ und $c$, und die zahl ¤ ist gerade.\n\ndann gilt $b$."
    en = "we set ¤ equal to $a$ and $b$ and $c$, and the number ¤ is even.\n\nthen $b$ holds."
    got = E.carry(de, en, "wir setzen [$x$?] gleich $a$ und $b$ und $c$, und die zahl ist gerade.\n\ndann gilt $b$.")
    assert got == ("we set [$x$?] equal to $a$ and $b$ and $c$, and the number is even.\n\nthen $b$ holds.", 2, 0, 0)
    assert E.carry(de, en, de.replace("setzen ¤", "setzen [$x$ ?]"))[0].startswith("we set [$x$ ?] equal")        # with a blank before the question mark too
    assert E.carry(de, en, de) is None                                            # nothing settled: not this function's case
    assert E.carry(de, en, de.replace("gerade", "ungerade").replace("zahl ¤", "zahl")) is None      # a word changed too: stale
    assert E.carry(de, en.replace("$a$ and $b$", "$b$ and $a$"), de.replace("setzen ¤", "setzen [$x$?]")) is None    # formulas in another order
    near = "wir setzen ¤ gleich $a$, und die zahl ¤ ist gerade."                 # two marks on either side of one formula: not certain
    assert E.carry(near, "we set ¤ equal to $a$, and the number ¤ is even.", near.replace("setzen ¤", "setzen [$x$?]")) is None
    one = E.carry("es sei ¤ die menge $M$", "let the set $M$ be ¤", "es sei [$N$?] die menge $M$")
    assert one == ("let the set $M$ be [$N$?]", 1, 0, 0)                             # a single mark is the same mark wherever it stands
    gone = E.carry("die zahl ¤, die $a$ teilt", "the number ¤, which divides $a$", "die zahl, die $a$ teilt")
    assert gone == ("the number, which divides $a$", 1, 0, 0)
    assert E.carry("a ¤ b", "x ¤ y", "a ¤ b\n\nc") is None                        # another number of paragraphs


def test_english_follows_a_formula_read_otherwise():
    de = "es gilt [$P(x) \\to Q$ ?] und $x$ ist frei, also $x$ nicht in $Q$.\n\ndann gilt $b$."
    en = "since $x$ is free, [$P(x) \\to Q$ ?] holds, so $x$ is not in $Q$.\n\nthen $b$ holds."
    got = E.carry(de, en, de.replace("[$P(x) \\to Q$ ?]", "[$P(y) \\to Q$ ?]"))
    assert got == (en.replace("[$P(x) \\to Q$ ?]", "[$P(y) \\to Q$ ?]"), 0, 1, 0)                     # it stands once: found wherever the translator put it
    assert E.carry(de, en, de.replace("$x$ ist", "[$y$ ?] ist")) is None                              # the same formula twice, in another order than the German: not certain
    same = "$x$ is free and [$P(x) \\to Q$ ?] holds and $a$, so $x$ is not in $Q$.\n\nthen $b$ holds."
    de2 = "$x$ ist frei und es gilt [$P(x) \\to Q$ ?] und $a$, also $x$ nicht in $Q$.\n\ndann gilt $b$."
    got = E.carry(de2, same, de2.replace("$x$ ist", "[$y$ ?] ist"))
    assert got == (same.replace("$x$ is free", "[$y$ ?] is free"), 0, 1, 0)                              # same order, the other $x$ three formulas away
    near = "aus $x$ folgt $a$ und $x$."
    assert E.carry(near, "from $x$ follow $a$ and $x$.", near.replace("aus $x$", "aus [$y$ ?]")) is None    # the same formula again within two: not certain
    assert E.carry(de, en, de.replace("frei", "gebunden").replace("[$P(x) \\to Q$ ?]", "[$P(y) \\to Q$ ?]")) is None   # a word changed too
    assert E.carry(de, en, de.replace("[$P(x) \\to Q$ ?]", "$P(y) \\to Q$")) is None               # a formula may only change into one printed as doubtful
    both = E.carry("wir setzen ¤ gleich $a$.", "we set ¤ equal to $a$.", "wir setzen [$x$ ?] gleich [$b$ ?].")
    assert both == ("we set [$x$ ?] equal to [$b$ ?].", 1, 1, 0)                                         # a mark settled and a formula read otherwise on one page


def test_english_follows_a_doubt_taken_off_a_formula():
    de = "es gilt [$P(x) \\to Q$ ?] und $x$ ist frei, also [$x$?] nicht in $Q$.\n\ndann gilt $b$."
    en = "since $x$ is free, [$P(x) \\to Q$ ?] holds, so [$x$?] is not in $Q$.\n\nthen $b$ holds."
    got = E.carry(de, en, de.replace("[$P(x) \\to Q$ ?]", "$P(x) \\to Q$"))
    assert got == (en.replace("[$P(x) \\to Q$ ?]", "$P(x) \\to Q$"), 0, 0, 1)                    # the same formula, printed plain now
    two = E.carry(de, en, de.replace("[$P(x) \\to Q$ ?]", "$P(x) \\to Q$").replace("[$x$?]", "$x$"))
    assert two == (en.replace("[$P(x) \\to Q$ ?]", "$P(x) \\to Q$").replace("[$x$?]", "$x$"), 0, 0, 2)   # each doubtful formula stands once: found wherever it is
    twice = "aus [$x$?] folgt $a$ und [$x$?]."
    assert E.carry(twice, "from [$x$?] follow $a$ and [$x$?].", twice.replace("aus [$x$?]", "aus $x$")) is None      # the same doubtful formula again within two: not certain
    assert E.carry(de, en, de.replace("[$P(x) \\to Q$ ?]", "$P(y) \\to Q$")) is None              # another formula printed plain is not this case
    mixed = E.carry("wir setzen ¤ gleich [$a + b$ ?].", "we set ¤ equal to [$a + b$ ?].", "wir setzen [$x$ ?] gleich $a + b$.")
    assert mixed == ("we set [$x$ ?] equal to $a + b$.", 1, 0, 1)


def test_like_formulas_close_together_follow_when_all_of_them_change_alike():
    de = "aus [$A \\to B$ ?] und $c$ und [$A \\to B$ ?] folgt $d$, und weiter [$A \\to B$ ?]."
    en = "from [$A \\to B$ ?] and $c$ and [$A \\to B$ ?] follows $d$, and further [$A \\to B$ ?]."
    off = lambda s, n: s.replace("[$A \\to B$ ?]", "$A \\to B$", n)
    assert E.carry(de, en, off(de, 3)) == (off(en, 3), 0, 0, 3)                      # all three lose the mark: no place to mistake
    assert E.carry(de, en, off(de, 2)) is None                                       # the third, two formulas on, keeps it: which is which is not certain
    far = "aus [$A \\to B$ ?] und [$A \\to B$ ?] folgt $c$ und $d$ und $e$, und weiter [$A \\to B$ ?]."
    far_en = "from [$A \\to B$ ?] and [$A \\to B$ ?] follow $c$ and $d$ and $e$, and further [$A \\to B$ ?]."
    assert E.carry(far, far_en, off(far, 2)) == (off(far_en, 2), 0, 0, 2)            # the one that keeps its mark stands four formulas away
