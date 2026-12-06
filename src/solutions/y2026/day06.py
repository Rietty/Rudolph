import networkx as nx
import numpy as np

from library.geometry import Point
from library.parse import lines_of, uints
from utils.decorators import benchmark

type Data = dict[int, list[int]]

TARGETS = {1: Point.of(47, 30), 2: Point.of(29, 59), 3: Point.of(56, 35)}
EXAMPLE_TARGETS = {1: Point.of(11, 20), 2: Point.of(10, 22), 3: Point.of(12, 20)}


@benchmark
def part_a(data: Data) -> int:
    return nx.center(nx.Graph((a, b) for a, bs in data.items() for b in bs))[0]


@benchmark
def part_b(data: Data) -> str:
    g = nx.Graph((a, b) for a, bs in data.items() for b in bs)
    light, t = (2026, TARGETS) if 2026 in g else (7, EXAMPLE_TARGETS)

    dists = [nx.single_source_shortest_path_length(g, c) for c, k in g.degree if k == 2]
    D = np.array([[d[k] for k in (1, 2, 3, light)] for d in dists])
    D -= D[:, :1]

    T = np.array([t[k] for k in (1, 2, 3)])
    c = np.linalg.lstsq(D[:, 1:3], D[:, 3], rcond=None)[0]
    x, y = np.rint(T[0] + c @ (T[1:] - T[0])).astype(int)

    return f"{x},{y}"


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
