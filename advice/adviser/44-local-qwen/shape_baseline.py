"""Possible 2x2 tables if all 16 binary choices on contested sheets entered the reported agreement."""
from itertools import combinations
from math import comb


def tables():
    for judges in range(17):
        for both_chain in range(min(judges, 14) + 1):
            shape_only, judge_only = 14 - both_chain, judges - both_chain
            neither = 16 - both_chain - shape_only - judge_only
            if neither < 0 or both_chain + neither != 15:
                continue
            # Hold both margins fixed, enumerate all assignments of the judge's chain votes.
            extreme = sum(sum(i < 14 for i in picked) >= both_chain
                          for picked in combinations(range(16), judges))
            yield [[both_chain, shape_only], [judge_only, neither]], extreme, comb(16, judges)


if __name__ == "__main__":
    for table, extreme, total in tables():
        print(table, extreme, total, extreme/total)
