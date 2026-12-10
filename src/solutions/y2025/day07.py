from library.parse import lines
from utils.decorators import benchmark

type Data = list[str]


def emitter(data: list[str]) -> tuple[int, int]:
    width = len(data[0])
    counts = [0] * width
    counts[data[0].index("S")] = 1
    splits = 0

    for line in data[1:]:
        new = [0] * width
        for c, n in enumerate(counts):
            if n == 0:
                continue
            if line[c] == "^":
                splits += 1
                if c > 0:
                    new[c - 1] += n
                if c < width - 1:
                    new[c + 1] += n
            else:
                new[c] += n
        counts = new

    return splits, sum(counts)


@benchmark
def part_a(data: Data) -> int:
    splits, _ = emitter(data)
    return splits


@benchmark
def part_b(data: Data) -> int:
    _, quantum = emitter(data)
    return quantum


@benchmark
def parse(data: str) -> Data:
    return lines(data)


test_data_a = """.......S.......
...............
.......^.......
...............
......^.^......
...............
.....^.^.^.....
...............
....^.^...^....
...............
...^.^...^.^...
...............
..^...^.....^..
...............
.^.^.^.^.^...^.
...............
"""


test_data_b = test_data_a
