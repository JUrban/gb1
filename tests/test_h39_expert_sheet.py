"""scripts/h39_expert_sheet.py: the bins, the draw and the counts of a human reader's answers (made-up items)."""
import os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "scripts")]
import h39_expert_sheet as HS  # noqa: E402


def test_bin_of_needs_two_opus_votes_of_one_mind_and_an_optical_side():
    assert HS.bin_of("chain", "chain", "chain") == "with the chain"
    assert HS.bin_of("draft", "draft", "draft") == "with the draft"
    assert HS.bin_of("chain", "chain", "draft") == "against each other"
    assert HS.bin_of("draft", "draft", "chain") == "against each other"
    assert HS.bin_of("chain", "draft", "chain") is None
    assert HS.bin_of("no side", "no side", "chain") is None
    assert HS.bin_of("chain", "chain", "no side") is None


def test_sample_takes_the_third_bin_from_both_sides_and_is_repeatable():
    bins = {"with the chain": [(f"c{i}", "chain") for i in range(20)], "with the draft": [(f"d{i}", "draft") for i in range(4)],
            "against each other": [(f"x{i}", "chain") for i in range(9)] + [(f"y{i}", "draft") for i in range(3)]}
    s = HS.sample(bins, 6, 1); t = HS.sample(bins, 6, 1)
    assert s == t and HS.sample(bins, 6, 2) != s
    by = {b: [i for i, bb in s if bb == b] for b in HS.BINS}
    assert len(by["with the chain"]) == 6 and len(by["with the draft"]) == 4 and len(by["against each other"]) == 6
    assert sum(i.startswith("y") for i in by["against each other"]) == 3      # all three of the short side, the rest from the other
    assert len(set(i for i, _ in s)) == len(s)


def test_score_counts_the_reader_against_each_witness_by_bin():
    rows = [dict(place="1", bin="with the chain", **{"draft side": "A"}, opus="chain", optical="chain"),
            dict(place="2", bin="against each other", **{"draft side": "B"}, opus="chain", optical="draft"),
            dict(place="3", bin="against each other", **{"draft side": "A"}, opus="draft", optical="chain"),
            dict(place="4", bin="with the draft", **{"draft side": "A"}, opus="draft", optical="draft")]
    c = HS.score(rows, {1: "B", 2: "B", 3: "neither"})
    assert c["with the chain: the reader with the Opus referees"] == 1 and c["with the chain: the reader with the optical reader"] == 1
    assert c["against each other: places"] == 2 and c["against each other: the reader chose a word"] == 1
    assert c["against each other: the reader with the optical reader"] == 1 and c["against each other: the reader with the Opus referees"] == 0
    assert c["against each other: the reader: neither word"] == 1 and c["with the draft: the reader: no answer"] == 1


def test_build_writes_a_sheet_without_bins_or_votes_and_a_key_beside_it(tmp_path=None):
    import tempfile
    d = tempfile.mkdtemp(); f = os.path.join(d, "o2"); os.makedirs(os.path.join(f, "items"))
    items = [f"i{n}" for n in range(1, 9)]
    with open(os.path.join(d, "key.tsv"), "w") as k:
        k.write("item\tpacket\tdraft side\tH39 answer\tH39 certainty\tkind of difference\n")
        for n, i in enumerate(items):
            k.write(f"{i}\td1\tA\t{'B' if n < 6 else 'A'}\t80\tsimilar spelling\n")        # six for the chain, two for the draft
    with open(os.path.join(f, "items.tsv"), "w") as t, open(os.path.join(f, "answers.tsv"), "w") as an:
        for n, i in enumerate(items):
            t.write(f"{i}\tword\tlinks{n}\trechts{n}\tdie zeile ⟦?⟧ hier\n"); an.write(f"{i}\t{'B' if n < 6 else 'A'}\t70\n")
            open(os.path.join(f, "items", f"{i}.png"), "wb").write(b"png")
    with open(os.path.join(d, "opt.tsv"), "w") as o:
        o.write("item\tvote\n")
        for n, i in enumerate(items):
            o.write(f"{i}\t{'A' if n in (0, 1, 6) else 'B'}\n")                       # against the referees at i1, i2 (chain) and i8 (draft)
    dest = os.path.join(d, "out")
    r = subprocess.run([sys.executable, "-B", os.path.join(ROOT, "scripts", "h39_expert_sheet.py"), "build", os.path.join(d, "key.tsv"), f, os.path.join(d, "opt.tsv"), dest,
                        "--per-bin", "2"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert "bin 'with the chain': 4 places" in r.stdout and "bin 'with the draft': 1 places" in r.stdout and "bin 'against each other': 3 places" in r.stdout
    page = open(os.path.join(dest, "sheet", "sheet.html"), encoding="utf-8").read()
    assert page.count("<h2>Place ") == 5 and not any(b in page for b in HS.BINS) and "draft" not in page and "chain" not in page and "optical" not in page.lower() and "opus" not in page.lower()
    assert "links" not in r.stdout and "rechts" not in r.stdout                        # counts only on the screen
    key = open(os.path.join(dest, "key_private.tsv")).read().splitlines()
    assert key[0].split("\t")[:3] == ["place", "item", "bin"] and len(key) == 6
    for l in key[1:]:
        c = l.split("\t"); assert (c[4] == c[5]) == (c[2] != "against each other")
    assert len(open(os.path.join(dest, "sheet", "answers.tsv")).read().splitlines()) == 5
    assert not os.path.exists(os.path.join(dest, "sheet", "key_private.tsv"))
    r2 = subprocess.run([sys.executable, "-B", os.path.join(ROOT, "scripts", "h39_expert_sheet.py"), "build", os.path.join(d, "key.tsv"), f, os.path.join(d, "opt.tsv"), dest], capture_output=True, text=True)
    assert r2.returncode != 0                                                          # an existing folder is refused
