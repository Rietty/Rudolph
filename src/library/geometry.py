# Common geometry functions and calculations for various problems.
import math
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from itertools import pairwise, product, repeat
from math import gcd, sumprod
from operator import add, floordiv, mod, mul, neg, sub, truediv
from typing import Self

# Attribute name for each axis, so p.x, p.y, p.z, p.w ... index into the coordinates.
_AXES = {ch: i for i, ch in enumerate("xyzwvutsrqponmlkjihgfedcba")}


@cache
def _offsets(dim: int, diagonals: bool) -> tuple[tuple[int, ...], ...]:
    """Unit steps to every neighbour in a given dimension, cached per (dim, diagonals).

    Args:
        dim (int): Number of dimensions.
        diagonals (bool): Include steps that move along several axes at once.

    Returns:
        tuple[tuple[int, ...], ...]: Every non-zero step with components in {-1, 0, 1}.
    """
    return tuple(
        d
        for d in product((-1, 0, 1), repeat=dim)
        if any(d) and (diagonals or sum(map(abs, d)) == 1)
    )


@dataclass(frozen=True, slots=True, order=True)
class Point:
    """Immutable point or vector of any dimension with element-wise arithmetic.

    Arithmetic with another Point works coordinate by coordinate, and with a number
    applies it to every coordinate. Axes can be read as p.x, p.y, p.z and so on.

    Attributes:
        coords (tuple[float, ...]): The coordinates, one per axis.
    """

    coords: tuple[float, ...]

    @classmethod
    def of(cls, *coords: float) -> Self:
        """Create a point from separate coordinates.

        Args:
            *coords (float): One value per axis.

        Returns:
            Self: The new point.
        """
        return cls(coords)

    @classmethod
    def origin(cls, dim: int) -> Self:
        """Create the origin of a given dimension.

        Args:
            dim (int): Number of axes.

        Returns:
            Self: A point with every coordinate set to 0.
        """
        return cls((0,) * dim)

    @property
    def dim(self) -> int:
        """Number of coordinates.

        Returns:
            int: The dimension of the point.
        """
        return len(self.coords)

    def _apply(self, other: Self | float, op: Callable[[float, float], float]) -> Self:
        """Combine with another point coordinate-wise, or with a scalar on every axis.

        Args:
            other (Self | float): Point of the same dimension, or a number.
            op (Callable[[float, float], float]): Binary operation to apply per coordinate.

        Returns:
            Self: The resulting point.

        Raises:
            ValueError: If other is a point of a different dimension.
        """
        if isinstance(other, Point):
            return type(self)(tuple(map(op, self.coords, other.coords, strict=True)))
        return type(self)(tuple(map(op, self.coords, repeat(other))))

    def __add__(self, o: Self | float) -> Self:
        """Add a point or a number to every coordinate.

        Args:
            o (Self | float): Point of the same dimension, or a number.

        Returns:
            Self: The sum.
        """
        return self._apply(o, add)

    def __radd__(self, o: float) -> Self:
        """Add this point to a number, so sum() works on points.

        Args:
            o (float): Number to add to every coordinate.

        Returns:
            Self: The sum.
        """
        return self._apply(o, add)

    def __sub__(self, o: Self | float) -> Self:
        """Subtract a point or a number from every coordinate.

        Args:
            o (Self | float): Point of the same dimension, or a number.

        Returns:
            Self: The difference.
        """
        return self._apply(o, sub)

    def __mul__(self, o: Self | float) -> Self:
        """Multiply coordinate-wise by a point, or scale by a number.

        Args:
            o (Self | float): Point of the same dimension, or a number.

        Returns:
            Self: The product.
        """
        return self._apply(o, mul)

    def __rmul__(self, o: float) -> Self:
        """Scale by a number written on the left, as in 3 * p.

        Args:
            o (float): Scale factor.

        Returns:
            Self: The scaled point.
        """
        return self._apply(o, mul)

    def __truediv__(self, o: Self | float) -> Self:
        """Divide coordinate-wise by a point or a number.

        Args:
            o (Self | float): Point of the same dimension, or a number.

        Returns:
            Self: The quotient.
        """
        return self._apply(o, truediv)

    def __floordiv__(self, o: Self | float) -> Self:
        """Floor-divide coordinate-wise by a point or a number.

        Args:
            o (Self | float): Point of the same dimension, or a number.

        Returns:
            Self: The floored quotient.
        """
        return self._apply(o, floordiv)

    def __mod__(self, o: Self | float) -> Self:
        """Take every coordinate modulo a point or a number.

        Args:
            o (Self | float): Point of the same dimension, or a number.

        Returns:
            Self: The remainders.
        """
        return self._apply(o, mod)

    def __neg__(self) -> Self:
        """Negate every coordinate.

        Returns:
            Self: The point reflected through the origin.
        """
        return type(self)(tuple(map(neg, self.coords)))

    def __abs__(self) -> Self:
        """Take the absolute value of every coordinate.

        Returns:
            Self: The point with non-negative coordinates.
        """
        return type(self)(tuple(map(abs, self.coords)))

    def __getattr__(self, name: str) -> float:
        """Read an axis by name, such as p.x or p.y.

        Args:
            name (str): Axis letter.

        Returns:
            float: The coordinate on that axis.

        Raises:
            AttributeError: If the name is not an axis of this point.
        """
        i = _AXES.get(name)
        if i is not None and i < len(self.coords):
            return self.coords[i]
        raise AttributeError(name)

    def __getitem__(self, i: int) -> float:
        """Read a coordinate by index.

        Args:
            i (int): Axis index.

        Returns:
            float: The coordinate on that axis.
        """
        return self.coords[i]

    def __len__(self) -> int:
        """Number of coordinates.

        Returns:
            int: The dimension of the point.
        """
        return len(self.coords)

    def __iter__(self) -> Iterator[float]:
        """Iterate over the coordinates, so points can be unpacked.

        Returns:
            Iterator[float]: The coordinates in axis order.
        """
        return iter(self.coords)

    def __str__(self) -> str:
        """Readable form, such as (1, 2).

        Returns:
            str: The coordinates as a tuple.
        """
        return f"{self.coords}"

    def __repr__(self) -> str:
        """Debug form, such as PointN(1, 2).

        Returns:
            str: The coordinates prefixed with PointN.
        """
        return f"PointN{self.coords}"

    def dot(self, o: Self) -> float:
        """Dot product of two points treated as vectors.

        Args:
            o (Self): Point of the same dimension.

        Returns:
            float: Sum of the coordinate-wise products.
        """
        return sumprod(self.coords, o.coords)

    def cross(self, o: Self) -> float:
        """2D cross product, ax*by - ay*bx.

        Args:
            o (Self): Another 2D point.

        Returns:
            float: Positive if o is counter-clockwise from self, negative if clockwise.
        """
        (ax, ay), (bx, by) = self.coords, o.coords
        return ax * by - ay * bx

    def length_sq(self) -> float:
        """Squared Euclidean length, exact for integer coordinates.

        Returns:
            float: Sum of the squared coordinates.
        """
        return sumprod(self.coords, self.coords)

    def length(self) -> float:
        """Euclidean length.

        Returns:
            float: Distance from the origin.
        """
        return math.hypot(*self.coords)

    def sign(self) -> Self:
        """Per-coordinate sign, giving a step direction on every axis.

        Returns:
            Self: A point with each coordinate replaced by -1, 0 or 1.
        """
        return type(self)(tuple([(c > 0) - (c < 0) for c in self.coords]))

    def rotate_ccw(self, quarter_turns: int = 1) -> Self:
        """Rotate a 2D point about the origin counter-clockwise.

        Args:
            quarter_turns (int, optional): Number of 90 degree turns. Defaults to 1.

        Returns:
            Self: The rotated point.
        """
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
        """Rotate a 2D point about the origin clockwise.

        Args:
            quarter_turns (int, optional): Number of 90 degree turns. Defaults to 1.

        Returns:
            Self: The rotated point.
        """
        return self.rotate_ccw(-quarter_turns)

    def neighbours(self, diagonals: bool = True) -> list[Self]:
        """All adjacent points in any dimension.

        Args:
            diagonals (bool, optional): Include points differing on several axes. Defaults to True.

        Returns:
            list[Self]: 3^n - 1 points with diagonals, 2n without.
        """
        return [
            type(self)(tuple(map(add, self.coords, d)))
            for d in _offsets(len(self.coords), diagonals)
        ]


def _deltas(a: Point, b: Point) -> Iterator[float]:
    """Absolute difference on each axis.

    Args:
        a (Point): First point.
        b (Point): Second point of the same dimension.

    Returns:
        Iterator[float]: |a_i - b_i| for every axis i.
    """
    return map(abs, map(sub, a.coords, b.coords, strict=True))


def manhattan_distance(a: Point, b: Point) -> float:
    """Taxicab distance between two points.

    Args:
        a (Point): First point.
        b (Point): Second point of the same dimension.

    Returns:
        float: Sum of absolute differences on every axis.
    """
    return sum(_deltas(a, b))


def euclidean_distance(a: Point, b: Point) -> float:
    """Straight-line distance between two points.

    Args:
        a (Point): First point.
        b (Point): Second point of the same dimension.

    Returns:
        float: The Euclidean distance.
    """
    return math.dist(a.coords, b.coords)


def euclidean_sq(a: Point, b: Point) -> float:
    """Squared Euclidean distance, exact for integers and avoids the square root.

    Args:
        a (Point): First point.
        b (Point): Second point of the same dimension.

    Returns:
        float: Sum of squared differences on every axis.
    """
    diff = tuple(map(sub, a.coords, b.coords, strict=True))
    return sumprod(diff, diff)


def chebyshev_distance(a: Point, b: Point) -> float:
    """King-move distance between two points.

    Args:
        a (Point): First point.
        b (Point): Second point of the same dimension.

    Returns:
        float: Largest absolute difference on any axis.
    """
    return max(_deltas(a, b))


def manhattan_to_chebyshev(p: Point) -> Point:
    """Rotate 45 degrees so Manhattan distance becomes Chebyshev distance.

    Args:
        p (Point): 2D point (x, y).

    Returns:
        Point: The point (x + y, x - y).
    """
    x, y = p.coords
    return Point((x + y, x - y))


def bounding_box(points: Iterable[Point]) -> tuple[Point, Point]:
    """Smallest axis-aligned box containing every point.

    Args:
        points (Iterable[Point]): Points of the same dimension, at least one.

    Returns:
        tuple[Point, Point]: The minimum and maximum corner.
    """
    columns = list(zip(*(p.coords for p in points)))
    return Point(tuple(map(min, columns))), Point(tuple(map(max, columns)))


def orientation(a: Point, b: Point, c: Point) -> int:
    """Which side of the line a->b the point c lies on.

    Args:
        a (Point): Start of the line.
        b (Point): End of the line.
        c (Point): Point to classify.

    Returns:
        int: 1 if c is to the left (counter-clockwise), -1 if to the right, 0 if collinear.
    """
    cr = (b - a).cross(c - a)
    return (cr > 0) - (cr < 0)


def on_segment(a: Point, b: Point, p: Point) -> bool:
    """Check whether a point lies on a closed segment.

    Args:
        a (Point): One end of the segment.
        b (Point): Other end of the segment.
        p (Point): Point to test.

    Returns:
        bool: True if p is on the segment, endpoints included.
    """
    if orientation(a, b, p) != 0:
        return False
    (ax, ay), (bx, by), (px, py) = a.coords, b.coords, p.coords
    return min(ax, bx) <= px <= max(ax, bx) and min(ay, by) <= py <= max(ay, by)


def segments_intersect(a: Point, b: Point, c: Point, d: Point) -> bool:
    """Check whether two closed segments share at least one point.

    Args:
        a (Point): First end of the first segment.
        b (Point): Second end of the first segment.
        c (Point): First end of the second segment.
        d (Point): Second end of the second segment.

    Returns:
        bool: True if the segments touch or cross.
    """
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
    """Convex hull of a set of 2D points.

    Args:
        points (Iterable[Point]): Points to enclose. Duplicates are ignored.

    Returns:
        list[Point]: Hull vertices in counter-clockwise order, excluding collinear boundary points.
    """
    pts = sorted(set(points))
    if len(pts) <= 2:
        return pts
    # Andrew's monotone chain: build the lower then upper hull, dropping right turns.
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
    # Count upward crossings to the right and downward crossings to the left.
    for a, b in edges:
        ay, by = a.coords[1], b.coords[1]
        if ay <= py:
            if by > py and orientation(a, b, p) > 0:
                winding += 1
        elif by <= py and orientation(a, b, p) < 0:
            winding -= 1
    return winding != 0


def polygon_area_doubled(points: list[Point]) -> float:
    """Twice the area of a polygon via the shoelace formula, kept doubled to stay integral.

    Args:
        points (list[Point]): Polygon vertices in order.

    Returns:
        float: Twice the polygon's area.
    """
    closed = [*points, points[0]]
    return abs(sum(a.cross(b) for a, b in pairwise(closed)))


def boundary_points(points: list[Point]) -> int:
    """Number of lattice points on the boundary of a polygon with integer vertices.

    Args:
        points (list[Point]): Polygon vertices in order.

    Returns:
        int: Count of lattice points on the polygon's edges.
    """
    closed = [*points, points[0]]
    return sum(
        gcd(int(abs(b.coords[0] - a.coords[0])), int(abs(b.coords[1] - a.coords[1])))
        for a, b in pairwise(closed)
    )


def lattice_cells_enclosed(points: list[Point]) -> int:
    """Lattice points inside and on a polygon with integer vertices, using Pick's theorem.

    Args:
        points (list[Point]): Polygon vertices in order.

    Returns:
        int: Interior plus boundary lattice points.
    """
    b = boundary_points(points)
    # Pick: A = I + B/2 - 1, so I = (2A - B + 2) / 2.
    interior = (int(polygon_area_doubled(points)) - b + 2) // 2
    return interior + b


def segment_lattice_points(a: Point, b: Point) -> list[Point]:
    """Every integer point on a segment between two integer points.

    Args:
        a (Point): Start of the segment.
        b (Point): End of the segment.

    Returns:
        list[Point]: Points from a to b in order, endpoints included.
    """
    (ax, ay), (bx, by) = a.coords, b.coords
    dx, dy = int(bx - ax), int(by - ay)
    # The gcd of the deltas is the number of lattice steps along the segment.
    g = gcd(dx, dy)
    if g == 0:
        return [a]
    sx, sy = dx // g, dy // g
    return [Point((ax + sx * i, ay + sy * i)) for i in range(g + 1)]
