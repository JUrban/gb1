"""Enumerate the collapsed H7/H17 tables using only the published counts."""
from itertools import product


def compatible():
    # Order is edition, draft, all other responses. Rows H7, columns H17.
    for a, b in product(range(104), range(19)):
        c = 103 - a - 6
        d = 18 - 13 - b
        e = 126 - a - 13
        f = 12 - 6 - b
        g = 4 - c - d
        cells = ((a, 6, c), (13, b, d), (e, f, g))
        if min(map(min, cells)) < 0:
            continue
        if a+b != 101 or a+b+13+6 != 120:
            continue
        assert list(map(sum, cells)) == [103, 18, 21]
        assert list(map(sum, zip(*cells))) == [126, 12, 4]
        yield cells


if __name__ == "__main__":
    tables = list(compatible())
    assert len(tables) == 2
    for table in tables:
        print(table)
        assert table[2][0]-table[0][2] == 16
