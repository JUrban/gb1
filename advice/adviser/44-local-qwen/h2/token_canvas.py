"""Plan an aspect-preserving canvas for a Qwen-VL still image using dimensions only."""

from argparse import ArgumentParser
from dataclasses import asdict, dataclass
from fractions import Fraction
import json


@dataclass(frozen=True)
class Canvas:
    tokens: int
    width: int
    height: int
    content_width: int
    content_height: int
    left: int
    top: int


def plan(width, height, tokens, tolerance_percent=5, *, stride=32, minimum=8, maximum=2116):
    """Maximize coverage of the original aspect ratio within the specified token tolerance."""
    if min(width, height, stride, minimum) <= 0 or not minimum <= tokens <= maximum:
        raise ValueError("Positive dimensions and a target within the effective token bounds are required")
    if not 0 <= tolerance_percent < 100:
        raise ValueError("Tolerance must be in [0, 100)")

    low = max(minimum, (tokens * (100 - tolerance_percent) + 99) // 100)
    high = min(maximum, tokens * (100 + tolerance_percent) // 100)

    # Fraction of the canvas occupied by the content before integer pixel rounding.
    def score(shape):
        columns, rows = shape
        a, b = columns * height, rows * width
        return Fraction(min(a, b), max(a, b)), -abs(columns * rows - tokens)

    candidates = ((columns, rows) for rows in range(1, high + 1)
                  for columns in range((low + rows - 1) // rows, high // rows + 1))
    columns, rows = max(candidates, key=score)
    canvas_width, canvas_height = columns * stride, rows * stride
    scale = min(Fraction(canvas_width, width), Fraction(canvas_height, height))
    content_width = max(1, round(width * scale))
    content_height = max(1, round(height * scale))
    return Canvas(columns * rows, canvas_width, canvas_height, content_width, content_height,
                  (canvas_width - content_width) // 2, (canvas_height - content_height) // 2)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("width", type=int)
    parser.add_argument("height", type=int)
    parser.add_argument("tokens", type=int)
    parser.add_argument("--tolerance-percent", type=int, default=5, help="use 0 for an exact token count")
    parser.add_argument("--stride", type=int, default=32)
    parser.add_argument("--minimum", type=int, default=8, help="effective minimum, rounded up to whole tokens")
    parser.add_argument("--maximum", type=int, default=2116, help="effective maximum, rounded down to whole tokens")
    args = parser.parse_args()
    try:
        result = plan(**vars(args))
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(asdict(result)))


if __name__ == "__main__":
    main()
