from utils.decorators import benchmark

type Data = list[str]


@benchmark
def part_a(data: Data) -> int:
    return 0


@benchmark
def part_b(data: Data) -> int:
    return 0


@benchmark
def parse(data: str) -> Data:
    return data.splitlines()


test_data_a = """
"""

test_data_b = test_data_a
