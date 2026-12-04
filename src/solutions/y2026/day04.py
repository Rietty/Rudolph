from itertools import count

from utils.decorators import benchmark


def period(code: str) -> int:
    return next(
        p for p in count(1) if all(len(set(code[i::p]) - {"?"}) < 2 for i in range(p))
    )


@benchmark
def part_a(data: list[str]) -> int:
    return sum(map(period, data))


@benchmark
def part_b(data: list[str]) -> int:
    return period("".join(data))


@benchmark
def parse(data: str) -> list[str]:
    return data.splitlines()


test_data_a = """rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???
"""

test_data_b = test_data_a
