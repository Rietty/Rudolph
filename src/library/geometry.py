# Common geometry functions and calculations for various problems.
import math
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from itertools import pairwise, product
from math import gcd
from operator import add, floordiv, mod, mul, sub, truediv
from typing import Self

_AXES = {ch: i for i, ch in enumerate("xyzwvutsrqponmlkjihgfedcba")}


@cache
def _offsets(dim: int, diagonals: bool) -> tuple[tuple[int, ...], ...]:
    return tuple(
        d
        for d in product((-1, 0, 1), repeat=dim)
        if any(d) and (diagonals or sum(map(abs, d)) == 1)
    )


@dataclass(frozen=True, slots=True, order=True)
class Point:
    coords: tuple[float, ...]

    @classmethod
    def of(cls, *coords: float) -> Self:
        """Create a point from separate coordinates."""
        return cls(coords)

    @classmethod
    def origin(cls, dim: int) -> Self:
        """Create the origin of a given dimension."""
        return cls((0,) * dim)

    @property
    def dim(self) -> int:
        return len(self.coords)

    def _apply(self, other: Self | float, op: Callable[[float, float], float]) -> Self:
        if isinstance(other, Point):
            pairs = zip(self.coords, other.coords, strict=True)
            return type(self)(tuple([op(a, b) for a, b in pairs]))
        return type(self)(tuple([op(a, other) for a in self.coords]))

    def __add__(self, o: Self | float) -> Self:
        return self._apply(o, add)

    def __radd__(self, o: float) -> Self:
        return self._apply(o, add)

    def __sub__(self, o: Self | float) -> Self:
        return self._apply(o, sub)

    def __mul__(self, o: Self | float) -> Self:
        return self._apply(o, mul)

    def __rmul__(self, o: float) -> Self:
        return self._apply(o, mul)

    def __truediv__(self, o: Self | float) -> Self:
        return self._apply(o, truediv)

    def __floordiv__(self, o: Self | float) -> Self:
        return self._apply(o, floordiv)

    def __mod__(self, o: Self | float) -> Self:
        return self._apply(o, mod)

    def __neg__(self) -> Self:
        return type(self)(tuple([-c for c in self.coords]))

    def __abs__(self) -> Self:
        return type(self)(tuple([abs(c) for c in self.coords]))

    def __getattr__(self, name: str) -> float:
        i = _AXES.get(name)
        if i is not None and i < len(self.coords):
            return self.coords[i]
        raise AttributeError(name)

    def __getitem__(self, i: int) -> float:
        return self.coords[i]

    def __len__(self) -> int:
        return len(self.coords)

    def __iter__(self) -> Iterator[float]:
        return iter(self.coords)

    def __str__(self) -> str:
        return f"{self.coords}"

    def __repr__(self) -> str:
        return f"PointN{self.coords}"

    def dot(self, o: Self) -> float:
        """Dot product of two points treated as vectors."""
        return sum(a * b for a, b in zip(self.coords, o.coords, strict=True))

    def cross(self, o: Self) -> float:
        """2D cross product, ax*by - ay*bx."""
        (ax, ay), (bx, by) = self.coords, o.coords
        return ax * by - ay * bx

    def length_sq(self) -> float:
        """Squared Euclidean length, exact for integer coordinates."""
        return self.dot(self)

    def length(self) -> float:
        """Euclidean length."""
        return math.hypot(*self.coords)

    def sign(self) -> Self:
        """Per-coordinate sign, giving a step direction of -1, 0 or 1 per axis."""
        return type(self)(tuple([(c > 0) - (c < 0) for c in self.coords]))

    def rotate_ccw(self, quarter_turns: int = 1) -> Self:
        """Rotate a 2D point about the origin by quarter turns counter-clockwise."""
        x, y = self.coords
        match quarter_turns % 4:
            case 0:
                return self
            case 1:
                return type(self)((-y, x))
            case 2:
                return type(self)((-x, -y))
            case _:
                return type(self)((y, -x))

    def rotate_cw(self, quarter_turns: int = 1) -> Self:
        """Rotate a 2D point about the origin by quarter turns clockwise."""
        return self.rotate_ccw(-quarter_turns)

    def neighbours(self, diagonals: bool = True) -> list[Self]:
        """All adjacent points in any dimension.

        Args:
            diagonals (bool, optional): Include points differing on several axes. Defaults to True.

        Returns:
            list[Self]: 3^n - 1 points with diagonals, 2n without.
        """
        return [
            type(self)(tuple([a + b for a, b in zip(self.coords, d)]))
            for d in _offsets(len(self.coords), diagonals)
        ]


def manhattan_distance(a: Point, b: Point) -> float:
    return sum(abs(x - y) for x, y in zip(a.coords, b.coords, strict=True))


def euclidean_distance(a: Point, b: Point) -> float:
    return math.dist(a.coords, b.coords)


def euclidean_sq(a: Point, b: Point) -> float:
    """Squared Euclidean distance, exact for integers and avoids the square root."""
    return sum((x - y) ** 2 for x, y in zip(a.coords, b.coords, strict=True))


def chebyshev_distance(a: Point, b: Point) -> float:
    return max(abs(x - y) for x, y in zip(a.coords, b.coords, strict=True))


def manhattan_to_chebyshev(p: Point) -> Point:
    """Map (x, y) to (x + y, x - y) so Manhattan distance becomes Chebyshev distance."""
    x, y = p.coords
    return Point((x + y, x - y))


def bounding_box(points: Iterable[Point]) -> tuple[Point, Point]:
    """Smallest and largest coordinate on every axis."""
    columns = list(zip(*(p.coords for p in points)))
    return Point(tuple(map(min, columns))), Point(tuple(map(max, columns)))


def orientation(a: Point, b: Point, c: Point) -> int:
    """1 if c is left of the line a->b, -1 if right, 0 if collinear."""
    cr = (b - a).cross(c - a)
    return (cr > 0) - (cr < 0)


def on_segment(a: Point, b: Point, p: Point) -> bool:
    """Check whether p lies on the closed segment a-b."""
    if orientation(a, b, p) != 0:
        return False
    (ax, ay), (bx, by), (px, py) = a.coords, b.coords, p.coords
    return min(ax, bx) <= px <= max(ax, bx) and min(ay, by) <= py <= max(ay, by)


def segments_intersect(a: Point, b: Point, c: Point, d: Point) -> bool:
    """Check whether closed segments a-b and c-d share at least one point."""
    o1 = orientation(a, b, c)
    o2 = orientation(a, b, d)
    o3 = orientation(c, d, a)
    o4 = orientation(c, d, b)
    if o1 != o2 and o3 != o4:
        return True
    return (
        on_segment(a, b, c)
        or on_segment(a, b, d)
        or on_segment(c, d, a)
        or on_segment(c, d, b)
    )


def line_intersection(
    a: Point, b: Point, c: Point, d: Point, segments: bool = False
) -> tuple[Fraction, Fraction] | None:
    """Exact intersection of line a-b with line c-d.

    Args:
        a (Point): First point of the first line.
        b (Point): Second point of the first line.
        c (Point): First point of the second line.
        d (Point): Second point of the second line.
        segments (bool, optional): Treat the inputs as segments rather than infinite lines. Defaults to False.

    Returns:
        tuple[Fraction, Fraction] | None: The crossing point, or None if parallel or outside the segments.
    """
    r = b - a
    s = d - c
    denom = Fraction(r.cross(s))
    if denom == 0:
        return None
    ca = c - a
    t = Fraction(ca.cross(s)) / denom
    if segments:
        u = Fraction(ca.cross(r)) / denom
        if not (0 <= t <= 1 and 0 <= u <= 1):
            return None
    ax, ay = a.coords
    rx, ry = r.coords
    return Fraction(ax) + t * Fraction(rx), Fraction(ay) + t * Fraction(ry)


def convex_hull(points: Iterable[Point]) -> list[Point]:
    """Convex hull in counter-clockwise order, excluding collinear boundary points."""
    pts = sorted(set(points))
    if len(pts) <= 2:
        return pts
    lower: list[Point] = []
    for p in pts:
        while len(lower) >= 2 and orientation(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper: list[Point] = []
    for p in reversed(pts):
        while len(upper) >= 2 and orientation(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def point_in_polygon(p: Point, polygon: list[Point], boundary: bool = True) -> bool:
    """Check whether a point is inside a simple polygon using the winding number.

    Args:
        p (Point): Point to test.
        polygon (list[Point]): Polygon vertices in order, either direction.
        boundary (bool, optional): Result for points exactly on an edge. Defaults to True.

    Returns:
        bool: True if the point is inside, or on the boundary when boundary is True.
    """
    edges = list(pairwise([*polygon, polygon[0]]))
    if any(on_segment(a, b, p) for a, b in edges):
        return boundary
    py = p.coords[1]
    winding = 0
    for a, b in edges:
        ay, by = a.coords[1], b.coords[1]
        if ay <= py:
            if by > py and orientation(a, b, p) > 0:
                winding += 1
        elif by <= py and orientation(a, b, p) < 0:
            winding -= 1
    return winding != 0


def polygon_area_doubled(points: list[Point]) -> float:
    """Twice the polygon area via the shoelace formula, kept doubled to stay integral."""
    closed = [*points, points[0]]
    return abs(sum(a.cross(b) for a, b in pairwise(closed)))


def boundary_points(points: list[Point]) -> int:
    """Lattice points on the boundary of a polygon with integer vertices."""
    closed = [*points, points[0]]
    return sum(
        gcd(int(abs(b.coords[0] - a.coords[0])), int(abs(b.coords[1] - a.coords[1])))
        for a, b in pairwise(closed)
    )


def lattice_cells_enclosed(points: list[Point]) -> int:
    """Lattice points inside and on a polygon with integer vertices, using Pick's theorem."""
    b = boundary_points(points)
    interior = (int(polygon_area_doubled(points)) - b + 2) // 2
    return interior + b


def segment_lattice_points(a: Point, b: Point) -> list[Point]:
    """Every integer point on the segment a-b, endpoints included."""
    (ax, ay), (bx, by) = a.coords, b.coords
    dx, dy = int(bx - ax), int(by - ay)
    g = gcd(abs(dx), abs(dy))
    if g == 0:
        return [a]
    sx, sy = dx // g, dy // g
    return [Point((ax + sx * i, ay + sy * i)) for i in range(g + 1)]
