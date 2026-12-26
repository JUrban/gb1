"""The 1934 comparison (scripts/ms1934/exchange.py, compare_rows.py): invented rows and readings only."""
import os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, "scripts", "ms1934"), os.path.join(HERE, "scripts", "ms1927"), os.path.join(HERE, "scripts"), os.path.join(HERE, "src"), HERE]
import exchange as X, compare_rows as CR

M = CR.adviser(os.path.join(HERE, "advice", "adviser", "44-local-qwen"))
W = lambda text, cls=None, struck=False: dict(formula=False, text=text, struck=struck, new=False, cls=cls, p=None)
F = lambda tex, second=None, n=5: dict(formula=True, tex=tex, symbols=n, struck=False, new=False, second=second)


def line(i, text, tokens, layout=None, first=None, final=None):
    return dict(line=i, bbox=[0, 10 * i, 100, 10 * i + 10], layout=layout, first=text if first is None else first, text_pass=text, image_pass=text,
                final_ink=text, final=text if final is None else final, tokens=tokens)


def invented():
    """one page: a row read better by the later layers, a struck row, a formula over two rows, a row their reader doubts, an empty row"""
    rows = dict(page="B001", image_size=[400, 300], geometry_sha256="g", layers=list(CR.LAYERS), lines=[
        line(0, "wenn man die ¤ hat", [W("wenn", "H"), W("man", "M"), W("die", "H"), F("$a+b$", n=3), W("hat", "L")], first="wenn mann die ¤ hat"),
        line(1, "alt", [W("alt", "M", struck=True)], layout=dict(roles=[], struck="all"), final=""),
        line(2, "¤ und", [F("$\\mathfrak{A} \\to \\mathfrak{B} \\to \\mathfrak{C}$", "same"), W("und", "H")]),
        line(3, "¤", [F("$x_1 = z$", "other")]),
        line(4, "viel mehr", [W("viel", "M"), W("mehr", "H")]),
        line(5, "", [], layout=dict(roles=["apart"], struck=None))])
    R = lambda n, rows_, role, text, conf="high": dict(id=n, rows=rows_, bbox=[0, 0, 50, 10], role=role, text=text, confidence=conf)
    dip = dict(page="B001", stage="diplomatic", image_size=[400, 300], geometry_sha256="g", lines=[
        R(1, [0], "text", "wenn man die $a+b$ hat"), R(2, [1], "cancel", "⟦alt⟧", "medium"),
        R(3, [2, 3], "text", "$\\mathfrak{A} \\to \\mathfrak{B} \\to \\mathfrak{C}$ und $x_1 = y$"), R(4, [4], "text", "[viel?] mehr", "low"),
        R(5, [5], "background", ""), R(6, [], "marginal", "am rand")])
    return rows, dip


def test_layers_are_counted_on_one_set_of_components_by_the_second_workers_rules():
    rows, dip = invented(); c = CR.page(rows, dip, M, list(CR.LAYERS))      # page() also checks each layer against their paired_content.compare
    f, z = c["words_common:first"], c["words_common:final"]
    assert (f["components"], f["excluded"], f["eligible"], f["diplomatic_words"]) == (5, 3, 2, 5)
    assert (f["edits"], f["denominator"], f["exact"], f["word_exact"], f["than_first_tied"]) == (1, 5, 1, 1, 2)
    assert (z["edits"], z["denominator"], z["exact"], z["word_exact"], z["than_first_closer"], z["than_first_tied"]) == (0, 5, 2, 2, 1, 1)
    assert c["words_pair:final_ink"]["eligible"] == 2 and c["words_common:text_pass"]["edits"] == 0


def test_words_their_reader_left_unmarked_are_looked_for_in_every_layer_and_in_the_next_component():
    rows, dip = invented(); c = CR.page(rows, dip, M, list(CR.LAYERS)); f, z = c["visible:first"], c["visible:final"]
    assert (f["components"], f["retained"], f["matched"]) == (5, 6, 5) and (z["matched"], z["more_than_first"], z["fewer_than_first"]) == (6, 1, 0)
    assert (z["control_components"], z["control_retained"], z["control_matched"]) == (5, 6, 0)


def test_formulas_are_counted_and_compared_by_the_readings_own_mark():
    rows, dip = invented(); c = CR.page(rows, dip, M, list(CR.LAYERS)); n, m = c["formulas:final_ink"], c["formula_marks"]
    assert (n["comparable"], n["diplomatic_marks"], n["marks"], n["same_count"], n["both_zero"]) == (4, 3, 3, 4, 2)
    assert (m["components"], m["short"], m["short_same"], m["agreed"], m["agreed_same"], m["doubtful"], m["doubtful_same"]) == (2, 1, 1, 1, 1, 1, 0)
    assert (m["doubtful_symbol_edits"], m["doubtful_symbols_longer"]) == (1, 5)
    assert CR.spans("a $x$ b \\$ $y+z$") == ["x", "y+z"] and CR.spans("a $x") is None and CR.fold("FRA") == "A" and CR.fold("\\to") == "\\to"
    rows["lines"][3]["tokens"] = [W("¤")]                                  # a mark the reading left unread stands in the count and is not compared
    m = CR.page(rows, dip, M, list(CR.LAYERS))["formula_marks"]; assert (m["left_unread_here"], m["doubtful"], m["agreed"]) == (1, 0, 1)


def test_word_classes_and_the_layout_record_are_set_against_their_reading():
    rows, dip = invented(); c = CR.page(rows, dip, M, list(CR.LAYERS)); a, v, e = c["classes_comparable"], c["classes_visible"], c["layout"]
    assert (a["H"], a["H_shared"], a["M"], a["M_shared"], a["L"], a["L_shared"]) == (3, 3, 1, 1, 1, 1)
    assert (v["H"], v["H_shared"], v["M"], v["M_shared"]) == (4, 4, 2, 1)
    assert (e["rows"], e["struck_all"], e["struck_all_cancelled_there"], e["not_struck"], e["not_struck_cancelled_there"]) == (6, 1, 1, 5, 0)
    assert (e["apart"], e["apart_no_text_there"], e["not_apart"], e["not_apart_no_text_there"]) == (1, 1, 5, 0)
    only_layout = CR.page(rows, dip, M, []); assert set(only_layout) == {"layout"}


def test_a_page_with_other_rows_or_an_unknown_role_is_refused():
    for change in (dict(geometry_sha256="h"), dict(image_size=[1, 1]), dict(stage="contextual")):
        rows, dip = invented(); dip.update(change)
        try: CR.page(rows, dip, M, list(CR.LAYERS)); assert False
        except ValueError: pass
    rows, dip = invented(); dip["lines"][0]["role"] = "something"
    try: CR.page(rows, dip, M, list(CR.LAYERS)); assert False
    except ValueError: pass


def test_a_place_is_given_by_ordinals_and_never_by_a_letter():
    T = [dict(text="also", row=3, struck=False), dict(text="$x$", row=3, struck=True), dict(text="$\\mathfrak{A} \\to a \\to \\mathfrak{A}$,", row=3, struck=False),
         dict(text="und", row=4, struck=False)]
    p = X.place(T, 2, "FRA", [1])
    assert (p["formula"], p["formulas_in_row"], p["token"], p["tokens_in_row"], p["symbols"], p["symbol_index"], p["letters"], p["letter_index"]) == (2, 2, 3, 3, 5, [4], 3, [2])
    assert not any(isinstance(v, str) for v in p.values())
    assert X.literal(T[:3], True) == "also ¤ ¤ ," and X.literal(T[:3], False) == "also ¤ ,"
    r = X.layout_record([dict(row=1, role="piece", words=[1, 2], sure="sure"), dict(row=1, struck=[3], sure="probable")])
    assert r == dict(roles=["piece"], part_of_the_row_only=True, struck="part", sure="probable")
    assert X.layout_record([dict(row=2, struck="all", sure="sure")])["struck"] == "all" and X.same_sheet(46) == [47, 50, 51] and X.same_sheet(5) == []


def test_the_sample_names_places_only_and_is_the_same_draw_for_the_same_seed():
    import sample_components as SC
    rows, dip = invented(); pop = SC.population(rows, dip, M)
    assert pop == [("same", "B001", [0], [1]), ("same", "B001", [2, 3], [3])]              # the struck, the doubted and the empty row are not comparable
    rows["lines"][0]["final"] = "wenn mann die ¤ hat"; pop = SC.population(rows, dip, M); assert [p[0] for p in pop] == ["other", "same"]
    more = pop + [("same", "B002", [k], [k + 1]) for k in range(9)] + [("other", "B003", [k], [k + 1]) for k in range(9)]
    a, b = SC.draw(more, 3, 3404), SC.draw(list(reversed(more)), 3, 3404)
    assert a == b and [p[0] for p in a].count("same") == 3 and [p[0] for p in a].count("other") == 3 and SC.draw(more, 3, 1) != a
    assert len(SC.draw(pop, 30, 3404)) == 2


def test_a_mark_on_one_row_is_not_credited_to_its_neighbour_through_a_joining_region():
    # the second worker's note 63-links, layout E: a cancelled region names row 0, a plain one row 1, an empty one both
    rows = dict(page="B001", image_size=[400, 300], geometry_sha256="g", layers=list(CR.LAYERS), lines=[
        line(0, "alt", [W("alt", "M", struck=True)], layout=dict(roles=[], struck="all"), final=""),
        line(1, "neu", [W("neu", "M", struck=True)], layout=dict(roles=[], struck="all"), final="")])
    R = lambda n, rows_, role, text, conf="high": dict(id=n, rows=rows_, bbox=[0, 0, 50, 10], role=role, text=text, confidence=conf)
    dip = dict(page="B001", stage="diplomatic", image_size=[400, 300], geometry_sha256="g", lines=[
        R(1, [0], "cancel", "⟦alt⟧"), R(2, [1], "text", "neu"), R(3, [0, 1], "background", "")])
    e = CR.page(rows, dip, M, [])["layout"]
    assert (e["struck_all"], e["struck_all_cancelled_there"], e["struck_all_cancelled_there_direct"]) == (2, 2, 1)
    assert e["rows_in_a_component_of_several_rows_and_regions"] == 2
    dip["lines"] = dip["lines"][:2]                                    # without the joining region both counts say one
    e = CR.page(rows, dip, M, [])["layout"]
    assert (e["struck_all_cancelled_there"], e["struck_all_cancelled_there_direct"], e["rows_in_a_component_of_several_rows_and_regions"]) == (1, 1, 0)
    r0, d0 = invented(); e = CR.page(r0, d0, M, [])["layout"]          # on the page of the other tests nothing moves
    assert all(e[k] == e[k + "_direct"] for k in list(e) if k.endswith("_there"))
