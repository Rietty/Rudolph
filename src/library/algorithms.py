# General-purpose search, simulation and solving algorithms over arbitrary state.
from collections.abc import Callable, Hashable, Iterable, Iterator, Sequence
from heapq import heappop, heappush
from itertools import accumulate, count, product, repeat
from math import inf

import numpy as np


def propagate[N: Hashable, V](
    domains: dict[N, set[V]],
    neighbours: Callable[[N], Iterable[N]],
    compatible: Callable[[N, V, N, V], bool],
) -> dict[N, set[V]]:
    """Remove values that no neighbouring value supports, until nothing changes.

    Args:
        domains (dict[N, set[V]]): Possible values for every node. Modified in place.
        neighbours (Callable[[N], Iterable[N]]): Nodes adjacent to a node. Nodes not in domains are ignored.
        compatible (Callable[[N, V, N, V], bool]): Whether value v at node p can sit next to value w at node q.

    Returns:
        dict[N, set[V]]: The same domains, narrowed. A node left with one value is deduced.
    """
    # Worklist of nodes to re-check; a node is re-queued whenever a neighbour shrinks.
    todo = set(domains)
    while todo:
        p = todo.pop()
        near = [q for q in neighbours(p) if q in domains]
        keep = {
            v
            for v in domains[p]
            if all(any(compatible(p, v, q, w) for w in domains[q]) for q in near)
        }
        if keep != domains[p]:
            domains[p] = keep
            todo.update(near)
    return domains


def iterate[S: Hashable](step: Callable[[S], S], state: S, n: int) -> S:
    """Apply step to state n times, skipping ahead once a state repeats.

    Args:
        step (Callable[[S], S]): Deterministic transition function.
        state (S): Starting state, must be hashable.
        n (int): Number of steps, which may be astronomically large.

    Returns:
        S: The state after n steps.
    """
    # seen maps each state to the step it first appeared at, in insertion order.
    seen: dict[S, int] = {}
    s = state
    for i, s in enumerate(
        accumulate(repeat(None, n), lambda s, _: step(s), initial=state)
    ):
        if (start := seen.setdefault(s, i)) != i:
            # Cycle of length i - start found: jump to the equivalent step inside it.
            return [*seen][start + (n - start) % (i - start)]
    return s


def linsolve[K: Hashable](
    equations: Iterable[tuple[dict[K, float], float | Sequence[float]]],
) -> dict[K, np.ndarray]:
    """Solve a system of linear equations in named unknowns.

    Args:
        equations (Iterable[tuple[dict[K, float], float | Sequence[float]]]): Each equation as
            ({name: coefficient}, right-hand side). The right-hand side can be a number or an
            (x, y) pair, in which case every coordinate is solved at once.

    Returns:
        dict[K, np.ndarray]: Value of every unknown. Round with np.rint when the answer is integral.
    """
    coeffs, rhs = zip(*equations)
    names = list(
        dict.fromkeys(k for c in coeffs for k in c)
    )  # Unknowns, first-seen order.
    A = np.array([[c.get(k, 0) for k in names] for c in coeffs], dtype=float)
    # Least squares also copes with over-determined but consistent systems.
    x = np.linalg.lstsq(A, np.array(rhs, dtype=float), rcond=None)[0]
    return dict(zip(names, x))


def orientations(points: Iterable[tuple[int, int]]) -> Iterator[list[tuple[int, int]]]:
    """Yield the 8 rotations and reflections of a set of 2D points.

    Args:
        points (Iterable[tuple[int, int]]): Points to transform about the origin.

    Returns:
        Iterator[list[tuple[int, int]]]: One list of points per orientation.
    """
    pts = list(points)
    for sx, sy, swap in product((1, -1), (1, -1), (False, True)):
        yield [(sx * (y if swap else x), sy * (x if swap else y)) for x, y in pts]


def astar[S: Hashable](
    start: S,
    is_goal: Callable[[S], bool],
    neighbours: Callable[[S], Iterable[tuple[S, int]]],
    heuristic: Callable[[S], int] = lambda s: 0,
) -> int | None:
    """Generic A* search over any hashable state space.

    Args:
        start (S): The initial state.
        is_goal (Callable[[S], bool]): Returns True for a state that satisfies the goal.
        neighbours (Callable[[S], Iterable[tuple[S, int]]]): Yields (next_state, step_cost)
            pairs for a state. Costs must be >= 0.
        heuristic (Callable[[S], int], optional): Lower bound on the remaining cost from a
            state to a goal. It must never overestimate or the result may not be optimal.
            Defaults to 0, which makes this plain Dijkstra.

    Returns:
        int | None: Minimum total cost to reach a goal state, or None if none is reachable.
    """
    # The counter breaks ties so states themselves never need to be comparable.
    tie = count()
    best = {start: 0}
    heap = [(heuristic(start), 0, next(tie), start)]
    while heap:
        _, d, _, s = heappop(heap)
        if is_goal(s):
            return d
        if d > best[s]:
            continue  # Stale entry: a cheaper route to s was already expanded.
        for t, c in neighbours(s):
            nd = d + c
            if nd < best.get(t, inf):
                best[t] = nd
                heappush(heap, (nd + heuristic(t), nd, next(tie), t))
    return None
