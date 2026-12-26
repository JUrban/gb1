"""The page reader on a collated notebook (scripts/ms1927/scholar_pages.py): invented words only."""
import os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, "scripts", "ms1927"), os.path.join(HERE, "scripts"), os.path.join(HERE, "src"), HERE]
import scholar_pages as SP, collate as C


def test_decisions_become_edits_and_the_page_text_keeps_the_addresses():
    E = lambda **k: dict(dict(row=7, k=5, ins=False, verdict="change", new="formel", cert=80, ink="x"), **k)
    assert SP.as_edit(E(verdict="keep")) is None and SP.as_edit(E(verdict="open")) is None
    assert SP.as_edit(E(), "formeln,") == dict(row=7, op="replace", where="5", text="formel,", cert=80, seen="x")
    assert SP.as_edit(E(new="formel."), "formeln,")["text"] == "formel."
    assert SP.as_edit(E(new="-"))["op"] == "delete" and SP.as_edit(E(ins=True, new="nicht"))["op"] == "insert" and SP.as_edit(E(ins=True, new="-")) is None
    T = [dict(text="die", row=7, k=4, struck=False, pg="P"), dict(text="formeln,", row=7, k=5, struck=False, pg="P"), dict(text="alt", row=7, k=6, struck=True, pg="P"),
         dict(text="$A$", row=7, k=None, struck=False, pg="P", new=True), dict(text="von", row=2, k=1, struck=False, pg="Q"), dict(text="ist", row=8, k=1, struck=False, pg="P")]
    segs = SP.segments(T, "P"); assert [k for k, _ in segs] == [("P", 7), ("Q", 2), ("P", 8)] and [t["text"] for t in segs[0][1]] == ["die", "formeln,", "$A$"]
    txt = SP.page_text(3, "P", T, lambda t, n: "L" if t["text"] == "die" else None, {"Q": 4})
    assert "r07  4:die? 5:formeln, +$A$" in txt and "(page 4, r02)  von" in txt and "r08  1:ist" in txt
    g = SP.as_edit(E(), "formeln,"); g["src"] = "t"
    out, sk = C.apply(T, [g], rows={7, 8}, page="P"); assert [t["text"] for t in out if not t["struck"]][:3] == ["die", "formel,", "$A$"] and not sk
    g = dict(SP.as_edit(E(ins=True, new="nicht", k=5)), src="t"); out, sk = C.apply(T, [g], rows={7, 8}, page="P")
    assert [t["text"] for t in out if not t["struck"]][:4] == ["die", "formeln,", "nicht", "$A$"]
