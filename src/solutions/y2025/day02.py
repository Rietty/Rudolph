from library.parse import uints
from utils.decorators import benchmark

type Data = list[tuple[int, int]]


def is_repeated(n: int, exact_twice: bool = False) -> bool:
    s = str(n)
    if exact_twice:
        return len(s) % 2 == 0 and s == s[:2] * (len(s) // 2)
    else:
        return s in (s + s)[1:-1]


@benchmark
def part_a(data: Data) -> int:
    return sum(
        i for low, high in data for i in range(low, high + 1) if is_repeated(i, True)
    )


@benchmark
def part_b(data: Data) -> int:
    return sum(
        i for low, high in data for i in range(low, high + 1) if is_repeated(i, False)
    )


@benchmark
def parse(data: str) -> Data:
    # Ranges look like "11-22", so unsigned ints come out as lo, hi, lo, hi, ...
    bounds = uints(data)
    return list(zip(bounds[::2], bounds[1::2]))


test_data_a = """11-22,95-115,998-1012,1188511880-1188511890,222220-222224,1698522-1698528,446443-446449,38593856-38593862,565653-565659,824824821-824824827,2121212118-2121212124"""

test_data_b = test_data_a
