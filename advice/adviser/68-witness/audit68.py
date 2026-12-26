"""Does consulting the upstream decoder arbitrate disagreements? Counts only."""

import json
import tarfile
from collections import Counter, defaultdict

from panel68 import ROOT, contests, load, singles, sites, strata, tokens, vote

SIDES = {"a", "b"}


def compare(key, final, first):
    """Separate both wrong, only one correct, absent and unresolved."""
    out = Counter(n=1)
    for name, v in [("key", key), ("ink", final), ("optical", first)]:
        out[name + "_" + v] += 1
    if first in SIDES and final in SIDES:
        prefix = "agree" if first == final else "oppose"
        out[prefix] += 1
        if key in SIDES:
            if prefix == "agree":
                out["agree_right" if first == key else "agree_wrong"] += 1
            else:
                out["optical_wins" if first == key else "ink_wins"] += 1
        elif key == "other":
            out[prefix + "_third"] += 1
        else:
            out[prefix + "_unresolved"] += 1
    if key in SIDES or key == "other":
        out["ref_located"] += 1
        for name, v in [("ink", final), ("optical", first)]:
            if v in SIDES:
                out[name + "_located"] += 1
                out[name + "_right"] += int(v == key)
    return out


def summarize(rows, refs):
    tally = defaultdict(Counter)
    by_page = defaultdict(Counter)
    panel = contests(rows)
    for r, s in panel:
        key = vote(s, refs[r.address])
        count = compare(key, vote(s, r.final), vote(s, r.first))
        by_page[r.page].update(count)
        for group in strata(r, s):
            tally[group].update(count)
    margins = [d["ink_wins"] - d["optical_wins"] for d in by_page.values()]
    total = sum(margins)
    return {
        "groups": tally,
        "concentration": {
            "pages": len(by_page),
            "ink_ahead": sum(n > 0 for n in margins),
            "optical_ahead": sum(n < 0 for n in margins),
            "tied": margins.count(0),
            "leave_one_page_margin": [total - max(margins), total - min(margins)],
        },
    }


def reverse(rows, refs):
    """A is the final word, B is the reference when different. No pairwise reranking."""
    out = defaultdict(lambda: defaultdict(Counter))
    for r in rows:
        for s in sites(r.final, refs[r.address], agreements=True):
            first = vote(s, r.first)
            text = vote(s, r.text)
            status = "same" if s.pair[0] == s.pair[1] else "different"
            measures = Counter(n=1)
            measures["optical_" + first] += 1
            if first == "a":
                measures["echo_" + text] += 1
            for g in strata(r, s):
                out[g][status].update(measures)
            if text in SIDES or text == "other":
                out["unchanged_since_text" if text == "a" else "changed_since_text"][
                    status
                ].update(measures)
    return out


def answers(rows):
    """Read only Opus image replies for development pages already in the archive panel."""
    out = {}
    with tarfile.open(ROOT / "reports/correct_a1_lmb_look_v1.tar.gz") as arc:
        for fold, page in sorted({(r.fold, r.page) for r in rows}):
            with arc.extractfile(f"look_v1_opus/f{fold}/p{page:03d}.json") as f:
                page_data = json.load(f)
            assert int(page_data["page"]) == page
            for key, reply in page_data["rows"].items():
                k = fold, page, int(key)
                assert k not in out
                out[k] = reply
    return out


def confirmed(r, reply):
    """Which final words are inside uniquely placed, intact, explicitly confirmed spans?"""
    assert tokens((reply.get("final") or "").strip()) == r.final
    fixed = singles(r.text, r.final)
    out = set()
    for chk in reply.get("checks", []):
        if chk["verdict"] != "confirmed":
            continue
        phrase = tokens(chk["word"])
        n = len(phrase)
        src = [k for k in range(len(r.text) - n + 1) if r.text[k : k + n] == phrase]
        if not n or len(src) != 1 or src[0] not in fixed:
            continue
        j = fixed[src[0]]
        if (
            all(fixed.get(src[0] + k) == j + k for k in range(n))
            and r.final[j : j + n] == phrase
        ):
            out.update(range(j, j + n))
    return out


def forward(rows, refs):
    """Exploratory. Lock agreement and the intermediate votes before looking at the key."""
    out = defaultdict(Counter)
    pages = defaultdict(set)
    replies = answers(rows)
    excluded = {
        (w["page"], w["line"])
        for w in json.loads((ROOT / "config/label_doubts.json").read_text())["words"]
    }
    for line in (ROOT / "annotations/typos.tsv").read_text().splitlines():
        if line and not line.startswith("#"):
            excluded.add(tuple(map(int, line.split("\t")[-1].split("."))))
    for r in rows:
        reply = replies.get(r.address)
        explicit = (
            confirmed(r, reply) if reply and reply.get("final", "").strip() else set()
        )
        for s in sites(r.final, r.first, agreements=True):
            if s.pair[0] != s.pair[1]:
                continue
            groups = ["decoded_final"]
            if vote(s, r.text) == "a":
                groups.append("also_text")
                if r.sonnet is not None:
                    groups.append("also_text_sonnet_available")
                    if vote(s, r.sonnet) == "a":
                        groups.append("all_four")
                        if (r.page, r.line) not in excluded:
                            groups.append("all_four_filtered")
                        if not reply or not reply.get("final", "").strip():
                            groups.append("all_four_no_reply")
                        elif s.i in explicit:
                            groups.append("all_four_confirmed")
                        else:
                            groups.append("all_four_rest")
            key = vote(s, refs[r.address])
            for name in groups:
                for g in [name] + ([name + "_anchored"] if s.anchored else []):
                    out[g]["n"] += 1
                    out[g]["key_" + key] += 1
                    if key == "other":
                        pages[g].add(r.page)
    for g in out:
        out[g]["pages_with_other"] = len(pages[g])
    return out


def analyze():
    rows, refs = load()
    return {
        "text_disputes": summarize(rows, refs),
        "final_vs_key": reverse(rows, refs),
        "forward": forward(rows, refs),
    }


if __name__ == "__main__":
    print(json.dumps(analyze(), indent=2, sort_keys=True))
