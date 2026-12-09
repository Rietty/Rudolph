from collections import deque

from ortools.sat.python import cp_model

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


def complete(board: Grid[str]) -> Grid[str]:
    g = board.pad("#")
    open_ = [p for p, v in g.cells() if v != "#"]
    ids = {p: i for i, p in enumerate(open_)}

    model = cp_model.CpModel()
    arcs = []
    edge = {}
    for p in open_:
        nbrs = g.get_neighbours(*p)
        for i in (1, 2):
            q = nbrs[i]
            if q in ids:
                fwd, back = model.new_bool_var(""), model.new_bool_var("")
                arcs += [(ids[p], ids[q], fwd), (ids[q], ids[p], back)]
                edge[p, i] = edge[q, (i + 2) % 4] = fwd + back
                model.add(fwd + back <= 1)
    model.add_circuit(arcs)

    for p in open_:
        if (v := g[p[0]][p[1]]) != ".":
            for i in range(4):
                if (p, i) in edge:
                    model.add(edge[p, i] == connects(v, i))

    solver = cp_model.CpSolver()
    if solver.solve(model) not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        raise ValueError("no single loop fits")

    done = g.copy()
    for p in open_:
        if g[p[0]][p[1]] == ".":
            bits = sum(
                solver.value(edge[p, i]) << i for i in range(4) if (p, i) in edge
            )
            done[p[0]][p[1]] = {TILES[c][0]: c for c in (set(TILES) - {"#"})}[bits]
    return done.crop(1, 1, done.height - 1, done.width - 1)


@benchmark(runs=1)
def part_a(data: Data) -> int:
    g = data.pad("#")
    candidates = {p: (set(TILES) - {"#"}).copy() for p in g.find_all(".")}

    def options(p: tuple[int, int]) -> set[str]:
        return candidates[p] if p in candidates else {g[p[0]][p[1]]}

    def fits(ch: str, p: tuple[int, int]) -> bool:
        return all(
            connects(ch, i) in {connects(o, (i + 2) % 4) for o in options(q)}
            for i, q in enumerate(g.get_neighbours(*p))
        )

    queue = deque(candidates)
    while queue:
        p = queue.popleft()
        keep = {ch for ch in candidates[p] if fits(ch, p)}
        if keep != candidates[p]:
            candidates[p] = keep
            queue.extend(q for q in g.get_neighbours(*p) if q in candidates)

    done = {p: ch for p, s in candidates.items() if len(s) == 1 for ch in s}
    return sum(
        TILES.get(done.get(p, v), (0, 0))[1] * (p[0] + 1000 * (p[1] - 1))
        for p, v in g.cells()
    )


@benchmark(runs=1)
def part_b(data: Data) -> int:
    return sum(TILES[v][1] * (1 + r + 1000 * c) for (r, c), v in complete(data).cells())


@benchmark(runs=1)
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
