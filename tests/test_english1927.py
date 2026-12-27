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
