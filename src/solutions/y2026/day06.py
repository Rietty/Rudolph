import networkx as nx

from library.geometry import Point
from library.parse import lines_of, uints
from utils.decorators import benchmark

type Data = dict[int, list[int]]

TARGETS = {1: Point.of(47, 30), 2: Point.of(29, 59), 3: Point.of(56, 35)}
EXAMPLE_TARGETS = {1: Point.of(11, 20), 2: Point.of(10, 22), 3: Point.of(12, 20)}


TRANSFORMS = [
    lambda p: Point.of(p[0], p[1]),
    lambda p: Point.of(-p[1], p[0]),
    lambda p: Point.of(-p[0], -p[1]),
    lambda p: Point.of(p[1], -p[0]),
    lambda p: Point.of(p[0], -p[1]),
    lambda p: Point.of(p[1], p[0]),
    lambda p: Point.of(-p[0], p[1]),
    lambda p: Point.of(-p[1], -p[0]),
]


@benchmark
def part_a(data: Data) -> int:
    return nx.center(nx.Graph((a, b) for a, bs in data.items() for b in bs))[0]


@benchmark
def part_b(data: Data) -> str:
    g = nx.Graph((a, b) for a, bs in data.items() for b in bs)
    light, targets = (2026, TARGETS) if 2026 in g else (7, EXAMPLE_TARGETS)

    # 2 wires = 1 corner = unique location = origin point
    a, *rest = (n for n, k in g.degree if k == 2)
    dA = nx.single_source_shortest_path_length(g, a)
    b = min(rest, key=dA.__getitem__)
    dB = nx.single_source_shortest_path_length(g, b)

    # light # -> coordinates
    def local(n: int) -> Point:
        x = (dA[n] - dB[n] + dA[b]) // 2
        return Point.of(x, dA[n] - x)

    # shift + transform grid onto coordinates, check if lights match
    for f in TRANSFORMS:
        placed = {k: f(local(k)) for k in targets}
        shift = targets[1] - placed[1]
        if all(placed[k] + shift == t for k, t in targets.items()):
            x, y = f(local(light)) + shift
            return f"{int(x)},{int(y)}"

    return "Invalid Answer!"


@benchmark
def parse(data: str) -> Data:
    return {a: rest for a, *rest in lines_of(uints)(data)}


test_data_a = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""

test_data_b = test_data_a
