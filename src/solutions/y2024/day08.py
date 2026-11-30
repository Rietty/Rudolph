import itertools

from utils.decorators import benchmark

type Coordinates = tuple[int, int]


def generate_antinode_pair(
    a: Coordinates, b: Coordinates, n: int, m: int
) -> Coordinates | None:
    ax, ay = a
    bx, by = b
    nx = bx + (bx - ax)
    ny = by + (by - ay)

    if 0 <= nx < n and 0 <= ny < m:
        return nx, ny

    return None


def generate_antinode_line(
    a: Coordinates, b: Coordinates, n: int, m: int
) -> list[Coordinates]:
    res: list[Coordinates] = []
    ax, ay = a
    bx, by = b

    nx = bx + (bx - ax)
    ny = by + (by - ay)
    res.append((bx, by))

    # Here we are essentially going down the line and offsetting the coordinates by the delta each time.
    # We only have to do this in one direction because the other direction will be covered when the function is called with opposite arguments.
    while 0 <= nx < n and 0 <= ny < m:
        res.append((nx, ny))
        nx += bx - ax
        ny += by - ay

    return res


@benchmark
def part_a(data: tuple[dict[str, list[Coordinates]], int, int]) -> int:
    antennas, n, m = data
    antinodes: set[Coordinates] = set()

    for coords in antennas.values():
        for a, b in itertools.combinations(coords, 2):
            if antinode := generate_antinode_pair(a, b, n, m):
                antinodes.add(antinode)
            if antinode := generate_antinode_pair(b, a, n, m):
                antinodes.add(antinode)

    return len(antinodes)


@benchmark
def part_b(data: tuple[dict[str, list[Coordinates]], int, int]) -> int:
    antennas, n, m = data
    antinodes: set[Coordinates] = set()

    for coords in antennas.values():
        for a, b in itertools.combinations(coords, 2):
            if antinode := generate_antinode_line(a, b, n, m):
                antinodes.update(antinode)
            if antinode := generate_antinode_line(b, a, n, m):
                antinodes.update(antinode)

    return len(antinodes)


@benchmark
def parse(data: str) -> tuple[dict[str, list[Coordinates]], int, int]:
    lines = data.splitlines()
    antennas: dict[str, list[Coordinates]] = {}
    for y, line in enumerate(lines):
        for x, char in enumerate(line):
            if char != ".":
                antennas.setdefault(char, []).append((x, y))
    return antennas, len(lines[0]), len(lines)


test_data_a = """............
........0...
.....0......
.......0....
....0.......
......A.....
............
............
........A...
.........A..
............
............
"""

test_data_b = test_data_a
