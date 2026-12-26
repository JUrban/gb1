"""Original coordinates, after EXIF orientation. No reference words or answer files."""

PICKS = {"point1": 0, "point2": 0, "join": 1, "cantor": 0}
# Each pair of page rectangles is a coarse paper mask on one spread.
PAPER = {
    2: (410, 795, 1860, 2710),
    3: (1920, 769, 3360, 2660),
    8: (246, 486, 1800, 2460),
    9: (1865, 539, 3390, 2490),
}
BOX = {
    "point1": (3, (2763, 848, 2831, 954)),
    "point2": (3, (3181, 848, 3274, 954)),
    "anchor2": (2, (480, 1500, 548, 1631)),
    "anchor3": (3, (2557, 1118, 2635, 1230)),
    "anchor9": (9, (2957, 564, 3021, 675)),
    "two": (9, (1980, 1918, 2103, 1986)),
    "after": (9, (2750, 1278, 2877, 1348)),
}
GROUPS = [("anchor2", "anchor3", "anchor9", "point1", "point2"), ("two", "after")]
