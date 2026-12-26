# how many different systems does K09 of the first reader draw? (same generator, own closure)
import random
rnd = random.Random(31); D = set(); c = 0
for t in range(1500):
    n = rnd.randint(6, 9); d = rnd.choice((.04, .07, .1, .14))
    G = {(a, b) for a in range(n) for b in range(n) if rnd.random() < d}
    if t % 3 == 0: G = {(a, b) for a, b in G if 1 < a < b} | {(0, 1), (1, 0)}
    D.add(frozenset(G))
print(len(D), "different generating graphs of 1500, each used under two conventions")
