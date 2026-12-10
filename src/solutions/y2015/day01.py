from utils.decorators import benchmark

type Data = str


@benchmark
def part_a(data: Data) -> int:
    floor = sum([1 if c == "(" else -1 for c in data])
    return floor


@benchmark
def part_b(data: Data) -> int:
    while True:
        floor = 0
        for i, c in enumerate(data):
            floor += 1 if c == "(" else -1
            if floor == -1:
                return i + 1


@benchmark
def parse(data: str) -> Data:
    return data


test_data_a = """(()(()("""

test_data_b = """()())"""
