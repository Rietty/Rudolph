# Graph helper library for common graph operations used in problems.
from collections.abc import Callable, Hashable, Iterable
from math import inf
from typing import cast

import networkx as nx

from library.grid import Grid


def graph_from_grid[T](
    grid: Grid[T],
    directed: bool = False,
    allowed: list[T] | None = None,
    blocked: list[T] | None = None,
    function: Callable[[T, T], bool] | None = None,
) -> nx.Graph[tuple[int, int]] | nx.DiGraph[tuple[int, int]]:
    """Build a graph whose nodes are grid cells and whose edges join orthogonal neighbours.

    A cell becomes a node if it is not in blocked and, when allowed is given, is in allowed.
    Neighbouring nodes are joined if function is None or function(from_value, to_value)
    is True. For undirected graphs an edge exists if the function passes in either direction.
    Cell values must be hashable.

    Args:
        grid (Grid[T]): Grid to build the graph from.
        directed (bool, optional): Build a DiGraph instead of a Graph. Defaults to False.
        allowed (list[T] | None, optional): If given, only these values become nodes.
        blocked (list[T] | None, optional): Values that never become nodes.
        function (Callable[[T, T], bool] | None, optional): Edge condition on (from, to) values.

    Returns:
        nx.Graph | nx.DiGraph: Graph keyed by (row, column) coordinates.
    """
    rows = grid.grid
    height, width = grid.height, grid.width
    # Precompute which cells become nodes, picking the cheapest test for the given filters.
    allowed_set = None if allowed is None else frozenset(allowed)
    blocked_set = frozenset(blocked or ())

    if allowed_set is None:
        if blocked_set:
            ok = [[v not in blocked_set for v in row] for row in rows]
        else:
            ok = [[True] * width for _ in range(height)]
    elif blocked_set:
        ok = [[v in allowed_set and v not in blocked_set for v in row] for row in rows]
    else:
        ok = [[v in allowed_set for v in row] for row in rows]

    graph: nx.Graph[tuple[int, int]] | nx.DiGraph[tuple[int, int]] = (
        nx.DiGraph() if directed else nx.Graph()
    )
    graph.add_nodes_from(
        (r, c) for r in range(height) for c in range(width) if ok[r][c]
    )

    edges: list[tuple[tuple[int, int], tuple[int, int]]] = []

    def link(here: tuple[int, int], there: tuple[int, int], a: T, b: T) -> None:
        """Record the edge(s) between two adjacent nodes.

        Args:
            here (tuple[int, int]): First cell.
            there (tuple[int, int]): Neighbouring cell.
            a (T): Value at here.
            b (T): Value at there.
        """
        if function is None:
            edges.append((here, there))
            if directed:
                edges.append((there, here))
        elif directed:
            if function(a, b):
                edges.append((here, there))
            if function(b, a):
                edges.append((there, here))
        elif function(a, b) or function(b, a):
            edges.append((here, there))

    last_row = height - 1
    last_col = width - 1

    # Only look right and down, so every adjacent pair is visited exactly once.
    for r in range(height):
        row = rows[r]
        ok_row = ok[r]
        has_below = r < last_row
        # On the last row these alias the current row but are never read.
        below = rows[r + 1 if has_below else r]
        ok_below = ok[r + 1 if has_below else r]

        for c in range(width):
            if not ok_row[c]:
                continue
            if c < last_col and ok_row[c + 1]:
                link((r, c), (r, c + 1), row[c], row[c + 1])
            if has_below and ok_below[c]:
                link((r, c), (r + 1, c), row[c], below[c])

    graph.add_edges_from(edges)
    return graph


def weighted_graph_from_grid[T](
    grid: Grid[T],
    cost: Callable[[T], float | None],
) -> nx.DiGraph[tuple[int, int]]:
    """Build a directed graph where stepping onto a cell costs that cell's value.

    The weight of every edge u -> v is cost(value at v), so the start cell is free.
    Cells for which cost returns None are impassable and are left out.

    Args:
        grid (Grid[T]): Grid to build the graph from.
        cost (Callable[[T], float | None]): Cost of entering a cell, or None if blocked.

    Returns:
        nx.DiGraph: Graph keyed by (row, column) with a "weight" on every edge.
    """
    height, width = grid.height, grid.width
    costs = [[cost(v) for v in row] for row in grid.grid]

    graph: nx.DiGraph[tuple[int, int]] = nx.DiGraph()
    graph.add_nodes_from(
        (r, c) for r in range(height) for c in range(width) if costs[r][c] is not None
    )

    edges: list[tuple[tuple[int, int], tuple[int, int], float]] = []
    # Each adjacent pair gets both directions, each weighted by its destination cell.
    for r in range(height):
        row = costs[r]
        for c in range(width):
            here = row[c]
            if here is None:
                continue
            if c + 1 < width and (there := row[c + 1]) is not None:
                edges.append(((r, c), (r, c + 1), there))
                edges.append(((r, c + 1), (r, c), here))
            if r + 1 < height and (there := costs[r + 1][c]) is not None:
                edges.append(((r, c), (r + 1, c), there))
                edges.append(((r + 1, c), (r, c), here))

    graph.add_weighted_edges_from(edges)
    return graph


def count_paths_dag[N: Hashable](graph: nx.DiGraph[N], source: N, target: N) -> int:
    """Count the distinct paths from source to target in a directed acyclic graph.

    Args:
        graph (nx.DiGraph[N]): A DAG.
        source (N): Start node.
        target (N): End node.

    Returns:
        int: Number of distinct paths, 0 if none.

    Raises:
        nx.NetworkXUnfeasible: If the graph contains a cycle.
    """
    # Push path counts forward in topological order so each node is final when read.
    ways: dict[N, int] = {source: 1}
    for node in nx.topological_sort(graph):
        n = ways.get(node, 0)
        if n:
            for succ in graph.successors(node):
                ways[succ] = ways.get(succ, 0) + n
    return ways.get(target, 0)


def compress_graph[N: Hashable](
    graph: nx.Graph[N],
    keep: Iterable[N] = (),
    combine: Callable[[float, float], float] = min,
    weight: str = "weight",
) -> nx.Graph[N]:
    """Collapse corridors of degree-2 nodes into single weighted edges.

    Nodes with degree other than 2, plus any in keep, survive. Each chain between two
    survivors becomes one edge whose weight is the sum of the chain's edge weights
    (missing weights count as 1). Parallel chains are merged with combine, which should
    be idempotent such as min or max. Works on undirected graphs without self-loops.

    Args:
        graph (nx.Graph[N]): Graph to compress.
        keep (Iterable[N], optional): Nodes that must survive, such as start and end.
        combine (Callable[[float, float], float], optional): How to merge parallel chains. Defaults to min.
        weight (str, optional): Edge attribute holding the weight. Defaults to "weight".

    Returns:
        nx.Graph[N]: The compressed graph.
    """
    keep_set = set(keep)
    survivors = {n for n in graph if graph.degree(n) != 2 or n in keep_set}

    out: nx.Graph[N] = nx.Graph()
    out.add_nodes_from(survivors)

    for u in survivors:
        # Walk every corridor leaving a survivor until it reaches the next survivor.
        for v in graph[u]:
            prev, cur = u, v
            dist = graph[u][v].get(weight, 1)
            while cur not in survivors:
                a, b = graph[cur]
                nxt = b if a == prev else a
                dist += graph[cur][nxt].get(weight, 1)
                prev, cur = cur, nxt
            if cur == u:
                continue  # A loop back to the start is useless for paths.
            if out.has_edge(u, cur):
                dist = combine(out[u][cur][weight], dist)
            out.add_edge(u, cur, **{weight: dist})

    return out


def longest_simple_path[N: Hashable](
    graph: nx.Graph[N] | nx.DiGraph[N],
    source: N,
    target: N,
    weight: str = "weight",
) -> float | None:
    """Length of the longest path from source to target that never revisits a node.

    This is NP-hard in general, so the search is exponential in the number of nodes.
    Use compress_graph first on maze-like graphs.

    Args:
        graph (nx.Graph[N] | nx.DiGraph[N]): Graph to search.
        source (N): Start node.
        target (N): End node.
        weight (str, optional): Edge attribute holding the weight, missing counts as 1.

    Returns:
        float | None: Total weight of the longest path, or None if target is unreachable.
    """
    # Number the nodes so the visited set can be a single integer bitmask.
    index = {n: i for i, n in enumerate(graph)}
    adj = [[(index[v], d.get(weight, 1)) for v, d in graph[u].items()] for u in graph]
    goal = index[target]
    best: float = -1

    def dfs(u: int, seen: int, dist: float) -> None:
        """Try every unvisited neighbour of a node, recording the best distance at the goal.

        Args:
            u (int): Index of the current node.
            seen (int): Bitmask of visited node indices.
            dist (float): Length of the path so far.
        """
        nonlocal best
        if u == goal:
            best = max(best, dist)
            return
        for v, w in adj[u]:
            bit = 1 << v
            if not seen & bit:
                dfs(v, seen | bit, dist + w)

    start = index[source]
    dfs(start, 1 << start, 0)
    return best if best >= 0 else None


def distances_between[N: Hashable](
    graph: nx.Graph[N] | nx.DiGraph[N],
    nodes: Iterable[N],
    weight: str | None = None,
) -> dict[N, dict[N, float]]:
    """Shortest distances between every pair of a chosen set of nodes.

    Args:
        graph (nx.Graph[N] | nx.DiGraph[N]): Graph to measure on.
        nodes (Iterable[N]): Nodes of interest.
        weight (str | None, optional): Edge attribute to use. Defaults to None, meaning hop count.

    Returns:
        dict[N, dict[N, float]]: dist[a][b] for every reachable pair among nodes.
    """
    chosen = list(nodes)
    wanted = set(chosen)
    result: dict[N, dict[N, float]] = {}
    for src in chosen:
        if weight is None:
            lengths = cast(
                dict[N, float], nx.single_source_shortest_path_length(graph, src)
            )
        else:
            lengths = cast(
                dict[N, float],
                nx.single_source_dijkstra_path_length(graph, src, weight=weight),
            )
        result[src] = {t: d for t, d in lengths.items() if t in wanted}
    return result


def shortest_tour[N: Hashable](
    dist: dict[N, dict[N, float]],
    start: N,
    return_to_start: bool = False,
) -> tuple[float, list[N]] | None:
    """Cheapest route from start that visits every node in dist exactly once (Held-Karp).

    Runs in O(2^k * k^2) for k nodes, so keep k to roughly 20 or fewer.

    Args:
        dist (dict[N, dict[N, float]]): Pairwise distances, such as from distances_between.
        start (N): Node to begin at.
        return_to_start (bool, optional): Also travel back to start at the end. Defaults to False.

    Returns:
        tuple[float, list[N]] | None: Total cost and the visiting order, or None if impossible.
    """
    others = [n for n in dist if n != start]
    k = len(others)
    if k == 0:
        return 0, [start]

    # best[mask][j]: cheapest cost to visit exactly the nodes in mask, ending at others[j].
    full = (1 << k) - 1
    best = [[inf] * k for _ in range(1 << k)]
    parent = [[-1] * k for _ in range(1 << k)]
    for j in range(k):
        best[1 << j][j] = dist[start].get(others[j], inf)

    for mask in range(1, 1 << k):
        row = best[mask]
        for j in range(k):
            cur = row[j]
            if cur == inf:
                continue
            from_j = dist[others[j]]
            for nxt in range(k):
                if mask >> nxt & 1:
                    continue
                new_mask = mask | 1 << nxt
                cost = cur + from_j.get(others[nxt], inf)
                if cost < best[new_mask][nxt]:
                    best[new_mask][nxt] = cost
                    parent[new_mask][nxt] = j

    finish = [
        best[full][j] + (dist[others[j]].get(start, inf) if return_to_start else 0)
        for j in range(k)
    ]
    j = min(range(k), key=finish.__getitem__)
    total = finish[j]
    if total == inf:
        return None

    # Rebuild the visiting order by following parent pointers back from the best end.
    order: list[N] = []
    mask = full
    while j != -1:
        order.append(others[j])
        previous = parent[mask][j]
        mask ^= 1 << j
        j = previous
    order.reverse()

    route = [start, *order]
    if return_to_start:
        route.append(start)
    return total, route
