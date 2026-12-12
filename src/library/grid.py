# Grid implementation that can be useful for various problems.
from collections import deque
from collections.abc import Callable, Iterable, Iterator
from heapq import heappop, heappush
from itertools import accumulate, pairwise
from math import gcd, inf
from operator import add
from typing import Self, cast

from library.algorithms import astar
from library.constants import Cardinals, Ordinals

# A (row, col) coordinate or step.
type Pos = tuple[int, int]

# Neighbour steps clockwise from North: orthogonal first, then diagonals.
_DIRS4: tuple[Pos, ...] = Cardinals
_DIRS8: tuple[Pos, ...] = Cardinals + Ordinals


def turn_right(d: Pos) -> Pos:
    """Rotate a (row, col) direction vector 90 degrees clockwise.

    Args:
        d (Pos): Direction as a (row, col) step.

    Returns:
        Pos: The direction after turning right.
    """
    return d[1], -d[0]


def turn_left(d: Pos) -> Pos:
    """Rotate a (row, col) direction vector 90 degrees counter-clockwise.

    Args:
        d (Pos): Direction as a (row, col) step.

    Returns:
        Pos: The direction after turning left.
    """
    return -d[1], d[0]


def manhattan(a: Pos, b: Pos) -> int:
    """Manhattan distance between two coordinates.

    Args:
        a (Pos): First coordinate.
        b (Pos): Second coordinate.

    Returns:
        int: Sum of the row and column differences.
    """
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def polygon_area_doubled(points: list[Pos]) -> int:
    """Twice the area of a polygon via the shoelace formula, kept doubled to stay integral.

    Args:
        points (list[Pos]): Polygon vertices in order.

    Returns:
        int: Twice the polygon's area.
    """
    closed = [*points, points[0]]
    return abs(sum(r1 * c2 - r2 * c1 for (r1, c1), (r2, c2) in pairwise(closed)))


def boundary_points(points: list[Pos]) -> int:
    """Number of lattice points on the boundary of a polygon with lattice vertices.

    Args:
        points (list[Pos]): Polygon vertices in order.

    Returns:
        int: Count of lattice points on the polygon's edges.
    """
    closed = [*points, points[0]]
    return sum(
        gcd(abs(r2 - r1), abs(c2 - c1)) for (r1, c1), (r2, c2) in pairwise(closed)
    )


def lattice_cells_enclosed(points: list[Pos]) -> int:
    """Total lattice cells inside and on a polygon, using Pick's theorem.

    Args:
        points (list[Pos]): Polygon vertices in order.

    Returns:
        int: Interior plus boundary lattice points.
    """
    b = boundary_points(points)
    interior = (polygon_area_doubled(points) - b + 2) // 2
    return interior + b


def rect_sum(prefix: list[list[int]], r0: int, c0: int, r1: int, c1: int) -> int:
    """Sum of a half-open rectangle [r0, r1) x [c0, c1) from a prefix-sum table.

    Args:
        prefix (list[list[int]]): Table produced by Grid.prefix_sums.
        r0 (int): First row, inclusive.
        c0 (int): First column, inclusive.
        r1 (int): Last row, exclusive.
        c1 (int): Last column, exclusive.

    Returns:
        int: Sum of the cells in the rectangle.
    """
    return prefix[r1][c1] - prefix[r0][c1] - prefix[r1][c0] + prefix[r0][c0]


class Grid[T]:
    """Two-dimensional grid of values stored as a list of rows.

    Attributes:
        grid (list[list[T]]): The rows, indexed as grid[row][col].
        width (int): Number of columns.
        height (int): Number of rows.
    """

    def __init__(self, grid: list[list[T]]) -> None:
        """Create a grid object from a list of lists.

        Args:
            grid (list[list[T]]): List of lists to create the grid from.
        """
        self.grid = grid
        self.width = len(grid[0])
        self.height = len(grid)

    @classmethod
    def from_string(cls, text: str, convert: Callable[[str], T] = str) -> Self:
        """Create a grid from a block of text, one row per line.

        Args:
            text (str): Text to parse.
            convert (Callable[[str], T], optional): Applied to every character. Defaults to str.

        Returns:
            Self: The parsed grid.
        """
        return cls([[convert(ch) for ch in line] for line in text.strip().splitlines()])

    @classmethod
    def filled(cls, height: int, width: int, value: T) -> Self:
        """Create a grid of a given size filled with one value.

        Args:
            height (int): Number of rows.
            width (int): Number of columns.
            value (T): Value for every cell.

        Returns:
            Self: The new grid.
        """
        return cls([[value] * width for _ in range(height)])

    def in_bounds(self, r: int, c: int) -> bool:
        """Check whether a coordinate lies inside the grid.

        Args:
            r (int): Row.
            c (int): Column.

        Returns:
            bool: True if (r, c) is a valid cell.
        """
        return 0 <= r < self.height and 0 <= c < self.width

    def get(self, r: int, c: int, default: T | None = None) -> T | None:
        """Get the value at a coordinate, or a default if it is out of bounds.

        Args:
            r (int): Row.
            c (int): Column.
            default (T | None, optional): Value for out-of-bounds coordinates. Defaults to None.

        Returns:
            T | None: The cell value, or default.
        """
        if 0 <= r < self.height and 0 <= c < self.width:
            return self.grid[r][c]
        return default

    def get_wrapped(self, r: int, c: int) -> T:
        """Get the value at a coordinate with toroidal wraparound.

        Args:
            r (int): Row, taken modulo the height.
            c (int): Column, taken modulo the width.

        Returns:
            T: The cell value.
        """
        return self.grid[r % self.height][c % self.width]

    def set_value(self, r: int, c: int, value: T) -> None:
        """Set the value at a coordinate.

        Args:
            r (int): Row.
            c (int): Column.
            value (T): New value for the cell.
        """
        self.grid[r][c] = value

    def cells(self) -> Iterator[tuple[Pos, T]]:
        """Iterate over every cell in row-major order.

        Yields:
            tuple[Pos, T]: Each ((row, col), value) pair.
        """
        for r, row in enumerate(self.grid):
            for c, value in enumerate(row):
                yield (r, c), value

    def column(self, col: int) -> list[T]:
        """Get a copy of a single column.

        Args:
            col (int): Column index.

        Returns:
            list[T]: The column's values, top to bottom.
        """
        return [row[col] for row in self.grid]

    def columns(self) -> Iterator[list[T]]:
        """Iterate over the columns of the grid.

        Returns:
            Iterator[list[T]]: Each column as a new list, left to right.
        """
        return (list(col) for col in zip(*self.grid))

    def copy(self) -> Self:
        """Create a copy of the grid that does not share rows with the original.

        Returns:
            Self: The copied grid.
        """
        return type(self)([row[:] for row in self.grid])

    def map_values[U](self, fn: Callable[[T], U]) -> Grid[U]:
        """Create a new grid by applying a function to every cell.

        Args:
            fn (Callable[[T], U]): Function applied to each value.

        Returns:
            Grid[U]: The transformed grid.
        """
        return Grid([[fn(v) for v in row] for row in self.grid])

    def get_neighbours(
        self, r: int, c: int, diagonals: bool = False
    ) -> list[tuple[int, int]]:
        """Coordinates of the in-bounds neighbours of a cell, clockwise from the top.

        Orthogonal neighbours come first, then diagonals when requested.

        Args:
            r (int): Row of the cell.
            c (int): Column of the cell.
            diagonals (bool, optional): If we should include diagonals of the cell. Defaults to False.

        Returns:
            list[tuple[int, int]]: List of coordinates of the neighbours of the cell.
        """
        width, height = self.width, self.height
        return [
            (nr, nc)
            for dr, dc in (_DIRS8 if diagonals else _DIRS4)
            if 0 <= (nr := r + dr) < height and 0 <= (nc := c + dc) < width
        ]

    def get_neighbour_values(self, r: int, c: int, diagonals: bool = False) -> list[T]:
        """Values of the in-bounds neighbours of a cell, in the same order as get_neighbours.

        Args:
            r (int): Row of the cell.
            c (int): Column of the cell.
            diagonals (bool, optional): If we should include diagonals of the cell. Defaults to False.

        Returns:
            list[T]: List of the values of the neighbours of the cell.
        """
        grid = self.grid
        return [grid[nr][nc] for nr, nc in self.get_neighbours(r, c, diagonals)]

    def get_neighbour_rays(
        self, r: int, c: int, scaling: int, diagonals: bool = False
    ) -> list[list[tuple[int, int]]]:
        """Coordinates along a straight line out of a cell in each direction, clockwise from the top.

        Args:
            r (int): Row of the cell.
            c (int): Column of the cell.
            scaling (int): How far to go in each direction.
            diagonals (bool, optional): If we should include diagonals of the cell. Defaults to False.

        Returns:
            list[list[tuple[int, int]]]: One ray per direction, nearest cell first, cut short at the edge.
        """
        width, height = self.width, self.height
        rays: list[list[tuple[int, int]]] = []

        for dr, dc in _DIRS8 if diagonals else _DIRS4:
            ray: list[tuple[int, int]] = []
            nr, nc = r + dr, c + dc
            for _ in range(scaling):
                if not (0 <= nr < height and 0 <= nc < width):
                    break
                ray.append((nr, nc))
                nr += dr
                nc += dc
            rays.append(ray)

        return rays

    def get_neighbour_ray_values(
        self, r: int, c: int, scaling: int, diagonals: bool = False
    ) -> list[list[T]]:
        """Values along a straight line out of a cell in each direction, clockwise from the top.

        Args:
            r (int): Row of the cell.
            c (int): Column of the cell.
            scaling (int): How far to go in each direction.
            diagonals (bool, optional): If we should include diagonals of the cell. Defaults to False.

        Returns:
            list[list[T]]: One ray of values per direction, matching get_neighbour_rays.
        """
        grid = self.grid
        return [
            [grid[nr][nc] for nr, nc in ray]
            for ray in self.get_neighbour_rays(r, c, scaling, diagonals)
        ]

    def ray(self, start: Pos, d: Pos) -> Iterator[Pos]:
        """Walk from a start coordinate in one direction until leaving the grid.

        Args:
            start (Pos): Coordinate to start from, not included in the output.
            d (Pos): Direction as a (row, col) step.

        Returns:
            Iterator[Pos]: Coordinates visited, in order.
        """
        dr, dc = d
        r, c = start[0] + dr, start[1] + dc
        while 0 <= r < self.height and 0 <= c < self.width:
            yield r, c
            r += dr
            c += dc

    def get_region(self, r: int, c: int, s: int) -> list[list[tuple[int, int]]]:
        """Coordinates of the s x s square centred on a cell, clipped to the grid.

        Rows outside the grid are returned as empty lists so the row count stays s.

        Args:
            r (int): Row of the cell.
            c (int): Column of the cell.
            s (int): Size of the region.

        Returns:
            list[list[T]]: List of the coordinates of the region.
        """
        half = s // 2
        cols = range(max(0, c - half), min(self.width, c + half + 1))
        height = self.height
        return [
            [(i, j) for j in cols] if 0 <= i < height else []
            for i in range(r - half, r + half + 1)
        ]

    def get_region_values(self, r: int, c: int, s: int) -> list[list[T]]:
        """Values of the s x s square centred on a cell, clipped to the grid.

        Rows outside the grid are returned as empty lists so the row count stays s.

        Args:
            r (int): Row of the cell.
            c (int): Column of the cell.
            s (int): Size of the region.

        Returns:
            list[list[T]]: List of the values of the region.
        """
        half = s // 2
        lo, hi = max(0, c - half), min(self.width, c + half + 1)
        grid, height = self.grid, self.height
        return [
            grid[i][lo:hi] if 0 <= i < height else []
            for i in range(r - half, r + half + 1)
        ]

    def find_value(self, value: T, skip: int = 0) -> tuple[int, int]:
        """Find the first occurrence of a value in the grid.

        Args:
            value (T): Value to find in the grid.
            skip (int): Number of occurrences to skip.

        Returns:
            tuple[int, int]: Row and column of the value, or (-1, -1) if not found.
        """
        # Skip whole rows using list.count, then index within the matching row.
        for i, row in enumerate(self.grid):
            matches = row.count(value)
            if matches <= skip:
                skip -= matches
                continue
            j = -1
            for _ in range(skip + 1):
                j = row.index(value, j + 1)
            return i, j

        return -1, -1

    def find_all(self, value: T) -> set[tuple[int, int]]:
        """Find every position in the grid that holds a given value.

        Args:
            value (T): Value to search for.

        Returns:
            set[tuple[int, int]]: Set of (row, column) coordinates where the value occurs.
        """
        return {
            (r, c)
            for r, row in enumerate(self.grid)
            for c, v in enumerate(row)
            if v == value
        }

    def find_all_if(self, predicate: Callable[[T], bool]) -> set[Pos]:
        """Find every position whose value satisfies a predicate.

        Args:
            predicate (Callable[[T], bool]): Function returning True for cells to keep.

        Returns:
            set[Pos]: Set of (row, column) coordinates that matched.
        """
        return {
            (r, c)
            for r, row in enumerate(self.grid)
            for c, v in enumerate(row)
            if predicate(v)
        }

    def rotate_row(self, row: int, shift: int) -> None:
        """Rotate a row horizontally with wraparound.

        A positive shift moves values to the right, a negative shift
        moves them to the left.

        Args:
            row (int): Index of the row to rotate.
            shift (int): Number of positions to shift by.

        Raises:
            IndexError: If the row index is out of range.
        """
        if not 0 <= row < self.height:
            raise IndexError(f"Row {row} out of range for height {self.height}")

        shift %= self.width
        if shift:
            current = self.grid[row]
            self.grid[row] = current[-shift:] + current[:-shift]

    def rotate_column(self, col: int, shift: int) -> None:
        """Rotate a column vertically with wraparound.

        A positive shift moves values down, a negative shift moves them up.

        Args:
            col (int): Index of the column to rotate.
            shift (int): Number of positions to shift by.

        Raises:
            IndexError: If the column index is out of range.
        """
        if not 0 <= col < self.width:
            raise IndexError(f"Column {col} out of range for width {self.width}")

        shift %= self.height
        if shift:
            grid = self.grid
            values = [row[col] for row in grid]
            values = values[-shift:] + values[:-shift]
            for row, value in zip(grid, values):
                row[col] = value

    def transpose(self) -> Self:
        """Create a new grid with rows and columns swapped.

        Returns:
            Self: The transposed grid.
        """
        return type(self)([list(col) for col in zip(*self.grid)])

    def rotate_cw(self) -> Self:
        """Create a new grid rotated 90 degrees clockwise.

        Returns:
            Self: The rotated grid.
        """
        return type(self)([list(col) for col in zip(*self.grid[::-1])])

    def rotate_ccw(self) -> Self:
        """Create a new grid rotated 90 degrees counter-clockwise.

        Returns:
            Self: The rotated grid.
        """
        return type(self)([list(col) for col in zip(*self.grid)][::-1])

    def flip_horizontal(self) -> Self:
        """Create a new grid mirrored left to right.

        Returns:
            Self: The mirrored grid.
        """
        return type(self)([row[::-1] for row in self.grid])

    def flip_vertical(self) -> Self:
        """Create a new grid mirrored top to bottom.

        Returns:
            Self: The mirrored grid.
        """
        return type(self)([row[:] for row in self.grid[::-1]])

    def crop(self, r0: int, c0: int, r1: int, c1: int) -> Self:
        """Create a new grid from the half-open rectangle [r0, r1) x [c0, c1).

        Args:
            r0 (int): First row, inclusive.
            c0 (int): First column, inclusive.
            r1 (int): Last row, exclusive.
            c1 (int): Last column, exclusive.

        Returns:
            Self: The cropped grid.
        """
        return type(self)([row[c0:c1] for row in self.grid[r0:r1]])

    def pad(self, value: T, n: int = 1) -> Self:
        """Create a new grid surrounded by n layers of a value.

        Args:
            value (T): Value to pad with.
            n (int, optional): Thickness of the border. Defaults to 1.

        Returns:
            Self: The padded grid.
        """
        side = [value] * n
        blank = [value] * (self.width + 2 * n)
        middle = [side + row + side for row in self.grid]
        top = [blank[:] for _ in range(n)]
        bottom = [blank[:] for _ in range(n)]
        return type(self)(top + middle + bottom)

    def flood_fill(
        self,
        start: Pos,
        passable: Callable[[T], bool] | None = None,
        diagonals: bool = False,
    ) -> set[Pos]:
        """Find every cell connected to a start cell.

        Args:
            start (Pos): Coordinate to fill from.
            passable (Callable[[T], bool] | None, optional): Which values may be entered. Defaults to cells equal to the start value.
            diagonals (bool, optional): If diagonal moves count as connected. Defaults to False.

        Returns:
            set[Pos]: Coordinates of the connected region, including start.
        """
        grid, width, height = self.grid, self.width, self.height
        target = grid[start[0]][start[1]]
        ok = passable or (lambda v: v == target)
        dirs = _DIRS8 if diagonals else _DIRS4
        seen = {start}
        stack = [start]
        while stack:
            r, c = stack.pop()
            for dr, dc in dirs:
                nr, nc = r + dr, c + dc
                if (
                    0 <= nr < height
                    and 0 <= nc < width
                    and (nr, nc) not in seen
                    and ok(grid[nr][nc])
                ):
                    seen.add((nr, nc))
                    stack.append((nr, nc))
        return seen

    def components(
        self,
        passable: Callable[[T], bool] | None = None,
        diagonals: bool = False,
    ) -> list[set[Pos]]:
        """Split the grid into connected regions.

        Args:
            passable (Callable[[T], bool] | None, optional): Which values belong to a region. Defaults to grouping equal values.
            diagonals (bool, optional): If diagonal moves count as connected. Defaults to False.

        Returns:
            list[set[Pos]]: One set of coordinates per region.
        """
        seen: set[Pos] = set()
        found: list[set[Pos]] = []
        for pos, value in self.cells():
            if pos in seen:
                continue
            if passable is not None and not passable(value):
                continue
            region = self.flood_fill(pos, passable, diagonals)
            seen |= region
            found.append(region)
        return found

    def dfs(
        self,
        start: Pos,
        side: Pos,
        moves: Callable[[T, Pos], Iterable[tuple[Pos, int]]],
    ) -> Iterator[tuple[Pos, Pos, int]]:
        """Depth-first walk where the moves out of a cell depend on the side it was entered from.

        Each (cell, side) state is visited once, so loops terminate, but costs are only
        guaranteed to be shortest when there is a single route to each cell.

        Args:
            start (Pos): Coordinate to walk from.
            side (Pos): Side of the start cell to enter from, as a (row, col) step.
            moves (Callable[[T, Pos], Iterable[tuple[Pos, int]]]): Maps a cell value and entry side to (direction, cost) moves.

        Yields:
            tuple[Pos, Pos, int]: Each move as (cell, direction, total cost), including moves that leave the grid.
        """
        grid, width, height = self.grid, self.width, self.height
        seen = {(start, side)}
        stack = [(start, side, 0)]
        while stack:
            pos, side, cost = stack.pop()
            r, c = pos
            for d, step in moves(grid[r][c], side):
                total = cost + step
                yield pos, d, total
                dr, dc = d
                nr, nc = r + dr, c + dc
                if 0 <= nr < height and 0 <= nc < width:
                    state = (nr, nc), (-dr, -dc)
                    if state not in seen:
                        seen.add(state)
                        stack.append((*state, total))

    def distances(
        self,
        start: Pos,
        passable: Callable[[T], bool],
        diagonals: bool = False,
    ) -> dict[Pos, int]:
        """Breadth-first step distances from a start cell to everything reachable.

        Args:
            start (Pos): Coordinate to search from.
            passable (Callable[[T], bool]): Which values may be entered.
            diagonals (bool, optional): If diagonal moves are allowed. Defaults to False.

        Returns:
            dict[Pos, int]: Step count to each reachable coordinate.
        """
        grid, width, height = self.grid, self.width, self.height
        dirs = _DIRS8 if diagonals else _DIRS4
        dist = {start: 0}
        queue = deque([start])
        while queue:
            r, c = queue.popleft()
            nd = dist[(r, c)] + 1
            for dr, dc in dirs:
                nr, nc = r + dr, c + dc
                if (
                    0 <= nr < height
                    and 0 <= nc < width
                    and (nr, nc) not in dist
                    and passable(grid[nr][nc])
                ):
                    dist[(nr, nc)] = nd
                    queue.append((nr, nc))
        return dist

    # Alias: bfs is the same breadth-first search as distances.
    bfs = distances

    def dijkstra(
        self,
        start: Pos,
        end: Pos,
        cost: Callable[[Pos, Pos], int | None],
        diagonals: bool = False,
    ) -> tuple[int, list[Pos]] | None:
        """Cheapest path between two cells.

        Args:
            start (Pos): Coordinate to start from.
            end (Pos): Coordinate to reach.
            cost (Callable[[Pos, Pos], int | None]): Cost of stepping from one cell to an adjacent one, or None if the step is not allowed.
            diagonals (bool, optional): If diagonal moves are allowed. Defaults to False.

        Returns:
            tuple[int, list[Pos]] | None: Total cost and the path, or None if unreachable.
        """
        width, height = self.width, self.height
        dirs = _DIRS8 if diagonals else _DIRS4
        best: dict[Pos, int] = {start: 0}
        prev: dict[Pos, Pos] = {}
        heap: list[tuple[int, Pos]] = [(0, start)]
        while heap:
            d, pos = heappop(heap)
            if pos == end:
                # Walk predecessor links back to start to rebuild the path.
                path = [pos]
                while pos in prev:
                    pos = prev[pos]
                    path.append(pos)
                return d, path[::-1]
            if d > best.get(pos, inf):
                continue  # Stale heap entry.
            for dr, dc in dirs:
                nr, nc = pos[0] + dr, pos[1] + dc
                if not (0 <= nr < height and 0 <= nc < width):
                    continue
                nxt = (nr, nc)
                step = cost(pos, nxt)
                if step is None:
                    continue
                nd = d + step
                if nd < best.get(nxt, inf):
                    best[nxt] = nd
                    prev[nxt] = pos
                    heappush(heap, (nd, nxt))
        return None

    def astar(
        self,
        start: Pos,
        end: Pos,
        cost: Callable[[T], int | None] = lambda v: 1,
        heuristic: Callable[[Pos, Pos], int] = manhattan,
        diagonals: bool = False,
    ) -> int | None:
        """A* shortest path cost from start to end.

        Args:
            start (Pos): Coordinate to start from.
            end (Pos): Coordinate to reach.
            cost (Callable[[T], int | None], optional): Step cost for the value of the cell being
                entered, or None if impassable (e.g. lambda v: None if v == "#" else 1).
                Defaults to 1 for every cell.
            heuristic (Callable[[Pos, Pos], int], optional): Lower bound on the remaining cost
                from a cell to end. It must never overestimate or the result may not be optimal.
                Defaults to Manhattan distance, only valid for 4-way movement with costs >= 1.
            diagonals (bool, optional): Also allow diagonal moves (use a different heuristic).

        Returns:
            int | None: The total cost, or None if end is unreachable.
        """
        grid = self.grid
        return astar(
            start,
            lambda p: p == end,
            lambda p: (
                (q, c)
                for q in self.get_neighbours(*p, diagonals)
                if (c := cost(grid[q[0]][q[1]])) is not None
            ),
            lambda p: heuristic(p, end),
        )

    def prefix_sums(self, key: Callable[[T], int] | None = None) -> list[list[int]]:
        """Build a summed-area table for numeric grids.

        Entry [i][j] holds the sum of every cell with row < i and column < j.
        Use rect_sum to query rectangles in constant time.

        Args:
            key (Callable[[T], int] | None, optional): Converts a cell to a number. Defaults to treating cells as numbers already.

        Returns:
            list[list[int]]: Table of size (height + 1) x (width + 1).
        """
        table = [[0] * (self.width + 1)]
        # Each row is the row above plus the running total of this row.
        for row in self.grid:
            nums = list(map(key, row)) if key else cast(list[int], row)
            table.append([0, *map(add, table[-1][1:], accumulate(nums))])
        return table

    def count(self, value: T) -> int:
        """Count how many cells equal a given value.

        Args:
            value (T): The value to look for.

        Returns:
            int: Number of cells equal to value.
        """
        return sum(row.count(value) for row in self.grid)

    def count_type(self, type_: type | tuple[type, ...]) -> int:
        """Count how many cells are an instance of the given type(s).

        Args:
            type_ (type | tuple[type, ...]): Type or tuple of types to match.

        Returns:
            int: Number of cells that are instances of type_.
        """
        return sum(isinstance(cell, type_) for row in self.grid for cell in row)

    def count_if(self, predicate: Callable[[T], bool]) -> int:
        """Count how many cells satisfy a predicate.

        Args:
            predicate (Callable[[T], bool]): Function returning True for cells to count.

        Returns:
            int: Number of cells for which predicate returned True.
        """
        return sum(sum(map(predicate, row)) for row in self.grid)

    def __getitem__(self, row: int) -> list[T]:
        """Get the value at a given row in the grid.

        Args:
            row (int): Row of the grid.

        Returns:
            list[T]: List of values at the given row.
        """
        return self.grid[row]

    def __setitem__(self, row: int, value: list[T]) -> None:
        """Set the value at a given row in the grid.

        Args:
            row (int): Row of the grid.
            value (list[T]): Value to set at the given row.
        """
        self.grid[row] = value

    def __repr__(self) -> str:
        """String representation of the grid.

        Returns:
            str: String representation of the grid.
        """
        return "\n".join("".join(map(str, row)) for row in self.grid)

    def __iter__(self) -> Iterator[list[T]]:
        """Iterator implementation for the grid.

        Returns:
            Iterator[list[T]]: An iterator that gives rows of the grid.
        """
        return iter(self.grid)
