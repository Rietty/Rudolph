from library.grid import Grid
from utils.decorators import benchmark


@benchmark
def part_a(data: Grid[str]) -> int:
    trees = data.find_all("#")
    return sum(
        {(r, c + s), (r + s, c), (r + s, c + s)} <= trees
        for r, c in trees
        for s in range(1, min(data.width, data.height))
    )


@benchmark
def part_b(data: Grid[str]) -> int:
    trees = data.find_all("#")
    return (
        sum(
            # figure out remaining corners (2 left)
            (r1 - dc, c1 + dr) in trees and (r2 - dc, c2 + dr) in trees
            # edge of trees
            for (r1, c1) in trees
            for (r2, c2) in trees
            if (dr := r2 - r1, dc := c2 - c1) and (dr, dc) != (0, 0)  # get edge vector
        )
        // 4  # each square found 4 times once per tree
    )


@benchmark
def parse(data: str) -> Grid[str]:
    return Grid([list(line) for line in data.splitlines()])


test_data_a = """#...#
.....
.....
.....
#...#
"""

test_data_b = test_data_a
