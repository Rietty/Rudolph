from functools import reduce
from math import inf

from library.parse import lines
from utils.decorators import benchmark

type Instruction = tuple[str, int, tuple[str, int] | None]
type Data = list[Instruction]
type Interval = tuple[float, float]


def guard(condition: tuple[str, int] | None) -> tuple[Interval, list[Interval]]:
    match condition:
        case None:
            return (-inf, inf), []
        case ("<", limit):
            return (-inf, limit - 1), [(limit, inf)]
        case (">", limit):
            return (limit + 1, inf), [(-inf, limit)]
        case _:
            raise ValueError


def intersect(a: Interval, b: Interval) -> list[Interval]:
    lo, hi = max(a[0], b[0]), min(a[1], b[1])
    return [(lo, hi)] if lo <= hi else []


def invert(interval: Interval, op: str, x: int) -> Interval:
    lo, hi = interval
    return (lo - x, hi - x) if op == "add" else (x - hi, x - lo)


def merge(intervals: list[Interval]) -> list[Interval]:
    merged: list[Interval] = []
    for lo, hi in sorted(intervals):
        if merged and lo <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], hi))
        else:
            merged.append((lo, hi))
    return merged


def forward(acc: int, instruction: Instruction) -> int:
    op, x, condition = instruction
    (lo, hi), _ = guard(condition)
    if not lo <= acc <= hi:
        return acc
    return acc + x if op == "add" else x - acc


def backward(intervals: list[Interval], instruction: Instruction) -> list[Interval]:
    op, x, condition = instruction
    runs, skips = guard(condition)
    out: list[Interval] = []
    for interval in intervals:
        out += intersect(invert(interval, op, x), runs)
        for skip in skips:
            out += intersect(interval, skip)
    return merge(out)


@benchmark
def part_a(data: Data) -> int:
    return reduce(forward, data, 2026)


@benchmark
def part_b(data: Data) -> int:
    intervals = reduce(backward, reversed(data), [(2026, 2026)])
    return int(sum(hi - lo + 1 for lo, hi in intervals))


@benchmark
def parse(data: str) -> Data:
    instructions: Data = []
    for line in lines(data):
        match line.split():
            case ["acc", "=", "acc", "+", x, *rest]:
                op = "add"
            case ["acc", "=", x, "-", "acc", *rest]:
                op = "sub"
            case _:
                raise ValueError(f"Invalid line: {line!r}")
        match rest:
            case ["if", "acc", cmp, limit]:
                instructions.append((op, int(x), (cmp, int(limit))))
            case _:
                instructions.append((op, int(x), None))
    return instructions


test_data_a = """acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359
"""

test_data_b = test_data_a
