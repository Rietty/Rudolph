from collections import defaultdict
from collections.abc import Iterator
from math import prod

from library.constants import UintPattern
from library.grid import Grid, Pos
from library.parse import char_grid
from utils.decorators import benchmark

type Data = Grid[str]


def numbers(grid: Data) -> Iterator[tuple[int, set[Pos]]]:
    symbols = grid.find_all_if(lambda ch: ch != "." and not ch.isdigit())
    for r, row in enumerate(grid):
        for match in UintPattern.finditer("".join(row)):
            around = {
                pos
                for c in range(*match.span())
                for pos in grid.get_neighbours(r, c, diagonals=True)
            }
            yield int(match[0]), around & symbols


@benchmark
def part_a(data: Data) -> int:
    return sum(n for n, symbols in numbers(data) if symbols)


@benchmark
def part_b(data: Data) -> int:
    gears: defaultdict[Pos, list[int]] = defaultdict(list)
    for n, symbols in numbers(data):
        for r, c in symbols:
            if data[r][c] == "*":
                gears[r, c].append(n)
    return sum(prod(ns) for ns in gears.values() if len(ns) == 2)


@benchmark
def parse(data: str) -> Data:
    return char_grid(data)


test_data_a = """467..114..
...*......
..35..633.
......#...
617*......
.....+.58.
..592.....
......755.
...$.*....
.664.598..
"""

test_data_b = test_data_a
