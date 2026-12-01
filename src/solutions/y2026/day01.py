from collections import Counter
from heapq import nlargest, nsmallest
from math import prod

from utils.decorators import benchmark


@benchmark
def part_a(data: list[int]) -> int:
    return prod(n for n, _ in nlargest(3, Counter(data).items(), key=lambda kv: kv[1]))


@benchmark
def part_b(data: list[int]) -> int:
    return prod(n for n, _ in nsmallest(3, Counter(data).items(), key=lambda kv: kv[1]))


@benchmark
def parse(data: str) -> list[int]:
    return list(map(int, data.splitlines()))


test_data_a = """57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
"""

test_data_b = test_data_a
