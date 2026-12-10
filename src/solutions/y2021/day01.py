from library.parse import int_lines
from utils.decorators import benchmark

type Data = list[int]


@benchmark
def part_a(data: Data) -> int:
    count = 0
    for i in range(1, len(data)):
        if data[i] > data[i - 1]:
            count += 1
    return count


@benchmark
def part_b(data: Data) -> int:
    count = 0
    for i in range(3, len(data)):
        if sum(data[i - 2 : i + 1]) > sum(data[i - 3 : i]):
            count += 1
    return count


@benchmark
def parse(data: str) -> Data:
    return int_lines(data)


test_data_a = """199
200
208
210
200
207
240
269
260
263
"""

test_data_b = test_data_a
