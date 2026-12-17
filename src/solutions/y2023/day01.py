import re

from library.parse import lines
from utils.decorators import benchmark

type Data = list[str]

Words = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
Digits = {str(n): n for n in range(1, 10)}
Spelled = Digits | {word: n for n, word in enumerate(Words, 1)}


def calibration(line: str, values: dict[str, int]) -> int:
    found = re.findall(f"(?=({'|'.join(values)}))", line)
    return 10 * values[found[0]] + values[found[-1]]


@benchmark
def part_a(data: Data) -> int:
    return sum(calibration(line, Digits) for line in data)


@benchmark
def part_b(data: Data) -> int:
    return sum(calibration(line, Spelled) for line in data)


@benchmark
def parse(data: str) -> Data:
    return lines(data)


test_data_a = """1abc2
pqr3stu8vwx
a1b2c3d4e5f
treb7uchet
"""

test_data_b = """two1nine
eightwothree
abcone2threexyz
xtwone3four
4nineeightseven2
zoneight234
7pqrstsixteen
"""
