import math
from collections import defaultdict
from functools import reduce

from library.parse import ints
from utils.decorators import benchmark

type Data = dict[int, int]


def count_digits(n: int) -> int:
    return math.floor(math.log(n, 10) + 1)


def split_number(n: int, d: int) -> tuple[int, int]:
    div = 10 ** (d // 2)
    right = n % div
    left = n // div
    return left, right


def apply_rules[T](data: dict[int, int]) -> defaultdict[int, int]:
    new_stones: defaultdict[int, int] = defaultdict(lambda: 0)

    for s, f in data.items():
        if s == 0:
            new_stones[1] += f
        elif (d := count_digits(s)) % 2 == 0:
            left, right = split_number(s, d)
            new_stones[left] += f
            new_stones[right] += f
        else:
            new_stones[s * 2024] += f

    return new_stones


@benchmark
def part_a(data: Data) -> int:
    data = reduce(lambda data, _: apply_rules(data), range(25), data)
    return sum(data.values())


@benchmark
def part_b(data: Data) -> int:
    data = reduce(lambda data, _: apply_rules(data), range(75), data)
    return sum(data.values())


@benchmark
def parse(data: str) -> Data:
    return dict.fromkeys(ints(data), 1)


test_data_a = """125 17"""

test_data_b = test_data_a
