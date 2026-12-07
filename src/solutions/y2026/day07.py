from functools import cache
from typing import Literal

import networkx as nx
import numpy as np

from library.geometry import Point
from library.parse import ints, lines
from utils.decorators import benchmark

type Rule = (
    tuple[Literal["at"], int, int]
    | tuple[Literal["from"], str, int, int]
    | tuple[Literal["between"], str, str]
)
type Data = list[tuple[str, Rule]]


@benchmark
def part_a(data: Data) -> str:
    @cache
    def pos(n):
        match dict(data)[n]:
            case "at", x, y:
                return Point.of(x, y)
            case "from", s, x, y:
                return pos(s) + Point.of(x, y)
            case _, a, b:
                return (pos(a) + pos(b)) // 2

    return ",".join(map(str, pos("SHOVEL")))


@benchmark
def part_b(data: Data) -> str:
    g = nx.Graph()

    for n, r in data:
        g.add_edges_from((n, v) for v in r[1:] if isinstance(v, str))

    names = list(nx.node_connected_component(g, "X"))
    index = {n: i for i, n in enumerate(names)}
    rules = [(n, r) for n, r in data if n in index]

    A = np.zeros((len(rules), len(names)))
    b = np.zeros((len(rules), 2))

    for row, (n, rule) in enumerate(rules):
        match rule:
            case "at", x, y:
                A[row, index[n]], b[row] = 1, (x, y)
            case "from", s, x, y:
                A[row, index[n]], A[row, index[s]], b[row] = 1, -1, (x, y)
            case _, p, q:
                A[row, index[n]] = 2
                A[row, index[p]] -= 1
                A[row, index[q]] -= 1

    solution = np.linalg.lstsq(A, b, rcond=None)[0]
    return "{},{}".format(*np.rint(solution[index["X"]]).astype(int))


@benchmark
def parse(data: str) -> Data:
    def parse_rule(line: str) -> tuple[str, Rule]:
        match line.split():
            case [name, "is", "at", pos]:
                x, y = ints(pos)
                return name, ("at", x, y)
            case [name, "is", "between", a, "and", b]:
                return name, ("between", a, b)
            case [name, "is", offset, "from", src]:
                dx, dy = ints(offset)
                return name, ("from", src, dx, dy)
        raise ValueError

    return list(map(parse_rule, lines(data)))


test_data_a = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""

test_data_b = test_data_a
