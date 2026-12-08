from functools import partial
from math import isqrt

from library.parse import lines
from utils.decorators import benchmark

type Data = tuple[str, int, int]


def char_at(s: str, i: int) -> str:
    while i >= (L := len(s)):  # looping reduction
        k = i - L  # calc shift
        n = (isqrt(8 * k + 1) + 1) // 2  # step number
        i = (n + 4) * (n - 1) // 2 - k  # letter to copy
    return s[i]


def get_password(data: Data, offset: int = 0) -> str:
    seed, start, length = data
    return "".join(
        map(partial(char_at, seed), range(start + offset, start + offset + length))
    )


@benchmark
def part_a(data: Data) -> str:
    return get_password(data)


@benchmark
def part_b(data: Data) -> str:
    return get_password(data, 100000000000000)


@benchmark
def parse(data: str) -> Data:
    seed, start, length = (line.split(": ")[1] for line in lines(data))
    return seed, int(start) - 1, int(length)


test_data_a = """Seed: abcde
Password start: 60
Password length: 8
"""

test_data_b = test_data_a
