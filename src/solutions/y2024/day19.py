from library.parse import lines, paragraphs, split_by
from utils.decorators import benchmark

type Data = tuple[list[str], list[str]]


def count_designs(target: str, patterns: list[str]) -> int:
    cache: dict[str, int] = {}

    def combos(target: str) -> int:
        if target == "":
            return 1

        if target in cache:
            return cache[target]

        counter = 0

        for p in patterns:
            if target.startswith(p):
                counter += combos(target[len(p) :])

        cache[target] = counter
        return cache[target]

    return combos(target)


@benchmark
def part_a(data: Data) -> int:
    targets, patterns = data
    return sum(count_designs(t, patterns) > 0 for t in targets)


@benchmark
def part_b(data: Data) -> int:
    targets, patterns = data
    return sum(count_designs(t, patterns) for t in targets)


@benchmark
def parse(data: str) -> Data:
    towels, targets = paragraphs(data)
    return lines(targets), split_by(",", str.strip)(towels)


test_data_a = """r, wr, b, g, bwu, rb, gb, br

brwrr
bggr
gbbr
rrbgbr
ubwu
bwurrg
brgr
bbrgwb
"""

test_data_b = test_data_a
