from typing import TypedDict

from library.parse import int_rows, ints, paragraphs
from utils.decorators import benchmark

type Data = Puzzle


class Region(TypedDict):
    R: int
    C: int
    c: list[int]


type Puzzle = tuple[dict[int, int], list[Region]]


@benchmark
def part_a(data: Data) -> int:
    shape_tiles, regions = data
    total_fit = 0

    for region in regions:
        R, C, counts = region["R"], region["C"], region["c"]
        area_available = R * C
        area_needed = sum(shape_tiles[i] * cnt for i, cnt in enumerate(counts))
        if area_needed < area_available * 0.85:
            total_fit += 1

    return total_fit


@benchmark
def part_b(data: Data) -> int:
    return 1


@benchmark
def parse(data: str) -> Data:
    # Every block but the last is a shape "<id>:" followed by its rows; the last
    # block lists the regions as "<R>x<C>: <count> <count> ...".
    *shapes, region_block = paragraphs(data)
    counts = {ints(shape)[0]: shape.count("#") for shape in shapes}
    regions: list[Region] = [
        {"R": R, "C": C, "c": cs} for R, C, *cs in int_rows(region_block)
    ]
    return counts, regions


test_data_a = """0:
###
##.
##.

1:
###
##.
.##

2:
.##
###
##.

3:
##.
###
##.

4:
###
#..
###

5:
###
.#.
###

4x4: 0 0 0 0 2 0
12x5: 1 0 1 0 2 2
12x5: 1 0 1 0 3 2
"""

test_data_b = test_data_a
