from collections import Counter

from library.parse import lines
from utils.decorators import benchmark

type Data = list[str]


@benchmark
def part_a(data: Data) -> str:
    return "".join(Counter(col).most_common(1)[0][0] for col in data)


@benchmark
def part_b(data: Data) -> str:
    return "".join(Counter(col).most_common()[-1][0] for col in data)


@benchmark
def parse(data: str) -> Data:
    return ["".join(col) for col in zip(*lines(data))]


test_data_a = """eedadn
drvtee
eandsr
raavrd
atevrs
tsrnev
sdttsa
rasrtv
nssdts
ntnada
svetve
tesnvt
vntsnd
vrdear
dvrsen
enarar
"""

test_data_b = test_data_a
