"""Length and thickness controls fixed after scoring the original lines."""

import trace141 as t
from score141 import run


def long_lines(thickness):
    return [t.kernel(rise, 45, thickness) for rise in (-12, -6, 0, 6, 12)]


if __name__ == "__main__":
    for width in [1, 3]:
        print("Thickness", width)
        run(long_lines(width))
