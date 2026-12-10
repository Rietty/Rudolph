from ortools.sat.python import cp_model

from library.algorithms import propagate
from library.constants import Cardinals
from library.grid import Grid
from library.parse import char_grid
from utils.decorators import benchmark

type Data = Grid[str]

TILES = {
    "#": (0b0000, 0),
    "|": (0b0101, 2),
    "-": (0b1010, 3),
    "F": (0b0110, 5),
    "7": (0b1100, 7),
    "L": (0b0011, 11),
    "J": (0b1001, 13),
}


def connects(ch: str, i: int) -> int:
    return TILES[ch][0] >> i & 1


@benchmark
def part_a(data: Data) -> int:
    g = data.pad("#")
    domains = {p: set(TILES) - {"#"} if v == "." else {v} for p, v in g.cells()}

    def compatible(p, v, q, w):
        i = Cardinals.index((q[0] - p[0], q[1] - p[1]))
        return connects(v, i) == connects(w, (i + 2) % 4)

    propagate(domains, lambda p: g.get_neighbours(*p), compatible)

    return sum(
        TILES[next(iter(domains[p]))][1] * (p[0] + 1000 * (p[1] - 1))
        for p, v in g.cells()
        if len(domains[p]) == 1
    )


@benchmark(runs=1)
def part_b(data: Data) -> int:
    g = data.pad("#")
    open_ = [p for p, v in g.cells() if v != "#"]
    ids = {p: i for i, p in enumerate(open_)}

    model = cp_model.CpModel()
    arcs, edge = [], {}

    for p in open_:
        for i in (1, 2):
            q = g.get_neighbours(*p)[i]
            if q in ids:
                fwd, back = model.new_bool_var(""), model.new_bool_var("")
                arcs.extend(((ids[p], ids[q], fwd), (ids[q], ids[p], back)))
                edge[p, i] = edge[q, (i + 2) % 4] = fwd + back
                model.add(fwd + back <= 1)

    model.add_circuit(arcs)

    for p in open_:
        v = g[p[0]][p[1]]
        if v != ".":
            for i in range(4):
                if (p, i) in edge:
                    model.add(edge[p, i] == connects(v, i))

    solver = cp_model.CpSolver()
    if solver.solve(model) not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        raise ValueError("no single loop fits")

    masks = {mask: ch for ch, (mask, _) in TILES.items() if ch != "#"}
    score = 0

    for (r, c), v in data.cells():
        p = (r + 1, c + 1)
        if v == ".":
            bits = sum(
                solver.value(edge[p, i]) << i for i in range(4) if (p, i) in edge
            )
            v = masks[bits]

        score += TILES[v][1] * (r + 1 + 1000 * c)

    return score


@benchmark
def parse(data: str) -> Data:
    return char_grid(data)


test_data_a = """...#..
......
F...F.
L..7..
......
...#..
"""

test_data_b = test_data_a
