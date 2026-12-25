"""Small single-letter proof figures of pp. 31–33 under Hertz II, Def. 15."""

import json

# last premise = Obersatz. Each string lists a set of antecedent letters and one consequent.
CASES = {
    "31.24-29": (["ab>r", "bcd>s", "ref>t"], "rstu>v", "abcdrefu>v"),
    "32.07-10": (["ab>r"], "ref>t", "abef>t"),
    "32.10-15": (["abef>t", "bcd>s", "ab>r"], "rstu>v", "abcdefu>v"),
    "32.23-27": (["abd>a", "abd>b"], "ab>c", "abd>c"),
    "33.02-06": (["ab>u", "cd>v"], "pquv>w", "abcdpq>w"),
    "33.07-13": (["ab>u", "cd>v", "pq>p", "pq>q"], "pquv>w", "abcdpq>w"),
    "33.15-19": (["ab>r", "bc>s"], "rs>r", "abc>r"),
    "33.21-25": (["abc>a", "abc>b"], "ab>r", "abc>r"),
}


def parse(s):
    left, right = s.split(">")
    if not (len(right) == 1 and left.isalpha() and right.isalpha()):
        raise ValueError(s)
    return set(left), right


def step(minors, major, conclusion):
    pairs = [parse(x) for x in minors]
    u, v = parse(major)
    ends = {b for a, b in pairs}
    if not ends <= u:
        raise ValueError("unused minor")
    accessories = u - ends
    body = accessories.union(*(a for a, b in pairs))
    if (body, v) != parse(conclusion):
        raise ValueError("incorrect conclusion")
    return {
        "conclusion": conclusion,
        "accessories": sorted(accessories),
        "trivial_major": v in u,
        "trivial_minors": sum(b in a for a, b in pairs),
    }


def report():
    return {k: step(*v) for k, v in CASES.items()}


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
