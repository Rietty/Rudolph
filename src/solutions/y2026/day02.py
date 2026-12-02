from itertools import pairwise

from utils.decorators import benchmark


@benchmark
def part_a(data: str) -> int:
    p = {c: i for i, c in enumerate("roygbv")}  # map colours
    return sum((p[b] - p[a]) % 6 or 6 for a, b in pairwise("r" + data))


@benchmark
def part_b(data: str) -> int:
    t = {c: -"roygbv".index(c) % 6 for c in "roygbv"}
    return 6 * len(data) - max((t[c] for c in set(data)), default=0)


@benchmark
def parse(data: str) -> str:
    return data.strip()


test_data_a = """roygbvroygbvroygbvroygbvroygbvroygbvroygbvroygbv
"""

test_data_b = test_data_a
