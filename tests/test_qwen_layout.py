"""Synthetic prepared pages exercise the local reader without a model server."""

from io import BytesIO
import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import layout_pass
from qwen_layout import MAX_NUMBERED_BYTES, MAX_TOKENS, VIEWS, read_page, validate_answer


PAGE = 2
COUNTS = {0: 0, 3: 2, 8: 3, 10: 1}
NUMBERED = "PAGE 002\n\nrow 00 | (nothing read)\nrow 03 | 1:ein 2:¤\nrow 08 | 1:vor 2:und 3:nach\nrow 10 | 1:zu\n"
CHECK = TestCase()


def record(**fields):
    return dict({"page": PAGE, "page_number": "17", "rows": [], "marks": [],
                 "continues_at": None, "order": None, "remarks": ""}, **fields)


def evidence(row=3, **fields):
    return dict({"row": row, "sure": "sure", "seen": "crossing pen line"}, **fields)


def prepare(folder):
    pages = folder / "pages"
    pages.mkdir()
    (pages / "p002.txt").write_text(NUMBERED, encoding="utf-8")
    for (suffix, _), color in zip(VIEWS, (40, 100, 160, 220), strict=True):
        Image.new("L", (1824, 1728), color).save(pages / f"p002{suffix}.jpg")
    return pages


def test_request_uses_only_selected_prepared_views_and_indexed_reading():
    with TemporaryDirectory() as root:
        folder = Path(root)
        pages = prepare(folder)
        (pages / "p001.txt").write_text("INFORMATION FROM ANOTHER PAGE", encoding="utf-8")
        (folder / "INSTRUCTIONS.md").write_text("UNRELATED INSTRUCTIONS", encoding="utf-8")
        (folder / "answers").mkdir()
        (folder / "answers" / "p002.json").write_text("PRE-EXISTING ANSWER", encoding="utf-8")
        requests = []

        def ask(**request):
            requests.append(request)
            return record()

        assert read_page(folder, PAGE, ask) == record()
        assert len(requests) == 1
        request = requests[0]
        assert request["prompt"].endswith(NUMBERED)
        for value in ("INFORMATION FROM ANOTHER PAGE", "UNRELATED INSTRUCTIONS", "PRE-EXISTING ANSWER", root):
            assert value not in request["prompt"] + request["system"]
        assert request["max_tokens"] == MAX_TOKENS
        assert request["tag"].endswith("p002")
        properties = request["schema"]["properties"]
        assert properties["page"]["enum"] == [PAGE]
        findings = properties["rows"]["items"]["anyOf"]
        assert all(finding["properties"]["row"]["enum"] == list(COUNTS) for finding in findings)
        assert all({"struck", "role"} & set(finding["required"]) for finding in findings)

        assert len(request["images"]) == len(VIEWS)
        image_tokens = 0
        for data, (_, size), color in zip(request["images"], VIEWS, (40, 100, 160, 220), strict=True):
            with Image.open(BytesIO(data)) as image:
                assert image.format == "JPEG"
                assert 0 < image.width <= size[0] and 0 < image.height <= size[1]
                assert image.getpixel((0, 0)) == (color,) * 3
                image_tokens += math.ceil(image.width / 28) * math.ceil(image.height / 28)
        assert image_tokens < 6000
        assert (folder / "answers" / "p002.json").read_text(encoding="utf-8") == "PRE-EXISTING ANSWER"


def test_layout_record_preserves_all_supported_observations():
    answer = record(
        rows=[
            evidence(0, role="heading"),
            evidence(0, struck=[], sure="unsure"),
            evidence(3, role="insertion", words=[2], target={"row": 8, "after_word": 0}),
            evidence(3, struck=[1]),
            evidence(10, role="piece", target={"row": 8, "after_word": 3}),
            evidence(10, struck="all", sure="unsure"),
            evidence(10, role="insertion", continues=[3], target={"page": "23"}, sure="unsure"),
        ],
        marks=[evidence(8, after_word=3, from_page="19."), evidence(0, after_word=0)],
        continues_at={"page": "23"},
        order=[0, 10, 3, 8],
    )
    with TemporaryDirectory() as root:
        folder = Path(root)
        prepare(folder)
        assert read_page(folder, PAGE, lambda **_: answer) == answer
    lines = [{"line": row, "lm_text": text} for row, text in
             ((0, ""), (3, "ein ¤"), (8, "vor und nach"), (10, "zu"))]
    assert layout_pass.present(lines, [row for row in answer["rows"] if layout_pass.used(row)], True, True) == {
        0: "", 3: "", 8: "¤ vor und nach zu", 10: "",
    }


def test_rejects_unusable_addresses_and_ambiguous_evidence_shapes():
    invalid_findings = (
        evidence(4, struck="all"),
        evidence(False, struck="all"),
        evidence(struck=[3]),
        evidence(struck=[0]),
        evidence(struck=[1, 1]),
        evidence(struck=[2, 1]),
        evidence(struck=[True]),
        evidence(struck="partial"),
        evidence(struck="all", sure="likely"),
        evidence(struck="all", seen=" "),
        evidence(struck="all", replacement="word"),
        evidence(role="insertion"),
        evidence(role="piece", target={"page": "12"}),
        evidence(role="piece", target={"row": 8, "after_word": 4}),
        evidence(role="insertion", target={"row": 8, "after_word": True}),
        evidence(role="insertion", target={"row": 3, "after_word": 0}),
        evidence(role="insertion", target={"row": 0, "after_word": 1}),
        evidence(role="insertion", target={"row": 5, "after_word": 0}),
        evidence(role="insertion", target={"row": 8, "after_word": 0}, words=[]),
        evidence(role="insertion", target={"row": 8, "after_word": 0}, words=[3]),
        evidence(role="insertion", target={"page": "23"}, continues=[99]),
        evidence(role="insertion", target={"page": "23"}, continues=[3]),
        evidence(role="insertion", target={"page": "23"}, continues=[8, 8]),
        evidence(role="insertion", target={"row": 8, "after_word": 0}, continues=[8]),
        evidence(role="insertion", target={"page": "23"}, continues=[8], words=[1]),
        evidence(role="insertion", target={"page": "writer's page 23"}),
    )
    invalid_answers = [record(rows=[finding]) for finding in invalid_findings] + [
        record(page=True),
        record(page=1),
        record(page_number=17),
        record(order=[0, 3, 8]),
        record(order=[0, 3, 8, 10, 10]),
        record(order=[0, 3, 8, 11]),
        record(marks=[evidence(8, after_word=4)]),
        record(marks=[evidence(9, after_word=0)]),
        record(continues_at={"page": "23", "row": 0}),
        record(rows=None),
        {"page": PAGE, "rows": []},
    ]
    for answer in invalid_answers:
        with CHECK.subTest(answer=answer), CHECK.assertRaises(ValueError):
            validate_answer(answer, PAGE, COUNTS)


def test_rejects_conflicting_certain_moves_and_accepts_chained_moves():
    first = evidence(3, role="insertion", target={"row": 8, "after_word": 0})
    second = evidence(8, role="insertion", target={"row": 10, "after_word": 1})
    third = evidence(10, role="piece", target={"row": 3, "after_word": 1})
    answer = record(rows=[first, second])
    assert validate_answer(answer, PAGE, COUNTS) == answer
    with CHECK.assertRaisesRegex(ValueError, "cyclic moves"):
        validate_answer(record(rows=[first, second, third]), PAGE, COUNTS)
    with CHECK.assertRaisesRegex(ValueError, "overlapping moves"):
        validate_answer(record(rows=[first, dict(first, words=[1])]), PAGE, COUNTS)
    with CHECK.assertRaisesRegex(ValueError, "overlapping moves"):
        validate_answer(record(rows=[first, dict(second, continues=[3])]), PAGE, COUNTS)
    with CHECK.assertRaisesRegex(ValueError, "overlapping moves"):
        validate_answer(record(rows=[dict(first, words=[1, 2]), dict(first, words=[2])]), PAGE, COUNTS)
    answer = record(rows=[first, second, dict(third, sure="unsure")])
    assert validate_answer(answer, PAGE, COUNTS) == answer


def test_invalid_or_unprepared_inputs_are_rejected_before_inference():
    def ask(**_):
        raise AssertionError("unexpected inference request")

    with TemporaryDirectory() as root:
        folder = Path(root)
        pages = prepare(folder)
        reading = pages / "p002.txt"
        for text in (NUMBERED.replace("002", "003"), NUMBERED + "row 10 | 1:zu\n",
                     NUMBERED.replace("2:¤", "3:¤"), NUMBERED.replace("2:¤", "2:"),
                     " " * (MAX_NUMBERED_BYTES + 1)):
            reading.write_text(text, encoding="utf-8")
            with CHECK.assertRaises(ValueError):
                read_page(folder, PAGE, ask)

        reading.write_text(NUMBERED, encoding="utf-8")
        view = pages / "p002_plain.jpg"
        view.unlink()
        with CHECK.assertRaises(FileNotFoundError):
            read_page(folder, PAGE, ask)

        view.symlink_to(pages / "p002.jpg")
        with CHECK.assertRaisesRegex(ValueError, "prepared file"):
            read_page(folder, PAGE, ask)
