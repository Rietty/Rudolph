from library.parse import ints
from utils.decorators import benchmark

type Data = tuple[int, int]


def value(row: int, col: int) -> int:
    a = row + col - 2
    b = row + col - 1
    n = ((a * b) // 2) + col
    return (20151125 * pow(252533, n - 1, 33554393)) % 33554393


@benchmark
def part_a(data: Data) -> int:
    return value(data[0], data[1])


@benchmark
def part_b(data: Data) -> int:
    return 0


@benchmark
def parse(data: str) -> Data:
    row, col = ints(data)
    return row, col


test_data_a = """To continue, please consult the code grid in the manual.  Enter the code at row 5, column 5.
"""

test_data_b = test_data_a
