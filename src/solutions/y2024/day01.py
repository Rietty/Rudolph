from collections import Counter

from library.parse import columns
from utils.decorators import benchmark

type Data = list[list[int]]


@benchmark
def part_a(data: Data) -> int:
    left, right = sorted(data[0]), sorted(data[1])
    return sum(abs(a - b) for a, b in zip(left, right))


@benchmark
def part_b(data: Data) -> int:
    left, right = data
    c: Counter[int] = Counter(right)
    return sum(num * c[num] for num in left)


@benchmark
def parse(data: str) -> Data:
    # For each line, split it into 2 numbers, put first in list 1, second in list 2.
    # Return a list of the two lists.
    return [list(col) for col in columns()(data)]


test_data_a = """3   4
4   3
2   5
1   3
3   9
3   3
"""

test_data_b = test_data_a
