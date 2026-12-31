"""Exploratory. Is the choice for 4 or for its competitors hurting inline 4s?"""

import select175 as s

# In order 2, 4, 8. F always selects the formula, M uses the three measurements.
POLICIES = ("MMM", "MFM", "FMF", "FFF")
CHOICES = [
    [s.MODES.index("formula" if x == "F" else "both") for x in row] for row in POLICIES
]


def report(marks, table):
    for group, keep in (
        ("inline 4", [r.page in (47, 99) for r in marks]),
        ("subscript 4", [r.page == 11 for r in marks]),
        ("subscript 2", [r.page in (83, 93) for r in marks]),
        ("endings", [r.name == "end" for r in marks]),
    ):
        print(group, sum(keep), "right, wrong, skip at center and mean")
        v = table[keep, :, :, :3].sum(axis=0)
        for name, values in zip(POLICIES, v, strict=True):
            print(name, values[s.t.CENTER].round(4), values.mean(axis=0).round(4))


if __name__ == "__main__":
    data = s.inputs()
    for name, table in s.run(*data, choices=CHOICES):
        print(name)
        report(data[0], table)
