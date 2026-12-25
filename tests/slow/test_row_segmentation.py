"""Segmenting again must give the pinned rows.  Pages 24, 36 and 44 are the ones a reviewer saw change by one row
under another OpenCV build; page 1 is a plain control."""
import json, os, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")


def test_segmentation_reproduces_pinned_rows():
    if not os.path.isdir(f"{ROOT}/data/pages"):
        return
    sys.path.insert(0, f"{ROOT}/src")
    import cv2, numpy as np
    from PIL import Image
    from segment import segment_page
    cv2.setNumThreads(1)
    pin = json.load(open(f"{ROOT}/annotations/row_boxes.json"))["pages"]
    for p in (1, 24, 36, 44):
        rgb = np.asarray(Image.open(f"{ROOT}/data/pages/p{p:03d}.png").convert("RGB"))
        rows = [[int(L.x0), int(L.y0), int(L.x1), int(L.y1)] for L in segment_page(rgb)["lines"]]
        assert rows == pin[f"{p:03d}"]["rows"], f"page {p}: {len(rows)} rows now, {len(pin[f'{p:03d}']['rows'])} pinned (OpenCV {cv2.__version__})"
