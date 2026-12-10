import ast

from library.parse import lines
from utils.decorators import benchmark

type Data = list[Pair]

type Pair = tuple[str, str]


@benchmark
def part_a(data: Data) -> int:
    return sum(len(raw) - len(s) for raw, s in data)


@benchmark
def part_b(data: Data) -> int:
    return sum(2 + raw.count('"') + raw.count("\\") for raw, _ in data)


@benchmark
def parse(data: str) -> Data:
    return [(line, ast.literal_eval(line)) for line in lines(data)]


test_data_a = """""
"abc"
"aaa\"aaa"
"\x27"
"""

test_data_b = test_data_a
