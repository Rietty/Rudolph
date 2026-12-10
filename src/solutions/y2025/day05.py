from intervaltree import IntervalTree

from library.parse import int_lines, lines_of, pair, paragraphs
from utils.decorators import benchmark

type Data = tuple[Ranges, Ingredients]

type Ranges = IntervalTree
type Ingredients = list[int]


@benchmark
def part_a(data: Data) -> int:
    ranges, ingredients = data
    return sum(1 for i in ingredients if ranges.overlaps_point(i))


@benchmark
def part_b(data: Data) -> int:
    ranges, _ = data
    ranges.merge_overlaps(strict=False)
    return sum(iv.end - iv.begin for iv in ranges)


@benchmark
def parse(data: str) -> Data:
    r, i = paragraphs(data)

    ranges = IntervalTree()
    for begin, end in lines_of(pair("-", int, int))(r):
        ranges.addi(begin, end + 1)

    return ranges, int_lines(i)


test_data_a = """
3-5
10-14
16-20
12-18

1
5
8
11
17
32
"""

test_data_b = test_data_a
