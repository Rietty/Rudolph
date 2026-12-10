from math import prod

import numpy as np
from scipy.optimize import linear_sum_assignment

from library.algorithms import astar
from library.constants import Cardinals
from library.grid import Grid, Pos
from utils.decorators import benchmark

type Data = list[Grid[str]]


@benchmark
def part_a(data: Data) -> int:
    def fewest(g: Grid[str]) -> int:
        robots, shelters = sorted(g.find_all("@")), sorted(g.find_all("S"))
        cost = np.array(
            [
                [d.get(s, 10**9) for s in shelters]
                for d in (g.distances(r, lambda v: v != "#") for r in robots)
            ]
        )
        rows, cols = linear_sum_assignment(cost)
        return int(cost[rows, cols].sum())

    return prod(map(fewest, data))


@benchmark
def part_b(data: Data) -> int:
    def fewest(g: Grid[str]) -> int:
        shelters = g.find_all("S")
        h: dict[Pos, int] = {}

        for s in shelters:
            for p, d in g.distances(s, lambda v: v != "#").items():
                h[p] = min(d, h.get(p, 10**9))

        step = {
            (r, c): [
                (r + dr, c + dc) if g.get(r + dr, c + dc, "#") != "#" else (r, c)
                for dr, dc in Cardinals
            ]
            for (r, c), v in g.cells()
            if v != "#"
        }

        return (
            astar(
                frozenset(g.find_all("@")),
                shelters.issuperset,
                lambda s: (
                    (t, 1)
                    for i in range(4)
                    if len(t := frozenset([step[p][i] for p in s])) == len(s)
                ),
                lambda s: max(map(h.__getitem__, s)),
            )
            or -1
        )

    return prod(map(fewest, data))


@benchmark
def parse(data: str) -> Data:
    return [Grid.from_string(block) for block in data.strip().split("\n\n")]


test_data_a = """###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################
"""

test_data_b = test_data_a
