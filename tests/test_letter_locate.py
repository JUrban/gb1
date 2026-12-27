"""scripts/letter_locate.py: placing the letters of a typed formula on the page (H76)."""
import json, os, sys, tempfile, types
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, "scripts")]
import letter_locate as LL  # noqa: E402


def test_the_skeleton_blanks_variable_letters_and_nothing_else():
    sk, let = LL.skeleton(r"[$\to (Ex)(Ey)\{Y(x,y) \& [(U(x) \& V(y))]\}$?]")
    assert let == list("xyxyxy") and sk == "[$\\to (E□1)(E□2)\\{Y(□3,□4) \\& [(U(□5) \\& V(□6))]\\}$?]"
    assert LL.skeleton(r"$(EY)(\mathfrak{F}_{xy} Y(x,y) \& \mathfrak{F}_{(x,y)} Y(y,x)$")[1] == list("xyyx")      # no subscript, no command
    assert LL.skeleton(r"$(x)(y)(ABx,y) \sim \overline{A(x,y)})$")[1] == list("xyxyxy")                           # a letter after a capital counts
    assert LL.skeleton(r"Wir haben $(x) F(x)$ und so weiter")[1] == ["x", "x"]                                   # words outside the formula stay
    assert LL.skeleton(r"$\alpha \to ab$")[1] == []                                                              # two letters side by side: no place


def test_the_row_text_is_taken_from_a_readers_page_without_numbers_and_strike_marks():
    with tempfile.TemporaryDirectory() as tmp:
        open(f"{tmp}/text.md", "w", encoding="utf-8").write("r03 | T | 1:so 2:haben\nr14 | M | 1:~~[$\\to 2:(Ex)\\{Y(x,y) 3:\\& 4:U(x)\\}$?]~~\n")
        assert LL.row_text(f"{tmp}/text.md", 14) == "[$\\to (Ex)\\{Y(x,y) \\& U(x)\\}$?]" and LL.row_text(f"{tmp}/text.md", 5) is None


def test_two_answers_name_one_place_by_mark_or_by_coordinates():
    marks = {"1": [100, 50, 20, 28], "2": [140, 50, 22, 60]}
    p, q = LL.point(("mark", 1), marks), LL.point(("xy", 112.0, 60.0), marks)
    assert p[:2] == (110.0, 64.0) and LL.same(p, q) and LL.same(q, p) and LL.holds(p, 104, 76) and not LL.holds(p, 130, 60)
    assert not LL.same(p, LL.point(("mark", 2), marks)) and not LL.same(p, None)
    assert LL.same(LL.point(("xy", 300.0, 60.0), marks), LL.point(("xy", 320.0, 90.0), marks)) and not LL.same(LL.point(("xy", 300.0, 60.0), marks), LL.point(("xy", 330.0, 60.0), marks))
    assert LL.point(("mark", 2), marks)[1] == 65.0          # the middle of the upper part of a tall letter, not of its box


def test_a_page_is_built_scored_against_centres_and_turned_into_a_spec():
    from PIL import Image, ImageDraw
    with tempfile.TemporaryDirectory() as tmp:
        im = Image.new("L", (900, 300), 235); d = ImageDraw.Draw(im)
        d.line((0, 180, 900, 180), fill=40, width=2)                                     # a ruled line: no mark
        xs = [120, 220, 330, 430]
        for x in xs:
            d.ellipse((x, 100, x + 22, 128), outline=20, width=4)                        # four letters
        im.save(f"{tmp}/p900.png")
        json.dump(dict(page=900, lines=[dict(line=1, bbox=[100, 95, 470, 135])]), open(f"{tmp}/lines.json", "w"))
        open(f"{tmp}/text.md", "w", encoding="utf-8").write("r01 | M | 1:$F(x,y) 2:\\to 3:G(y,x)$\n")
        json.dump([dict(page="p900", image=f"{tmp}/p900.png", lines=f"{tmp}/lines.json", text=f"{tmp}/text.md", rows=[1])], open(f"{tmp}/pages.json", "w"))
        LL.cmd_build(types.SimpleNamespace(pages=f"{tmp}/pages.json", dest=f"{tmp}/D", locators="a,b"))
        host = json.load(open(f"{tmp}/D/host-only.json")); h = host[0]
        assert h["blanks"] == 4 and h["letters"] == list("xyyx") and len(h["marks"]) == 4
        assert "□1" in open(f"{tmp}/D/a/rows.md", encoding="utf-8").read() and os.path.exists(f"{tmp}/D/a/p900_r01_t1.png") and os.path.exists(f"{tmp}/D/b/p900_r01_t1_plain.png")
        assert "x,y" not in open(f"{tmp}/D/a/rows.md", encoding="utf-8").read()            # the locator sees no letter of the formula
        open(f"{tmp}/D/a/places.tsv", "w").write("p900_r01\t1\t1\t-\t-\t90\t-\np900_r01\t2\t2\t-\t-\t90\t-\np900_r01\t3\t3\t-\t-\t90\t-\np900_r01\t4\t4\t-\t-\t80\t-\n")
        open(f"{tmp}/D/b/places.tsv", "w").write("p900_r01\t1\t1\t-\t-\t90\t-\np900_r01\t2\t-\t231\t112\t70\tno mark\np900_r01\t3\t4\t-\t-\t90\t-\np900_r01\t4\t?\t-\t-\t0\tcut\n")
        json.dump([dict(page="p900", row=1, blank=b, x=x + 11, y=112) for b, x in enumerate(xs, 1)], open(f"{tmp}/truth.json", "w"))
        LL.cmd_score(types.SimpleNamespace(dest=f"{tmp}/D", truth=f"{tmp}/truth.json"))
        T = json.load(open(f"{tmp}/D/score.json"))
        assert T["a: places with a hand-placed centre that it names"] == "4 of 4" and T["b: places with a hand-placed centre that it names"] == "2 of 4"
        assert T["the two agree on a place"] == "2 of 4" and T["  of these, the agreed place is the hand-placed one"] == 2 and T["  of these, it is another place"] == 0
        assert T["blanks that neither could place"] == 0
        open(f"{tmp}/uses.tsv", "w").write("p900_r01\t1\thidden\np900_r01\t2\tasked\np900_r01\t3\tasked\np900_r09\t1\tshown\n")   # blank 3: the locators differ; r09: no such row
        LL.cmd_spec(types.SimpleNamespace(dest=f"{tmp}/D", out=f"{tmp}/spec.json", classes="x,y", uses=f"{tmp}/uses.tsv", window="64,120,45", colour=False))
        sp = json.load(open(f"{tmp}/spec.json"))
        assert [(p["role"], p["use"], p["label"]) for p in sp["places"]] == [("p900b01", "hidden", "x"), ("p900b02", "asked", None)]
        assert abs(sp["places"][0]["u"] - 131) <= 2 and sp["window"] == [64, 120, 45] and sp["places"][0]["image"] == "data/pages/p900.png" and sp["normalise"] is True
        open(f"{tmp}/asked.tsv", "w").write("p900_r01\t2\n")
        LL.cmd_uses(types.SimpleNamespace(dest=f"{tmp}/D", out=f"{tmp}/uses2.tsv", classes="x,y", asked=f"{tmp}/asked.tsv", shown=5, hidden=3, all_rows=True))
        assert open(f"{tmp}/uses2.tsv").read() == "p900_r01\t1\tshown\np900_r01\t2\tasked\n"       # blanks 3 and 4: no agreed place
        LL.cmd_uses(types.SimpleNamespace(dest=f"{tmp}/D", out=f"{tmp}/uses3.tsv", classes="x,y", asked=f"{tmp}/asked.tsv", shown=5, hidden=3))
        assert open(f"{tmp}/uses3.tsv").read() == "p900_r01\t2\tasked\n"                           # one locator could not place a blank of the row: it labels nothing


def test_examples_come_from_the_page_of_the_place_asked_first_and_a_cut_shows_no_tint():
    import letter_check as LC
    from PIL import Image
    import numpy as np
    with tempfile.TemporaryDirectory() as tmp:
        host = []; lines = {"a": [], "b": []}
        for page, rows in (("p010", {1: "xxxy", 2: "xx"}), ("p020", {1: "xyxx"}), ("p030", {1: "yyy"})):
            for r, letters in rows.items():
                tag = f"{page}_r{r:02d}"; host.append(dict(page=page, row=r, tag=tag, box=[0, 0, 9, 9], blanks=len(letters), letters=list(letters), marks={str(i + 1): [10 * i, 0, 8, 20] for i in range(len(letters))}))
                for n in lines:
                    lines[n] += [f"{tag}\t{i + 1}\t{i + 1}\t-\t-\t90\t-" for i in range(len(letters))]
        os.makedirs(f"{tmp}/D/a"); os.makedirs(f"{tmp}/D/b"); json.dump(host, open(f"{tmp}/D/host-only.json", "w"))
        for n in lines:
            open(f"{tmp}/D/{n}/places.tsv", "w").write("\n".join(lines[n]) + "\n")
        open(f"{tmp}/asked.tsv", "w").write("p020_r01\t3\n")
        LL.cmd_uses(types.SimpleNamespace(dest=f"{tmp}/D", out=f"{tmp}/uses.tsv", classes="x,y", asked=f"{tmp}/asked.tsv", shown=3, hidden=1))
        got = [l.split("\t") for l in open(f"{tmp}/uses.tsv").read().split("\n") if l]
        use = {(c[0], int(c[1])): c[2] for c in got}
        assert use[("p020_r01", 3)] == "asked" and use[("p020_r01", 1)] == "shown" and use[("p020_r01", 2)] == "shown"      # x and y of the asked page are shown first
        assert sum(u == "shown" for u in use.values()) == 6 and sum(u == "hidden" for u in use.values()) == 2
        assert use[("p020_r01", 4)] == "hidden" and use[("p010_r01", 1)] == "shown"                                          # the second x of the asked page is a control
        assert use[("p010_r01", 4)] == "hidden" and use[("p030_r01", 1)] == "shown" and use[("p030_r01", 2)] == "shown"      # the y control comes from a page that has x too, not from the page of y alone
    a = LC.level(Image.new("RGB", (20, 20), (120, 115, 90))); b = Image.new("RGB", (20, 20), (150, 148, 140)); b.putpixel((3, 3), (20, 20, 20)); b = LC.level(b)
    assert len(set(np.asarray(b)[10, 10])) == 1 and abs(int(np.asarray(b)[10, 10][0]) - 215) <= 1 and int(np.asarray(b)[3, 3][0]) <= 215
    assert len(set(np.asarray(a)[0, 0])) == 1                                                                              # grey whatever the paper


def test_coordinates_outside_the_strip_name_no_place():
    with tempfile.TemporaryDirectory() as tmp:
        host = [dict(page="p900", row=1, tag="p900_r01", box=[0, 1400, 2000, 1600], blanks=2, letters=["x", "y"], marks={"1": [100, 1480, 20, 30]})]
        open(f"{tmp}/places.tsv", "w").write("p900_r01\t1\t-\t310\t540\t80\t-\np900_r01\t2\t-\t310\t1540\t80\t-\n")
        got = LL.read_places(f"{tmp}/places.tsv", host)
        assert got[("p900_r01", 1)][0] == "out" and LL.point(got[("p900_r01", 1)], host[0]["marks"]) is None
        assert got[("p900_r01", 2)] == ("xy", 310.0, 1540.0)


def test_a_sign_named_by_the_host_is_a_place_like_a_letter():
    sk, let = LL.skeleton("erhalten: ⟦1⟧ für $b$ und $(x + y)(x - ⟦2⟧) = x^2 - y^⟦2⟧$")
    assert let == ["1", "b", "x", "y", "x", "2", "x", "y", "2"]
    assert sk == "erhalten: □1 für $□2$ und $(□3 + □4)(□5 - □6) = □7^2 - □8^□9$"
    assert LL.skeleton("$(x)A(x)$") == ("$(□1)A(□2)$", ["x", "x"])


def test_capitals_and_named_signs_of_a_page_become_places_and_other_capitals_do_not():
    signs = {"\\&": "&", "\\lor": "∨", "0": "0"}
    t = LL.name_more(r"II $A\,\&\,B \seq A$ III $A \seq A \lor B = 0$", True, signs)
    assert LL.skeleton(t) == (r"II $□1\,□2\,□3 \seq □4$ III $□5 \seq □6 □7 □8 = □9$", list("A&BAAA∨B0"))
    # German letters, upright words, indices and what the host has named already stay; outside a formula nothing is named
    t = LL.name_more(r"$A \seq B = {\rm Max}((B - A), ⟦B⟧)$ und $\frA \seq \mathfrak{C}_K$, $x_A$ A 0", True, signs)
    assert LL.skeleton(t)[1] == list("ABBAB") + ["x"]
    assert LL.name_more(r"$\overline{A} \lor b$", True, None) == r"$\overline{⟦A⟧} \lor b$"
    assert LL.name_more(r"$A \lor b$", False, None) == r"$A \lor b$"


def test_a_judges_answer_keeps_capitals_apart_and_knows_other_ways_of_writing_a_sign():
    import letter_check as LC
    assert LC.answer_word("A", ["A", "B", "0"]) == "A" and LC.answer_word("b.", ["A", "B", "0"]) == "B"
    assert LC.answer_word("X", ["x", "y"]) == "x" and LC.answer_word("Cannot tell", ["A"]) == "cannot tell"
    assert LC.answer_word("a", ["a", "A"]) == "a" and LC.answer_word("A", ["a", "A"]) == "A"
    assert LC.answer_word("v", ["&", "∨"]) == "∨" and LC.answer_word("v", ["u", "v"]) == "v" and LC.answer_word("and", ["&", "∨"]) == "&"
    assert LC.answer_word("c", ["A", "B"]) is None and LC.answer_word("or", ["x", "y"]) is None


def test_a_label_with_a_sign_outside_ascii_is_not_drawn_as_an_empty_box():
    import letter_check as LC
    import numpy as np
    from PIL import Image, ImageDraw
    assert LC.label_font(["x", "y", "A", "0", "&"]) is None          # as on every earlier sheet
    font = LC.label_font(["&", "∨"])

    def ink(text):
        im = Image.new("L", (60, 30), 255); ImageDraw.Draw(im).text((2, 2), text, fill=0, font=font); return np.asarray(im)
    assert (ink("∨") < 128).sum() > 0 and not (ink("∨") == ink("\uffff")).all()


def test_a_row_with_a_blank_no_locator_could_place_gives_no_example_and_no_control():
    with tempfile.TemporaryDirectory() as tmp:
        host = []; lines = {"a": [], "b": []}
        for tag, letters in (("p010_r01", "xyxy"), ("p010_r02", "xyx"), ("p020_r01", "xy")):
            host.append(dict(page=tag[:4], row=int(tag[-2:]), tag=tag, box=[0, 0, 9, 9], blanks=len(letters), letters=list(letters), marks={str(i + 1): [10 * i, 0, 8, 20] for i in range(len(letters))}))
            for n in lines:
                lines[n] += [f"{tag}\t{i + 1}\t{'?' if (n, tag, i) == ('b', 'p010_r02', 2) else i + 1}\t-\t-\t90\t-" for i in range(len(letters))]
        os.makedirs(f"{tmp}/D/a"); os.makedirs(f"{tmp}/D/b"); json.dump(host, open(f"{tmp}/D/host-only.json", "w"))
        for n in lines:
            open(f"{tmp}/D/{n}/places.tsv", "w").write("\n".join(lines[n]) + "\n")
        open(f"{tmp}/asked.tsv", "w").write("p010_r02\t1\n")

        def uses(**kw):
            LL.cmd_uses(types.SimpleNamespace(dest=f"{tmp}/D", out=f"{tmp}/uses.tsv", classes="x,y", asked=f"{tmp}/asked.tsv", shown=5, hidden=1, **kw))
            return {(c[0], int(c[1])): c[2] for c in (l.split("\t") for l in open(f"{tmp}/uses.tsv").read().split("\n") if l)}
        use = uses()
        assert use[("p010_r02", 1)] == "asked" and ("p010_r02", 2) not in use                 # the asked place stays; the row's typed letters label nothing
        assert {k[0] for k, u in use.items() if u != "asked"} == {"p010_r01", "p020_r01"}
        assert ("p010_r02", 2) in uses(all_rows=True)                                          # as the lists were made up to H82
