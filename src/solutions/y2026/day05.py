from collections.abc import Callable

from utils.decorators import benchmark

type Op = Callable[[int], int]


def parse_button(token: str) -> Op:
    if "->" in token:
        old, new = token.split("->")
        return lambda n: int(str(n).replace(old, new))
    return {
        "o": lambda n: int(f"{n:o}"),
        "b": lambda n: n // 10,
        "*": lambda n: n * int(token[1:]),
        "/": lambda n: n // int(token[1:]),
    }.get(token[0], lambda n: int(f"{n}{token}"))


@benchmark
def part_a(data: list[Op]) -> int:
    s = {0}
    for _ in range(3):
        s |= {o(n) for n in s for o in data}
    return sum(s)


@benchmark
def part_b(data: list[Op]) -> int:
    s = {0}
    while (t := s | {m for n in s for o in data if (m := o(n)) < 10_000}) != s:
        s = t
    return sum(s)


@benchmark
def parse(data: str) -> list[Op]:
    return [parse_button(t.strip("[]")) for t in data.split()]


test_data_a = """[9] [*9] [/2] [1->9] [oct] [bksp]
"""

test_data_b = test_data_a
