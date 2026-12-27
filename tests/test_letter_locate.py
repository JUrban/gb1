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
        open(f"{tmp}/asked.tsv", "w").write("p900_r01\t2\n")
        LL.cmd_spec(types.SimpleNamespace(dest=f"{tmp}/D", out=f"{tmp}/spec.json", page="p900", classes="x,y", asked=f"{tmp}/asked.tsv", hidden=0, uses=None, window="64,120,45"))
        sp = json.load(open(f"{tmp}/spec.json"))
        assert [(p["role"], p["use"], p["label"]) for p in sp["places"]] == [("b01", "shown", "x"), ("b02", "asked", None)] and abs(sp["places"][0]["u"] - 131) <= 2
        assert sp["window"] == [64, 120, 45] and T["blanks that neither could place"] == 0
        open(f"{tmp}/uses.tsv", "w").write("p900_r01\t1\thidden\np900_r01\t2\tshown\np900_r01\t3\tasked\n")       # blank 3: the locators differ, so it is left out
        LL.cmd_spec(types.SimpleNamespace(dest=f"{tmp}/D", out=f"{tmp}/spec2.json", page="p900", classes="x,y", asked=None, hidden=3, uses=f"{tmp}/uses.tsv", window="90,120,45"))
        assert [(p["role"], p["use"], p["label"]) for p in json.load(open(f"{tmp}/spec2.json"))["places"]] == [("b01", "hidden", "x"), ("b02", "shown", "y")]
