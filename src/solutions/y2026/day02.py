from itertools import pairwise

from utils.decorators import benchmark


@benchmark
def part_a(data: str) -> int:
    p = {c: i for i, c in enumerate("roygbv")}  # map colours
    return sum((p[b] - p[a]) % 6 or 6 for a, b in pairwise("r" + data))


@benchmark
def part_b(data: str) -> int:
    s = "r" + "".join(
        sorted(data, key=lambda c: -"roygbv".index(c) % 6)
    )  # sort backwards for score prio (r=0, v=1, o=5)
    return sum(("roygbv".index(b) - "roygbv".index(a)) % 6 or 6 for a, b in pairwise(s))


@benchmark
def parse(data: str) -> str:
    return data.strip()


test_data_a = """roygbvroygbvroygbvroygbvroygbvroygbvroygbvroygbv
"""

test_data_b = test_data_a
