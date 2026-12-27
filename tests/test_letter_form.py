"""The page for a human reader of a letter sheet (scripts/letter_form.py)."""
import os, re, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, "scripts")]
import letter_form as LF  # noqa: E402
import letter_check as LC  # noqa: E402


def test_the_signs_come_from_the_first_paragraph_of_the_brief_and_every_item_gets_every_sign():
    task = ("# Single letters\n\nYou are shown single letters.  Each is\none of these signs: **A**, **B**, **&** or **∨**.\n\n"
            "* `exemplars.png`: letters with labels (\"this is **not** a class\")\n")
    classes = LF.classes_of(task)
    assert classes == ["A", "B", "&", "∨"]
    page = LF.page(classes, ["01.png", "02.png"], "A sheet")
    assert page.count('<section class="item"') == 2 and page.count('value="cannot tell"') == 2 and page.count('value="&amp;"') == 2
    assert 'src="items/01.png"' in page and 'src="exemplars.png"' in page and "http" not in page          # nothing is fetched from outside
    assert all(LC.answer_word(c, classes) == c for c in classes) and LC.answer_word("cannot tell", classes) == "cannot tell"   # what the page saves, the scorer reads
    assert re.search(r'\[n, s\[n\]\[0\], clean\(s\[n\]\[1\]\), clean\(s\[n\]\[2\]\)\]\.join\("\\t"\)', page)                # item, sign, certainty, note: tab-separated
