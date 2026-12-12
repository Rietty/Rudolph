from itertools import combinations

import networkx as nx

from library.constants import Cardinals
from library.graph import distances_between
from library.grid import Grid, Pos
from library.parse import char_grid, paragraphs
from utils.decorators import benchmark

type Room = tuple[Grid[str], Grid[str]]
type Data = dict[str, Room]
type Costs = dict[str, dict[tuple[Pos, Pos], int]]

East, West = (0, 1), (0, -1)
Sides = list(combinations(Cardinals, 2))
Cells: Costs = {".": dict.fromkeys(Sides, 0), "#": {}}


def crossings(grid: Grid[str], costs: Costs) -> dict[tuple[Pos, Pos], int]:
    h, w = grid.height, grid.width
    doors = {(dr, dc): (h - 1 + dr * h, w - 1 + dc * w) for dr, dc in Cardinals}
    graph: nx.Graph[Pos] = nx.Graph()
    graph.add_nodes_from(doors.values())
    graph.add_weighted_edges_from(
        ((2 * r + a[0], 2 * c + a[1]), (2 * r + b[0], 2 * c + b[1]), steps + 1)
        for (r, c), cell in grid.cells()
        for (a, b), steps in costs[cell].items()
    )
    dist = distances_between(graph, doors.values(), "weight")
    return {
        (a, b): int(dist[doors[a]][doors[b]]) - 1
        for a, b in Sides
        if doors[b] in dist[doors[a]]
    }


def expand(grids: dict[str, Grid[str]], costs: Costs) -> Costs:
    return {name: crossings(grid, costs) for name, grid in grids.items()}


def layered_costs(rooms: Data, layers: int) -> Costs:
    if layers < 1:
        raise ValueError
    costs = expand({name: walls for name, (_, walls) in rooms.items()}, Cells)
    tiles = {name: tiles for name, (tiles, _) in rooms.items()}
    for _ in range(layers - 1):
        costs = expand(tiles, costs)
    return costs


def left_to_right(rooms: Data, name: str, layers: int) -> int | None:
    return layered_costs(rooms, layers + 2)[name].get((East, West))


@benchmark
def part_a(data: Data) -> int | None:
    return left_to_right(data, "T", 8)


@benchmark
def part_b(data: Data) -> int:
    return 1


@benchmark
def parse(data: str) -> Data:
    rooms: Data = {}
    for block in data.strip().split("\n\n\n"):
        header, tiles, walls = paragraphs(block)
        rooms[header.split('"')[1]] = char_grid(tiles), char_grid(walls)
    return rooms


test_data_a = """Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##
"""

test_data_b = test_data_a
