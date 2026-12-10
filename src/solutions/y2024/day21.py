"""
+---+---+---+
| 7 | 8 | 9 |
+---+---+---+
| 4 | 5 | 6 |
+---+---+---+
| 1 | 2 | 3 |
+---+---+---+
    | 0 | A |
    +---+---+
"""

from library.parse import lines
from utils.decorators import benchmark

type Data = list[str]

numeric = dict(
    zip(
        "7894561230A",
        [
            [0, 0],
            [0, 1],
            [0, 2],
            [1, 0],
            [1, 1],
            [1, 2],
            [2, 0],
            [2, 1],
            [2, 2],
            [3, 1],
            [3, 2],
        ],
    )
)
directions = dict(zip("^A<v>", [[0, 1], [0, 2], [1, 0], [1, 1], [1, 2]]))
keypads = {**numeric, **directions}


@benchmark
def part_a(data: Data) -> int:
    return 0


@benchmark
def part_b(data: Data) -> int:
    return 0


@benchmark
def parse(data: str) -> Data:
    return lines(data)


test_data_a = """029A
980A
179A
456A
379A
"""

test_data_b = test_data_a
