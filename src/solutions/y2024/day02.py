import itertools

from library.parse import int_table
from utils.decorators import benchmark

type Data = list[list[int]]


def is_safe(row: list[int]) -> bool:
    return bool(
        sorted(row) == row
        or sorted(row, reverse=True) == row
        and all(abs(a - b) <= 3 for a, b in itertools.pairwise(row))
        and all(abs(a - b) >= 1 for a, b in itertools.pairwise(row))
    )


@benchmark
def part_a(data: Data) -> int:
    return sum(is_safe(row) for row in data)


@benchmark
def part_b(data: Data) -> int:
    safe = 0
    for row in data:
        if is_safe(row):
            safe += 1
        else:
            for i in range(len(row)):
                if is_safe(row[:i] + row[i + 1 :]):
                    safe += 1
                    break

    return safe


@benchmark
def parse(data: str) -> Data:
    return int_table(data)


test_data_a = """7 6 4 2 1
1 2 7 8 9
9 7 6 2 1
1 3 2 4 5
8 6 4 4 1
1 3 6 7 9
"""

test_data_b = test_data_a
