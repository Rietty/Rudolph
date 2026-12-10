# Disjoint sets, rooted trees and related graph algorithms on plain Python data.
from collections import deque
from collections.abc import Callable, Hashable, Iterable, Iterator
from operator import itemgetter
from typing import Self


class DSU[T: Hashable]:
    """Disjoint set union with path compression and union by size.

    Attributes:
        p (dict[T, T]): Parent pointer of each element.
        s (dict[T, int]): Size of each set, valid at its root.
        components (int): Number of disjoint sets.
    """

    def __init__(self, elements: Iterable[T] = ()) -> None:
        """Start with every element in its own set.

        Args:
            elements (Iterable[T], optional): Initial elements. Defaults to none.
        """
        items = list(elements)
        self.p: dict[T, T] = {v: v for v in items}  # Parent pointer of each element.
        self.s: dict[T, int] = dict.fromkeys(items, 1)  # Set size, valid at roots.
        self.components = len(items)  # Number of disjoint sets.

    def add(self, v: T) -> None:
        """Add a new element as its own set if it is not present.

        Args:
            v (T): Element to add.
        """
        if v not in self.p:
            self.p[v] = v
            self.s[v] = 1
            self.components += 1

    def find(self, i: T) -> T:
        """Find the representative of the set containing an element.

        Args:
            i (T): Element to look up.

        Returns:
            T: The root of i's set.
        """
        root = i
        while self.p[root] != root:
            root = self.p[root]
        # Path compression: point everything on the walk straight at the root.
        while self.p[i] != root:
            self.p[i], i = root, self.p[i]
        return root

    def union(self, i: T, j: T) -> bool:
        """Merge the sets containing two elements.

        Args:
            i (T): First element.
            j (T): Second element.

        Returns:
            bool: True if two sets were merged, False if they were already the same set.
        """
        r_i = self.find(i)
        r_j = self.find(j)
        if r_i == r_j:
            return False
        # Union by size: hang the smaller tree under the larger one.
        if self.s[r_i] < self.s[r_j]:
            r_i, r_j = r_j, r_i
        self.p[r_j] = r_i
        self.s[r_i] += self.s[r_j]
        self.components -= 1
        return True

    def connected(self, i: T, j: T) -> bool:
        """Check whether two elements are in the same set.

        Args:
            i (T): First element.
            j (T): Second element.

        Returns:
            bool: True if they share a set.
        """
        return self.find(i) == self.find(j)

    def size(self, i: T) -> int:
        """Size of the set containing an element.

        Args:
            i (T): Element to look up.

        Returns:
            int: Number of elements in i's set.
        """
        return self.s[self.find(i)]

    def groups(self) -> dict[T, list[T]]:
        """Map each representative to the members of its set.

        Returns:
            dict[T, list[T]]: Every set, keyed by its root.
        """
        out: dict[T, list[T]] = {}
        for v in self.p:
            out.setdefault(self.find(v), []).append(v)
        return out


class Tree[T: Hashable]:
    """Rooted tree built from undirected edges, with ancestry, LCA and DP helpers.

    Attributes:
        adj (dict[T, list[T]]): Undirected adjacency lists.
        root (T): The root node.
        parent (dict[T, T | None]): Parent of each node, None for the root.
        depth (dict[T, int]): Edges from the root to each node.
        children (dict[T, list[T]]): Children of each node.
        order (list[T]): Nodes in preorder, so every parent comes before its children.
        size (dict[T, int]): Number of nodes in each subtree.
        tin (dict[T, int]): Position of each node in order.
    """

    def __init__(self, edges: Iterable[tuple[T, T]], root: T) -> None:
        """Build a tree from an edge list.

        Args:
            edges (Iterable[tuple[T, T]]): Undirected edges of the tree.
            root (T): Node to treat as the root.
        """
        adj: dict[T, list[T]] = {root: []}
        for u, v in edges:
            adj.setdefault(u, []).append(v)
            adj.setdefault(v, []).append(u)

        self.adj = adj
        self.root = root
        self.parent: dict[T, T | None] = {root: None}
        self.depth: dict[T, int] = {root: 0}
        self.children: dict[T, list[T]] = {u: [] for u in adj}
        self.order: list[T] = []  # Preorder, so every parent comes before its children.

        # Iterative DFS from the root fills parent, depth, children and order.
        stack = [root]
        while stack:
            u = stack.pop()
            self.order.append(u)
            for v in adj[u]:
                if v not in self.parent:
                    self.parent[v] = u
                    self.depth[v] = self.depth[u] + 1
                    self.children[u].append(v)
                    stack.append(v)

        # Subtree sizes, accumulated bottom-up by walking preorder backwards.
        self.size: dict[T, int] = dict.fromkeys(self.order, 1)
        for u in reversed(self.order):
            p = self.parent[u]
            if p is not None:
                self.size[p] += self.size[u]

        # Preorder index: a subtree occupies order[tin[u] : tin[u] + size[u]].
        self.tin: dict[T, int] = {u: i for i, u in enumerate(self.order)}
        self._lift: list[dict[T, T]] | None = (
            None  # Binary lifting table, built lazily.
        )

    @classmethod
    def from_parents(cls, parents: dict[T, T | None]) -> Self:
        """Build a tree from a child-to-parent mapping.

        Args:
            parents (dict[T, T | None]): Parent of every node, with the root mapped to None.

        Returns:
            Self: The tree rooted at the node whose parent is None.
        """
        root = next(v for v, p in parents.items() if p is None)
        return cls(((v, p) for v, p in parents.items() if p is not None), root)

    def __len__(self) -> int:
        """Number of nodes.

        Returns:
            int: Size of the whole tree.
        """
        return len(self.order)

    def is_leaf(self, u: T) -> bool:
        """Check whether a node has no children.

        Args:
            u (T): Node to test.

        Returns:
            bool: True if u is a leaf.
        """
        return not self.children[u]

    def leaves(self) -> list[T]:
        """All nodes without children.

        Returns:
            list[T]: Leaves in preorder.
        """
        return [u for u in self.order if not self.children[u]]

    def is_ancestor(self, u: T, v: T) -> bool:
        """Check whether one node is an ancestor of another (a node is its own ancestor).

        Args:
            u (T): Possible ancestor.
            v (T): Possible descendant.

        Returns:
            bool: True if v is in the subtree of u.
        """
        return self.tin[u] <= self.tin[v] < self.tin[u] + self.size[u]

    def subtree(self, u: T) -> list[T]:
        """All nodes in the subtree of a node.

        Args:
            u (T): Root of the subtree.

        Returns:
            list[T]: Nodes in preorder, starting with u.
        """
        start = self.tin[u]
        return self.order[start : start + self.size[u]]

    def ancestors(self, u: T) -> Iterator[T]:
        """Walk from the parent of a node up to the root.

        Args:
            u (T): Node to start from, not included.

        Yields:
            T: Each ancestor, nearest first.
        """
        p = self.parent[u]
        while p is not None:
            yield p
            p = self.parent[p]

    def _lifting(self) -> list[dict[T, T]]:
        """Binary lifting table, built on first use.

        Returns:
            list[dict[T, T]]: Entry i maps each node to its 2^i-th ancestor, with the root mapping to itself.
        """
        if self._lift is None:
            first = {
                u: (p if (p := self.parent[u]) is not None else u) for u in self.order
            }
            table = [first]
            for _ in range(len(self.order).bit_length() - 1):
                prev = table[-1]
                table.append({u: prev[prev[u]] for u in self.order})
            self._lift = table
        return self._lift

    def kth_ancestor(self, u: T, k: int) -> T | None:
        """The node k steps above a given node.

        Args:
            u (T): Node to start from.
            k (int): Number of steps up.

        Returns:
            T | None: The k-th ancestor, or None if k exceeds the depth of u.
        """
        if k > self.depth[u]:
            return None
        for i, up in enumerate(self._lifting()):
            if k >> i & 1:
                u = up[u]
        return u

    def lca(self, u: T, v: T) -> T:
        """Lowest common ancestor of two nodes.

        Args:
            u (T): First node.
            v (T): Second node.

        Returns:
            T: The deepest node that is an ancestor of both.
        """
        if self.is_ancestor(u, v):
            return u
        if self.is_ancestor(v, u):
            return v
        # Climb u as far as possible while staying below the LCA, then step once more.
        for up in reversed(self._lifting()):
            a = up[u]
            if not self.is_ancestor(a, v):
                u = a
        parent = self.parent[u]
        assert parent is not None
        return parent

    def distance(self, u: T, v: T) -> int:
        """Number of edges on the path between two nodes.

        Args:
            u (T): First node.
            v (T): Second node.

        Returns:
            int: Path length in edges.
        """
        return self.depth[u] + self.depth[v] - 2 * self.depth[self.lca(u, v)]

    def _climb(self, u: T, top: T) -> list[T]:
        """Nodes from a node up to, but excluding, one of its ancestors.

        Args:
            u (T): Node to start from, included.
            top (T): Ancestor to stop at, excluded.

        Returns:
            list[T]: Nodes in upward order.
        """
        out: list[T] = []
        while u != top:
            out.append(u)
            parent = self.parent[u]
            assert parent is not None
            u = parent
        return out

    def path(self, u: T, v: T) -> list[T]:
        """Nodes on the path between two nodes.

        Args:
            u (T): Start node.
            v (T): End node.

        Returns:
            list[T]: Nodes from u to v, both included.
        """
        top = self.lca(u, v)
        return [*self._climb(u, top), top, *reversed(self._climb(v, top))]

    def _farthest(self, src: T) -> tuple[T, dict[T, int]]:
        """Breadth-first search over the whole tree.

        Args:
            src (T): Node to search from.

        Returns:
            tuple[T, dict[T, int]]: The last (farthest) node reached and the distance to every node.
        """
        dist = {src: 0}
        queue = deque([src])
        last = src
        while queue:
            u = queue.popleft()
            last = u
            for v in self.adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    queue.append(v)
        return last, dist

    def diameter(self) -> tuple[int, tuple[T, T]]:
        """Longest path in the tree.

        Returns:
            tuple[int, tuple[T, T]]: Its length in edges and its two endpoints.
        """
        # The farthest node from anywhere is one end of a diameter.
        a, _ = self._farthest(self.root)
        b, dist = self._farthest(a)
        return dist[b], (a, b)

    def centroid(self) -> T:
        """A node whose removal leaves no component larger than half the tree.

        Returns:
            T: The first centroid in preorder.
        """
        n, size = len(self.order), self.size
        for u in self.order:
            # Largest piece left after removing u: a child subtree or everything above u.
            biggest = max((size[v] for v in self.children[u]), default=0)
            if max(biggest, n - size[u]) * 2 <= n:
                return u
        return self.root

    def fold[R](self, f: Callable[[T, list[R]], R]) -> dict[T, R]:
        """Bottom-up DP over the tree.

        Args:
            f (Callable[[T, list[R]], R]): Receives a node and the results of its children.

        Returns:
            dict[T, R]: The result for every node.
        """
        out: dict[T, R] = {}
        # Reverse preorder guarantees every child is finished before its parent.
        for u in reversed(self.order):
            out[u] = f(u, [out[v] for v in self.children[u]])
        return out


def kruskal[N: Hashable](
    nodes: Iterable[N], edges: Iterable[tuple[int, N, N]]
) -> tuple[int, list[tuple[int, N, N]]]:
    """Minimum spanning forest.

    Args:
        nodes (Iterable[N]): All nodes of the graph.
        edges (Iterable[tuple[int, N, N]]): Edges as (weight, u, v).

    Returns:
        tuple[int, list[tuple[int, N, N]]]: Total weight and the chosen edges.
    """
    dsu = DSU(nodes)
    total = 0
    chosen: list[tuple[int, N, N]] = []
    for edge in sorted(edges, key=itemgetter(0)):
        w, u, v = edge
        if dsu.union(u, v):
            total += w
            chosen.append(edge)
    return total, chosen


def topological_sort[N: Hashable](graph: dict[N, list[N]]) -> list[N] | None:
    """Kahn's algorithm. Returns None if the graph contains a cycle.

    Args:
        graph (dict[N, list[N]]): Map from each node to the nodes it points to.

    Returns:
        list[N] | None: Nodes ordered so every edge goes forward, or None on a cycle.
    """
    # Count incoming edges, including nodes that only appear as targets.
    indegree: dict[N, int] = dict.fromkeys(graph, 0)
    for targets in graph.values():
        for v in targets:
            indegree[v] = indegree.get(v, 0) + 1
    queue = deque(u for u, d in indegree.items() if d == 0)
    out: list[N] = []
    while queue:
        u = queue.popleft()
        out.append(u)
        for v in graph.get(u, ()):
            indegree[v] -= 1
            if indegree[v] == 0:
                queue.append(v)
    return out if len(out) == len(indegree) else None
