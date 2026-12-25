"""The canonical rows of the 1929/30 pages (annotations/row_boxes.json): page.row numbers must mean the same ink everywhere."""
import importlib.util, json, os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
spec = importlib.util.spec_from_file_location("row_boxes", f"{ROOT}/scripts/row_boxes.py")
row_boxes = importlib.util.module_from_spec(spec); spec.loader.exec_module(row_boxes)


def test_pin_is_complete():
    pin = json.load(open(row_boxes.PIN))["pages"]
    assert len(pin) == 125 and sum(len(v["rows"]) for v in pin.values()) == 2954
    assert all(len(b) == 4 and b[0] < b[2] and b[1] < b[3] for v in pin.values() for b in v["rows"])


def test_local_rows_are_the_pinned_rows():
    if not os.path.isdir(f"{ROOT}/data/lines"):
        return                                             # a checkout without the derived data: nothing to compare
    d = row_boxes.differences()
    assert not d, f"rows of this installation differ from annotations/row_boxes.json: {d[:5]}"
