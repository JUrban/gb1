"""Check Alice's live 8g fix on the same inputs as study 99, without its patch."""

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "99-same-ink"))
import replay99 as r  # noqa: E402


def run(work):
    r.run(work, "score")
    scored = r.load(work / "score.json")
    pub = r.publish(work)
    original = r.load(r.GAPS / "unread_marks_blind_h84.json")

    def rows(d):
        return {f"p{x['page']:03}_l{x['row']:02}": r.signature(x) for x in d["marks"]}

    actual, old = rows(pub), rows(original)
    if (
        len(actual) != 10
        or set(actual) != set(old)
        or pub["counting"] != original["counting"]
    ):
        raise ValueError("round mismatch")
    hits = {x["name"]: x for x in scored["asked"]}
    focus = hits[r.CASE]
    return dict(
        unchanged=sum(actual[k][:2] == old[k][:2] for k in old),
        changed_reasons=sorted(k for k in old if actual[k][2] != old[k][2]),
        control_scores_unchanged=scored["readers"]
        == r.load(r.ARCHIVE / "score.json")["readers"],
        different_sites=sorted(k for k, x in hits.items() if x["same_place"] is False),
        agree_on_letter=focus["readers_alike"],
        p067_l01=actual[r.CASE],
    )


def check():
    with tempfile.TemporaryDirectory(prefix="check100-") as tmp:
        root = Path(tmp).resolve()
        if root.is_relative_to(r.p.ROOT):
            raise ValueError("Set TMPDIR outside Git")
        work = r.stage(root)
        original = run(work)
        r.match_letter(work)
        challenge = run(work)
    point_counts = r.p.analyze()["counts"]
    if any(d["default"] != d["locator"] or d["missing"] for d in point_counts.values()):
        raise ValueError("changed point counts")
    return dict(archive=original, synthetic=challenge, point_pairs=point_counts)


if __name__ == "__main__":
    print(json.dumps(check(), sort_keys=True, indent=2))
