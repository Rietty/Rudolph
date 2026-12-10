from library.parse import int_lines
from utils.decorators import benchmark

type Data = list[int]


def max_joltage(input: int, n: int) -> int:
    s = str(input)
    L = len(s)
    if n >= L:
        return input
    remove = L - n
    st: list[str] = []
    for d in s:
        while remove and st and st[-1] < d:
            st.pop()
            remove -= 1
        st.append(d)
    if remove:
        st = st[:-remove]
    return int("".join(st))


@benchmark
def part_a(data: Data) -> int:
    return sum([max_joltage(n, 2) for n in data])


@benchmark
def part_b(data: Data) -> int:
    return sum([max_joltage(n, 12) for n in data])


@benchmark
def parse(data: str) -> Data:
    return int_lines(data)


test_data_a = """987654321111111
811111111111119
234234234234278
818181911112111
"""

test_data_b = test_data_a
