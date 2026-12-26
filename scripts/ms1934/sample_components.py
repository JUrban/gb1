"""H34, the sample of agreements and differences for a look at the photographs: places only, never a word.

    sample_components.py ROWS DIPLOMATIC OUT.json [--adviser DIR] [--n 30] [--seed 3404]

Population: the components of the 61 positions that are comparable for every layer (the set of `words_common` in
compare_rows.py) and in which either reading has a word.  `same`: the final layer (without struck words) has the words
of the other reading exactly; `other`: it does not.  Both lists are put in the order of position and first detector row;
one random.Random(seed) draws n of the first list, then n of the second.  The file names position, detector rows and
regions; it stays on the host that made it.  On the screen: the sizes and the sum of the file, so that two hosts can
see that they drew the same places.
"""
import argparse, hashlib, json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compare_rows as CR

SKIP = CR.PANELS["alice_61"]


def population(rows, dip, M):
    """[(kind, page, detector rows, regions)] of one position"""
    C = M.C; ids, regions, content = CR.bind(rows, dip, M); line = {l["line"]: l for l in rows["lines"]}; out = []
    for g in M.R.link(ids, regions):
        if not g.rows: continue
        a = [content[i] for i in g.regions]; lines = [line[k] for k in g.rows]
        ref = C.merge([C.project(r.text, True) for r in a if r.role not in C.METADATA])
        ver = {k: C.merge([C.project(l[k], False) for l in lines]) for k in CR.LAYERS}
        flags = set(ref.flags) | {r.role for r in a if r.role in C.EDITORIAL} | ({"nontext"} if any(r.role in C.METADATA for r in a) else set())
        if flags.union(*(v.flags for v in ver.values())) or not (ref.words or ver["final"].words): continue
        out.append(("same" if ver["final"].words == ref.words else "other", rows["page"], list(g.rows), list(g.regions)))
    return out


def draw(pop, n, seed):
    rnd = random.Random(seed); picked = []
    for kind in ("same", "other"):
        pool = sorted(p for p in pop if p[0] == kind)
        picked += rnd.sample(pool, min(n, len(pool)))
    return sorted(picked, key=lambda p: (p[1], p[2]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rows"); ap.add_argument("diplomatic"); ap.add_argument("out")
    ap.add_argument("--adviser", default=f"{CR.HERE}/advice/adviser/44-local-qwen"); ap.add_argument("--n", type=int, default=30); ap.add_argument("--seed", type=int, default=3404)
    a = ap.parse_args(); M = CR.adviser(a.adviser); pop = []
    for e in json.load(open(f"{a.rows}/INDEX.json", encoding="utf-8"))["pages"]:
        if int(e["page"][1:]) in SKIP: continue
        rows = json.load(open(f"{a.rows}/rows/{e['page']}.json", encoding="utf-8"))
        pop += population(rows, json.load(open(f"{a.diplomatic}/{e['page']}.json", encoding="utf-8"), object_pairs_hook=M.A.unique), M)
    picked = draw(pop, a.n, a.seed)
    text = json.dumps(dict(schema="gb1-h34-sample-v1", seed=a.seed, n=a.n, components=[dict(kind=k, page=p, rows=r, regions=g) for k, p, r, g in picked]), indent=1, sort_keys=True) + "\n"
    open(a.out, "w", encoding="utf-8").write(text)
    print(f"comparable components with a word: {len(pop)}; same {sum(p[0] == 'same' for p in pop)}, other {sum(p[0] == 'other' for p in pop)}; "
          f"drawn same {sum(p[0] == 'same' for p in picked)}, other {sum(p[0] == 'other' for p in picked)}")
    print(f"{hashlib.sha256(text.encode()).hexdigest()}  {os.path.basename(a.out)}")
