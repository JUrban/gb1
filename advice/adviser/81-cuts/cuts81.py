"""p122 r11-15. Exhaustive finite checks of the crossing clause plus a boundary test."""

import math
import re
from itertools import permutations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODES = tuple(map("".join, product("xy", repeat=4)))
ORIGINAL = "xyxy"
PATTERN = re.compile(r"U\(([xy])\)&V\(([xy])\)(?:vee|\|)\(V\(([xy])\)&U\(([xy])\)")


def read_code(line):
    cleaned = line.replace("\\", "").replace(" ", "").replace("))", ")")
    (args,) = PATTERN.findall(cleaned)
    return "".join(args)


def inputs():
    """Check both provisional readings and the formalized clause, not the surrounding logic."""
    page = (ROOT / "edition/pages/p122.md").read_text()
    block = page.split("## D.")[1].split("## E.")[0]
    readings = {}
    for r in ("l14", "l15"):
        row = block.split(f"**{r}**")[1].split("- **l")[0]
        (line,) = [
            s for s in row.splitlines() if "formulas read from the photograph" in s
        ]
        readings[r] = read_code(line)
    ledger = ROOT / "annotations/scholar_loop/ms2930/ledger/c29/ledger.tsv"
    for r in ("L75", "L76", "L77"):
        (line,) = [s for s in ledger.read_text().splitlines() if s.startswith(r + "\t")]
        readings[r] = read_code(line.split("\t")[5])
    if set(readings.values()) != {ORIGINAL}:
        raise ValueError(f"Reading changed, review inputs first: {readings}")
    return readings


def crossing(code, ux, uy):
    """For an edge x -> y, V(z) is precisely not U(z)."""
    a, b, c, d = code
    u = {"x": ux, "y": uy}
    return (u[a] and not u[b]) or (not u[c] and u[d])


def accepts(f, code):
    n = len(f)
    for mask in range(1, (1 << n) - 1):
        if not any(
            crossing(code, bool(mask & (1 << x)), bool(mask & (1 << y)))
            for x, y in enumerate(f)
        ):
            return False
    return True


def cycle(f):
    seen = set()
    i = 0
    while i not in seen:
        seen.add(i)
        i = f[i]
    return i == 0 and len(seen) == len(f)


def connected(f):
    seen = {0}
    while True:
        last = len(seen)
        for x, y in enumerate(f):
            if x in seen or y in seen:
                seen.update((x, y))
        if len(seen) == last:
            return len(seen) == len(f)


def kind(code):
    assert not crossing(code, True, True) and not crossing(code, False, False)
    uv, vu = crossing(code, True, False), crossing(code, False, True)
    return (("none", "VU"), ("UV", "both"))[uv][vu]


def halfline(code, positive):
    # k -> k+1 has three edge types for this cut, represented by k=-2,-1,0.
    def member(k):
        return (k >= 0) == positive

    return any(crossing(code, member(k), member(k + 1)) for k in (-2, -1, 0))


def enumerate_maps(n, bijective):
    universe = range(n)
    maps = tuple(permutations(universe) if bijective else product(universe, repeat=n))
    expected_cycle = {f for f in maps if cycle(f)}
    expected_connected = {f for f in maps if connected(f)}
    assert len(expected_cycle) == math.factorial(n - 1)
    if bijective:
        assert expected_cycle == expected_connected
    expected = {
        "UV": expected_cycle,
        "VU": expected_cycle,
        "both": expected_connected,
        "none": set(maps) if n == 1 else set(),
    }
    results = {}
    for code in CODES:
        good = {f for f in maps if accepts(f, code)}
        assert good == expected[kind(code)], (n, code, min(good ^ expected[kind(code)]))
        results[code] = good
    return maps, results


def run():
    print("sources", inputs())
    print("code changed_slots type Z_nonnegative_U Z_negative_U")
    for code in CODES:
        edits = "".join(
            p for p, x, y in zip("abcd", ORIGINAL, code, strict=True) if x != y
        )
        print(
            code,
            edits or "-",
            kind(code),
            int(halfline(code, True)),
            int(halfline(code, False)),
        )
    for bijective, limit in ((True, 6), (False, 5)):
        print("permutations" if bijective else "all total functions")
        print(
            "n tested xyxy xyxy_no_fixed_point xyxx xxxx identical_to_xyxy smallest_xyxy_minus_xyxx"
        )
        for n in range(1, limit + 1):
            maps, results = enumerate_maps(n, bijective)
            good = results[ORIGINAL]
            irr = sum(all(x != y for x, y in enumerate(f)) for f in good)
            same = sum(other == good for other in results.values())
            print(
                n,
                len(maps),
                len(good),
                irr,
                len(results["xyxx"]),
                len(results["xxxx"]),
                same,
                min(good - results["xyxx"], default="-"),
            )


if __name__ == "__main__":
    run()
