from library.parse import int_rows
from utils.decorators import benchmark

type Data = list[Present]

type Present = tuple[int, int, int]


@benchmark
def part_a(data: Data) -> int:
    return sum(
        6
        + 2 * (length * width + length * height + width * height)
        + min(length * width, length * height, width * height)
        for length, width, height in data
    )


@benchmark
def part_b(data: Data) -> int:
    return sum(
        (length * width * height)
        + 2 * min(length + width, length + height, width + height)
        for length, width, height in data
    )


@benchmark
def parse(data: str) -> Data:
    return [(length, width, height) for length, width, height in int_rows(data)]


test_data_a = """2x3x4
1x1x10
"""

test_data_b = test_data_a
