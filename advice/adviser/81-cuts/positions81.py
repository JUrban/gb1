"""Manual centers of upper bodies on p122, from the complete five-line strip.

Control labels follow the provisional reading of r11, r13 and the prefixes
of r14/15. No training on any of the eight arguments being checked.
"""

ORIGIN = 220, 1800
# (row, role) -> (u, v, control label or None)
CENTERS = {
    (11, "Y1a"): (618, 110, "x"),
    (11, "Y1b"): (676, 116, "y"),
    (11, "Y2a"): (1087, 115, "y"),
    (11, "Y2b"): (1144, 110, "x"),
    (13, "E1"): (588, 334, "x"),
    (13, "U1"): (783, 343, "x"),
    (13, "E2"): (1038, 335, "x"),
    (13, "V1"): (1191, 340, "x"),
    (13, "V2"): (1670, 336, "x"),
    (14, "Ex"): (446, 493, "x"),
    (14, "Ey"): (573, 499, "y"),
    (14, "Ya"): (804, 500, "x"),
    (14, "Yb"): (868, 500, "y"),
    (15, "Ex"): (208, 666, "x"),
    (15, "Ey"): (323, 664, "y"),
    (15, "Ya"): (490, 672, "x"),
    (15, "Yb"): (537, 676, "y"),
    (14, "a"): (1169, 497, None),
    (14, "b"): (1346, 498, None),
    (14, "c"): (1541, 501, None),
    (14, "d"): (1705, 508, None),
    (15, "a"): (776, 678, None),
    (15, "b"): (934, 680, None),
    (15, "c"): (1150, 667, None),
    (15, "d"): (1323, 668, None),
}

# Exploratory second page. Coordinates relative to (124,980), labeled from
# the image reading. These queries are never donors.
TRANSFER = {
    (9, "binder"): (680, 337, "x"),
    (9, "A"): (908, 334, "x"),
    (9, "B"): (1250, 334, "x"),
    (10, "binder1"): (313, 482, "x"),
    (10, "binder2"): (394, 485, "y"),
    (10, "Aa"): (651, 487, "x"),
    (10, "Ab"): (716, 489, "y"),
    (10, "Ba"): (1066, 478, "y"),
    (10, "Bb"): (1145, 482, "x"),
    (11, "binder1"): (110, 627, "x"),
    (11, "binder2"): (187, 631, "y"),
    (11, "Ba"): (429, 629, "x"),
    (11, "Bb"): (490, 628, "y"),
    (11, "A"): (859, 618, "x"),
}
