"""Sharp bounds for two H19 transitions, using the published marginals only."""
from fractions import Fraction


def tables(rows, cols):
    assert sum(rows) == sum(cols)
    for a in range(min(rows[0], cols[0])+1):
        for b in range(min(rows[0]-a, cols[1])+1):
            c = rows[0]-a-b
            for d in range(min(rows[1], cols[0]-a)+1):
                for e in range(min(rows[1]-d, cols[1]-b)+1):
                    f = rows[1]-d-e
                    g, h, i = cols[0]-a-d, cols[1]-b-e, cols[2]-c-f
                    if min(c, f, g, h, i) < 0:
                        continue
                    table = ((a, b, c), (d, e, f), (g, h, i))
                    assert tuple(map(sum, table)) == rows and tuple(map(sum, zip(*table))) == cols
                    yield table


def bounds(rows, cols):
    all_tables = list(tables(rows, cols))
    def interval(fn):
        values = list(map(fn, all_tables))
        return min(values), max(values)

    def common(t):
        return sum(sum(row[:2]) for row in t[:2])
    def net(t):
        return t[1][0]-t[0][1]
    assert all(net(t)+t[2][0]-t[0][2] == cols[0]-rows[0] for t in all_tables)
    return dict(tables=len(all_tables), common=interval(common), net=interval(net),
                gain=interval(lambda t: Fraction(net(t), common(t))))


if __name__ == "__main__":
    control = bounds((8, 5, 3), (14, 0, 2))
    disputed = bounds((26, 19, 5), (40, 6, 4))
    print(control)
    print(disputed)
    assert control["common"] == (11, 13) and control["net"] == (3, 5)
    assert control["gain"] == (Fraction(3, 11), Fraction(5, 11))
    assert disputed["net"] == (9, 18)
