#!/usr/bin/env python3
"""Joins that a collator's list leaves open, and the orders it allows (H61).

A collator's list can put two pieces of text at one word without saying which stands first, and it can insert
text at a word that it also moves without saying whether the text goes along.  `collate.py` then follows a
general rule (the order of the list; the text goes along).  This script finds such places by rule and writes,
for each, the orders the list allows, so that a reader can be asked which of them the ink shows.

    joins.py places RUN DIR[,DIR...] --map MAP --out PLACES.json [--min 60]
    joins.py packets PLACES.json [PLACES2.json ...] --out DIR --seed N        page folders for a reader (and DIR/key.json)
    joins.py score KEY.json ANSWERS.tsv[,ANSWERS2.tsv...] [--known KNOWN.tsv] [--rulings OUT.tsv --min 70]

Kinds of place
    meet   words moved to a word (or new writing put there) and an insertion behind the same word
           orders: as the list has them / the row's own insertions first (ruling `own`) / what came from
           elsewhere first (ruling `ahead`)
    edge   an insertion behind the last of the words a line moves (or before word one when word one is moved)
           orders: it goes with the words (the rule) / it stays in its row (ruling `stay`)
    inverted  words a line moves that an earlier step (the layout, another line) has put out of the order of
           their numbers
           orders: as they stand (the rule) / in the order of their numbers (ruling `numbered`)
Orders that give the same text are one; a place with one order left is no place.
"""
from __future__ import annotations
import argparse, collections, copy, json, os, random, re, subprocess, sys

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(HERE, "scripts", "ms1927")); sys.path.insert(0, os.path.join(HERE, "scripts")); sys.path.insert(0, os.path.join(HERE, "src"))
WINDOW = 7                                                  # words shown before and after the stretch that differs


def target(e):
    m = re.search(r"r(\d+)\s*[:,]\s*(\d+)", e["text"] if e["op"] == "move" else e["where"])
    return (int(m.group(1)), int(m.group(2))) if m else None


def word(e):
    m = re.search(r"\d+", e["where"])
    return int(m.group()) if m else None


def find_places(edits, minc):
    """[(kind, {src: ruling} for each rival order, the lines involved)] of one page's list."""
    es = [e for e in edits if e["cert"] >= minc]; out = []
    dest = collections.defaultdict(list)
    for e in es:
        if e["op"] in ("move", "new") and target(e):
            dest[target(e)].append(e)
    for (r, k), came in sorted(dest.items()):
        own = [e for e in es if e["op"] == "insert" and e["row"] == r and word(e) == k]
        if own:
            out.append(("meet", [{e["src"]: "own" for e in own}, {e["src"]: "ahead" for e in came}], came + own))
    for m in es:
        if m["op"] != "move" or not target(m):
            continue
        ints = [int(x) for x in re.findall(r"\d+", m["where"])]
        if not ints:
            continue
        last = ints[1] if len(ints) > 1 and ints[1] >= ints[0] else ints[0]
        edge = [e for e in es if e["op"] == "insert" and e["row"] == m["row"] and (word(e) == last or word(e) == 0 and ints[0] == 1)]
        if edge:
            out.append(("edge", [{e["src"]: "stay" for e in edge}], [m] + edge))
    return out


def shown(t):
    return f"~~{t['text']}~~" if t.get("struck") else t["text"]


def cmd_places(a):
    os.environ["GB_COLLATE_RULINGS"] = "none"               # the orders are made from the list as the collator wrote it
    import collate as C
    C.setup(a.run, a.map); ED = C.all_edits([d for d in a.dirs.split(",") if d]); run = os.path.basename(a.run.rstrip("/"))
    C.a.out_of_order = []                                    # collate.py notes here the moves whose words stand out of their order
    base, _, _ = C.apply_pages(ED, a.min); places = []; cnt = collections.Counter()
    inverted = set(C.a.out_of_order); C.a.out_of_order = None
    for name in sorted(ED):
        for kind, rivals, lines in find_places(ED[name], a.min) + [("inverted", [{e["src"]: "numbered"}], [e]) for e in ED[name] if e["src"] in inverted and e["cert"] >= a.min]:
            cnt[(kind, "found by rule")] += 1
            orders = [dict(rulings={}, tokens=[shown(t) for t in base[name]])]
            for rv in rivals:
                E2 = dict(ED); E2[name] = [dict(e, place=rv[e["src"]]) if e["src"] in rv else e for e in ED[name]]
                T = [shown(t) for t in C.apply_pages(E2, a.min)[0][name]]
                if all(T != o["tokens"] for o in orders):
                    orders.append(dict(rulings=rv, tokens=T))
            if len(orders) < 2:
                cnt[(kind, "every order gives the same text")] += 1
                continue
            lo = min(next(i for i, (x, y) in enumerate(zip(o["tokens"], orders[0]["tokens"])) if x != y) for o in orders[1:])
            hi = min(next(i for i, (x, y) in enumerate(zip(reversed(o["tokens"]), reversed(orders[0]["tokens"]))) if x != y) for o in orders[1:])
            n = len(orders[0]["tokens"])
            for o in orders:
                T = o.pop("tokens"); assert len(T) == n, "an order must not change the words"
                o["before"] = " ".join(T[max(0, lo - WINDOW):lo]); o["stretch"] = " ".join(T[lo:n - hi]); o["after"] = " ".join(T[n - hi:n - hi + WINDOW])
            places.append(dict(id=f"{run}/{name}/{kind}/{lines[0]['src'].split(':')[1]}", run=run, run_dir=a.run, map=a.map, name=name, number=C.a.mapping.get(name), kind=kind,
                               rows=sorted({e["row"] for e in lines} | {target(e)[0] for e in lines if e["op"] in ("move", "new") and target(e)}),
                               lines=[dict(src=e["src"], row=e["row"], op=e["op"], where=e["where"], text=e["text"] if e["op"] != "move" else e["text"], cert=e["cert"]) for e in lines],
                               orders=orders))
            cnt[(kind, "places with two orders or more")] += 1; cnt[(kind, f"... with {len(orders)} orders")] += 1
    for p in places:                                         # a line of the list in two places: their answers act on each other
        mine = {e["src"] for e in p["lines"]}
        p["shares_a_line_with"] = [q["id"] for q in places if q is not p and q["name"] == p["name"] and mine & {e["src"] for e in q["lines"]}]
        cnt[("all", "places that share a line of the list with another place (to be ruled together)")] += bool(p["shares_a_line_with"])
    json.dump(places, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{run}: {len(ED)} lists, {len(places)} places on {len({p['name'] for p in places})} pages -> {a.out}")
    for k, v in sorted(cnt.items()):
        print(f"   {k[0]:5s} {k[1]}: {v}")


def marked(stretches, keep=9):
    """Two orders of the same words are the two halves of a stretch exchanged: the shorter half is put in ⟦ ⟧ and a
    long other half is shortened in the middle.  More than two orders, or no such halves: the stretches as they are."""
    if len(stretches) != 2:
        return stretches
    a, b = (x.split(" ") for x in stretches)
    for i in range(1, len(a)):
        if a[i:] + a[:i] == b:
            u, v = a[:i], a[i:]; short = lambda w: w if len(w) <= 2 * keep + 3 else w[:keep] + ["[…]"] + w[-keep:]
            if len(u) <= len(v):
                return [" ".join(["⟦"] + u + ["⟧"] + short(v)), " ".join(short(v) + ["⟦"] + u + ["⟧"])]
            return [" ".join(short(u) + ["⟦"] + v + ["⟧"]), " ".join(["⟦"] + v + ["⟧"] + short(u))]
    return stretches




def cmd_packets(a):
    """One folder per page, with what a collator had (overview, row pictures, the numbered reading) and joins.md:
    each place with its orders under letters, in an order drawn with the seed.  key.json (kept away from the
    reader) says which letter is which order."""
    places = [p for f in a.places for p in json.load(open(f, encoding="utf-8"))]; rng = random.Random(a.seed); key = {}
    os.makedirs(a.out, exist_ok=False); pages = collections.defaultdict(list)
    for p in places:
        pages[(p["run"], p["run_dir"], p["map"], p["name"])].append(p)
    for n, ((run, run_dir, mp, name), ps) in enumerate(sorted(pages.items()), 1):
        d = f"{a.out}/pages/q{n:03d}"; tmp = f"{a.out}/tmp_{n:03d}"
        subprocess.run([sys.executable, "-W", "ignore", "-B", os.path.join(HERE, "scripts/ms1927/collate.py"), "packet", run_dir, tmp, "--names", name, "--map", mp],
                       check=True, stdout=subprocess.DEVNULL, env=dict(os.environ, GB_NO_1927="1"))
        sub = [x for x in os.listdir(tmp) if os.path.isdir(f"{tmp}/{x}")]; assert len(sub) == 1, sub
        os.makedirs(f"{a.out}/pages", exist_ok=True); os.rename(f"{tmp}/{sub[0]}", d)
        for x in os.listdir(tmp):
            os.remove(f"{tmp}/{x}")
        os.rmdir(tmp)
        if os.path.exists(f"{tmp}_index.json"):             # the packet builder's own index of the one page
            os.remove(f"{tmp}_index.json")
        with open(f"{d}/joins.md", "w", encoding="utf-8") as f:
            f.write(f"# Page q{n:03d}: {len(ps)} place(s)\n\nPictures: `overview.jpg` (the page with its row frames), `rows/` (each row enlarged).  `rows.tsv`: the first reading, words numbered.\n")
            for j, p in enumerate(ps, 1):
                pid = f"q{n:03d}.{j}"; order = list(range(len(p["orders"]))); rng.shuffle(order); key[pid] = dict(place=p["id"], letters={chr(65 + i): o for i, o in enumerate(order)})
                st = marked([p["orders"][o]["stretch"] for o in order])
                f.write(f"\n## Place {pid} (rows {', '.join(f'r{r:02d}' for r in p['rows'])})\n\nThe same words in {len(order)} orders" + ("; the piece that changes its place stands in ⟦ ⟧" if "⟦" in st[0] else "")
                        + f".  Text before: `… {p['orders'][0]['before']}`\n\n")
                for i, x in enumerate(st):
                    f.write(f"* **{chr(65 + i)}**: `{x}`\n")
                f.write(f"\nText after: `{p['orders'][0]['after']} …`\n")
        with open(f"{d}/answers.tsv", "w", encoding="utf-8") as f:
            f.write("place\torder (a letter, or ? if the ink does not show it)\tcertainty 0-100\twhere each piece lies on the paper and which mark or position shows the order\n")
            for j in range(1, len(ps) + 1):
                f.write(f"q{n:03d}.{j}\t\t\t\n")
    json.dump(key, open(f"{a.out}/key.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(places)} places on {len(pages)} pages -> {a.out}/pages; key (not for the reader): {a.out}/key.json")


def read_answers(f):
    A = {}
    for line in open(f, encoding="utf-8"):
        p = [x.strip() for x in line.rstrip("\n").split("\t")]
        if len(p) >= 2 and re.match(r"q\d+\.\d+$", p[0]):
            try:
                c = int(float(re.sub(r"[^0-9.]", "", p[2]) or 0)) if len(p) > 2 else 0
            except ValueError:
                c = 0
            A[p[0]] = (p[1].strip().upper()[:1] or "?", c, p[3] if len(p) > 3 else "")
    return A


def cmd_score(a):
    """Counts: answers given, agreement of the readers, and against KNOWN.tsv (place id, the rulings of the order
    that is right as `src=ruling;...` or `list` for the order of the list, source of the knowledge).  A ruling is
    written only for a place that is not known, and only when every reader qualifies on the known places (the
    adviser's note 73-joins: the first version wrote every joint choice)."""
    key = json.load(open(a.key, encoding="utf-8")); places = {p["id"]: p for f in a.places for p in json.load(open(f, encoding="utf-8"))}
    readers = [read_answers(f) for f in a.answers.split(",")]; known = {}
    if a.known:
        for line in open(a.known, encoding="utf-8"):
            p = [x.strip() for x in line.rstrip("\n").split("\t")]
            if len(p) >= 2 and not p[0].startswith("#"):
                known[p[0]] = {} if p[1] == "list" else dict(x.split("=") for x in p[1].split(";"))
    def order_of(pid, letter):
        return key[pid]["letters"].get(letter)
    cnt = collections.Counter(); rul = []; neither = collections.defaultdict(list)
    # the rule for a reader, fixed before the run: enough known places decided, at most so many wrong, none wrong when sure
    qual = []
    for i, r in enumerate(readers):
        dec = wrong = sure = 0
        for pid, k in key.items():
            if k["place"] in known:
                l, c, _ = r.get(pid, ("?", 0, "")); o = order_of(pid, l)
                if o is not None:
                    dec += 1; bad = places[k["place"]]["orders"][o]["rulings"] != known[k["place"]]; wrong += bad; sure += bad and c >= a.sure
        qual.append(bool(known) and dec >= a.need and wrong <= a.max_wrong and sure == 0)
        print(f"   reader {i + 1}  qualifies: {'yes' if qual[-1] else 'no'} (known places decided {dec}, need {a.need}; wrong {wrong}, at most {a.max_wrong}; wrong at {a.sure} or more {sure}, none allowed)")
    ok = all(qual) and len(readers) > 1
    exc = sum(1 for v in known.values() if v)                # known places whose order is not the rule's: without several, a reader who always took the rule's order would pass
    if known and exc < 2:
        print(f"   NOTE  the known places hold {exc} whose order is not the rule's: this panel cannot tell a reader from one that always takes the rule's order (the adviser's note 73-joins)")
    for pid, k in sorted(key.items()):
        p = places[k["place"]]; picks = [order_of(pid, r.get(pid, ("?", 0, ""))[0]) for r in readers]; certs = [r.get(pid, ("?", 0, ""))[1] for r in readers]
        for i, (o, c) in enumerate(zip(picks, certs)):
            none = readers[i].get(pid, ("?", 0, ""))[0] == "N"     # the paper shows an order, and it is none of those printed: the list is to be looked at again
            cnt[(f"reader {i + 1}", "chose an order" if o is not None else "none of the orders offered is on the paper" if none else "the ink does not show it")] += 1
            if none:
                neither[pid].append(i + 1)
            if o is not None:
                cnt[(f"reader {i + 1}", "... the order of the list" if o == 0 else "... another order")] += 1
            if k["place"] in known and o is not None:
                right = p["orders"][o]["rulings"] == known[k["place"]]
                cnt[(f"reader {i + 1}", "known places: right" if right else "known places: wrong")] += 1
                if not right and c >= 80:
                    cnt[(f"reader {i + 1}", "known places: wrong at certainty 80 or more")] += 1
            elif k["place"] in known:
                cnt[(f"reader {i + 1}", "known places: not decided")] += 1
        if len(readers) > 1:
            same = len(set(picks)) == 1 and picks[0] is not None
            cnt[("readers", "the same order" if same else "one or more undecided" if None in picks else "different orders")] += 1
            if same and min(certs) >= a.min:
                cnt[("readers", f"the same order, both at {a.min} or more")] += 1
                if k["place"] in known:                         # a known place is not changed by the readers
                    cnt[("readers", "... a known place: " + ("the known order" if p["orders"][picks[0]]["rulings"] == known[k["place"]] else "against the known order"))] += 1
                elif not ok:
                    cnt[("readers", "... an open place, but a reader does not qualify: nothing follows")] += 1
                elif picks[0] != 0:
                    cnt[("readers", "... an open place, not the order of the list: a ruling")] += 1
                    if p.get("shares_a_line_with"):         # the adviser's note 73-joins, p. 41: a ruling here can undo a join asked about elsewhere
                        cnt[("readers", "... of these, at a place that shares a line with another place: look at both before using it")] += 1
                    rul += [(p["run"], src, r, pid) for src, r in sorted(p["orders"][picks[0]]["rulings"].items())]
                else:
                    cnt[("readers", "... an open place, the order of the list: settled as it is")] += 1
            elif k["place"] not in known:
                cnt[("readers", "open places left open (undecided, different, or below the certainty asked)")] += 1
    for k, v in sorted(cnt.items()):
        print(f"   {k[0]:9s} {k[1]}: {v}")
    if neither:
        print("   places where a reader finds none of the orders offered on the paper (the list there needs a second look): " + ", ".join(f"{pid} (reader {'+'.join(map(str, v))})" for pid, v in sorted(neither.items())))
    if a.rulings:
        with open(a.rulings, "w", encoding="utf-8") as f:
            for run, src, r, pid in rul:
                f.write(f"{run}\t{src}\t{r}\t{a.by}\tplace {pid} of the join packets; both readers the same order at {a.min} or more\n")
        print(f"   rulings written: {len(rul)} lines -> {a.rulings}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0]); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("places"); p.add_argument("run"); p.add_argument("dirs"); p.add_argument("--map", required=True); p.add_argument("--out", required=True)
    p.add_argument("--min", type=int, default=60); p.set_defaults(f=cmd_places)
    p = sub.add_parser("packets"); p.add_argument("places", nargs="+"); p.add_argument("--out", required=True); p.add_argument("--seed", type=int, required=True); p.set_defaults(f=cmd_packets)
    p = sub.add_parser("score"); p.add_argument("key"); p.add_argument("answers"); p.add_argument("--places", nargs="+", required=True); p.add_argument("--known")
    p.add_argument("--rulings"); p.add_argument("--min", type=int, default=70); p.add_argument("--by", default="reader stage H61")
    p.add_argument("--need", type=int, required=True, help="known places a reader must decide to qualify"); p.add_argument("--max-wrong", type=int, default=1)
    p.add_argument("--sure", type=int, default=80, help="a known place wrong at this certainty or more disqualifies"); p.set_defaults(f=cmd_score)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
