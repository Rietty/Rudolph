from collections.abc import Sequence
from itertools import pairwise, permutations

import networkx as nx

from library.parse import lines_of, pattern
from utils.decorators import benchmark

type Data = nx.DiGraph[str]


def route_length(data: nx.DiGraph[str], path: Sequence[str]) -> int:
    return sum(data[u][v]["weight"] for u, v in pairwise(path))


@benchmark
def part_a(data: Data) -> int:
    return min(route_length(data, p) for p in permutations(data.nodes))


@benchmark
def part_b(data: Data) -> int:
    return max(route_length(data, p) for p in permutations(data.nodes))


@benchmark
def parse(data: str) -> Data:
    graph: nx.DiGraph[str] = nx.DiGraph()
    routes = lines_of(pattern(r"(\w+) to (\w+) = (\d+)", str, str, int))(data)
    for src, dest, dist in routes:
        graph.add_edge(src, dest, weight=dist)
        graph.add_edge(dest, src, weight=dist)
    return graph


test_data_a = """London to Dublin = 464
London to Belfast = 518
Dublin to Belfast = 141
"""

test_data_b = test_data_a
